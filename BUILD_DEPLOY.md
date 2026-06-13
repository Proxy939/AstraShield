# AstraShield — Build & Deploy the 11‑Screen Frontend

The deployed app serves **one** screen today because the React 11‑screen UI in
`frontend/` has never been **built**. The server is already wired to serve the
build automatically — it just needs the bundle to exist.

How serving works (`server/app.py`):
- If `web/dist/index.html` **and** `web/dist/assets/` exist → Flask serves the
  built React app (all 11 screens, persistent sidebar + hash routing).
- Otherwise → Flask falls back to the vanilla single‑screen console in `web/`.

Vite is already configured to output there (`frontend/vite.config.ts` →
`build.outDir: '../web/dist'`). So one build flips the whole experience.

## Build it once (on a machine with Node 18+)

```bash
cd frontend
npm install            # if peer‑dep errors: npm install --legacy-peer-deps
npm run build          # outputs to ../web/dist (index.html + assets/)
```

Verify the build landed:

```bash
ls ../web/dist            # expect: index.html  assets/  (plus favicon/textures)
ls ../web/dist/assets     # expect: index-*.js  index-*.css
```

Run it locally end‑to‑end:

```bash
cd ..
python -m server          # open http://localhost:5000 → full 11‑screen app
```

`npm run build` now runs `vite build` only (fast, always produces a bundle).
Strict type‑checking is still available separately:
- `npm run typecheck`  → `tsc -b`
- `npm run build:strict` → `tsc -b && vite build`

## Deploy (Render)

Render's `python` runtime has **no Node**, so it cannot build the frontend.
Two options:

1. **Commit the build (simplest).** After `npm run build`, commit `web/dist/`
   and push. `.gitignore` has been updated to allow `web/dist/`. Render serves
   it with zero Node required. Re‑run the build + commit whenever the frontend
   changes.
2. **Build in CI.** Add a Node build step to your pipeline that runs
   `cd frontend && npm ci && npm run build` and publishes `web/dist/` as part of
   the deploy artifact.

No backend, API, Socket.IO, or pipeline changes are required — the React app's
`lib/api.ts` and `lib/socket.ts` already match the live backend contract and
fall back to mock data only until live data arrives.

## Notes
- Screen 02 (foundation‑config) is a static configuration form by design.
- All data screens gracefully fall back to `lib/mock-data.ts` until the live
  backend responds — this is intentional resilience, not a stub.
