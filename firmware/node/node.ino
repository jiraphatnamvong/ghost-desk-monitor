// Ghost-Desk sensor node: FireBeetle 2 ESP32-S3 + OV3660, HLK-LD2410, VL53L1X, TD-7120MG servo.
//
// Senses, scores and acts; the gateway decides. Reads the radar and the ToF 10 times a second, runs its own
// presence AI on the last 5 s (presence_ai.h, E7) and puts the score in every batch, sends one
// node_batch_t a second to the gateway over ESP-NOW, turns the sign when told (CMD_SET_SIGN) and
// takes one photo when asked (CMD_SNAP), POSTing it to the gateway over the local Wi-Fi.
//
// FreeRTOS tasks (E1):
//   radarTask  high  parses LD2410 frames; zeros the frame when none arrives for STALE_MS
//   outTask    high  blocks on the OUT-pin ISR's semaphore (E2), then asks commTask to send at once
//   tofTask    mid   every 100 ms: one ToF reading (0 when none for STALE_MS) + the latest radar frame -> sampleQ
//   commTask   high  10 samples (or an OUT edge) -> one batch -> ESP-NOW, retry <= 3 (E4)
//   signTask   mid   signQ -> servo PWM, stops the pulses after SERVO_HOLD_MS (M7)
//   cameraTask low   snapQ -> JPEG -> HTTP POST to the gateway
//
// Upload: python firmware/flash.py node (board settings come from sketch.yaml), or in Arduino IDE pick board
// "DFRobot Firebeetle 2 ESP32-S3", Flash 16MB, PSRAM "OPI PSRAM", USB CDC On Boot "Enabled",
// Partition "16M Flash (2MB APP/12.5MB FATFS)". Libraries: MyLD2410, VL53L1X (Pololu).
//
// Serial Monitor (115200 baud, line ending New Line), type "help":
//   0 / 1 / 2        turn the sign to IN USE / AWAY / FREE
//   p <us>           send any pulse 500-2500 us, to find where a face sits square
//   set <face> <us>  save that pulse for a face (kept on the board across uploads)
//   faces            show the saved pulses · faces reset: back to config.h
//   soak             power check: 50 moves with the camera and Wi-Fi busy; no restart = pass
//   status           what started, Wi-Fi, gateway link
// Holding the board's button for 2 s also starts the soak, for a run on the adapter with no USB.

#include <WiFi.h>
#include <ArduinoOTA.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include <HTTPClient.h>
#include <Wire.h>
#include <Preferences.h>
#include <VL53L1X.h>
#include <MyLD2410.h>
#include "esp_camera.h"

#include "protocol.h"
#include "pins.h"
#include "config.h"
#include "presence_ai.h"
#if __has_include("secrets.h")
#include "secrets.h"
#else
#error "Copy secrets.h.example to secrets.h and fill in the hotspot name and password"
#endif
#if USE_AXP313A
#include <DFRobot_AXP313A.h>
#endif

// ---------- shared state ----------

struct RadarFrame {
  uint8_t move[GD_GATES];
  uint8_t still[GD_GATES];
};

struct Sample {
  uint32_t ms;
  RadarFrame radar;
  uint16_t tof_mm;
};

static MyLD2410 radar(Serial1);
static VL53L1X tof;

static RadarFrame g_radar = {};                 // latest radar frame, guarded by g_radarMutex
static SemaphoreHandle_t g_radarMutex;
static SemaphoreHandle_t g_outSem;              // given by the OUT-pin ISR
static QueueHandle_t g_sampleQ;                 // Sample, tofTask -> commTask
static QueueHandle_t g_signQ;                   // uint8_t face, ESP-NOW -> signTask
static QueueHandle_t g_snapQ;                   // uint32_t gateway IP, ESP-NOW -> cameraTask
static TaskHandle_t g_commTask;

