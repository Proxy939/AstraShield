"""astrashield — unified CLI entry point.

python -m astrashield build [--fixture DIR]
python -m astrashield serve [--port N]
python -m astrashield verify

Dispatches to the pipeline while preserving the individual phase entry points
(python -m ingest, python -m propagate, ... all continue to work unchanged).
"""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="astrashield",
        description="AstraShield orbital collision-avoidance orchestrator (offline pipeline + server + verify).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # build
    p_build = subparsers.add_parser(
        "build",
        help="Run the full offline pipeline (ingest→propagate→conjunction→ml→agent) and write data/golden/timeline.json",
    )
    p_build.add_argument(
        "--fixture",
        default=None,
        metavar="DIR",
        help="Use a small deterministic catalog (for CI). Example: data/golden/fixtures",
    )

    # serve
    p_serve = subparsers.add_parser(
        "serve",
        help="Start the Flask + Flask-SocketIO backend (reuses server package)",
    )
    p_serve.add_argument(
        "--port",
        type=int,
        default=5000,
        help="Port to listen on (default: 5000, matching server/__main__.py)",
    )

    # verify
    subparsers.add_parser(
        "verify",
        help="Run validation gates (Vallado, conjunction CPA, ML Iridium #1 rank) and exit non-zero on failure",
    )

    args = parser.parse_args(argv)

    if args.command == "build":
        from .pipeline import build as do_build

        try:
            do_build(args.fixture)
            return 0
        except Exception as exc:
            print(f"BUILD FAILED: {exc}", file=sys.stderr)
            return 1

    elif args.command == "serve":
        # Reuse the existing server entry point (minimal refactor in server/__main__.py adds port param with default)
        import server.__main__ as server_main

        try:
            # server_main.main accepts port= (default 5000) after the small refactor
            return server_main.main(port=args.port)
        except SystemExit as se:
            return se.code if isinstance(se.code, int) else 0
        except Exception as exc:
            print(f"SERVE FAILED: {exc}", file=sys.stderr)
            return 1

    elif args.command == "verify":
        from .pipeline import verify as do_verify

        return do_verify()

    # unreachable
    return 2


if __name__ == "__main__":
    sys.exit(main())
