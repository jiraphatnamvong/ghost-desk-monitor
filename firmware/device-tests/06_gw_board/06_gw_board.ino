// Device test 06 / 09: the Waveshare ESP32-S3 board itself (gateway). Guide: firmware/device-tests/README.md
// Wires: none, only the USB-C cable. The board has one USB-C port; it shows up as two COM ports (the ESP32-S3's
//        own USB and a CH343 USB-serial chip). This test prints on the ESP32-S3's own one.
// Pass: all 5 checks PASS, then the RGB LED cycles red, green, blue and the BOOT button prints.
#include <WiFi.h>
#include "esp_flash.h"

#define PIN_RGB  38  // on-board WS2812B RGB LED (net RGB_CTRL on Waveshare's schematic)
#define PIN_BOOT 0   // BOOT button
#define STEPS    5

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
  if (!check("chip", chip == "ESP32-S3", chip, "Tools > Board must be ESP32S3 Dev Module")) return false;

  uint32_t flash = 0;  // read from the chip itself, not from the IDE setting
  esp_flash_get_physical_size(NULL, &flash);
  if (!check("flash 8 MB", flash >= 8 * 1024 * 1024, String(flash / (1024 * 1024)) + " MB",
             "this board has less flash than the N8R8: is it the right board?"))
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
  banner("Device test 06/09: Waveshare ESP32-S3 board (gateway)", "none, USB-C cable only", "USB");
  pinMode(PIN_BOOT, INPUT_PULLUP);
  runUntilPass(runChecks);
  Serial.printf("MAC address: %s  <- write this down for later\n", WiFi.macAddress().c_str());
  Serial.println("LIVE: the RGB LED cycles red, green, blue. Press BOOT: it prints here.");
}

void loop() {
  static int lastButton = -1;
  int phase = (millis() / 1000) % 3;
  rgbLedWrite(PIN_RGB, phase == 0 ? 20 : 0, phase == 1 ? 20 : 0, phase == 2 ? 20 : 0);
  int b = digitalRead(PIN_BOOT);
  if (b != lastButton) {
    if (lastButton != -1) Serial.printf("BOOT button %s\n", b == LOW ? "pressed" : "released");
    lastButton = b;
  }
  delay(20);
}