static const uint8_t BROADCAST[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
static uint8_t g_gwMac[6];
static volatile bool g_haveGw = false;          // learned from the first command the gateway sends
static volatile bool g_gwPeerAdded = false;
static volatile bool g_lastSendOk = false;
static volatile bool g_flush = false;           // send the partial batch now (presence changed)
static volatile uint8_t g_face = FACE_FREE;
static volatile uint32_t g_outEdges = 0;
static volatile uint8_t g_aiScore = GD_AI_NONE;  // latest presence-model output, for "status"

static bool g_tofOk = false;
static bool g_camOk = false;
static bool g_radarOk = false;

static uint16_t g_faceUs[FACE_COUNT];            // pulse per face: config.h, or the values saved with "set"
static volatile bool g_soaking = false;          // the power check owns the servo while it runs
static Preferences g_prefs;

// ---------- ISR and ESP-NOW callbacks ----------

static void IRAM_ATTR onRadarOut() {
  g_outEdges = g_outEdges + 1;
  BaseType_t woken = pdFALSE;
  xSemaphoreGiveFromISR(g_outSem, &woken);
  portYIELD_FROM_ISR(woken);
}

// Runs in the Wi-Fi task: copy and hand off, no slow work here.
static void onRecv(const esp_now_recv_info_t *info, const uint8_t *data, int len) {
  if (len != sizeof(gw_cmd_t)) return;
  gw_cmd_t cmd;
  memcpy(&cmd, data, sizeof(cmd));
  if (cmd.ver != GD_PROTO_VER || cmd.node_id != NODE_ID) return;

  if (!g_haveGw) {
    memcpy(g_gwMac, info->src_addr, 6);
    g_haveGw = true;  // commTask adds the peer and switches from broadcast to unicast
  }
  if (cmd.cmd == CMD_SET_SIGN && cmd.face < FACE_COUNT) {
    uint8_t face = cmd.face;
    xQueueOverwrite(g_signQ, &face);
  } else if (cmd.cmd == CMD_SNAP) {
    uint32_t ip = cmd.gw_ip;
    xQueueOverwrite(g_snapQ, &ip);
  }
}

static void onSent(const esp_now_send_info_t *, esp_now_send_status_t status) {
  g_lastSendOk = (status == ESP_NOW_SEND_SUCCESS);
  xTaskNotifyGive(g_commTask);
}

// ---------- tasks ----------

// The LD2410 forgets engineering mode whenever it loses power, and on a cold start from the adapter it boots
// together with the node, so the first request can arrive before it listens. In basic mode it reports only
// gate 0 (a constant "move 100" here), which keeps every desk IN_USE. So check every few seconds and turn
// engineering mode back on whenever it is off.
#define RADAR_MODE_CHECK_MS 3000
// A sensor that stops answering (loose wire, crash) must not freeze its last value: a frozen "seated" reading
// keeps a desk IN_USE forever. After STALE_MS with no new reading, send "nothing": a zero radar frame, 0 mm ToF.
// The model treats both as "no person" (checked 7 Dec: dead radar -> 0.3 %, ToF all missing -> 1.9 % on an empty desk).
#define STALE_MS 1000
// A VL53L1X that lost power forgets its set-up and never sends again (found 7 Dec: wire 6 out and back, 0 readings
// until a reboot). After TOF_RETRY_MS with no reading, tofTask runs the set-up again, then every TOF_RETRY_MS.
#define TOF_RETRY_MS 5000
static bool initTof();

static void radarTask(void *) {
  uint32_t lastModeCheck = millis();
  uint32_t lastFrame = millis();
  bool zeroed = false;
  uint32_t fixes = 0;
  for (;;) {
    if (g_radarOk && millis() - lastModeCheck >= RADAR_MODE_CHECK_MS) {
      lastModeCheck = millis();
      if (!radar.inEnhancedMode()) {
        bool ok = radar.enhancedMode();
        fixes++;
        Serial.printf("[radar] engineering mode was off: turning it on %s (%lu times so far)\n", ok ? "ok" : "FAILED", fixes);
      }
    }
    if (radar.check() == MyLD2410::DATA) {
      RadarFrame f = {};
      const MyLD2410::ValuesArray &mv = radar.getMovingSignals();
      const MyLD2410::ValuesArray &sv = radar.getStationarySignals();
      for (uint8_t g = 0; g < GD_GATES; g++) {  // N is the highest gate index the radar reports
        f.move[g] = (g <= mv.N) ? mv.values[g] : 0;
        f.still[g] = (g <= sv.N) ? sv.values[g] : 0;
      }
      xSemaphoreTake(g_radarMutex, portMAX_DELAY);
      g_radar = f;
      xSemaphoreGive(g_radarMutex);
      lastFrame = millis();
      zeroed = false;
    } else if (!zeroed && millis() - lastFrame > STALE_MS) {
      xSemaphoreTake(g_radarMutex, portMAX_DELAY);
      g_radar = RadarFrame{};
      xSemaphoreGive(g_radarMutex);
      zeroed = true;
      Serial.println("[radar] no frame for 1 s: sending zeros until it answers again");
    }
    vTaskDelay(pdMS_TO_TICKS(5));
  }
}

// E2: the radar's OUT pin flips when presence starts or ends. The ISR gives g_outSem; this task sleeps on it
// (no polling, no timeout) and asks commTask to send the partial batch now instead of waiting for 10 samples.
static void outTask(void *) {
  for (;;) {
    if (xSemaphoreTake(g_outSem, portMAX_DELAY) == pdTRUE) g_flush = true;
  }
}

static void tofTask(void *) {
  uint16_t lastMm = 0;
  uint32_t lastNew = millis(), lastTry = millis();
  TickType_t wake = xTaskGetTickCount();
  for (;;) {
    vTaskDelayUntil(&wake, pdMS_TO_TICKS(100));
    if (g_tofOk && tof.dataReady()) {
      tof.read(false);
      lastMm = (tof.ranging_data.range_status == VL53L1X::RangeValid) ? tof.ranging_data.range_mm : 0;
      lastNew = millis();
    } else if (millis() - lastNew > STALE_MS) {
      lastMm = 0;  // no new reading for 1 s: say "no reading", don't repeat the old one
      if (millis() - lastNew > TOF_RETRY_MS && millis() - lastTry > TOF_RETRY_MS) {
        lastTry = millis();
        g_tofOk = initTof();  // takes up to the 500 ms I2C timeout; the samples of that moment are skipped
        Serial.printf("[tof] no reading for %lu s: set-up again %s\n", (millis() - lastNew) / 1000,
                      g_tofOk ? "ok" : "failed (will retry)");
      }
    }
    Sample s;
    s.ms = millis();
    s.tof_mm = lastMm;
    xSemaphoreTake(g_radarMutex, portMAX_DELAY);
    s.radar = g_radar;
    xSemaphoreGive(g_radarMutex);
    xQueueSend(g_sampleQ, &s, 0);  // if commTask falls behind, drop the sample rather than block
  }
}

static bool sendBatch(const node_batch_t &b, uint32_t &retries) {
  const uint8_t *dest = g_gwPeerAdded ? g_gwMac : BROADCAST;
  for (int attempt = 0; attempt <= SEND_RETRIES; attempt++) {
    if (attempt > 0) retries++;
    ulTaskNotifyTake(pdTRUE, 0);  // clear a stale notification
    if (esp_now_send(dest, (const uint8_t *)&b, sizeof(b)) != ESP_OK) {
      vTaskDelay(pdMS_TO_TICKS(20));
      continue;
    }
    if (ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(100)) && g_lastSendOk) return true;
  }
  return false;
}

