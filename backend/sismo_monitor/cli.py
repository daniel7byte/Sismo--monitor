"""Interfaz de linea de comandos: `uv run sismo ...`"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone

import typer
from rich.console import Console
from rich.logging import RichHandler
from rich.table import Table

from . import db, geo, sfx
from .config import CONFIG_PATH, DATA_DIR, SFX_DIR, load_settings, save_settings
from .monitor import Monitor

app = typer.Typer(help="Monitor sismico para Cali y el Pacifico colombiano", no_args_is_help=True)
console = Console()


def _log(level: str = "INFO") -> None:
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="%H:%M:%S",
        handlers=[RichHandler(console=console, rich_tracebacks=True, show_path=False)],
    )


def _hora(ms: int | None) -> str:
    if not ms:
        return "-"
    return (
        datetime.fromtimestamp(ms / 1000, timezone.utc)
        .astimezone()
        .strftime("%Y-%m-%d %H:%M:%S")
    )


COLOR = {"info": "dim", "aviso": "yellow", "alerta": "bold red", "critica": "bold white on red"}


@app.command()
def serve(
    host: str = "127.0.0.1",
    port: int = 8000,
    reload: bool = False,
) -> None:
    """Levanta la API + el monitoreo en vivo (lo que consume el dashboard)."""
    import uvicorn

    _log()
    console.print(f"[bold green]API en http://{host}:{port}[/]  ·  docs en /docs")
    uvicorn.run("sismo_monitor.api:app", host=host, port=port, reload=reload, log_level="info")


@app.command()
def watch(once: bool = typer.Option(False, help="Un solo ciclo y salir")) -> None:
    """Monitorea desde la terminal, sin dashboard."""
    _log()
    conn = db.connect()
    db.init(conn)
    sfx.ensure_sfx()
    monitor = Monitor(conn)

    async def run():
        if once:
            alertas = await monitor.poll_once()
            console.print(f"Ciclo completado · {len(alertas)} alertas nuevas")
        else:
            await monitor.run_forever()

    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        console.print("\n[dim]Monitoreo detenido[/]")


@app.command()
def backfill(days: int = 30) -> None:
    """Descarga el historico del catalogo USGS para las zonas configuradas."""
    _log()
    conn = db.connect()
    db.init(conn)
    monitor = Monitor(conn)
    total = asyncio.run(monitor.backfill(days))
    console.print(f"[green]Historico revisado:[/] {total} eventos de los ultimos {days} dias")


@app.command()
def alerts(zone: str = typer.Option(None), days: int = 30, limit: int = 40) -> None:
    """Muestra el historico de alertas."""
    conn = db.connect()
    db.init(conn)
    filas = db.list_alerts(conn, zone_id=zone, since_ms=db.now_ms() - days * 86400_000, limit=limit)

    tabla = Table(title=f"Alertas · ultimos {days} dias", show_lines=False)
    for col in ("Fecha local", "Nivel", "Mag", "Dist km", "MMI", "Zona", "Lugar"):
        tabla.add_column(col, overflow="fold")
    for a in filas:
        mmi = f"{geo.roman_mmi(a['mmi'])}" if a.get("mmi") else "-"
        tabla.add_row(
            _hora(a["origin_ms"]),
            f"[{COLOR.get(a['level'], '')}]{a['level'].upper()}[/]",
            f"{a['mag']:.1f}" if a["mag"] else "-",
            f"{a['distance_km']:.0f}",
            mmi,
            a["zone_name"],
            (a.get("place") or "")[:42],
        )
    console.print(tabla)


@app.command()
def events(hours: int = 72, min_mag: float = 2.5, limit: int = 30) -> None:
    """Ultimos sismos registrados en la base local."""
    conn = db.connect()
    db.init(conn)
    settings = load_settings()
    cali = next((z for z in settings.zones if z.id == "cali"), settings.zones[0])
    filas = db.list_events(conn, since_ms=db.now_ms() - hours * 3600_000, min_mag=min_mag, limit=limit)

    tabla = Table(title=f"Sismos · ultimas {hours} h")
    for col in ("Fecha local", "Mag", "Prof km", f"Dist a {cali.name}", "Lugar", "Fuentes"):
        tabla.add_column(col, overflow="fold")
    for e in filas:
        d = geo.haversine_km(cali.lat, cali.lon, e["lat"], e["lon"])
        tabla.add_row(
            _hora(e["origin_ms"]),
            f"{e['mag']:.1f}" if e["mag"] else "-",
            f"{e['depth_km']:.0f}" if e["depth_km"] is not None else "-",
            f"{d:.0f} km",
            (e.get("place") or "")[:42],
            ",".join(e.get("sources", [])),
        )
    console.print(tabla)


@app.command("sfx")
def sfx_cmd(
    level: str = typer.Argument("alerta", help="info | aviso | alerta | critica | test"),
    regenerar: bool = typer.Option(False, "--regenerar"),
    voz: bool = typer.Option(True, help="Tambien anunciar por voz"),
) -> None:
    """Genera y prueba los efectos de sonido locales."""
    rutas = sfx.ensure_sfx(force=regenerar)
    console.print(f"[dim]WAV en {SFX_DIR}[/]")
    for nombre, ruta in rutas.items():
        console.print(f"  {nombre:8s} {ruta.stat().st_size / 1024:7.1f} KB")
    sfx.play(level, blocking=True)
    if voz:
        settings = load_settings()
        sfx.speak(
            "Prueba del sistema de monitoreo sísmico. Nivel " + level,
            settings.voice_name,
            blocking=True,
        )


@app.command()
def zones() -> None:
    """Lista las zonas vigiladas y su radio."""
    settings = load_settings()
    tabla = Table(title=f"Zonas vigiladas · {CONFIG_PATH}")
    for col in ("ID", "Nombre", "Lat", "Lon", "Radio km", "Activa", "Umbrales"):
        tabla.add_column(col, overflow="fold")
    for z in settings.zones:
        tabla.add_row(
            z.id,
            z.name,
            f"{z.lat:.4f}",
            f"{z.lon:.4f}",
            f"{z.radius_km:.0f}",
            "si" if z.enabled else "no",
            str(len(z.thresholds) or f"{len(settings.default_thresholds)} (global)"),
        )
    console.print(tabla)


@app.command("add-zone")
def add_zone(id: str, nombre: str, lat: float, lon: float, radio_km: float = 300.0) -> None:
    """Agrega una zona vigilada."""
    from .config import Zone

    settings = load_settings()
    if any(z.id == id for z in settings.zones):
        console.print(f"[red]Ya existe la zona '{id}'[/]")
        raise typer.Exit(1)
    settings.zones.append(Zone(id=id, name=nombre, lat=lat, lon=lon, radius_km=radio_km))
    save_settings(settings)
    console.print(f"[green]Zona '{nombre}' agregada[/] (radio {radio_km} km)")


@app.command()
def info() -> None:
    """Rutas y estado de la instalacion."""
    console.print(f"Datos:  {DATA_DIR}")
    console.print(f"Config: {CONFIG_PATH}")
    console.print(f"SFX:    {SFX_DIR}")
    voces = sfx.available_voices()
    console.print(f"Voces en español disponibles: {', '.join(voces) if voces else 'ninguna'}")


if __name__ == "__main__":
    app()
