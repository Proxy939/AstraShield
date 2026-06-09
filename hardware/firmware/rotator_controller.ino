/*
  AstraShield Phase 9 — Rotor Controller (Arduino Nano + 2x SG90)
  Serial protocol matches sdr/serial_link.py exactly.

  Commands (9600 8N1, \n terminated):
    "P <az> <el>\n"   -> move, reply "OK <az> <el>"
    "S\n"             -> stop/detach, reply "OK STOP"
    "H\n"             -> home (90,90), reply "OK HOME"

  Pins (change as needed):
    AZ_SERVO 9
    EL_SERVO 10

  Power: servos on external 5-6V rail. Arduino USB or 7-12V barrel. Common GND.

  This is the reference implementation for the scaffold.
  Real build may add endstops, better mapping, current sensing, LED status.
*/

#include <Servo.h>

#define AZ_PIN 9
#define EL_PIN 10
#define BAUD 9600

Servo azServo;
Servo elServo;

bool attached = false;

void attachServos() {
  if (!attached) {
    azServo.attach(AZ_PIN);
    elServo.attach(EL_PIN);
    attached = true;
  }
}

void detachServos() {
  if (attached) {
    azServo.detach();
    elServo.detach();
    attached = false;
  }
}

void moveTo(float az, float el) {
  attachServos();
  // Clamp to servo range
  az = constrain(az, 0.0, 180.0);
  el = constrain(el, 0.0, 180.0);
  azServo.write((int)az);
  elServo.write((int)el);
  delay(300); // crude settle; real: use speed ramp or read feedback
  Serial.print("OK ");
  Serial.print(az, 1);
  Serial.print(" ");
  Serial.println(el, 1);
}

void homePosition() {
  // Home servo positions without calling moveTo() which would send a response (BUG-35 fix)
  // Protocol: "H" must reply exactly "OK HOME" (one line); moveTo() replies "OK az el"
  attachServos();
  azServo.write(90);
  elServo.write(90);
  delay(300);
  Serial.println("OK HOME");  // ← ONLY one response: matches protocol + prevents readline poisoning
}

void stopMotion() {
  detachServos();
  Serial.println("OK STOP");
}

void setup() {
  Serial.begin(BAUD);
  // Do not attach on boot (power save + no twitch)
  attached = false;
  Serial.println("AstraShield rotator ready. P az el | S | H");
}

void loop() {
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    line.trim();
    if (line.length() == 0) return;

    if (line.startsWith("P ") || line.startsWith("p ")) {
      // parse "P 123.4 45"
      float az = 90, el = 90;
      int n = sscanf(line.c_str(), "%*s %f %f", &az, &el);
      if (n >= 2) {
        moveTo(az, el);
      } else {
        Serial.println("ERR bad P args");
      }
    } else if (line.equalsIgnoreCase("S")) {
      stopMotion();
    } else if (line.equalsIgnoreCase("H")) {
      homePosition();
    } else {
      Serial.print("ERR unknown cmd: ");
      Serial.println(line);
    }
  }
}
