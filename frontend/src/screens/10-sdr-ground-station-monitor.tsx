"use client"
/** SCREEN 10 - Phase 9: SDR Ground Station Monitor */
import * as React from "react"
import { Radio, Compass, Calendar, Image as ImageIcon, Sliders, Power, Activity } from "lucide-react"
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
import { getSocket } from "@/lib/socket"
import noaa19Decode from "@/assets/noaa19_decode.png"
import noaa15Decode from "@/assets/noaa15_decode.png"

interface SdrPass {
  satellite: string
  aos_utc: string
  los_utc: string
  max_elevation_deg: number
  frequency_mhz: number
  mode: string
}

export default function SdrGroundStationMonitor() {
  const [stations, setStations] = React.useState<GroundStation[]>([])
  const [rawPasses, setRawPasses] = React.useState<SdrPass[]>([])
  
  // Interactive RF Front-End state
  const [centerFreq, setCenterFreq] = React.useState("137.900")
  const [lnaGain, setLnaGain] = React.useState(38.6)
  const [biasTee, setBiasTee] = React.useState(true)
  
  // Dynamic signal telemetry state
  const [snr, setSnr] = React.useState(24.2)
  const [azimuth, setAzimuth] = React.useState(142.5)
  const [elevation, setElevation] = React.useState(34.1)
  const [nextAosText, setNextAosText] = React.useState("METEOR-M2-4 in --:--:--")
  const [signalClass, setSignalClass] = React.useState("NOISE")
  const [confidence, setConfidence] = React.useState(1.0)

  const hasSocketTelemetryRef = React.useRef(false)

  // Live FFT peak values state
  const [fftPath, setFftPath] = React.useState("")
  const [fftFillPath, setFftFillPath] = React.useState("")

  // Fetch passes data from the backend
  React.useEffect(() => {
    const loadData = () => {
      fetchSdrPasses().then((res) => {
        if (res && res.length > 0) {
          setStations(res)
        }
      })

      // Fetch raw passes via relative fetch directly to have full SdrPass objects
      fetch("/api/sdr/passes")
        .then((res) => res.json())
        .then((data) => {
          if (Array.isArray(data) && data.length > 0) {
            setRawPasses(data as SdrPass[])
          }
        })
        .catch(() => {})
    }

    loadData()
    const interval = setInterval(loadData, 5000)
    return () => clearInterval(interval)
  }, [])

  // Listen to Socket.IO live SDR telemetry events
  React.useEffect(() => {
    const socket = getSocket()
    const onTelemetry = (data: any) => {
      if (data) {
        hasSocketTelemetryRef.current = true
        setSignalClass(data.signal_class || "NOISE")
        setConfidence(data.confidence || 1.0)
        setSnr(data.snr || 2.0)
        setAzimuth(data.azimuth || 0.0)
        setElevation(data.elevation || 0.0)
      }
    }
    socket.on("sdr_telemetry", onTelemetry)
    return () => {
      socket.off("sdr_telemetry", onTelemetry)
    }
  }, [])

  // Fluctuating telemetry (simulation ticks)
  React.useEffect(() => {
    let t = 0
    const interval = setInterval(() => {
      t += 0.1
      
      if (!hasSocketTelemetryRef.current) {
        // Fluctuate SNR slightly
        setSnr((prev) => {
          const noise = Math.sin(t) * 0.3 + (Math.random() - 0.5) * 0.1
          return Math.max(10, Math.min(40, parseFloat((24.2 + noise).toFixed(1))))
        })

        // Increment Azimuth slowly and wrap around
        setAzimuth((prev) => {
          const next = prev + 0.15
          return next >= 360 ? 0 : parseFloat(next.toFixed(1))
        })

        // Fluctuate Elevation gently
        setElevation((prev) => {
          const base = 34.1 + Math.sin(t * 0.5) * 8
          return Math.max(0, Math.min(90, parseFloat(base.toFixed(1))))
        })
      }

      // Dynamic FFT wiggling (always run for visual waterfall effect)
      const points: { x: number; y: number }[] = []
      const width = 100
      const height = 100
      
      for (let i = 0; i <= 40; i++) {
        const x = (i / 40) * width
        
        // Target index for Carrier Marker (45% -> approx index 18)
        const distToCarrier = Math.abs(i - 18)
        const carrierPeak = distToCarrier === 0 ? 75 : Math.max(0, 65 - distToCarrier * 10)
        
        // Target index for other peaks (e.g. 70% -> approx index 28)
        const distToOther = Math.abs(i - 28)
        const otherPeak = distToOther === 0 ? 35 : Math.max(0, 25 - distToOther * 7)
        
        const noise = Math.sin(i * 0.6 + t * 2) * 4 + Math.cos(i * 1.3 - t * 3) * 2.5 + Math.random() * 3
        const val = Math.max(8, 85 - (carrierPeak + otherPeak + noise))
        points.push({ x, y: val })
      }
      
      let pathD = `M 0 100 L 0 ${points[0].y.toFixed(1)}`
      for (let i = 1; i < points.length; i++) {
        pathD += ` L ${points[i].x.toFixed(1)} ${points[i].y.toFixed(1)}`
      }
      const fillD = pathD + ` L 100 100 Z`
      const strokeD = pathD.replace("M 0 100 L 0", "M 0")
      
      setFftPath(strokeD)
      setFftFillPath(fillD)
    }, 100)

    return () => clearInterval(interval)
  }, [])

  // AOS Countdown logic
  React.useEffect(() => {
    const updateCountdown = () => {
      if (rawPasses.length === 0) return
      
      const now = new Date()
      // Find the next upcoming pass (where aos_utc is in the future)
      const nextPass = rawPasses.find((p) => new Date(p.aos_utc) > now)
      
      if (!nextPass) {
        setNextAosText("No upcoming passes")
        return
      }

      const diffMs = new Date(nextPass.aos_utc).getTime() - now.getTime()
      const totalSecs = Math.floor(diffMs / 1000)
      
      if (totalSecs <= 0) {
        setNextAosText(`${nextPass.satellite} AOS NOW`)
        return
      }

      const hrs = String(Math.floor(totalSecs / 3600)).padStart(2, "0")
      const mins = String(Math.floor((totalSecs % 3600) / 60)).padStart(2, "0")
      const secs = String(totalSecs % 60).padStart(2, "0")
      
      setNextAosText(`${nextPass.satellite} in ${hrs}:${mins}:${secs}`)
    }

    const timer = setInterval(updateCountdown, 1000)
    updateCountdown()
    return () => clearInterval(timer)
  }, [rawPasses])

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

  // Helper to format ISO-8601 strings into readable HH:MM:SSZ
  const formatTime = (isoStr?: string) => {
    if (!isoStr) return "--:--:--Z"
    const d = new Date(isoStr)
    const hh = String(d.getUTCHours()).padStart(2, "0")
    const mm = String(d.getUTCMinutes()).padStart(2, "0")
    const ss = String(d.getUTCSeconds()).padStart(2, "0")
    return `${hh}:${mm}:${ss}Z`
  }

  return (
    <MissionShell activePhase={9} title="SDR Ground Station Monitor" eyebrow="PHASE 09">
      {/* Top dashboard summary cards */}
      <div className="mb-6 grid gap-4 sm:grid-cols-5">
        <TelemetryCard label="Stations Online" value={stationsOnline} tier="MID" />
        <TelemetryCard label="Active Passes" value={String(activePasses)} tier="LOW" />
        <TelemetryCard label="Center Freq" value={`${centerFreq} MHz`} tier="LOW" />
        <TelemetryCard label="SNR" value={`${snr.toFixed(1)} dB`} tier={snr > 20 ? "LOW" : "MID"} />
        <TelemetryCard label="Signal Class" value={`${signalClass} (${Math.round(confidence * 100)}%)`} tier={signalClass !== "NOISE" ? "LOW" : "MID"} />
      </div>

      {/* Main Grid */}
      <div className="grid grid-cols-12 gap-6">
        
        {/* Left Column: Tuner, Waterfall & Stations Network (8/12 cols) */}
        <div className="col-span-12 lg:col-span-8 flex flex-col gap-6">
          
          {/* RF Front-End Controller */}
          <Card>
            <CardHeader className="border-b border-border/40 pb-3">
              <CardTitle className="flex items-center justify-between text-sm uppercase tracking-wider font-mono text-primary font-bold">
                <span className="flex items-center gap-2">
                  <Sliders className="h-4 w-4 text-primary" />
                  RF Front-End Controls
                </span>
                <Badge variant={biasTee ? "low" : "outline"} className="font-mono text-[10px]">
                  {biasTee ? "ACTIVE" : "STDBY"}
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-4 grid grid-cols-1 md:grid-cols-3 gap-4">
              
              {/* Center Freq Input */}
              <div className="bg-secondary/40 border border-border/50 p-3 rounded-md flex flex-col gap-1">
                <span className="font-mono text-[10px] text-muted-foreground uppercase tracking-widest">
                  Center Freq
                </span>
                <div className="flex items-center justify-between">
                  <input
                    type="text"
                    value={centerFreq}
                    onChange={(e) => setCenterFreq(e.target.value)}
                    className="bg-transparent border-none text-lume-lime font-mono text-xl p-0 focus:ring-0 w-24 focus:outline-none"
                  />
                  <span className="font-mono text-xs text-muted-foreground">MHz</span>
                </div>
              </div>

              {/* LNA Gain Slider */}
              <div className="bg-secondary/40 border border-border/50 p-3 rounded-md flex flex-col justify-between">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] text-muted-foreground uppercase tracking-widest">
                    LNA Gain
                  </span>
                  <span className="font-mono text-xs text-lume-lime">{lnaGain.toFixed(1)} dB</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="49.6"
                  step="0.1"
                  value={lnaGain}
                  onChange={(e) => setLnaGain(parseFloat(e.target.value))}
                  className="w-full accent-lume-lime h-1 bg-border/50 rounded appearance-none cursor-pointer mt-1"
                />
              </div>

              {/* Bias-Tee & Live SNR */}
              <div className="bg-secondary/40 border border-border/50 p-3 rounded-md flex flex-col justify-between">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] text-muted-foreground uppercase tracking-widest">
                    Bias-Tee
                  </span>
                  <button
                    onClick={() => setBiasTee(!biasTee)}
                    className={`w-9 h-5 rounded-full relative transition-colors focus:outline-none border ${
                      biasTee 
                        ? "bg-lume-lime/20 border-lume-lime shadow-[0_0_10px_rgba(204,255,0,0.2)]" 
                        : "bg-muted border-border"
                    }`}
                  >
                    <span 
                      className={`absolute top-[2px] w-3.5 h-3.5 rounded-full transition-all ${
                        biasTee 
                          ? "right-1 bg-lume-lime shadow-[0_0_8px_rgba(204,255,0,0.8)]" 
                          : "left-1 bg-muted-foreground"
                      }`}
                    />
                  </button>
                </div>
                <div className="flex items-center justify-between mt-2">
                  <span className="font-mono text-[10px] text-muted-foreground uppercase tracking-widest">
                    Telemetry SNR
                  </span>
                  <span className="font-mono text-sm font-bold text-lume-lime">{snr.toFixed(1)} dB</span>
                </div>
              </div>

            </CardContent>
          </Card>

          {/* Baseband Waterfall & FFT Spectrum Card */}
          <Card className="flex-1 flex flex-col overflow-hidden">
            <CardHeader className="border-b border-border/40 pb-3 bg-secondary/20">
              <CardTitle className="flex items-center justify-between text-sm uppercase tracking-wider font-mono text-primary font-bold">
                <span className="flex items-center gap-2">
                  <Radio className="h-4 w-4 text-primary" />
                  Baseband Waterfall Spectrum
                </span>
                <div className="flex items-center gap-3 text-[10px] text-muted-foreground font-mono font-normal normal-case">
                  <Badge variant={signalClass === "NOISE" ? "outline" : "low"} className="text-[9px] font-mono font-bold">
                    CLASS: {signalClass} ({Math.round(confidence * 100)}%)
                  </Badge>
                  <span>BW: 120 kHz</span>
                  <span>FFT: 4096</span>
                  <span>FPS: 30</span>
                </div>
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0 flex flex-col flex-grow">
              
              {/* Dynamic FFT Peaks Display */}
              <div className="h-28 bg-[#050508] border-b border-border/50 relative overflow-hidden flex items-end px-4 shadow-[inset_0_-10px_20px_rgba(0,0,0,0.8)]">
                {/* Visualizer Grid overlay */}
                <div className="absolute inset-0 bg-[linear-gradient(rgba(204,255,0,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(204,255,0,0.03)_1px,transparent_1px)] bg-[size:10px_10px]"></div>
                
                {/* SVG path mapping */}
                <svg className="w-full h-full relative z-10 drop-shadow-[0_0_6px_rgba(204,255,0,0.5)]" preserveAspectRatio="none" viewBox="0 0 100 100">
                  <defs>
                    <linearGradient id="fftGrad" x1="0" x2="0" y1="0" y2="1">
                      <stop offset="0%" stopColor="#ccff00" stopOpacity="0.5" />
                      <stop offset="100%" stopColor="#ccff00" stopOpacity="0.0" />
                    </linearGradient>
                  </defs>
                  
                  {/* Dynamic wiggling filled area */}
                  {fftFillPath && <path d={fftFillPath} fill="url(#fftGrad)" />}
                  
                  {/* Dynamic wiggling outline stroke */}
                  {fftPath && <path d={fftPath} fill="none" stroke="#ccff00" strokeWidth="1.5" />}
                  
                  {/* Carrier red marker line */}
                  <line stroke="#ff3333" strokeDasharray="2,2" strokeWidth="1" x1="45" x2="45" y1="0" y2="100" />
                  <polygon fill="#ff3333" points="42,0 48,0 45,6" />
                </svg>
              </div>

              {/* Scrolling Waterfall animation panel */}
              <div className="h-56 relative bg-black overflow-hidden waterfall-anim mix-blend-screen">
                {/* Scanline overlay */}
                <div className="w-full h-[100px] z-10 absolute pointer-events-none bg-[linear-gradient(0deg,rgba(0,0,0,0)_0%,rgba(204,255,0,0.06)_50%,rgba(0,0,0,0)_100%)] opacity-30 animate-scanline"></div>
                {/* Digital noise overlay */}
                <div className="absolute inset-0 bg-[url('data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0IiBoZWlnaHQ9IjQiPgoJPHJlY3Qgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iIzAwMCIgZmlsbC1vcGFjaXR5PSIwLjEiLz4KPC9zdmc+')] opacity-40 mix-blend-overlay pointer-events-none"></div>
                <div className="absolute inset-0 bg-gradient-to-b from-black/60 to-transparent pointer-events-none"></div>
                <div className="absolute inset-0 flex items-center justify-center">
                  <span className="status-label text-muted-foreground/60 tracking-[0.2em] pointer-events-none">
                    LIVE SDR SPECTRUM
                  </span>
                </div>
              </div>

            </CardContent>
          </Card>

          {/* Station Network Table */}
          <Card>
            <CardHeader className="border-b border-border/40 pb-3">
              <CardTitle className="flex items-center gap-2 text-sm uppercase tracking-wider font-mono text-primary font-bold">
                <Radio className="h-4 w-4" /> Station Network status
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-4">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Station</TableHead>
                    <TableHead>Band</TableHead>
                    <TableHead>Satellite</TableHead>
                    <TableHead>Elevation</TableHead>
                    <TableHead>Status</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {liveStations.map((g) => (
                    <TableRow key={g.id}>
                      <TableCell className="text-foreground font-mono text-xs">{g.id}</TableCell>
                      <TableCell className="font-mono text-xs">{g.band}</TableCell>
                      <TableCell className="font-mono text-xs text-primary">{g.satellite}</TableCell>
                      <TableCell className="font-mono text-xs">{g.elevation}°</TableCell>
                      <TableCell>
                        <Badge variant={(g.status && g.status.includes("TRACK")) ? "low" : "outline"} className="text-[10px] font-mono">
                          {g.status || "IDLE"}
                        </Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>

        </div>

        {/* Right Column: Rotator circular dials, passes list & image decodes (4/12 cols) */}
        <div className="col-span-12 lg:col-span-4 flex flex-col gap-6">
          
          {/* Circular Needle Gauges */}
          <Card>
            <CardHeader className="border-b border-border/40 pb-3">
              <CardTitle className="flex items-center justify-between text-sm uppercase tracking-wider font-mono text-primary font-bold">
                <span className="flex items-center gap-2">
                  <Compass className="h-4 w-4 text-primary" />
                  Antenna Tracking
                </span>
                <span className="font-mono text-[9px] text-lume-lime animate-pulse">
                  ONLINE
                </span>
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-4 flex flex-col gap-4">
              
              <div className="grid grid-cols-2 gap-4 text-center">
                
                {/* Azimuth Circular Dial */}
                <div className="relative bg-secondary/20 border border-border/40 p-4 rounded-full aspect-square flex flex-col justify-center items-center shadow-[inset_0_0_15px_rgba(0,0,0,0.6)]">
                  <div className="absolute inset-2 border-2 border-dashed border-border/30 rounded-full animate-[spin_60s_linear_infinite]" />
                  <div className="absolute inset-4 border border-border/20 rounded-full" />
                  
                  {/* needle */}
                  <div 
                    className="absolute top-1/2 left-1/2 w-0.5 h-[45%] bg-lume-orange z-10 origin-top" 
                    style={{ 
                      transform: `rotate(${azimuth}deg) translateY(-100%)`,
                      boxShadow: "0 0 6px #ff8c00" 
                    }} 
                  />
                  
                  <div className="relative z-20 bg-background/70 backdrop-blur-sm p-1.5 rounded-full border border-border/30">
                    <div className="font-mono text-[8px] text-muted-foreground uppercase tracking-widest leading-none mb-1">Azimuth</div>
                    <div className="font-mono text-base font-bold text-primary leading-none">{azimuth}°</div>
                    <div className="font-mono text-[8px] text-lume-orange mt-1 leading-none">CMD: {azimuth}°</div>
                  </div>
                </div>

                {/* Elevation Circular Dial */}
                <div className="relative bg-secondary/20 border border-border/40 p-4 rounded-full aspect-square flex flex-col justify-center items-center shadow-[inset_0_0_15px_rgba(0,0,0,0.6)]">
                  <div className="absolute inset-2 border-2 border-dashed border-border/30 rounded-full" />
                  <div className="absolute inset-4 border border-border/20 rounded-full" />
                  
                  {/* needle */}
                  <div 
                    className="absolute top-1/2 left-1/2 w-0.5 h-[45%] bg-lume-orange z-10 origin-top" 
                    style={{ 
                      transform: `rotate(${elevation}deg) translateY(-100%)`,
                      boxShadow: "0 0 6px #ff8c00" 
                    }} 
                  />
                  
                  <div className="relative z-20 bg-background/70 backdrop-blur-sm p-1.5 rounded-full border border-border/30">
                    <div className="font-mono text-[8px] text-muted-foreground uppercase tracking-widest leading-none mb-1">Elevation</div>
                    <div className="font-mono text-base font-bold text-primary leading-none">{elevation}°</div>
                    <div className="font-mono text-[8px] text-lume-orange mt-1 leading-none">CMD: {elevation}°</div>
                  </div>
                </div>

              </div>

              {/* Hardware Connection Card */}
              <div className="flex justify-between items-center px-3 py-2 bg-secondary/30 border border-border/30 rounded-sm">
                <span className="font-mono text-[10px] text-muted-foreground">
                  HW: Arduino Nano + SG90
                </span>
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-lume-lime animate-pulse shadow-[0_0_6px_rgba(204,255,0,0.8)]" />
                  <span className="font-mono text-[10px] text-lume-lime font-bold">LINK OK</span>
                </div>
              </div>

            </CardContent>
          </Card>

          {/* Upcoming passes schedule */}
          <Card className="flex-grow flex flex-col">
            <CardHeader className="border-b border-border/40 pb-3">
              <CardTitle className="flex items-center justify-between text-sm uppercase tracking-wider font-mono text-primary font-bold">
                <span className="flex items-center gap-2">
                  <Calendar className="h-4 w-4 text-primary" />
                  Upcoming Passes
                </span>
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-4 flex flex-col flex-grow">
              
              {/* Live countdown tag */}
              <div className="mb-3 p-2 bg-secondary/40 border border-border/40 rounded flex items-center gap-2">
                <Activity className="h-3.5 w-3.5 text-lume-lime animate-pulse" />
                <div className="flex-1 min-w-0">
                  <div className="font-mono text-[9px] text-muted-foreground uppercase tracking-wider">Next AOS Alert</div>
                  <div className="font-mono text-xs font-bold text-lume-lime truncate">{nextAosText}</div>
                </div>
              </div>

              {/* Passes List scroll container */}
              <div className="flex flex-col gap-2 overflow-y-auto max-h-[280px] pr-1">
                {rawPasses.length > 0 ? (
                  rawPasses.slice(0, 8).map((p, idx) => (
                    <div key={idx} className="bg-secondary/20 border border-border/40 p-2.5 rounded-sm flex flex-col gap-1 hover:border-primary/40 transition-colors">
                      <div className="flex justify-between items-center">
                        <span className="font-mono text-xs font-bold text-primary">{p.satellite}</span>
                        <span className="font-mono text-[10px] text-lume-lime">{formatTime(p.aos_utc)}</span>
                      </div>
                      <div className="flex justify-between font-mono text-[10px] text-muted-foreground">
                        <span>Max El: {p.max_elevation_deg}°</span>
                        <span>{p.frequency_mhz.toFixed(3)} MHz · {p.mode}</span>
                      </div>
                    </div>
                  ))
                ) : (
                  // Fallbacks if data loading
                  <div className="text-center font-mono text-xs text-muted-foreground py-6">
                    Calculating upcoming passes...
                  </div>
                )}
              </div>

            </CardContent>
          </Card>

          {/* Decoded weather image gallery */}
          <Card>
            <CardHeader className="border-b border-border/40 pb-3">
              <CardTitle className="flex items-center gap-2 text-sm uppercase tracking-wider font-mono text-primary font-bold">
                <ImageIcon className="h-4 w-4 text-primary" />
                Latest Decodes (APT)
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-4 grid grid-cols-2 gap-3">
              
              {/* Decode 1 */}
              <div className="relative group cursor-pointer p-1 bg-secondary/10 border border-border/40 hover:border-primary/50 transition-all rounded overflow-hidden">
                <div className="absolute top-0 left-0 w-2 h-2 border-t border-l border-primary/70" />
                <div className="absolute top-0 right-0 w-2 h-2 border-t border-r border-primary/70" />
                <div className="absolute bottom-0 left-0 w-2 h-2 border-b border-l border-primary/70" />
                <div className="absolute bottom-0 right-0 w-2 h-2 border-b border-r border-primary/70" />
                
                <div className="relative aspect-square overflow-hidden bg-black rounded-sm">
                  <img
                    alt="NOAA-19 Decode"
                    src={noaa19Decode}
                    className="absolute inset-0 w-full h-full object-cover grayscale opacity-80 group-hover:scale-105 transition-transform duration-300"
                  />
                  <div className="absolute top-1 right-1 bg-black/75 px-1 py-0.5 rounded-sm border border-border/40 z-20">
                    <span className="font-mono text-[7px] text-lume-lime uppercase tracking-wider font-bold">CH A/B</span>
                  </div>
                  <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black via-black/70 to-transparent p-2 z-20">
                    <div className="font-mono text-[10px] font-bold text-primary">NOAA-19</div>
                    <div className="font-mono text-[8px] text-muted-foreground">APT Decode</div>
                  </div>
                </div>
              </div>

              {/* Decode 2 */}
              <div className="relative group cursor-pointer p-1 bg-secondary/10 border border-border/40 hover:border-primary/50 transition-all rounded overflow-hidden">
                <div className="absolute top-0 left-0 w-2 h-2 border-t border-l border-primary/70" />
                <div className="absolute top-0 right-0 w-2 h-2 border-t border-r border-primary/70" />
                <div className="absolute bottom-0 left-0 w-2 h-2 border-b border-l border-primary/70" />
                <div className="absolute bottom-0 right-0 w-2 h-2 border-b border-r border-primary/70" />
                
                <div className="relative aspect-square overflow-hidden bg-black rounded-sm">
                  <img
                    alt="NOAA-15 Decode"
                    src={noaa15Decode}
                    className="absolute inset-0 w-full h-full object-cover grayscale opacity-80 group-hover:scale-105 transition-transform duration-300"
                  />
                  <div className="absolute top-1 right-1 bg-black/75 px-1 py-0.5 rounded-sm border border-border/40 z-20">
                    <span className="font-mono text-[7px] text-lume-lime uppercase tracking-wider font-bold">CH A/B</span>
                  </div>
                  <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black via-black/70 to-transparent p-2 z-20">
                    <div className="font-mono text-[10px] font-bold text-primary">NOAA-15</div>
                    <div className="font-mono text-[8px] text-muted-foreground">APT Decode</div>
                  </div>
                </div>
              </div>

            </CardContent>
          </Card>

        </div>

      </div>
    </MissionShell>
  )
}
