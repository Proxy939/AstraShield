"use client"
/** SCREEN 06 - Phase 5: ML Collision Risk Prediction (explainable / SHAP) */
import * as React from "react"
import { MissionShell } from "@/components/mission/MissionShell"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { RiskBadge, StatChip, TelemetryCard } from "@/components/mission/widgets"
import { conjunctionEvents as mockEvents, shapFeatures } from "@/lib/mock-data"
import { useLiveEvents } from "@/lib/socket"

export default function MlCollisionRiskPrediction() {
  const liveEvents = useLiveEvents(mockEvents)

  const highestRiskEvent = React.useMemo(() => {
    if (!liveEvents || liveEvents.length === 0) return null
    // Sort by Pc descending
    const sorted = [...liveEvents].sort((a, b) => b.probability_of_collision - a.probability_of_collision)
    return sorted[0]
  }, [liveEvents])

  const targetEvent = highestRiskEvent || mockEvents[3]

  const pcLabel = React.useMemo(() => {
    return `Pc (${targetEvent.id})`
  }, [targetEvent])

  const pcValueStr = React.useMemo(() => {
    return targetEvent.probability_of_collision.toExponential(2)
  }, [targetEvent])

  const targetShapFeatures = React.useMemo(() => {
    if (targetEvent && targetEvent.shap) {
      const rawShap = targetEvent.shap
      const features = [
        { feature: "Miss Distance", weight: Math.abs(rawShap.miss_distance_km ?? 0) },
        { feature: "Relative Velocity", weight: Math.abs(rawShap.rel_velocity_km_s ?? 0) },
        { feature: "Object Size", weight: Math.abs(rawShap.object_size ?? 0) },
      ]
      const sum = features.reduce((acc, f) => acc + f.weight, 0) || 1.0
      return features.map((f) => ({
        feature: f.feature,
        weight: f.weight / sum,
      }))
    }
    return shapFeatures
  }, [targetEvent])

  return (
    <MissionShell activePhase={5} title="ML Collision Risk Prediction" eyebrow="PHASE 05">
      <div className="mb-6 grid gap-4 sm:grid-cols-4">
        <TelemetryCard label="Model" value="XGBoost v3" tier="LOW" />
        <TelemetryCard label="AUC" value="0.971" tier="LOW" />
        <TelemetryCard label="Pc (highest)" value={pcValueStr} tier={targetEvent.tier} />
        <TelemetryCard label="Inference" value="4.1 ms" tier="LOW" />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader><CardTitle>SHAP Feature Attribution</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            {targetShapFeatures.map((f) => (
              <div key={f.feature} className="space-y-1">
                <div className="flex justify-between text-sm">
                  <span className="font-mono text-muted-foreground">{f.feature}</span>
                  <span className="telemetry">{(f.weight * 100).toFixed(0)}%</span>
                </div>
                <Progress value={f.weight * 100} indicatorClassName="bg-lume-lime" />
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle>Risk Assessment</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="telemetry">{targetEvent.id} · {targetEvent.primary} × {targetEvent.secondary}</span>
              <RiskBadge tier={targetEvent.tier} />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <StatChip label="Pc (Analytic)" value={pcValueStr} accent={targetEvent.tier === "HIGH" ? "text-lume-red" : "text-lume-orange"} />
              <StatChip label="Pc (ML Estimate)" value={targetEvent.ml_estimated_pc !== undefined ? targetEvent.ml_estimated_pc.toExponential(2) : "N/A"} accent={targetEvent.tier === "HIGH" ? "text-lume-red" : "text-lume-orange"} />
              <StatChip label="CARA Tier" value={targetEvent.tier} accent={targetEvent.tier === "HIGH" ? "text-lume-red" : "text-lume-orange"} />
              <StatChip label="Miss Distance" value={`${targetEvent.missKm.toFixed(2)} km`} />
              <StatChip label="TCA UTC" value={targetEvent.tca} />
            </div>
            <div className={`glass-panel status-stripe p-3 ${targetEvent.tier === "HIGH" ? "text-lume-red" : "text-lume-orange"}`}>
              <div className="status-label text-muted-foreground">NARRATOR</div>
              <p className="mt-1 text-sm text-foreground">
                Collision probability exceeds the CARA threshold. Immediate
                maneuver evaluation recommended; predicted miss falls below the
                0.5 km hard-body radius envelope.
              </p>
            </div>
            <div className="flex gap-2">
              <Badge variant={targetEvent.tier === "HIGH" ? "high" : "mid"}>
                ACTION: {targetEvent.tier === "HIGH" ? "MANEUVER" : "MONITOR"}
              </Badge>
              <Badge variant="outline">CONFIDENCE 96%</Badge>
            </div>
          </CardContent>
        </Card>
      </div>
    </MissionShell>
  )
}
