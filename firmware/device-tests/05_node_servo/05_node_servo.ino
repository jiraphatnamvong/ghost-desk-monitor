// Device test 05 / 09: the TD-7120MG servo on the FireBeetle 2 (node). Guide: firmware/device-tests/README.md
// Wires (numbers as on the website's Wiring page, diagram docs/wiring/png/node-4-servo.png):
//        13 servo S (orange or white) -> D12 (GPIO 12), 14 + (red) -> + rail, 15 - (brown or black) -> - rail,
//        C1 1000 uF across the rails right beside wires 14 and 15 (stripe and short leg = -). No horn on the servo yet.
//        Also in: 16 and 17 (DC jack -> rails, docs/wiring/png/node-1-power.png) and 12 (FireBeetle GND -> - rail).
// Power: adapter plugged in (it powers the servo), wire 11 OUT, then USB in.
// Pass: check 1 PASS, the servo turns on 0 / 1 / 2, goes quiet after each move, and "sweep" ends without a restart.
// To fine-tune the three sign positions, flash the node firmware and use "p <us>" / "set <face> <us>" (build guide).

#define PIN_SERVO 12
#define HOLD_MS   900
#define STEPS     1

// ---------- test framework: the same in every device test ----------
int stepNo = 0;

// One numbered check. On FAIL it also says what to look at, most likely cause first.
bool check(const char *what, bool ok, const String &detail, const char *hint) {
  stepNo++;
  Serial.printf("[%d/%d] %-28s %s  %s\n", stepNo, STEPS, what, ok ? "PASS" : "FAIL", detail.c_str());
  if (!ok) Serial.printf("      -> check: %s\n", hint);
  return ok;
}

// Waits up to 5 s for the Serial Monitor, so the first lines aren't lost.
void startSerial() {
  Serial.begin(115200);
  for (uint32_t t = millis(); !Serial && millis() - t < 5000;) delay(10);
  delay(500);
}

void banner(const char *title, const char *wires, const char *power) {
  Serial.println("\n==================================================");
  Serial.printf(" %s\n", title);
  Serial.println("==================================================");
  Serial.printf("Wires: %s\nPower: %s\n\n", wires, power);
}

// ---------- this device ----------
// A servo can't report back, so you are the check: watch it and listen.

const uint16_t FACE_US[3] = {500, 1389, 2278};  // 0 = IN USE, 1 = AWAY, 2 = FREE (0, 120, 240 degrees)
const char *FACE_NAME[3] = {"IN USE", "AWAY", "FREE"};

void pulse(uint16_t us) {
  ledcWrite(PIN_SERVO, (uint32_t)us * ((1 << 14) - 1) / 20000);  // 50 Hz, 14-bit
  delay(HOLD_MS);
  ledcWrite(PIN_SERVO, 0);  // stop the pulses: no humming, no holding current
}

void help() {
  Serial.println("type:  0 | 1 | 2      turn to IN USE / AWAY / FREE");
  Serial.println("       p 1400         any position, 500-2500");
  Serial.println("       sweep          10 moves in a row (power test)");
}

void setup() {
  startSerial();
  banner("Device test 05/09: TD-7120MG servo (node)", "13 S->D12/12  14 red->+ rail  15 brown->- rail  C1 beside 14/15, stripe on -",
         "adapter in (jack wires 16, 17), wire 11 OUT, then USB in");
  // A brownout restart means the power dipped while the servo moved, so this check is about the LAST run.
  bool brownout = esp_reset_reason() == ESP_RST_BROWNOUT;
  check("no power dip last time", !brownout, brownout ? "the board restarted from a BROWNOUT" : "ok",
        "adapter plugged in (wires 16, 17)? · C1 right beside wires 14 and 15, stripe on - · wire 14 (servo red) on the + rail");
  ledcAttachChannel(PIN_SERVO, 50, 14, 4);
  ledcWrite(PIN_SERVO, 0);
  Serial.println();
  help();
  Serial.println("\nIf it doesn't move: wire 13 on D12 (GPIO 12)? adapter plugged in? wires 14 and 15 on the rails?");
}

void loop() {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n');
  line.trim();
  if (line == "0" || line == "1" || line == "2") {
    int f = line.toInt();
    Serial.printf("-> face %d %s (%u us). It should turn, then go quiet.\n", f, FACE_NAME[f], FACE_US[f]);
    pulse(FACE_US[f]);
  } else if (line.startsWith("p ")) {
    uint16_t us = constrain(line.substring(2).toInt(), 500, 2500);
    Serial.printf("-> %u us (about %.0f degrees)\n", us, (us - 500) * 270.0 / 2000);
    pulse(us);
  } else if (line == "sweep") {
    const int order[] = {0, 1, 2, 1};
    for (int i = 0; i < 10; i++) {
      pulse(FACE_US[order[i % 4]]);
      Serial.printf("move %d/10\n", i + 1);
    }
    Serial.println("sweep done, no restart: PASS");
  } else if (line.length()) {
    help();
  }
}
