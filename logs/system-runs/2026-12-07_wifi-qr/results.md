# Results: 2026-12-07_wifi-qr

Computed by `tools/run_metrics.py` from `gateway.log` and `supabase.log` on 2026-12-07 15:04 (UTC+7).

| Item | Value |
|---|---|
| Run start (script) | 2026-12-07 13:32:00 |
| First / last room_env row | 2026-12-07 13:32:15 / 2026-12-07 13:56:17 |
| Covered | 0.40 h of 0 h planned |

## Gateway

| Metric | Value | Method |
|---|---|---|
| Uptime | **100.00%** | room_env heartbeat: 25 rows; 0 gaps over 90 s, 0 s down |
| Restarts | 0 | BOOT rows in desk_events |
| SCD41 shots with no reading | 2 | gateway.log; the last good CO2 value is kept |

## Node link (ESP-NOW, node to gateway)

| Node | Windows (10 min) | Received | Lost | Duplicates | Node reboots | Packet delivery | Online windows |
|---|---|---|---|---|---|---|---|
| D01 | 3 | 1788 | 27 | 23 | 0 | **98.512%** | 3/3 (100.0%) |

Packet delivery = received / (received + lost). A node sends one batch a second, so a full 10-minute window holds 600.

## Desk events

| Desk | State | Reason | Count |
|---|---|---|---|
| D01 | AWAY | items_only | 1 |
| D01 | AWAY | warning_sent | 1 |
| D01 | FREE | empty | 1 |
| D01 | IN_USE | seated | 1 |

Gateway state change to row visible in Supabase (ms, upper bound, logger polls every 2 s): 1346 (min 259, max 2844, n = 4)

## Photo checks (cloud AI)

- Checks: 2; answered (HTTP 200): 2
- Answers: items_only 1, empty 1
- Time the cloud took (ms): 3004 (min 2797, max 3211, n = 2)
- Accuracy: fill `truth` in Supabase for each check, then compare with `answer`.

## Room sensors

| Reading | Mean | Min | Max |
|---|---|---|---|
| co2_ppm | 1959.1 ppm | 1150 | 2281 |
| temp_c | 23.5 °C | 23.3 | 23.8 |
| rh | 89.2 % | 88.7 | 89.6 |
| lux | 72.5 lx | 71 | 74 |
| sound_level | 156.4  | 113 | 242 |
