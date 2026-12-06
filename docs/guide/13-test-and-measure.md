> Part 13 of 14 · produces: the test plan run with written results (normal, edge and failure cases), the 24 h run, the photo checks labelled, the metrics from `cloud/metrics.sql`, and one results sheet for the report · W5 (28 Nov–4 Dec)

# 13. Test and measure

The course scores this part twice: Testing and Analysis (10 points: test plan 3, metrics 4, comparison 3) and Field Testing (a continuous run of at least 24 h with data collected the whole time). Every number comes out of Supabase with SQL, not from notes taken by hand ([`strategy.md`](../strategy.md), success metrics).

| Metric | How | Target ([`strategy.md`](../strategy.md)) |
|---|---|---|
| Latency | the dashboard's "Gateway to this screen" (step 13.6) and the photo-check time (`metrics.sql` block 4a) | map ≤ 3 s, not counting the 2-minute wait |
| Packet delivery | lost `seq` numbers over the 24 h run (block 1) | ≥ 99% after retries |
| AI accuracy | the node's model against the baseline on held-out recordings (Part 11); the cloud model on your labelled photos (block 3); false releases | ≥ 80% and clearly above the baseline |
| Uptime | a `room_env` row every minute (block 2a), OFFLINE rows per desk (blocks 2b, 2c) | ≥ 99% |

The course gives 1 point per metric measured with real data and a stated method (up to 3), plus 1 point when measurements are repeated and reported with their variation (mean and min/max). Report every metric as mean, min and max where it has more than one value.

## 13.1 Feature freeze

**Do:** on **Mon 30 Nov**, stop adding features: after this, only bug fixes ([`build-plan.md`](../team/build-plan.md) G1). If you are short of time, cut in the order [`strategy.md`](../strategy.md) sets; never cut two nodes, the servo sign, the AI closed loop, the Discord warning or the 24 h run.

**Check:** everyone agrees, and both nodes and the gateway run the firmware you will measure. Note its commit.

## 13.2 Keep a test log

The photos are never stored, so the only record of what was really on a desk is what you write down. Keep one shared sheet for every test:

| Time (local) | Desk | What you did | What was really there | What the system did | Pass? |
|---|---|---|---|---|---|
| | | | | | |

Supabase stores `created_at` in UTC; Thailand is UTC+7. You need the times to match `photo_checks` rows to what was there (step 13.5).

## 13.3 Run the test plan

Run each case, then write the steps and the result into the test log. Use demo mode for the normal and edge cases where the timing doesn't matter (it is quicker), and say so in the report. The cases come from the report draft (Table 3) and [`build-plan.md`](../team/build-plan.md) G3.

### Normal use

| Done | Case | Steps | Expected |
|---|---|---|---|
| [ ] | Sit and leave | Part 9, walk-through row 1, then leave with a clear desk | IN_USE, then `empty` → FREE at once |
| [ ] | Leave with a bag | row 2 | AWAY, Discord warning at 20 (min or s), FREE at 30 with `timeout_items_left`, on the staff page |
| [ ] | Leave a clear desk | row 3 | FREE at once (`empty`) |
| [ ] | Come back | row 4 | `returned` |

### Edge cases

| Done | Case | What to record |
|---|---|---|
| [ ] | Sitting very still (reading) for several minutes | does it stay IN_USE? If presence drops, does the photo check (`camera_sees_person`) keep the desk? |
| [ ] | Someone walking behind the chair | the desk must not become IN_USE |
| [ ] | Someone at the next desk | the desk must not become IN_USE |
| [ ] | A bag on the chair, nobody seated | not IN_USE; after leaving, `items_only` |
| [ ] | Dark clothing | does it still become IN_USE? (dark cloth reflects less light into the distance sensor) |
| [ ] | Room lights on and off | does presence change? The light reading should follow the lights |
| [ ] | Coming back at minute 29 (normal times) | `returned` before the release |
| [ ] | The photo check says `empty` while a person is there | count it: this is a false release |

### Failure conditions

Do these **outside** the 24 h run.

