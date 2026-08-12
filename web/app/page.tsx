"use client";

import dynamic from "next/dynamic";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import AlertList from "@/components/AlertList";
import ConfigPanel from "@/components/ConfigPanel";
import { LEVEL_COLOR, LEVEL_LABEL, api, fmtHora, haceCuanto } from "@/lib/api";
import type { Alert, Health, Quake, Settings } from "@/lib/types";

// Leaflet toca el DOM, asi que el mapa solo se carga en el navegador.
const MapView = dynamic(() => import("@/components/MapView"), {
  ssr: false,
  loading: () => <div className="mapa placeholder">Cargando mapa…</div>,
});

type Tab = "alertas" | "config";

/**
 * Suena la alarma en el navegador.
 *
 * Primero intenta el WAV que el backend sintetizo (el mismo que suena por los
 * parlantes cuando corre nativo); si el navegador no lo puede reproducir, cae
 * a un pitido sintetizado en el propio navegador.
 */
function beep(level: string) {
  const audio = new Audio(`/api/sfx/${level}.wav`);
  audio.volume = 0.9;
  audio.play().catch(() => oscilador(level));
}

function oscilador(level: string) {
  try {
    const Ctx = window.AudioContext ?? (window as any).webkitAudioContext;
    const ctx = new Ctx();
    const freqs = level === "critica" ? [880, 1320, 880] : level === "alerta" ? [990, 1320] : [660];
    freqs.forEach((f, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.frequency.value = f;
      osc.type = "triangle";
      gain.gain.setValueAtTime(0.0001, ctx.currentTime + i * 0.22);
      gain.gain.exponentialRampToValueAtTime(0.25, ctx.currentTime + i * 0.22 + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + i * 0.22 + 0.2);
      osc.connect(gain).connect(ctx.destination);
      osc.start(ctx.currentTime + i * 0.22);
      osc.stop(ctx.currentTime + i * 0.22 + 0.22);
    });
    setTimeout(() => ctx.close(), 1500);
  } catch {
    /* el navegador puede bloquear audio sin interacción previa */
  }
}

