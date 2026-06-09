"""server/timeline.py
Golden timeline.json loader for Phase 7 (Flask + Socket.IO backend).

CRITICAL CONTRACT (from architectural-design.md):
- Phase 7 ONLY READS from timeline.json — never writes.
- Client (Phase 8) propagates positions; server pushes *events only*.
- This module is the single reader used by api.py and realtime.py.

All paths are relative ("data/golden/timeline.json") so the package works
when run as `python -m server` from repo root.
"""

import json
import time
from pathlib import Path
from typing import Any

TIMELINE_PATH = Path(__file__).resolve().parent.parent / "data" / "golden" / "timeline.json"

# Simple TTL cache for load_timeline per BUG-22 fix (reduces repeated disk I/O
# on every get_* and during replay loops in realtime.py).
_cache: dict | None = None
_cache_time: float = 0.0
CACHE_TTL = 10.0  # seconds


def load_timeline() -> dict[str, Any]:
    """Load the full golden timeline. Returns a safe empty structure on missing file
    (so server can start even before Phase 6 has run).
    Uses module-level TTL cache so repeated calls (api + realtime replay) hit disk
    at most once per CACHE_TTL instead of on every request.
    """
    global _cache, _cache_time
    now = time.monotonic()
    if _cache is not None and (now - _cache_time) < CACHE_TTL:
        return _cache
    if not TIMELINE_PATH.exists():
        return {
            "meta": {},
            "catalog": [],
            "events": [],
            "recommendations": [],
            "sdr_passes": [],
        }
    with TIMELINE_PATH.open("r", encoding="utf-8") as f:
        _cache = json.load(f)
    _cache_time = now
    return _cache


def get_meta() -> dict[str, Any]:
    return load_timeline().get("meta", {})


def get_catalog() -> list[dict[str, Any]]:
    return load_timeline().get("catalog", [])


def get_events() -> list[dict[str, Any]]:
    return load_timeline().get("events", [])


def get_event(event_id: str) -> dict[str, Any] | None:
    for ev in get_events():
        if str(ev.get("event_id")) == str(event_id):
            return ev
    return None


def get_recommendations() -> list[dict[str, Any]]:
    return load_timeline().get("recommendations", [])


def get_sdr_passes() -> list[dict[str, Any]]:
    """Return sdr_passes.

    Prefers live computation from sdr.passes (Phase 9 SGP4) when importable.
    This makes GET /api/sdr/passes + Socket sdr_pass events dynamic/fresh.
    Falls back to golden timeline.json (preserves contract & independence).
    """
    # Try live sdr first (guarded — module may be absent or in stub-only CI before full Phase 9)
    try:
        from sdr.passes import get_predicted_passes

        live = get_predicted_passes()
        if live:
            return live
    except ImportError as exc:
        # optional import per rules
        print(f"[timeline] sdr.passes optional import failed (ImportError), using golden: {exc}")
    except Exception as exc:
        # e.g. runtime in pass prediction (data issues etc); non-fatal
        print(f"[timeline] sdr.passes live computation failed, using golden: {exc}")
    # Golden (static or previously injected by pipeline)
    return load_timeline().get("sdr_passes", [])


def get_timeline_summary() -> dict[str, Any]:
    """Lightweight snapshot for Socket.IO state_summary and /api/health."""
    tl = load_timeline()
    return {
        "meta": tl.get("meta", {}),
        "num_catalog": len(tl.get("catalog", [])),
        "num_events": len(tl.get("events", [])),
        "num_recommendations": len(tl.get("recommendations", [])),
        "num_sdr_passes": len(tl.get("sdr_passes", [])),
    }
