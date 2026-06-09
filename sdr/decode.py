"""sdr/decode.py — Mockable RTL-SDR → SatDump decode pipeline for Phase 9.

Per architectural-design.md + task:
Signal chain (real):
  QFH 137MHz → RF PCB (LNA + bias-tee + SAW) → RTL-SDR Blog V4 → (SDR# FM ~40kHz or direct)
  → WAV 11.025kHz (or raw IQ .wav/.cu8) → SatDump (primary decoder for NOAA APT / Meteor LRPT)
  → PNG image product.

This module:
- Documents the full pipeline with comments.
- Provides stub/offline mode: when no device or --offline / env var, uses a committed sample file
  (or synthesizes a placeholder PNG path) so CI / `python -m sdr` / server start never require hardware.
- Guards all real-hw imports / calls (rtlsdr, sounddevice, subprocess to satdump etc).
- Primary demo target: NOAA APT PNG.

Public API (safe at import):
    decode_pipeline(satellite="NOAA-19", mode="APT", offline=True, sample_path=None) -> dict
        Returns: {"status": "stub"|"success"|"error", "output_png": "data/sdr_samples/..." or None, "note": "..."}
    list_decoders() -> list[str]

Constraints:
- NO pyserial / rtlsdr / subprocess calls on module import.
- No hard dependency on satdump binary (documented TODO for real runs).
- Sample files live under data/sdr_samples/ (we create a README placeholder here).
- Real decode is opt-in; the software demo / golden timeline never depends on live success (pre-record backup per design).
- Placeholder / sample paths are demo fixtures for offline (production paths externalized via env/files).

Ties to hardware/: see hardware/README.md for PCB + antenna + firmware. serial_link separate for rotor.

Example offline:
    from sdr.decode import decode_pipeline
    res = decode_pipeline(offline=True)
    print(res["output_png"])   # points at placeholder or sample

For real:
    # (after installing rtl-sdr + satdump + building PCB)
    res = decode_pipeline(offline=False, record_iq=True)
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

# Sample dir (committed placeholder so paths resolve even if no real capture)
SDR_SAMPLES_DIR = Path("data/sdr_samples")

def _ensure_sdr_dir() -> None:
    SDR_SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

PLACEHOLDER_PNG = SDR_SAMPLES_DIR / "noaa19_apt_placeholder.png"
SAMPLE_IQ = SDR_SAMPLES_DIR / "sample_noaa19_iq_2026-06-12.wav"  # .wav or .cu8 in real use


def _ensure_placeholder() -> Path:
    """Create a tiny placeholder PNG marker (text file pretending to be image for demo)."""
    _ensure_sdr_dir()
    if not PLACEHOLDER_PNG.exists():
        # Minimal valid-ish PNG header + comment (won't render as photo but proves path + offline flow)
        # Real captures would be actual 8-bit grayscale or RGB APT image from SatDump.
        PLACEHOLDER_PNG.write_bytes(
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
            b"\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\xfe\xdc\xdc\x00\x00\x00\x00IEND\xaeB`\x82"
            + b"\n# AstraShield SDR Phase 9 placeholder (offline stub). Replace with real SatDump PNG for demo.\n"
            + b"# Captured via: QFH -> PCB LNA+SAW -> RTL-SDR -> SatDump (APT decoder)\n"
        )
    return PLACEHOLDER_PNG


def _ensure_sample_iq() -> Path:
    """Ensure a sample IQ/wav marker exists for offline decode path."""
    _ensure_sdr_dir()
    if not SAMPLE_IQ.exists():
        SAMPLE_IQ.write_text(
            "# Placeholder for recorded baseband / IQ sample (11.025 kHz or 40 kHz FM demod WAV, or raw .cu8 IQ).\n"
            "# In real run: use rtl_sdr or SDR# + audio recording during a pass, or direct IQ from rtl_fm.\n"
            "# Then feed to: satdump live noaa_apt <input> <output_dir>  (or meteor lrpt etc).\n"
            "# See hardware/README.md and docs/architectural-design.md for full chain + BOM.\n"
            "# This file allows decode_pipeline(offline=True) to always return a usable 'sample' path.\n",
            encoding="utf-8",
        )
    return SAMPLE_IQ


def list_decoders() -> list[str]:
    """Return documented decoder backends (order = preference)."""
    return [
        "satdump (primary, supports NOAA APT, Meteor LRPT, others)",
        "wxtoimg (legacy fallback, APT only)",
        "stub/offline (uses committed sample + placeholder PNG; always available)",
    ]


def decode_pipeline(
    satellite: str = "NOAA-19",
    mode: str = "APT",
    offline: bool | None = None,
    sample_path: str | Path | None = None,
    record_iq: bool = False,
) -> dict[str, Any]:
    """Run (or stub) the decode pipeline.

    Args:
        satellite: e.g. "NOAA-19"
        mode: "APT" | "LRPT" | "FM"
        offline: force stub (None = auto: True if SDR_OFFLINE=1 or no rtlsdr detected)
        sample_path: explicit path to IQ/WAV for offline
        record_iq: if real mode, also save raw IQ alongside

    Returns dict with status + output_png (may be placeholder) + note.
    Never raises on missing hw; always returns a result.
    """
    _ensure_sdr_dir()
    if offline is None:
        offline = os.environ.get("SDR_OFFLINE", "1").lower() in ("1", "true", "yes", "on")

    note_parts: list[str] = []
    output: Path | None = None

    if offline:
        # === STUB / OFFLINE PATH (guaranteed, no hw, for CI / build / demo) ===
        sample = Path(sample_path) if sample_path else _ensure_sample_iq()
        png = _ensure_placeholder()
        note_parts.append(
            "OFFLINE/STUB mode (SDR_OFFLINE or forced). No RTL-SDR, no SatDump subprocess. "
            "Using committed sample marker + placeholder PNG so pipeline is always runnable."
        )
        note_parts.append(f"Input sample: {sample}")
        note_parts.append(
            "Real flow would be: rtl_fm -M fm -f 137.1M -s 40k | ... -> satdump noaa_apt <wav> <outdir> -> PNG"
        )
        output = png
        status = "stub"
    else:
        # === ATTEMPT REAL PATH (guarded; fails soft to stub) ===
        # Imports are INSIDE the branch — module import never pulls rtlsdr/pyserial/subprocess.
        try:
            # Example guarded real capture sketch (NOT exercised in CI; for manual runs on hw rig)
            # import rtlsdr  # or pyrtlsdr, subprocess for rtl_sdr / rtl_fm
            # from .serial_link import ... (if rotor pointing needed during pass)
            #
            # Pseudocode (documented only):
            #   freq = 137100000 if mode=="APT" else ...
            #   # 1. optionally point rotor via serial_link
            #   # 2. capture: subprocess.run(["rtl_fm", "-f", str(freq), ...], ...) -> wav
            #   #    or direct: sdr = RtlSdr(); sdr.sample_rate=... ; iq = sdr.read_samples(...)
            #   # 3. decode: subprocess.run(["satdump", "live", "noaa_apt", str(wav), str(outdir)])
            #   # 4. find latest PNG in outdir
            #
            # For now we soft-fail to stub + document (real execution path left as manual for Phase 9 hw owner).
            note_parts.append("Real-hw path requested but not fully wired in this scaffold (guarded).")
            note_parts.append("See comments in decode.py + hardware/README.md + SatDump docs.")
            # Fall through to stub output so caller always gets a PNG path.
            output = _ensure_placeholder()
            status = "stub"  # or "success" once you wire the subprocess + validate a real PNG
            note_parts.append("Fell back to placeholder (replace with actual SatDump product for submission).")
        except Exception as exc:
            # hardware (sdr/decode real path): keep guarded no-op fallback to stub (never raise).
            # Use specific (ImportError for opt imports, OSError/.. for hw) when wiring real code; Exception ensures contract.
            output = _ensure_placeholder()
            status = "error"
            note_parts.append(f"Real decode attempt failed safely: {exc}. Using offline placeholder.")

    return {
        "status": status,
        "satellite": satellite,
        "mode": mode,
        "output_png": str(output) if output else None,
        "note": " | ".join(note_parts),
        "pipeline": "QFH -> LNA+bias+SAW(PCB) -> RTL-SDR -> (demod) -> SatDump -> PNG",
        "record_iq": bool(record_iq and not offline),
    }


# Convenience for __main__ or tests
if __name__ == "__main__":
    print("sdr.decode decoders:", list_decoders())
    res = decode_pipeline()
    print("decode_pipeline() ->", res)
