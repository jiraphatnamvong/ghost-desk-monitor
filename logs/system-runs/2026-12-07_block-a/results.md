# Results: 2026-12-07_block-a

Computed by `tools/run_metrics.py` from `gateway.log` and `supabase.log` on 2026-12-07 15:04 (UTC+7).

| Item | Value |
|---|---|
| Run start (script) | 2026-12-07 11:10:47 |
| First / last room_env row | 2026-12-07 11:11:15 / 2026-12-07 11:50:20 |
| Covered | 0.65 h of 1 h planned |

## Gateway

| Metric | Value | Method |
|---|---|---|
| Uptime | **100.00%** | room_env heartbeat: 40 rows; 0 gaps over 90 s, 0 s down |
| Restarts | 0 | BOOT rows in desk_events |
| SCD41 shots with no reading | 21 | gateway.log; the last good CO2 value is kept |

## Node link (ESP-NOW, node to gateway)

| Node | Windows (10 min) | Received | Lost | Duplicates | Node reboots | Packet delivery | Online windows |
|---|---|---|---|---|---|---|---|
| D01 | 4 | 2535 | 0 | 2 | 0 | **100.000%** | 4/4 (100.0%) |

Packet delivery = received / (received + lost). A node sends one batch a second, so a full 10-minute window holds 600.

## Desk events

| Desk | State | Reason | Count |
|---|---|---|---|
| D01 | AWAY | items_only | 2 |
| D01 | AWAY | warning_sent | 2 |
| D01 | FREE | empty | 6 |
| D01 | FREE | timeout_items_left | 1 |
| D01 | IN_USE | camera_sees_person | 15 |
| D01 | IN_USE | seated | 8 |

Gateway state change to row visible in Supabase (ms, upper bound, logger polls every 2 s): 1078 (min 216, max 3188, n = 34)

## Photo checks (cloud AI)

- Checks: 29; answered (HTTP 200): 29
- Answers: person 20, empty 6, items_only 3
- Time the cloud took (ms): 3436 (min 2702, max 10204, n = 29)
- Accuracy: fill `truth` in Supabase for each check, then compare with `answer`.

## Room sensors

| Reading | Mean | Min | Max |
|---|---|---|---|
| co2_ppm | 1070.8 ppm | 973 | 1139 |
| temp_c | 21.1 °C | 20.8 | 21.3 |
| rh | 78.3 % | 72 | 85.4 |
| lux | 76.0 lx | 71 | 82 |
| sound_level | 194.0  | 115 | 260 |
