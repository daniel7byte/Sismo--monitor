export type Level = "info" | "aviso" | "alerta" | "critica";

export interface Zone {
  id: string;
  name: string;
  lat: number;
  lon: number;
  radius_km: number;
  enabled: boolean;
  thresholds: Threshold[];
}

export interface Threshold {
  radius_km: number;
  min_mag: number;
  level: Level;
}

export interface Settings {
  zones: Zone[];
  default_thresholds: Threshold[];
  poll_seconds: number;
  min_mag_catalog: number;
  sources: string[];
  sound_enabled: boolean;
  voice_enabled: boolean;
  voice_name: string;
  min_level_to_sound: Level;
  backfill_days: number;
}

export interface Quake {
  cluster_id: string;
  event_key: string;
  source: string;
  sources?: string[];
  origin_ms: number;
  mag: number | null;
  mag_type: string | null;
  place: string | null;
  lat: number;
  lon: number;
  depth_km: number | null;
  status: string | null;
  url: string | null;
  distances?: Record<string, number>;
}

export interface Alert {
  id: number;
  event_key: string;
  cluster_id: string;
  zone_id: string;
  zone_name: string;
  level: Level;
  mag: number | null;
  distance_km: number;
  mmi: number | null;
  mmi_roman?: string;
  mmi_label?: string;
  s_wave_eta_s: number | null;
  origin_ms: number;
  detected_ms: number;
  latency_s: number | null;
  place: string | null;
  acknowledged: number;
  lat?: number;
  lon?: number;
  depth_km?: number | null;
  url?: string | null;
}

export interface Health {
  ok: boolean;
  zones: number;
  poll_seconds: number;
  server_ms: number;
  stats: {
    started_at: number;
    last_poll_ms: number | null;
    polls: number;
    events_seen: number;
    alerts_raised: number;
    running: boolean;
    sources: Record<
      string,
      { ok: number; error: number; last_error: string | null; last_ok_ms: number | null }
    >;
  };
}
