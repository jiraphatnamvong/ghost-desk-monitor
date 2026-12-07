# 2026-12-06_8h

- Started: 2026-12-06T23:17:17
- Ended: 2026-12-07T07:17:20
- Planned length: 480.0 min (ends about 07:17 on 7 Dec)
- Demo mode: as set in Supabase
- Firmware: commit `5d17078` (the boards run the same code as `b5bf41f`; only a comment changed since)
- Raw samples: `logs/raw/2026-12-06_8h/samples.csv` (not in git)

## What was done

- **Why 8 h:** team decision on 6 Dec. A 24 h run started at 21:14 was stopped at 22:57 and deleted; this 8 h run replaces it.
  The brief's Field Testing level 2 asks for at least 24 h, so this run counts as level 1 (see the report, §4).
- Setup: D01 tower at its desk, `tof_empty` = 1396 mm (`cal 1` on 5 Dec). Node AI on (`USE_NODE_AI` 1).
- D02 **off** for this run; it shows OFFLINE the whole time, so leave it out of the desk uptime.
- Gateway on the laptop's USB (COM8), logged by this script; laptop on its charger, lid open (on AC it never sleeps).
  Hotspot: iPhone, channel 6.
- Demo mode off. Normal timers: seated 60 s, away 2 min, warning 20 min, release 30 min.
- **Found just before this run (22:57–23:17):** with the gateway on the laptop's USB but no program reading COM8, the
  gateway stalled: D01 went OFFLINE (`no_reports`), 1151 batches were lost and the desk stayed FREE while someone sat
  there. Likely cause: the ESP32-S3's USB serial waits for a reader on every print. Not part of this run's numbers;
  the fix is in `docs/team/plan-7-dec.md`.
- Planned overnight: work at D01 for about 15 min, then leave a bag on the chair and go to sleep (the full ghost-desk
  cycle with real timers, F3/D3). Expected: AWAY at 2 min, Discord warning at 20 min, FREE (`timeout_items_left`) at 30 min.

Events during the run (time, what was done, what the system did):

| Time | Desk | What was done | What was really there | What the system did | Pass? |
|---|---|---|---|---|---|
| 23:17 | D01 | Recorder started while seated | person | FREE → IN_USE (`seated`) at 23:17:20 | ✅ |
| 23:34 | D01 | Stepped away briefly, came back | person away, things on the desk | IN_USE → AWAY (`items_only`), back to IN_USE 23:35 (`returned`) | ✅ |
| 23:40 | D01 | Stepped away (no bag yet) | not known | IN_USE → AWAY (`items_only`), photo 16.7 kB; node rebooted 23:40:13 | ❓ |
| 23:45 | D01 | Still away, no bag | empty (as remembered) | 5-min recheck, lights on → `empty` → FREE | ✅ |
| 23:57 | D01 | Came back to the desk | person | FREE → IN_USE (`seated`) | ✅ |
| 00:00 | D01 | Left again, no bag | empty (as remembered) | photo 12.1 kB (lights on) → `empty` → FREE | ✅ |
| 00:02 | D01 | Came back to the desk | person | FREE → IN_USE (`seated`) | ✅ |
| 00:05 | D01 | Left, lights off; bag put on the chair some time after midnight | not known (bag maybe) | photo 11.0 kB (dark) → `empty` → FREE | ❓ |
| 04:15 | D01 | Nobody at the desk (asleep in the bed beside it) | bag on the chair, no person | FREE → IN_USE (`seated`) and stayed IN_USE to the end (3 h 02 min) | ❌ |

Truth from the team member at the desk (7 Dec, from memory): they came back at 23:34, 23:57 and 00:02; the bag went on
the chair only after midnight (exact time not known); the bed is next to the desk. So the planned bag cycle (AWAY →
warning → release) was never really tested: the desk was already FREE when the bag was left, and a bag alone does not
move a FREE desk.

## Result

From `python tools/run_metrics.py logs/system-runs/2026-12-06_8h --nodes 1` (07:52, 7 Dec) and the raw samples.

