"use client";

import { Circle, CircleMarker, MapContainer, Popup, TileLayer, Tooltip, useMap } from "react-leaflet";
import { useEffect, useState } from "react";
import "leaflet/dist/leaflet.css";
import type { Quake, Zone } from "@/lib/types";
import { fmtHora, magColor } from "@/lib/api";

// Mapas base gratuitos y sin API key.
const BASEMAPS = {
  oscuro: {
    url: "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png",
    attr: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/attributions">CARTO</a>',
  },
  calles: {
    url: "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
    attr: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
  },
  relieve: {
    url: "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png",
    attr: '&copy; <a href="https://opentopomap.org">OpenTopoMap</a> (CC-BY-SA)',
  },
} as const;

export type BaseKey = keyof typeof BASEMAPS;

function radioPorMagnitud(mag: number | null): number {
  if (mag == null) return 4;
  return Math.max(4, Math.pow(1.6, mag) * 0.9);
}

function Recentrar({ target }: { target: [number, number, number] | null }) {
  const map = useMap();
  useEffect(() => {
    if (target) map.flyTo([target[0], target[1]], target[2], { duration: 0.8 });
  }, [target, map]);
  return null;
}

export default function MapView({
  quakes,
  zones,
  focus,
  onSelect,
  selectedId,
}: {
  quakes: Quake[];
  zones: Zone[];
  focus: [number, number, number] | null;
  onSelect?: (q: Quake) => void;
  selectedId?: string | null;
}) {
  const [base, setBase] = useState<BaseKey>("oscuro");
  const ahora = Date.now();

  return (
    <div className="mapa-wrap">
      <div className="mapa-controles">
        {(Object.keys(BASEMAPS) as BaseKey[]).map((k) => (
          <button key={k} className={base === k ? "chip on" : "chip"} onClick={() => setBase(k)}>
            {k}
          </button>
        ))}
      </div>

      <MapContainer center={[3.8, -76.6]} zoom={7} className="mapa" preferCanvas>
        <TileLayer
          key={base}
          url={BASEMAPS[base].url}
          attribution={BASEMAPS[base].attr}
          maxZoom={18}
        />
        <Recentrar target={focus} />

        {/* Radios de vigilancia configurados */}
        {zones
          .filter((z) => z.enabled)
          .map((z) => (
            <Circle
              key={z.id}
              center={[z.lat, z.lon]}
              radius={z.radius_km * 1000}
              pathOptions={{ color: "#2f81f7", weight: 1.2, fillOpacity: 0.04, dashArray: "6 6" }}
            >
              <Tooltip sticky>
                {z.name} · radio {z.radius_km} km
              </Tooltip>
            </Circle>
          ))}

        {zones
          .filter((z) => z.enabled)
          .map((z) => (
            <CircleMarker
              key={`c-${z.id}`}
              center={[z.lat, z.lon]}
              radius={5}
              pathOptions={{ color: "#fff", fillColor: "#2f81f7", fillOpacity: 1, weight: 2 }}
            >
              <Tooltip permanent direction="right" offset={[8, 0]} className="etiqueta-zona">
                {z.name.split("(")[0].trim()}
              </Tooltip>
            </CircleMarker>
          ))}

        {/* Sismos: tamaño por magnitud, opacidad por antigüedad */}
        {quakes.map((q) => {
          const horas = (ahora - q.origin_ms) / 3_600_000;
          const frescura = Math.max(0.22, 1 - horas / (24 * 14));
          const activo = selectedId === q.cluster_id;
          return (
            <CircleMarker
              key={q.cluster_id}
              center={[q.lat, q.lon]}
              radius={radioPorMagnitud(q.mag)}
              pathOptions={{
                color: activo ? "#ffffff" : magColor(q.mag),
                fillColor: magColor(q.mag),
                fillOpacity: frescura * 0.65,
                weight: activo ? 3 : 1,
              }}
              eventHandlers={{ click: () => onSelect?.(q) }}
            >
              <Popup>
                <div className="popup">
                  <strong style={{ color: magColor(q.mag) }}>
                    M {q.mag?.toFixed(1) ?? "?"} {q.mag_type ? `(${q.mag_type})` : ""}
                  </strong>
                  <div>{q.place ?? "sin ubicación"}</div>
                  <div>{fmtHora(q.origin_ms)}</div>
                  <div>Profundidad: {q.depth_km?.toFixed(0) ?? "?"} km</div>
                  {q.distances && (
                    <div className="popup-dist">
                      {Object.entries(q.distances).map(([z, d]) => (
                        <div key={z}>
                          {z}: {d} km
                        </div>
                      ))}
                    </div>
                  )}
                  <div className="popup-src">
                    {(q.sources ?? [q.source]).join(" · ")} · {q.status ?? "?"}
                  </div>
                  {q.url && (
                    <a href={q.url} target="_blank" rel="noreferrer">
                      Ver detalle oficial
                    </a>
                  )}
                </div>
              </Popup>
            </CircleMarker>
          );
        })}
      </MapContainer>
    </div>
  );
}
