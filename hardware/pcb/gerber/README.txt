hardware/pcb/gerber/ — Gerber + drill outputs for RF front-end PCB

Real build:
- From KiCad: File → Fabrication Outputs → Gerbers + Drill/Place files.
- Typical layers for 2-layer: 
  front_end-F_Cu.gbr
  front_end-B_Cu.gbr
  front_end-F_Mask.gbr
  front_end-B_Mask.gbr
  front_end-F_SilkS.gbr (or .gbo)
  front_end-B_SilkS.gbr
  front_end-Edge_Cuts.gbr
  front_end.drl (excellon drill)
  (optional .gbrjob, .zip for fab)
- Commit the actual .gbr + .drl here (or a gerbers.zip).
- Add fab house order # / date to this README.

This scaffold contains only markers (no real copper data) so that the tree is complete and CI passes.

Fab notes (example for JLCPCB):
- 2 layers, 1.6mm, 1oz, HASL or ENIG, min trace 6/6 mil ok for 137MHz.
- Order qty 5-10 for prototypes.
- Paste for LNA (SOT-89 or SOT-363 package).

After fab + assembly + test with RTL-SDR: update hardware/README.md with results + link to real image decode.

See ../README.md (pcb/) and root hardware/README.md .
