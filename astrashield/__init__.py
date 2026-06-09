"""AstraShield unified CLI orchestrator.

Wires the existing root-level phase packages (ingest, propagate, conjunction, ml, agent, server)
into `python -m astrashield build|serve|verify` while preserving the individual
`python -m <phase>` entry points.

All constants come from the root config.py. No new dependencies.
"""
__version__ = "0.1.0"
