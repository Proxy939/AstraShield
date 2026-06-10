# AstraShield — Deep Scan V4 (5-Pass, Line-Level)

**Scope:** Every code file in every folder, scanned 5×. This supersedes V3: it confirms each prior finding with `file:line` evidence, adds **new** bugs found only at line level, and **corrects one V3 claim**.

**Bottom line:** The backend is sound. The React frontend is disconnected for one root reason (missing `src/lib/`), AND even after that is fixed there are **four concrete data-shape breaks** that will either silently fall back to mock data or **throw at runtime**. There are also two real-time scaling bugs in the socket layer that only show up with the full 1,796-event golden timeline.

---

## ✅ Confirmations (now with line-level proof)

### C-A1 (CRITICAL) `frontend/src/lib/` is absent — confirmed
- `ls frontend/src/lib` → **No such file or directory.**
- `tsconfig.json` maps `"@/*": ["./src/*"]`, so every `@/lib/*` import is unresolvable.
- Imported 28×: `@/lib/utils` (16), `@/lib/mock-data` (7), `@/lib/api` (3), `@/lib/socket` (2).
- **`api.ts` + `socket.ts` ARE the connection layer and don't exist** → this is *the* reason backend↔frontend is not connected, and the build can't even compile.

### C-A2 (HIGH→now CRITICAL for UX) Event shape mismatch — confirmed, and it breaks the Simulate button
Golden events expose `event_id` and have **no `id` / no `tier`** (verified: `jq .events[0]|keys` → `event_id, miss_distance_km, primary, probability_of_collision, rank, relative_velocity_km_s, risk_score, secondary, shap, tca_utc`).
But `01-mission-control-dashboard.tsx` does:
- `liveEvents.find((e) => e.id === selectedEventId)` (line 51)
- `liveEvents.filter((e) => e.tier === "HIGH")` (line 104), `tierColor[e.tier]` (line 136)
- **`event_id: selectedEvent.id`** in the `simulateManeuver` POST body (line 86)

**Consequence:** `selectedEvent.id` is `undefined` → the POST sends no `event_id` → `server/api.py` returns **400 "event_id is required"** (line 148). So the headline "Simulate Maneuver" button is broken end-to-end until the api/socket layer maps `event_id → id` and derives `tier`. `05-conjunction-detection.tsx` (`e.tier`, `e.id`, lines 27/31/82/83/89) has the same dependency.

### C-A3 (HIGH) `/api/health` has no `services[]` — confirmed
`08-backend-realtime-monitor.tsx` line 32 `health?.services`, line 36 `liveServices.reduce((sum,s)=>sum+s.rps,0)`, line 80 `s.rps.toLocaleString()`. Backend `/api/health` returns only `{status, phase, meta, num_catalog, num_events, num_recommendations, num_sdr_passes}` (`server/api.py:118`, `timeline.py:get_timeline_summary`). **No `services`** anywhere in `server/`. Screen always falls back to `mockServices` — "live" monitor is never live.

### C-A4 (HIGH, now a runtime crash) `/api/sdr/passes` ≠ `GroundStation[]` — confirmed
`10-sdr-ground-station-monitor.tsx` casts `res as GroundStation[]` (line 26) then reads `s.status` (lines 45/50) and `g.status.includes("TRACK")` (lines 50/84). Backend passes are `{satellite, aos_utc, los_utc, max_elevation_deg, frequency_mhz, mode}` (`sdr/passes.py:16`) — **no `status` field.**
**Consequence:** if `fetchSdrPasses()` returns the raw backend array (non-empty), `liveStations` becomes pass objects and `g.status.includes(...)` throws **`TypeError: Cannot read properties of undefined (reading 'includes')`** → screen 10 crashes. The api layer MUST transform passes→stations (group by satellite/station, derive `status` from AOS/LOS vs now) or keep mock.

### C-B1 (HIGH) Fabricated dependency versions — still present
`frontend/package.json`: `vite ^8.0.12`, `typescript ~6.0.2`, `eslint ^10.3.0`, `@eslint/js ^10.0.1`, `lucide-react ^1.17.0`, `globals ^17.6.0`, `react ^19.2.6`. These majors don't exist on npm (as of cutoff) → clean `npm install` will fail. Pin to real versions (`vite@^7`, `typescript@~5.6`, `eslint@^9`, `lucide-react@^0.5xx`, `globals@^15`) and regenerate the lockfile. (No network in sandbox to confirm against registry.)

### C-B2 (MEDIUM) Two frontends; React build shadows the Cesium UI — confirmed
`server/app.py` serves `web/dist/index.html` **first** (lines 65–67), falling back to `web/index.html`. `frontend/vite.config.ts` builds to `../web/dist`. So building React replaces the working vanilla Cesium globe at `/`. Pick ONE primary UI.

---

## 🆕 New findings (found only at line level in this 5-pass)

### NEW-1 (MEDIUM) Socket `on_connect` floods the client with ~3,600 messages
`server/realtime.py:on_connect` (lines 77–82) loops and emits **every** event (1,796), **every** recommendation (1,796) and **every** sdr_pass (30) immediately on each connect — ~3,623 individual Socket.IO messages per client connection. Designed for a handful of events; with the real golden timeline this is a burst that can jank the browser and hammer `conjunction_alert` handlers. Recommend sending a single batched snapshot (arrays) instead of per-item emits.

