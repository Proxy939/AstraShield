"""ingest — Phase 2 (Ingestion & Curation) package (Track A / DataDynamicsAgent).

Per docs/architectural-design.md:
- Fetches real GP data from CelesTrak (TLEs via gp.php GROUP/FORMAT=tle).
- Handles Alpha-5 NORAD IDs.
- Curates via perigee/apogee altitude-band overlap (ALTITUDE_FILTER_KM, ~400-600km LEO + margin).
- Injects demo ground-truth: Iridium-33 (24946), Cosmos-2251 (22675) + debris clouds (fengyun-1c-debris, iridium-33-debris, cosmos-2251-debris).
- Caps at MAX_OBJECTS; keeps all inclinations (inclination only facet, never cull).
- Writes ONLY the "catalog" array (and meta.generated_utc) into data/golden/timeline.json — the sole contract.
- Supports offline reproducibility via data/cache/ raw TLE files (first run needs net; subsequent use cache).
- All production constants from config.py (demo/fixture values from config or inline for offline reproducibility; production should externalize secrets/overrides via env or config).
- Uses sgp4==2.23 Satrec.twoline2rv for parsing.
- Deterministic output order (sorted by norad_id) for stable indexing into Phase 3 arrays.
- Does NOT touch events/recommendations/sdr_passes (later phases own those). Phase 9 (sdr/) owns + feeds sdr_passes via pipeline + live get in server.

Entry: python -m ingest

What NOT to do (per design):
- Do not dump entire ~30k catalog.
- Do not use inclination as hard cull.
- Do not depend on Space-Track (auth/rate); CelesTrak public only for core.
- Do not write anything but catalog + generated to timeline.json.

Definition of Done: deterministic cached curated catalog of ~1-2k objects including the Iridium-Cosmos pair + debris, reproducible offline.

After any .py or architecture file change: report to Lead Orchestrator immediately (via todo_write + explicit status). GitPusher will handle Graphify update BEFORE any commit.
"""

from . import celestrak  # re-export for package users

__all__ = ["celestrak"]
