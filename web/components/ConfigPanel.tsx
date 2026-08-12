"use client";

import { useState } from "react";
import type { Settings, Zone } from "@/lib/types";
import { api } from "@/lib/api";

const NIVELES = ["info", "aviso", "alerta", "critica"] as const;

export default function ConfigPanel({
  settings,
  onSaved,
}: {
  settings: Settings;
  onSaved: (s: Settings) => void;
}) {
  const [borrador, setBorrador] = useState<Settings>(structuredClone(settings));
  const [guardando, setGuardando] = useState(false);
  const [mensaje, setMensaje] = useState("");

  function actualizarZona(id: string, cambios: Partial<Zone>) {
    setBorrador({
      ...borrador,
      zones: borrador.zones.map((z) => (z.id === id ? { ...z, ...cambios } : z)),
    });
  }

  async function guardar() {
    setGuardando(true);
    try {
      await api.saveConfig(borrador);
      onSaved(borrador);
      setMensaje("Configuración aplicada al monitor");
      setTimeout(() => setMensaje(""), 3000);
    } catch (err) {
      setMensaje(`Error: ${(err as Error).message}`);
    } finally {
      setGuardando(false);
    }
  }

  function agregarZona() {
    const n = borrador.zones.length + 1;
    setBorrador({
      ...borrador,
      zones: [
        ...borrador.zones,
        {
          id: `zona-${n}-${Math.random().toString(36).slice(2, 6)}`,
          name: `Zona ${n}`,
          lat: 3.4516,
          lon: -76.532,
          radius_km: 300,
          enabled: true,
          thresholds: [],
        },
      ],
    });
  }

  return (
    <div className="config">
      <section>
        <h3>Zonas y radios</h3>
        {borrador.zones.map((z) => (
          <div key={z.id} className="zona-card">
            <div className="zona-head">
              <input
                className="zona-nombre"
                value={z.name}
                onChange={(e) => actualizarZona(z.id, { name: e.target.value })}
              />
              <label className="sw">
                <input
                  type="checkbox"
                  checked={z.enabled}
                  onChange={(e) => actualizarZona(z.id, { enabled: e.target.checked })}
                />
                <span>{z.enabled ? "activa" : "pausada"}</span>
              </label>
              <button
                className="mini borrar"
                onClick={() =>
                  setBorrador({ ...borrador, zones: borrador.zones.filter((x) => x.id !== z.id) })
                }
              >
                Quitar
              </button>
            </div>
            <div className="zona-grid">
              <label>
                Latitud
                <input
                  type="number"
                  step="0.0001"
                  value={z.lat}
                  onChange={(e) => actualizarZona(z.id, { lat: Number(e.target.value) })}
                />
              </label>
              <label>
                Longitud
                <input
                  type="number"
                  step="0.0001"
                  value={z.lon}
                  onChange={(e) => actualizarZona(z.id, { lon: Number(e.target.value) })}
                />
              </label>
              <label>
                Radio (km)
                <input
                  type="number"
                  min={10}
                  max={3000}
                  step={10}
                  value={z.radius_km}
                  onChange={(e) => actualizarZona(z.id, { radius_km: Number(e.target.value) })}
                />
              </label>
            </div>
            <input
              className="rango"
              type="range"
              min={25}
              max={1500}
              step={25}
              value={z.radius_km}
              onChange={(e) => actualizarZona(z.id, { radius_km: Number(e.target.value) })}
            />
          </div>
        ))}
        <button className="mini" onClick={agregarZona}>
          + Agregar zona
        </button>
      </section>

      <section>
        <h3>Monitoreo</h3>
        <div className="zona-grid">
          <label>
            Consulta cada (s)
            <input
              type="number"
              min={10}
              max={600}
              value={borrador.poll_seconds}
              onChange={(e) => setBorrador({ ...borrador, poll_seconds: Number(e.target.value) })}
            />
          </label>
          <label>
            Magnitud mínima
            <input
              type="number"
              step="0.1"
              min={0}
              max={8}
              value={borrador.min_mag_catalog}
              onChange={(e) => setBorrador({ ...borrador, min_mag_catalog: Number(e.target.value) })}
            />
          </label>
          <label>
            Sonar desde
            <select
              value={borrador.min_level_to_sound}
              onChange={(e) =>
                setBorrador({ ...borrador, min_level_to_sound: e.target.value as Settings["min_level_to_sound"] })
              }
            >
              {NIVELES.map((n) => (
                <option key={n} value={n}>
                  {n}
                </option>
              ))}
            </select>
          </label>
        </div>
        <div className="fuentes">
          {["usgs", "emsc", "geofon"].map((f) => (
            <label key={f} className="sw">
              <input
                type="checkbox"
                checked={borrador.sources.includes(f)}
                onChange={(e) =>
                  setBorrador({
                    ...borrador,
                    sources: e.target.checked
                      ? [...borrador.sources, f]
                      : borrador.sources.filter((x) => x !== f),
                  })
                }
              />
              <span>{f.toUpperCase()}</span>
            </label>
          ))}
        </div>
      </section>

      <section>
        <h3>Sonido</h3>
        <div className="fuentes">
          <label className="sw">
            <input
              type="checkbox"
              checked={borrador.sound_enabled}
              onChange={(e) => setBorrador({ ...borrador, sound_enabled: e.target.checked })}
            />
            <span>Efectos de sonido</span>
          </label>
          <label className="sw">
            <input
              type="checkbox"
              checked={borrador.voice_enabled}
              onChange={(e) => setBorrador({ ...borrador, voice_enabled: e.target.checked })}
            />
            <span>Anuncio por voz</span>
          </label>
        </div>
        <label>
          Voz del sistema
          <input
            value={borrador.voice_name}
            onChange={(e) => setBorrador({ ...borrador, voice_name: e.target.value })}
          />
        </label>
        <div className="fuentes">
          {NIVELES.map((n) => (
            <button key={n} className="mini" onClick={() => api.testSound(n)}>
              probar {n}
            </button>
          ))}
        </div>
      </section>

      <section>
        <h3>Umbrales por defecto</h3>
        <p className="ayuda">
          Dentro del radio indicado, una magnitud igual o mayor dispara ese nivel. Las zonas con
          umbrales propios (como Chocó) ignoran esta tabla.
        </p>
        <table className="tabla-umbrales">
          <thead>
            <tr>
              <th>Radio km</th>
              <th>Mag ≥</th>
              <th>Nivel</th>
            </tr>
          </thead>
          <tbody>
            {borrador.default_thresholds.map((t, i) => (
              <tr key={i}>
                <td>
                  <input
                    type="number"
                    value={t.radius_km}
                    onChange={(e) => {
                      const arr = [...borrador.default_thresholds];
                      arr[i] = { ...t, radius_km: Number(e.target.value) };
                      setBorrador({ ...borrador, default_thresholds: arr });
                    }}
                  />
                </td>
                <td>
                  <input
                    type="number"
                    step="0.1"
                    value={t.min_mag}
                    onChange={(e) => {
                      const arr = [...borrador.default_thresholds];
                      arr[i] = { ...t, min_mag: Number(e.target.value) };
                      setBorrador({ ...borrador, default_thresholds: arr });
                    }}
                  />
                </td>
                <td>
                  <select
                    value={t.level}
                    onChange={(e) => {
                      const arr = [...borrador.default_thresholds];
                      arr[i] = { ...t, level: e.target.value as (typeof NIVELES)[number] };
                      setBorrador({ ...borrador, default_thresholds: arr });
                    }}
                  >
                    {NIVELES.map((n) => (
                      <option key={n} value={n}>
                        {n}
                      </option>
                    ))}
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <div className="config-pie">
        <button className="primario" disabled={guardando} onClick={guardar}>
          {guardando ? "Guardando…" : "Guardar y aplicar"}
        </button>
        <button className="mini" onClick={() => setBorrador(structuredClone(settings))}>
          Descartar cambios
        </button>
        {mensaje && <span className="ok">{mensaje}</span>}
      </div>
    </div>
  );
}
