"use client"
/** SCREEN 08 - Phase 7: Backend Real-time Monitor */
import * as React from "react"
import { MissionShell } from "@/components/mission/MissionShell"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { TelemetryCard } from "@/components/mission/widgets"
import { services as mockServices } from "@/lib/mock-data"
import { fetchHealth, type HealthStatus } from "@/lib/api"

export default function BackendRealtimeMonitor() {
  const [health, setHealth] = React.useState<HealthStatus | null>(null)

  React.useEffect(() => {
    fetchHealth().then(setHealth)
    const interval = setInterval(() => {
      fetchHealth().then(setHealth)
    }, 5000)
    return () => clearInterval(interval)
  }, [])

  const liveServices = React.useMemo(() => {
    if (health?.services && health.services.length > 0) {
      return health.services.map((s) => {
        const mock = mockServices.find((m) => m.name === s.name)
        const upperStatus = (s.status || "").toUpperCase()
        return {
          name: s.name,
          status: upperStatus === "OK" ? "HEALTHY" : upperStatus || "HEALTHY",
          cpu: s.cpu ?? mock?.cpu ?? 0,
          mem: s.mem ?? mock?.mem ?? 0,
          rps: s.rps ?? mock?.rps ?? 0,
        }
      })
    }
    return mockServices
  }, [health])

  const totalRps = React.useMemo(() => {
    return liveServices.reduce((sum, s) => sum + (s.rps ?? 0), 0)
  }, [liveServices])

  return (
    <MissionShell activePhase={7} title="Backend Real-time Monitor" eyebrow="PHASE 07">
      <div className="mb-6 grid gap-4 sm:grid-cols-4">
        <TelemetryCard label="WS Clients" value="4" tier="LOW" />
        <TelemetryCard label="Msgs / s" value={totalRps.toLocaleString()} tier="LOW" />
        <TelemetryCard label="P99 Latency" value="12 ms" tier="LOW" />
        <TelemetryCard label="Errors / min" value="0" tier="LOW" />
      </div>

      <Card>
        <CardHeader><CardTitle>Service Health</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Service</TableHead>
                <TableHead>Status</TableHead>
                <TableHead className="w-40">CPU</TableHead>
                <TableHead className="w-40">Memory</TableHead>
                <TableHead>RPS</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {liveServices.map((s) => (
                <TableRow key={s.name}>
                  <TableCell className="text-foreground">{s.name}</TableCell>
                  <TableCell>
                    <Badge variant={s.status === "HEALTHY" ? "low" : "mid"}>{s.status}</Badge>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center gap-2">
                      <Progress value={s.cpu} className="w-24" indicatorClassName={s.cpu > 80 ? "bg-lume-red" : "bg-lume-lime"} />
                      <span>{s.cpu}%</span>
                    </div>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center gap-2">
                      <Progress value={s.mem} className="w-24" indicatorClassName={s.mem > 80 ? "bg-lume-red" : "bg-lume-lime"} />
                      <span>{s.mem}%</span>
                    </div>
                  </TableCell>
                  <TableCell>{s.rps.toLocaleString()}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </MissionShell>
  )
}
