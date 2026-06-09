"""server/realtime.py
Flask-Socket.IO real-time layer (Phase 7).

LOCKED REQUIREMENTS (architectural-design.md):
- Flask + Flask-SocketIO with async_mode='threading' (NOT eventlet).
- Client propagates; server pushes *events only* (clock, conjunction_alert,
  recommendation, sdr_pass, state_summary).
- simulate_maneuver runs async/scoped (implemented in api.py).
- On reconnect: send a state snapshot.
- Do not stream full ephemerides; do not own the master playback clock.

This module owns the SocketIO instance and a background emitter thread that
replays the golden timeline in a simple scripted loop (sufficient for the
single-room demo; real clock is driven by Cesium/satellite.js on the client).
"""

import threading
import time
from datetime import datetime, timezone
from typing import Any

from flask import Flask
from flask_socketio import SocketIO, emit
from flask_socketio import emit

try:
    from .timeline import (
        get_events,
        get_recommendations,
        get_sdr_passes,
        get_timeline_summary,
        load_timeline,
    )
    from config import DEMO_SIM_START_UTC
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from server.timeline import (
        get_events,
        get_recommendations,
        get_sdr_passes,
        get_timeline_summary,
        load_timeline,
    )
    from config import DEMO_SIM_START_UTC


# Module-level reference so api.py and others can reach the running SocketIO
# after create_socketio() has been called.
socketio: SocketIO | None = None


def create_socketio(app: Flask) -> SocketIO:
    """Create and configure the SocketIO instance using the locked 'threading' mode."""
    global socketio
    # Explicitly threading (never eventlet) per architectural contract.
    sio = SocketIO(
        app,
        async_mode="threading",
        cors_allowed_origins="*",
        logger=False,
        engineio_logger=False,
    )
    socketio = sio

    @sio.on("connect")
    def on_connect(auth: dict | None = None) -> None:
        """On (re)connect, immediately push a state snapshot + current data.
        This satisfies: "on reconnect send a state snapshot".
        """
        try:
            summary = get_timeline_summary()
            emit("state_summary", summary)
            # Also push the current golden data so a freshly connected client
            # has the full picture without extra REST round-trips.
            for ev in get_events():
                emit("conjunction_alert", ev)
            for rec in get_recommendations():
                emit("recommendation", rec)
            for p in get_sdr_passes():
                emit("sdr_pass", p)
            # Emit a clock tick with current wall + a representative sim time
            # (the authoritative sim clock lives in the client; this is just
            # a heartbeat + cue for the scripted demo).
            now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            meta = load_timeline().get("meta", {})
            sim_ref = meta.get("sim_start_utc", DEMO_SIM_START_UTC)
            emit("clock", {"wall_utc": now, "sim_utc": sim_ref, "note": "connect snapshot"})
        except Exception as exc:
            # Never let a socket handler bring the server down. Log for dev (non-silent).
            print(f"[realtime] on_connect handler error (non-fatal): {exc}")
            pass  # keep resilient for UI socket

    @sio.on("disconnect")
    def on_disconnect() -> None:
        pass

    return sio


def _emit_clock_tick(sio: SocketIO) -> None:
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    meta = load_timeline().get("meta", {})
    # For demo we emit a fixed reference; a more advanced impl could advance
    # a virtual sim clock, but per spec "Don't let the server own the playback clock".
    sim_ref = meta.get("sim_end_utc", meta.get("sim_start_utc", now))
    sio.emit("clock", {"wall_utc": now, "sim_utc": sim_ref})


def _scripted_replay_loop(sio: SocketIO, stop_event: threading.Event) -> None:
    """Background replay of the golden timeline.

    Emits the documented events at a human-friendly demo cadence.
    The loop is intentionally simple and does not try to own real-time
    propagation (client does that via satellite.js + the shared meta times).
    """
    while not stop_event.is_set():
        try:
            _emit_clock_tick(sio)

            # Push conjunction alerts (the ranked events)
            for ev in get_events():
                if stop_event.is_set():
                    break
                sio.emit("conjunction_alert", ev)
                time.sleep(0.8)

            # Push the recommendations produced by Phase 6
            for rec in get_recommendations():
                if stop_event.is_set():
                    break
                sio.emit("recommendation", rec)
                time.sleep(0.8)

            # SDR passes (Phase 9 data)
            for p in get_sdr_passes():
                if stop_event.is_set():
                    break
                sio.emit("sdr_pass", p)
                time.sleep(0.4)

            # Periodic state summary (lightweight)
            sio.emit("state_summary", get_timeline_summary())

        except Exception as exc:
            # Resilient: keep the thread alive even if one emit fails. Non-silent for dev.
            print(f"[realtime] replay loop emit error (non-fatal, continuing): {exc}")
            pass

        # Slow the outer loop so we don't spam in a live demo.
        # 20-30 s gives a nice "heartbeat" without being chatty.
        for _ in range(25):
            if stop_event.is_set():
                break
            time.sleep(1.0)


def start_event_stream(app_or_sio: Flask | SocketIO) -> threading.Event:
    """Start the background scripted emitter thread.

    Returns a threading.Event that can be set() to request a clean stop
    (used in tests / shutdown).
    """
    global socketio
    sio = socketio
    if sio is None:
        # If called before create_socketio, try to treat arg as the sio
        if isinstance(app_or_sio, SocketIO):
            sio = app_or_sio
        else:
            # last resort: will be fixed when create_socketio runs
            sio = None

    stop_event = threading.Event()

    def _runner() -> None:
        if sio is None:
            # Wait a bit for socketio to be wired (race with app startup)
            for _ in range(50):
                if socketio is not None:
                    break
                time.sleep(0.1)
            local_sio = socketio
        else:
            local_sio = sio
        if local_sio is not None:
            _scripted_replay_loop(local_sio, stop_event)

    t = threading.Thread(target=_runner, name="astrashield-socket-replay", daemon=True)
    t.start()
    return stop_event


def get_socketio() -> SocketIO | None:
    """Accessor used by api.py for cross-module emit after async simulate."""
    return socketio