static void commTask(void *) {
  node_batch_t batch = {};
  uint16_t seq = 0;
  uint32_t sent = 0, lost = 0, retries = 0, lastStats = 0;
  static PmSample window[PM_WINDOW];  // last 5 s for the presence model; only this task touches it
  uint16_t winHead = 0, winCount = 0;

  for (;;) {
    // Gateway known: add it as a unicast peer so frames get a hardware ACK.
    if (g_haveGw && !g_gwPeerAdded) {
      esp_now_peer_info_t peer = {};
      memcpy(peer.peer_addr, g_gwMac, 6);
      peer.channel = 0;  // current channel (the hotspot's)
      peer.ifidx = WIFI_IF_STA;
      if (esp_now_add_peer(&peer) == ESP_OK || esp_now_is_peer_exist(g_gwMac)) {
        g_gwPeerAdded = true;
        digitalWrite(PIN_LED, HIGH);
        Serial.printf("[comm] gateway %02X:%02X:%02X:%02X:%02X:%02X, now unicast\n", g_gwMac[0], g_gwMac[1],
                      g_gwMac[2], g_gwMac[3], g_gwMac[4], g_gwMac[5]);
      }
    }

    Sample s;
    if (xQueueReceive(g_sampleQ, &s, pdMS_TO_TICKS(50)) == pdTRUE) {
      if (batch.n == 0) batch.uptime_ms = s.ms;
      memcpy(batch.s[batch.n].move_e, s.radar.move, GD_GATES);
      memcpy(batch.s[batch.n].still_e, s.radar.still, GD_GATES);
      batch.s[batch.n].tof_mm = s.tof_mm;
      batch.n++;

      PmSample &w = window[winHead];
      memcpy(w.move, s.radar.move, GD_GATES);
      memcpy(w.still, s.radar.still, GD_GATES);
      w.tof = s.tof_mm;
      winHead = (winHead + 1) % PM_WINDOW;
      if (winCount < PM_WINDOW) winCount++;
    }

    if (batch.n == GD_BATCH || (g_flush && batch.n > 0)) {
      g_flush = false;
      batch.ver = GD_PROTO_VER;
      batch.node_id = NODE_ID;
      batch.seq = seq++;
      batch.sign_face = g_face;
      batch.ai_score = pmScore(window, winCount);  // a few hundred multiply-adds: well under 1 ms
      g_aiScore = batch.ai_score;
      if (sendBatch(batch, retries)) sent++;
      else lost++;
      batch = node_batch_t{};
    }

    if (millis() - lastStats > 10000) {
      lastStats = millis();
      Serial.printf("[comm] seq=%u sent=%lu lost=%lu retries=%lu out_edges=%lu wifi=%s ch=%d\n", seq, sent, lost,
                    retries, g_outEdges, WiFi.isConnected() ? "up" : "DOWN", WiFi.channel());
    }
  }
}

