/**
 * src/lib/mock-data.ts
 *
 * Shared domain types + offline fallback data for the AstraShield mission UI.
 * SINGLE SOURCE OF TRUTH for the frontend data shapes and for the mappers that
 * translate the backend's golden JSON (data/golden/timeline.json) into the
 * shapes the React screens render. Imports nothing from ./api or ./socket, so
 * there is no circular dependency (api.ts and socket.ts import FROM here).
 *
 * Verified against THIS backend (server/api.py, server/realtime.py,
 * server/timeline.py) and the golden timeline.json:
 *   event(API/socket): { event_id, primary, secondary, tca_utc, miss_distance_km,
 *       relative_velocity_km_s, probability_of_collision, risk_score, rank, shap{} }
 *     -> ConjunctionEvent { id, primary, secondary, tca, missKm, pc,
 *       probability_of_collision, relative_velocity_km_s, rank, tier }
 *   sdr pass: { satellite, aos_utc, los_utc, max_elevation_deg, frequency_mhz, mode }
 *     -> GroundStation { id, band, satellite, elevation, status }
 */

export type RiskTier = "HIGH" | "MID" | "LOW"

export interface ConjunctionEvent {
  id: string
  primary: number | string
  secondary: number | string
  tca: string
  missKm: number
  pc: number
  probability_of_collision: number
  relative_velocity_km_s?: number
  rank?: number
  tier: RiskTier
  ml_estimated_pc?: number
  shap?: {
    miss_distance_km?: number
    rel_velocity_km_s?: number
    object_size?: number
  }
}

export interface Recommendation {
  event_id: string
  action: string
  maneuver_object_id: number | string
  delta_v_m_s: number
  burn_direction: string
  lead_time_hours: number
  predicted_miss_km: number
  predicted_pc: number
  rationale?: string
  confidence?: number
}

export interface GroundStation {
  id: string
  band: string
  satellite: string
  elevation: number
  status?: string
}

export interface ServiceHealth {
  name: string
  status: string
  cpu: number
  mem: number
  rps: number
}

export interface ShapFeature {
  feature: string
  value: number
  weight: number
}

export interface IngestionSource {
  name: string
  records: number
  latencyMs: number
  updated: string
  status: string
}

/* ----------------------------- raw API shapes ---------------------------- */

export interface RawApiEvent {
  event_id: string
  primary: number | string
  secondary: number | string
  tca_utc?: string
  miss_distance_km?: number
  relative_velocity_km_s?: number
  probability_of_collision?: number
  risk_score?: number
  rank?: number
  ml_estimated_pc?: number
  shap?: {
    miss_distance_km?: number
    rel_velocity_km_s?: number
    object_size?: number
  }
}

export interface RawSdrPass {
  satellite?: string
  aos_utc?: string
  los_utc?: string
  max_elevation_deg?: number
  frequency_mhz?: number
  mode?: string
}

/* ------------------------------- helpers --------------------------------- */

/**
 * Derive the CARA-style risk tier. Mirrors the dashboard thresholds:
 * Pc > 1e-4 OR miss < 1 km => HIGH; Pc > 1e-5 OR miss < 3 km => MID; else LOW.
 */
export function deriveTier(pc: number, missKm: number): RiskTier {
  if (pc > 1e-4 || missKm < 1) return "HIGH"
  if (pc > 1e-5 || missKm < 3) return "MID"
  return "LOW"
}

/** Format an ISO-8601 UTC timestamp into the compact HH:MM:SSZ the UI shows. */
export function formatTca(iso?: string): string {
  if (!iso) return "--:--:--Z"
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return iso
  const hh = String(d.getUTCHours()).padStart(2, "0")
  const mm = String(d.getUTCMinutes()).padStart(2, "0")
  const ss = String(d.getUTCSeconds()).padStart(2, "0")
  return hh + ":" + mm + ":" + ss + "Z"
}

