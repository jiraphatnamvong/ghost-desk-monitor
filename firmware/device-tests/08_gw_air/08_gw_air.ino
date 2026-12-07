// Device test 08 / 09: the SCD41 CO2 / temperature / humidity sensor on the Waveshare (gateway).
// Guide: firmware/device-tests/README.md
// Wires (numbers as on the website's Wiring page, diagram docs/wiring/png/gateway-3-co2.png), by the labels PRINTED ON
//        YOUR SCD41 (the order differs between sellers): 5 VCC -> + rail (3.3 V), 6 GND -> - rail,
//        7 SCL -> SCL bus column, 8 SDA -> SDA bus column.
//        Needs the gateway's rails and bus first (docs/wiring/png/gateway-1-rails.png): 12 Waveshare 3V3 (top left) -> + rail,
//        13 GND (bottom left) -> - rail, 14 SDA bus column (below the breadboard's centre gap) -> GPIO 8,
//        15 SCL bus column (above the gap) -> GPIO 9.
// Power: the USB-C cable.
// Pass: all 4 checks PASS; breathing on it raises CO2 within about 10 s.
#include <Wire.h>

#define PIN_SDA 8
#define PIN_SCL 9
#define SCD41   0x62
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
// The SCD41 talks in 16-bit commands and answers in 16-bit words, each followed by a CRC byte.
// A good CRC proves the wires carry the data cleanly, not just that the chip is there.

uint8_t crc8(const uint8_t *d, int n) {
  uint8_t c = 0xFF;
  for (int i = 0; i < n; i++) {
    c ^= d[i];
    for (int b = 0; b < 8; b++) c = (c & 0x80) ? (c << 1) ^ 0x31 : (c << 1);
  }
  return c;
}

bool command(uint16_t c) {
  Wire.beginTransmission(SCD41);
  Wire.write(c >> 8);
  Wire.write(c & 0xFF);
  return Wire.endTransmission() == 0;
}

// Reads n words. False if the sensor sent fewer bytes or a CRC is wrong.
bool readWords(uint16_t *w, int n) {
  if (Wire.requestFrom(SCD41, n * 3) != n * 3) return false;
  bool ok = true;
  for (int i = 0; i < n; i++) {
    uint8_t b[3] = {(uint8_t)Wire.read(), (uint8_t)Wire.read(), (uint8_t)Wire.read()};
    if (crc8(b, 2) != b[2]) ok = false;
    w[i] = (b[0] << 8) | b[1];
  }
  return ok;
}

bool dataReady() {
  uint16_t st;
  return command(0xE4B8) && (delay(1), readWords(&st, 1)) && (st & 0x07FF);
}

bool readMeasurement(uint16_t &co2, float &t, float &rh) {
  uint16_t w[3];
  if (!command(0xEC05)) return false;
  delay(1);
  if (!readWords(w, 3)) return false;
  co2 = w[0];
  t = -45 + 175.0f * w[1] / 65535;
  rh = 100.0f * w[2] / 65535;
  return true;
}

bool runChecks() {
  Wire.begin(PIN_SDA, PIN_SCL, 100000);
  int found;
  String list = scanI2C(found);
  if (!check("I2C: something answers", found > 0, "found:" + list,
             "wires 14 (SDA bus->8) and 15 (SCL bus->9), try swapping · wire 12 (3V3->+ rail) · wire 13 (GND->- rail) · pins soldered?"))
    return false;

  if (!check("SCD41 at 0x62", answers(SCD41), "found:" + list + " (SCD41 = 0x62; 0x23 is the light sensor, fine)",
             "wire the SCD41 by the labels printed on IT (order differs by seller) · wires 5 and 6 (VCC, GND) · wires 7 and 8 in the right bus columns"))
    return false;

  command(0x3F86);  // stop measuring (in case it was running), then ask for the serial number
  delay(500);
  uint16_t sn[3] = {0, 0, 0};
  bool snOk = command(0x3682) && (delay(1), readWords(sn, 3));
  char snText[20];
  snprintf(snText, sizeof snText, "serial %04X%04X%04X", sn[0], sn[1], sn[2]);
  if (!check("talks back cleanly (CRC)", snOk, snText, "loose or long SDA/SCL wires: push them in, keep them short"))
    return false;

  command(0x21B1);  // start measuring: one result every 5 s
  Serial.println("      waiting for the first measurement (up to 10 s)...");
  uint16_t co2 = 0;
  float t = 0, rh = 0;
  bool got = false;
  for (uint32_t t0 = millis(); millis() - t0 < 10000 && !got;) {
    delay(500);
    got = dataReady() && readMeasurement(co2, t, rh);
  }
  char m[48];
  snprintf(m, sizeof m, "CO2 %u ppm  %.1f C  %.0f %%RH", co2, t, rh);
  if (!check("first measurement", got && co2 > 0, m, "no result in 10 s: power the board off and on, then try again"))
    return false;
  return true;
}

void setup() {
  startSerial();
  banner("Device test 08/09: SCD41 air sensor (gateway)", "by its labels: 5 VCC->+  6 GND->-  7 SCL->SCL bus  8 SDA->SDA bus (bus: 14->8, 15->9)",
         "USB (rails are 3.3 V)");
  runUntilPass(runChecks);
  Serial.println("LIVE: a new line every 5 s (the sensor's own pace).");
  Serial.println("      Breathe on it gently for 3-5 s: CO2 rises within ~10 s, then falls over 1-2 minutes.");
  Serial.println("      Fresh air 400-600 ppm, a room with people 600-1000.\n");
}

void loop() {
  uint16_t co2;
  float t, rh;
  if (dataReady() && readMeasurement(co2, t, rh)) Serial.printf("CO2 %4u ppm   %.1f C   %.0f %%RH\n", co2, t, rh);
  delay(500);
}
