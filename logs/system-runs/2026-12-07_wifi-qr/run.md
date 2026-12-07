# 2026-12-07_wifi-qr

- Started: 2026-12-07T13:31:59
- Planned length: 30.0 min
- Demo mode: on
- Firmware: commit `9a126bf`
- Raw samples: not recorded

## What was done

Gateway on the laptop's USB (logged here), D01 on its adapter, D02 unplugged, demo mode on.

| Time | Test | What happened | Result |
|---|---|---|---|
| 13:34 | D01 cycle while setting up | AWAY `items_only` -> Discord HTTP 200 -> photo `empty` -> FREE, then IN_USE at 13:34:32 | pass |
| 13:41-13:47 | **T1 Wi-Fi loss** (hotspot off 90 s) | **not done.** Room readings reached Supabase every minute with no gap (one row 22 s late at 13:46), and the gateway printed no Wi-Fi message, so the hotspot was never off for a full minute. The team skipped the test at 13:50 | not tested |

What the design relies on for Wi-Fi loss (code, not a test): `WiFi.setAutoReconnect(true)` (`firmware/gateway/gateway.ino:154`),
rows stamped with the gateway's own time (`cloud.cpp:57`) and kept in a 300-row buffer while the internet is down
(`cloud.cpp:65`, `config.h:47`).

## Result

(fill this in)