static void pulseUs(uint16_t us) {
  ledcWrite(PIN_SERVO, (uint32_t)us * ((1 << 14) - 1) / 20000);  // 14-bit duty at 50 Hz (20 ms)
  vTaskDelay(pdMS_TO_TICKS(SERVO_HOLD_MS));
  ledcWrite(PIN_SERVO, 0);  // no pulses: the servo stops driving and stops humming
}

static void moveSign(uint8_t face) {
  pulseUs(g_faceUs[face]);
  g_face = face;
}

static void signTask(void *) {
  moveSign(FACE_FREE);  // known position after boot
  for (;;) {
    uint8_t face;
    if (xQueueReceive(g_signQ, &face, portMAX_DELAY) == pdTRUE && !g_soaking && face != g_face) {
      Serial.printf("[sign] face %u\n", face);
      moveSign(face);
    }
  }
}

static void cameraTask(void *) {
  for (;;) {
    uint32_t ip;
    if (xQueueReceive(g_snapQ, &ip, portMAX_DELAY) != pdTRUE) continue;
    if (!g_camOk || !WiFi.isConnected()) {
      Serial.println("[cam] SNAP ignored: camera or Wi-Fi down");
      continue;
    }
    camera_fb_t *fb = esp_camera_fb_get();  // GRAB_LATEST: a fresh frame, not one from minutes ago
    if (!fb) {
      Serial.println("[cam] capture failed");
      continue;
    }
    String url = "http://" + IPAddress(ip).toString() + ":" + String(GD_PHOTO_PORT) + "/photo?node=" + String(NODE_ID);
    HTTPClient http;
    http.setTimeout(5000);
    http.begin(url);
    http.addHeader("Content-Type", "image/jpeg");
    int code = http.POST(fb->buf, fb->len);
    Serial.printf("[cam] %u bytes -> %s : HTTP %d\n", fb->len, url.c_str(), code);
    http.end();
    esp_camera_fb_return(fb);  // the photo is not kept on the node
  }
}

