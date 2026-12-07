// Device test 04 / 09: the VL53L1X distance sensor on the FireBeetle 2 (node). Guide: firmware/device-tests/README.md
// Wires (numbers as on the website's Wiring page, diagram docs/wiring/png/node-3-tof.png):
//        6 VCC -> 3V3 pin (NOT the 5 V rail), 7 GND -> - rail, 8 SCL -> D3 (GPIO 38), 9 SDA -> D7 (GPIO 9).
//        10 GPIO1 -> MO (GPIO 15) is optional; XSHUT gets no wire. Wire 12 (FireBeetle GND -> - rail) from test 03
//        stays in. Not the pins printed SDA / SCL: those are the camera's.
// Power: USB only.
// Pass: all 4 checks PASS; pointed at the ceiling it reads about the ceiling height.
// Library: VL53L1X by Pololu.
#include <Wire.h>
#include <VL53L1X.h>

#define PIN_TOF_SDA 9
#define PIN_TOF_SCL 38
#define STEPS       4
#define MIN_MM      80    // a first reading closer than this = film on the lens or a wire over it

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

// Lists every I2C address that answers, e.g. " 0x29". found = how many answered.
String scanI2C(int &found, bool &has, uint8_t want) {
  String list;
  found = 0;
  has = false;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      list += " 0x" + String(a, HEX);
      found++;
      if (a == want) has = true;
    }
  }
  return found ? list : String(" nothing");
}

// ---------- this device ----------

VL53L1X tof;

bool runChecks() {
  Wire.begin(PIN_TOF_SDA, PIN_TOF_SCL, 400000);
  int found;
  bool has29;
  String list = scanI2C(found, has29, 0x29);
  if (!check("I2C: something answers", found > 0, "found:" + list,
             "wires 8 (SCL->D3/38) and 9 (SDA->D7/9), try swapping · wire 6 on the 3V3 pin · wires 7 and 12 on the - rail · pins soldered?"))
    return false;
  if (!check("VL53L1X at 0x29", has29, "found:" + list, "another chip answered: these wires go to a different sensor"))
    return false;

  tof.setBus(&Wire);
  tof.setTimeout(500);
  if (!check("sensor starts", tof.init(), "Long mode, 10 readings/s",
             "loose wire, push them in · library must be VL53L1X by Pololu (not SparkFun)"))
    return false;
  tof.setDistanceMode(VL53L1X::Long);
  tof.setMeasurementTimingBudget(50000);
  tof.startContinuous(100);

  // The first reading after start often says "valid" with 0 mm, so it doesn't count. A real reading is at least
  // MIN_MM: anything closer with nothing in front means the film is still on the lens or a wire is over it.
  uint16_t mm = 0;
  bool valid = false;
  const char *status = "no reading";
  for (uint32_t t = millis(); millis() - t < 3000 && !(valid && mm >= MIN_MM);) {
    if (tof.dataReady()) {
      tof.read(false);
      mm = tof.ranging_data.range_mm;
      valid = tof.ranging_data.range_status == VL53L1X::RangeValid && mm > 0;
      status = VL53L1X::rangeStatusToString(tof.ranging_data.range_status);
    }
  }
  if (!check("first good reading", valid && mm >= MIN_MM, String(mm) + " mm, " + status,
             "point it at a wall 0.3-2 m away · peel the film off the lens · keep wires off the lens"))
    return false;
  return true;
}

void setup() {
  startSerial();
  banner("Device test 04/09: VL53L1X distance sensor (node)", "6 VCC->3V3  7 GND->- rail  8 SCL->D3/38  9 SDA->D7/9  (12 board GND->- rail)", "USB");
  runUntilPass(runChecks);
  Serial.println("LIVE: point it at the ceiling (should be about the ceiling height), then move your hand toward it.");
  Serial.println("      Stuck under ~80 mm with nothing in front = film on the lens or a wire over it.\n");
}

void loop() {
  static uint16_t mm = 0, lo = 65535, hi = 0;
  static bool valid = false;
  static uint32_t lastPrint = 0;
  if (tof.dataReady()) {
    tof.read(false);
    mm = tof.ranging_data.range_mm;
    valid = tof.ranging_data.range_status == VL53L1X::RangeValid && mm > 0;
    if (valid) lo = min(lo, mm), hi = max(hi, mm);
  }
  if (millis() - lastPrint >= 500) {
    lastPrint = millis();
    const char *how = !valid ? (mm ? VL53L1X::rangeStatusToString(tof.ranging_data.range_status) : "waiting")
                    : mm < MIN_MM ? "ok, but very close" : "ok";
    Serial.printf("distance %5u mm  %-20s  (min %u  max %u)\n", mm, how, lo == 65535 ? 0 : lo, hi);
  }
}
