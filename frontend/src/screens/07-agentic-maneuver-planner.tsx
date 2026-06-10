"use client"
/** SCREEN 07 - Phase 6: Agentic Maneuver Planner */
import * as React from "react"
import { Bot, Rocket, Loader2, Compass } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Slider } from "@/components/ui/slider"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { StatChip, RiskBadge } from "@/components/mission/widgets"
import { conjunctionEvents as mockEvents, tierColor, type Recommendation, type RiskTier } from "@/lib/mock-data"
import { useLiveEvents, useLiveRecommendation } from "@/lib/socket"
import { fetchRecommendations, simulateManeuver } from "@/lib/api"

export default function AgenticManeuverPlanner() {
  const liveEvents = useLiveEvents(mockEvents)
  const liveRec = useLiveRecommendation()
  
  const [selectedEventId, setSelectedEventId] = React.useState<string | null>(null)
  const [recommendations, setRecommendations] = React.useState<Recommendation[]>([])
  const [isSimulating, setIsSimulating] = React.useState(false)
  
  // What-if simulation parameters
  const [deltaV, setDeltaV] = React.useState<number>(0.05)
  const [direction, setDirection] = React.useState<string>("along-track")
  const [leadTime, setLeadTime] = React.useState<number>(18.0)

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

  // Get active recommendation for the selected event
  const activeRec = React.useMemo(() => {
    if (!selectedEvent) return null
    if (liveRec && liveRec.event_id === selectedEvent.id) {
      return liveRec
    }
    return recommendations.find((r) => r.event_id === selectedEvent.id) || null
  }, [liveRec, recommendations, selectedEvent])

  const handleSimulate = async () => {
    if (!selectedEvent) return
    setIsSimulating(true)
    try {
      const res = await simulateManeuver({
        event_id: selectedEvent.id,
        maneuver_object_id: Number(selectedEvent.primary) || 24946,
        delta_v_m_s: deltaV,
        burn_direction: direction,
        lead_time_hours: leadTime,
      })
      if (res.status !== "accepted") {
        console.error("Simulation failed:", res)
      }
    } catch (err) {
      console.error(err)
    } finally {
      // Small timeout to simulate backend latency visually
      setTimeout(() => setIsSimulating(false), 1500)
    }
  };

  return (
    <MissionShell activePhase={6} title="Agentic Maneuver Planner" eyebrow="PHASE 06">
      <div className="grid gap-6 lg:grid-cols-4">
        {/* Left Sidebar: Events Selection */}
        <Card className="lg:col-span-1 h-[calc(100vh-12rem)] flex flex-col bg-card/85 backdrop-blur-md">
          <CardHeader className="pb-2">
            <CardTitle>Close Approaches</CardTitle>
            <div className="text-xs text-muted-foreground">
              Select an event to calculate maneuvers
            </div>
          </CardHeader>
          <CardContent className="p-0 flex-1 overflow-hidden">
            <ScrollArea className="h-full">
              <div className="flex flex-col">
                {liveEvents.map((e) => (
                  <button
                    key={e.id}
                    onClick={() => {
                      setSelectedEventId(e.id)
                      // Reset inputs with backend recommendations if available
                      const rec = recommendations.find((r) => r.event_id === e.id)
                      if (rec) {
                        setDeltaV(rec.delta_v_m_s)
                        setDirection(rec.burn_direction)
                        setLeadTime(rec.lead_time_hours)
                      }
                    }}
                    className={`flex flex-col gap-1 border-b border-border/50 px-4 py-2.5 text-left hover:bg-border/20 transition-colors ${
                      selectedEvent?.id === e.id ? "bg-primary/10 border-l-2 border-l-primary" : ""
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="telemetry text-foreground">{e.id}</span>
                      <span className={"status-label " + tierColor[e.tier]}>{e.tier}</span>
                    </div>
                    <span className="text-xs text-muted-foreground truncate">
                      {e.primary} × {e.secondary}
                    </span>
                    <span className="text-[10px] font-mono text-muted-foreground">
                      Miss: {e.missKm.toFixed(2)} km · Pc: {e.pc.toExponential(1)}
                    </span>
                  </button>
                ))}
              </div>
            </ScrollArea>
          </CardContent>
        </Card>

        {/* Right Content Workspace */}
        <div className="lg:col-span-3 flex flex-col gap-6">
          {selectedEvent ? (
            <>
              {/* Card 1: What-If Configuration */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    <span>What-If Parametric Simulation</span>
                    <span className="text-xs text-muted-foreground font-mono">
                      Targeting: {selectedEvent.primary}
                    </span>
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="grid gap-6 md:grid-cols-3">
                    {/* Slider 1: Delta-v */}
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-muted-foreground">Burn Δv (m/s)</span>
                        <span className="font-mono text-lume-lime">{deltaV.toFixed(3)}</span>
                      </div>
                      <Slider
                        value={[deltaV]}
                        onValueChange={(val) => setDeltaV(val[0])}
                        min={0.01}
                        max={0.25}
                        step={0.005}
                        className="py-2"
                      />
                    </div>

                    {/* Dropdown: Burn Direction */}
                    <div className="space-y-2">
                      <span className="text-sm text-muted-foreground">Burn Direction</span>
                      <Select value={direction} onValueChange={setDirection}>
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Direction" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="along-track">Along-track (Prograde)</SelectItem>
                          <SelectItem value="cross-track">Cross-track</SelectItem>
                          <SelectItem value="radial-out">Radial-out</SelectItem>
                          <SelectItem value="retrograde">Retrograde</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>

                    {/* Slider 3: Lead Time */}
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-muted-foreground">Lead Time (hours)</span>
                        <span className="font-mono text-lume-lime">{leadTime.toFixed(1)} h</span>
                      </div>
                      <Slider
                        value={[leadTime]}
                        onValueChange={(val) => setLeadTime(val[0])}
                        min={1.0}
                        max={48.0}
                        step={0.5}
                        className="py-2"
                      />
                    </div>
                  </div>

                  <div className="flex items-center justify-between border-t border-border/40 pt-4">
                    <div className="flex gap-4">
                      <StatChip label="Original Miss" value={`${selectedEvent.missKm.toFixed(2)} km`} />
                      <StatChip label="Original Pc" value={selectedEvent.pc.toExponential(1)} accent="text-lume-red" />
                    </div>
                    <Button
                      onClick={handleSimulate}
                      disabled={isSimulating}
                      className="variant-lume"
                    >
                      {isSimulating ? (
                        <>
                          <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                          RESCREENING B-PLANE...
                        </>
                      ) : (
                        <>
                          <Rocket className="mr-2 h-4 w-4" />
                          RUN SIMULATION
                        </>
                      )}
                    </Button>
                  </div>
                </CardContent>
              </Card>

              {/* Card 2: Recommendation & Narratives */}
              <Card className="flex-1">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Compass className="h-5 w-5 text-lume-lime" />
                    Maneuver Evaluation & Recommendation
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-6">
                  {activeRec ? (
                    <div className="grid gap-6 md:grid-cols-2">
                      {/* Left: Metrics */}
                      <div className="space-y-4">
                        <div className="flex items-center justify-between">
                          <span className="telemetry text-sm font-semibold">Predicted Outcome</span>
                          <Badge variant={activeRec.predicted_pc < 1e-5 ? "low" : "mid"}>
                            {activeRec.action}
                          </Badge>
                        </div>
                        <div className="grid grid-cols-2 gap-4">
                          <StatChip
                            label="Predicted Miss"
                            value={`${Number(activeRec.predicted_miss_km ?? 0).toFixed(2)} km`}
                            accent="text-lume-lime"
                          />
                          <StatChip
                            label="Predicted Pc"
                            value={Number(activeRec.predicted_pc ?? 0).toExponential(1)}
                            accent={activeRec.predicted_pc > 1e-4 ? "text-lume-red" : "text-lume-lime"}
                          />
                          <StatChip label="Maneuver ID" value={`SAT-${activeRec.maneuver_object_id}`} />
                          <StatChip label="Confidence" value={`${((activeRec.confidence || 0.7) * 100).toFixed(0)}%`} />
                        </div>
                      </div>

                      {/* Right: Agent Narrative */}
                      <div className="space-y-3">
                        <span className="flex items-center gap-2 text-sm font-semibold text-foreground">
                          <Bot className="h-4 w-4 text-lume-lime" /> Agent Narrative
                        </span>
                        <div className="glass-panel status-stripe text-lume-lime p-3 h-32 overflow-y-auto">
                          <div className="status-label text-[10px] text-muted-foreground">COGNITIVE RATIONALE</div>
                          <p className="mt-1 text-xs text-foreground leading-relaxed">
                            {activeRec.rationale || "No narrative generated yet. Run a parametric simulation to invoke the automated screening agent."}
                          </p>
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="flex h-40 flex-col items-center justify-center border border-dashed border-border rounded-md text-center p-4">
                      <Bot className="h-10 w-10 text-muted-foreground/50 mb-2 animate-bounce" />
                      <p className="text-sm text-muted-foreground font-medium">No Recommendation Cache</p>
                      <p className="text-xs text-muted-foreground/70 mt-1 max-w-sm">
                        Use the parameters slider above to simulate a burn, and the Agent will compute B-plane screening in real-time.
                      </p>
                    </div>
                  )}
                </CardContent>
              </Card>
            </>
          ) : (
            <div className="flex h-64 items-center justify-center">
              <span className="text-muted-foreground">Select an event to start planning.</span>
            </div>
          )}
        </div>
      </div>
    </MissionShell>
  )
}
