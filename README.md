# AstraShield

**End-to-end orbital collision-avoidance system + real SDR ground station.**

AstraShield ingests real catalog data (CelesTrak GP / SATCAT / SOCRATES), propagates objects with SGP4, detects conjunctions, ranks collision risk with ML, recommends avoidance maneuvers via an agentic planner, visualizes everything on a 3D CesiumJS globe, and receives live satellite signals from a custom-built SDR ground station.

## Project Memory (Graphify)

This project uses **graphify** to maintain a living knowledge graph of the architecture, decisions, code, and concepts.

- The shared memory lives in `graphify-out/`
- Key artifacts committed to the repo so teammates get the same context on clone:
  - `graphify-out/graph.json` — the persistent graph (nodes + edges + hyperedges)
  - `graphify-out/GRAPH_REPORT.md` — audit report with god nodes, surprising connections, suggested questions
  - `graphify-out/graph.html` — interactive browser visualization
- When significant docs, papers, diagrams, or code are added, re-run graphify (or use the post-commit hook) so the memory stays up to date for the whole team.

To (re)build the graph:

```powershell
# After installing graphifyy (uv tool install graphifyy or pip install graphifyy)
# Then from repo root:
/graphify .               # full pipeline (recommended)
# or manually via the python in graphify-out/.graphify_python
```

See the [architectural design doc](docs/architectural-design.md) for the phased breakdown and `timeline.json` data contract.

## Current Status

- Fresh repo with initial architecture contract.
- Parallel team tracks defined around a shared `timeline.json` interface.
- Using parallel subagents + graphify for collective project memory.

## Repository Structure

- `docs/` — design docs and specs
- `graphify-out/` — **shared project memory / knowledge graph** (commit this)
- `Readme` — legacy (see README.md)

## Getting Started for Teammates

1. Clone the repo
2. `cd AstraShield`
3. Open `docs/architectural-design.md` and `graphify-out/GRAPH_REPORT.md`
4. Pick your phase from the design doc
5. When you add meaningful content, update the graph so everyone benefits from the collective memory.

## License

College project — internal for now.
