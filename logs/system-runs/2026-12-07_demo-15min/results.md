# Results: 2026-12-07_demo-15min

Computed by `tools/run_metrics.py` from `gateway.log` and `supabase.log` on 2026-12-07 15:04 (UTC+7).

| Item | Value |
|---|---|
| Run start (script) | 2026-12-07 14:44:29 |
| First / last room_env row | 2026-12-07 14:45:15 / 2026-12-07 14:59:17 |
| Covered | 0.23 h of 0 h planned |

## Gateway

| Metric | Value | Method |
|---|---|---|
| Uptime | **100.00%** | room_env heartbeat: 15 rows; 0 gaps over 90 s, 0 s down |
| Restarts | 0 | BOOT rows in desk_events |
| SCD41 shots with no reading | 5 | gateway.log; the last good CO2 value is kept |

## Node link (ESP-NOW, node to gateway)

| Node | Windows (10 min) | Received | Lost | Duplicates | Node reboots | Packet delivery | Online windows |
|---|---|---|---|---|---|---|---|
| D01 | 1 | 609 | 0 | 0 | 0 | **100.000%** | 1/1 (100.0%) |

Packet delivery = received / (received + lost). A node sends one batch a second, so a full 10-minute window holds 600.

## Desk events

| Desk | State | Reason | Count |
|---|---|---|---|
| D01 | FREE | empty | 4 |
| D01 | IN_USE | camera_sees_person | 3 |
| D01 | IN_USE | seated | 4 |

Gateway state change to row visible in Supabase (ms, upper bound, logger polls every 2 s): 832 (min 347, max 1291, n = 11)

## Photo checks (cloud AI)

- Checks: 7; answered (HTTP 200): 7
- Answers: empty 4, person 3
- Time the cloud took (ms): 2913 (min 2802, max 3135, n = 7)
- Accuracy: fill `truth` in Supabase for each check, then compare with `answer`.

## Room sensors

| Reading | Mean | Min | Max |
|---|---|---|---|
| co2_ppm | 967.4 ppm | 700 | 1367 |
| temp_c | 24.5 °C | 24.5 | 24.6 |
| rh | 89.4 % | 89.2 | 89.5 |
| lux | 55.1 lx | 28 | 59 |
| sound_level | 136.7  | 114 | 173 |