// ---------- setup ----------

static bool initCamera() {
#if USE_AXP313A
  DFRobot_AXP313A axp;
  Wire.begin(1, 2);
  for (int i = 0; i < 10 && axp.begin() != 0; i++) delay(200);
  axp.enableCameraPower(axp.eOV2640);
  Wire.end();
#endif
  camera_config_t c = {};
  // LEDC timer 3 / channel 7 for the camera clock: the Arduino LEDC driver (used by the servo) does not
  // know about the camera's timer and hands out timer 0 first, which would kill XCLK.
  c.ledc_timer = LEDC_TIMER_3;
  c.ledc_channel = LEDC_CHANNEL_7;
  c.pin_d0 = 39;
  c.pin_d1 = 40;
  c.pin_d2 = 41;
  c.pin_d3 = 4;
  c.pin_d4 = 7;
  c.pin_d5 = 8;
  c.pin_d6 = 46;
  c.pin_d7 = 48;
  c.pin_xclk = 45;
  c.pin_pclk = 5;
  c.pin_vsync = 6;
  c.pin_href = 42;
  c.pin_sccb_sda = 1;
  c.pin_sccb_scl = 2;
  c.sccb_i2c_port = 1;
  c.pin_pwdn = -1;
  c.pin_reset = -1;
  c.xclk_freq_hz = 20000000;
  c.pixel_format = PIXFORMAT_JPEG;
  c.frame_size = CAM_FRAME;
  c.jpeg_quality = CAM_QUALITY;
  c.fb_count = 2;
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  esp_err_t err = esp_camera_init(&c);
  if (err != ESP_OK) {
    Serial.printf("[cam] init failed 0x%x (V1.0 board? set USE_AXP313A 1 in config.h)\n", err);
    return false;
  }
  return true;
}

static bool initTof() {
  Wire.begin(PIN_TOF_SDA, PIN_TOF_SCL, 400000);
  tof.setBus(&Wire);
  tof.setTimeout(500);
  if (!tof.init()) {
    Serial.println("[tof] VL53L1X not found: check SDA=9, SCL=38, VCC=3V3");
    return false;
  }
  tof.setDistanceMode(VL53L1X::Long);
  tof.setMeasurementTimingBudget(50000);
  tof.startContinuous(100);
  return true;
}

static bool initRadar() {
  Serial1.setRxBufferSize(1024);
  Serial1.begin(256000, SERIAL_8N1, PIN_LD_RX, PIN_LD_TX);
  if (!radar.begin()) {
    Serial.println("[radar] LD2410 not answering: check TX->17, RX->18, VCC=5V");
    return false;
  }
  // Engineering mode: energy per gate, the input the presence rule needs. A few tries, because on a cold start
  // the radar may still be booting; radarTask keeps checking after this.
  bool eng = false;
  for (int i = 0; i < 5 && !eng; i++) {
    eng = radar.enhancedMode();
    if (!eng) delay(500);
  }
  if (!eng) Serial.println("[radar] engineering mode not on yet: radarTask keeps trying (MyLD2410 by Iavor Veltchev?)");
  pinMode(PIN_LD_OUT, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_LD_OUT), onRadarOut, CHANGE);
  return true;
}

