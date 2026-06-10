"use client"
import * as React from "react"
import {
  Activity,
  Satellite,
  Database,
  Orbit,
  Crosshair,
  BrainCircuit,
  Bot,
  ServerCog,
  Radio,
  Boxes,
  SlidersHorizontal,
  LayoutDashboard,
} from "lucide-react"
import { cn } from "@/lib/utils"
import { Badge } from "@/components/ui/badge"

export interface NavItem {
  id: number
  label: string
  href: string
  icon: React.ComponentType<{ className?: string }>
}

export const NAV_ITEMS: NavItem[] = [
  { id: 0, label: "Mission Control", href: "#dashboard", icon: LayoutDashboard },
  { id: 1, label: "Foundation Config", href: "#phase-1", icon: SlidersHorizontal },
  { id: 2, label: "Data Ingestion", href: "#phase-2", icon: Database },
  { id: 3, label: "Orbit Propagation", href: "#phase-3", icon: Orbit },
  { id: 4, label: "Conjunction Detect", href: "#phase-4", icon: Crosshair },
  { id: 5, label: "ML Risk Prediction", href: "#phase-5", icon: BrainCircuit },
  { id: 6, label: "Maneuver Planner", href: "#phase-6", icon: Bot },
  { id: 7, label: "Backend Monitor", href: "#phase-7", icon: ServerCog },
  { id: 8, label: "Impact Simulation", href: "#phase-8", icon: Satellite },
  { id: 9, label: "SDR Ground Station", href: "#phase-9", icon: Radio },
  { id: 10, label: "Integration Demo", href: "#phase-10", icon: Boxes },
]

function MissionClock() {
  const [now, setNow] = React.useState("00:00:00Z")
  React.useEffect(() => {
    const tick = () => {
      const d = new Date()
      const hh = String(d.getUTCHours()).padStart(2, "0")
      const mm = String(d.getUTCMinutes()).padStart(2, "0")
      const ss = String(d.getUTCSeconds()).padStart(2, "0")
      setNow(hh + ":" + mm + ":" + ss + "Z")
    }
    tick()
    const id = setInterval(tick, 1000)
    return () => clearInterval(id)
  }, [])
  return <span className="telemetry text-lume-lime">{now}</span>
}

export interface MissionShellProps {
  activePhase: number
  title: string
  eyebrow?: string
  actions?: React.ReactNode
  children: React.ReactNode
}

export function MissionShell({
  activePhase,
  title,
  eyebrow,
  actions,
  children,
}: MissionShellProps) {
  return (
    <div className="flex h-screen w-full flex-col bg-background mission-grid">
      {/* Top command bar */}
      <header className="flex h-12 shrink-0 items-center justify-between border-b border-border px-4">
        <div className="flex items-center gap-3">
          <span className="font-display text-base font-bold tracking-[0.18em]">
            ASTRASHIELD
          </span>
          <Badge variant="outline" className="gap-1">
            <Activity className="h-3 w-3 text-lume-lime" /> CONNECTED
          </Badge>
        </div>
        <MissionClock />
        <div className="flex items-center gap-2">{actions}</div>
      </header>

      <div className="flex min-h-0 flex-1">
        {/* Left navigation rail */}
        <nav className="hidden w-60 shrink-0 flex-col gap-1 border-r border-border p-2 md:flex">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon
            const active = item.id === activePhase
            return (
              <a
                key={item.id}
                href={item.href}
                className={cn(
                  "flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors",
                  active
                    ? "bg-primary/15 text-primary border border-primary/40"
                    : "text-muted-foreground hover:bg-border/20 hover:text-foreground",
                )}
              >
                <Icon className="h-4 w-4" />
                <span className="truncate">{item.label}</span>
                {active ? (
                  <span className="ml-auto h-1.5 w-1.5 rounded-full bg-lume-lime" />
                ) : null}
              </a>
            )
          })}
        </nav>

        {/* Main content */}
        <main className="min-w-0 flex-1 overflow-auto">
          <div className="flex items-end justify-between border-b border-border px-6 py-4">
            <div>
              {eyebrow ? (
                <div className="status-label text-lume-orange">{eyebrow}</div>
              ) : null}
              <h1 className="font-display text-2xl font-semibold">{title}</h1>
            </div>
          </div>
          <div className="p-6">{children}</div>
        </main>
      </div>
    </div>
  )
}

export default MissionShell
