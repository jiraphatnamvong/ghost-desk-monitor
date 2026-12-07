// Device test 03 / 09: the HLK-LD2410 radar on the FireBeetle 2 (node). Guide: firmware/device-tests/README.md
// Wires (numbers as on the website's Wiring page, diagram docs/wiring/png/node-2-radar.png):
//        1 LD2410 TX -> SCK (GPIO 17), 2 RX -> D6 (GPIO 18), 3 OUT -> MI (GPIO 16),
//        4 VCC -> + rail, 5 GND -> - rail, 12 FireBeetle GND -> - rail. Pins by the text on the board's front.
// Power: the radar needs 5 V. TEMP jumper (FireBeetle VCC -> + rail) in, adapter UNPLUGGED. Take TEMP out after.
// Pass: all 4 checks PASS; sitting still shows "PERSON"; data and OUT pin agree.
// Library: MyLD2410 by Iavor Veltchev.
#include <MyLD2410.h>

#define PIN_LD_RX  17  // ESP receives here <- LD2410 TX
#define PIN_LD_TX  18  // ESP sends here    -> LD2410 RX
#define PIN_LD_OUT 16  // HIGH while the radar sees someone
#define STEPS      4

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

MyLD2410 radar(Serial1);
volatile uint32_t outChanges = 0;
void IRAM_ATTR onOut() { outChanges = outChanges + 1; }

// Counts level changes on a pin while the ESP only listens. The LD2410 sends ~10 frames a second by itself,
// so a pin its TX wire reaches shows hundreds of changes; 0 means silence. The pull-up keeps an unplugged pin HIGH.
uint32_t countEdges(int pin, uint32_t ms) {
  pinMode(pin, INPUT_PULLUP);
  uint32_t edges = 0;
  int last = digitalRead(pin);
  for (uint32_t t = millis(); millis() - t < ms;) {
    int v = digitalRead(pin);
    if (v != last) { edges++; last = v; }
  }
  return edges;
}

// Listens on SCK/17 at one baud rate for 300 ms and looks for a frame header: F4 F3 F2 F1 (data) or FD FC FB FA (reply).
bool hearsFrameAt(uint32_t baud) {
  Serial1.end();
  Serial1.begin(baud, SERIAL_8N1, PIN_LD_RX, PIN_LD_TX);
  uint32_t last4 = 0;
  for (uint32_t t = millis(); millis() - t < 300;)
    while (Serial1.available()) {
      last4 = (last4 << 8) | Serial1.read();
      if (last4 == 0xF4F3F2F1 || last4 == 0xFDFCFBFA) return true;
    }
  return false;
}

// After "radar answers" fails: works out WHICH of the hint's causes it is, by listening to both pins.
void diagnoseNoAnswer() {
  Serial1.end();
  uint32_t e17 = countEdges(PIN_LD_RX, 300), e18 = countEdges(PIN_LD_TX, 300);
  Serial.printf("      diagnosis: SCK/17 saw %lu signal changes (idle %s), D6/18 saw %lu\n", e17,
                digitalRead(PIN_LD_RX) ? "HIGH" : "LOW", e18);
  if (e17 == 0 && e18 == 0) {
    Serial.println("      -> the radar is SILENT: no power or no shared ground. Measure radar VCC to GND: expect 4.5-5.2 V.");
    Serial.println("         TEMP jumper in? wires 4/5/12 in the right rails? rails split halfway along the breadboard?");
  } else if (e17 == 0) {
    Serial.println("      -> the radar talks on D6/18, not SCK/17: wires 1 and 2 are SWAPPED. Swap them.");
  } else {
    const uint32_t bauds[] = {256000, 115200, 57600, 38400, 19200, 9600, 230400, 460800};
    for (uint32_t b : bauds)
      if (hearsFrameAt(b)) {
        if (b == 256000)
          Serial.println("      -> frames DO arrive at 256000 now: wire 1 or 12 is loose (works sometimes). Push both in.");
        else
          Serial.printf("      -> the radar is set to %lu baud, not 256000 (changed in the HLKRadarTool app?). Set it back.\n", b);
        Serial1.end();
        return;
      }
    Serial.println("      -> SCK/17 sees a signal but no valid frame at any baud: noisy line. Check wire 12 (ground) and wire 1.");
  }
  Serial1.end();
}