static void initRadio() {
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);  // modem sleep drops ESP-NOW frames
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.printf("[wifi] joining %s", WIFI_SSID);
  for (int i = 0; i < 30 && !WiFi.isConnected(); i++) {
    delay(500);
    Serial.print('.');
  }
  Serial.println(WiFi.isConnected() ? " ok" : " FAILED (ESP-NOW stays on channel 1 until it joins)");
  if (WiFi.isConnected()) Serial.printf("[wifi] ip=%s channel=%d\n", WiFi.localIP().toString().c_str(), WiFi.channel());
  Serial.printf("[wifi] node MAC %s\n", WiFi.macAddress().c_str());

  if (esp_now_init() != ESP_OK) {
    Serial.println("[espnow] init failed, restarting");
    delay(1000);
    ESP.restart();
  }
  esp_now_register_recv_cb(onRecv);
  esp_now_register_send_cb(onSent);
  esp_now_peer_info_t peer = {};
  memcpy(peer.peer_addr, BROADCAST, 6);
  peer.channel = 0;
  peer.ifidx = WIFI_IF_STA;
  esp_now_add_peer(&peer);
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  esp_reset_reason_t why = esp_reset_reason();
  Serial.printf("\n[boot] Ghost-Desk node %d, reset reason %d%s\n", NODE_ID, why,
                why == ESP_RST_BROWNOUT ? " = BROWNOUT (power dipped: check the servo supply and the 1000 uF cap)" : "");
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, LOW);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  if (why == ESP_RST_BROWNOUT) {  // readable without a computer: 5 s of fast blinking = the power dipped
    for (int i = 0; i < 50; i++) digitalWrite(PIN_LED, i % 2), delay(100);
  }

  // Sign positions: config.h, unless better ones were saved with "set <face> <us>".
  g_prefs.begin("sign", false);
  for (uint8_t f = 0; f < FACE_COUNT; f++) g_faceUs[f] = g_prefs.getUShort(String(f).c_str(), FACE_US[f]);

  g_radarMutex = xSemaphoreCreateMutex();
  g_outSem = xSemaphoreCreateBinary();
  g_sampleQ = xQueueCreate(20, sizeof(Sample));
  g_signQ = xQueueCreate(1, sizeof(uint8_t));
  g_snapQ = xQueueCreate(1, sizeof(uint32_t));

  // Servo first, so the Arduino LEDC driver takes timer 0 before anything else.
  ledcAttachChannel(PIN_SERVO, 50, 14, 4);
  ledcWrite(PIN_SERVO, 0);

  g_camOk = initCamera();
  g_tofOk = initTof();
  g_radarOk = initRadar();
  initRadio();
  Serial.printf("[boot] camera=%s tof=%s radar=%s\n", g_camOk ? "ok" : "FAIL", g_tofOk ? "ok" : "FAIL",
                g_radarOk ? "ok" : "FAIL");
  Serial.printf("[boot] sign pulses %u / %u / %u us. Type help for commands.\n", g_faceUs[0], g_faceUs[1], g_faceUs[2]);
  char host[24];
  snprintf(host, sizeof(host), "ghost-desk-d%02d", NODE_ID);
  otaBegin(host);

  xTaskCreatePinnedToCore(commTask, "comm", 6144, nullptr, 4, &g_commTask, 1);
  xTaskCreatePinnedToCore(radarTask, "radar", 4096, nullptr, 4, nullptr, 1);
  xTaskCreatePinnedToCore(outTask, "out", 2048, nullptr, 4, nullptr, 1);
  xTaskCreatePinnedToCore(tofTask, "tof", 4096, nullptr, 3, nullptr, 1);
  xTaskCreatePinnedToCore(signTask, "sign", 3072, nullptr, 3, nullptr, 1);
  xTaskCreatePinnedToCore(cameraTask, "camera", 8192, nullptr, 1, nullptr, 0);
}

// ---------- updates over Wi-Fi (E6) ----------
// On only when secrets.h defines OTA_PASSWORD. Then Arduino IDE -> Tools -> Port lists this board as a network
// port; pick it, upload as usual and type the password. No USB cable, so a node closed in its enclosure still updates.
static bool g_ota = false;