| Done | Case | How | What the firmware does (from the code) |
|---|---|---|---|
| [ ] | Internet lost | step 9.4 | the desk rule keeps running, rows wait in RAM (`pending_rows`) and upload later with their real times; photo checks fail → `no_ai` → AWAY → released by the timer |
| [ ] | Gateway Wi-Fi lost | switch the hotspot off for a minute | the gateway keeps retrying Wi-Fi; record how long until `state` shows `wifi=up` again and the desks report |
| [ ] | Node power lost | pull a node's adapter, wait, plug it back | `-> OFFLINE (no_reports)` after 10 s; `back_online` and `node_rebooted` when it returns; the sign is set back |
| [ ] | Gateway power lost | pull the gateway's USB, plug it back | a `BOOT` row; each desk rejoins with `node_joined`, keeping the face its sign shows |
| [ ] | Sensor unplugged | power off, unplug the VL53L1X (or the radar), power on | the boot line says `tof=FAIL` (or `radar=FAIL`). Unplugged while running: the firmware has no check for a sensor that stops answering, so the node keeps sending the last reading it got. Record what the desk does; it is a limitation to discuss in the report. |
| [ ] | Wrong cloud key | put a wrong `ANTHROPIC_API_KEY`, upload, `snap 1` | `[vision] … HTTP 401` → no answer → `no_ai` → AWAY; the 30-minute rule still releases |
| [ ] | Cloud vision unavailable | mobile data off during a photo check | `[desk] D01 no photo/answer in 15 s` or `[vision] D01 -> none` → AWAY (`no_ai`) |
| [ ] | Wrong Supabase key | only if you want this case | `[supabase] … HTTP 401`; the gateway **drops** those rows (it does not keep 4xx rows), so data from that time is lost |

Put the right keys back and upload again after each key test.

**Check:**
- [ ] Every case has its steps and its result written down (pass, fail, or what happened).
- [ ] Failures you found are fixed before the 24 h run, or written up as limitations.

## 13.4 The 24-hour run

**Before:**
- [ ] Feature freeze done; final builds (Part 10) for both nodes and the gateway.
- [ ] Gateway on a **phone charger**, or on the laptop's USB if `tools/record_run.py` logs the run (then the laptop must not sleep, restart or update for 24 h); nodes on their adapters (setup C).
- [ ] The hotspot phone on its charger, mobile data on, with enough data allowance for a day.
- [ ] Demo mode **off**: `demo auto` typed, and the staff view's switch off.
- [ ] `cal 1` and `cal 2` run with the chairs empty; sign faces square.
- [ ] `state`: both desks reporting, `lost` near 0. Write down the start time.
- [ ] The Staff view open on a laptop that stays on and awake, for the latency figure (it counts only while the page stays open).

**During:**
- People use the desks normally: sit, step out, leave things, come back. Don't touch the hardware.
- Look at the dashboard now and then. Log anything unusual in the test log, with the time.
- If something breaks, note the time and what you saw; fix it only if the run cannot go on, and say so in the report.

**After (right away, so the 24-hour windows below are the run):**
- [ ] Write down the end time and the Staff view's "Gateway to this screen" numbers (step 13.6).
- [ ] Run the `metrics.sql` blocks (step 13.6) within minutes of the end.
- [ ] Export each table from Supabase's Table Editor as CSV and keep the files with the results: the free project can be paused later ([`problems.md`](../team/problems.md) F11).

**Check:** `room_env` has a row for (nearly) every minute of the 24 hours, and `link_stats` has a row every 10 minutes for each desk.

## 13.5 Label the photo checks

Every photo the cloud model looked at left a row in `photo_checks`, with the model's `answer`, the HTTP code, the time it took, and an empty `truth` column. Accuracy (block 3) uses only the rows you label.

**Do:**
1. Supabase → Table Editor → `photo_checks`.
2. For each row whose time matches an entry in your test log, type in `truth`: exactly `empty`, `person` or `items_only`.
3. Leave `truth` empty where you do not know what was there. Do not guess.

Aim for a good number of labelled photos of each kind, including the risky case: belongings left on the desk (a wrong `empty` there is a false release). Step 7.10 and Part 9 already produced labelled `snap` checks; you can add more with `snap` and a note of what was there each time. For `person` photos, sit at the desk and type `snap 1`: a check you ask for by hand always runs, even while the sensors see you, and its answer changes nothing.

## 13.6 Run the metrics, block by block

[`cloud/metrics.sql`](../../cloud/metrics.sql) holds numbered SQL blocks. Paste **one block at a time** into Supabase → SQL Editor → Run. Each looks at the last 24 hours by default (`interval '24 hours'` on its first line); change it if your window differs. Run them right after the run ends: block 2a counts minutes up to `now()`.

