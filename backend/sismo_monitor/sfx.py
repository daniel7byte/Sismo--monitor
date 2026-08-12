"""Efectos de sonido generados en este mismo computador.

No se descarga ningun audio: los WAV se sintetizan con la libreria estandar
(`wave` + `math`) y se reproducen con el reproductor nativo del sistema
(`afplay` en macOS). La voz usa `say`, que tambien es local.
"""

from __future__ import annotations

import logging
import math
import os
import platform
import shutil
import struct
import subprocess
import wave
from pathlib import Path

from .config import SFX_DIR

log = logging.getLogger("sismo.sfx")

SAMPLE_RATE = 44100
AMPLITUDE = 26000


# --------------------------------------------------------------- sintesis


def _envelope(i: int, total: int, attack: float = 0.01, release: float = 0.08) -> float:
    """Rampa de entrada/salida para evitar chasquidos."""
    t = i / SAMPLE_RATE
    dur = total / SAMPLE_RATE
    a = min(1.0, t / attack) if attack > 0 else 1.0
    r = min(1.0, (dur - t) / release) if release > 0 else 1.0
    return max(0.0, min(a, r))


def _tone(
    freq: float,
    seconds: float,
    volume: float = 1.0,
    freq_end: float | None = None,
    harmonics: tuple[float, ...] = (1.0, 0.28, 0.1),
) -> list[float]:
    """Tono con armonicos y opcionalmente barrido de frecuencia (sirena)."""
    n = int(SAMPLE_RATE * seconds)
    out = []
    phase = 0.0
    for i in range(n):
        p = i / max(n - 1, 1)
        f = freq if freq_end is None else freq + (freq_end - freq) * p
        phase += 2 * math.pi * f / SAMPLE_RATE
        sample = sum(amp * math.sin(phase * (k + 1)) for k, amp in enumerate(harmonics))
        sample /= sum(harmonics)
        out.append(sample * volume * _envelope(i, n))
    return out


def _silence(seconds: float) -> list[float]:
    return [0.0] * int(SAMPLE_RATE * seconds)


def _write_wav(path: Path, samples: list[float]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = max((abs(s) for s in samples), default=1.0) or 1.0
    scale = AMPLITUDE / peak if peak > 1.0 else AMPLITUDE
    frames = b"".join(
        struct.pack("<h", max(-32767, min(32767, int(s * scale)))) for s in samples
    )
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(frames)
    return path


# ------------------------------------------------------------ definiciones


def _sfx_info() -> list[float]:
    """Blip suave: hay un sismo registrado, nada que hacer."""
    return _tone(880, 0.10, 0.5) + _silence(0.04) + _tone(1174, 0.12, 0.4)


def _sfx_aviso() -> list[float]:
    """Campanada de dos tonos, repetida una vez."""
    motivo = _tone(660, 0.16, 0.8) + _tone(990, 0.22, 0.7) + _silence(0.10)
    return motivo * 2


def _sfx_alerta() -> list[float]:
    """Triple pitido urgente, tres rondas."""
    pip = _tone(1200, 0.09, 1.0, harmonics=(1.0, 0.5, 0.3)) + _silence(0.06)
    ronda = pip * 3 + _silence(0.18)
    return ronda * 3


def _sfx_critica() -> list[float]:
    """Sirena ascendente-descendente: sismo fuerte y cerca."""
    barrido = _tone(520, 0.55, 1.0, freq_end=1250, harmonics=(1.0, 0.6, 0.35, 0.2)) + _tone(
        1250, 0.45, 1.0, freq_end=520, harmonics=(1.0, 0.6, 0.35, 0.2)
    )
    return (barrido + _silence(0.08)) * 3


def _sfx_test() -> list[float]:
    return _tone(440, 0.25, 0.7) + _silence(0.05) + _tone(660, 0.25, 0.7)


GENERADORES = {
    "info": _sfx_info,
    "aviso": _sfx_aviso,
    "alerta": _sfx_alerta,
    "critica": _sfx_critica,
    "test": _sfx_test,
}


def ensure_sfx(force: bool = False) -> dict[str, Path]:
    """Genera (una sola vez) los WAV en data/sfx/ y devuelve sus rutas."""
    rutas = {}
    for nombre, generador in GENERADORES.items():
        destino = SFX_DIR / f"{nombre}.wav"
        if force or not destino.exists():
            _write_wav(destino, generador())
            log.info("SFX generado: %s", destino)
        rutas[nombre] = destino
    return rutas


# ----------------------------------------------------------- reproduccion


def _player_cmd(path: Path) -> list[str] | None:
    # En Docker no hay salida de audio: el dashboard reproduce los WAV via /api/sfx.
    if os.environ.get("SISMO_LOCAL_AUDIO", "1") == "0":
        return None
    system = platform.system()
    if system == "Darwin" and shutil.which("afplay"):
        return ["afplay", str(path)]
    for exe, args in (("paplay", []), ("aplay", ["-q"]), ("ffplay", ["-nodisp", "-autoexit", "-loglevel", "quiet"])):
        if shutil.which(exe):
            return [exe, *args, str(path)]
    if system == "Windows":
        return [
            "powershell",
            "-c",
            f"(New-Object Media.SoundPlayer '{path}').PlaySync();",
        ]
    return None


def play(level: str, blocking: bool = False) -> bool:
    """Reproduce el SFX del nivel indicado."""
    rutas = ensure_sfx()
    path = rutas.get(level) or rutas["aviso"]
    cmd = _player_cmd(path)
    if not cmd:
        log.debug("Sin salida de audio local; el sonido queda a cargo del dashboard")
        return False
    try:
        if blocking:
            subprocess.run(cmd, check=False, timeout=30)
        else:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception as exc:  # pragma: no cover - depende del sistema
        log.warning("No se pudo reproducir %s: %s", path, exc)
        return False


def speak(texto: str, voice: str = "Mónica", blocking: bool = False) -> bool:
    """Anuncio hablado con el sintetizador local del sistema operativo."""
    if platform.system() == "Darwin" and shutil.which("say"):
        cmd = ["say", "-v", voice, texto]
    elif shutil.which("spd-say"):
        cmd = ["spd-say", "-l", "es", texto]
    else:
        return False
    try:
        if blocking:
            subprocess.run(cmd, check=False, timeout=60)
        else:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception as exc:  # pragma: no cover
        log.warning("No se pudo hablar: %s", exc)
        return False


def available_voices() -> list[str]:
    if platform.system() != "Darwin" or not shutil.which("say"):
        return []
    try:
        salida = subprocess.run(
            ["say", "-v", "?"], capture_output=True, text=True, timeout=10
        ).stdout
    except Exception:  # pragma: no cover
        return []
    voces = []
    for linea in salida.splitlines():
        partes = linea.split()
        if len(partes) >= 2 and ("es_" in linea or "es-" in linea):
            # El nombre puede tener dos palabras antes del locale.
            idx = next((i for i, p in enumerate(partes) if "_" in p or "-" in p), 1)
            voces.append(" ".join(partes[:idx]))
    return voces
