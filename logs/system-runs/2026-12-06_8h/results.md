# Results: 2026-12-06_8h

Computed by `tools/run_metrics.py` from `gateway.log` and `supabase.log` on 2026-12-07 07:52 (UTC+7).

| Item | Value |
|---|---|
| Run start (script) | 2026-12-06 23:17:19 |
| First / last room_env row | 2026-12-06 23:17:55 / 2026-12-07 07:17:01 |
| Covered | 7.99 h of 8 h planned |

## Gateway

| Metric | Value | Method |
|---|---|---|
| Uptime | **100.00%** | room_env heartbeat: 479 rows; 0 gaps over 90 s, 0 s down |
| Restarts | 0 | BOOT rows in desk_events |
| SCD41 shots with no reading | 240 | gateway.log; the last good CO2 value is kept |

## Node link (ESP-NOW, node to gateway)

| Node | Windows (10 min) | Received | Lost | Duplicates | Node reboots | Packet delivery | Online windows |
|---|---|---|---|---|---|---|---|
| D01 | 48 | 28853 | 1151 | 0 | 1 | **96.164%** | 48/48 (100.0%) |

Packet delivery = received / (received + lost). A node sends one batch a second, so a full 10-minute window holds 600.

## Desk events

| Desk | State | Reason | Count |
|---|---|---|---|
| D01 | AWAY | items_only | 2 |
| D01 | AWAY | node_rebooted | 1 |
| D01 | FREE | back_online | 1 |
| D01 | FREE | empty | 3 |
| D01 | IN_USE | returned | 1 |
| D01 | IN_USE | seated | 4 |
| D01 | OFFLINE | no_reports | 1 |

Gateway state change to row visible in Supabase (ms, upper bound, logger polls every 2 s): 1008 (min 271, max 1437, n = 11)

## Photo checks (cloud AI)

- Checks: 5; answered (HTTP 200): 5
- Answers: empty 3, items_only 2
- Time the cloud took (ms): 3376 (min 2802, max 3926, n = 5)
- Accuracy: fill `truth` in Supabase for each check, then compare with `answer`.

## Room sensors

| Reading | Mean | Min | Max |
|---|---|---|---|
| co2_ppm | 467.2 ppm | 355 | 562 |
| temp_c | 21.5 °C | 21.1 | 21.9 |
| rh | 89.6 % | 74.9 | 97.7 |
| lux | 7.5 lx | 1 | 72 |
| sound_level | 121.6  | 92 | 159 |
