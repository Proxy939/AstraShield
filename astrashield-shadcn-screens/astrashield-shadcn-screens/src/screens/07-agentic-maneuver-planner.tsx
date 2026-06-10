"use client"
/** SCREEN 07 - Phase 6: Agentic Maneuver Planner */
import * as React from "react"
import { Bot, Rocket } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { StatChip } from "@/components/mission/widgets"

const options = [
  { id: "OPT-A", burn: "Prograde", dv: "0.042 m/s", newMiss: "8.9 km", fuel: "0.6%", recommended: true },
  { id: "OPT-B", burn: "Radial-out", dv: "0.071 m/s", newMiss: "11.2 km", fuel: "1.1%", recommended: false },
  { id: "OPT-C", burn: "Retrograde", dv: "0.038 m/s", newMiss: "6.4 km", fuel: "0.5%", recommended: false },
]

export default function AgenticManeuverPlanner() {
  return (
    <MissionShell
      activePhase={6}
      title="Agentic Maneuver Planner"
      eyebrow="PHASE 06"
      actions={<Button size="sm" variant="lume"><Rocket className="h-3.5 w-3.5" /> EXECUTE PLAN</Button>}
    >
      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader><CardTitle>Candidate Maneuvers</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            {options.map((o) => (
              <div
                key={o.id}
                className={
                  "flex items-center justify-between rounded-md border p-3 " +
                  (o.recommended ? "border-lume-lime/60 bg-lume-lime/5" : "border-border")
                }
              >
                <div className="flex items-center gap-4">
                  <span className="telemetry text-foreground">{o.id}</span>
                  <StatChip label="Burn" value={o.burn} />
                  <StatChip label="Δv" value={o.dv} accent="text-lume-lime" />
                  <StatChip label="New Miss" value={o.newMiss} />
                  <StatChip label="Fuel" value={o.fuel} />
                </div>
                {o.recommended ? <Badge variant="low">RECOMMENDED</Badge> : <Button size="sm" variant="outline">SELECT</Button>}
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle className="flex items-center gap-2"><Bot className="h-4 w-4" /> Agent Narrative</CardTitle></CardHeader>
          <CardContent className="space-y-3 text-sm">
            <p className="text-muted-foreground">
              <span className="text-lume-lime">[plan]</span> Evaluated 3 burn
              directions against evt-0420. Prograde 0.042 m/s maximizes miss
              distance per unit fuel while keeping the post-maneuver orbit
              within station-keeping bounds.
            </p>
            <p className="text-muted-foreground">
              <span className="text-lume-orange">[constraint]</span> Avoids new
              conjunctions in the 72h look-ahead window.
            </p>
            <div className="glass-panel status-stripe text-lume-lime p-3">
              <div className="status-label text-muted-foreground">DECISION</div>
              <div className="telemetry mt-1 text-foreground">EXECUTE OPT-A @ TCA-30min</div>
            </div>
          </CardContent>
        </Card>
      </div>
    </MissionShell>
  )
}
