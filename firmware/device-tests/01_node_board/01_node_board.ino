// Device test 01 / 09: the FireBeetle 2 board itself (node). Guide: firmware/device-tests/README.md
// Wires: none, only the USB-C cable.
// Pass: all 5 checks PASS, then the LED blinks and the button prints.
#include <WiFi.h>
#include "esp_flash.h"

#define PIN_LED    21
#define PIN_BUTTON 47
#define STEPS      5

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

bool psramWorks() {
  const size_t n = 1024 * 1024;  // write 1 MB and read it back
  uint32_t *buf = (uint32_t *)ps_malloc(n);
  if (!buf) return false;
  for (size_t i = 0; i < n / 4; i++) buf[i] = i * 2654435761u;
  bool ok = true;
  for (size_t i = 0; i < n / 4 && ok; i++) ok = buf[i] == i * 2654435761u;
  free(buf);
  return ok;
}

bool runChecks() {
  String chip = ESP.getChipModel();
  if (!check("chip", chip == "ESP32-S3", chip, "Tools > Board must be DFRobot Firebeetle 2 ESP32-S3")) return false;

  uint32_t flash = 0;  // read from the chip itself, not from the IDE setting
  esp_flash_get_physical_size(NULL, &flash);
  if (!check("flash 16 MB", flash >= 16 * 1024 * 1024, String(flash / (1024 * 1024)) + " MB",
             "this board has less flash than a FireBeetle 2 N16R8: is it the right board?"))
    return false;

  uint32_t psram = ESP.getPsramSize() / (1024 * 1024);
  if (!check("PSRAM 8 MB", psram >= 8, String(psram) + " MB",
             "Tools > PSRAM must be OPI PSRAM, then upload again"))
    return false;

  if (!check("PSRAM read/write", psramWorks(), "1 MB written and read back", "PSRAM is faulty: try another board"))
    return false;

  WiFi.mode(WIFI_STA);
  int n = WiFi.scanNetworks();
  String best = n > 0 ? WiFi.SSID(0) + " " + WiFi.RSSI(0) + " dBm" : String("none");
  WiFi.scanDelete();
  if (!check("Wi-Fi radio", n > 0, String(n) + " networks, strongest: " + best,
             "turn on the phone hotspot (2.4 GHz) next to the board"))
    return false;
  return true;
}

void setup() {
  startSerial();
  banner("Device test 01/09: FireBeetle 2 board (node)", "none, USB only", "USB");
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  runUntilPass(runChecks);
  Serial.printf("MAC address: %s  <- write this down for later\n", WiFi.macAddress().c_str());
  Serial.println("LIVE: the LED blinks once a second. Press the board's button: it prints here.");
}

void loop() {
  static int lastButton = -1;
  digitalWrite(PIN_LED, (millis() / 500) % 2);
  int b = digitalRead(PIN_BUTTON);
  if (b != lastButton) {
    if (lastButton != -1) Serial.printf("button %s\n", b == LOW ? "pressed" : "released");
    lastButton = b;
  }
  delay(20);
}