static void otaBegin(const char *host) {
#ifdef OTA_PASSWORD
  ArduinoOTA.setHostname(host);
  ArduinoOTA.setPassword(OTA_PASSWORD);
  ArduinoOTA.onStart([]() { Serial.println("[ota] update starting: don't unplug"); });
  ArduinoOTA.onEnd([]() { Serial.println("[ota] update done, restarting"); });
  ArduinoOTA.onError([](ota_error_t e) { Serial.printf("[ota] update failed, error %u (wrong password?)\n", e); });
  ArduinoOTA.begin();
  g_ota = true;
  Serial.printf("[ota] ready: Arduino IDE -> Tools -> Port -> %s (network port)\n", host);
#else
  Serial.printf("[ota] off (%s): add #define OTA_PASSWORD \"...\" to secrets.h to update over Wi-Fi\n", host);
#endif
}

// ---------- Serial Monitor commands and the power check ----------

static void printFaces() {
  Serial.printf("[sign] IN USE %u us · AWAY %u us · FREE %u us\n", g_faceUs[0], g_faceUs[1], g_faceUs[2]);
}

// The worst case for the 5 V supply: the servo moving while the camera grabs frames and Wi-Fi is up.
// A brownout restarts the board, so finishing at all is the pass; the next boot also reports it.
static void soak() {
  if (g_soaking) return;
  g_soaking = true;
  uint8_t before = g_face;
  const uint8_t order[] = {FACE_IN_USE, FACE_AWAY, FACE_FREE, FACE_AWAY};
  uint32_t frames = 0, failed = 0;
  Serial.printf("[soak] 50 moves with the camera and Wi-Fi busy (Wi-Fi %s). Don't touch the sign.\n",
                WiFi.isConnected() ? "up" : "DOWN");
  for (int m = 0; m < 50; m++) {
    ledcWrite(PIN_SERVO, (uint32_t)g_faceUs[order[m % 4]] * ((1 << 14) - 1) / 20000);
    uint32_t t0 = millis();
    while (millis() - t0 < SERVO_HOLD_MS) {  // grab frames while the servo is moving: the worst moment
      camera_fb_t *fb = g_camOk ? esp_camera_fb_get() : nullptr;
      if (fb) {
        frames++;
        esp_camera_fb_return(fb);
      } else {
        failed++;
        delay(30);
      }
    }
    ledcWrite(PIN_SERVO, 0);
    digitalWrite(PIN_LED, m % 2);
    if ((m + 1) % 10 == 0) Serial.printf("[soak] %d/50 moves, %lu photos\n", m + 1, frames);
  }
  moveSign(before);
  digitalWrite(PIN_LED, g_gwPeerAdded ? HIGH : LOW);
  Serial.printf("[soak] PASS: 50/50 moves, %lu photos, %lu missed frames, no restart%s\n", frames, failed,
                g_camOk ? "" : " (camera was off, so this was not the worst case)");
  g_soaking = false;
}

static void command(String line) {
  line.trim();
  if (line.length() == 1 && line[0] >= '0' && line[0] <= '2') {
    uint8_t face = line[0] - '0';
    xQueueOverwrite(g_signQ, &face);
  } else if (line.startsWith("p ")) {
    uint16_t us = constrain(line.substring(2).toInt(), 500, 2500);
    Serial.printf("[sign] pulse %u us (about %.0f deg)\n", us, (us - 500) * 270.0 / 2000);
    pulseUs(us);
  } else if (line.startsWith("set ")) {
    int sp = line.indexOf(' ', 4);
    int face = line.substring(4, sp).toInt();
    int us = sp > 0 ? line.substring(sp + 1).toInt() : 0;
    if (sp < 0 || face < 0 || face >= FACE_COUNT || us < 500 || us > 2500) {
      Serial.println("[sign] use: set <face 0-2> <us 500-2500>, e.g. set 1 1400");
      return;
    }
    g_faceUs[face] = us;
    g_prefs.putUShort(String(face).c_str(), us);
    Serial.printf("[sign] saved face %d = %d us\n", face, us);
    printFaces();
    if (face == g_face) moveSign(face);
  } else if (line == "faces") {
    printFaces();
  } else if (line == "faces reset") {
    g_prefs.clear();
    for (uint8_t f = 0; f < FACE_COUNT; f++) g_faceUs[f] = FACE_US[f];
    Serial.println("[sign] back to the config.h values");
    printFaces();
  } else if (line == "soak") {
    soak();
  } else if (line == "status") {
    Serial.printf("[status] node %d · camera=%s tof=%s radar=%s (%s mode) · wifi %s ch %d · gateway %s · face %u\n", NODE_ID,
                  g_camOk ? "ok" : "FAIL", g_tofOk ? "ok" : "FAIL", g_radarOk ? "ok" : "FAIL",
                  radar.inEnhancedMode() ? "engineering" : "BASIC",
                  WiFi.isConnected() ? "up" : "DOWN", WiFi.channel(), g_gwPeerAdded ? "linked" : "not yet", g_face);
    if (!HAVE_PRESENCE_MODEL) Serial.println("[status] presence AI: no model yet (ml/train.py writes presence_model.h)");
    else if (g_aiScore == GD_AI_NONE) Serial.println("[status] presence AI: waiting for 5 s of samples");
    else Serial.printf("[status] presence AI: %u%% sure someone is seated\n", g_aiScore);
  } else if (line.length()) {
    Serial.println("commands: 0 | 1 | 2 | p <us> | set <face> <us> | faces | faces reset | soak | status");
  }
}