### NEW-2 (MEDIUM) Scripted replay loop takes ~48 minutes per cycle
`_scripted_replay_loop` (lines 123–141) sleeps `0.8s` after each event and each recommendation. With 1,796 each that's `1796×0.8×2 ≈ 2,874s ≈ 48 min` per loop iteration before it ever reaches `state_summary`. The cadence assumes a few events, not 1,796. Either cap the replay to top-N ranked events or drastically reduce the per-item sleep.

### NEW-3 (LOW-MED) Documented `simulate_maneuver` payload is itself invalid
`server/api.py:167/171` calls `int(oid)`. The route docstring example (lines 130–135) shows `"maneuver_object_id": "IRIDIUM_33_NORAD"` — a **non-numeric string**. A client copying the documented payload triggers `ValueError` in the worker → emits `SIMULATE_ERROR`. Fix the doc to use the integer NORAD (e.g. `24946`) or resolve names server-side.

### NEW-4 (LOW) `refine.py` accepts a CPA in the past, contradicting its own docstring
`conjunction/refine.py`: docstring says accept only if `0 <= t_star <= dt` (line 50), but code uses `-dt <= t_star <= dt` (line 59). Allows a closest-approach up to a full step *before* the sample. Pair-level dedup keeps the min-miss copy so it's usually benign, but it can mis-timestamp an event. Tighten to `[0, dt]` or update the docstring intentionally.

### NEW-5 (LOW, offline build perf) Broadphase rebuilds a KD-tree every timestep
`conjunction/broadphase.py:run_broadphase` builds a fresh `cKDTree` over all ~1,500 objects at **every** timestep (7 days @ 60s ≈ 10,081 steps → ~10k tree builds). This is offline-build cost only (server reads precomputed `timeline.json`), but it's the slowest part of `python -m astrashield build`. Consider reusing arrays / chunking time, or accept it as a one-time build cost.

### NEW-6 (LOW, cosmetic) Brand fonts never loaded (re-confirmed)
`globals.css` declares `Hanken Grotesk / Inter / JetBrains Mono` but there is no `@font-face`, Google Fonts `<link>`, or local font file → all fall back to system fonts. Add a font `<link>` in `index.html` (online) or self-host WOFF2 (offline).

---

## 🔧 Correction to V3

**V3 C2 was partly wrong.** I claimed that on a `requirements-server.txt`-only deploy, `POST /api/simulate_maneuver` falls back to the approximate shim. In fact `agent/tools.py` imports only `math` + `config` (no numpy/sgp4), so `from agent.tools import simulate_maneuver` **succeeds on the server**, and the real deterministic tool is used. Only **SDR passes** genuinely fall back to golden on the server (because `sdr/passes.py` needs `sgp4`+`numpy`, which are absent from `requirements-server.txt`). Net: maneuver math = real on server; SDR passes = static golden on server.

---

## 🟢 Verified healthy (do NOT "fix")
- All Python compiles (`compileall` exit 0 across every package).
- `simulate_maneuver` worker now catches broad `Exception` (`api.py:193`).
- `timeline.py` 10s TTL cache + safe-empty skeleton when `timeline.json` missing.
- `EarthGlobe` has a `React.Suspense` fallback and `public/textures/earth-blue-marble.jpg` exists.
- `ml/features.py` `"ROCKET BODY"` (space, not underscore) and `agent/maneuver.py` rationale sentinel are already fixed.
- Tailwind v4 `@theme` correctly defines all `lume-*` colors + fonts (the stray `tailwind.config.ts` is ignored but harmless).
- Socket event names match between server emits and the vanilla `web/` client: `clock, conjunction_alert, recommendation, sdr_pass, state_summary` (parity verified).
- Backend routes complete: `/api/catalog|events|events/<id>|recommendations|sdr/passes|health` + `POST /api/simulate_maneuver`.

---

## 📋 Fix order (highest leverage first)
1. **C-A1** — create `src/lib/{utils,mock-data,api,socket}.ts` (unblocks build + IS the connection layer).
2. **C-A2** — in `api.ts`/`socket.ts`, map backend→UI: `id = event_id`, derive `tier` from Pc, expose `missKm`/`pc`. Fixes the broken Simulate button.
3. **C-A4** — transform `/api/sdr/passes` → station rows with a derived `status` (prevents the screen-10 crash).
4. **C-A3** — add `services[]` to `/api/health` (or keep screen 08 on mock).
5. **C-B1** — pin real dependency versions, regenerate lockfile.
6. **NEW-1 / NEW-2** — batch the connect snapshot; cap/accelerate the replay loop for 1,796 events.
7. **C-B2** — choose the single primary UI (React vs Cesium).
8. Cleanup: NEW-3, NEW-4, NEW-5, NEW-6.

After steps 1–3:
```bash
python -m server                              # backend :5000
cd frontend && npm install && npm run dev     # UI :5173, proxies /api + /socket.io → :5000
```
the React screens will pull live data, the Simulate button will work, and screen 10 won't crash.
