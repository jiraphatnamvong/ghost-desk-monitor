# 2026-12-07_block-a

- Started: 2026-12-07T11:10:46
- Planned length: 45.0 min
- Demo mode: on
- Firmware: commit `fc34d9f`
- Raw samples: not recorded

## What was done

Continues an earlier D02 demo log, not kept here (that logger ended at 11:10 and switched demo off; this one switched it back on at
11:10:56). Gateway on the laptop's USB, D01 on its adapter, D02 unplugged. The tester did not note a start time per
edge case; the rows below are matched to the desk's state changes.

| Time | Test | What happened | Result |
|---|---|---|---|
| 11:10:32 | A3 try | bag placed beside the tower, outside the camera's view: Claude `empty` -> FREE | bag out of view |
| 11:12:50-11:13:06 | A3 (came back late) | AWAY `items_only`, Discord at 11:13:02, back to IN_USE at 11:13:06 via `camera_sees_person` | end state right |
| 11:14:53-11:16:38 | **K1** walk behind the chair · **K2** stand beside the desk · **K3** bag on the chair | stayed FREE for 1 min 45 s, no IN_USE | **pass** |
| 11:16:38 | **K4** sit in a dark jacket | FREE -> IN_USE `seated` | **pass** |
| 11:16:38-11:17:01 | **K5** lights off 10 s, then on, while seated | stayed IN_USE until the tester left (11:17:15 `empty` -> FREE). `room_env` lux is saved once a minute (71-79), so the 10 s blackout is not in the data | **pass** (desk) · lux not captured |
| about 11:29-11:43 | **A5** seated; ToF power (wire 6) out 30 s, then radar power (wire 4) out 30 s; times not noted | the node AI dropped to "nobody" each time, the gateway took a photo, Claude answered `person` and the desk stayed IN_USE (`camera_sees_person`, 10 photos 11:29-11:43). After the tester left: `items_only`/`empty` -> FREE, no false IN_USE | **pass** (via the camera) |
| 11:48 | A5 recovery | radar works again (still energy 100 at gates 2-5). **ToF does not**: 0 valid readings in 60 samples after wire 6 went back. `tofTask` never re-initialises the VL53L1X, so it stays dead until the node restarts | weakness confirmed |

## Result

Part 1 of the 7 Dec whole-system test (39 min of heartbeats). From `results.md`: gateway uptime **100%**, 0 restarts;
D01 packet delivery **100%** (2,535 batches, 0 lost); state change to Supabase **1.08 s** on average (34 changes, max
3.19 s, the one change over 3 s); 29 photo checks, all answered (person 20, empty 6, items_only 3). Every edge case
above ended in the right desk state; the one fault found (the ToF stays dead after its power comes back) was fixed
in `node.ino` the same day (`tofTask` sets the sensor up again after 5 s with no reading).
