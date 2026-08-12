"""Adaptadores de fuentes sismicas. Todas devuelven el mismo diccionario normalizado.

Evento normalizado:
    source, source_id, origin_ms, updated_ms, mag, mag_type, place,
    lat, lon, depth_km, status, url, raw
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

import httpx

log = logging.getLogger("sismo.sources")

USER_AGENT = "sismo-monitor/1.0 (monitoreo personal Cali, Colombia)"

USGS_FEED = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson"
USGS_QUERY = "https://earthquake.usgs.gov/fdsnws/event/1/query"
EMSC_QUERY = "https://www.seismicportal.eu/fdsnws/event/1/query"
GEOFON_QUERY = "https://geofon.gfz.de/fdsnws/event/1/query"


def _iso_to_ms(value: str | None) -> int | None:
    if not value:
        return None
    txt = value.replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(txt)
    except ValueError:
        # Algunas fuentes mandan mas de 6 decimales de segundo.
        head, _, tail = txt.partition(".")
        frac = "".join(c for c in tail if c.isdigit())[:6]
        offset = tail[len(frac):] if len(tail) > len(frac) else ""
        dt = datetime.fromisoformat(f"{head}.{frac or '0'}{offset or '+00:00'}")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)


def _num(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


# ------------------------------------------------------------------- USGS


def _usgs_feature(feature: dict[str, Any]) -> dict[str, Any] | None:
    props = feature.get("properties") or {}
    coords = (feature.get("geometry") or {}).get("coordinates") or []
    if len(coords) < 2 or coords[0] is None or coords[1] is None:
        return None
    return {
        "source": "usgs",
        "source_id": feature["id"],
        "origin_ms": int(props["time"]),
        "updated_ms": int(props["updated"]) if props.get("updated") else None,
        "mag": _num(props.get("mag")),
        "mag_type": props.get("magType"),
        "place": props.get("place"),
        "lat": float(coords[1]),
        "lon": float(coords[0]),
        "depth_km": _num(coords[2]) if len(coords) > 2 else None,
        "status": props.get("status"),
        "url": props.get("url"),
        "raw": {
            "felt": props.get("felt"),
            "mmi": props.get("mmi"),
            "alert": props.get("alert"),
            "tsunami": props.get("tsunami"),
            "sig": props.get("sig"),
        },
    }


async def fetch_usgs_feed(client: httpx.AsyncClient) -> list[dict[str, Any]]:
    """Feed global de la ultima hora. Es el camino mas rapido y el que recomienda el USGS."""
    r = await client.get(USGS_FEED)
    r.raise_for_status()
    data = r.json()
    out = []
    for feature in data.get("features", []):
        ev = _usgs_feature(feature)
        if ev:
            out.append(ev)
    return out


async def fetch_usgs_query(
    client: httpx.AsyncClient,
    lat: float,
    lon: float,
    radius_km: float,
    start: datetime,
    end: datetime | None = None,
    min_mag: float = 2.5,
    limit: int = 500,
) -> list[dict[str, Any]]:
    """Consulta historica al catalogo ComCat (para relleno inicial)."""
    params = {
        "format": "geojson",
        "latitude": lat,
        "longitude": lon,
        "maxradiuskm": radius_km,
        "minmagnitude": min_mag,
        "starttime": start.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
        "orderby": "time",
        "limit": limit,
    }
    if end:
        params["endtime"] = end.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    r = await client.get(USGS_QUERY, params=params)
    if r.status_code == 204:
        return []
    r.raise_for_status()
    out = []
    for feature in r.json().get("features", []):
        ev = _usgs_feature(feature)
        if ev:
            out.append(ev)
    return out


# ------------------------------------------------------------------- EMSC


async def fetch_emsc(
    client: httpx.AsyncClient,
    lat: float,
    lon: float,
    radius_deg: float,
    min_mag: float = 2.5,
    limit: int = 200,
    start: datetime | None = None,
) -> list[dict[str, Any]]:
    """Centro Sismologico Euro-Mediterraneo. Suele publicar muy rapido.

    `start` acota la ventana: sin el, el catalogo devuelve historia completa y el
    monitor la confundiria con eventos nuevos.
    """
    params: dict[str, Any] = {
        "format": "json",
        "lat": lat,
        "lon": lon,
        "maxradius": radius_deg,
        "minmag": min_mag,
        "orderby": "time",
        "limit": limit,
    }
    if start:
        # `starttime` es el nombre estandar FDSN; EMSC tambien acepta el alias `start`.
        params["starttime"] = start.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    r = await client.get(EMSC_QUERY, params=params)
    if r.status_code in (204, 404):
        return []
    r.raise_for_status()
    data = r.json()
    out = []
    for feature in data.get("features", []):
        props = feature.get("properties") or {}
        coords = (feature.get("geometry") or {}).get("coordinates") or []
        if len(coords) < 2:
            continue
        origin = _iso_to_ms(props.get("time"))
        if origin is None:
            continue
        out.append(
            {
                "source": "emsc",
                "source_id": str(props.get("source_id") or feature.get("id")),
                "origin_ms": origin,
                "updated_ms": _iso_to_ms(props.get("lastupdate")),
                "mag": _num(props.get("mag")),
                "mag_type": props.get("magtype"),
                "place": props.get("flynn_region"),
                "lat": float(coords[1]),
                "lon": float(coords[0]),
                "depth_km": abs(_num(coords[2]) or 0.0) if len(coords) > 2 else None,
                "status": props.get("evtype") or "automatic",
                "url": f"https://www.seismicportal.eu/eventdetails.html?unid={props.get('unid')}",
                "raw": {"unid": props.get("unid"), "auth": props.get("auth")},
            }
        )
    return out


# ----------------------------------------------------------------- GEOFON


async def fetch_geofon(
    client: httpx.AsyncClient,
    lat: float,
    lon: float,
    radius_deg: float,
    min_mag: float = 3.0,
    limit: int = 200,
    start: datetime | None = None,
) -> list[dict[str, Any]]:
    """GEOFON (GFZ Potsdam). Se consulta en formato texto FDSN, que es el mas estable."""
    params: dict[str, Any] = {
        "format": "text",
        "latitude": lat,
        "longitude": lon,
        "maxradius": radius_deg,
        "minmagnitude": min_mag,
        "orderby": "time",
        "limit": limit,
    }
    if start:
        params["starttime"] = start.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    r = await client.get(GEOFON_QUERY, params=params)
    if r.status_code in (204, 404):
        return []
    r.raise_for_status()

    out = []
    for line in r.text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 13:
            continue
        origin = _iso_to_ms(parts[1])
        if origin is None:
            continue
        out.append(
            {
                "source": "geofon",
                "source_id": parts[0],
                "origin_ms": origin,
                "updated_ms": None,
                "mag": _num(parts[10]),
                "mag_type": parts[9] or None,
                "place": parts[12] or None,
                "lat": float(parts[2]),
                "lon": float(parts[3]),
                "depth_km": _num(parts[4]),
                "status": parts[5] or "automatic",
                "url": f"https://geofon.gfz.de/eqinfo/event.php?id={parts[0]}",
                "raw": {"author": parts[5], "catalog": parts[6]},
            }
        )
    return out


# ------------------------------------------------------------------ runner


def make_client(timeout: float = 20.0) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        timeout=timeout,
        headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip"},
        follow_redirects=True,
    )
