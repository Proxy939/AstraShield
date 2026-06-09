# hardware/antenna/ — QFH (Quadrifilar Helix) for 137 MHz (NOAA/Meteor primary)

## Design Notes
- QFH is circularly polarized, excellent for LEO weather sats (right-hand or left-hand CP depending on sense; NOAA APT usually RHCP from ground? verify).
- Fixed (non-tracking) mount for primary demo simplicity. Elevation ~30-60° tilt toward typical passes or vertical.
- 50 ohm feed (one leg driven, other parasitic or split).
- Bandwidth sufficient for 137.1-137.6 + guard.
- Size: for 137.5 MHz center, wavelength ~2.18 m, helix dimensions scaled accordingly.
- Materials: copper tubing / wire (2-4mm), PVC or fiberglass mast, 3D printed or wood spreaders, SO-239 or SMA pigtail to LNA (LNA **at feedpoint** for best NF).
- Gain ~3-5 dBic typical, pattern good overhead to ~20° elev (perfect match to our min_elev=20° predictor in sdr/passes.py).

## Critical Dimensions (137 MHz, ~137.5 center)
See qfh_137mhz_dims.txt for exact numbers + formulas.

Typical starting values (from public calculators for 137.5 MHz, 2-turn, 1/2 wave):
- Axial length (height of helix): ~0.5 * lambda ≈ 1.09 m
- Diameter of each loop (D): ~0.175 * lambda ≈ 0.38 m  (or tuned 0.4 m range)
- Turn spacing (S): ~0.25 * lambda or per calc
- Number of turns: 2 (common for portable) or 4 for more gain/directivity.
- Wire/tube diameter: 3-6 mm
- Phasing / feed: crossed loops with 90° offset, one loop slightly larger or detuned for CP.
- Mast: non-conductive extension below feed.

Formulas (approx):
  lambda = 299.792 / f_mhz   # meters
  For "Eggbeater" or classic QFH variants differ slightly; use online QFH calculator (e.g. "QFH calculator 137") then validate with NEC or VNA.

Tune: build slightly long, trim while watching SWR or using RTL-SDR + noise source / known pass.

## Fabrication
- Wind on form (bucket or printed jig).
- Solder or use hose clamps at cross points.
- Waterproof feedpoint + LNA box (3D print or project box) mounted right at the QFH junction.
- Guy wires or mount to existing pole / balcony rail. Point fixed south-ish for northern hemisphere mid-lat (or adjust per observer in config.py).

## Integration with rest of Phase 9
- Output coax (short low-loss) → PCB LNA input (or LNA in the box at feed).
- Predicted passes from sdr/passes.py (using same observer lat/lon) tell you when to expect signal.
- During pass: optionally use serial_link + firmware rotator for better tracking (or manual for scaffold).
- Decode: sdr/decode.py (stub or real SatDump).

## Files here
- README.md (this)
- qfh_137mhz_dims.txt (numbers + build notes)
- (optional in real: Fusion 360 .f3d or STEP, photos, SWR plot, NEC model)

Per DoD in architectural-design.md: "Fusion 360 antenna files" (or documented CAD notes + dims = placeholder acceptable for scaffold).

See hardware/README.md (BOM, full block, rationale) and sdr/ for software side.
See docs/architectural-design.md Phase 9 for "QFH antenna".
