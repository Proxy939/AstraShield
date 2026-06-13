"use client"
/**
 * src/components/mission/DemoOverlay.tsx
 *
 * Global, always-mounted overlay for the guided AstraShield simulation.
 * Mounted once in App.tsx OUTSIDE the hash-routed screen switch so it survives
 * navigation while the controller (lib/demo.ts) auto-advances the router
 * through all 11 screens. Renders:
 *   - idle: a discreet "Run Full Simulation" launcher (bottom-right)
 *   - running/paused/done: a top progress rail, a transport control bar, and a
 *     live stage console streaming the real golden-scenario telemetry.
 *
 * The overlay is pointer-events-none at the root; only its controls capture
 * clicks, so the underlying live screens stay fully interactive.
 */
import * as React from "react"
import {
  Play,
  Pause,
  Square,
  SkipForward,
  SkipBack,
  RotateCcw,
  Sparkles,
  Loader2,
  CheckCircle2,
  Radio,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"
import { useDemo, DEMO_STEPS } from "@/lib/demo"

export function DemoOverlay() {
  const { status, stepIndex, lineCount, controls } = useDemo()

  if (status === "idle") {
    return (
      <div className="pointer-events-none fixed inset-0 z-50 flex items-end justify-end p-4">
        <Button
          size="sm"
          variant="lume"
          className="pointer-events-auto shadow-lg"
          onClick={() => controls.start()}
        >
          <Sparkles className="h-3.5 w-3.5" /> RUN FULL SIMULATION
        </Button>
      </div>
    )
  }

  const step = DEMO_STEPS[stepIndex]
  const running = status === "running"
  const done = status === "done"
  const totalSteps = DEMO_STEPS.length

  return (
    <div className="pointer-events-none fixed inset-0 z-50">
      {/* Top progress rail */}
      <div className="pointer-events-auto absolute inset-x-0 top-0 flex flex-col gap-1 bg-background/80 px-4 py-2 backdrop-blur-sm">
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Badge variant="outline" className="gap-1 border-lume-lime/50 text-lume-lime">
              <Radio className="h-3 w-3" /> DEMO
            </Badge>
            <span className="text-xs text-muted-foreground">
              Golden scenario · IRIDIUM 33 × COSMOS 2251 (2009)
            </span>
          </div>
          <div className="flex items-center gap-2">
            <span className="font-mono text-[11px] text-muted-foreground">
              STAGE {stepIndex + 1}/{totalSteps}
            </span>
            {done ? (
              <Button size="sm" variant="outline" onClick={() => controls.restart()}>
                <RotateCcw className="h-3.5 w-3.5" /> REPLAY
              </Button>
            ) : (
              <>
                <Button size="sm" variant="outline" onClick={() => controls.prev()}>
                  <SkipBack className="h-3.5 w-3.5" />
                </Button>
                <Button size="sm" variant="outline" onClick={() => controls.toggle()}>
                  {running ? (
                    <>
                      <Pause className="h-3.5 w-3.5" /> PAUSE
                    </>
                  ) : (
                    <>
                      <Play className="h-3.5 w-3.5" /> RESUME
                    </>
                  )}
                </Button>
                <Button size="sm" variant="outline" onClick={() => controls.next()}>
                  <SkipForward className="h-3.5 w-3.5" />
                </Button>
              </>
            )}
            <Button size="sm" variant="outline" onClick={() => controls.stop()}>
              <Square className="h-3.5 w-3.5" /> EXIT
            </Button>
          </div>
        </div>
        {/* Segmented progress bar */}
        <div className="flex gap-1">
          {DEMO_STEPS.map((s, i) => (
            <div
              key={s.hash}
              className={cn(
                "h-1 flex-1 rounded-full transition-colors",
                i < stepIndex || done
                  ? "bg-lume-lime"
                  : i === stepIndex
                    ? "bg-lume-lime/60"
                    : "bg-border",
              )}
            />
          ))}
        </div>
      </div>

      {/* Live stage console (bottom-left, non-blocking) */}
      <div className="pointer-events-auto absolute bottom-4 left-4 w-[360px] max-w-[calc(100vw-2rem)] rounded-lg border border-border bg-background/90 p-3 shadow-xl backdrop-blur-sm">
        <div className="mb-2 flex items-center justify-between">
          <span className="font-mono text-[10px] tracking-[0.18em] text-lume-lime">
            {step.eyebrow}
          </span>
          <span className="text-[11px] font-medium text-foreground">{step.label}</span>
        </div>
        <div className="space-y-1">
          {step.lines.map((line, i) => {
            const revealed = i < lineCount
            const active = i === lineCount && running && !done
            if (!revealed && !active) {
              return (
                <div key={i} className="flex items-center gap-2 text-[11px] text-muted-foreground/40">
                  <span className="h-3 w-3 shrink-0" />
                  <span className="truncate">{line}</span>
                </div>
              )
            }
            return (
              <div
                key={i}
                className={cn(
                  "flex items-center gap-2 font-mono text-[11px]",
                  revealed ? "text-foreground" : "text-muted-foreground",
                )}
              >
                {revealed ? (
                  <CheckCircle2 className="h-3 w-3 shrink-0 text-lume-lime" />
                ) : (
                  <Loader2 className="h-3 w-3 shrink-0 animate-spin text-lume-lime" />
                )}
                <span>{line}</span>
              </div>
            )
          })}
        </div>
        {done ? (
          <div className="mt-2 flex items-center gap-2 border-t border-border pt-2 text-[11px] text-lume-lime">
            <CheckCircle2 className="h-3 w-3" /> Simulation complete · all 11 stages executed
          </div>
        ) : null}
      </div>
    </div>
  )
}
