# Logs

Every log the team keeps as evidence: for the test plan, the metrics and the report. Code and data that the system
itself needs live elsewhere (training recordings in [`ml/data/`](../ml/data/), live data in Supabase).

## What goes where

| What | Where | In git? | Made by |
|---|---|---|---|
| **System runs**: whole system running (walk-out tests, failure tests, the 8 h run) | `logs/system-runs/<date>_<name>/` | yes | `python tools/record_run.py <name> --minutes N [--demo]` |
| **Device tests**: one part on its own (`firmware/device-tests/01`–`09`) | `logs/device-tests/<date>_<NN>_<device>[_<what>].txt` | yes | copy the Serial Monitor output, from the `=====` header down |
| **Raw samples of long runs** (over 30 min, about 70 MB a day) | `logs/raw/<date>_<name>/samples.csv` | **no** (`.gitignore`) | `record_run.py … --samples` |
| **Live data**: every desk event, room reading, photo check and link count | Supabase tables | — | the gateway, all the time |
| **AI training recordings** | `ml/data/` | yes | `python ml/record.py …` (not logs: the model is trained from them) |

**Supabase is the source of truth for the metrics** (latency, packet delivery, uptime, AI accuracy): `cloud/metrics.sql`
reads them from there. A system-run folder is the **evidence** for one run: what happened, in what order, with the
firmware version that ran.

## A system-run folder

```
logs/system-runs/2026-11-25_day1/
  run.md         when, how long, demo mode, firmware commit · you add: what was done, the result
  gateway.log    every gateway line with the laptop's time (states, photos, Claude answers, Discord, room readings)
  supabase.log   every new desk_events / photo_checks / room_env / link_stats row
  samples.csv    raw 10 Hz radar + ToF + node-AI samples (runs up to 30 min)
```

## Rules

1. **One run, one folder, never reused.** `record_run.py` refuses an existing name. Name runs by what they test:
   `walkout`, `items-left`, `wifi-off`, `power-cut`, `two-nodes`, `day1`.
2. **Fill in `run.md` right after the run** while you remember: who sat where, when you left and came back, what the
   sign did, anything odd. A log nobody can explain is not evidence.
3. **Commit the folder** with a message saying what the run showed (`test(system): …`), and add one row to the
   index below.
4. **Write down the setup when it changes.** Logs taken before the 18 Nov rewiring and the move to the node tower
   are from a different setup: they stay only as evidence of the radar fix, not for metrics.
5. **Metrics only from the real setup.** When the data collection starts, write its start time here; metrics
   queries use rows from then on, so the bench tests of 18 Nov don't count.
6. **No secrets in logs.** The gateway never prints keys, but check before committing anything copied by hand.

## Index

### System runs

| Run | Setup | What it tested | Result |
|---|---|---|---|
| [2026-11-18_run1](system-runs/2026-11-18_run1/) | bench, old wiring | walk-out, radar cold start | **FAIL**: radar stuck in basic mode after a cold start; fixed in `fix(node): keep the radar in engineering mode` |
| [2026-11-18_run2](system-runs/2026-11-18_run2/) | bench, old wiring | the same walk-out, after the fix | **PASS**: away → photo → Claude `empty` (4.5 s) → FREE; back → IN_USE; 241 batches, 0 lost |

Data collection on the real setup: the 8 h run, **2026-12-06 23:17 to about 07:17 on 7 Dec (UTC+7)**, [`system-runs/2026-12-06_8h/`](system-runs/2026-12-06_8h/run.md), firmware as commit `b5bf41f`. (A 24 h run started at 21:14 was stopped at 22:57 and deleted: team decision to run 8 h.)

### Device tests

