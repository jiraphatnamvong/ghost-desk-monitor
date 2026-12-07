# 2026-12-07_d02-demo

- Started: 2026-12-07T10:40:36
- Ended: 2026-12-07T11:10:40
- Planned length: 30.0 min
- Demo mode: on
- Firmware: commit `fc34d9f`
- Raw samples: not recorded

## What was done

Gateway on the laptop's USB (logged here), D01 on its adapter, D02 on until 10:52 then unplugged. Demo mode on
(seated 5 s, photo at 10 s, Discord 20 s, FREE 30 s), except 11:03-11:07 (`demo off`, normal timers).

| Time | Test | What happened | Result |
|---|---|---|---|
| 10:40-10:52 | D02 in demo mode | D02 IN_USE the whole time (AI 0.99-1.00, Claude `person` on every photo). D02 runs D01's model at another table; nobody checked whether someone was really there | not judged |
| 10:49:03-10:49:20 | D01 full cycle (before A1) | AWAY `items_only` -> `warning_sent` 8 s later -> FREE `timeout_items_left` | pass |
| 10:53:44-10:54:04 | **A1** bag left on the desk | photo 13.5 kB, Claude `items_only` in 2.7 s -> AWAY; Discord HTTP 200 at 10:53:55; FREE `timeout_items_left` at 10:54:04 | **pass** |
| 10:55:44-10:55:47 | **A2** clear desk (F4) | Claude `empty` in 3.0 s -> IN_USE -> FREE at once, no AWAY, no Discord | **pass** |
| 10:57:09-10:57:16 | (during A3) | gateway's SET_SIGN to D01 failed twice, then `node_rebooted`: D01 restarted once as the sign was about to turn (cause unknown: servo brownout or a bumped cable). Recovered by itself in about 7 s, state kept | note |
| 10:58:08-10:58:22 | **A3** come back (F5) | AWAY at 13 s, Discord at 20 s, back to IN_USE at 10:58:22 via `camera_sees_person` (the demo window AWAY -> Discord is only 7 s). Redo dropped by the tester; F5 was shown on 6 Dec (`returned` at 20:54:04) | end state right |
| 11:06 | finding | with the bag on the desk in front of the tower, ToF read 406 mm (100 % valid) and the radar saw movement within 1.5 m: AI 100 % "seated" with nobody in the chair. A bag in the ToF's path looks like a person | limit found |

## Result

A1 and A2 pass; A3 ended in the right state but via the camera; one D01 restart (10:57); bag-in-front-of-ToF limit found.
