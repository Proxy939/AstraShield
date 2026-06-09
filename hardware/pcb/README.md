# hardware/pcb/ — RF Front-end (LNA + Bias-T + 137 MHz SAW)

Per Phase 9 spec + hardware/README.md:
- LNA as close to antenna as possible (Friis).
- Order: antenna → LNA → SAW BPF → bias-tee (or integrated) → long coax → RTL-SDR.
- Or antenna → bias-tee (for DC) + protection → LNA on board? But best NF = LNA first after ant.
- Target: 137-138 MHz passband, >20-30dB gain, NF <1dB, SAW for strong out-of-band rejection (pager, FM broadcast etc).

## Contents (this scaffold)
- front_end.kicad_sch : placeholder text (real = full KiCad schematic + project)
- front_end.kicad_pcb : placeholder
- schematic.pdf.place.txt : note for real exported PDF
- gerber/ : dir + README + sample .gbr placeholder files (real Gerbers from fab)
- TODO.txt : explicit next steps + EasyEDA/KiCad instructions

## KiCad / EasyEDA Instructions (for real build)
1. Create new project "astrashield_rf_front_end".
2. Schematic:
   - SMA female in (from QFH).
   - DC block cap + ESD diode (e.g. ESD5Z) on RF path.
   - LNA: SPF5189Z (or ERA-50SM, PGA-103) + bias resistors + choke for Vcc.
   - SAW: e.g. SF2124B (or 137MHz SAW from Murata/Epcos) between LNA out and out.
   - Optional second stage or attenuator pad.
   - Bias-T (inductor + cap) or separate feed for LNA if not using coax bias.
   - SMA out to RTL or to coax.
   - 5V LDO or direct from USB/battery with protection.
3. Layout: short traces, ground plane, LNA close to input SMA, filter after, via stitching, keep digital away.
4. Export: schematic PDF, Gerbers (top/bottom copper, mask, silk, drill, outline), BOM.
5. Fab: JLCPCB / PCBWay / OSHPark (2-layer 1.6mm FR4 fine for 137MHz).

## Placeholder files
The .kicad_* and gerber/*.gbr here are text markers. Replace with real exports when fabricated.

See root hardware/README.md for full BOM / rationale / tie-in to sdr/decode.py + serial_link.
See docs/architectural-design.md "Phase 9 — SDR Ground Station (hardware)".

## TODO (post scaffold)
- [ ] Draw real schematic in KiCad/EasyEDA matching block diagram.
- [ ] Layout + DRC.
- [ ] Generate + commit schematic.pdf , full gerber set (or zip).
- [ ] Order + assemble + test with RTL-SDR + known strong signal or NOAA pass.
- [ ] Update this README with measured gain / NF / photos.
- [ ] (Optional) version the board (rev1) + add version to filename.

This + antenna/ + firmware/ + sdr/ = complete Phase 9 hardware track (real or documented per acceptance).
