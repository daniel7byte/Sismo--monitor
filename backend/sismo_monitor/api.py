"""API HTTP + stream SSE que alimenta el dashboard de Next.js."""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse

from . import db, geo, sfx
from .config import Settings, load_settings, save_settings
from .monitor import Monitor

log = logging.getLogger("sismo.api")

state: dict[str, Any] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    conn = db.connect()
    db.init(conn)
    settings = load_settings()
    sfx.ensure_sfx()

    monitor = Monitor(conn, settings)
    state["conn"] = conn
    state["monitor"] = monitor

    # Relleno del historico en segundo plano para no bloquear el arranque.
    async def arranque():
        with contextlib.suppress(Exception):
            n = await monitor.backfill()
            log.info("Backfill inicial: %d eventos revisados", n)

    tarea = asyncio.create_task(arranque())
    monitor.start()
    try:
        yield
    finally:
        tarea.cancel()
        await monitor.stop()
        conn.close()


app = FastAPI(title="Sismo Monitor", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_monitor() -> Monitor:
    monitor = state.get("monitor")
    if monitor is None:  # pragma: no cover
        raise HTTPException(503, "monitor no iniciado")
    return monitor


def _enriquecer(alert: dict[str, Any]) -> dict[str, Any]:
    if alert.get("mmi") is not None:
        alert["mmi_roman"] = geo.roman_mmi(alert["mmi"])
        alert["mmi_label"] = geo.mmi_label(alert["mmi"])
    return alert


# ------------------------------------------------------------------ estado


@app.get("/api/health")
def health() -> dict[str, Any]:
    m = get_monitor()
    return {
        "ok": True,
        "stats": m.stats,
        "zones": len(m.settings.zones),
        "poll_seconds": m.settings.poll_seconds,
        "server_ms": db.now_ms(),
    }


# ----------------------------------------------------------------- eventos


@app.get("/api/events")
def events(
    hours: int = Query(72, ge=1, le=24 * 365),
    min_mag: float | None = Query(None),
    limit: int = Query(500, le=3000),
) -> dict[str, Any]:
    conn = state["conn"]
    desde = db.now_ms() - hours * 3600_000
    filas = db.list_events(conn, since_ms=desde, min_mag=min_mag, limit=limit)
    zonas = get_monitor().settings.zones
    for f in filas:
        f["distances"] = {
            z.id: round(geo.haversine_km(z.lat, z.lon, f["lat"], f["lon"]), 1) for z in zonas
        }
    return {"count": len(filas), "events": filas}


# ----------------------------------------------------------------- alertas


@app.get("/api/alerts")
def alerts(
    zone_id: str | None = None,
    level: str | None = None,
    days: int = Query(90, ge=1, le=3650),
    limit: int = Query(300, le=2000),
) -> dict[str, Any]:
    conn = state["conn"]
    desde = db.now_ms() - days * 86400_000
    filas = [_enriquecer(a) for a in db.list_alerts(conn, zone_id, level, desde, limit)]
    resumen: dict[str, int] = {}
    for a in filas:
        resumen[a["level"]] = resumen.get(a["level"], 0) + 1
    return {"count": len(filas), "summary": resumen, "alerts": filas}


@app.post("/api/alerts/{alert_id}/ack")
def ack(alert_id: int) -> dict[str, Any]:
    conn = state["conn"]
    conn.execute("UPDATE alerts SET acknowledged=1, updated_at=? WHERE id=?", (db.now_ms(), alert_id))
    conn.commit()
    return {"ok": True, "id": alert_id}


# ------------------------------------------------------------ configuracion


@app.get("/api/config")
def get_config() -> Settings:
    return get_monitor().settings


@app.put("/api/config")
async def put_config(settings: Settings) -> dict[str, Any]:
    guardado = save_settings(settings)
    m = get_monitor()
    m.reload_settings(guardado)
    return {"ok": True, "config": guardado.model_dump()}


@app.get("/api/voices")
def voices() -> dict[str, Any]:
    return {"voices": sfx.available_voices()}


# ------------------------------------------------------------------ pruebas


@app.get("/api/sfx/{level}.wav")
def sfx_file(level: str):
    """Entrega el WAV sintetizado.

    Sirve para que el navegador reproduzca la misma alarma cuando el backend no
    tiene salida de audio (por ejemplo, corriendo en Docker).
    """
    rutas = sfx.ensure_sfx()
    ruta = rutas.get(level)
    if ruta is None:
        raise HTTPException(404, f"nivel desconocido: {level}")
    return FileResponse(ruta, media_type="audio/wav", headers={"Cache-Control": "max-age=3600"})


@app.post("/api/test-sound")
def test_sound(level: str = Query("alerta")) -> dict[str, Any]:
    m = get_monitor()
    sonido = sfx.play(level)
    voz = sfx.speak(
        f"Prueba de alerta nivel {level}. El monitoreo está activo.", m.settings.voice_name
    )
    return {"ok": sonido, "sound": sonido, "voice": voz}


@app.post("/api/poll-now")
async def poll_now() -> dict[str, Any]:
    nuevas = await get_monitor().poll_once()
    return {"ok": True, "new_alerts": len(nuevas)}


@app.post("/api/backfill")
async def backfill(days: int = Query(30, ge=1, le=3650)) -> dict[str, Any]:
    total = await get_monitor().backfill(days)
    return {"ok": True, "reviewed": total}


# ---------------------------------------------------------------- streaming


@app.get("/api/stream")
async def stream():
    """Server-Sent Events: el dashboard recibe eventos y alertas al instante."""
    m = get_monitor()
    q = m.subscribe()

    async def gen():
        yield f"data: {json.dumps({'type': 'hello', 'data': m.stats})}\n\n"
        try:
            while True:
                try:
                    mensaje = await asyncio.wait_for(q.get(), timeout=20)
                    yield f"data: {json.dumps(mensaje, default=str)}\n\n"
                except asyncio.TimeoutError:
                    yield ": keepalive\n\n"
        finally:
            m.unsubscribe(q)

    return StreamingResponse(
        gen(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
