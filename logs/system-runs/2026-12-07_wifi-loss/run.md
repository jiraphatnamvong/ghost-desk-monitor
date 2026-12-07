# 2026-12-07_wifi-loss

- Started: 2026-12-07T13:56:43
- Planned length: 20.0 min
- Demo mode: on
- Firmware: commit `fad7f65`
- Raw samples: not recorded

## What was done

**T1 Wi-Fi loss**, filmed on a phone. Gateway on the laptop's USB (COM8, logged here), D01 on its adapter, D02 unplugged,
demo mode on. The gateway and D01 both use the iPhone hotspot (channel 6). The internet was cut with **Airplane mode** on the
iPhone, not with "Allow Others to Join": that switch keeps devices that are already connected, which is why the 13:41 try
(2026-12-07_wifi-qr) never dropped. A `state` command went to the gateway every 15 s, so the log shows wifi and pending_rows.

| Time | What the log shows |
|---|---|
| 13:58:46 | wifi=up ch=6, D01 IN_USE, pending_rows=0 |
| 13:59:00 | **wifi=DOWN**, the gateway starts scanning other channels (ch 14, 2, 5, 11, 12) |
| 13:59:02 | D01 IN_USE -> AWAY (`no_ai`: absent 10 s and no photo check is possible offline) |
| 13:59:06-12 | `[espnow] D01 cmd 1 failed after 3 retries` x3, then D01 AWAY -> **OFFLINE** (`no_reports`) |
| 13:59:15-14:00:31 | wifi=DOWN, pending_rows 2 -> 4, no node reports (rx stuck at 2614) |
| 14:00:33 | Wi-Fi back on ch 6: D01 OFFLINE -> AWAY (`back_online`), then `node_rebooted` |
| 14:00:38 | all 5 rows made during the outage reach Supabase within 5 s, with their own times (06:59:05, 06:59:15, 06:59:17, 07:00:18 UTC) |
| 14:00:42 | photo -> `person` (3.6 s), D01 AWAY -> IN_USE (`camera_sees_person`); pending_rows=0 |

## Result

Outage about 1.5 min (13:59:00-14:00:33).

| Check | Result |
|---|---|
| Rows kept while offline and uploaded after, none lost | **pass**: 5/5 rows, the room readings have no missing minute (06:57, 06:58, 06:59, 07:00) |
| Gateway rejoins Wi-Fi by itself, no reboot | **pass**: about 1.5 min after Airplane mode went on, gateway reboots 0 |
| Desk state correct again after the outage | **pass**: IN_USE 9 s after Wi-Fi returned |
| Desks keep working (sign turns) while the internet is down | **fail**: D01 went OFFLINE within 12 s |

Why the last check failed: ESP-NOW has to be on the same radio channel as the node. When the hotspot disappears, the
gateway's Wi-Fi auto-reconnect scans every channel, so it leaves channel 6 and stops hearing D01. A library would have a
fixed access point, where this happens only during a Wi-Fi outage, but the design claim "desks work without internet" holds
only while the Wi-Fi network itself stays up (internet down, Wi-Fi up was not tested). Possible fix (not done): on
disconnect, hold the radio on the last channel and retry `WiFi.begin(ssid, pass, channel)` on that channel only.

`node_rebooted` at 14:00:33: the gateway saw D01's counters restart. D01 was not on USB, so the cause is not known.
