"""Capa de persistencia en SQLite (sin dependencias externas)."""

from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path
from typing import Any, Iterable

from .config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    event_key   TEXT PRIMARY KEY,      -- fuente:id
    cluster_id  TEXT NOT NULL,         -- agrupa el mismo sismo reportado por varias fuentes
    source      TEXT NOT NULL,
    source_id   TEXT NOT NULL,
    origin_ms   INTEGER NOT NULL,      -- hora de origen UTC en milisegundos
    updated_ms  INTEGER,
    mag         REAL,
    mag_type    TEXT,
    place       TEXT,
    lat         REAL NOT NULL,
    lon         REAL NOT NULL,
    depth_km    REAL,
    status      TEXT,
    url         TEXT,
    raw         TEXT,
    first_seen  INTEGER NOT NULL,
    last_seen   INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_events_origin ON events(origin_ms DESC);
CREATE INDEX IF NOT EXISTS idx_events_cluster ON events(cluster_id);

CREATE TABLE IF NOT EXISTS alerts (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    event_key    TEXT NOT NULL,
    cluster_id   TEXT NOT NULL,
    zone_id      TEXT NOT NULL,
    zone_name    TEXT NOT NULL,
    level        TEXT NOT NULL,
    mag          REAL,
    distance_km  REAL NOT NULL,
    mmi          REAL,
    s_wave_eta_s REAL,
    origin_ms    INTEGER NOT NULL,
    detected_ms  INTEGER NOT NULL,     -- cuando nuestro monitor lo vio
    latency_s    REAL,                 -- detected - origin
    place        TEXT,
    acknowledged INTEGER NOT NULL DEFAULT 0,
    notified     INTEGER NOT NULL DEFAULT 0,
    created_at   INTEGER NOT NULL,
    updated_at   INTEGER NOT NULL,
    UNIQUE(cluster_id, zone_id)
);
CREATE INDEX IF NOT EXISTS idx_alerts_origin ON alerts(origin_ms DESC);
CREATE INDEX IF NOT EXISTS idx_alerts_zone ON alerts(zone_id);
"""


def now_ms() -> int:
    return int(time.time() * 1000)


def connect(path: Path | None = None) -> sqlite3.Connection:
    target = path or DB_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    return conn


def init(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()


def rows_to_dicts(rows: Iterable[sqlite3.Row]) -> list[dict[str, Any]]:
    return [dict(r) for r in rows]


# ---------------------------------------------------------------- eventos


def find_cluster(
    conn: sqlite3.Connection, origin_ms: int, lat: float, lon: float
) -> str | None:
    """Busca un evento ya guardado que sea fisicamente el mismo sismo.

    Criterio: mismo instante +-45 s y epicentro dentro de ~1.5 grados.
    """
    cur = conn.execute(
        """
        SELECT cluster_id, lat, lon FROM events
        WHERE origin_ms BETWEEN ? AND ?
        """,
        (origin_ms - 45_000, origin_ms + 45_000),
    )
    for row in cur:
        if abs(row["lat"] - lat) <= 1.5 and abs(row["lon"] - lon) <= 1.5:
            return row["cluster_id"]
    return None


def upsert_event(conn: sqlite3.Connection, ev: dict[str, Any]) -> tuple[str, bool, bool]:
    """Inserta o actualiza un evento.

    Devuelve (cluster_id, es_nuevo, cambio_relevante).
    """
    key = f"{ev['source']}:{ev['source_id']}"
    ts = now_ms()
    existing = conn.execute(
        "SELECT mag, updated_ms, status, cluster_id FROM events WHERE event_key=?", (key,)
    ).fetchone()

    if existing:
        changed = (
            (existing["mag"] or 0) != (ev.get("mag") or 0)
            or (existing["updated_ms"] or 0) != (ev.get("updated_ms") or 0)
            or existing["status"] != ev.get("status")
        )
        conn.execute(
            """
            UPDATE events SET updated_ms=?, mag=?, mag_type=?, place=?, lat=?, lon=?,
                   depth_km=?, status=?, url=?, raw=?, last_seen=?
            WHERE event_key=?
            """,
            (
                ev.get("updated_ms"),
                ev.get("mag"),
                ev.get("mag_type"),
                ev.get("place"),
                ev["lat"],
                ev["lon"],
                ev.get("depth_km"),
                ev.get("status"),
                ev.get("url"),
                json.dumps(ev.get("raw", {}), ensure_ascii=False),
                ts,
                key,
            ),
        )
        conn.commit()
        return existing["cluster_id"], False, changed

    cluster_id = find_cluster(conn, ev["origin_ms"], ev["lat"], ev["lon"]) or key
    conn.execute(
        """
        INSERT INTO events (event_key, cluster_id, source, source_id, origin_ms, updated_ms,
                            mag, mag_type, place, lat, lon, depth_km, status, url, raw,
                            first_seen, last_seen)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            key,
            cluster_id,
            ev["source"],
            ev["source_id"],
            ev["origin_ms"],
            ev.get("updated_ms"),
            ev.get("mag"),
            ev.get("mag_type"),
            ev.get("place"),
            ev["lat"],
            ev["lon"],
            ev.get("depth_km"),
            ev.get("status"),
            ev.get("url"),
            json.dumps(ev.get("raw", {}), ensure_ascii=False),
            ts,
            ts,
        ),
    )
    conn.commit()
    return cluster_id, True, True


