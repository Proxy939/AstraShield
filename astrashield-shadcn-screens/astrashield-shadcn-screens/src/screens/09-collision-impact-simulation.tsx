"use client"
/** SCREEN 09 - Phase 8: Collision Impact View / Simulation */
import * as React from "react"
import { Play } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
import { EarthGlobe } from "@/components/mission/EarthGlobe"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { RiskBadge, StatChip } from "@/components/mission/widgets"

export default function CollisionImpactSimulation() {
  return (
    <MissionShell
      activePhase={8}
      title="Collision Impact Simulation"
      eyebrow="PHASE 08"
      actions={<Button size="sm" variant="lume"><Play className="h-3.5 w-3.5" /> RUN SIM</Button>}
    >
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="relative h-[60vh] overflow-hidden rounded-md border border-border lg:col-span-2">
          <EarthGlobe className="h-full w-full" />
          <div className="pointer-events-none absolute inset-0 globe-scrim" />
          <div className="absolute left-4 top-4 glass-panel alert-glow border-lume-red/70 px-3 py-2">
            <span className="status-label text-lume-red">IMPACT GEOMETRY · evt-0420</span>
          </div>
        </div>

        <Card>
          <CardHeader><CardTitle>Impact Parameters</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="telemetry">31466 × 31945</span>
              <RiskBadge tier="HIGH" />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <StatChip label="Rel. Velocity" value="14.2 km/s" accent="text-lume-red" />
              <StatChip label="Approach Angle" value="82.4°" />
              <StatChip label="Debris Est." value="~1,900" />
              <StatChip label="Energy" value="42 MJ" />
              <StatChip label="Altitude" value="789 km" />
              <StatChip label="Kessler Index" value="0.37" accent="text-lume-orange" />
            </div>
            <div className="glass-panel status-stripe text-lume-red p-3">
              <div className="status-label text-muted-foreground">PROJECTED OUTCOME</div>
              <p className="mt-1 text-sm text-foreground">
                Catastrophic fragmentation. Debris cloud would intersect 6
                operational payloads within 24h. Maneuver strongly advised.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </MissionShell>
  )
}
