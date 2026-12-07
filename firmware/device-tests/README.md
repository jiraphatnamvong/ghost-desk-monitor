# Device tests: one device at a time

> **You don't need these to build the project.** The node and gateway firmware check every part when they start (`[boot] camera=ok tof=ok radar=ok`, `[room] SCD41 ok, BH1750 ok`). Come here only when a part says FAIL, or to find out which wire is wrong.

Nine small test programs, one for each piece of hardware. Each one tests **only its own device**, so when a test fails, the problem can only be in that device or its few wires.

**When you use them, the rule is:** wire one device → upload its test → it says `RESULT: PASS` → only then wire the next device.

Wire numbers and pin names are the same as on the website's **Wiring** page and in the build guide (git tag `build-guide`): every jumper has one number everywhere, and FireBeetle pins are named by the text printed on the **front** of the board, with the GPIO number in brackets: `SCK` (GPIO 17). Each test below links its diagram.

| # | Test | Board | Device | Wires (website numbers) |
|---|---|---|---|---|
| 01 | [`01_node_board`](01_node_board/01_node_board.ino) | FireBeetle 2 | the board itself | none |
| 02 | [`02_node_camera`](02_node_camera/02_node_camera.ino) | FireBeetle 2 | OV3660 camera | none (ribbon only) |
| 03 | [`03_node_radar`](03_node_radar/03_node_radar.ino) | FireBeetle 2 | LD2410 radar | 1–5, 12, TEMP jumper |
| 04 | [`04_node_tof`](04_node_tof/04_node_tof.ino) | FireBeetle 2 | VL53L1X distance | 6–9 (10 optional), 12 stays in |
| 05 | [`05_node_servo`](05_node_servo/05_node_servo.ino) | FireBeetle 2 | servo + capacitor | 13–15, C1, 16–17, 12 stays in |
| 06 | [`06_gw_board`](06_gw_board/06_gw_board.ino) | Waveshare | the board itself | none |
| 07 | [`07_gw_light`](07_gw_light/07_gw_light.ino) | Waveshare | BH1750 light | 12–15 (rails, bus) + 1–4 |
| 08 | [`08_gw_air`](08_gw_air/08_gw_air.ino) | Waveshare | SCD41 CO₂ | 12–15 + 5–8 |
| 09 | [`09_gw_mic`](09_gw_mic/09_gw_mic.ino) | Waveshare | MAX4466 mic | 12, 13 + 9–11 |

Node tests (01–05) and gateway tests (06–09) are independent: two people can work on them at the same time.

