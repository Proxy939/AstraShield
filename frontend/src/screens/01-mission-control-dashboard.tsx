"use client"
/**
 * SCREEN 01 - Mission Control Dashboard
 * Full-bleed interactive Earth in the center, glass telemetry panels docked
 * left/right, conjunction alert + legend along the bottom. Mirrors the live
 * AstraShield face. The globe is drag-to-rotate / scroll-to-zoom.
 */
import * as React from "react"
import { Play, Pause, StepForward, RotateCcw, Sparkles, Loader2 } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
import { EarthGlobe } from "@/components/mission/EarthGlobe"
import { RiskBadge } from "@/components/mission/widgets"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { ScrollArea } from "@/components/ui/scroll-area"
import { conjunctionEvents as mockEvents, shapFeatures, tierColor, type Recommendation, type RiskTier } from "@/lib/mock-data"
import { useLiveEvents, useLiveRecommendation } from "@/lib/socket"
import { fetchRecommendations, simulateManeuver } from "@/lib/api"
import { useDemo } from "@/lib/demo"

function TopActions() {
  const { status, controls } = useDemo()
  const running = status === "running"
  return (
    <>
      <Button size="sm" variant="outline" onClick={() => controls.toggle()}><Play className="h-3.5 w-3.5" /> {running ? "RESUME" : "PLAY"}</Button>
      <Button size="sm" variant="outline" onClick={() => controls.pause()}><Pause className="h-3.5 w-3.5" /> PAUSE</Button>
      <Button size="sm" variant="outline" onClick={() => controls.next()}><StepForward className="h-3.5 w-3.5" /> STEP</Button>
      <Button size="sm" variant="outline" onClick={() => controls.stop()}><RotateCcw className="h-3.5 w-3.5" /> RESET</Button>
      <Button size="sm" variant="lume" onClick={() => controls.start()}><Sparkles className="h-3.5 w-3.5" /> DEMO</Button>
    </>
  )
}

