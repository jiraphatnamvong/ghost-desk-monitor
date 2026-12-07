// Device test 02 / 09: the camera (OV2640 or OV3660) on the FireBeetle 2 (node). Guide: firmware/device-tests/README.md
// Wires: none. The camera's ribbon cable sits in the board's connector with the latch closed.
// Pass: all 4 checks PASS, then a photo every 2 s, smaller when you cover the lens.
// To SEE the picture use File > Examples > ESP32 > Camera > CameraWebServer (see the README).
#include "esp_camera.h"

#define STEPS 4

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

bool camStarted = false;

esp_err_t startCamera(int xclkHz) {
  camera_config_t c = {};
  c.ledc_timer = LEDC_TIMER_3;  // same as the node firmware: the servo keeps timer 0
  c.ledc_channel = LEDC_CHANNEL_7;
  c.pin_d0 = 39; c.pin_d1 = 40; c.pin_d2 = 41; c.pin_d3 = 4;
  c.pin_d4 = 7;  c.pin_d5 = 8;  c.pin_d6 = 46; c.pin_d7 = 48;
  c.pin_xclk = 45; c.pin_pclk = 5; c.pin_vsync = 6; c.pin_href = 42;
  c.pin_sccb_sda = 1; c.pin_sccb_scl = 2; c.sccb_i2c_port = 1;
  c.pin_pwdn = -1; c.pin_reset = -1;
  c.xclk_freq_hz = xclkHz;
  c.pixel_format = PIXFORMAT_JPEG;
  c.frame_size = FRAMESIZE_VGA;
  c.jpeg_quality = 12;
  c.fb_count = 1;
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  return esp_camera_init(&c);
}

// Takes one photo. Returns its size if it's a real JPEG (starts FF D8), else 0.
size_t takePhoto() {
  camera_fb_t *fb = esp_camera_fb_get();
  size_t len = (fb && fb->len > 2 && fb->buf[0] == 0xFF && fb->buf[1] == 0xD8) ? fb->len : 0;
  if (fb) esp_camera_fb_return(fb);
  return len;
}

bool runChecks() {
  if (camStarted) esp_camera_deinit();  // clean start on every retry
  camStarted = false;

  uint32_t psram = ESP.getPsramSize() / (1024 * 1024);
  if (!check("PSRAM for photos", psram >= 8, String(psram) + " MB",
             "Tools > PSRAM must be OPI PSRAM, then upload again"))
    return false;

  // Normal camera clock first, then a slower one. Working only at the slow one = weak ribbon contact.
  esp_err_t err = startCamera(20000000);
  bool slow = false;
  if (err != ESP_OK) {
    esp_camera_deinit();
    delay(200);
    err = startCamera(10000000);
    slow = err == ESP_OK;
  }
  camStarted = err == ESP_OK;
  String detail = camStarted ? (slow ? "only at 10 MHz: reseat the ribbon" : "20 MHz")
                             : "error 0x" + String(err, HEX);
  const char *hint = err == ESP_ERR_NOT_FOUND
                         ? "nothing answered: ribbon not in or latch open. Old V1.0 board? set USE_AXP313A 1 in node/config.h"
                     : err == ESP_ERR_NOT_SUPPORTED
                         ? "a garbled answer: ribbon half in or crooked. Also: nothing wired to pins 1 2 4-8 39-42 45 46 48"
                         : "unplug USB, reseat the ribbon (open latch, push in straight, close latch)";
  if (!check("camera starts", camStarted, detail, hint)) return false;

  sensor_t *s = esp_camera_sensor_get();
  uint16_t pid = s ? s->id.PID : 0;
  // The FireBeetle 2 ships with either camera; the node firmware sets neither one up specially, so both work.
  const char *model = pid == OV2640_PID ? "OV2640" : pid == OV3660_PID ? "OV3660" : "unknown";
  if (!check("camera is OV2640 or OV3660", pid == OV2640_PID || pid == OV3660_PID,
             String(model) + " (PID 0x" + String(pid, HEX) + ")",
             "a different camera module: tell the team, the code expects an OV2640 or OV3660"))
    return false;

  size_t len = takePhoto();
  if (!check("takes a photo", len > 0, String(len) + " byte JPEG",
             "the camera starts but sends no picture: reseat the ribbon"))
    return false;
  return true;
}

void setup() {
  startSerial();
  banner("Device test 02/09: OV2640 / OV3660 camera (node)", "none, camera ribbon in its connector", "USB");
  runUntilPass(runChecks);
  Serial.println("LIVE: one photo every 2 s. Cover the lens with your finger: the size drops a lot.");
}

void loop() {
  static int n = 0;
  size_t len = takePhoto();
  n++;
  if (len) Serial.printf("photo %3d  %6u bytes  ok\n", n, len);
  else Serial.printf("photo %3d  FAILED (no picture): reseat the ribbon\n", n);
  delay(2000);
}
