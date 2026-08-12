"""Utilidades geograficas y estimaciones sismologicas simples."""

from __future__ import annotations

import math

EARTH_RADIUS_KM = 6371.0088

# Velocidades tipicas de corteza (km/s). Sirven para estimar cuanto tardaron
# las ondas en llegar, no para alerta temprana garantizada.
P_WAVE_KMS = 6.1
S_WAVE_KMS = 3.55


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distancia epicentral en superficie, en kilometros."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = p2 - p1
    dlambda = math.radians(lon2 - lon1)
    h = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


def hypocentral_km(epicentral_km: float, depth_km: float) -> float:
    """Distancia real al foco, incluyendo profundidad."""
    return math.sqrt(epicentral_km**2 + max(depth_km, 0.0) ** 2)


def travel_times(epicentral_km: float, depth_km: float) -> tuple[float, float]:
    """Segundos estimados de viaje de las ondas P y S hasta el punto."""
    d = hypocentral_km(epicentral_km, depth_km)
    return d / P_WAVE_KMS, d / S_WAVE_KMS


# Coeficientes de la IPE hipocentral de Allen, Wald & Worden (2012).
# Se eligio esta relacion porque se comporta bien con sismos profundos, que es
# justo el caso del nido del Choco (100-160 km) que se siente en Cali.
_C0, _C1, _C2, _C3 = 2.085, 1.428, -1.402, 0.078
_M1, _M2 = -0.209, 2.042


def estimated_mmi(mag: float, epicentral_km: float, depth_km: float) -> float:
    """Intensidad Mercalli estimada en el punto de interes.

    Es una estimacion para priorizar avisos. La intensidad oficial la publican
    el SGC (sismo sentido) y el ShakeMap del USGS.
    """
    r_hyp = max(hypocentral_km(epicentral_km, depth_km), 1.0)
    r_m = _M1 + _M2 * math.exp(mag - 5.0)
    mmi = _C0 + _C1 * mag + _C2 * math.log(math.sqrt(r_hyp**2 + r_m**2))
    if r_hyp > 50.0:
        mmi += _C3 * math.log(r_hyp / 50.0)
    return max(1.0, min(12.0, mmi))


def mmi_label(mmi: float) -> str:
    tabla = [
        (2.0, "No sentido"),
        (3.0, "Muy leve"),
        (4.0, "Leve"),
        (5.0, "Moderado"),
        (6.0, "Fuerte"),
        (7.0, "Muy fuerte"),
        (8.0, "Severo"),
        (9.0, "Violento"),
        (13.0, "Extremo"),
    ]
    for techo, etiqueta in tabla:
        if mmi < techo:
            return etiqueta
    return "Extremo"


def roman_mmi(mmi: float) -> str:
    romanos = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
    idx = max(1, min(12, int(round(mmi)))) - 1
    return romanos[idx]
