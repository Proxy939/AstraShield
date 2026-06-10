"use client"
/** SCREEN 02 - Phase 1: Foundation & Configuration */
import * as React from "react"
import { Save, RotateCcw } from "lucide-react"
import { MissionShell } from "@/components/mission/MissionShell"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Switch } from "@/components/ui/switch"
import { Slider } from "@/components/ui/slider"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"

export default function FoundationConfiguration() {
  return (
    <MissionShell
      activePhase={1}
      title="Foundation & Configuration"
      eyebrow="PHASE 01"
      actions={
        <>
          <Button size="sm" variant="outline"><RotateCcw className="h-3.5 w-3.5" /> RESET</Button>
          <Button size="sm" variant="lume"><Save className="h-3.5 w-3.5" /> SAVE CONFIG</Button>
        </>
      }
    >
      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader><CardTitle>Screening Filters</CardTitle></CardHeader>
          <CardContent className="space-y-5">
            <div className="space-y-2">
              <Label>Altitude Filter (km)</Label>
              <Slider defaultValue={[50]} min={0} max={500} step={5} />
              <div className="telemetry text-xs text-muted-foreground">ALTITUDE_FILTER_KM = 50.0</div>
            </div>
            <div className="space-y-2">
              <Label>Inclination Filter (deg)</Label>
              <Slider defaultValue={[5]} min={0} max={45} step={0.5} />
              <div className="telemetry text-xs text-muted-foreground">INCLINATION_FILTER_DEG = 5.0</div>
            </div>
            <div className="space-y-2">
              <Label>Close-Approach Gate (km)</Label>
              <Input defaultValue="5.0" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle>Runtime Mode</CardTitle></CardHeader>
          <CardContent className="space-y-5">
            <div className="space-y-2">
              <Label>Data Mode</Label>
              <Select defaultValue="live">
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="live">LIVE (network)</SelectItem>
                  <SelectItem value="offline">OFFLINE (frozen timeline)</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2">
              <Label>Propagation Horizon</Label>
              <Select defaultValue="7d">
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="24h">24 hours</SelectItem>
                  <SelectItem value="7d">7 days</SelectItem>
                  <SelectItem value="30d">30 days</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <ToggleRow label="Enable SDR ground feed" defaultChecked />
            <ToggleRow label="Enable agentic maneuver planner" defaultChecked />
            <ToggleRow label="100px mission grid overlay" />
          </CardContent>
        </Card>
      </div>
    </MissionShell>
  )
}

function ToggleRow({ label, defaultChecked }: { label: string; defaultChecked?: boolean }) {
  return (
    <div className="flex items-center justify-between">
      <Label className="normal-case tracking-normal">{label}</Label>
      <Switch defaultChecked={defaultChecked} />
    </div>
  )
}
