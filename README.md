# Ghost-Desk Monitor

Group TomyumSea · Department of Computer Engineering, Faculty of Engineering, Chulalongkorn University ·
Embedded System (CEDT) Final Project 2026: Smart Devices.

In exam weeks, library desks are held by a bag while the owner is away for hours. Ghost-Desk Monitor puts a sensor
node on each desk that knows whether someone is **really sitting there**: an mmWave radar sees a still person breathing,
a time-of-flight sensor measures the distance to the chair, and a small neural network on the ESP32-S3 scores presence
every second. A gateway runs the desk rule (FREE → IN USE → AWAY → released), turns a 3-face sign on the desk with a
servo, asks the Claude API about one photo only when it must decide whether only belongings are left, warns on
Discord at minute 20 and releases the desk at minute 30. Everything goes to Supabase and a live dashboard.

- Live dashboard: <https://ghost-desk-monitor.vercel.app>
- Video (4:57): <https://youtu.be/IU2kcUBNM3A>
- The report and slides are submitted separately.

## System

```
desk node (ESP32-S3)  --ESP-NOW, 211-byte batch/s-->  gateway (ESP32-S3)  --HTTPS-->  Supabase  -->  dashboard
 LD2410 radar, VL53L1X ToF,                            desk state machine,              5 tables,       room map,
 OV3660 camera, servo sign,                            SCD41, BH1750, mic,              row-level       staff view
 FreeRTOS + presence AI                                Claude API, Discord              security
```

| Board | Part | Pins |
|---|---|---|
| Node: FireBeetle 2 ESP32-S3 (OV3660 camera on board) | LD2410 radar (UART 256000) | RX 17, TX 18, OUT 16 (interrupt) |
| | VL53L1X ToF (I²C 400 kHz) | SDA 9, SCL 38 |
| | Servo TD-7120MG (50 Hz PWM) | 12 |
| Gateway: Waveshare ESP32-S3-DEV-KIT-N8R8 | SCD41 CO₂, BH1750 light (I²C) | SDA 8, SCL 9 |
| | MAX4466 microphone (ADC1) | 4 |

Wiring maps: [node](docs/wiring/png/node-map.png) · [gateway](docs/wiring/png/gateway-map.png).

## Folders

| Folder | What's inside |
|---|---|
| [`firmware/node`](firmware/node) | Desk node: 6 FreeRTOS tasks (comm, radar, out, tof, sign, camera), the radar OUT-pin interrupt, ESP-NOW with ACK and 3 retries, a Wi-Fi guard that keeps the ESP-NOW channel when Wi-Fi drops, the presence network (`presence_ai.h`, `presence_model.h`) |
| [`firmware/gateway`](firmware/gateway) | Gateway: desk state machine (`desk.cpp`), room sensors (`room.cpp`), cloud uplink with a 300-row offline buffer, the same Wi-Fi guard (`wifiGuard()` in `gateway.ino`), HTTPS with certificate check, Claude photo check and Discord (`cloud.cpp`) |
| [`firmware/device-tests`](firmware/device-tests) | One PASS/FAIL test sketch per device |
| [`firmware/node/protocol.h`](firmware/node/protocol.h) | The radio message format (same file in `firmware/gateway/`; `firmware/check-protocol.sh` checks they match) |
| [`cloud`](cloud) | `schema.sql` (tables, row-level security, realtime) · `metrics.sql` (the report's numbers) |
| [`dashboard`](dashboard) | The live web page: room map, a page per desk for the QR codes, staff view |
| [`ml`](ml) | The presence AI: record labelled data (`record.py`), train and compare with the if-else baseline (`train.py`), results (`report.md`), the recordings (`data/`) |
| [`tools`](tools) | `record_run.py` logs a whole-system run; `run_metrics.py` computes uptime, packet delivery and latency from it |
| [`logs`](logs) | Device-test results and the whole-system runs of 7 Dec (each with `results.md`) |

## Build and run

1. **Arduino IDE 2** with the board package *esp32* by Espressif and the libraries **MyLD2410** (Iavor Veltchev), **VL53L1X** (Pololu) and **ArduinoJson** 7 (Benoit Blanchon).
2. Copy each `secrets.h.example` to `secrets.h` in the same folder and fill it in. Both boards need the Wi-Fi hotspot (2.4 GHz); the gateway also needs the Supabase URL and anon key, the Discord webhook URL and the Claude API key. `secrets.h` is git-ignored.
3. Paste `cloud/schema.sql` into the Supabase SQL editor.
4. Upload: `python firmware/flash.py node` and `python firmware/flash.py gateway` (reads each sketch's board settings from its `sketch.yaml`; `--list` shows all sketches).
5. Dashboard: copy `dashboard/config.example.js` to `config.js` with the Supabase URL and anon key, and open `dashboard/index.html`.
6. Presence AI (optional, to retrain): `python -m pip install numpy pyserial`, then follow [`ml/README.md`](ml/README.md).

## Team

| Member | Role | Main parts in this repo |
|---|---|---|
| จิรภัทร นามวงศ์ | System Architect & Integration, AI & Vision | message format, `ml/`, presence model, wiring maps |
| เขตโสภณ ครองยุติ | Embedded Developer (Gateway & Cloud) | `firmware/gateway` (sketch, desk rule, room sensors), `cloud/schema.sql` |
| ชากิร บากา | Embedded Developer (Sensor Node) | `firmware/node`, cloud uplink (`cloud.cpp`), device tests |
| ธนกฤต สุนทรเวชพงษ์ | UI/UX & Dashboard Developer | `dashboard/` |
| ก้องภพ แสงแก้ว | Project Manager & Test Lead | `tools/`, `cloud/metrics.sql`, `logs/` |

## Libraries and services used

MyLD2410 (Iavor Veltchev, <https://github.com/iavorvel/MyLD2410>), VL53L1X (Pololu,
<https://github.com/pololu/vl53l1x-arduino>), ArduinoJson (Benoit Blanchon), Arduino core for ESP32 (Espressif),
supabase-js (Supabase), numpy. Services: Supabase, the Claude API (Anthropic) for the photo check, Discord webhooks.
AI coding tools: Claude (Anthropic) via Claude Code helped write the firmware, dashboard and website code and edit the
documents; the team tested everything on the real hardware.