When all nine pass, every part works on its own. Then go back to the build guide (git tag `build-guide`): the real node and gateway firmware do the rest, including the sign positions and the power check (the node's `set` and `soak` commands).

---

## Before the first test (once)

**Libraries** (Arduino IDE → Tools → Manage Libraries): **MyLD2410** by Iavor Veltchev, **VL53L1X** by **Pololu**.

**Plug in one board at a time.**

### Uploading: the easy way

Every sketch folder carries a `sketch.yaml` with its board and settings, so you never touch the Tools menu. From the repo folder:

```bash
python firmware/flash.py 04
```

That compiles and uploads device test 04 with the FireBeetle's settings, and finds the port by itself. Use any unique part of a sketch name: `01` … `09`, `node`, `gateway`. `python firmware/flash.py --list` shows every sketch and its board. Arduino IDE 2 must be installed (the script uses the command-line tool inside it), and the IDE's Serial Monitor must be closed while it uploads, because it holds the port. Then open the Serial Monitor to watch the test. If a compile fails with an odd linker error or a "file is being used by another process" error, run the same command again with `--clean` added.

### Uploading from Arduino IDE

The IDE does **not** read `sketch.yaml`. Set these under **Tools** the first time you open each sketch; after that the IDE remembers them for that sketch on your laptop. Keeping one IDE window for the node sketches and another for the gateway sketches saves re-checking.

| Setting | FireBeetle 2 (tests 01–05) | Waveshare (tests 06–09) |
|---|---|---|
| Board | DFRobot Firebeetle 2 ESP32-S3 | ESP32S3 Dev Module |
| Flash Size | **16MB (128Mb)** (the default 4MB is wrong) | **8MB (64Mb)** |
| PSRAM | **OPI PSRAM** | **OPI PSRAM** |
| USB CDC On Boot | Enabled | Enabled |
| Partition Scheme | 16M Flash (2MB APP/12.5MB FATFS) | 8M with spiffs (3MB APP/1.5MB SPIFFS) |
| Port | the COM port that appears when you plug the board in | **two** COM ports appear for its one USB-C cable: use the ESP32-S3's own (see below) |

**The Waveshare's two ports.** The board has one USB-C port, but an on-board hub splits it into the ESP32-S3's own USB and a CH343 USB-to-serial chip, so Windows shows two COM ports. Uploading works on either; the tests **print only on the ESP32-S3's own port**. If the Serial Monitor stays blank after a reset, switch to the other port. `flash.py` picks the right one for you.

**Serial Monitor:** 115200 baud, line ending **New Line**.

---

## How every test talks to you

Every test prints the same way, so once you can read one, you can read them all:

```
==================================================
 Device test 04/09: VL53L1X distance sensor (node)
==================================================
Wires: 6 VCC->3V3  7 GND->- rail  8 SCL->D3/38  9 SDA->D7/9  (12 board GND->- rail)
Power: USB

[1/4] I2C: something answers       PASS  found: 0x29
[2/4] VL53L1X at 0x29              PASS  found: 0x29
[3/4] sensor starts                PASS  Long mode, 10 readings/s
[4/4] first good reading           FAIL  42 mm
      -> check: point it at a wall 0.3-2 m away · peel the film off the lens · keep wires off the lens
RESULT: FAIL at step 4. Fix it; trying again in 5 s...
```

- **Header:** which test this is, the wires it expects (by wire number, pin as `front label/GPIO`) and how to power it. Compare it with what's on the bench.
- **`[n/N]` checks** go from basic to detailed: power and wires first, data last. Each one only runs if the one before passed.
- **The first `FAIL` is the one to fix.** The `-> check:` line lists what to look at, most likely cause first.
- **It tries again every 5 s by itself.** Fix the problem (unplug USB before you move a wire), and it turns into `PASS` without uploading again.
- **`RESULT: PASS`** → then a **LIVE** section with readings twice a second and a "try this" line to prove the device really reacts.

If the Serial Monitor is empty: check 115200 baud, close and reopen it, and press **RST** (on the Waveshare, also try its other COM port). Each test waits up to 5 s for the monitor before it starts.

---

## The tests

### 01 · FireBeetle 2 board
- **Wires:** none. USB-C only.
- **Pass:** 5 × PASS (chip, flash 16 MB, PSRAM 8 MB, PSRAM read/write, Wi-Fi). LIVE: the LED blinks, the button prints.
- **Write down** the MAC address it prints.

| FAIL at | Fix |
|---|---|
| PSRAM 8 MB (shows 0) | PSRAM isn't OPI: upload with `flash.py`, or Tools → PSRAM → **OPI PSRAM** and upload again |
| Wi-Fi radio | turn on the phone hotspot (2.4 GHz) near the board |

### 02 · Camera
- **Wires:** none. The camera's ribbon sits fully in its connector, latch closed.
- **Pass:** 4 × PASS (PSRAM, camera starts, it's an OV2640 or OV3660 (boards ship with either), takes a photo). LIVE: one photo every 2 s; covering the lens makes them much smaller.

| FAIL at | Fix |
|---|---|
| camera starts, error 0x105 | nothing answered: ribbon not in, or latch open. Old V1.0 board → set `USE_AXP313A 1` in `firmware/node/config.h` and install the DFRobot_AXP313A library (build guide, troubleshooting) |
| camera starts, error 0x106 | garbled answer: ribbon half in or crooked. Unplug USB, open the latch, push the ribbon in straight, close the latch. Also make sure **nothing** is wired to the camera's header pins: `SDA` (GPIO 1), `SCL` (GPIO 2), `A0` (GPIO 4), `A1` (GPIO 5), `A2` (GPIO 6), `D5` (GPIO 7), `A3` (GPIO 8) |
| "only at 10 MHz" | works, but the ribbon contact is weak: reseat it |

**Want to see the picture?** File → Examples → ESP32 → Camera → **CameraWebServer**. Save a copy, enable `CAMERA_MODEL_DFRobot_FireBeetle2_ESP32S3` in `board_config.h`, put the hotspot name and password in the sketch, pick Partition **Huge APP**, upload, and open the address it prints in a browser on the same hotspot.

### 03 · LD2410 radar

Diagram: [node step 2](../../docs/wiring/png/node-2-radar.png)

- **Wires:**

  | # | From | To |
  |---|---|---|
  | 1 | LD2410 TX | FireBeetle `SCK` (GPIO 17) |
  | 2 | LD2410 RX | FireBeetle `D6` (GPIO 18) |
  | 3 | LD2410 OUT | FireBeetle `MI` (GPIO 16) |
  | 4 | LD2410 VCC | + rail |
  | 5 | LD2410 GND | − rail |
  | 12 | FireBeetle `GND` | − rail (stays in for every later test) |
  | TEMP | FireBeetle `VCC` | + rail (this test only) |

- **Power:** the radar needs 5 V. **TEMP jumper in** (FireBeetle `VCC` → + rail), **adapter unplugged**.
- **Pass:** 4 × PASS (answers, firmware, engineering mode, data keeps coming). LIVE prints one line a second: `YES - someone is here: MOVING about 1.2 m away` or `STILL about …`, and `NO - nobody here` about 5 s after you walk out. Every line ends `(OUT pin agrees)`. Type `d` + Enter for the energy per 0.75 m slot. The distance is measured from the radar itself: mounted on the ceiling, `0.8 m away` means about 0.8 m below it. Turn fans off while testing: spinning blades look like a moving person.
- **After it passes:** unplug USB and **remove the TEMP jumper**.

| FAIL at | Fix |
|---|---|
| radar answers | wires 1 and 2 swapped (most common: the radar's TX goes to the board's receive pin `SCK`) · no 5 V (TEMP jumper?) · wire 12 missing |
| engineering mode | wrong library: you need **MyLD2410** |
| LIVE: `OUT pin DISAGREES` | wire 3 (OUT → `MI`) loose |

The radar's antenna side (the gold squares) faces the person.

### 04 · VL53L1X distance sensor

Diagram: [node step 3](../../docs/wiring/png/node-3-tof.png)

- **Wires:**

  | # | From | To |
  |---|---|---|
  | 6 | VL53L1X VCC | FireBeetle `3V3` (**not** the 5 V rail) |
  | 7 | VL53L1X GND | − rail |
  | 8 | VL53L1X SCL | FireBeetle `D3` (GPIO 38) |
  | 9 | VL53L1X SDA | FireBeetle `D7` (GPIO 9) |
  | 10 | VL53L1X GPIO1 | FireBeetle `MO` (GPIO 15), optional: the firmware doesn't use it yet |
  | – | VL53L1X XSHUT | no wire |

  Wire 12 from test 03 stays in. Not the pins printed `SDA` / `SCL`: those belong to the camera.
- **Power:** USB only.
- **Pass:** 4 × PASS (I2C answers, 0x29 found, sensor starts, a good reading of at least 80 mm: closer than that with nothing in front means the film is still on). LIVE: pointed at the ceiling it reads about the ceiling height; it follows your hand.

| FAIL at / symptom | Fix |
|---|---|
| I2C: something answers | swap wires 8 and 9 · wire 6 on `3V3` · wires 7 and 12 on the − rail · header soldered? |
| first good reading / stuck under ~80 mm | peel the protective film off the lens · bend wires away from the lens · nothing within a few cm |

### 05 · Servo

Diagrams: [node step 4](../../docs/wiring/png/node-4-servo.png), and [node step 1](../../docs/wiring/png/node-1-power.png) for the DC jack

- **Wires:**

  | # | From | To |
  |---|---|---|
  | 16 | DC jack + (red lead) | + rail |
  | 17 | DC jack − (black lead) | − rail |
  | 13 | Servo S (orange, or white) | FireBeetle `D12` (GPIO 12) |
  | 14 | Servo + (red) | + rail |
  | 15 | Servo − (brown, or black) | − rail |
  | C1 | 1000 µF capacitor | across the rails right beside wires 14 and 15: long leg in +, **striped short leg in −** |

  Wire 12 stays in. No horn on the servo yet.
- **Power:** adapter **in**, wire 11 **out**, then USB in.
- **You are the check** (a servo can't report back). Type `0`, `1`, `2`: it turns to each face and goes **quiet** after each move. Type `sweep`: 10 moves, ends with `sweep done, no restart`.
- Check `[1/1] no power dip last time` after any restart: a FAIL there means the power dipped while the servo moved.

| Symptom | Fix |
|---|---|
| doesn't move | wire 13 on `D12` · adapter plugged in (wires 16, 17) · wires 14 and 15 on the rails |
| board restarts while moving (`BROWNOUT`) | C1 right beside wires 14 and 15, stripe on − · adapter plugged in |
| hums after moving | normal for a moment; constant humming → tell the team |

Fine-tuning the three sign positions comes later, in the node firmware itself: type `p <us>` to try a pulse and `set <face> <us>` to save it, on the node's Serial Monitor (build guide, first run).

### 06 · Waveshare board
- **Wires:** none. The USB-C cable only (one port; two COM ports appear, see [Before the first test](#before-the-first-test-once)).
- **Pass:** 5 × PASS (chip, flash 8 MB, PSRAM 8 MB, PSRAM read/write, Wi-Fi). LIVE: the RGB LED (GPIO 38) cycles red, green, blue; BOOT prints.
- **Write down** the MAC address it prints.

### Gateway sensors: wiring shared by 07, 08, 09

Diagram: [gateway step 1](../../docs/wiring/png/gateway-1-rails.png)

All gateway sensors use **3.3 V**. Nothing on the gateway uses 5 V.

| # | From | To |
|---|---|---|
| 12 | Waveshare `3V3` (top-left pin) | + rail |
| 13 | Waveshare `GND` (bottom-left pin) | − rail |
| 14 | SDA bus column | Waveshare `8` |
| 15 | SCL bus column | Waveshare `9` |

**Bus columns** (07 and 08 only): pick one free breadboard column **above** the centre gap and label it **SCL bus**, and one **below** the gap labelled **SDA bus**. The five holes in a column are joined, so every wire in it is on that bus, and with the gap between them the two can never touch. Wires 14 and 15 cross on the way to the board; that's fine.

### 07 · BH1750 light sensor

Diagram: [gateway step 2](../../docs/wiring/png/gateway-2-light.png)

- **Wires:** 1 VCC → + rail · 2 GND → − rail · 3 SCL → SCL bus column · 4 SDA → SDA bus column · ADDR: no wire (address 0x23).
- **Pass:** 4 × PASS. LIVE: cover it → about 0 lux; phone torch → thousands; a lit room is about 200–500.

| FAIL at | Fix |
|---|---|
| I2C: something answers | swap wires 14 and 15 at the board · wires 12 and 13 · headers soldered? |
| BH1750 found | wires 3 and 4 in the right bus columns (SCL above the gap, SDA below) · wires 1 and 2 |

### 08 · SCD41 air sensor (CO₂, temperature, humidity)

Diagram: [gateway step 3](../../docs/wiring/png/gateway-3-co2.png)

- **Wires:** by the labels **printed on your SCD41** (the order differs between sellers): 5 VCC → + rail · 6 GND → − rail · 7 SCL → SCL bus column · 8 SDA → SDA bus column, each in the next free hole.
- **Pass:** 4 × PASS (I2C, 0x62 found, clean data with CRC, first measurement). LIVE: a new line every **5 s** (the sensor's own pace). Breathe on it for 3–5 s: CO₂ rises within ~10 s and falls back over 1–2 minutes.
- **No pull-up resistors on your SCD41 board?** Keep the BH1750 wired too: its 4.7 kΩ pull-ups serve both.

| FAIL at | Fix |
|---|---|
| SCD41 at 0x62 | wire by the labels on the SCD41 · wires 5 and 6 |
| talks back cleanly (CRC) | wires loose or very long: push in, keep short |

### 09 · MAX4466 microphone

Diagram: [gateway step 4](../../docs/wiring/png/gateway-4-mic.png)

- **Wires:** 9 OUT → Waveshare `4` · 10 GND → − rail · 11 VCC → + rail. Needs wires 12 and 13; the bus columns aren't used.
- **Pass:** 2 × PASS (middle level about 2000, quiet room not too loud). LIVE: clap → the bar jumps and falls back.
- **Gain screw** (tiny screw on the back): a normal clap hits `TOO LOUD (clipping)` → turn it counter-clockwise; a clap barely moves the bar → clockwise. Aim for a quiet room under ~200 and a clap around 1000–3000.

| FAIL at | Fix |
|---|---|
| mic powered (middle near 0) | wire 9 not on `4` · wires 10 and 11 on the rails · wires 12 and 13 |
| quiet room is not too loud | gain too high: screw counter-clockwise |

---

## Debugging, in general

1. **Fix the first FAIL only**, then let the test retry. Later checks depend on earlier ones.
2. **Change one thing at a time** and watch what changes.
3. **Power off before moving wires** (unplug USB, and the adapter if it's in).
4. **Match pins by the label printed next to them**, never by counting.
5. **Measure:** multimeter on DC 20 V between the + and − rails: about 5 V on the node rails, about 3.3 V on the gateway rails. On beep mode, a wire beeps from end to end when it's good.
6. **Swap with a known-good part** if you have a spare: it tells you whether the part or the wiring is at fault.
7. **Still stuck?** Copy the whole Serial Monitor output, from the `=====` header down, and send it to the team.

---

## Results log

Fill this in as you go, so whoever picks up next knows where you stopped.

| # | Device | Date | Who | Result | Notes |
|---|---|---|---|---|---|
| 01 | FireBeetle 2 board | 2026-11-16 | jiraphatnamvong | PASS (5/5) | MAC: 58:E6:C5:6A:5D:1C |
| 02 | Camera | 2026-11-16 | jiraphatnamvong | PASS (4/4) | OV3660, not OV2640 (PID 0x3660) · VGA JPEG ~10 KB · picture checked over Wi-Fi |
| 03 | LD2410 radar | 2026-11-18 | jiraphatnamvong | PASS (4/4) | firmware 2.44.25070917 · 20 frames/2 s · OUT pin agreed on every line · person at desk read STILL 0.7–1.5 m (energy 100 in the 1.5 m slot) · walk-out checked: `NO - nobody here` after leaving, `YES` again on return, OUT pin agreed throughout ([walk-out log](../../logs/device-tests/2026-11-18_03_node_radar_walkout.txt)) · TEMP jumper removed before test 05 · [raw log](../../logs/device-tests/2026-11-18_03_node_radar.txt) |
| 04 | VL53L1X distance | 2026-11-18 | jiraphatnamvong | PASS (4/4) | ceiling reads ~2400 mm (2275–2547) · read 35–55 mm until the lens film came off · about 1 in 4 ceiling readings say `wrap target fail` (normal near the top of Long mode's range) |
| 05 | Servo | 2026-11-18 | jiraphatnamvong | PASS (1/1) | adapter + C1, USB in, wire 11 out · faces 0/1/2 (500/1389/2278 us) turned and went quiet · `sweep` 10 moves, no brownout restart |
| 03 | LD2410 radar (re-test) | 2026-11-19 | jiraphatnamvong | PASS (4/4) | after the node layout change · first run FAIL: radar silent (0 signal changes on both data pins, no 5 V), fixed by the user, then PASS · [log](../../logs/device-tests/2026-11-19_03_node_radar.txt) |
| 04 | VL53L1X distance (re-test) | 2026-11-19 | jiraphatnamvong | PASS (4/4) | after the layout change · reads ~1700 mm (1700–1711) · [log](../../logs/device-tests/2026-11-19_04_node_tof.txt) |
| 05 | Servo (re-test) | 2026-11-19 | jiraphatnamvong | PASS | after the layout change · faces 0/1/2/0 turned (seen by eye), `sweep` 10 moves, no restart · [log](../../logs/device-tests/2026-11-19_05_node_servo.txt) |
| 03–05 | Node, horn fitted | 2026-11-19 | jiraphatnamvong | PASS (all) | radar 4/4 · ToF 4/4, ~1706 mm · servo faces 0/1/2 at 500/1389/2278 us, 120° apart on the horn mark, sweep with no restart · node firmware boots camera/tof/radar ok · logs: [03](../../logs/device-tests/2026-11-19_03_node_radar_after-horn.txt), [04](../../logs/device-tests/2026-11-19_04_node_tof_after-horn.txt), [05](../../logs/device-tests/2026-11-19_05_node_servo_after-horn.txt), [firmware](../../logs/device-tests/2026-11-19_node-firmware_after-horn.txt) |
| 06 | Waveshare board | 2026-11-18 | jiraphatnamvong | PASS (5/5) | MAC: 3C:DC:75:5B:E4:08 · flash 8 MB · PSRAM 8 MB, 1 MB read/write · Wi-Fi 19 networks, hotspot -57 dBm · prints on COM8 (ESP32-S3 USB), COM9 is the CH343 · LIVE: RGB LED cycled red/green/blue, BOOT printed (3 presses showed as 6: switch bounce, the gateway firmware doesn't use BOOT) |
| 07 | BH1750 light | 2026-11-18 | jiraphatnamvong | PASS (4/4) | room 46–48 lux · covered 0 · phone torch up to 5992 · 0x62 (SCD41) also on the bus |
| 08 | SCD41 air | 2026-11-18 | jiraphatnamvong | PASS (4/4) | serial 1A0B79073B90 · room CO2 ~900 ppm, 26–29 °C, 51–56 %RH · breath: 916 → 1458 ppm within ~10 s, falling slowly after |
| 09 | MAX4466 mic | 2026-11-18 | jiraphatnamvong | PASS (2/2) | middle 1942 · quiet p2p ~166 (108–290) · clap p2p 3213, 4095, 4095: 2 of 3 clipped, turn the gain screw a little counter-clockwise · **SCD41 interference:** while the SCD41 measures (every 5 s) the mic reads 4095 for ~1.2 s even in silence; gone after a power cycle (SCD41 idle) |
| 06–09 | Gateway, rewired | 2026-11-19 | jiraphatnamvong | PASS (all) | after the gateway rewiring · 06 5/5, same MAC · 07 4/4, room ~79 lux · 08 4/4, CO2 ~1200 ppm, 26.7 °C, 54 %RH · 09 2/2, middle 1952, quiet p2p 161 · the ~1.2 s spikes to ~3940 every 5 s in 09's LIVE are the SCD41 left measuring by test 08 (the gateway firmware uses single shots and ignores the mic during them) · gateway firmware boots `SCD41 ok, BH1750 ok`, Wi-Fi ch 6, OTA ready · LIVE torch/breath/clap not done · logs: [06](../../logs/device-tests/2026-11-19_06_gw_board_rewired.txt), [07](../../logs/device-tests/2026-11-19_07_gw_light_rewired.txt), [08](../../logs/device-tests/2026-11-19_08_gw_air_rewired.txt), [09](../../logs/device-tests/2026-11-19_09_gw_mic_rewired.txt), [firmware](../../logs/device-tests/2026-11-19_gateway-firmware_rewired.txt) |
| 01–05 | D02, second FireBeetle (`NODE_ID 2`) | 2026-12-06 | to fill in | PASS (board, radar, ToF, camera, Wi-Fi) | MAC 58:E6:C5:6A:5D:A4, COM10 · node firmware flashed as NODE_ID 2, then NODE_ID put back to 1 in the repo · sign faces saved (500/2278/1389 us for IN USE / AWAY / FREE) · camera FAIL first, PASS after reseating the ribbon · Wi-Fi up on ch 6 (2.4 GHz hotspot) · **link to the gateway not tested yet** (gateway was off) · [log](../../logs/device-tests/2026-12-06_d02_first-flash.txt) |
