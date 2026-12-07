# 2026-12-07_block-a-node2

- Started: 2026-12-07T11:56:12
- Planned length: 30.0 min
- Demo mode: on
- Firmware: commit `bc4e221` with uncommitted firmware changes
- Raw samples: not recorded

## What was done

Part 2 of the 7 Dec whole-system test (part 1: `2026-12-07_block-a`). The recorder was on **D01's USB**, so
`gateway.log` here is the node's serial output (`[comm]` every 10 s); the gateway ran on its adapter and booted at
12:02:29, before the first heartbeat. Demo mode on, D02 unplugged.

| Time | Desk events (`supabase.log`) |
|---|---|
| 12:02:36 | D01 FREE -> IN_USE (seated) |
| 12:05:23-12:14:56 | 4 photo checks while seated: Claude `person`, the desk stays IN_USE |
| 12:18:56-12:21:34 | 3 leave-and-return cycles: IN_USE -> FREE (Claude `empty`) -> IN_USE (seated) |
| 12:23:18 | photo check `person`, IN_USE |

## Result

From `results.md` (12:03:30-12:23:31, 20 min): gateway uptime **100%** (no gap over 90 s; the one BOOT row is the
start of the run), D01 packet delivery **100%** (1,214 batches, 0 lost), 9 photo checks all answered (HTTP 200).
The node kept sending every second while it took photos and turned the sign (`[comm]` lines), which is the E1 evidence.
