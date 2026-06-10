"use client"
/** SCREEN 10 - Phase 9: SDR Ground Station Monitor */
import * as React from "react"
import { Radio } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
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
import { groundStations as mockGroundStations, type GroundStation } from "@/lib/mock-data"
import { fetchSdrPasses } from "@/lib/api"

export default function SdrGroundStationMonitor() {
  const [stations, setStations] = React.useState<GroundStation[]>([])

  React.useEffect(() => {
    fetchSdrPasses().then((res) => {
      if (res && res.length > 0) {
        setStations(res as GroundStation[])
      }
    })
    const interval = setInterval(() => {
      fetchSdrPasses().then((res) => {
        if (res && res.length > 0) {
          setStations(res as GroundStation[])
        }
      })
    }, 5000)
    return () => clearInterval(interval)
  }, [])

  const liveStations = React.useMemo(() => {
    return stations && stations.length > 0 ? stations : mockGroundStations
  }, [stations])

  const stationsOnline = React.useMemo(() => {
    const total = liveStations.length
    const online = liveStations.filter((s) => s.status && s.status !== "OFFLINE" && s.status !== "IDLE").length
    return `${online} / ${total}`
  }, [liveStations])

  const activePasses = React.useMemo(() => {
    return liveStations.filter((s) => s.status && s.status.includes("TRACK")).length
  }, [liveStations])

  return (
    <MissionShell activePhase={9} title="SDR Ground Station Monitor" eyebrow="PHASE 09">
      <div className="mb-6 grid gap-4 sm:grid-cols-4">
        <TelemetryCard label="Stations Online" value={stationsOnline} tier="MID" />
        <TelemetryCard label="Active Passes" value={String(activePasses)} tier="LOW" />
        <TelemetryCard label="Center Freq" value="137.10 MHz" tier="LOW" />
        <TelemetryCard label="SNR" value="18.4 dB" tier="LOW" />
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader><CardTitle className="flex items-center gap-2"><Radio className="h-4 w-4" /> Station Network</CardTitle></CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Station</TableHead>
                  <TableHead>Band</TableHead>
                  <TableHead>Satellite</TableHead>
                  <TableHead>Elev.</TableHead>
                  <TableHead>Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {liveStations.map((g) => (
                  <TableRow key={g.id}>
                    <TableCell className="text-foreground">{g.id}</TableCell>
                    <TableCell>{g.band}</TableCell>
                    <TableCell>{g.satellite}</TableCell>
                    <TableCell>{g.elevation}°</TableCell>
                    <TableCell>
                      <Badge variant={(g.status && g.status.includes("TRACK")) ? "low" : "outline"}>{g.status || "IDLE"}</Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle>Waterfall · GS-SVALBARD</CardTitle></CardHeader>
          <CardContent>
            <div className="h-56 w-full overflow-hidden rounded-sm bg-gradient-to-b from-lume-lime/10 via-lume-orange/10 to-background">
              <div className="flex h-full items-center justify-center">
                <span className="status-label text-muted-foreground">LIVE SDR SPECTRUM</span>
              </div>
            </div>
            <div className="mt-3 telemetry text-xs text-muted-foreground">
              METEOR-M2 LRPT · doppler -2.41 kHz · lock OK
            </div>
          </CardContent>
        </Card>
      </div>
    </MissionShell>
  )
}