/** Map a backend event (golden REST or live conjunction_alert) to a ConjunctionEvent. */
export function mapApiEvent(raw: RawApiEvent): ConjunctionEvent {
  const pc = Number(raw.probability_of_collision ?? 0)
  const missKm = Number(raw.miss_distance_km ?? 0)
  return {
    id: String(raw.event_id),
    primary: raw.primary,
    secondary: raw.secondary,
    tca: formatTca(raw.tca_utc),
    missKm,
    pc,
    probability_of_collision: pc,
    relative_velocity_km_s:
      raw.relative_velocity_km_s === undefined
        ? undefined
        : Number(raw.relative_velocity_km_s),
    rank: raw.rank,
    tier: deriveTier(pc, missKm),
    ml_estimated_pc: raw.ml_estimated_pc === undefined ? undefined : Number(raw.ml_estimated_pc),
    shap: raw.shap,
  }
}

const STATION_NAMES = [
  "GS-SVALBARD",
  "GS-FAIRBANKS",
  "GS-TROLL",
  "GS-DELHI",
  "GS-KOUROU",
  "GS-PERTH",
]

function bandForFrequency(freqMhz: number): string {
  if (freqMhz <= 0) return "UHF"
  if (freqMhz < 150) return "VHF"
  if (freqMhz < 450) return "UHF"
  if (freqMhz < 3000) return "S-BAND"
  return "X-BAND"
}

/**
 * Map a backend SDR pass to a GroundStation row. The backend returns passes
 * (no station/status), so we assign a station label per pass and synthesize a
 * status from peak elevation. The "TRACK" substring is what screen 10 counts
 * as an active pass (prevents a crash on g.status.includes).
 */
export function mapPassToStation(raw: RawSdrPass, idx: number): GroundStation {
  const elev = Number(raw.max_elevation_deg ?? 0)
  const status =
    elev >= 60 ? "TRACKING" : elev >= 25 ? "AOS-TRACK" : "SCHEDULED"
  const base = STATION_NAMES[idx % STATION_NAMES.length]
  const cycle = Math.floor(idx / STATION_NAMES.length)
  const id = cycle === 0 ? base : base + "-" + String(cycle + 1)
  return {
    id,
    band: bandForFrequency(Number(raw.frequency_mhz ?? 0)),
    satellite: String(raw.satellite ?? "UNKNOWN"),
    elevation: Math.round(elev * 10) / 10,
    status,
  }
}

/**
 * Coerce any recommendation-like payload into a fully-populated Recommendation.
 * Critical: the live SIMULATE_ERROR socket event (server/api.py) omits numeric
 * fields, and screens call .toFixed()/.toExponential() on them. Defaulting to
 * numbers here prevents a runtime crash in the recommendation panel.
 */
export function normalizeRecommendation(raw: Record<string, unknown>): Recommendation {
  const r = raw ?? {}
  const num = (v: unknown, d: number): number => {
    const n = Number(v)
    return Number.isFinite(n) ? n : d
  }
  const maneuverId = r.maneuver_object_id
  return {
    event_id: String(r.event_id ?? ""),
    action: String(r.action ?? "MONITOR"),
    maneuver_object_id:
      typeof maneuverId === "number" || typeof maneuverId === "string"
        ? maneuverId
        : 0,
    delta_v_m_s: num(r.delta_v_m_s, 0),
    burn_direction: String(r.burn_direction ?? "along-track"),
    lead_time_hours: num(r.lead_time_hours, 0),
    predicted_miss_km: num(r.predicted_miss_km, 0),
    predicted_pc: num(r.predicted_pc, 0),
    rationale: typeof r.rationale === "string" ? r.rationale : undefined,
    confidence: r.confidence === undefined ? undefined : num(r.confidence, 0),
  }
}

/* --------------------------- offline fallback data ----------------------- */

interface RawMockEvent {
  id: string
  primary: number
  secondary: number
  tca: string
  missKm: number
  pc: number
  relVel: number
  rank: number
}

