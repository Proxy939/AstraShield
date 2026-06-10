"use client"
/** SCREEN 05 - Phase 4: Conjunction Detection */
import * as React from "react"
import { Filter } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { RiskBadge, TelemetryCard } from "@/components/mission/widgets"
import { conjunctionEvents as mockEvents } from "@/lib/mock-data"
import { useLiveEvents } from "@/lib/socket"

export default function ConjunctionDetection() {
  const liveEvents = useLiveEvents(mockEvents)
  const [activeFilter, setActiveFilter] = React.useState<"all" | "HIGH" | "MID" | "LOW">("all")

  const filteredEvents = React.useMemo(() => {
    if (activeFilter === "all") return liveEvents
    return liveEvents.filter((e) => e.tier === activeFilter)
  }, [liveEvents, activeFilter])

  const highRiskCount = React.useMemo(() => {
    return liveEvents.filter((e) => e.tier === "HIGH").length
  }, [liveEvents])

  const midRiskCount = React.useMemo(() => {
    return liveEvents.filter((e) => e.tier === "MID").length
  }, [liveEvents])

  return (
    <MissionShell
      activePhase={4}
      title="Conjunction Detection"
      eyebrow="PHASE 04"
      actions={<Button size="sm" variant="outline"><Filter className="h-3.5 w-3.5" /> FILTERS</Button>}
    >
      <div className="mb-6 grid gap-4 sm:grid-cols-4">
        <TelemetryCard label="Pairs Screened" value="1,796" tier="LOW" />
        <TelemetryCard label="Close Approaches" value={String(liveEvents.length)} tier="MID" hint="< 5 km gate" />
        <TelemetryCard label="High Risk" value={String(highRiskCount)} tier="HIGH" hint="Pc > 1e-4" />
        <TelemetryCard label="Next TCA" value={liveEvents[0]?.tca || "00:14:22Z"} tier="MID" />
      </div>

      <Tabs 
        defaultValue="all" 
        className="mb-4"
        onValueChange={(val) => setActiveFilter(val as "all" | "HIGH" | "MID" | "LOW")}
      >
        <TabsList>
          <TabsTrigger value="all">ALL ({liveEvents.length})</TabsTrigger>
          <TabsTrigger value="HIGH">HIGH ({highRiskCount})</TabsTrigger>
          <TabsTrigger value="MID">MID ({midRiskCount})</TabsTrigger>
          <TabsTrigger value="LOW">LOW ({liveEvents.length - highRiskCount - midRiskCount})</TabsTrigger>
        </TabsList>
      </Tabs>

      <Card>
        <CardHeader><CardTitle>Conjunction Events</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Event</TableHead>
                <TableHead>Primary</TableHead>
                <TableHead>Secondary</TableHead>
                <TableHead>Miss (km)</TableHead>
                <TableHead>Pc</TableHead>
                <TableHead>TCA</TableHead>
                <TableHead>Tier</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {filteredEvents.map((e) => (
                <TableRow key={e.id}>
                  <TableCell className="text-foreground">{e.id}</TableCell>
                  <TableCell>{e.primary}</TableCell>
                  <TableCell>{e.secondary}</TableCell>
                  <TableCell>{e.missKm.toFixed(2)}</TableCell>
                  <TableCell>{e.pc.toExponential(1)}</TableCell>
                  <TableCell>{e.tca}</TableCell>
                  <TableCell><RiskBadge tier={e.tier} /></TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </MissionShell>
  )
}
