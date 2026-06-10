"use client"
/** SCREEN 04 - Phase 3: Orbit Propagation */
import * as React from "react"
import { Play } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { StatChip, TelemetryCard } from "@/components/mission/widgets"
import { fetchCatalogObjects, fetchHealth, type CatalogObject, type HealthStatus } from "@/lib/api"

export default function OrbitPropagation() {
  const [catalog, setCatalog] = React.useState<CatalogObject[]>([])
  const [health, setHealth] = React.useState<HealthStatus | null>(null)

  React.useEffect(() => {
    fetchCatalogObjects().then(setCatalog)
    fetchHealth().then(setHealth)
  }, [])

  const sampleObjects = React.useMemo(() => {
    if (catalog && catalog.length > 0) {
      return catalog.slice(0, 5)
    }
    // Fallbacks
    return [
      { norad_id: 25544, name: "ISS (ZARYA)", object_type: "PAYLOAD", tle_line1: "1 25544U 98067A...", tle_line2: "" },
      { norad_id: 43013, name: "NOAA-20", object_type: "PAYLOAD", tle_line1: "1 43013U 17073A...", tle_line2: "" },
      { norad_id: 33591, name: "IRIDIUM 33", object_type: "PAYLOAD", tle_line1: "1 33591U 97030A...", tle_line2: "" },
    ]
  }, [catalog])

  const totalCatalogSize = React.useMemo(() => {
    return health ? health.total_objects : 1500
  }, [health])

  // Estimating states computed (total_objects * 7 days * 1440 steps/day)
  const statesComputedVal = React.useMemo(() => {
    const states = totalCatalogSize * 7 * 1440
    return `${(states / 1e6).toFixed(1)}M`
  }, [totalCatalogSize])

  return (
    <MissionShell
      activePhase={3}
      title="Orbit Propagation"
      eyebrow="PHASE 03"
      actions={<Button size="sm" variant="lume"><Play className="h-3.5 w-3.5" /> PROPAGATE</Button>}
    >
      <div className="mb-6 grid gap-4 sm:grid-cols-4">
        <TelemetryCard label="Propagator" value="SGP4" tier="LOW" />
        <TelemetryCard label="Step Size" value="60 s" tier="LOW" />
        <TelemetryCard label="Horizon" value="7 d" tier="LOW" />
        <TelemetryCard label="States Computed" value={statesComputedVal} tier="MID" />
      </div>

      <Card className="mb-6">
        <CardHeader><CardTitle>Propagation Run</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="telemetry text-muted-foreground">batch 7 / 9</span>
            <span className="telemetry text-lume-lime">78%</span>
          </div>
          <Progress value={78} indicatorClassName="bg-lume-lime" />
          <div className="flex gap-8 pt-2">
            <StatChip label="Throughput" value="1.2M states/s" accent="text-lume-lime" />
            <StatChip label="ETA" value="00:00:12" />
            <StatChip label="Frame" value="TEME → ECEF" />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Sample Ephemerides</CardTitle></CardHeader>
        <CardContent className="space-y-2">
          {sampleObjects.map((o) => (
            <div key={o.norad_id} className="grid grid-cols-6 gap-2 border-b border-border/40 py-2 telemetry text-sm">
              <span className="text-foreground">{o.norad_id}</span>
              <span className="col-span-2 text-muted-foreground">{o.name}</span>
              <span className="text-xs">{o.object_type}</span>
              <span className="col-span-2 text-xs font-mono text-muted-foreground truncate">{o.tle_line1}</span>
            </div>
          ))}
        </CardContent>
      </Card>
    </MissionShell>
  )
}
