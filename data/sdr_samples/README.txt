data/sdr_samples/ — Committed markers for Phase 9 SDR decode offline/stub mode (sdr/decode.py)

These allow:
- `python -m sdr` (indirectly)
- CI / `astrashield build`
- Server start
- decode_pipeline(offline=True) or default
to ALWAYS succeed and return a usable PNG path without any RTL-SDR, SatDump, or capture hardware.

Files:
- README.txt (this)
- sample_noaa19_iq_2026-06-12.wav (text marker describing a real IQ/WAV)
- noaa19_apt_placeholder.png (tiny valid PNG + comment bytes; proves the decode "product")

In real usage (after building hardware/):
- During/after a pass (use `python -m sdr` to know AOS/LOS), record IQ or demod WAV.
- Run SatDump (or wxtoimg) to produce real APT PNG (shows Earth curvature, sync lines, weather features).
- Optionally commit one real sample PNG here (or keep separate) and update decode.py default path.
- Set SDR_OFFLINE=0 and wire the real capture path in decode_pipeline to exercise RTL + subprocess.

Per design: "Pre-record decoded image + raw IQ as backup (Phase 9)."

See:
- sdr/decode.py (the pipeline + stub logic)
- hardware/README.md (full chain, BOM, PCB LNA+SAW, QFH)
- hardware/firmware/ + sdr/serial_link.py (rotor during receive)
- docs/architectural-design.md Phase 9
