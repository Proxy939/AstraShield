import * as React from "react"
import { cn } from "@/lib/utils"
import { Badge } from "@/components/ui/badge"
import type { RiskTier } from "@/lib/mock-data"

const tierToVariant: Record<RiskTier, "high" | "mid" | "low"> = {
  HIGH: "high",
  MID: "mid",
  LOW: "low",
}
const tierToStripe: Record<RiskTier, string> = {
  HIGH: "text-lume-red",
  MID: "text-lume-orange",
  LOW: "text-lume-lime",
}

export function RiskBadge({ tier }: { tier: RiskTier }) {
  return <Badge variant={tierToVariant[tier]}>{tier} RISK</Badge>
}

export interface TelemetryCardProps {
  label: string
  value: string
  hint?: string
  tier?: RiskTier
  className?: string
}

export function TelemetryCard({
  label,
  value,
  hint,
  tier = "LOW",
  className,
}: TelemetryCardProps) {
  return (
    <div
      className={cn(
        "status-stripe glass-panel p-3",
        tierToStripe[tier],
        className,
      )}
    >
      <div className="status-label text-muted-foreground">{label}</div>
      <div className="telemetry mt-1 text-lg text-foreground">{value}</div>
      {hint ? (
        <div className="mt-0.5 text-xs text-muted-foreground">{hint}</div>
      ) : null}
    </div>
  )
}

export interface StatChipProps {
  label: string
  value: string
  accent?: string
}

export function StatChip({ label, value, accent = "text-foreground" }: StatChipProps) {
  return (
    <div className="flex flex-col">
      <span className="status-label text-muted-foreground">{label}</span>
      <span className={cn("telemetry text-base", accent)}>{value}</span>
    </div>
  )
}
