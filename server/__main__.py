"""server/__main__.py
Phase 7 Flask + Socket.IO backend — development server entry point.

Run from repo root:
    python -m server
    python server/__main__.py

This starts the complete REST + real-time surface that Phase 8 (Cesium globe)
talks to. It only ever reads data/golden/timeline.json (populated by Phase 6).

Socket.IO uses the locked threading mode. simulate_maneuver is async.
"""

import sys
from pathlib import Path

# Make both `python -m server` and `python server/__main__.py` work
try:
    from .app import create_app
except ImportError:
    HERE = Path(__file__).resolve().parent
    sys.path.insert(0, str(HERE.parent))
    from server.app import create_app


def main(port: int = 5000) -> int:
    """Launch the Flask + Socket.IO server.

    port: default 5000 to match the original hard-coded value and the
          printed endpoints in the Phase 7 banner (demo default for compatibility).
          The CLI (astrashield serve --port) passes a value; direct `python -m server` continues to use the default.
          (Production: externalize via env/CLI; demo values from fixture.)
    """
    print("=" * 60)
    print("AstraShield Phase 7 - Flask + Socket.IO Backend")
    print("=" * 60)
    print("  (async_mode='threading' - NOT eventlet)")
    print("  timeline.json is read-only for this process")
    print()

    import os
    app, socketio = create_app()

    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", port))

    print("REST endpoints:")
    print(f"  GET  http://{host}:{port}/api/health")
    print(f"  GET  http://{host}:{port}/api/catalog")
    print(f"  GET  http://{host}:{port}/api/events")
    print(f"  GET  http://{host}:{port}/api/events/<id>")
    print(f"  GET  http://{host}:{port}/api/recommendations")
    print(f"  GET  http://{host}:{port}/api/sdr/passes")
    print(f"  POST http://{host}:{port}/api/simulate_maneuver")
    print()
    print("Socket.IO server -> client events (on connect + scripted replay):")
    print("  clock, conjunction_alert, recommendation, sdr_pass, state_summary")
    print()
    print("Web UI (same-origin):")
    print(f"  http://{host}:{port}/   (serves web/index.html)")
    print()
    print(f"Starting on http://{host}:{port} ... (Ctrl+C to stop)")
    print("=" * 60)

    # socketio.run handles the Werkzeug dev server + Socket.IO glue.
    # allow_unsafe_werkzeug=True is required with recent Flask when not in debug
    # mode for the reloader; it is safe for our local demo use.
    socketio.run(
        app,
        host=host,
        port=port,
        debug=False,
        allow_unsafe_werkzeug=True,
        use_reloader=False,  # we manage our own threads
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
