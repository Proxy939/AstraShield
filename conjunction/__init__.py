"""conjunction — Phase 4 (Conjunction Detection) package.

Modules:
- broadphase.py: cKDTree broad phase (R_COARSE_KM)
- refine.py: linear CPA narrow phase
- events.py: TCA mapping + event records
- validate.py: Iridium-Cosmos + schema checks
- __main__.py: orchestrator (reads propagate cache, writes timeline events only)
"""

__all__ = ["broadphase", "refine", "events", "validate"]
