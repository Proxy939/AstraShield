/**
 * src/lib/socket.ts
 *
 * Socket.IO client + React hooks for the AstraShield live feed.
 * Uses a single shared, same-origin connection (no hard-coded host) so it works
 * BOTH behind the Vite dev proxy (vite.config.ts: /socket.io with ws:true ->
 * 127.0.0.1:5000) and in production where Flask-SocketIO serves the same origin.
 *
 * Backend emit contract (verified in server/realtime.py):
 *   on connect:  "state_summary", "conjunction_snapshot" (Array<event>[:50]),
 *                "recommendation_snapshot" (Array), "sdr_pass_snapshot", "clock"
 *   replay loop: "conjunction_alert" (single event), "recommendation" (single),
 *                "sdr_pass" (single), "state_summary", "clock"
 *   on simulate: "recommendation" (action SIMULATED or SIMULATE_ERROR)
 */
import { useEffect, useState } from "react"
import { io, type Socket } from "socket.io-client"
import {
  mapApiEvent,
  normalizeRecommendation,
  type ConjunctionEvent,
  type RawApiEvent,
  type Recommendation,
} from "@/lib/mock-data"

let sharedSocket: Socket | null = null

/** Lazily create (once) and return the shared same-origin Socket.IO client. */
export function getSocket(): Socket {
  if (!sharedSocket) {
    sharedSocket = io({
      path: "/socket.io",
      transports: ["websocket", "polling"],
      autoConnect: true,
      reconnection: true,
    })
  }
  return sharedSocket
}

function byRiskDescending(a: ConjunctionEvent, b: ConjunctionEvent): number {
  return b.probability_of_collision - a.probability_of_collision
}

/**
 * Subscribe to live conjunction events. Returns `fallback` (offline mock) until
 * the first live payload arrives, then returns the live, de-duplicated list
 * sorted by collision probability (highest risk first).
 * Listens to BOTH the on-connect snapshot (array) and the replay alerts (single).
 */
export function useLiveEvents(fallback: ConjunctionEvent[]): ConjunctionEvent[] {
  const [live, setLive] = useState<ConjunctionEvent[] | null>(null)

  useEffect(() => {
    const socket = getSocket()

    const onSnapshot = (raw: unknown) => {
      if (!Array.isArray(raw) || raw.length === 0) return
      const mapped = raw.map((r) => mapApiEvent(r as RawApiEvent))
      mapped.sort(byRiskDescending)
      setLive(mapped)
    }

    const onAlert = (raw: unknown) => {
      if (!raw || typeof raw !== "object") return
      const mapped = mapApiEvent(raw as RawApiEvent)
      setLive((prev) => {
        const next = prev ? prev.slice() : []
        const idx = next.findIndex((e) => e.id === mapped.id)
        if (idx >= 0) next[idx] = mapped
        else next.push(mapped)
        next.sort(byRiskDescending)
        return next
      })
    }

    socket.on("conjunction_snapshot", onSnapshot)
    socket.on("conjunction_alert", onAlert)
    return () => {
      socket.off("conjunction_snapshot", onSnapshot)
      socket.off("conjunction_alert", onAlert)
    }
  }, [])

  return live ?? fallback
}

/**
 * Subscribe to the latest live recommendation (from the golden replay or from a
 * POST /api/simulate_maneuver result). Always returns a fully-populated object
 * (or null) via normalizeRecommendation, so callers can safely call
 * .toFixed()/.toExponential() even on a SIMULATE_ERROR payload.
 */
export function useLiveRecommendation(): Recommendation | null {
  const [rec, setRec] = useState<Recommendation | null>(null)

  useEffect(() => {
    const socket = getSocket()
    const onRecommendation = (raw: unknown) => {
      if (!raw || typeof raw !== "object") return
      setRec(normalizeRecommendation(raw as Record<string, unknown>))
    }
    socket.on("recommendation", onRecommendation)
    return () => {
      socket.off("recommendation", onRecommendation)
    }
  }, [])

  return rec
}
