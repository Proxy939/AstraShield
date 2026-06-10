/**
 * src/lib/api.ts
 *
 * REST client for the AstraShield Flask backend (server/api.py).
 * All requests use same-origin RELATIVE paths so they work both behind the
 * Vite dev proxy (vite.config.ts: /api -> 127.0.0.1:5000) and in production
 * (Flask serves the built SPA from web/dist and the API from the same origin).
 *
 * Every call degrades gracefully: on any network/parse error it returns an
 * empty list / null so the screens fall back to offline mock data instead of
 * throwing.
 */
import {
  mapPassToStation,
  normalizeRecommendation,
  type GroundStation,
  type Recommendation,
  type RawSdrPass,
  type ServiceHealth,
} from "@/lib/mock-data"

export type { ServiceHealth } from "@/lib/mock-data"

export interface CatalogObject {
  norad_id: number
  name: string
  object_type: string
  tle_line1: string
  tle_line2: string
}

/**
 * Normalized health payload. The backend GET /api/health returns
 * num_catalog / num_events (from get_timeline_summary in server/timeline.py),
 * but the screens read total_objects / total_events, so fetchHealth() maps
 * them here. Without this mapping health.total_objects is undefined and
 * .toLocaleString() throws.
 */
export interface HealthStatus {
  status?: string
  phase?: string
  total_objects: number
  total_events: number
  total_recommendations?: number
  total_sdr_passes?: number
  services?: ServiceHealth[]
}

export interface SimulateManeuverBody {
  event_id: string
  maneuver_object_id?: number
  delta_v_m_s?: number
  burn_direction?: string
  lead_time_hours?: number
}

export interface SimulateResponse {
  status: string
  message?: string
  event_id?: string
  error?: string
}

async function getJson(path: string): Promise<unknown> {
  const res = await fetch(path, { headers: { Accept: "application/json" } })
  if (!res.ok) throw new Error("HTTP " + res.status)
  return res.json()
}

/** GET /api/recommendations -> normalized Recommendation[]. */
export async function fetchRecommendations(): Promise<Recommendation[]> {
  try {
    const data = await getJson("/api/recommendations")
    if (!Array.isArray(data)) return []
    return data.map((r) => normalizeRecommendation(r as Record<string, unknown>))
  } catch {
    return []
  }
}

/** GET /api/catalog -> CatalogObject[] (shape already matches the golden data). */
export async function fetchCatalogObjects(): Promise<CatalogObject[]> {
  try {
    const data = await getJson("/api/catalog")
    return Array.isArray(data) ? (data as CatalogObject[]) : []
  } catch {
    return []
  }
}

/** GET /api/health -> normalized HealthStatus, or null on failure. */
export async function fetchHealth(): Promise<HealthStatus | null> {
  try {
    const d = (await getJson("/api/health")) as Record<string, unknown>
    const num = (v: unknown, fallback: number): number => {
      const n = Number(v)
      return Number.isFinite(n) ? n : fallback
    }
    return {
      status: typeof d.status === "string" ? d.status : undefined,
      phase: d.phase === undefined ? undefined : String(d.phase),
      total_objects: num(d.num_catalog ?? d.total_objects, 0),
      total_events: num(d.num_events ?? d.total_events, 0),
      total_recommendations: num(d.num_recommendations ?? d.total_recommendations, 0),
      total_sdr_passes: num(d.num_sdr_passes ?? d.total_sdr_passes, 0),
      services: Array.isArray(d.services)
        ? (d.services as ServiceHealth[])
        : undefined,
    }
  } catch {
    return null
  }
}

/** GET /api/sdr/passes -> GroundStation[] (passes transformed into station rows). */
export async function fetchSdrPasses(): Promise<GroundStation[]> {
  try {
    const data = await getJson("/api/sdr/passes")
    if (!Array.isArray(data)) return []
    return data.map((p, i) => mapPassToStation(p as RawSdrPass, i))
  } catch {
    return []
  }
}

/**
 * POST /api/simulate_maneuver. The backend accepts the request (202 Accepted)
 * and pushes the actual result later via the Socket.IO "recommendation" event,
 * so callers should also subscribe with useLiveRecommendation().
 * Requires event_id (the backend returns 400 without it); send selectedEvent.id
 * which the mapper guarantees equals the backend event_id.
 */
export async function simulateManeuver(
  body: SimulateManeuverBody,
): Promise<SimulateResponse> {
  try {
    const res = await fetch("/api/simulate_maneuver", {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(body),
    })
    const data = (await res.json().catch(() => ({}))) as Record<string, unknown>
    if (!res.ok) {
      return {
        status: "error",
        error:
          typeof data.error === "string" ? data.error : "HTTP " + res.status,
        event_id: body.event_id,
      }
    }
    return {
      status: typeof data.status === "string" ? data.status : "accepted",
      message: typeof data.message === "string" ? data.message : undefined,
      event_id:
        typeof data.event_id === "string" ? data.event_id : body.event_id,
    }
  } catch (err) {
    return { status: "error", error: String(err), event_id: body.event_id }
  }
}
