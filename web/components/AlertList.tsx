"use client";

import type { Alert } from "@/lib/types";
import { LEVEL_COLOR, LEVEL_LABEL, fmtHora, haceCuanto } from "@/lib/api";

export default function AlertList({
  alerts,
  onFocus,
  onAck,
  selectedId,
}: {
  alerts: Alert[];
  onFocus: (a: Alert) => void;
  onAck: (a: Alert) => void;
  selectedId?: string | null;
}) {
  if (alerts.length === 0) {
    return <p className="vacio">Sin alertas con los filtros actuales.</p>;
  }

  return (
    <ul className="lista">
      {alerts.map((a) => (
        <li
          key={a.id}
          className={`alerta ${selectedId === a.cluster_id ? "sel" : ""} ${a.acknowledged ? "ack" : ""}`}
          style={{ borderLeftColor: LEVEL_COLOR[a.level] }}
          onClick={() => onFocus(a)}
        >
          <div className="alerta-top">
            <span className="badge" style={{ background: LEVEL_COLOR[a.level] }}>
              {LEVEL_LABEL[a.level]}
            </span>
            <span className="mag">M {a.mag?.toFixed(1) ?? "?"}</span>
            <span className="dist">{Math.round(a.distance_km)} km</span>
            {a.mmi_roman && (
              <span className="mmi" title={`Intensidad estimada: ${a.mmi_label}`}>
                {a.mmi_roman}
              </span>
            )}
            <span className="cuando">{haceCuanto(a.origin_ms)}</span>
          </div>
          <div className="alerta-lugar">{a.place ?? "sin ubicación"}</div>
          <div className="alerta-meta">
            <span>{a.zone_name}</span>
            <span>·</span>
            <span>{fmtHora(a.origin_ms)}</span>
            {a.depth_km != null && (
              <>
                <span>·</span>
                <span>{a.depth_km.toFixed(0)} km prof.</span>
              </>
            )}
            {a.latency_s != null && a.latency_s > 0 && a.latency_s < 3600 && (
              <>
                <span>·</span>
                <span title="Tiempo entre el origen del sismo y su detección por el monitor">
                  detectado +{Math.round(a.latency_s)} s
                </span>
              </>
            )}
          </div>
          <div className="alerta-acciones">
            {!a.acknowledged && (
              <button
                className="mini"
                onClick={(e) => {
                  e.stopPropagation();
                  onAck(a);
                }}
              >
                Marcar visto
              </button>
            )}
            {a.url && (
              <a className="mini" href={a.url} target="_blank" rel="noreferrer" onClick={(e) => e.stopPropagation()}>
                Fuente oficial
              </a>
            )}
          </div>
        </li>
      ))}
    </ul>
  );
}
