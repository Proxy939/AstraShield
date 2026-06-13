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
from datetime import datetime, timedelta, timezone
from typing import Any

from flask import Flask
from flask_socketio import SocketIO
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
            # Push snapshots as batched lists rather than individual messages to avoid flooding.
            emit("conjunction_snapshot", get_events()[:50])
            emit("recommendation_snapshot", get_recommendations()[:50])
            emit("sdr_pass_snapshot", get_sdr_passes())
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


# Wall-clock anchor for the server-side heartbeat sim clock (set at import).
_STREAM_START_MONOTONIC: float = time.monotonic()
# Replay the full sim window (sim_start..sim_end) once every REPLAY_PERIOD_S of
# wall time, then loop. This is only a coarse heartbeat cue for clients that do
# not run their own propagator; the authoritative playback clock still lives on
# the client (per architecture).
_REPLAY_PERIOD_S: float = 600.0


def _emit_clock_tick(sio: SocketIO) -> None:
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    meta = load_timeline().get("meta", {})
    sim_ref = meta.get("sim_end_utc", meta.get("sim_start_utc", now))
    # Advance a heartbeat sim clock across [sim_start, sim_end] so dashboards
    # that only listen to the server still see time progress. Guarded so a parse
    # issue can never kill the emitter thread (falls back to the static ref).
    try:
        start = datetime.fromisoformat(meta.get("sim_start_utc", "").replace("Z", "+00:00"))
        end = datetime.fromisoformat(meta.get("sim_end_utc", "").replace("Z", "+00:00"))
        span_s = (end - start).total_seconds()
        if span_s > 0:
            frac = ((time.monotonic() - _STREAM_START_MONOTONIC) % _REPLAY_PERIOD_S) / _REPLAY_PERIOD_S
            sim_dt = start + timedelta(seconds=frac * span_s)
            sim_ref = sim_dt.isoformat().replace("+00:00", "Z")
    except (ValueError, TypeError, AttributeError):
        pass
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

            # Push conjunction alerts (the ranked events) - capped to top 50
            for ev in get_events()[:50]:
                if stop_event.is_set():
                    break
                sio.emit("conjunction_alert", ev)
                time.sleep(0.1)

            # Push the recommendations produced by Phase 6 - capped to top 50
            for rec in get_recommendations()[:50]:
                if stop_event.is_set():
                    break
                sio.emit("recommendation", rec)
                time.sleep(0.1)

            # SDR passes (Phase 9 data)
            for p in get_sdr_passes():
                if stop_event.is_set():
                    break
                sio.emit("sdr_pass", p)
                time.sleep(0.1)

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


def _sdr_live_loop(sio: SocketIO, stop_event: threading.Event) -> None:
    """Live SDR telemetry and classification stream.
    Gated by whether a pass is currently active.
    """
    import random
    import numpy as np
    from datetime import datetime, timezone
    from sdr.passes import get_predicted_passes
    from sdr.classify import classify_iq

    while not stop_event.is_set():
        try:
            passes = get_predicted_passes()
            now = datetime.now(timezone.utc)
            
            # Check if any pass is active right now
            active_pass = None
            for p in passes:
                try:
                    aos = datetime.fromisoformat(p["aos_utc"].replace("Z", "+00:00"))
                    los = datetime.fromisoformat(p["los_utc"].replace("Z", "+00:00"))
                    if aos <= now <= los:
                        active_pass = p
                        break
                except Exception:
                    pass
            
            # Generate simulated IQ frame (128 samples to match smoke test)
            t_vec = np.arange(128, dtype=np.float32)
            if active_pass:
                # Active pass: generate signal based on mode
                mode = active_pass.get("mode", "APT")
                if mode == "LRPT":
                    # LRPT: high confidence (1.0 + 0.8 * sin) * exp
                    iq_c = (1.0 + 0.8 * np.sin(2 * np.pi * 0.01 * t_vec)) * np.exp(1j * 2 * np.pi * 0.05 * t_vec)
                elif mode == "FM":
                    # FM: freq modulated sine wave
                    iq_c = np.exp(1j * (2 * np.pi * 0.05 * t_vec + 8.0 * np.sin(2 * np.pi * 0.003 * t_vec)))
                else:
                    # APT or other
                    iq_c = (1.0 + 0.5 * np.sin(2 * np.pi * 0.02 * t_vec)) * np.exp(1j * 2 * np.pi * 0.05 * t_vec)
                
                # Add some small noise
                noise = np.random.normal(0, 0.01, 128) + 1j * np.random.normal(0, 0.01, 128)
                iq_c = iq_c + noise
            else:
                # Noise mode
                iq_c = np.random.normal(0, 1.0, 128) + 1j * np.random.normal(0, 1.0, 128)
            
            # Convert complex to 2xN array for classify_iq compatibility
            iq_2xn = np.zeros((2, 128), dtype=np.float32)
            iq_2xn[0] = np.real(iq_c)
            iq_2xn[1] = np.imag(iq_c)
            
            # Run classifier
            res = classify_iq(iq_2xn)
            
            # Compute mock Azimuth/Elevation and SNR
            if active_pass:
                try:
                    aos = datetime.fromisoformat(active_pass["aos_utc"].replace("Z", "+00:00"))
                    los = datetime.fromisoformat(active_pass["los_utc"].replace("Z", "+00:00"))
                    total_dur = (los - aos).total_seconds()
                    elapsed = (now - aos).total_seconds()
                    progress = elapsed / total_dur if total_dur > 0 else 0.5
                except Exception:
                    progress = 0.5
                
                max_el = active_pass.get("max_elevation_deg", 45.0)
                el = max(0.0, max_el * np.sin(np.pi * progress))
                az = 45.0 + 270.0 * progress
                
                snr = 15.0 + 15.0 * np.sin(np.pi * progress) + random.uniform(-1, 1)
                snr = max(5.0, min(40.0, snr))
                
                sio.emit("sdr_telemetry", {
                    "active": True,
                    "satellite": active_pass["satellite"],
                    "frequency_mhz": active_pass["frequency_mhz"],
                    "mode": active_pass["mode"],
                    "snr": round(snr, 1),
                    "azimuth": round(az, 1),
                    "elevation": round(el, 1),
                    "signal_class": res["label"],
                    "confidence": round(res["probabilities"].get(res["label"], 0.0), 3),
                    "probabilities": res["probabilities"]
                })
            else:
                sio.emit("sdr_telemetry", {
                    "active": False,
                    "satellite": "None",
                    "frequency_mhz": 0.0,
                    "mode": "None",
                    "snr": round(2.0 + random.uniform(-0.5, 0.5), 1),
                    "azimuth": 0.0,
                    "elevation": 0.0,
                    "signal_class": res["label"],
                    "confidence": round(res["probabilities"].get(res["label"], 0.0), 3),
                    "probabilities": res["probabilities"]
                })
                
        except Exception as exc:
            print(f"[realtime] SDR live loop error: {exc}")
            
        time.sleep(2.0)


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
            # Spawn the replay and sdr loops in separate threads
            threading.Thread(
                target=_scripted_replay_loop,
                args=(local_sio, stop_event),
                name="astrashield-socket-replay",
                daemon=True
            ).start()
            threading.Thread(
                target=_sdr_live_loop,
                args=(local_sio, stop_event),
                name="astrashield-sdr-live",
                daemon=True
            ).start()

    threading.Thread(target=_runner, name="astrashield-socket-starter", daemon=True).start()
    return stop_event


def get_socketio() -> SocketIO | None:
    """Accessor used by api.py for cross-module emit after async simulate."""
    return socketio
