# AstraShield - shadcn Screen Kit (Mission Control Modern)

This package contains **11 redesigned frontend screens only** (no backend, no
pipeline code). They are built with **React + TypeScript + Tailwind + shadcn/ui**
and follow the "Mission Control Modern" design system from the Stitch
`DESIGN.md`. The Mission Control dashboard keeps a **live, mouse-controllable 3D
Earth** in the center (drag to orbit, scroll to zoom) plus the surrounding
telemetry panels.

> Goal for the integrating AI: drop these screens into the AstraShield frontend
> (or a fresh Next.js / Vite app), wire the mock data to the real APIs, and keep
> all 11 screens. Do **not** collapse them into one screen.

---

## 1. What's in this zip

```
astrashield-shadcn-screens/
  README_AI_INTEGRATION.md        <- this file
  components.json                 <- shadcn config
  tailwind.config.ts              <- Tailwind theme (design tokens)
  src/
    styles/globals.css            <- CSS variables + mission utilities
    lib/
      utils.ts                    <- cn() helper
      mock-data.ts                <- replace with live API/websocket data
    components/
      ui/                         <- shadcn primitives (button, card, table, ...)
      mission/
        EarthGlobe.tsx            <- interactive 3D Earth (three.js)
        MissionShell.tsx          <- top bar + left nav used by every screen
        widgets.tsx               <- RiskBadge, TelemetryCard, StatChip
    screens/
      01-mission-control-dashboard.tsx   (live globe center)
      02-foundation-configuration.tsx
      03-data-ingestion-curation.tsx
      04-orbit-propagation.tsx
      05-conjunction-detection.tsx
      06-ml-collision-risk-prediction.tsx
      07-agentic-maneuver-planner.tsx
      08-backend-realtime-monitor.tsx
      09-collision-impact-simulation.tsx
      10-sdr-ground-station-monitor.tsx
      11-integration-demo-dashboard.tsx
```

The 11 screens map 1:1 to the Stitch mockups: Mission Control + Phases 1-10.

---

## 2. Dependencies to install

```bash
# core UI
npm i clsx tailwind-merge class-variance-authority lucide-react tailwindcss-animate

# radix primitives used by the shadcn components
npm i @radix-ui/react-slot @radix-ui/react-label @radix-ui/react-progress \
      @radix-ui/react-tabs @radix-ui/react-separator @radix-ui/react-scroll-area \
      @radix-ui/react-switch @radix-ui/react-slider @radix-ui/react-select \
      @radix-ui/react-tooltip

# 3D Earth
npm i three @react-three/fiber @react-three/drei
npm i -D @types/three
```

These `ui/` files ARE the standard shadcn/ui components, pre-added so you don't
need network access. If you prefer pulling them from the registry instead, you
can run the equivalent `npx shadcn@latest add button card badge input label
table tabs separator progress scroll-area switch slider select tooltip` and
delete the bundled `ui/` folder.

---

## 3. Path alias

All imports use the `@/` alias pointing at `src/`. Add this to `tsconfig.json`:

```json
{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": { "@/*": ["./src/*"] }
  }
}
```

In Vite also add `resolve.alias` for `@` -> `/src`. In Next.js the tsconfig
paths are enough.

---

## 4. Tailwind + global styles

1. Ensure `tailwind.config.ts` (included) is your Tailwind config, or merge its
   `theme.extend` and the `tailwindcss-animate` plugin into yours.
2. Import the stylesheet once at the app root:
   - Next.js: `import "@/styles/globals.css"` in `app/layout.tsx`.
   - Vite: `import "@/styles/globals.css"` in `main.tsx`.

### Fonts (Hanken Grotesk / Inter / JetBrains Mono)

For an online app, the simplest path is Google Fonts. In Next.js:

```tsx
import { Hanken_Grotesk, Inter, JetBrains_Mono } from "next/font/google"
```

For an **offline** build, self-host the three families as WOFF2 and declare
`@font-face` rules; the CSS variables `--font-display`, `--font-body`, and
`--font-mono` in `globals.css` already wire them up.

---

## 5. The interactive Earth (important)

`EarthGlobe.tsx` uses `three` + `@react-three/fiber` + `@react-three/drei` and is
already drag-to-orbit / scroll-to-zoom via `<OrbitControls>`, with auto-rotate.

- **Texture:** it loads a blue-marble jpg from a CDN by default
  (`EARTH_TEXTURE_URL`). For offline use, download a blue-marble texture to
  `public/textures/earth-blue-marble.jpg` and set `EARTH_TEXTURE_URL =
  "/textures/earth-blue-marble.jpg"`. If the texture fails to load it falls back
  to a solid ocean-blue sphere, so it never crashes.
- **Next.js (App Router):** WebGL is client-only. Import the globe with
  `next/dynamic` and `ssr: false`:

```tsx
import dynamic from "next/dynamic"
const EarthGlobe = dynamic(
  () => import("@/components/mission/EarthGlobe").then((m) => m.EarthGlobe),
  { ssr: false },
)
```

  (The screens already carry `"use client"`; this dynamic import just avoids SSR
  of WebGL.)
- **Want to reuse your existing CesiumJS globe instead?** Replace the body of
  `EarthGlobe.tsx` with a `<div>` that mounts your current Cesium viewer. The
  rest of the dashboard layout stays identical.

---

## 6. Routing the screens

Each screen is a default-exported component.

- **Next.js App Router** - create a route per screen, e.g.
  `app/(mission)/dashboard/page.tsx`:

```tsx
export { default } from "@/screens/01-mission-control-dashboard"
```

- **Vite / React Router** - register them in your router:

```tsx
import Dashboard from "@/screens/01-mission-control-dashboard"
// <Route path="/dashboard" element={<Dashboard />} />
```

The left-nav links in `MissionShell` currently use in-page anchors
(`#dashboard`, `#phase-1`, ...). Swap them for your real route paths in
`src/components/mission/MissionShell.tsx` (`NAV_ITEMS`).

---

## 7. Wiring real data

Everything visible comes from `src/lib/mock-data.ts`. Replace those exports with
live data from your backend / websocket gateway. Keep the same shapes
(`ConjunctionEvent`, `groundStations`, `services`, etc.) and the screens light
up automatically. Risk tiers (`HIGH` / `MID` / `LOW`) drive the colorblind-safe
accent colors - keep that mapping intact.

---

## 8. Design tokens (from Stitch DESIGN.md)

- **Surface:** near-black indigo `#131318`; glass panels = `blur(12px)` + 1px
  periwinkle stroke.
- **Semantic Lume accents:** Cyber Lime `#ccff00` (healthy), Solar Orange
  `#ff8c00` (warning / mid), Pulsar Red `#ff3333` (high risk).
- **Type:** Hanken Grotesk (headers), Inter (body), JetBrains Mono (telemetry).
- **Shape:** soft `0.25rem` radius; status labels uppercase + mono.
- High-risk elements use a Pulsar-Red emissive glow (`.alert-glow`).

These are encoded in `globals.css` (CSS variables) and `tailwind.config.ts`
(`lume.*` colors, `font-display/body/mono`). Adjust in one place to retheme.

---

## 9. Keep all 11 screens

This kit intentionally preserves each screen as its own file with its own
layout. When integrating, **do not merge them into a single screen** - keep the
dashboard (with the live Earth) AND the ten phase screens.
