import type { Alert, Health, Quake, Settings } from "./types";

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    cache: "no-store",
  });
  if (!r.ok) throw new Error(`${r.status} ${r.statusText} en ${path}`);
  return (await r.json()) as T;
}

export const api = {
  health: () => req<Health>("/api/health"),

  events: (hours = 168, minMag?: number) =>
    req<{ count: number; events: Quake[] }>(
      `/api/events?hours=${hours}${minMag != null ? `&min_mag=${minMag}` : ""}&limit=1000`,
    ),

  alerts: (days = 365, zoneId?: string, level?: string) =>
    req<{ count: number; summary: Record<string, number>; alerts: Alert[] }>(
      `/api/alerts?days=${days}&limit=1000` +
        (zoneId ? `&zone_id=${encodeURIComponent(zoneId)}` : "") +
        (level ? `&level=${level}` : ""),
    ),

  ack: (id: number) => req<{ ok: boolean }>(`/api/alerts/${id}/ack`, { method: "POST" }),

  config: () => req<Settings>("/api/config"),

  saveConfig: (settings: Settings) =>
    req<{ ok: boolean }>("/api/config", { method: "PUT", body: JSON.stringify(settings) }),

  testSound: (level = "alerta") =>
    req<{ ok: boolean }>(`/api/test-sound?level=${level}`, { method: "POST" }),

  pollNow: () => req<{ ok: boolean; new_alerts: number }>("/api/poll-now", { method: "POST" }),

  backfill: (days = 365) =>
    req<{ ok: boolean; reviewed: number }>(`/api/backfill?days=${days}`, { method: "POST" }),
};

export const LEVEL_COLOR: Record<string, string> = {
  info: "#5b8def",
  aviso: "#e3b341",
  alerta: "#f0883e",
  critica: "#f85149",
};

export const LEVEL_LABEL: Record<string, string> = {
  info: "Info",
  aviso: "Aviso",
  alerta: "Alerta",
  critica: "Crítica",
};

export function magColor(mag: number | null): string {
  if (mag == null) return "#8b949e";
  if (mag >= 7) return "#f85149";
  if (mag >= 6) return "#f0883e";
  if (mag >= 5) return "#e3b341";
  if (mag >= 4) return "#3fb950";
  return "#58a6ff";
}

export function fmtHora(ms: number): string {
  return new Date(ms).toLocaleString("es-CO", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  });
}

export function haceCuanto(ms: number): string {
  const s = Math.max(0, (Date.now() - ms) / 1000);
  if (s < 60) return `hace ${Math.floor(s)} s`;
  if (s < 3600) return `hace ${Math.floor(s / 60)} min`;
  if (s < 86400) return `hace ${Math.floor(s / 3600)} h`;
  return `hace ${Math.floor(s / 86400)} d`;
}
