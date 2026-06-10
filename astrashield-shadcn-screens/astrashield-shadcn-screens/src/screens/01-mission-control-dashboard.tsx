"use client"
/**
 * SCREEN 01 - Mission Control Dashboard
 * Full-bleed interactive Earth in the center, glass telemetry panels docked
 * left/right, conjunction alert + legend along the bottom. Mirrors the live
 * AstraShield face. The globe is drag-to-rotate / scroll-to-zoom.
 *
 * In Next.js, import the globe with dynamic() + ssr:false (see README).
 */
import * as React from "react"
import { Play, Pause, StepForward, RotateCcw, Sparkles } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
import { EarthGlobe } from "@/components/mission/EarthGlobe"
import { RiskBadge } from "@/components/mission/widgets"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { ScrollArea } from "@/components/ui/scroll-area"
import { conjunctionEvents, shapFeatures, tierColor } from "@/lib/mock-data"

function TopActions() {
  return (
    <>
      <Button size="sm" variant="outline"><Play className="h-3.5 w-3.5" /> PLAY</Button>
      <Button size="sm" variant="outline"><Pause className="h-3.5 w-3.5" /> PAUSE</Button>
      <Button size="sm" variant="outline"><StepForward className="h-3.5 w-3.5" /> STEP</Button>
      <Button size="sm" variant="outline"><RotateCcw className="h-3.5 w-3.5" /> RESET</Button>
      <Button size="sm" variant="lume"><Sparkles className="h-3.5 w-3.5" /> DEMO</Button>
    </>
  )
}

export default function MissionControlDashboard() {
  return (
    <MissionShell activePhase={0} title="Mission Control" eyebrow="LIVE OPERATIONS" actions={<TopActions />}>
      <div className="relative h-[calc(100vh-9rem)] w-full overflow-hidden rounded-md border border-border">
        {/* Center: interactive Earth */}
        <div className="absolute inset-0">
          <EarthGlobe className="h-full w-full" />
        </div>
        <div className="pointer-events-none absolute inset-0 globe-scrim" />

        {/* Left: live events feed */}
        <Card className="absolute left-4 top-4 w-72">
          <CardHeader className="pb-2">
            <CardTitle>Events</CardTitle>
            <div className="text-xs text-muted-foreground">1500 objects · 1500 propagated</div>
          </CardHeader>
          <CardContent className="p-0">
            <ScrollArea className="h-72">
              <div className="flex flex-col">
                {conjunctionEvents.map((e) => (
                  <button
                    key={e.id}
                    className="flex flex-col gap-1 border-b border-border/50 px-4 py-2 text-left hover:bg-border/20"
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
        <Card className="absolute right-4 top-4 w-80">
          <CardHeader className="pb-2">
            <CardTitle>Recommendation</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="telemetry">evt-1794</span>
              <RiskBadge tier="MID" />
            </div>
            <div className="space-y-1 text-sm">
              <div className="flex justify-between"><span className="text-muted-foreground">Action</span><span className="telemetry text-lume-orange">MONITOR</span></div>
              <div className="flex justify-between"><span className="text-muted-foreground">Object</span><span className="telemetry">30272</span></div>
              <div className="flex justify-between"><span className="text-muted-foreground">Δv</span><span className="telemetry">0.000 m/s</span></div>
              <div className="flex justify-between"><span className="text-muted-foreground">Predicted miss</span><span className="telemetry">5.0 km</span></div>
            </div>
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
            <Button variant="lume" className="w-full">SIMULATE MANEUVER</Button>
          </CardContent>
        </Card>

        {/* Bottom: conjunction alert */}
        <div className="absolute bottom-16 left-1/2 -translate-x-1/2">
          <div className="glass-panel alert-glow border-lume-orange/70 px-4 py-2 text-center">
            <span className="status-label text-lume-orange">
              CONJUNCTION ALERT: 25397 × 29788 · PC=2.1E-6 · MISS=2.1068 KM
            </span>
          </div>
        </div>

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
