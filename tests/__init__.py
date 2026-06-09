"""AstraShield tests package.

Tests for the pytest step in CI. Covers phases 3-6 (propagate, conjunction, ml, agent)
via direct in-process calls + fixture build artifacts. No network required.
Uses golden fixtures and tmp isolation for key paths.
"""
# empty package init; pytest discovers test_*.py
