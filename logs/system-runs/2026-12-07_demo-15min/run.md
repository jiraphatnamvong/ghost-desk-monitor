# 2026-12-07_demo-15min

- Started: 2026-12-07T14:44:28
- Planned length: 19.0 min
- Demo mode: on
- Firmware: commit `e431b28`
- Raw samples: `samples.csv` here

## What was done

Part 4 of the 7 Dec whole-system test: a **timed test** to measure the node AI against what the tester really did.
Gateway on the laptop's USB (logged here), D01 on its adapter, demo mode on. The recorder labelled every 0.1 s sample
in `gateway.log` (`log person` / `log empty` commands); `samples.csv` holds the unlabelled samples before 14:48.

| Time | Tester | Desk state |
|---|---|---|
| 14:48:00-14:51:00 | sits still, 3 min | IN_USE (2 photo checks before 14:48: `person`) |
| 14:51:00-14:53:01 | leaves | FREE at 14:51:17 (Claude `empty`) |
| 14:53:01-14:55:31 | sits ~30 s and leaves ~30 s, 3 times | IN_USE / FREE each time (14:53:26, 14:53:45, 14:54:14, 14:54:58, 14:55:11) |
| 14:55:31-14:59:36 | leaves; a bag is put on the empty desk | FREE at 14:55:57 and stays FREE |
| 14:59:00 on | walks up to the tower to stop the test (ToF about 18 cm) | IN_USE at 14:59:12; **not counted** |

## Result

AI score >= 0.5 counted as "person"; the first 10 s after each label change, the `off` gap and the last 36 s are left
out. **93.0%** of 5,695 samples right: sitting still 3 min 87.6% (1,700), empty 2 min 100% (1,110), the 30-s sits
57-100%, the final empty desk with a bag 99.5% (1,880). The desk state was right in every phase: short dips in the
score did not last long enough to change it. Gateway uptime 100%, D01 packet delivery 100% (609 batches), state change
to Supabase 0.83 s on average (11 changes, max 1.29 s), 7 photo checks all answered.