export default function MissionControlDashboard() {
  const liveEvents = useLiveEvents(mockEvents)
  const liveRec = useLiveRecommendation()
  
  const [selectedEventId, setSelectedEventId] = React.useState<string | null>(null)
  const [recommendations, setRecommendations] = React.useState<Recommendation[]>([])
  const [isSimulating, setIsSimulating] = React.useState(false)

  React.useEffect(() => {
    fetchRecommendations().then((res) => {
      if (res && res.length > 0) {
        setRecommendations(res as Recommendation[])
      }
    })
  }, [])

  const selectedEvent = React.useMemo(() => {
    if (selectedEventId) {
      const found = liveEvents.find((e) => e.id === selectedEventId)
      if (found) return found
    }
    return liveEvents[0] || mockEvents[0]
  }, [selectedEventId, liveEvents])

  React.useEffect(() => {
    if (selectedEvent && !selectedEventId) {
      setSelectedEventId(selectedEvent.id)
    }
  }, [selectedEvent, selectedEventId])

  const activeRec = React.useMemo(() => {
    if (!selectedEvent) return null
    if (liveRec && liveRec.event_id === selectedEvent.id) {
      return liveRec
    }
    return recommendations.find((r) => r.event_id === selectedEvent.id) || null
  }, [liveRec, recommendations, selectedEvent])

  const recTier = React.useMemo<RiskTier>(() => {
    if (!activeRec) return selectedEvent?.tier || "LOW"
    if (activeRec.action === "SIMULATE_ERROR") return "HIGH"
    const pc = activeRec.predicted_pc ?? 0
    const miss = activeRec.predicted_miss_km ?? 99
    if (pc > 1e-4 || miss < 1) return "HIGH"
    if (pc > 1e-5 || miss < 3) return "MID"
    return "LOW"
  }, [activeRec, selectedEvent])

  const handleSimulate = async () => {
    if (!selectedEvent) return
    setIsSimulating(true)
    try {
      const res = await simulateManeuver({
        event_id: selectedEvent.id,
        maneuver_object_id: Number(selectedEvent.primary),
        delta_v_m_s: 0.05,
        burn_direction: "along-track",
        lead_time_hours: 18.0,
      })
      if (res.status !== "accepted") {
        console.error("Simulation failed:", res)
      }
    } catch (err) {
      console.error(err)
    } finally {
      setTimeout(() => setIsSimulating(false), 2000)
    }
  }

  // Calculate stats from liveEvents
  const totalEvents = liveEvents.length
  const highRiskEvents = liveEvents.filter((e) => e.tier === "HIGH").length

  return (
    <MissionShell activePhase={0} title="Mission Control" eyebrow="LIVE OPERATIONS" actions={<TopActions />}>
      <div className="relative h-[calc(100vh-9rem)] w-full overflow-hidden rounded-md border border-border">
        {/* Center: interactive Earth */}
        <div className="absolute inset-0">
          <EarthGlobe className="h-full w-full" />
        </div>
        <div className="pointer-events-none absolute inset-0 globe-scrim" />

        {/* Left: live events feed */}
        <Card className="absolute left-4 top-4 w-72 bg-card/85 backdrop-blur-md">
          <CardHeader className="pb-2">
            <CardTitle>Events</CardTitle>
            <div className="text-xs text-muted-foreground">
              {totalEvents} conjunctions · {highRiskEvents} high risk
            </div>
          </CardHeader>
          <CardContent className="p-0">
            <ScrollArea className="h-72">
              <div className="flex flex-col">
                {liveEvents.map((e) => (
                  <button
                    key={e.id}
                    onClick={() => setSelectedEventId(e.id)}
                    className={`flex flex-col gap-1 border-b border-border/50 px-4 py-2 text-left hover:bg-border/20 transition-colors ${
                      selectedEvent?.id === e.id ? "bg-primary/10 border-l-2 border-l-primary" : ""
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="telemetry text-foreground">{e.id}</span>
                      <span className={"status-label " + tierColor[e.tier]}>{e.tier}</span>
                    </div>
                    <span className="text-xs text-muted-foreground">
                      {e.primary} × {e.secondary} · {e.missKm.toFixed(2)} km
                    </span>
                  </button>
                ))}
              </div>
            </ScrollArea>
          </CardContent>
        </Card>

        {/* Right: recommendation / SHAP */}
        {selectedEvent && (
          <Card className="absolute right-4 top-4 w-80 bg-card/85 backdrop-blur-md">
            <CardHeader className="pb-2">
              <CardTitle>Recommendation</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="telemetry">{selectedEvent.id}</span>
                <RiskBadge tier={recTier} />
              </div>
              <div className="space-y-1 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Action</span>
                  <span className={`telemetry ${recTier === "HIGH" ? "text-lume-red" : recTier === "MID" ? "text-lume-orange" : "text-lume-lime"}`}>
                    {activeRec ? activeRec.action.toUpperCase() : "MONITOR"}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Target Object</span>
                  <span className="telemetry truncate max-w-[120px]">{selectedEvent.primary}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Δv</span>
                  <span className="telemetry">
                    {activeRec ? `${activeRec.delta_v_m_s.toFixed(3)} m/s` : "0.000 m/s"}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Predicted miss</span>
                  <span className="telemetry">
                    {activeRec ? `${activeRec.predicted_miss_km.toFixed(2)} km` : `${selectedEvent.missKm.toFixed(2)} km`}
                  </span>
                </div>
                {activeRec?.predicted_pc !== undefined && (
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Predicted Pc</span>
                    <span className="telemetry">{activeRec.predicted_pc.toExponential(2)}</span>
                  </div>
                )}
              </div>
              
              {activeRec?.rationale && (
                <div className="text-[11px] text-muted-foreground leading-relaxed bg-border/20 p-2 rounded-sm font-mono max-h-20 overflow-y-auto">
                  {activeRec.rationale}
                </div>
              )}

              <div className="space-y-2 pt-1">
                {shapFeatures.map((f) => (
                  <div key={f.feature} className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="font-mono text-muted-foreground">{f.feature}</span>
                      <span className="telemetry">{f.value.toFixed(2)}</span>
                    </div>
                    <Progress value={f.weight * 100} indicatorClassName="bg-lume-lime" />
                  </div>
                ))}
              </div>
              <Button 
                variant="lume" 
                className="w-full relative" 
                onClick={handleSimulate}
                disabled={isSimulating}
              >
                {isSimulating ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    SIMULATING...
                  </>
                ) : (
                  "SIMULATE MANEUVER"
                )}
              </Button>
            </CardContent>
          </Card>
        )}

        {/* Bottom: conjunction alert */}
        {selectedEvent && (
          <div className="absolute bottom-16 left-1/2 -translate-x-1/2">
            <div className="glass-panel alert-glow border-lume-orange/70 px-4 py-2 text-center">
              <span className="status-label text-lume-orange">
                ALERT: {selectedEvent.primary} × {selectedEvent.secondary} · PC={selectedEvent.pc.toExponential(1)} · MISS={selectedEvent.missKm.toFixed(2)} KM
              </span>
            </div>
          </div>
        )}

        {/* Bottom: legend */}
        <div className="absolute bottom-4 left-4 flex items-center gap-4">
          <LegendDot color="bg-[#8fa3b8]" label="CATALOG" />
          <LegendDot color="bg-lume-orange" label="PRIMARY" />
          <LegendDot color="bg-lume-red" label="HIGH RISK" />
          <LegendDot color="bg-lume-lime" label="LOW RISK" />
        </div>
        <div className="absolute bottom-4 right-4 status-label text-muted-foreground">
          DRAG TO ORBIT · SCROLL TO ZOOM
        </div>
      </div>
    </MissionShell>
  )
}

function LegendDot({ color, label }: { color: string; label: string }) {
  return (
    <div className="flex items-center gap-1.5">
      <span className={"h-2 w-2 rounded-full " + color} />
      <span className="status-label text-muted-foreground">{label}</span>
    </div>
  )
}