bool runChecks() {
  Serial1.setRxBufferSize(1024);
  Serial1.begin(256000, SERIAL_8N1, PIN_LD_RX, PIN_LD_TX);
  if (!check("radar answers", radar.begin(), "UART 256000 on SCK/17 and D6/18",
             "wires 1 and 2 swapped (most common) · no 5 V: TEMP jumper in? · wire 12 (FireBeetle GND -> - rail) missing")) {
    diagnoseNoAnswer();
    return false;
  }

  String fw = radar.getFirmware();
  if (!check("reads firmware version", fw.length() > 0, fw, "loose TX or RX wire: push both in")) return false;

  if (!check("engineering mode on", radar.enhancedMode(), "energy per distance gate",
             "wrong library: Tools > Manage Libraries, you need MyLD2410 by Iavor Veltchev"))
    return false;

  int frames = 0;
  for (uint32_t t = millis(); millis() - t < 2000;)
    if (radar.check() == MyLD2410::DATA) frames++;
  if (!check("data keeps coming", frames >= 5, String(frames) + " frames in 2 s (expect ~20)",
             "loose wire 1 (LD2410 TX -> SCK/17), or the radar is losing power"))
    return false;
  return true;
}

void setup() {
  startSerial();
  banner("Device test 03/09: LD2410 radar (node)", "1 TX->SCK/17  2 RX->D6/18  3 OUT->MI/16  4 VCC->+ rail  5 GND->- rail  12 board GND->- rail",
         "TEMP jumper in (FireBeetle VCC -> + rail), adapter UNPLUGGED");
  runUntilPass(runChecks);
  pinMode(PIN_LD_OUT, INPUT_PULLDOWN);  // an unplugged OUT wire reads LOW
  attachInterrupt(digitalPinToInterrupt(PIN_LD_OUT), onOut, CHANGE);
  Serial.println("LIVE: every second the radar answers 3 questions:");
  Serial.println("        1. Is someone here?   2. Moving or still?   3. How far away?");
  Serial.println("      Try: sit still in front of it, wave, then walk out of the room (NO comes ~5 s later).");
  Serial.println("      Type d + Enter for the detailed numbers per distance (for debugging).\n");
}

// Prints one row of 9 gate values (gate g = g*0.75 to (g+1)*0.75 m), or "  -" past the last gate the radar reports.
void printGates(const char *label, const MyLD2410::ValuesArray &v) {
  Serial.printf("  %-6s", label);
  for (uint8_t g = 0; g < 9; g++)
    if (g <= v.N) Serial.printf(" %3u", v.values[g]);
    else Serial.print("   -");
  Serial.println();
}

// Details (type d): energy 0-100 for every 0.75 m slot, plus the radar's own trigger levels.
void printDetails() {
  static bool thresholdsShown = false;
  if (!thresholdsShown && radar.requestParameters()) {  // once: the level each slot must pass to count
    thresholdsShown = true;
    Serial.println("  TRIGGER LEVELS (a slot counts as 'someone' above these)");
    Serial.println("  slot (m)  0  .75 1.5 2.3  3  3.8 4.5 5.3  6");
    printGates("move", radar.getMovingThresholds());
    printGates("still", radar.getStationaryThresholds());
  }
  Serial.printf("  slot (m)  0  .75 1.5 2.3  3  3.8 4.5 5.3  6     OUT pin changed %lu x\n", outChanges);
  printGates("move", radar.getMovingSignals());
  printGates("still", radar.getStationarySignals());
}

void loop() {
  static bool details = false;
  static uint32_t lastPrint = 0;
  radar.check();
  while (Serial.available())
    if (tolower(Serial.read()) == 'd') {
      details = !details;
      Serial.printf("(details %s)\n", details ? "ON" : "OFF");
    }
  if (millis() - lastPrint < 1000) return;
  lastPrint = millis();

  // The radar's answer, in words.
  bool here = radar.presenceDetected(), outHigh = digitalRead(PIN_LD_OUT);
  Serial.printf("[%4lu s] ", millis() / 1000);
  if (!here) {
    Serial.print("NO  - nobody here");
  } else {
    Serial.print("YES - someone is here:");
    if (radar.movingTargetDetected())
      Serial.printf("  MOVING about %.1f m away", radar.movingTargetDistance() / 100.0);
    if (radar.stationaryTargetDetected())
      Serial.printf("  STILL about %.1f m away", radar.stationaryTargetDistance() / 100.0);
  }
  // The OUT pin (wire 3) is a second, simpler answer: HIGH = someone. It should always match.
  Serial.println(outHigh == here ? "   (OUT pin agrees)" : "   (OUT pin DISAGREES: check wire 3, OUT -> MI/16)");
  if (details) printDetails();
}
