# AstraShield

**End-to-end orbital collision-avoidance system + real SDR ground station.**

AstraShield ingests real catalog data (CelesTrak GP / SATCAT / SOCRATES), propagates objects with SGP4, detects conjunctions, ranks collision risk with ML, recommends avoidance maneuvers via an agentic planner, visualizes everything on a 3D CesiumJS globe, and receives live satellite signals from a custom-built SDR ground station.


## Project Memory (Graphify)

This project maintains a living **knowledge graph** of the architecture, design decisions, phases, contracts, and concepts using graphify.

**Teammates: start here for shared context**

- `graphify-out/graph.html` — interactive graph visualization (open in any browser)
- `graphify-out/GRAPH_REPORT.md` — god nodes, communities, surprising connections, suggested questions
- `graphify-out/extracted_fragment.json` — raw rich extraction (35 nodes / 80 edges / 6 communities)
- `graphify-out/graph.json` — the persistent graph data

The graph was initially built from the architectural design document + this README by a parallel extraction subagent.

To refresh after you add significant code, docs, diagrams, or notes:

```powershell
# one-time setup (if not already done)
# uv tool install graphifyy   or   pip install graphifyy

# then
/graphify .
# or using the pinned interpreter
& (Get-Content graphify-out/.graphify_python) -m graphify .
```

The `graphify-out/` directory is intentionally committed (see .gitignore comments) so the whole team shares the same evolving memory.
## Current Status

- Fresh repo with initial architecture contract.
- Parallel team tracks defined around a shared `timeline.json` interface.
- Using parallel subagents + graphify for collective project memory.

## Repository Structure

- `docs/` â€” design docs and specs
- `graphify-out/` â€” **shared project memory / knowledge graph** (commit this)
- `Readme` â€” legacy (see README.md)

## Getting Started for Teammates

1. Clone the repo
2. `cd AstraShield`
3. Open `docs/architectural-design.md` and `graphify-out/GRAPH_REPORT.md`
4. Pick your phase from the design doc
5. When you add meaningful content, update the graph so everyone benefits from the collective memory.

## License

College project â€” internal for now.
