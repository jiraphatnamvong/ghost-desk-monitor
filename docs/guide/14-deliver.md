> Part 14 of 14 · produces: the checkpoint video (Fri 20 Nov), then on Tue 8 Dec the 10-minute presentation with a live demo, and the slides, report, video link, source code and peer evaluations submitted · W3 for the checkpoint, W6 (5–8 Dec) for the rest

# 14. Deliver

Everything is submitted on MyCourseVille. Deadlines are 23:59 on the date shown. The course brief is in `docs/course-brief/` (kept local, not in Git); this part summarises what it asks for.

| When | What | Penalty if missed |
|---|---|---|
| **Fri 20 Nov 2026**, 23:59 | Checkpoint video, at most 2 minutes, showing data flowing end to end: sensor node → gateway → cloud → dashboard | −2 if missing or more than 24 h late · **submitted 20 Nov** |
| **Tue 8 Dec 2026** | 10-minute presentation including a live demo, then Q&A (book a slot in the booking sheet) | |
| **Tue 8 Dec 2026**, 23:59 | Slides, report (PDF), video link, source code + repo link, peer evaluation (each member) | none until **06:00 Wed 9 Dec**; after that −5 per day or part of a day |

## 14.1 The checkpoint video (Fri 20 Nov) · submitted

**Do:**
1. Demo mode on, so a sit / leave cycle fits.
2. Film at most 2 minutes. A shot list that covers node → gateway → cloud → dashboard:
   - [ ] the node at the desk; someone sits down
   - [ ] the gateway's Serial Monitor printing `[desk] D01 FREE -> IN_USE (seated)`, and the sign turning
   - [ ] the new row in Supabase → `desk_events`
   - [ ] the dashboard's desk turning **In use** with no reload
   - [ ] if time allows: leave with a bag → AWAY, the Discord message on a phone
3. Submit on MyCourseVille before 23:59.

**Check:** the video plays, is under 2 minutes, and shows all four layers.

## 14.2 The final video (3–5 minutes)

The course scores content (2 points) and quality (2 points).

**Do:**
- [ ] Content: the team members and the university, a short overview of the problem and the solution, the system **really working**, and the key components explained.
- [ ] Quality: clear picture and sound; uploaded to YouTube or a similar platform (an unlisted link is fine).
- [ ] Shot list: the problem (a desk held by a bag), the desk rule in demo mode (Part 9 rows 1–4), the Discord message, the dashboard (room view, a phone scanning the desk QR code, the staff view), both desks at once, the internet-down recovery, the inside of a node and the gateway box.
- [ ] Keep a copy: it is also the **backup demo video** if the live demo fails on the day (the Demonstration score is lower, but not zero).

## 14.3 The report

Start from [`docs/team/report-draft.md`](../team/report-draft.md). It already has the course's six sections; each is worth 1 point.

**Do:**
- [ ] At most **10 pages**, not counting the cover, table of contents, preface, references and appendix. Pages past 10 are not graded. PDF, English or Thai.
- [ ] 1. Introduction and problem statement.
- [ ] 2. Related work and similar solutions, **with references** (the draft lists what to find: a university seat-booking system, a commercial desk-occupancy sensor, a paper on mmWave or time-of-flight presence detection).
- [ ] 3. System design: overview diagram, sensor node, gateway, cloud, dashboard, message format. Check it against the code: the gateway → node command now also carries the gateway's IP (`gw_cmd_t` in [`protocol.h`](../../firmware/node/protocol.h), 10 bytes), the dashboard is hosted where step 8.4 put it, and the timings are the ones in [`firmware/gateway/config.h`](../../firmware/gateway/config.h).
- [ ] 4. Test results and performance metrics: the results sheet from step 13.7, with mean and min/max.
- [ ] 5. Discussion and conclusion: met the objectives or not, the comparison with existing systems (step 13.8), limitations.
- [ ] 6. Each member's role and contribution, the link to the Git repository, and the **AI tool declaration**: which tools each member used and for which parts.
- [ ] Cite the code and libraries you used from other people (the course requires it, in the report and the repository): MyLD2410, VL53L1X (Pololu), ArduinoJson, the esp32 core, NumPy and pySerial (the `ml/` training scripts), supabase-js, qrcode-generator. (Edge Impulse is no longer used since 18 Nov: the presence model is trained by our own `ml/train.py`.)
- [ ] Problem evidence: only what you really have. The desk count and survey planned in October were not done, so no numbers from them may appear ([`strategy.md`](../strategy.md)).
- [ ] Explain the E-items you claim (step 14.6) and, if E6 replaced E7, why.

## 14.4 The presentation and demo

