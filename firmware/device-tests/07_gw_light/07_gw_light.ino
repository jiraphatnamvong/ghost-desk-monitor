// Device test 07 / 09: the BH1750 light sensor on the Waveshare (gateway). Guide: firmware/device-tests/README.md
// Wires (numbers as on the website's Wiring page, diagram docs/wiring/png/gateway-2-light.png):
//        1 VCC -> + rail (3.3 V), 2 GND -> - rail, 3 SCL -> SCL bus column, 4 SDA -> SDA bus column. ADDR gets no wire.
//        Needs the gateway's rails and bus first (docs/wiring/png/gateway-1-rails.png): 12 Waveshare 3V3 (top left) -> + rail,
//        13 GND (bottom left) -> - rail, 14 SDA bus column (below the breadboard's centre gap) -> GPIO 8,
//        15 SCL bus column (above the gap) -> GPIO 9.
// Power: the USB-C cable. The gateway rails are 3.3 V.
// Pass: all 4 checks PASS; covering it drops to about 0 lux.
#include <Wire.h>

#define PIN_SDA 8
#define PIN_SCL 9
#define STEPS   4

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

// Lists every I2C address that answers, e.g. " 0x23 0x62". found = how many answered.
String scanI2C(int &found) {
  String list;
  found = 0;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      list += " 0x" + String(a, HEX);
      found++;
    }
  }
  return found ? list : String(" nothing");
}

bool answers(uint8_t addr) {
  Wire.beginTransmission(addr);
  return Wire.endTransmission() == 0;
}

// ---------- this device ----------

uint8_t addr = 0x23;  // 0x23 with ADDR unwired; 0x5C if ADDR is tied to 3.3 V (also fine)

bool command(uint8_t c) {
  Wire.beginTransmission(addr);
  Wire.write(c);
  return Wire.endTransmission() == 0;
}

float readLux() {
  if (Wire.requestFrom(addr, (uint8_t)2) != 2) return -1;
  uint16_t raw = (Wire.read() << 8) | Wire.read();
  return raw / 1.2f;
}

bool runChecks() {
  Wire.begin(PIN_SDA, PIN_SCL, 100000);
  int found;
  String list = scanI2C(found);
  if (!check("I2C: something answers", found > 0, "found:" + list,
             "wires 14 (SDA bus->8) and 15 (SCL bus->9), try swapping · wire 12 (3V3->+ rail) · wire 13 (GND->- rail) · pins soldered?"))
    return false;

  addr = answers(0x23) ? 0x23 : 0x5C;
  if (!check("BH1750 found", answers(addr), "found:" + list + " (BH1750 = 0x23; 0x62 is the air sensor, that's fine)",
             "wires 3 and 4 in the right bus columns (SCL above the gap, SDA below) · wires 1 and 2 · leave ADDR unwired"))
    return false;

  bool started = command(0x01) && command(0x10);  // power on, then measure continuously (1 lux steps)
  if (!check("starts measuring", started, "power on + continuous mode", "loose SDA or SCL wire: push them in"))
    return false;

  delay(200);  // first measurement takes ~180 ms
  float lux = readLux();
  if (!check("first reading", lux >= 0, String(lux, 0) + " lux", "loose SDA or SCL wire: push them in")) return false;
  return true;
}

void setup() {
  startSerial();
  banner("Device test 07/09: BH1750 light sensor (gateway)", "1 VCC->+  2 GND->-  3 SCL->SCL bus  4 SDA->SDA bus  ADDR unwired (bus: 14->8, 15->9)",
         "USB (rails are 3.3 V)");
  runUntilPass(runChecks);
  Serial.println("LIVE: cover it with your hand (about 0), then shine a phone torch on it (thousands).");
  Serial.println("      A lit room is about 200-500 lux.\n");
}

void loop() {
  float lux = readLux();
  int bars = lux < 0 ? 0 : constrain((int)(log10(lux + 1) * 6), 0, 24);  // log scale: 0 .. ~10000 lux
  char bar[25];
  for (int i = 0; i < 24; i++) bar[i] = i < bars ? '#' : '.';
  bar[24] = 0;
  if (lux < 0) Serial.println("light  read FAILED: loose SDA/SCL wire");
  else Serial.printf("light %7.0f lux  |%s|\n", lux, bar);
  delay(500);
}
