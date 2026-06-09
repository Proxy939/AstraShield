# AstraShield

**End-to-end orbital collision-avoidance system + real SDR ground station.**

AstraShield ingests real catalog data (CelesTrak GP / SATCAT / SOCRATES), propagates objects with SGP4, detects conjunctions, ranks collision risk with ML, recommends avoidance maneuvers via an agentic planner, visualizes everything on a 3D CesiumJS globe, and receives live satellite signals from a custom-built SDR ground station.


## Current Status

- Fresh repo with initial architecture contract.
- Parallel team tracks defined around a shared `timeline.json` interface.

## Repository Structure

- `docs/` â€” design docs and specs
- `Readme` â€” legacy (see README.md)

## Getting Started for Teammates

1. Clone the repo
2. `cd AstraShield`
3. Open `docs/architectural-design.md`
4. Pick your phase from the design doc

## License

College project â€” internal for now.
