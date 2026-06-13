"use client"
/** SCREEN 09 - Phase 8: Collision Impact View / Simulation */
import * as React from "react"
import { Play } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
import { EarthGlobe } from "@/components/mission/EarthGlobe"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { RiskBadge, StatChip } from "@/components/mission/widgets"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { conjunctionEvents as mockEvents } from "@/lib/mock-data"
import { useLiveEvents } from "@/lib/socket"
import { useDemo } from "@/lib/demo"

export default function CollisionImpactSimulation() {
  const liveEvents = useLiveEvents(mockEvents)
  const { controls } = useDemo()
  const [selectedId, setSelectedId] = React.useState<string>("")

  const highRiskEvents = React.useMemo(() => {
    return liveEvents.filter((e) => e.tier === "HIGH" || e.tier === "MID")
  }, [liveEvents])

  const targetEvent = React.useMemo(() => {
    if (selectedId) {
      const found = liveEvents.find((e) => e.id === selectedId)
      if (found) return found
    }
    return highRiskEvents[0] || liveEvents[0] || mockEvents[3]
  }, [selectedId, liveEvents, highRiskEvents])

  React.useEffect(() => {
    if (targetEvent && !selectedId) {
      setSelectedId(targetEvent.id)
    }
  }, [targetEvent, selectedId])

  // Get raw properties if any
  const relVel = (targetEvent as any).relative_velocity_km_s ?? 12.4
  const debrisEst = Math.round(1500 + relVel * 85)
  const energyEst = Math.round(relVel * relVel * 0.22)
  const altitudeEst = Math.round(650 + (Number(targetEvent.id.replace(/\D/g, "")) % 300))

  return (
    <MissionShell
      activePhase={8}
      title="Collision Impact Simulation"
      eyebrow="PHASE 08"
      actions={<Button size="sm" variant="lume" onClick={() => controls.start()}><Play className="h-3.5 w-3.5" /> RUN SIM</Button>}
    >
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="relative h-[60vh] overflow-hidden rounded-md border border-border lg:col-span-2">
          <EarthGlobe className="h-full w-full" />
          <div className="pointer-events-none absolute inset-0 globe-scrim" />
          <div className="absolute left-4 top-4 flex gap-2 items-center z-10">
            <div className="glass-panel alert-glow border-lume-red/70 px-3 py-1.5 flex items-center gap-3">
              <span className="status-label text-lume-red">IMPACT GEOMETRY · {targetEvent.id}</span>
            </div>
            
            <Select value={selectedId} onValueChange={setSelectedId}>
              <SelectTrigger className="w-40 bg-card/90 backdrop-blur border-border h-9">
                <SelectValue placeholder="Select event" />
              </SelectTrigger>
              <SelectContent>
                {highRiskEvents.map((e) => (
                  <SelectItem key={e.id} value={e.id}>{e.id} ({e.tier})</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>

        <Card>
          <CardHeader><CardTitle>Impact Parameters</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="telemetry">{targetEvent.primary} × {targetEvent.secondary}</span>
              <RiskBadge tier={targetEvent.tier} />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <StatChip label="Rel. Velocity" value={`${Number(relVel).toFixed(2)} km/s`} accent="text-lume-red" />
              <StatChip label="Approach Angle" value="82.4°" />
              <StatChip label="Debris Est." value={`~${debrisEst.toLocaleString()}`} />
              <StatChip label="Energy" value={`${energyEst} MJ`} />
              <StatChip label="Altitude" value={`${altitudeEst} km`} />
              <StatChip label="Kessler Index" value="0.37" accent="text-lume-orange" />
            </div>
            <div className="glass-panel status-stripe text-lume-red p-3">
              <div className="status-label text-muted-foreground">PROJECTED OUTCOME</div>
              <p className="mt-1 text-xs text-foreground">
                Catastrophic fragmentation. Debris cloud would intersect multiple
                operational payloads in LEO within 24h. Maneuver strongly advised.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </MissionShell>
  )
}
