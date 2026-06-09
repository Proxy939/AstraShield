"""sdr/serial_link.py — Optional pyserial link for rotor control (Phase 9).

Protocol (matches firmware/arduino sketch):
- ASCII, newline terminated.
- Commands: "P <az> <el>\n"  (point to az/el degrees, integers or float)
- "S\n" stop
- "H\n" home/cal
- Responses from Arduino: "OK <az> <el>" or "ERR <msg>"

Guarded:
- If pyserial not importable (shouldn't happen: pinned in requirements.txt) or no device:
  all ops become no-op that log and return success=False.
- Import of this module NEVER opens ports or requires hardware.
- Use: link = SerialRotorLink(port="COM3" or "/dev/ttyUSB0", baud=9600); link.point(az, el)
- Safe in CI / `python -m sdr` / server start.
- Port via env (DEFAULT_PORT_ENV=SDR_ROTOR_PORT); demo values fall back gracefully (production: externalize config).

Ties to:
- hardware/firmware/rotator_controller or hardware/firmware/ (Arduino Nano + 2x SG90)
- hardware/README.md block diagram / BOM
- decode_pipeline can call during a tracked pass for auto-track (future).
"""

from __future__ import annotations

import os
from typing import Any

# pyserial is in requirements.txt (pyserial==3.5) — import is guarded below.
SERIAL_AVAILABLE = False
serial = None
try:
    import serial as _serial  # type: ignore

    serial = _serial
    SERIAL_AVAILABLE = True
except ImportError as exc:
    # optional import per rules (keep fallback no-op)
    print(f"[sdr/serial_link] pyserial not available (ImportError), SERIAL_AVAILABLE=False: {exc}")
    SERIAL_AVAILABLE = False


DEFAULT_PORT_ENV = "SDR_ROTOR_PORT"  # e.g. export SDR_ROTOR_PORT=/dev/ttyACM0
DEFAULT_BAUD = 9600


class SerialRotorLink:
    """Guarded serial rotor controller. No-op when unavailable or disabled."""

    def __init__(self, port: str | None = None, baud: int = DEFAULT_BAUD, timeout: float = 1.0):
        self.port = port or os.environ.get(DEFAULT_PORT_ENV, None)
        self.baud = baud
        self.timeout = timeout
        self._ser: Any = None
        self._enabled = bool(self.port) and SERIAL_AVAILABLE
        self._last_error: str | None = None

    @property
    def is_real(self) -> bool:
        return self._enabled and self._ser is not None

    def open(self) -> bool:
        """Attempt open. Returns True only on real success."""
        if not self._enabled:
            self._last_error = "no port configured or pyserial unavailable (guarded no-op)"
            return False
        if self._ser is not None:
            return True
        try:
            self._ser = serial.Serial(self.port, self.baud, timeout=self.timeout)  # type: ignore[attr-defined]
            # brief settle
            # self._ser.write(b"H\n")  # optional home on connect
            return True
        except (OSError, RuntimeError, ValueError, TypeError) as exc:
            # hardware serial specific (SerialException is often OSError subclass)
            self._last_error = f"open failed: {exc}"
            self._ser = None
            return False

    def close(self) -> None:
        if self._ser is not None:
            try:
                self._ser.close()
            except (OSError, AttributeError) as exc:
                # guarded close, non-silent for dev
                self._last_error = f"close warn (ignored): {exc}"
            self._ser = None

    def send_command(self, cmd: str) -> tuple[bool, str]:
        """Send raw command. Returns (ok, response_or_error). Always safe."""
        if not self.open():
            return False, self._last_error or "link not open (no-op)"

        try:
            if not cmd.endswith("\n"):
                cmd += "\n"
            self._ser.write(cmd.encode("ascii", errors="ignore"))
            # Read one line response (best effort, non-fatal)
            resp = ""
            try:
                raw = self._ser.readline()
                if raw:
                    resp = raw.decode("ascii", errors="ignore").strip()
            except (OSError, UnicodeError) as exc:
                resp = "(no resp)"
            return True, resp or "OK"
        except (OSError, RuntimeError, ValueError) as exc:
            # hw serial specific
            self._last_error = str(exc)
            return False, self._last_error

    def point(self, az_deg: float, el_deg: float) -> tuple[bool, str]:
        """Point rotor. Clamped to reasonable servo range (0-180 per SG90 typical)."""
        az = max(0.0, min(180.0, float(az_deg)))
        el = max(0.0, min(180.0, float(el_deg)))
        cmd = f"P {az:.1f} {el:.1f}"
        ok, resp = self.send_command(cmd)
        return ok, f"point({az:.1f},{el:.1f}) -> {resp}"

    def stop(self) -> tuple[bool, str]:
        return self.send_command("S")

    def home(self) -> tuple[bool, str]:
        return self.send_command("H")

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, *a):
        self.close()


def send_rotor_command(port: str | None = None, cmd: str = "H") -> tuple[bool, str]:
    """One-shot helper. Used by scripts or decode during pass."""
    link = SerialRotorLink(port=port)
    if "P " in cmd:
        # parse simple
        parts = cmd.split()
        if len(parts) >= 3:
            try:
                return link.point(float(parts[1]), float(parts[2]))
            except (ValueError, TypeError, IndexError) as exc:
                # avoid silent 'pass' in core helper; log + fallthrough to home/stop
                print(f"[sdr/serial_link] rotor cmd parse failed (non-fatal): {exc}")
    if cmd.strip().upper() == "S":
        return link.stop()
    return link.home()


# Self test (safe)
if __name__ == "__main__":
    link = SerialRotorLink()
    print(f"serial_link: pyserial_available={SERIAL_AVAILABLE}, port={link.port}, real_hw={link.is_real}")
    ok, msg = link.point(90, 45)
    print(f"  point demo: ok={ok} msg={msg} (no-op unless SDR_ROTOR_PORT set + device present)")
    print("  (guarded: import + use never requires hardware)")
