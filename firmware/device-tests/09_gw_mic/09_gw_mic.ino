// Device test 09 / 09: the MAX4466 microphone on the Waveshare (gateway). Guide: firmware/device-tests/README.md
// Wires (numbers as on the website's Wiring page, diagram docs/wiring/png/gateway-4-mic.png):
//        9 OUT -> GPIO 4, 10 GND -> - rail, 11 VCC -> + rail (3.3 V). Needs 12 (Waveshare 3V3 -> + rail) and
//        13 (GND -> - rail) from the gateway rails (docs/wiring/png/gateway-1-rails.png).
// Power: the USB-C cable.
// Pass: both checks PASS; quiet room shows a short bar, a clap a long one that doesn't hit the end.

#define PIN_MIC 4
#define STEPS   2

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

// Runs the checks until they all pass. After a FAIL it tries again every 5 s,
// so a fix shows up as PASS without uploading again (unplug USB before moving a wire).
void runUntilPass(bool (*checks)()) {
  for (;;) {
    stepNo = 0;
    if (checks()) {
      Serial.println("RESULT: PASS\n");
      return;
    }
    Serial.printf("RESULT: FAIL at step %d. Fix it; trying again in 5 s...\n\n", stepNo);
    delay(5000);
  }
}

void banner(const char *title, const char *wires, const char *power) {
  Serial.println("\n==================================================");
  Serial.printf(" %s\n", title);
  Serial.println("==================================================");
  Serial.printf("Wires: %s\nPower: %s\n\n", wires, power);
}

// ---------- this device ----------
// The mic's OUT sits at half the supply (about 2000 of 0-4095) when quiet and swings up and down
// with sound. "p2p" = loudest minus quietest sample in the window = how loud it was.

void listen(uint32_t ms, uint16_t &lo, uint16_t &hi) {
  lo = 4095;
  hi = 0;
  for (uint32_t t0 = millis(); millis() - t0 < ms;) {
    uint16_t v = analogRead(PIN_MIC);
    lo = min(lo, v);
    hi = max(hi, v);
  }
}

bool runChecks() {
  analogSetPinAttenuation(PIN_MIC, ADC_11db);  // read the full 0-3.3 V range
  uint16_t lo, hi;
  listen(500, lo, hi);
  uint16_t mid = (lo + hi) / 2;
  if (!check("mic powered (middle ~2000)", mid > 1300 && mid < 2800, "middle " + String(mid),
             "near 0: wire 9 not on GPIO 4, or no power · wires 11 (VCC->+ rail) and 10 (GND->- rail) · rails fed by 12, 13"))
    return false;

  Serial.println("      stay quiet for 1 s...");
  listen(1000, lo, hi);
  if (!check("quiet room is not too loud", hi - lo < 1500, "p2p " + String(hi - lo) + " (quiet: under ~200)",
             "gain too high: turn the tiny screw on the back counter-clockwise · or something touches the mic"))
    return false;
  return true;
}

void setup() {
  startSerial();
  banner("Device test 09/09: MAX4466 microphone (gateway)", "9 OUT->4  10 GND->- rail  11 VCC->+ rail", "USB (rails are 3.3 V)");
  runUntilPass(runChecks);
  Serial.println("LIVE: clap once. The bar should jump and fall back.");
  Serial.println("      Hits the end (4095) on a normal clap -> screw counter-clockwise. Barely moves -> clockwise.\n");
}

void loop() {
  uint16_t lo, hi;
  listen(100, lo, hi);
  uint16_t p2p = hi - lo;
  int bars = map(p2p, 0, 4095, 0, 30);
  char bar[31];
  for (int i = 0; i < 30; i++) bar[i] = i < bars ? '#' : '.';
  bar[30] = 0;
  Serial.printf("sound p2p %4u  |%s|%s\n", p2p, bar, p2p >= 4000 ? "  TOO LOUD (clipping)" : "");
  delay(150);
}