// ---- Wi-Fi loss without losing the desks ----
// ESP-NOW works only while the gateway and the nodes share one radio channel (the hotspot's). The core's
// auto-reconnect scans every channel when the hotspot goes away, so in the 7 Dec Wi-Fi test the gateway stopped
// hearing D01 within 12 s and the desk went OFFLINE. Instead, once joined: hold the last channel, and every
// WIFI_RETRY_MS try to rejoin for at most WIFI_TRY_MS (well under the gateway's 10 s OFFLINE_AFTER_MS), then return.
#define WIFI_RETRY_MS 15000
#define WIFI_TRY_MS 3000
static void wifiGuard() {
  static uint8_t ch = 0;  // the channel ESP-NOW is on; 0 until the first join
  static uint32_t lostAt = 0, tryAt = 0;
  static bool lost = false, trying = false;
  uint32_t now = millis();
  if (WiFi.isConnected()) {
    if (!ch) WiFi.setAutoReconnect(false);  // from now on this function rejoins, not the core
    ch = WiFi.channel();
    if (lost) Serial.printf("[wifi] back after %lu s, channel %u\n", (unsigned long)((now - lostAt) / 1000), ch);
    lost = trying = false;
    return;
  }
  if (!ch) return;  // not joined since boot: the core keeps trying, as before
  if (!lost) {
    lost = true;
    lostAt = tryAt = now;
    WiFi.disconnect();  // stop a reconnect the core may have started
    Serial.printf("[wifi] lost: ESP-NOW stays on channel %u, rejoin tried every %d s\n", ch, WIFI_RETRY_MS / 1000);
  }
  if (trying && now - tryAt > WIFI_TRY_MS) {
    trying = false;
    WiFi.disconnect();  // give up this try; the radio goes back to the channel below
  }
  if (trying) return;
  if (WiFi.channel() != ch) esp_wifi_set_channel(ch, WIFI_SECOND_CHAN_NONE);
  if (now - tryAt > WIFI_RETRY_MS) {
    tryAt = now;
    trying = true;
    WiFi.begin(WIFI_SSID, WIFI_PASS, ch);  // looks on the old channel first, then the others
  }
}

void loop() {
  static String line;
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (line.length()) command(line);
      line = "";
    } else if (line.length() < 40) {
      line += c;
    }
  }
  // Hold the board's button for 2 s: the soak, for a run on the adapter alone (no USB, so no Serial Monitor).
  static uint32_t pressedAt = 0;
  if (digitalRead(PIN_BUTTON) == LOW) {
    if (!pressedAt) pressedAt = millis();
    if (millis() - pressedAt > 2000) {
      pressedAt = 0;
      soak();
    }
  } else {
    pressedAt = 0;
  }
  wifiGuard();
  if (g_ota) ArduinoOTA.handle();
  delay(20);
}
