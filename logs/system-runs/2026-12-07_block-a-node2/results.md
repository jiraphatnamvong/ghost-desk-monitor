# Results: 2026-12-07_block-a-node2

Computed by `tools/run_metrics.py` from `gateway.log` and `supabase.log` on 2026-12-07 15:03 (UTC+7).

| Item | Value |
|---|---|
| Run start (script) | 2026-12-07 11:56:13 |
| First / last room_env row | 2026-12-07 12:03:30 / 2026-12-07 12:23:31 |
| Covered | 0.33 h of 0 h planned |

## Gateway

| Metric | Value | Method |
|---|---|---|
| Uptime | **100.00%** | room_env heartbeat: 21 rows; 0 gaps over 90 s, 0 s down |
| Restarts | 1 | BOOT rows in desk_events |
| SCD41 shots with no reading | 0 | gateway.log; the last good CO2 value is kept |

## Node link (ESP-NOW, node to gateway)

| Node | Windows (10 min) | Received | Lost | Duplicates | Node reboots | Packet delivery | Online windows |
|---|---|---|---|---|---|---|---|
| D01 | 2 | 1214 | 0 | 7 | 0 | **100.000%** | 2/2 (100.0%) |

Packet delivery = received / (received + lost). A node sends one batch a second, so a full 10-minute window holds 600.

## Desk events

| Desk | State | Reason | Count |
|---|---|---|---|
| D01 | FREE | empty | 3 |
| D01 | FREE | node_joined | 1 |
| D01 | IN_USE | camera_sees_person | 5 |
| D01 | IN_USE | seated | 4 |

Gateway state change to row visible in Supabase (ms, upper bound, logger polls every 2 s): —

## Photo checks (cloud AI)

- Checks: 9; answered (HTTP 200): 9
- Answers: person 6, empty 3
- Time the cloud took (ms): 3188 (min 2816, max 3780, n = 9)
- Accuracy: fill `truth` in Supabase for each check, then compare with `answer`.

## Room sensors

| Reading | Mean | Min | Max |
|---|---|---|---|
| co2_ppm | 3346.4 ppm | 2168 | 3682 |
| temp_c | 20.9 °C | 20.5 | 21.3 |
| rh | 75.1 % | 69 | 80.5 |
| lux | 71.0 lx | 42 | 77 |
| sound_level | 169.3  | 110 | 216 |
