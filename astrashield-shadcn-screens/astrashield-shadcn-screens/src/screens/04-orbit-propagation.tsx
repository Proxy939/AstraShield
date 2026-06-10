"use client"
/** SCREEN 04 - Phase 3: Orbit Propagation */
import * as React from "react"
import { Play } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { StatChip, TelemetryCard } from "@/components/mission/widgets"

const objects = [
  { norad: "25544", name: "ISS (ZARYA)", period: "92.7 min", apogee: "421 km", perigee: "413 km", incl: "51.6°" },
  { norad: "43013", name: "NOAA-20", period: "101.4 min", apogee: "834 km", perigee: "833 km", incl: "98.7°" },
  { norad: "33591", name: "IRIDIUM 33", period: "100.1 min", apogee: "780 km", perigee: "778 km", incl: "86.4°" },
]

export default function OrbitPropagation() {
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
        <TelemetryCard label="States Computed" value="36.3M" tier="MID" />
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
          {objects.map((o) => (
            <div key={o.norad} className="grid grid-cols-6 gap-2 border-b border-border/40 py-2 telemetry text-sm">
              <span className="text-foreground">{o.norad}</span>
              <span className="col-span-2 text-muted-foreground">{o.name}</span>
              <span>{o.period}</span>
              <span>{o.apogee}</span>
              <span>{o.incl}</span>
            </div>
          ))}
        </CardContent>
      </Card>
    </MissionShell>
  )
}