| Log | Test | Result |
|---|---|---|
| [2026-11-18_03_node_radar.txt](device-tests/2026-11-18_03_node_radar.txt) | 03 LD2410 radar | PASS (4/4), live readings |
| [2026-11-18_03_node_radar_walkout.txt](device-tests/2026-11-18_03_node_radar_walkout.txt) | 03 LD2410 radar | walk-out: NO when away, YES on return |
| [2026-11-19_03_node_radar.txt](device-tests/2026-11-19_03_node_radar.txt) | 03 LD2410 radar, after the layout change | PASS (4/4) after a power fix |
| [2026-11-19_04_node_tof.txt](device-tests/2026-11-19_04_node_tof.txt) | 04 VL53L1X ToF, after the layout change | PASS (4/4) |
| [2026-11-19_05_node_servo.txt](device-tests/2026-11-19_05_node_servo.txt) | 05 servo, after the layout change | PASS, sweep without restart |
| [2026-11-19_03_node_radar_after-horn.txt](device-tests/2026-11-19_03_node_radar_after-horn.txt) | 03 radar, servo horn fitted | PASS (4/4) |
| [2026-11-19_04_node_tof_after-horn.txt](device-tests/2026-11-19_04_node_tof_after-horn.txt) | 04 ToF, servo horn fitted | PASS (4/4) |
| [2026-11-19_05_node_servo_after-horn.txt](device-tests/2026-11-19_05_node_servo_after-horn.txt) | 05 servo, horn fitted and marked at face 0 | PASS, sweep without restart |
| [2026-11-19_node-firmware_after-horn.txt](device-tests/2026-11-19_node-firmware_after-horn.txt) | node firmware boot and `status` | camera, ToF, radar ok; engineering mode |
| [2026-11-19_06_gw_board_rewired.txt](device-tests/2026-11-19_06_gw_board_rewired.txt) | 06 Waveshare board, after the gateway rewiring | PASS (5/5) |
| [2026-11-19_07_gw_light_rewired.txt](device-tests/2026-11-19_07_gw_light_rewired.txt) | 07 BH1750 light, after the rewiring | PASS (4/4), ~79 lux |
| [2026-11-19_08_gw_air_rewired.txt](device-tests/2026-11-19_08_gw_air_rewired.txt) | 08 SCD41 air, after the rewiring | PASS (4/4), CO2 ~1200 ppm |
| [2026-11-19_09_gw_mic_rewired.txt](device-tests/2026-11-19_09_gw_mic_rewired.txt) | 09 MAX4466 mic, after the rewiring | PASS (2/2); spikes are SCD41 interference |
| [2026-11-19_gateway-firmware_rewired.txt](device-tests/2026-11-19_gateway-firmware_rewired.txt) | gateway firmware boot and `state` | SCD41, BH1750 ok; Wi-Fi up |
| [2026-12-05_node-tower_aim-check.txt](device-tests/2026-12-05_node-tower_aim-check.txt) | the finished node tower (2A box, board 6 cm up): link, `cal 1`, seated, sit still 1 min | Aim **PASS**: ToF 1396 mm empty, ~670 mm seated; radar still2/3 12/15 → 100/100. Baseline loses a still person after ~50 s ([P3](../docs/team/problems.md#p3)); the camera check kept the desk IN_USE · in demo mode the full away loop ran: `[vision] D01 -> items_only` → `IN_USE -> AWAY (items_only)` → `warning_sent` + `[discord] webhook HTTP 200` → `AWAY -> FREE (timeout_items_left)` |
| [2026-12-05_node-ai_live-test.txt](device-tests/2026-12-05_node-ai_live-test.txt) | the retrained node AI (rounds 1+2), live on a new session | **PASS** 39/39: seated still 100%, empty 0%, walking past 0%; then `USE_NODE_AI` 1 |
| [2026-12-06_d02_first-flash.txt](device-tests/2026-12-06_d02_first-flash.txt) | the second FireBeetle (D02, COM10) flashed as `NODE_ID 2`, option A faces saved | Board, radar, ToF, camera, Wi-Fi (ch 6) **PASS** after reseating the camera ribbon; link to the gateway not tested yet |

The results of all nine device tests are in [`firmware/device-tests/README.md`](../firmware/device-tests/README.md#results-log).