| Metric | Value | Note |
|---|---|---|
| Covered | 7.99 h of 8 h | |
| Gateway uptime | **100.00%** | 479 room_env rows, no gap over 90 s, 0 restarts |
| D01 packet delivery (tool) | 96.164% | 28853 received, 1151 lost |
| D01 packet delivery, run only | **100.00%** | all 1151 lost batches are in the first window (23:15–23:25): the stall *before* the run, counted when the gateway resumed at 23:17. Windows 2–48: 28333 received, 0 lost |
| D01 online windows | 48/48 | |
| Node reboots | 1 | 23:40:13, 10 s after a photo; two ESP-NOW commands failed first (`cmd 1 failed after 3 retries`) |
| State change → Supabase | 1008 ms mean (271–1437, n = 11) | upper bound, logger polls every 2 s |
| Cloud photo check | 3376 ms mean (2802–3926, n = 5), 5/5 HTTP 200 | answers: empty 3, items_only 2 |
| SCD41 shots with no reading | 240 | about every 2nd shot; last good value kept |
| Room | CO2 467 ppm, 21.5 °C, RH 75–98 %, lux 1–72 | lights off after about midnight |

### Finding: false IN_USE from 04:15 to 07:17 (ToF failure)

- The radar saw an empty desk all night: after 04:15 its gate energies match the empty hours (move ≈ 10, still ≈ 10;
  seated at 23:17 the still gates read 75–100).
- The ToF did not. From about 01:00 its reading crept down (median 1355 mm → 477 mm) and its share of `0 mm`
  (no reading) grew: 1% at 01:00, 12% at 03:50, 29% at 04:10, 100% from 06:00.
- The node AI scored that as a person (mean 83% at 04:10, 100% from 04:50), so the desk went IN_USE at 04:15 and stayed.
- **Root cause (checked by scoring the real model, 7 Dec):** the *share of missing ToF readings* (feature 36) flips
  the model, not the distance. In the training data almost every reading was valid, so this feature's mean is 0.998
  and its σ only 0.0068. 10% missing readings become −14σ, 30% become −44σ, and that outweighs every radar feature.
  An empty-desk radar window from 00:30 with the ToF at the true empty distance (1396 mm) scores:

  | Missing ToF readings | 0% | 5% | 10% | 30% | 60% |
  |---|---|---|---|---|---|
  | Model score (person) | 0.1% | 0.4% | 8.7% | 92.8% | 100% |

  The same row at 1150 mm (the drifted distance at 04:15) gives 0.3 / 3.8 / 3.8 / 85.9 / 100%, so the distance itself
  barely matters. (Script: standardised features from `ml/train.py`, weights from `presence_model.h`.)
- **Fixed 7 Dec (commit `d9e530d`):** `ml/train.py` gives each training window 2 copies with 5–100 % of the ToF
  readings set to 0 (same label) and floors every σ at 0.02. Held-out accuracy stays 100 %, still-sit 100 % vs
  baseline 52 %. Replaying this whole night through the new model: 0 false 60-s "seated" runs (old model: 6), all
  3 real sits still caught. Probe: empty radar + 100 % missing ToF → 1.9 %; seated radar + 100 % missing → 100 %.
- Also in `d9e530d`: a stale ToF reading becomes 0 and a stale radar frame becomes zeros after 1 s (the new model
  scores both as "no person"), and the gateway's `Serial.setTxTimeoutMs(0)`.
- On the board (08:20–08:36): seated 96–100 %, 0 % within 5 s of leaving; with the gateway back, IN_USE at 08:31:20
  and AWAY (absent 123 s) at 08:35:02. Not done: the gateway radar guard, and a repeat long run.
- The bag is not what the ToF saw: a bag in the beam would make a sudden step, but after 00:03 the reading sat at
  1355 mm (the empty level) and then fell smoothly over six hours, with no step at any time.
- Why the sensor drifted is not known. Room RH stayed about 88–91% while it drifted, so humidity does not explain the
  timing well. Not tested.

### Good result: the radar ignored a sleeping person next to the desk

- The bed is beside the desk and someone slept there all night. The radar's energies stayed at the empty level, so the
  radar did not count them as a person at the desk. The false IN_USE came from the ToF alone (above).
