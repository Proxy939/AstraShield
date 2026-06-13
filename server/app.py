"""server/app.py
Flask application factory for Phase 7 (Flask + Socket.IO backend).

Wires:
- REST API blueprint (exact routes)
- Socket.IO (threading mode) + background event stream
- Static serving of web/ (Phase 8 Cesium SPA) on the same origin

Per spec: server only reads timeline.json; simulate_maneuver is async/scoped.
"""

from pathlib import Path
from typing import Any
import os

from flask import Flask, jsonify, send_from_directory, request

try:
    from .api import bp as api_bp
    from .realtime import create_socketio, start_event_stream, get_socketio
except ImportError:
    import sys
    from pathlib import Path as _P
    sys.path.insert(0, str(_P(__file__).resolve().parent.parent))
    from server.api import bp as api_bp
    from server.realtime import create_socketio, start_event_stream, get_socketio


# Absolute path to the web/ tree (repo root / web) so send_from_directory works
# regardless of cwd when the package is executed.
WEB_DIR = Path(__file__).resolve().parent.parent / "web"


def create_app() -> tuple[Flask, Any]:
    """Create the Flask app + configured SocketIO instance.

    Returns (app, socketio) so __main__.py can call socketio.run().
    """
    app = Flask(__name__)
    # Use ASTRASHIELD_SECRET_KEY env var in production; fallback only for local/demo (never commit real secrets).
    app.config["SECRET_KEY"] = os.environ.get('ASTRASHIELD_SECRET_KEY', 'dev-only-insecure-key-for-demo')
    # Do not use Flask's own static_folder for web/; we control it below so
    # that /js, /css, /assets, and / map cleanly to the Phase 8 sources.

    # Register the API routes (they define their own /api/* paths)
    app.register_blueprint(api_bp)

    # Initialize Socket.IO (threading mode) and wire it to the app.
    socketio = create_socketio(app)
    # Expose for api.py workers and debugging
    app.socketio = socketio  # type: ignore[attr-defined]

    # Start the scripted background emitter (daemon thread).
    # It will emit clock / conjunction_alert / recommendation / sdr_pass / state_summary.
    start_event_stream(socketio)

    # ------------------------------------------------------------------
    # Same-origin static serving for the CesiumJS globe (Phase 8)
    # The client must be able to fetch index.html + js/ + css/ + assets/
    # without CORS or extra ports.
    # ------------------------------------------------------------------

    @app.route("/", methods=["GET"])
    def serve_index():
        dist_dir = Path(__file__).resolve().parent.parent / "web" / "dist"
        # Only serve the bundled SPA build if it is COMPLETE (its hashed JS/CSS
        # live under dist/assets/). A partial dist/ whose index.html references
        # missing /assets/* renders a blank page, so in that case we fall back
        # to the self-contained vanilla web/ SPA (which loads correctly).
        if (dist_dir / "index.html").exists() and (dist_dir / "assets").is_dir():
            return send_from_directory(dist_dir, "index.html")
        index = WEB_DIR / "index.html"
        if index.exists():
            return send_from_directory(WEB_DIR, "index.html")
        # Fallback: a minimal page that proves the backend is alive
        # (Phase 8 will replace this with the real Cesium SPA).
        return (
            "<!doctype html><html><head><meta charset='utf-8'>"
            "<title>AstraShield Phase 7</title></head><body>"
            "<h1>AstraShield Backend (Phase 7)</h1>"
            "<p>Flask + Socket.IO (threading) is running.</p>"
            "<p>REST endpoints are live at <code>/api/health</code>, "
            "<code>/api/catalog</code>, <code>/api/events</code>, "
            "<code>/api/recommendations</code>, <code>POST /api/simulate_maneuver</code>.</p>"
            "<p>Socket.IO events: <code>clock</code>, <code>conjunction_alert</code>, "
            "<code>recommendation</code>, <code>sdr_pass</code>, <code>state_summary</code>.</p>"
            "<p>When Phase 8 lands, open <code>/</code> for the 3D globe.</p>"
            "<p>Golden timeline recommendations are served from <code>data/golden/timeline.json</code> "
            "(Phase 6 output; demo seeds from fixtures + config, not hardcoded production data).</p>"
            "</body></html>",
            200,
            {"Content-Type": "text/html; charset=utf-8"},
        )

    @app.route("/legacy", methods=["GET"])
    def serve_legacy():
        index = WEB_DIR / "index.html"
        if index.exists():
            return send_from_directory(WEB_DIR, "index.html")
        return "Legacy dashboard not found", 404

    @app.route("/js/<path:filename>", methods=["GET"])
    def serve_js(filename: str):
        dist_dir = Path(__file__).resolve().parent.parent / "web" / "dist"
        if (dist_dir / "js" / filename).exists():
            return send_from_directory(dist_dir / "js", filename)
        return send_from_directory(WEB_DIR / "js", filename)

    @app.route("/css/<path:filename>", methods=["GET"])
    def serve_css(filename: str):
        dist_dir = Path(__file__).resolve().parent.parent / "web" / "dist"
        if (dist_dir / "css" / filename).exists():
            return send_from_directory(dist_dir / "css", filename)
        return send_from_directory(WEB_DIR / "css", filename)

    @app.route("/assets/<path:filename>", methods=["GET"])
    def serve_assets(filename: str):
        dist_dir = Path(__file__).resolve().parent.parent / "web" / "dist"
        if (dist_dir / "assets" / filename).exists():
            return send_from_directory(dist_dir / "assets", filename)
        return send_from_directory(WEB_DIR / "assets", filename)

    @app.route("/cesium/<path:filename>", methods=["GET"])
    def serve_cesium(filename: str):
        dist_dir = Path(__file__).resolve().parent.parent / "web" / "dist"
        if (dist_dir / "cesium" / filename).exists():
            return send_from_directory(dist_dir / "cesium", filename)
        return send_from_directory(WEB_DIR / "cesium", filename)

    @app.route("/landing/<path:filename>", methods=["GET"])
    def serve_landing(filename: str):
        dist_dir = Path(__file__).resolve().parent.parent / "web" / "dist"
        if (dist_dir / "landing" / filename).exists():
            return send_from_directory(dist_dir / "landing", filename)
        return send_from_directory(WEB_DIR / "landing", filename)

    # Catch-all for other static files that may live at web/ root in future
    @app.route("/<path:path>", methods=["GET"])
    def serve_any_static(path: str):
        # Avoid clobbering the API routes (they are already registered)
        if path.startswith("api/"):
            return jsonify({"error": "not found"}), 404
        dist_dir = Path(__file__).resolve().parent.parent / "web" / "dist"
        if dist_dir.exists():
            target = dist_dir / path
            if target.exists() and target.is_file():
                return send_from_directory(dist_dir, path)
        target = WEB_DIR / path
        if target.exists() and target.is_file():
            return send_from_directory(WEB_DIR, path)
        return jsonify({"error": "static file not found", "path": path}), 404

    @app.errorhandler(404)
    def not_found(e):
        # For API 404s we already return JSON; for others a small hint is fine.
        if request.path.startswith("/api/"):
            return jsonify({"error": "not found", "path": request.path}), 404
        return (
            "<h1>404</h1><p>The resource was not found. "
            "Try <a href='/'>/</a> or <a href='/api/health'>/api/health</a>.</p>",
            404,
            {"Content-Type": "text/html"},
        )

    return app, socketio
