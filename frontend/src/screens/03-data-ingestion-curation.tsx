"use client"
/** SCREEN 03 - Phase 2: Data Ingestion & Curation */
import * as React from "react"
import { RefreshCw, Cloud, Binary, Filter, Layers, PlusCircle, Database } from "lucide-react"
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
import { ingestionSources, injectedGroundTruth } from "@/lib/mock-data"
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
      actions={
        <Button size="sm" variant="lume">
          <RefreshCw className="h-3.5 w-3.5" /> RE-SYNC
        </Button>
      }
    >
      {/* Top statistics cards */}
      <div className="mb-6 grid gap-4 sm:grid-cols-3">
        <TelemetryCard label="Total Objects" value={totalObjectsVal} tier="LOW" hint="deduplicated catalog" />
        <TelemetryCard label="Curated / Hr" value="4,118" tier="LOW" />
        <TelemetryCard label="Rejected (bad TLE)" value="212" tier="MID" hint="checksum / epoch drift" />
      </div>

      {/* Curation Pipeline Strip */}
      <Card className="mb-6">
        <CardHeader className="pb-3 border-b border-border/40">
          <CardTitle className="text-sm font-mono uppercase tracking-wider text-primary font-bold">
            Curation Pipeline
          </CardTitle>
        </CardHeader>
        <CardContent className="pt-4">
          <div className="flex flex-wrap items-center gap-3">
            {/* Step 1 */}
            <div className="flex items-center gap-2 bg-secondary/50 border border-border/40 px-3 py-1.5 rounded text-xs text-lume-lime font-mono">
              <Cloud className="h-3.5 w-3.5 text-lume-lime" /> Fetch (CelesTrak GP)
            </div>
            
            <span className="text-muted-foreground text-xs font-bold font-mono">→</span>
            
            {/* Step 2 */}
            <div className="flex items-center gap-2 bg-secondary/50 border border-border/40 px-3 py-1.5 rounded text-xs text-lume-lime font-mono">
              <Binary className="h-3.5 w-3.5 text-lume-lime" /> Parse SGP4 (twoline2rv)
            </div>

            <span className="text-muted-foreground text-xs font-bold font-mono">→</span>

            {/* Step 3 */}
            <div className="flex items-center gap-2 bg-secondary/50 border border-border/40 px-3 py-1.5 rounded text-xs text-lume-lime font-mono">
              <Filter className="h-3.5 w-3.5 text-lume-lime" /> Altitude-Band Filter
            </div>

            <span className="text-muted-foreground text-xs font-bold font-mono">→</span>

            {/* Step 4 */}
            <div className="flex items-center gap-2 bg-secondary/50 border border-border/40 px-3 py-1.5 rounded text-xs text-lume-lime font-mono">
              <Layers className="h-3.5 w-3.5 text-lume-lime" /> Dedup
            </div>

            <span className="text-muted-foreground text-xs font-bold font-mono">→</span>

            {/* Step 5 */}
            <div className="flex items-center gap-2 bg-secondary/50 border border-border/40 px-3 py-1.5 rounded text-xs text-lume-lime font-mono">
              <PlusCircle className="h-3.5 w-3.5 text-lume-lime" /> Inject Ground-Truth
            </div>

            <span className="text-muted-foreground text-xs font-bold font-mono">→</span>

            {/* Step 6 */}
            <div className="relative pt-4">
              <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-[#050508] border border-border/50 text-[9px] font-mono px-1 py-0.5 rounded text-muted-foreground whitespace-nowrap tracking-wider">
                MAX_OBJECTS ~2k
              </div>
              <div className="flex items-center gap-2 bg-secondary/50 border border-border/40 px-3 py-1.5 rounded text-xs text-lume-lime font-mono">
                <Database className="h-3.5 w-3.5 text-lume-lime" /> Cache (Offline)
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Grid panels */}
      <div className="grid grid-cols-12 gap-6">
        
        {/* Source Feeds Card (8 cols) */}
        <Card className="col-span-12 lg:col-span-8">
          <CardHeader className="border-b border-border/40 pb-3">
            <CardTitle className="text-sm font-mono uppercase tracking-wider text-primary font-bold">
              Source Feeds
            </CardTitle>
          </CardHeader>
          <CardContent className="pt-4">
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
                    <TableCell className="text-foreground font-mono text-xs">{s.name}</TableCell>
                    <TableCell className="font-mono text-xs">{s.records.toLocaleString()}</TableCell>
                    <TableCell className="font-mono text-xs">{s.latencyMs} ms</TableCell>
                    <TableCell className="font-mono text-xs">{s.updated}</TableCell>
                    <TableCell>
                      <Badge variant={s.status === "OK" ? "low" : "mid"} className="font-mono text-[10px]">
                        {s.status}
                      </Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>

        {/* Injected Ground-Truth Card (4 cols) */}
        <Card className="col-span-12 lg:col-span-4 flex flex-col justify-between">
          <div>
            <CardHeader className="border-b border-border/40 pb-3">
              <CardTitle className="text-sm font-mono uppercase tracking-wider text-primary font-bold">
                Injected Ground-Truth
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-4 flex flex-col gap-3">
              {injectedGroundTruth.map((item, idx) => (
                <div 
                  key={idx} 
                  className="flex items-center justify-between bg-secondary/30 border border-border/40 px-3 py-2 rounded-sm font-mono text-xs hover:border-primary/30 transition-colors"
                >
                  <span className="text-foreground">
                    {item.name} {item.id ? <span className="text-muted-foreground text-[10px]">({item.id})</span> : null}
                  </span>
                  <Badge variant="low" className="text-[9px] font-mono leading-none tracking-wider px-1.5 py-0.5">
                    {item.status}
                  </Badge>
                </div>
              ))}
            </CardContent>
          </div>
          <div className="p-4 border-t border-border/30 text-center bg-secondary/10">
            <p className="font-mono text-[10px] italic text-muted-foreground leading-relaxed">
              deterministic, cached,
            </p>
            <p className="font-mono text-[10px] italic text-muted-foreground leading-relaxed">
              reproducible offline
            </p>
          </div>
        </Card>

      </div>
    </MissionShell>
  )
}