const RAW_MOCK_EVENTS: RawMockEvent[] = [
  { id: "evt-0001", primary: 24946, secondary: 22675, tca: "11:32:07Z", missKm: 0.42, pc: 2.97e-4, relVel: 11.7, rank: 1 },
  { id: "evt-0002", primary: 25544, secondary: 39208, tca: "12:08:51Z", missKm: 2.1, pc: 4.0e-5, relVel: 9.3, rank: 2 },
  { id: "evt-0003", primary: 43013, secondary: 41335, tca: "13:44:19Z", missKm: 1.5, pc: 8.0e-6, relVel: 7.2, rank: 3 },
  { id: "evt-0004", primary: 33591, secondary: 28492, tca: "14:57:02Z", missKm: 0.66, pc: 1.8e-4, relVel: 13.1, rank: 4 },
  { id: "evt-0005", primary: 27424, secondary: 36119, tca: "16:21:38Z", missKm: 3.8, pc: 2.0e-6, relVel: 6.4, rank: 5 },
  { id: "evt-0006", primary: 40697, secondary: 44213, tca: "18:03:55Z", missKm: 4.5, pc: 9.0e-7, relVel: 5.1, rank: 6 },
]

export const conjunctionEvents: ConjunctionEvent[] = RAW_MOCK_EVENTS.map((e) => ({
  id: e.id,
  primary: e.primary,
  secondary: e.secondary,
  tca: e.tca,
  missKm: e.missKm,
  pc: e.pc,
  probability_of_collision: e.pc,
  relative_velocity_km_s: e.relVel,
  rank: e.rank,
  tier: deriveTier(e.pc, e.missKm),
}))

export const tierColor: Record<RiskTier, string> = {
  HIGH: "text-lume-red",
  MID: "text-lume-orange",
  LOW: "text-lume-lime",
}

export const shapFeatures: ShapFeature[] = [
  { feature: "miss_distance_km", value: 3.06, weight: 0.62 },
  { feature: "rel_velocity_km_s", value: 0.03, weight: 0.27 },
  { feature: "object_size", value: 0.58, weight: 0.11 },
]

export const ingestionSources: IngestionSource[] = [
  { name: "Space-Track GP", records: 36342, latencyMs: 120, updated: "00:00:14", status: "OK" },
  { name: "CelesTrak SupGP", records: 8211, latencyMs: 95, updated: "00:00:31", status: "OK" },
  { name: "NORAD TLE", records: 24946, latencyMs: 210, updated: "00:01:02", status: "OK" },
  { name: "Commercial SSA", records: 5120, latencyMs: 340, updated: "00:02:20", status: "DEGRADED" },
]

export const services: ServiceHealth[] = [
  { name: "orbit-propagator", status: "HEALTHY", cpu: 38, mem: 60, rps: 1240 },
  { name: "conjunction-screener", status: "HEALTHY", cpu: 72, mem: 55, rps: 880 },
  { name: "ml-risk-service", status: "HEALTHY", cpu: 45, mem: 74, rps: 410 },
  { name: "maneuver-planner", status: "HEALTHY", cpu: 25, mem: 40, rps: 120 },
  { name: "websocket-gateway", status: "HEALTHY", cpu: 22, mem: 34, rps: 3100 },
]

export const groundStations: GroundStation[] = [
  { id: "GS-SVALBARD", band: "VHF", satellite: "METEOR-M2", elevation: 81.5, status: "TRACKING" },
  { id: "GS-FAIRBANKS", band: "UHF", satellite: "NOAA-19", elevation: 42.0, status: "AOS-TRACK" },
  { id: "GS-TROLL", band: "S-BAND", satellite: "ISS (ZARYA)", elevation: 18.2, status: "IDLE" },
  { id: "GS-DELHI", band: "VHF", satellite: "NOAA-15", elevation: 55.7, status: "TRACKING" },
  { id: "GS-KOUROU", band: "UHF", satellite: "METEOR-M2", elevation: 8.9, status: "SCHEDULED" },
]

export interface GroundTruthSatellite {
  name: string
  id?: string
  status: string
}

export const injectedGroundTruth: GroundTruthSatellite[] = [
  { name: "Iridium-33", id: "24946", status: "INJECTED" },
  { name: "Cosmos-2251", id: "22675", status: "INJECTED" },
  { name: "Fengyun-1C debris", id: "1999-025", status: "INJECTED" },
  { name: "iridium-33-debris", status: "INJECTED" },
  { name: "cosmos-2251-debris", status: "INJECTED" },
]

