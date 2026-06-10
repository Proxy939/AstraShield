"use client"
/** SCREEN 06 - Phase 5: ML Collision Risk Prediction (explainable / SHAP) */
import * as React from "react"
import { MissionShell } from "@/components/mission/MissionShell"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { RiskBadge, StatChip, TelemetryCard } from "@/components/mission/widgets"
import { shapFeatures } from "@/lib/mock-data"

export default function MlCollisionRiskPrediction() {
  return (
    <MissionShell activePhase={5} title="ML Collision Risk Prediction" eyebrow="PHASE 05">
      <div className="mb-6 grid gap-4 sm:grid-cols-4">
        <TelemetryCard label="Model" value="XGBoost v3" tier="LOW" />
        <TelemetryCard label="AUC" value="0.971" tier="LOW" />
        <TelemetryCard label="Pc (evt-0420)" value="6.7e-4" tier="HIGH" />
        <TelemetryCard label="Inference" value="4.1 ms" tier="LOW" />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader><CardTitle>SHAP Feature Attribution</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            {shapFeatures.map((f) => (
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
              <span className="telemetry">evt-0420 · 31466 × 31945</span>
              <RiskBadge tier="HIGH" />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <StatChip label="Pc" value="6.7e-4" accent="text-lume-red" />
              <StatChip label="CARA Tier" value="RED" accent="text-lume-red" />
              <StatChip label="Miss Distance" value="0.84 km" />
              <StatChip label="Lead Time" value="1.0 h" />
            </div>
            <div className="glass-panel status-stripe text-lume-red p-3">
              <div className="status-label text-muted-foreground">NARRATOR</div>
              <p className="mt-1 text-sm text-foreground">
                Collision probability exceeds the CARA red threshold. Immediate
                maneuver evaluation recommended; predicted miss falls below the
                0.5 km hard-body radius envelope.
              </p>
            </div>
            <div className="flex gap-2">
              <Badge variant="high">ACTION: MANEUVER</Badge>
              <Badge variant="outline">CONFIDENCE 96%</Badge>
            </div>
          </CardContent>
        </Card>
      </div>
    </MissionShell>
  )
}
