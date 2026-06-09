---
name: AstraShield Mission Control
colors:
  surface: '#131318'
  surface-dim: '#131318'
  surface-bright: '#39383e'
  surface-container-lowest: '#0e0e13'
  surface-container-low: '#1b1b20'
  surface-container: '#1f1f25'
  surface-container-high: '#2a292f'
  surface-container-highest: '#35343a'
  on-surface: '#e4e1e9'
  on-surface-variant: '#c7c4d6'
  inverse-surface: '#e4e1e9'
  inverse-on-surface: '#303036'
  outline: '#918fa0'
  outline-variant: '#464554'
  surface-tint: '#c1c1ff'
  primary: '#c1c1ff'
  on-primary: '#1906a3'
  primary-container: '#8283ff'
  on-primary-container: '#130094'
  inverse-primary: '#4d4cd0'
  secondary: '#c4c5db'
  on-secondary: '#2d2f40'
  secondary-container: '#444558'
  on-secondary-container: '#b3b3c9'
  tertiary: '#ffb86a'
  on-tertiary: '#492900'
  tertiary-container: '#cd7f0c'
  on-tertiary-container: '#3f2300'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#e2dfff'
  primary-fixed-dim: '#c1c1ff'
  on-primary-fixed: '#0b006b'
  on-primary-fixed-variant: '#342fb7'
  secondary-fixed: '#e1e1f7'
  secondary-fixed-dim: '#c4c5db'
  on-secondary-fixed: '#181a2b'
  on-secondary-fixed-variant: '#444558'
  tertiary-fixed: '#ffdcbc'
  tertiary-fixed-dim: '#ffb86a'
  on-tertiary-fixed: '#2c1700'
  on-tertiary-fixed-variant: '#683d00'
  background: '#131318'
  on-background: '#e4e1e9'
  surface-variant: '#35343a'
  cyber-lime: '#ccff00'
  solar-orange: '#ff8c00'
  pulsar-red: '#ff3333'
  deep-slate: '#161b22'
  orbit-path: '#4a4a6a'
typography:
  display-hero:
    fontFamily: Hanken Grotesk
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Hanken Grotesk
    fontSize: 32px
    fontWeight: '600'
    lineHeight: 40px
  headline-md:
    fontFamily: Hanken Grotesk
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: 28px
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  telemetry-data:
    fontFamily: JetBrains Mono
    fontSize: 14px
    fontWeight: '500'
    lineHeight: 20px
    letterSpacing: 0.05em
  status-label:
    fontFamily: JetBrains Mono
    fontSize: 12px
    fontWeight: '700'
    lineHeight: 16px
  headline-lg-mobile:
    fontFamily: Hanken Grotesk
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  grid-unit: 4px
  container-padding: 24px
  panel-gap: 16px
  data-row: 8px
  breakpoint-mobile: 600px
  breakpoint-tablet: 1024px
  breakpoint-desktop: 1440px
---

## Brand & Style

The design system is engineered for "Mission Control Modern" aesthetics—a high-stakes, data-dense environment where precision is paramount. The system prioritizes forensic clarity and technical authority, evoking the atmosphere of an orbital operations center. It is designed for aerospace engineers and orbital analysts who require "Ground Truth" data visualization in real-time.

The visual style is a hybrid of **Minimalism** and **Glassmorphism**, utilizing:
- **Technical Layers:** Clear separation of concerns using semi-transparent data panels (glassmorphism) over a 3D orbital canvas.
- **Data-First Hierarchy:** Every pixel must serve a functional purpose; decorative elements are replaced by functional grid overlays and telemetry markers.
- **High-Stakes Contrast:** A neutral, deep-space foundation punctuated by aggressive, semantic "Lume" accents that draw immediate attention to critical orbital anomalies.

## Colors

The palette is rooted in a "Deep Space" dark mode. The background utilizes a near-black indigo (`#0a0a0f`) to maximize the perceived contrast of data overlays.

