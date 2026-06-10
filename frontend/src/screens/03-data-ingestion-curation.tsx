"use client"
/** SCREEN 03 - Phase 2: Data Ingestion & Curation */
import * as React from "react"
import { RefreshCw } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { TelemetryCard } from "@/components/mission/widgets"
import { ingestionSources } from "@/lib/mock-data"
import { fetchHealth, type HealthStatus } from "@/lib/api"

export default function DataIngestionCuration() {
  const [health, setHealth] = React.useState<HealthStatus | null>(null)

  React.useEffect(() => {
    fetchHealth().then(setHealth)
    const interval = setInterval(() => {
      fetchHealth().then(setHealth)
    }, 5000)
    return () => clearInterval(interval)
  }, [])

  const totalObjectsVal = React.useMemo(() => {
    return health ? health.total_objects.toLocaleString() : "36,342"
  }, [health])

  return (
    <MissionShell
      activePhase={2}
      title="Data Ingestion & Curation"
      eyebrow="PHASE 02"
      actions={<Button size="sm" variant="lume"><RefreshCw className="h-3.5 w-3.5" /> RE-SYNC</Button>}
    >
      <div className="mb-6 grid gap-4 sm:grid-cols-3">
        <TelemetryCard label="Total Objects" value={totalObjectsVal} tier="LOW" hint="deduplicated catalog" />
        <TelemetryCard label="Curated / Hr" value="4,118" tier="LOW" />
        <TelemetryCard label="Rejected (bad TLE)" value="212" tier="MID" hint="checksum / epoch drift" />
      </div>

      <Card>
        <CardHeader><CardTitle>Source Feeds</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Source</TableHead>
                <TableHead>Records</TableHead>
                <TableHead>Latency</TableHead>
                <TableHead>Updated</TableHead>
                <TableHead>Status</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {ingestionSources.map((s) => (
                <TableRow key={s.name}>
                  <TableCell className="text-foreground">{s.name}</TableCell>
                  <TableCell>{s.records.toLocaleString()}</TableCell>
                  <TableCell>{s.latencyMs} ms</TableCell>
                  <TableCell>{s.updated}</TableCell>
                  <TableCell>
                    <Badge variant={s.status === "OK" ? "low" : "mid"}>{s.status}</Badge>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </MissionShell>
  )
}
