# hardware/ — Phase 9 SDR Ground Station (real or documented placeholders)

**Owner (per design):** Track E / Phase 9  
**Goal:** Receive live NOAA APT (primary) / Meteor LRPT / ISS signals from custom hardware; predict passes via SGP4 (in sdr/); feed `/api/sdr/passes` + `sdr_pass` Socket.IO events + `sdr_passes` in timeline.json.

**Build INDEPENDENTLY** (design): software demo (phases 1-8) never depends on live RF success. Pre-record a decoded PNG + raw IQ as backup. Real RF + custom PCB satisfies Hardware Rule #5.

## Tie to sdr/
- `sdr/passes.py`: computes AOS/LOS/max_el for targets (NOAA-19/15, Meteor, ISS) using SGP4 + observer from `config.py`. Min 20°. Offline runnable (`python -m sdr`).
- `sdr/decode.py`: documented pipeline + always-available stub mode (uses `data/sdr_samples/` placeholder). Real path: QFH → PCB → RTL-SDR → SatDump.
- `sdr/serial_link.py`: guarded pyserial for rotor pointing (protocol below). No-op if no device.
- `sdr/` import/CI safe: zero hardware requirement at import time.

`sdr/` feeds:
- `GET /api/sdr/passes` (server/timeline.py now prefers live `sdr.passes.get_predicted_passes()`)
- Socket `sdr_pass` (realtime.py)
- `timeline.json` `sdr_passes` (via `astrashield build` pipeline integration + ingest preserves)

## Block Diagram (signal + control)

```
[ QFH Antenna 137/145 MHz (see antenna/) ]
          |
          v
[ RF Front-end PCB: LNA (near ant) + Bias-T + 137MHz SAW BPF + protection ]
          |
          v (coax)
[ RTL-SDR Blog V4 (R828D, 500kHz-1.7GHz) ]  -- USB --> host
          |
   (optional rotor control)
[ Arduino Nano + 2x SG90 (elevation + azimuth) ] <--- UART (pyserial) --- [ sdr/serial_link.py ]
          |
          v
Host: (SDR# / rtl_fm or direct) → WAV/IQ → SatDump (noaa_apt / meteor_lrpt) → PNG
          |
          v
sdr/decode.py (stub or real)  -->  /api/sdr/passes + sdr_pass events + timeline
```

Rationale: LNA at antenna (best NF per Friis). SAW after LNA for out-of-band. Fixed QFH (no dish). Rotor for future auto-track / better Meteor passes (scale-up only; primary demo can be fixed pointing or manual).

## BOM (example, real build)

- Antenna: QFH for 137 MHz (see antenna/), ~1.2-1.5m tall, 50 ohm.
- LNA: SPF5189Z or similar wideband LNA (or PGA-103), ~0.6dB NF @137.
- Bias-T: for feeding LNA DC over coax (or separate).
- Filter: 137 MHz SAW (e.g. 137.5MHz center, ~2-3MHz BW) or ceramic.
- RTL-SDR: Blog V4 (TCXO, better LNA inside, HF+).
- Rotor (optional/demo): Arduino Nano, 2x SG90 (or MG90S), 3D printed / wood frame, 5-6V supply, serial over USB.
- Misc: SMA/MCX pigtails, RG58 or better coax short run, enclosure for PCB, PSU, USB cables.
- Software on host: rtl-sdr drivers, SatDump (https://github.com/SatDump/SatDump), optional SDR#.

Total ~$80-150 depending on sourcing (RTL-SDR V4 ~$35, PCB fab cheap, SG90s $3).

## Real vs Placeholder Note (acceptance)

- **sdr/**: Fully functional offline (passes via SGP4, decode stub always returns PNG path, serial guarded no-op). `python -m sdr` prints passes. `/api/sdr/passes` works (live or golden).
- **hardware/**: Coherent documented placeholders + TODOs for:
  - pcb/ : KiCad/EasyEDA sources + schematic PDF + gerber placeholders (see pcb/README or .TODO files).
  - antenna/ : QFH design notes + critical dimensions for 137 MHz.
  - firmware/ : Arduino .ino implementing serial protocol expected by serial_link.py (P az el, S, H).
- For submission/demo: either (a) build real PCB + antenna + capture one real/ pre-recorded PNG + include files, or (b) use the clear placeholders + this README (as allowed by "or clear placeholders + TODO").
- Pre-recorded sample PNG/IQ goes in data/sdr_samples/ (decode.py ensures markers).

See also:
- docs/architectural-design.md (Phase 9 section)
- sdr/ source (relative)
- data/golden/timeline.json (sdr_passes example)

## Next (manual, post-scaffold)
1. Fabricate PCB (KiCad project in pcb/).
2. Wind / 3D-print QFH per antenna/ dims.
3. Flash firmware/.
4. `SDR_OFFLINE=0 python -c "from sdr.decode import decode_pipeline; print(decode_pipeline(offline=False))"`
5. During a predicted pass (`python -m sdr`), point + capture.
6. Update pipeline/timeline with real image path if desired (out of scope for scaffold).

This completes the Phase 9 scaffold per task.