- **Primary & Secondary:** Derived from the architectural blueprint, these periwinkle and lavender shades are used for UI framing, borders, and non-critical interactive elements.
- **Semantic Status:** 
    - **Cyber Lime:** Healthy systems, active satellites, and successful maneuver mitigations.
    - **Solar Orange:** Warnings, mid-tier risk (CARA assessments), and hardware throttles.
    - **Pulsar Red:** High-risk collision events (probability > 1e-4) and critical system failures.
- **Technical Grays:** Used for "inactive" orbital paths and grid overlays to maintain a quiet background for live telemetry.

## Typography

This design system employs a functional tri-font strategy:
1. **Hanken Grotesk (Headers):** High-precision, contemporary sans-serif for primary titles and dashboard headers.
2. **Inter (Body):** The workhorse for descriptive text, maneuver logs, and the "Agentic Narrator" explanations. Highly legible at small sizes.
3. **JetBrains Mono (Data):** Used exclusively for orbital parameters (TLEs), coordinates, JSON schemas, and real-time telemetry. The monospaced nature ensures that flickering real-time data doesn't cause layout shifts.

All labels should follow a strict uppercase convention when denoting hardware status or orbital phases (e.g., MONITOR, MANEUVER).

## Layout & Spacing

The layout is a **Fixed Grid** system designed to maximize screen real estate for the 3D CesiumJS globe.
- **Global Structure:** A 12-column grid is used for the overlay UI, while the 3D viewport occupies the full background.
- **Panel Logic:** Data panels are docked to the edges (left/right) with a standard `24px` margin from the screen edge.
- **Rhythm:** A `4px` base grid unit governs all internal spacing. Telemetry rows use `8px` vertical spacing to maintain high density without sacrificing legibility.
- **Mobile Reflow:** On mobile, side panels collapse into a bottom-sheet "Telemetry Feed," and the 3D globe enters a "Center-Object" focus mode.

## Elevation & Depth

Depth is conveyed through **Tonal Layers** and **Glassmorphism** rather than traditional drop shadows, ensuring UI elements do not feel "heavy" against the 3D starfield.

1. **The Canvas:** The 3D globe (CesiumJS) sits at the lowest Z-index.
2. **The Scrim:** A subtle radial gradient (Dark Slate to Transparent) darkens the edges of the globe to ensure UI readability.
3. **Glass Panels:** Data overlays use a `backdrop-filter: blur(12px)` with a low-opacity `base.fill` (`#e8e8ff15`) and a solid `1px` border using `base.stroke` (`#7a7aff`).
4. **Active Elevation:** High-risk alerts (Pulsar Red) utilize a subtle outer glow (0px 0px 15px Pulsar Red) to simulate an emissive hardware light.

## Shapes

The shape language is "Soft-Technical." Elements use small, precise radii to feel modern but structured.
- **Panels & Cards:** `0.25rem` (Soft) corner radius.
- **Buttons & Chips:** `0.25rem` radius to maintain a modular, "blocky" aesthetic.
- **Radar Motifs:** Circular elements (representing satellite coverage or collision cones) remain perfectly geometric (full radius) to maintain scientific accuracy.

## Components

- **Telemetry Cards:** Semi-transparent glass backgrounds with a vertical "Status Stripe" on the left edge colored by the semantic status (Green/Yellow/Red).
- **Control Buttons:** Outlined buttons using the `base.stroke` color. On hover, they fill with a low-opacity version of the stroke color. No rounded-pill buttons; keep them rectangular with soft corners.
- **Risk Badges:** Small, monospaced uppercase labels with a solid semantic background color. They indicate the current risk tier (e.g., "HIGH RISK" in Pulsar Red).
- **Data Inputs:** Dark, recessed fields with `1px` borders. Focus states should use the Cyber Lime color to indicate "System Active."
- **3D Markers:** Satellite icons in the 3D view are simple 4px dots (PointPrimitiveCollection) for bulk data, while "Hero" satellites use detailed wireframe geometry and persistent orbit polylines.
- **Grid Overlays:** A subtle, non-interactive `100px` square grid can be toggled on the UI layer to reinforce the "Mission Control" aesthetic.