**Do:**
- [ ] Book the slot in the booking sheet (link on MyCourseVille).
- [ ] Slides that follow the report's structure: problem → design → results.
- [ ] A demo plan: the desk rule in demo mode on one desk, the dashboard on screen, the Discord message on a phone. Say the setup out loud before you start.
- [ ] **Two full rehearsals**, each within 10 minutes, with the speaker picked at random: the examiner may pick the presenter at random.
- [ ] Bring your own hotspot: the university Wi-Fi often does not work with ESP32 boards. Bring a **spare phone set up with the same hotspot name and password**, so no board needs re-flashing if you switch.
- [ ] Bring: both nodes, the gateway, their adapters and charger, the printed desk cards, the backup video on a laptop.

On the day, before you present:
- [ ] Hotspot on, mobile data on; both nodes linked (LEDs on), `state` shows both desks.
- [ ] Dashboard says **Live**; demo mode switched on from the staff view; the desks free.
- [ ] `cal` done for each chair in the room you present in, and a quick sit test.

## 14.5 Q&A: every member explains their own part

Each member is asked about their own part; code you cannot explain may get no credit. Prepare one page per role:

| Role | Must explain | Where in the repo |
|---|---|---|
| System Architect & Integration | the block diagram, the message format (`node_batch_t` 211 bytes with the node's `ai_score`, `gw_cmd_t` 10 bytes, version 3, `seq`), why the node scores presence but never decides, the desk rule and its timers, multiple nodes by `node_id` | [`protocol.h`](../../firmware/gateway/protocol.h), [`desk.cpp`](../../firmware/gateway/desk.cpp), [`check-protocol.sh`](../../firmware/check-protocol.sh) |
| Embedded Dev, Sensor Node | the five FreeRTOS tasks, their priorities and queues (E1); the radar's OUT-pin interrupt, the semaphore and the early send (E2); the servo pulse timeout (M7); the power design (capacitor, wire 11); the photo upload | [`node.ino`](../../firmware/node/node.ino), [`config.h`](../../firmware/node/config.h), [`pins.h`](../../firmware/node/pins.h) |
| AI & Vision | the dataset and how it was split (whole recordings), the 39 features and the 39 → 8 → 1 network on the node, why it runs on the node, the baseline rule, the comparison in `ml/report.md`; the photo-check prompt and its three fixed answers; false releases | Part 11, [`ml/`](../../ml), [`presence_ai.h`](../../firmware/node/presence_ai.h), [`desk.cpp`](../../firmware/gateway/desk.cpp) (`classify`, `classifyBaseline`), [`cloud.cpp`](../../firmware/gateway/cloud.cpp) |
| Embedded Dev, Gateway & Cloud | ESP-NOW acknowledgement and up to 3 retries both ways, counting lost and repeated batches, the RAM buffer and catching up after an outage (E4); HTTPS to Supabase, Discord and Claude, secrets kept out of Git, the anon key and row-level security (E5); the room sensors; OTA (E6) | [`cloud.cpp`](../../firmware/gateway/cloud.cpp), [`room.cpp`](../../firmware/gateway/room.cpp), [`gateway.ino`](../../firmware/gateway/gateway.ino), [`schema.sql`](../../cloud/schema.sql) |
| UI/UX Dashboard + PM & Test Lead | the dashboard views and live updates, how latency is measured, the QR cards, the Discord channel and its invite; the test plan, the metrics SQL, the results and the timeline | [`dashboard/`](../../dashboard), [`metrics.sql`](../../cloud/metrics.sql), Part 13 |

Practice by asking each other "why", "what happens if" and "show me in the code": for example, what happens when the internet drops during a photo check (step 9.4), or what stops two nodes from being mixed up (step 12.3).

## 14.6 Final checklist: M1–M8 and the E-items

Each missing M-item costs 2 points. Tick where each one is shown.

| Done | Item | How this project meets it | Shown in |
|---|---|---|---|
| [ ] | **M1** ≥ 5 sensor types, ≥ 2 on the node, ≥ 2 on the gateway | node: LD2410, VL53L1X, OV3660 camera (counts as a sensor type per the course FAQ) · gateway: SCD41, BH1750, MAX4466 = 6 types | demo, dashboard room readings, report §3 |
| [ ] | **M2** ≥ 1 actuator | the TD-7120MG servo turning the prism sign | demo |
| [x] | **M3** node → gateway | ESP-NOW, one batch a second (`state` shows `rx`) | demo, report §3 |
| [x] | **M4** AI in a closed loop | the photo check decides FREE / AWAY, which turns the sign; plus the presence model if E7 | demo (Part 9 rows 2–3), report; `items_only` → AWAY in the [5 Dec aim-check log](../../logs/device-tests/2026-12-05_node-tower_aim-check.txt) |
| [x] | **M5** raw data to the cloud, with a dashboard | Supabase tables; the hosted dashboard | demo, report |
| [x] | **M6** notifications | the Discord webhook message at 20 minutes away (20 s in demo mode) | demo (a phone); `[discord] webhook HTTP 200` in the [5 Dec aim-check log](../../logs/device-tests/2026-12-05_node-tower_aim-check.txt) |
| [x] | **M7** safety rules | the servo stops driving 0.9 s after each move (`SERVO_HOLD_MS`), the prism's over-rotation stop pin; no mains, no batteries | report, Q&A |
| [ ] | **M8** Git repository, reachable from the internet, commits from every member | the submission repo (step 14.7) | repo link |

E-items: each worth 2 points (1 if it only partly works or cannot be fully explained), at most 5 counted (10 points). Each counts only if demonstrated and explained.

| Done | Item | How | Shown in |
|---|---|---|---|
| [ ] | **E1** RTOS | five FreeRTOS tasks on the node with reasoned priorities, linked by queues, a mutex and a semaphore | code walk-through, report |
| [ ] | **E2** Interrupts | the LD2410 OUT pin's interrupt gives a semaphore; the radar task takes it and the batch goes out at once | code, `out_edges` in the node's `[comm]` line |
| [ ] | **E4** Reliable communication | acknowledgement and up to 3 retries both ways; RAM buffer of up to 300 rows while the internet is down | the internet-down test (step 9.4), packet delivery (block 1) |
| [ ] | **E5** Security | HTTPS to Supabase, Discord and the Claude API; keys only in `secrets.h` and `config.js`, never committed; anon key with row-level security | code, `git log`, Q&A |
| [x] | **E7** On-device AI | each node runs its own presence model (39 features → 8 → 1 network); ≥ 80 % on held-out recordings, and better than the baseline on a person sitting still for a long time (on short recordings both score 100 %, see Part 11.5) | node `status` (`presence AI: …% sure`), gateway `state` (`(node AI)`), `ml/report.md`, [live test 5 Dec, 39/39](../../logs/device-tests/2026-12-05_node-ai_live-test.txt) |
| [ ] | **E6** OTA (if it replaces E7, or as a spare) | ArduinoOTA on both boards, password-protected | a live upload over Wi-Fi (step 11.6) |

## 14.7 The submission repo

There are two repos ([`README.md`](../../README.md#two-repos-dev-and-submission)):

| Repo | Who sees it | What goes there |
|---|---|---|
| `ghost-desk-monitor-dev` (this one) | the team | all day-to-day work |
| `ghost-desk-monitor` | the professor | each member commits **their own** finished part |

**Never push the dev repo's `main` to the submission repo.** Its history stays clean so each member's contributions are readable: the course's individual score uses the Git history (and the peer evaluation).

**Do (each member, for their own files):**
1. Once: add the submission repo as a second remote and give it its own branch:
   ```bash
   git remote add submit https://github.com/jiraphatnamvong/ghost-desk-monitor.git
   git fetch submit
   git switch -c submit --track submit/main
   ```
2. To move a finished file across: `git switch submit`, then `git checkout main -- path/to/file`, then commit it there as your own work, and push with `git push submit submit:main`.
3. Run `git status` first every time, to see which branch you are on.

**Check before the deadline:**
- [ ] Every member has commits in the submission repo (M8).
- [ ] The submission repo opens from the internet for someone outside the team.
- [ ] No `secrets.h`, no `config.js`, no keys, tokens or Wi-Fi passwords anywhere in it or its history. If one ever got in: rotate that key (step 3.5).
- [ ] The source-code archive is made from the submission repo, plus its link.

## 14.8 Submit

The final deck is in [`presentation/`](../../presentation): `ghost-desk-final.pdf` (Thai, 13 slides, about 7 min with a live demo) and `script.md` (English and Thai script). The 8 Dec slot is a 7-minute talk with the demo.

By **23:59 Tue 8 Dec 2026** on MyCourseVille:
- [ ] 1. Presentation slides
- [ ] 2. Final report (PDF, ≤ 10 pages)
- [ ] 3. The video link (3–5 minutes)
- [ ] 4. Source code: an archive plus the Git repository link
- [ ] 5. Peer evaluation: **each member submits their own**

Then:
- [ ] Return anything borrowed, in working order (the current plan borrows nothing from the course, but check).
- [ ] Tick the last boxes in the [guide's progress checklist](README.md#progress-checklist).

---

[← Part 13](13-test-and-measure.md) · [Guide home](README.md) · [Troubleshooting](troubleshooting.md)
