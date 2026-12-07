# 2026-12-07_wifi-loss-fix

- Started: 2026-12-07T14:14:36
- Ended: 2026-12-07T14:29:39
- Planned length: 15.0 min
- Demo mode: on
- Firmware: commit `1a0cdc4` with uncommitted firmware changes
- Raw samples: not recorded

## What was done

**T1 Wi-Fi loss, again, with the fix.** Both boards run the Wi-Fi guard (`wifiGuard()` in `gateway.ino` and `node.ino`):
after a drop the radio stays on the hotspot's channel for ESP-NOW and leaves it for at most 3 s every 15 s to try to
rejoin. Same set-up as 2026-12-07_wifi-loss: gateway on the laptop's USB (COM8), D01 on its adapter, demo mode on,
internet cut with Airplane mode on the iPhone, filmed on a phone. `state` every 15 s.

| Time | What the log shows |
|---|---|
| 14:15:35 | D01 empty: photo -> `empty`, IN_USE -> FREE (internet up) |
| 14:18:33 | `[wifi] lost: ESP-NOW stays on channel 6, rejoin tried every 15 s` |
| 14:18:42 | wifi=DOWN **ch=6**; D01 FREE -> **IN_USE (seated)**, decided on the gateway with no internet |
| 14:18:54-14:20:30 | D01 keeps reporting (rx 276 -> 386 in about 110 s, 9 batches lost in all): AWAY (`no_ai`, no photo check offline), Discord warning queued, FREE (timeout), IN_USE (seated), AWAY, IN_USE (returned) |
| 14:20:33-40 | `[espnow] D01 cmd 1 failed after 3 retries` x3, D01 -> OFFLINE (`no_reports`) |
| 14:20:52 | D01 back (`back_online`), `node_rebooted`: D01 restarted; 12 s offline |
| 14:21:20 | `[wifi] back after 166 s, channel 6`; the Discord warning is dropped (older than 2 min, by design) |
| 14:21:23-25 | all 13 rows made during the outage reach Supabase with their own times; pending_rows=0 |

## Result

Outage 166 s (14:18:33-14:21:20).

| Check | Before the fix (13:59) | With the fix (14:18) |
|---|---|---|
| Gateway stays on the ESP-NOW channel | no (scanned ch 14, 2, 5, 11, 12) | **yes** (ch 6 the whole time) |
| Desk keeps working with no internet | **fail**: OFFLINE after 12 s, for 81 s | **pass**: 7 state changes decided offline, sign turned each time |
| Rows kept and uploaded after, none lost | pass (5/5) | **pass** (13/13, within 5 s of rejoining) |
| Gateway rejoins by itself, no reboot | pass | **pass** |

Still open:

- **D01 restarted once** at about 14:20:40 (12 s OFFLINE, then it came back by itself). It also restarted in the test
  before the fix, so the guard did not cause it, but the cause is not known: D01 was on its adapter, not on USB.
- A Discord warning that cannot be sent within 2 min is dropped on purpose (its times would be wrong).
- Offline there is no photo check, so a desk with belongings goes AWAY on the radar and timers alone (`no_ai`).
