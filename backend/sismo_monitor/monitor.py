"""Motor de monitoreo: consulta las fuentes, deduplica, decide y notifica."""

from __future__ import annotations

import asyncio
import contextlib
import logging
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Any

from . import db, rules, sfx, sources
from .config import Settings, level_rank, load_settings

log = logging.getLogger("sismo.monitor")


class Monitor:
    # Ventana que se le pide a los catalogos FDSN en cada sondeo.
    LIVE_WINDOW_HOURS = 3
    # Un sismo mas viejo que esto se registra en el historico, pero no suena:
    # es historia que acabamos de conocer, no una emergencia en curso.
    MAX_NOTIFY_AGE_S = 3600

    def __init__(self, conn: sqlite3.Connection, settings: Settings | None = None) -> None:
        self.conn = conn
        self.settings = settings or load_settings()
        self._subs: set[asyncio.Queue] = set()
        self._task: asyncio.Task | None = None
        self._lock = asyncio.Lock()
        self.stats: dict[str, Any] = {
            "started_at": db.now_ms(),
            "last_poll_ms": None,
            "polls": 0,
            "events_seen": 0,
            "alerts_raised": 0,
            "sources": {},
            "running": False,
        }

    # ------------------------------------------------------------ pub/sub

    def subscribe(self) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue(maxsize=100)
        self._subs.add(q)
        return q

    def unsubscribe(self, q: asyncio.Queue) -> None:
        self._subs.discard(q)

    def broadcast(self, tipo: str, payload: Any) -> None:
        mensaje = {"type": tipo, "data": payload, "ts": db.now_ms()}
        for q in list(self._subs):
            try:
                q.put_nowait(mensaje)
            except asyncio.QueueFull:
                # Un cliente lento no debe frenar el monitoreo.
                self._subs.discard(q)

    def reload_settings(self, settings: Settings) -> None:
        self.settings = settings
        self.broadcast("config", settings.model_dump())

    # -------------------------------------------------------- adquisicion

    def _query_zones(self):
        return [z for z in self.settings.zones if z.enabled]

    async def _gather(self, client) -> list[dict[str, Any]]:
        """Consulta todas las fuentes en paralelo y junta los eventos."""
        tareas: list[tuple[str, Any]] = []

        if "usgs" in self.settings.sources:
            tareas.append(("usgs:feed", sources.fetch_usgs_feed(client)))

        # Los catalogos FDSN devuelven historia completa si no se acota la ventana,
        # y el monitor la tomaria por eventos nuevos. Se pide solo lo reciente.
        desde = datetime.now(timezone.utc) - timedelta(hours=self.LIVE_WINDOW_HOURS)

        for zona in self._query_zones():
            radio_deg = min(zona.radius_km / 111.0, 20.0)
            if "emsc" in self.settings.sources:
                tareas.append(
                    (
                        f"emsc:{zona.id}",
                        sources.fetch_emsc(
                            client,
                            zona.lat,
                            zona.lon,
                            radio_deg,
                            self.settings.min_mag_catalog,
                            start=desde,
                        ),
                    )
                )
            if "geofon" in self.settings.sources:
                tareas.append(
                    (
                        f"geofon:{zona.id}",
                        sources.fetch_geofon(
                            client,
                            zona.lat,
                            zona.lon,
                            radio_deg,
                            max(self.settings.min_mag_catalog, 3.0),
                            start=desde,
                        ),
                    )
                )

        resultados = await asyncio.gather(*(t for _, t in tareas), return_exceptions=True)

        eventos: list[dict[str, Any]] = []
        for (nombre, _), resultado in zip(tareas, resultados):
            fuente = nombre.split(":")[0]
            estado = self.stats["sources"].setdefault(
                fuente, {"ok": 0, "error": 0, "last_error": None, "last_ok_ms": None}
            )
            if isinstance(resultado, Exception):
                estado["error"] += 1
                estado["last_error"] = f"{type(resultado).__name__}: {resultado}"
                log.warning("Fuente %s fallo: %s", nombre, resultado)
                continue
            estado["ok"] += 1
            estado["last_ok_ms"] = db.now_ms()
            eventos.extend(resultado)
        return eventos

    # ------------------------------------------------------------- ciclo

    async def poll_once(self) -> list[dict[str, Any]]:
        """Un ciclo completo: consultar, guardar, evaluar, notificar."""
        async with self._lock:
            async with sources.make_client() as client:
                eventos = await self._gather(client)
            return await asyncio.to_thread(self._process, eventos)

    def _process(self, eventos: list[dict[str, Any]]) -> list[dict[str, Any]]:
        nuevas_alertas: list[dict[str, Any]] = []

        for ev in eventos:
            try:
                cluster_id, es_nuevo, cambio = db.upsert_event(self.conn, ev)
            except Exception as exc:  # pragma: no cover
                log.warning("No se pudo guardar evento %s: %s", ev.get("source_id"), exc)
                continue

            ev["cluster_id"] = cluster_id
            if es_nuevo:
                self.stats["events_seen"] += 1
                self.broadcast("event", self._event_payload(ev))
            if not (es_nuevo or cambio):
                continue

            for alerta in rules.evaluate(ev, self.settings):
                alert_id, notificar = db.upsert_alert(self.conn, alerta)
                alerta["id"] = alert_id
                if notificar:
                    self.stats["alerts_raised"] += 1
                    nuevas_alertas.append(alerta)

        ahora = db.now_ms()
        for alerta in nuevas_alertas:
            edad_s = (ahora - alerta["origin_ms"]) / 1000.0
            self._notify(alerta, con_sonido=edad_s <= self.MAX_NOTIFY_AGE_S)

        self.stats["last_poll_ms"] = db.now_ms()
        self.stats["polls"] += 1
        self.broadcast("poll", {"last_poll_ms": self.stats["last_poll_ms"]})
        return nuevas_alertas

    def _event_payload(self, ev: dict[str, Any]) -> dict[str, Any]:
        return {
            "cluster_id": ev.get("cluster_id"),
            "source": ev["source"],
            "mag": ev.get("mag"),
            "place": ev.get("place"),
            "lat": ev["lat"],
            "lon": ev["lon"],
            "depth_km": ev.get("depth_km"),
            "origin_ms": ev["origin_ms"],
            "status": ev.get("status"),
            "url": ev.get("url"),
        }

    def _notify(self, alerta: dict[str, Any], con_sonido: bool = True) -> None:
        umbral = self.settings.min_level_to_sound
        suena = con_sonido and level_rank(alerta["level"]) >= level_rank(umbral)

        if suena and self.settings.sound_enabled:
            sfx.play(alerta["level"])
        if suena and self.settings.voice_enabled:
            sfx.speak(rules.announcement(alerta), self.settings.voice_name)

        db.mark_notified(self.conn, alerta["id"])
        self.broadcast("alert", alerta)
        log.warning(
            "ALERTA %s · M%s · %s km de %s · %s",
            alerta["level"].upper(),
            alerta["mag"],
            alerta["distance_km"],
            alerta["zone_name"],
            alerta.get("place"),
        )

    # ---------------------------------------------------------- historico

    async def backfill(self, days: int | None = None) -> int:
        """Rellena el historico desde el catalogo del USGS (incluye el M7.4 del 10-ago-2026)."""
        dias = days or self.settings.backfill_days
        inicio = datetime.now(timezone.utc) - timedelta(days=dias)
        total = 0
        async with sources.make_client(timeout=45) as client:
            for zona in self._query_zones():
                try:
                    eventos = await sources.fetch_usgs_query(
                        client,
                        zona.lat,
                        zona.lon,
                        zona.radius_km,
                        inicio,
                        min_mag=self.settings.min_mag_catalog,
                        limit=2000,
                    )
                except Exception as exc:
                    log.warning("Backfill de %s fallo: %s", zona.id, exc)
                    continue
                total += len(eventos)
                await asyncio.to_thread(self._process_historico, eventos)
        return total

    def _process_historico(self, eventos: list[dict[str, Any]]) -> None:
        """Igual que _process pero sin sonido: es historia, no una alerta en vivo."""
        for ev in eventos:
            cluster_id, es_nuevo, cambio = db.upsert_event(self.conn, ev)
            ev["cluster_id"] = cluster_id
            if not (es_nuevo or cambio):
                continue
            for alerta in rules.evaluate(ev, self.settings):
                alert_id, _ = db.upsert_alert(self.conn, alerta)
                db.mark_notified(self.conn, alert_id)

    # ------------------------------------------------------------- bucle

    async def run_forever(self) -> None:
        self.stats["running"] = True
        log.info(
            "Monitoreando %d zonas cada %ds",
            len(self._query_zones()),
            self.settings.poll_seconds,
        )
        while True:
            try:
                await self.poll_once()
            except asyncio.CancelledError:
                raise
            except Exception as exc:  # pragma: no cover
                log.exception("Error en el ciclo de monitoreo: %s", exc)
            await asyncio.sleep(self.settings.poll_seconds)

    def start(self) -> None:
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self.run_forever())

    async def stop(self) -> None:
        self.stats["running"] = False
        if self._task:
            self._task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._task
            self._task = None
