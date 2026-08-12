"""Reglas de decision: que evento merece alerta y con que nivel."""

from __future__ import annotations

from typing import Any

from .config import Settings, Zone, level_rank
from .geo import estimated_mmi, haversine_km, mmi_label, roman_mmi, travel_times


def evaluate_zone(ev: dict[str, Any], zone: Zone, settings: Settings) -> dict[str, Any] | None:
    """Devuelve la alerta para esta zona, o None si el evento no aplica."""
    if not zone.enabled:
        return None

    mag = ev.get("mag")
    if mag is None:
        return None

    distancia = haversine_km(zone.lat, zone.lon, ev["lat"], ev["lon"])
    if distancia > zone.radius_km:
        return None

    profundidad = ev.get("depth_km") or 10.0
    mmi = estimated_mmi(mag, distancia, profundidad)

    umbrales = zone.thresholds or settings.default_thresholds
    nivel = None
    for u in umbrales:
        if distancia <= u.radius_km and mag >= u.min_mag:
            if nivel is None or level_rank(u.level) > level_rank(nivel):
                nivel = u.level

    # La intensidad estimada puede escalar el nivel: un sismo profundo y lejano
    # puede sentirse mas que uno superficial pequeño y viceversa.
    if mmi >= 7.0:
        nivel = "critica"
    elif mmi >= 5.5 and level_rank(nivel or "info") < level_rank("alerta"):
        nivel = "alerta"
    elif mmi >= 4.0 and nivel is None:
        nivel = "aviso"

    if nivel is None:
        return None

    p_s, s_s = travel_times(distancia, profundidad)

    return {
        "event_key": f"{ev['source']}:{ev['source_id']}",
        "cluster_id": ev.get("cluster_id") or f"{ev['source']}:{ev['source_id']}",
        "zone_id": zone.id,
        "zone_name": zone.name,
        "level": nivel,
        "mag": mag,
        "distance_km": round(distancia, 1),
        "mmi": round(mmi, 2),
        "mmi_label": mmi_label(mmi),
        "mmi_roman": roman_mmi(mmi),
        "p_wave_eta_s": round(p_s, 1),
        "s_wave_eta_s": round(s_s, 1),
        "origin_ms": ev["origin_ms"],
        "place": ev.get("place"),
        "depth_km": profundidad,
    }


def evaluate(ev: dict[str, Any], settings: Settings) -> list[dict[str, Any]]:
    alertas = []
    for zone in settings.zones:
        alerta = evaluate_zone(ev, zone, settings)
        if alerta:
            alertas.append(alerta)
    return alertas


def announcement(alert: dict[str, Any]) -> str:
    """Texto que se dice en voz alta."""
    mag = alert.get("mag")
    mag_txt = f"{mag:.1f}".replace(".", " punto ") if mag is not None else "desconocida"
    dist = int(round(alert["distance_km"]))
    zona = alert["zone_name"].split("(")[0].strip()
    if alert["level"] == "critica":
        cabeza = "Atención. Sismo fuerte."
    elif alert["level"] == "alerta":
        cabeza = "Alerta sísmica."
    elif alert["level"] == "aviso":
        cabeza = "Aviso de sismo."
    else:
        cabeza = "Sismo registrado."
    return f"{cabeza} Magnitud {mag_txt}, a {dist} kilómetros de {zona}."
