"""Configuracion persistente del monitor: zonas, radios y umbrales de alerta."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.environ.get("SISMO_DATA_DIR", ROOT / "data"))
CONFIG_PATH = DATA_DIR / "config.json"
DB_PATH = DATA_DIR / "sismos.db"
SFX_DIR = DATA_DIR / "sfx"


class Threshold(BaseModel):
    """Regla operativa: dentro de `radius_km`, una magnitud >= `min_mag` dispara `level`."""

    radius_km: float
    min_mag: float
    level: str = "aviso"  # info | aviso | alerta | critica


class Zone(BaseModel):
    """Zona vigilada: un punto y su radio configurable."""

    id: str
    name: str
    lat: float
    lon: float
    radius_km: float = 500.0
    enabled: bool = True
    # Umbrales propios; si va vacio se usan los globales.
    thresholds: list[Threshold] = Field(default_factory=list)


class Settings(BaseModel):
    zones: list[Zone] = Field(default_factory=list)
    # Umbrales por defecto (escala distancia/magnitud del DOCS.md, afinada).
    default_thresholds: list[Threshold] = Field(default_factory=list)
    poll_seconds: int = 30
    min_mag_catalog: float = 2.5
    sources: list[str] = Field(default_factory=lambda: ["usgs", "emsc", "geofon"])
    sound_enabled: bool = True
    voice_enabled: bool = True
    voice_name: str = "Mónica"  # voz es-MX/es-ES incluida en macOS
    min_level_to_sound: str = "aviso"
    backfill_days: int = 30


LEVELS = ["info", "aviso", "alerta", "critica"]


def level_rank(level: str) -> int:
    try:
        return LEVELS.index(level)
    except ValueError:
        return 0


DEFAULT_THRESHOLDS = [
    Threshold(radius_km=150, min_mag=6.0, level="critica"),
    Threshold(radius_km=300, min_mag=6.5, level="critica"),
    Threshold(radius_km=150, min_mag=4.5, level="alerta"),
    Threshold(radius_km=300, min_mag=5.0, level="alerta"),
    Threshold(radius_km=600, min_mag=6.0, level="alerta"),
    Threshold(radius_km=150, min_mag=3.5, level="aviso"),
    Threshold(radius_km=300, min_mag=4.0, level="aviso"),
    Threshold(radius_km=600, min_mag=5.0, level="aviso"),
    Threshold(radius_km=1000, min_mag=6.0, level="aviso"),
    Threshold(radius_km=600, min_mag=2.5, level="info"),
]

DEFAULT_SETTINGS = Settings(
    zones=[
        Zone(
            id="cali",
            name="Cali (casa)",
            lat=3.4516,
            lon=-76.5320,
            radius_km=500,
        ),
        Zone(
            # Nido sismico donde ocurrio el M7.4 del 10-ago-2026 (San Jose del Palmar, Choco).
            id="choco-sjp",
            name="Choco / San José del Palmar (M7.4 10-ago-2026)",
            lat=4.8436,
            lon=-76.2422,
            radius_km=200,
            thresholds=[
                Threshold(radius_km=200, min_mag=6.0, level="critica"),
                Threshold(radius_km=200, min_mag=4.5, level="alerta"),
                Threshold(radius_km=200, min_mag=3.5, level="aviso"),
                Threshold(radius_km=200, min_mag=2.5, level="info"),
            ],
        ),
        Zone(
            id="eje-pacifico",
            name="Pacifico colombiano (subduccion)",
            lat=4.0,
            lon=-77.5,
            radius_km=400,
            enabled=True,
        ),
    ],
    default_thresholds=DEFAULT_THRESHOLDS,
)


def load_settings() -> Settings:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_PATH.exists():
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.model_copy(deep=True)
    raw: dict[str, Any] = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return Settings.model_validate(raw)


def save_settings(settings: Settings) -> Settings:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(
        json.dumps(settings.model_dump(), indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return settings