| Block | Gives you | For |
|---|---|---|
| **1** | per desk: batches received, lost, repeats, node restarts, `delivery_pct` | packet delivery |
| **2a** | minutes with a `room_env` row out of minutes in the window, `gateway_uptime_pct` | gateway uptime |
| **2b** | per desk: share of 10-minute `link_stats` rows where it was reporting, `desk_uptime_pct` | desk uptime |
| **2c** | every outage: when each desk went OFFLINE and how many seconds until it came back | uptime detail, failure tests |
| **3a** | labelled photos, correct, `accuracy_pct`, `false_releases` | cloud AI accuracy |
| **3b** | confusion matrix: rows = what was really there, columns = what the model said | cloud AI accuracy |
| **4a** | photo checks: count, mean / min / max time in ms, unanswered | photo-check latency |
| **4b** | (a comment) gateway → dashboard latency comes from the Staff view | latency |
| **5** | per desk: sat down, released clear desk, away with belongings, came back, Discord warnings, released with belongings left, released by timer, no AI answer | what the desk rule did |
| **6** | the room: CO₂, temperature, humidity, light and sound, mean / min / max | room summary |

Notes:
- The file's header says demo-mode rows are left out, but only block 5 filters them (`not demo`). With demo off during the 24 h run this does not matter; it does for windows that include demo tests.
- Block 4a times the answered checks only and counts the unanswered ones apart: report both.

### Latency, gateway to screen

The dashboard measures it itself: each live update is timed from the gateway's clock (in the row) to the moment it reaches the screen. Both clocks set themselves from the internet.

**Do:**
1. Open the hosted dashboard's **Staff** view and leave it open. Reloading starts the count again.
2. Make at least **20 state changes** (demo mode makes this quick: sit and leave, Part 9).
3. Read **Gateway to this screen**: Updates measured, Mean, Fastest, Slowest.

Updates that waited more than 60 s (for example rows uploaded after an outage) are left out.

What this does not cover: the 1 s batching on the node, the presence window on the gateway, and the time from the gateway's decision to the sign turning. The firmware does not timestamp the sign's move, so the repo has no method yet for "sensor → actuator" latency; if you report one, describe how you measured it.

## 13.7 The results sheet

**Do:** collect everything in one table and copy it into section 4 of [`docs/team/report-draft.md`](../team/report-draft.md) (Tables 2 and 3).

| Metric | Method (one line) | Target | Mean | Min / max | n | Met? |
|---|---|---|---|---|---|---|
| Gateway → dashboard latency | Staff view, 20+ updates | ≤ 3 s | | | | |
| Photo-check latency | `metrics.sql` 4a | (photo ≤ 2 s, answer ≤ 10 s) | | | | |
| Packet delivery D01 / D02 | `metrics.sql` 1, 24 h | ≥ 99% | | | | |
| Gateway uptime | `metrics.sql` 2a, 24 h | ≥ 99% | | | | |
| Desk uptime D01 / D02 | `metrics.sql` 2b, 24 h | ≥ 99% | | | | |
| Presence model accuracy | `ml/report.md`, held-out recordings (step 11.5) | ≥ 80% | | | | |
| Baseline accuracy (same files) | `ml/report.md`, same test windows (step 11.5) | (to beat) | | | | |
| Cloud photo-check accuracy | `metrics.sql` 3a / 3b | | | | | |
| False releases | `metrics.sql` 3a + test log | 0 | | | | |
| 1 h, two desks: lost / mix-ups | step 12.5 | 0 mix-ups | | | | |

Also keep: the two confusion matrices (model, baseline) and the cloud model's, the outage list (2c), what the desk rule did (5) and the room summary (6).

## 13.8 Compare

The Analysis and Comparison score (3 points) needs both comparisons, using your measured numbers.

**Do:**
- [ ] Against your own objectives and targets: met or not, and why (report section 5).
- [ ] Against existing systems: QR seat booking, PIR desk sensors, manual staff patrol (report section 2 lists what each knows). Use your numbers, for example how many desks the rule released with belongings left, or how often a still sitter was kept by the radar and the camera.

**Check (for the whole part):**
- [ ] Test plan run, every case written up.
- [ ] 24 h run complete, tables exported.
- [ ] Photo checks labelled; metrics blocks run; results sheet filled in.
- [ ] Comparisons written.

---

[← Part 12](12-second-node.md) · Next: [Part 14 · Deliver →](14-deliver.md)