def list_events(
    conn: sqlite3.Connection,
    since_ms: int | None = None,
    min_mag: float | None = None,
    limit: int = 500,
) -> list[dict[str, Any]]:
    """Un registro por sismo fisico (cluster), prefiriendo la magnitud mayor reportada."""
    sql = [
        """
        SELECT * FROM events e
        WHERE e.rowid = (
            SELECT rowid FROM events x
            WHERE x.cluster_id = e.cluster_id
            ORDER BY COALESCE(x.mag, 0) DESC, x.source = 'usgs' DESC
            LIMIT 1
        )
        """
    ]
    params: list[Any] = []
    if since_ms is not None:
        sql.append("AND e.origin_ms >= ?")
        params.append(since_ms)
    if min_mag is not None:
        sql.append("AND COALESCE(e.mag, 0) >= ?")
        params.append(min_mag)
    sql.append("ORDER BY e.origin_ms DESC LIMIT ?")
    params.append(limit)
    rows = conn.execute(" ".join(sql), params).fetchall()

    out = []
    for r in rows:
        d = dict(r)
        d.pop("raw", None)
        sources = conn.execute(
            "SELECT DISTINCT source FROM events WHERE cluster_id=?", (r["cluster_id"],)
        ).fetchall()
        d["sources"] = sorted(s["source"] for s in sources)
        out.append(d)
    return out


# ---------------------------------------------------------------- alertas


def upsert_alert(conn: sqlite3.Connection, alert: dict[str, Any]) -> tuple[int, bool]:
    """Crea la alerta o la escala si el nivel subio. Devuelve (id, hay_que_notificar)."""
    from .config import level_rank

    ts = now_ms()
    existing = conn.execute(
        "SELECT id, level, mag FROM alerts WHERE cluster_id=? AND zone_id=?",
        (alert["cluster_id"], alert["zone_id"]),
    ).fetchone()

    if existing:
        escalo = level_rank(alert["level"]) > level_rank(existing["level"])
        conn.execute(
            """
            UPDATE alerts SET level=?, mag=?, distance_km=?, mmi=?, place=?, event_key=?,
                   updated_at=?, notified = CASE WHEN ? THEN 0 ELSE notified END
            WHERE id=?
            """,
            (
                alert["level"] if escalo else existing["level"],
                alert.get("mag"),
                alert["distance_km"],
                alert.get("mmi"),
                alert.get("place"),
                alert["event_key"],
                ts,
                escalo,
                existing["id"],
            ),
        )
        conn.commit()
        return existing["id"], escalo

    cur = conn.execute(
        """
        INSERT INTO alerts (event_key, cluster_id, zone_id, zone_name, level, mag, distance_km,
                            mmi, s_wave_eta_s, origin_ms, detected_ms, latency_s, place,
                            created_at, updated_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            alert["event_key"],
            alert["cluster_id"],
            alert["zone_id"],
            alert["zone_name"],
            alert["level"],
            alert.get("mag"),
            alert["distance_km"],
            alert.get("mmi"),
            alert.get("s_wave_eta_s"),
            alert["origin_ms"],
            ts,
            (ts - alert["origin_ms"]) / 1000.0,
            alert.get("place"),
            ts,
            ts,
        ),
    )
    conn.commit()
    return int(cur.lastrowid), True


def mark_notified(conn: sqlite3.Connection, alert_id: int) -> None:
    conn.execute("UPDATE alerts SET notified=1 WHERE id=?", (alert_id,))
    conn.commit()


def list_alerts(
    conn: sqlite3.Connection,
    zone_id: str | None = None,
    level: str | None = None,
    since_ms: int | None = None,
    limit: int = 300,
) -> list[dict[str, Any]]:
    sql = ["SELECT * FROM alerts WHERE 1=1"]
    params: list[Any] = []
    if zone_id:
        sql.append("AND zone_id=?")
        params.append(zone_id)
    if level:
        sql.append("AND level=?")
        params.append(level)
    if since_ms:
        sql.append("AND origin_ms >= ?")
        params.append(since_ms)
    sql.append("ORDER BY origin_ms DESC LIMIT ?")
    params.append(limit)
    rows = conn.execute(" ".join(sql), params).fetchall()

    out = []
    for r in rows:
        d = dict(r)
        ev = conn.execute(
            "SELECT lat, lon, depth_km, status, url, mag_type FROM events WHERE event_key=?",
            (r["event_key"],),
        ).fetchone()
        if ev:
            d.update(dict(ev))
        out.append(d)
    return out


def pending_notifications(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    return rows_to_dicts(
        conn.execute("SELECT * FROM alerts WHERE notified=0 ORDER BY origin_ms ASC").fetchall()
    )