export default function Page() {
  const [health, setHealth] = useState<Health | null>(null);
  const [settings, setSettings] = useState<Settings | null>(null);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [quakes, setQuakes] = useState<Quake[]>([]);

  const [tab, setTab] = useState<Tab>("alertas");
  const [zonaFiltro, setZonaFiltro] = useState<string>("");
  const [nivelFiltro, setNivelFiltro] = useState<string>("");
  const [dias, setDias] = useState<number>(90);
  const [ventanaMapa, setVentanaMapa] = useState<number>(720); // horas
  const [magMin, setMagMin] = useState<number>(2.5);

  const [conectado, setConectado] = useState(false);
  const [ultimoEvento, setUltimoEvento] = useState<number | null>(null);
  const [flash, setFlash] = useState<Alert | null>(null);
  const [focus, setFocus] = useState<[number, number, number] | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const [beepOn, setBeepOn] = useState(true);
  const beepRef = useRef(beepOn);
  beepRef.current = beepOn;

  const cargarAlertas = useCallback(async () => {
    const r = await api.alerts(dias, zonaFiltro || undefined, nivelFiltro || undefined);
    setAlerts(r.alerts);
  }, [dias, zonaFiltro, nivelFiltro]);

  const cargarEventos = useCallback(async () => {
    const r = await api.events(ventanaMapa, magMin);
    setQuakes(r.events);
  }, [ventanaMapa, magMin]);

  // Carga inicial
  useEffect(() => {
    api.config().then(setSettings).catch(console.error);
    api.health().then(setHealth).catch(console.error);
  }, []);

  useEffect(() => {
    cargarAlertas().catch(console.error);
  }, [cargarAlertas]);

  useEffect(() => {
    cargarEventos().catch(console.error);
  }, [cargarEventos]);

  // Latido del estado del monitor
  useEffect(() => {
    const t = setInterval(() => api.health().then(setHealth).catch(() => setHealth(null)), 15000);
    return () => clearInterval(t);
  }, []);

  // Stream en vivo
  useEffect(() => {
    const es = new EventSource("/api/stream");
    es.onopen = () => setConectado(true);
    es.onerror = () => setConectado(false);
    es.onmessage = (msg) => {
      const { type, data } = JSON.parse(msg.data);
      setUltimoEvento(Date.now());
      if (type === "alert") {
        setFlash(data as Alert);
        if (beepRef.current) beep((data as Alert).level);
        cargarAlertas().catch(console.error);
        setTimeout(() => setFlash(null), 25000);
      } else if (type === "event") {
        cargarEventos().catch(console.error);
      } else if (type === "config") {
        setSettings(data as Settings);
      }
    };
    return () => es.close();
  }, [cargarAlertas, cargarEventos]);

  const zonas = settings?.zones ?? [];

  const resumen = useMemo(() => {
    const r: Record<string, number> = { info: 0, aviso: 0, alerta: 0, critica: 0 };
    alerts.forEach((a) => (r[a.level] = (r[a.level] ?? 0) + 1));
    return r;
  }, [alerts]);

  const ultimaAlerta = alerts[0];

  function enfocar(lat?: number, lon?: number, cluster?: string, zoom = 9) {
    if (lat == null || lon == null) return;
    setFocus([lat, lon, zoom]);
    setSelected(cluster ?? null);
  }

  return (
    <main className="app">
      <header className="barra">
        <div className="marca">
          <span className="pulso" data-on={conectado} />
          <h1>Sismo Monitor</h1>
          <span className="sub">Cali · Pacífico colombiano</span>
        </div>

        <div className="estado">
          <span title="Fuentes consultadas">
            {settings?.sources.map((s) => s.toUpperCase()).join(" · ") ?? "—"}
          </span>
          <span>·</span>
          <span title="Último ciclo de consulta">
            {health?.stats.last_poll_ms ? `sondeo ${haceCuanto(health.stats.last_poll_ms)}` : "sin sondeo"}
          </span>
          <span>·</span>
          <span>cada {settings?.poll_seconds ?? "?"} s</span>
          {ultimoEvento && (
            <>
              <span>·</span>
              <span className="dim">stream {haceCuanto(ultimoEvento)}</span>
            </>
          )}
        </div>

        <div className="acciones">
          <button className={beepOn ? "chip on" : "chip"} onClick={() => setBeepOn(!beepOn)}>
            {beepOn ? "🔔 pitido web" : "🔕 pitido web"}
          </button>
          <button className="chip" onClick={() => api.testSound("alerta")}>
            probar alerta
          </button>
          <button
            className="chip"
            onClick={async () => {
              await api.pollNow();
              await Promise.all([cargarAlertas(), cargarEventos()]);
            }}
          >
            sondear ahora
          </button>
        </div>
      </header>

      {flash && (
        <div className="flash" style={{ background: LEVEL_COLOR[flash.level] }}>
          <strong>{LEVEL_LABEL[flash.level].toUpperCase()}</strong>
          <span>
            M {flash.mag?.toFixed(1)} · {Math.round(flash.distance_km)} km de {flash.zone_name} ·{" "}
            {flash.place}
          </span>
          <button onClick={() => enfocar(flash.lat, flash.lon, flash.cluster_id, 8)}>ver en mapa</button>
          <button onClick={() => setFlash(null)}>cerrar</button>
        </div>
      )}

      <div className="cuerpo">
        <aside className="panel">
          <div className="tarjetas">
            {(["critica", "alerta", "aviso", "info"] as const).map((n) => (
              <button
                key={n}
                className={`tarjeta ${nivelFiltro === n ? "on" : ""}`}
                style={{ borderColor: LEVEL_COLOR[n] }}
                onClick={() => setNivelFiltro(nivelFiltro === n ? "" : n)}
              >
                <span className="num" style={{ color: LEVEL_COLOR[n] }}>
                  {resumen[n] ?? 0}
                </span>
                <span className="etq">{LEVEL_LABEL[n]}</span>
              </button>
            ))}
          </div>

          {ultimaAlerta && (
            <div className="ultima" onClick={() => enfocar(ultimaAlerta.lat, ultimaAlerta.lon, ultimaAlerta.cluster_id)}>
              <div className="ultima-tag">Última alerta · {haceCuanto(ultimaAlerta.origin_ms)}</div>
              <div className="ultima-mag" style={{ color: LEVEL_COLOR[ultimaAlerta.level] }}>
                M {ultimaAlerta.mag?.toFixed(1)}
              </div>
              <div className="ultima-lugar">{ultimaAlerta.place}</div>
              <div className="ultima-meta">
                {Math.round(ultimaAlerta.distance_km)} km de {ultimaAlerta.zone_name.split("(")[0]} ·{" "}
                intensidad estimada {ultimaAlerta.mmi_roman ?? "?"} · {fmtHora(ultimaAlerta.origin_ms)}
              </div>
            </div>
          )}

          <nav className="tabs">
            {(["alertas", "config"] as Tab[]).map((t) => (
              <button key={t} className={tab === t ? "tab on" : "tab"} onClick={() => setTab(t)}>
                {t === "alertas" ? "Alertas" : "Configuración"}
              </button>
            ))}
          </nav>

          {tab === "alertas" && (
            <>
              <div className="filtros">
                <select value={zonaFiltro} onChange={(e) => setZonaFiltro(e.target.value)}>
                  <option value="">Todas las zonas</option>
                  {zonas.map((z) => (
                    <option key={z.id} value={z.id}>
                      {z.name}
                    </option>
                  ))}
                </select>
                <select value={dias} onChange={(e) => setDias(Number(e.target.value))}>
                  {[1, 7, 30, 90, 365, 3650].map((d) => (
                    <option key={d} value={d}>
                      {d === 1 ? "24 horas" : d >= 365 ? `${Math.round(d / 365)} año(s)` : `${d} días`}
                    </option>
                  ))}
                </select>
              </div>
              <AlertList
                alerts={alerts}
                selectedId={selected}
                onFocus={(a) => enfocar(a.lat, a.lon, a.cluster_id)}
                onAck={async (a) => {
                  await api.ack(a.id);
                  cargarAlertas();
                }}
              />
            </>
          )}

          {tab === "config" && settings && (
            <ConfigPanel
              settings={settings}
              onSaved={(s) => {
                setSettings(s);
                cargarAlertas();
                cargarEventos();
              }}
            />
          )}
        </aside>

        <section className="mapa-col">
          <div className="mapa-barra">
            <label>
              Ventana
              <select value={ventanaMapa} onChange={(e) => setVentanaMapa(Number(e.target.value))}>
                <option value={24}>24 h</option>
                <option value={168}>7 días</option>
                <option value={720}>30 días</option>
                <option value={2160}>90 días</option>
                <option value={8760}>1 año</option>
              </select>
            </label>
            <label>
              Mag ≥
              <select value={magMin} onChange={(e) => setMagMin(Number(e.target.value))}>
                {[0, 2.5, 3, 4, 5, 6].map((m) => (
                  <option key={m} value={m}>
                    {m || "todo"}
                  </option>
                ))}
              </select>
            </label>
            <span className="conteo">{quakes.length} sismos</span>
            <div className="leyenda">
              {[
                ["< 4", "#58a6ff"],
                ["4–5", "#3fb950"],
                ["5–6", "#e3b341"],
                ["6–7", "#f0883e"],
                ["7+", "#f85149"],
              ].map(([t, c]) => (
                <span key={t}>
                  <i style={{ background: c }} />
                  {t}
                </span>
              ))}
            </div>
          </div>
          <MapView
            quakes={quakes}
            zones={zonas}
            focus={focus}
            selectedId={selected}
            onSelect={(q) => setSelected(q.cluster_id)}
          />
        </section>
      </div>
    </main>
  );
}
