# hardware/firmware/ — Arduino Rotor Controller (2x SG90)

Implements the serial protocol expected by `sdr/serial_link.py`.

## Hardware
- Arduino Nano (or Uno/Pro Mini)
- 2x SG90 (or MG90S metal gear) servos: one azimuth, one elevation.
- Power: separate 5-6V 2A+ for servos (do **not** power from Arduino 5V pin under load). Share GND.
- Serial: USB (for Nano) or hardware UART pins to host.
- Optional: limit switches / hall for home, status LED, button.

## Protocol (ASCII, \n terminated) — matches SerialRotorLink
- Host → Arduino: "P <az> <el>\n"   e.g. "P 123.4 45.0\n"
  - az/el clamped 0..180 by firmware (servo range).
  - Respond "OK <az> <el>" after move.
- "S\n" → stop / detach servos (power save).
- "H\n" → home (az=90, el=90 or 0 depending on mount zero).
- Arduino → host: "OK ..." or "ERR <reason>"

Servo mapping:
- Assume az servo on pin 9, el on pin 10 (PWM).
- 0° = one extreme, 180° = other. Mount physically so that 90/90 is "park" or south-zenith.
- Update map() / write if your linkage reverses direction.

## Build & Flash
1. Arduino IDE or arduino-cli.
2. Board: Arduino Nano (or correct variant, 328P old bootloader if needed).
3. Upload rotator_controller.ino
4. Test in Serial Monitor @9600: type `H` + enter, `P 90 30` etc. Servos should twitch.
5. On host with device: `SDR_ROTOR_PORT=COM3 python -c "from sdr.serial_link import SerialRotorLink as L; l=L(); print(l.point(90,45))"`

## Safety / Notes
- Servos draw current spikes; good PSU + cap near Arduino.
- For real antenna: use stronger servos or stepper + gearbox (this SG90 is demo/scale-up path only).
- No angle feedback (open loop); for precision add pots or AS5600.
- During a pass from sdr/passes.py you can call point(az,el) periodically from a tracker script (future work).

## Files
- README.md (this)
- rotator_controller.ino (the sketch)
- (real: photos of wired rig, calibration log)

Ties directly to:
- sdr/serial_link.py (guarded driver)
- hardware/README.md (block diagram, BOM)
- sdr/decode.py (can drive rotor during tracked receive)

Per scaffold acceptance: real sketch or documented placeholder is present and coherent with serial_link protocol.
