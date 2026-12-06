# Ghost-Desk Monitor: strategy

Updated 6 Dec 2026. Earlier changes: on 18 Nov 2026 the presence AI moved from the gateway to the nodes (see Architecture and E7); on 22 Nov the physical build became a node tower on its breadboard (guide Parts 10 and 11); on 5 Dec the node AI was retrained on the D01 tower and the gateway started using it; on 6 Dec the AI numbers were made fair (see E7). Replaces the 28 Oct 2026 strategy session, which still described an AMG8833 thermal sensor and an image model on the node.

## TL;DR

- We build a desk sign that knows whether a library seat is really in use: a sensor node per desk (radar, distance sensor, camera, a servo-turned three-face sign), one gateway that makes every decision, and Supabase with a web room map.
- Unlike QR seat booking, it checks presence at the desk and acts by itself: a Discord warning at 20 minutes away, release at 30, or release at once when a photo shows a clear desk. No booking, no check-in, no app.
- Course target: about 64 of 70 points, with no −2 penalty on M1–M8.
- Dates: proposal Fri 30 Oct (submitted), checkpoint video Fri 20 Nov, presentation and final submission Tue 8 Dec 2026.
- Now (6 Dec): feature freeze has passed. Both node towers are built; the node AI is retrained on D01 and the gateway uses it (live test 39/39 on 5 Dec); the away loop with a real Discord warning ran on 5 Dec. Left: the 24 h run (starts tonight), metrics, robustness tests, the two-node test, then the talk and submission on Tue 8 Dec (by 23:59).

## Goal and key results

Goal: near-full marks in every section, no −2 penalty, and every member can explain their own part.

| Key result | How we check | By (status 6 Dec) |
|---|---|---|
| M1–M8 all met | Weekly check against the grading checklist | Fri 27 Nov (see grading.md for the status) |
| Two real nodes (D01, D02) at once | Gateway and dashboard keep the two desks apart for 1 h | Fri 27 Nov, missed; D02 flashed 6 Dec, the two-node test is planned 7 Dec |
| E1, E2, E4, E5, E7 working and explained | Demo, and each owner answers Q&A on their item | Mon 30 Nov (feature freeze, passed; E7 done 5 Dec) |
| Four metrics measured with repeats | mean / min / max from Supabase data | Fri 4 Dec, missed; to measure 7 Dec |
| 24 h continuous run | Supabase rows cover the whole window | Fri 4 Dec, missed; starts 6 Dec, ends 7 Dec evening |
| Every milestone on time | Checkpoint and final submitted before 23:59 | 20 Nov, 8 Dec |

## Problem and users

During exams, library desks are held with bags and books while their owners are away for a long time. Students who need a seat walk around and find nothing free, and staff have neither the data nor the time to check every desk.

- **Seat seekers** want to see at a glance which desks are really free.
- **Desk users** who step out want to keep the desk if they come back in time, and a warning before they lose it.
- **Library staff** want to know which desks hold abandoned belongings, and how crowded and noisy the room is.

The evidence is anecdotal: what team members see in university libraries. The desk count and survey planned in October were not done, so no numbers from them may appear in the proposal, report or slides.

QR booking systems only know that a desk was booked. Ghost-Desk checks that someone is actually sitting there, and a photo check tells a clear desk from one held with belongings.

## Solution

### The desk rule

The gateway runs this rule for every desk (`firmware/gateway/config.h`, `desk.cpp`):

| When | What happens |
|---|---|
| Someone seen for 60 s without a break | IN_USE; the sign turns to IN USE |
| Nobody for 2 min | The node takes one photo and the cloud model answers: `empty` → FREE at once, `items_only` → AWAY, `person` → stays IN_USE, no answer within 15 s → AWAY |
| While AWAY | Someone comes back → IN_USE; a new photo every 5 min (`empty` → FREE) |
| Nobody for 20 min | Discord message naming the desk (everyone in the warnings channel sees it) |
| Nobody for 30 min | FREE; the desk goes on the staff page if items were left |
| No data from the node for 10 s | OFFLINE; the sign keeps its face |

Demo mode (a switch in Supabase, or `demo on` on Serial) shortens these to 5 s, 10 s, 20 s and 30 s so a full cycle fits in a short video. If the cloud model never answers, the plain 30-minute rule still runs.

### Architecture

- **Node, one per desk (D01, D02).** FireBeetle 2 ESP32-S3 with OV3660 camera, HLK-LD2410 radar in engineering mode, VL53L1X aimed at the seat, TD-7120MG 270° servo turning a three-face prism. It senses and acts but never decides: it samples 10 times a second, and every second runs its own small presence model on the last 5 s (39 features → 8 → 1 neural network, 0–100 % "someone is seated") and sends one 211-byte `node_batch_t` (protocol v3, with that `ai_score`) over ESP-NOW. On `CMD_SNAP` it posts one VGA JPEG to the gateway over HTTP on the same hotspot.
- **Gateway.** Waveshare ESP32-S3-DEV-KIT-N8R8 with SCD41 (CO₂), BH1750 (light) and MAX4466 (relative sound level). It takes each node's presence score (and falls back to its own if-else baseline from radar energy and seat distance when a node sends none, or when `USE_NODE_AI` is 0; it has been 1 since 5 Dec), runs the desk rule, sends the photo to the Claude API, uploads to Supabase over HTTPS (up to 300 rows held in RAM while offline) and posts the Discord warnings itself.
- **Cloud.** Supabase only: Postgres, REST and Realtime, tables `desk_events`, `room_env` and `settings`, row-level security, no Edge Functions. One HTML + supabase-js page shows the room map, the staff page and the demo switch. A QR code on each desk opens that desk's read-only status and an invite to the Discord warnings channel. Warnings go through a Discord webhook: the plan was a LINE Official Account until 18 Nov 2026, but a webhook needs no Official Account, has no monthly message quota and is one URL. The cost: most Thai students check LINE more often than Discord.

So both boards run AI: the node the presence model, the gateway the Claude photo check, and the gateway still makes every decision. Until 18 Nov 2026 the plan was an Edge Impulse model on the gateway (allowed by FAQ 4); it moved to the node because a model next to its sensors is the clearest on-device AI, our own `ml/` scripts need no Edge Impulse account or export, and the same features in C and Python were checked to give identical scores (94 windows of real data).

Photos are taken only at decision points, go from the node to the gateway to the cloud model, and are never stored. Everything builds with Arduino IDE 2 and esp32 core 3.3.x, as in the labs.

### Minimum requirements and E-items

M1 has six sensor types (node: LD2410, VL53L1X, camera; gateway: SCD41, BH1750, MAX4466; the camera counts under FAQ 6). M2 is the servo sign, M3 ESP-NOW, M4 the photo verdict that decides release plus the presence model, M5 Supabase and the dashboard, M6 the Discord warning, M7 the servo pulse stopping 0.9 s after each move, M8 commits from all five members.

| Item | How we earn it |
|---|---|
| E1 RTOS | Five FreeRTOS tasks on the node (radar, ToF, comm, sign, camera) linked by queues |
| E2 Interrupts | The LD2410 OUT pin's ISR gives a semaphore; the radar task takes it and has the comm task send the batch at once instead of waiting for the 1 s tick |
| E4 Reliable comm | ESP-NOW acknowledgement and up to 3 retries both ways; RAM buffer and catch-up when the internet drops |
| E5 Security | HTTPS to Supabase, Discord and the Claude API; keys in `secrets.h`, never committed |
| E7 On-device AI | A small neural network on each node from LD2410 + VL53L1X data (`ml/`, `presence_ai.h`; on the MCU next to the sensors), at least 80 % on held-out recordings and clearly above the if-else baseline. **Done 5 Dec:** retrained on two rounds recorded on the D01 tower (14 recordings, one person, one day); 100 % on 434 held-out windows (ml/report.md); live test on a new session 39/39 (`logs/device-tests/2026-12-05_node-ai_live-test.txt`); the gateway uses the node's score. Fair comparison (team decision 6 Dec): the earlier "model 100 % vs baseline 56.2 %" and the 19 Nov "93.7 % vs 72.6 %" are withdrawn, because the baseline was scored with a wrong empty-chair distance (700 mm; the tower's real value is 1396 mm). With 1396 mm the baseline also scores 100 % on the short held-out recordings. The model is better for a person who sits still for a long time: the baseline reads only radar gates 0–1, which the LD2410 reports as 0 when still (problems.md P3), so it loses a still person after about 50 s (5 Dec aim check), while the node AI held a still person at 100 % for 60 s (5 Dec live test). A 5-minute sit-still recording (`ml/data/eval/`, 6 Dec) measures both on the same data: node AI 100 % vs baseline 52 % (baseline first wrong at 59 s) |
| E6 OTA (backup) | Replaces E7 if the model does not beat the baseline; `python firmware/flash.py node --ota` (or `gateway --ota`) is ready |

## Must-haves and what we cut first

Never cut: two real nodes, the servo sign, the AI closed loop, the Discord warning, the 24 h run, and every M1–M8 item.

If we run late, cut in this order (the first item goes first):

1. The session with real users (a stretch goal, worth +1 in Field Testing).
2. Noise alerts for a quiet zone; keep only the sound level on the staff page.
3. The history page on the dashboard.
4. E6 OTA as a spare, once E7 has passed.
5. The drawn room map; fall back to a plain list of desks and their state.

## Timeline

| Week | Dates | Goal | Done when |
|---|---|---|---|
| W2 | ends Fri 13 Nov | AI gate, order node #2 | The node's model reaches ≥ 80% on held-out recordings and clearly beats the baseline, otherwise E6 replaces E7. FireBeetle #2 (PO-5) is ordered once board #1 passes C1, C2, C4 and C6 (radar data, distance, servo without a reset, photo reaches the gateway) |
| W3 | 14–20 Nov | Real data end to end | Sitting and leaving at a real desk writes correct `desk_events` rows and changes the room map. **Checkpoint video** (≤ 2 min, node → gateway → cloud → dashboard) submitted Fri 20 Nov (done) |
| W4 | 21–27 Nov | Feature complete | Both node towers built; node AI re-recorded on D01 and retrained (5 Dec). Not done in W4: the 1 h two-node run (D02 flashed only on 6 Dec) and the gateway box (size B, planned 6–7 Dec) |
| W5 | 28 Nov–4 Dec | Test and measure | **Feature freeze Mon 30 Nov** (passed). The 24 h run and the four metrics slipped to 6–7 Dec |
| W6 | 5–8 Dec | Deliver | Plan below. **Present and submit everything by Tue 8 Dec 23:59** |

Plan for 6–8 Dec:

| Day | What |
|---|---|
| Sun 6 Dec | Still-sit evaluation recording (5 min, `ml/data/eval/`); buy the gateway box (size B parcel box); start the 24 h run tonight |
| Mon 7 Dec | Metrics (latency, packet delivery, uptime); robustness tests (hotspot off, node unplugged, gateway power cut); two-node test with D02; film the clips; the 24 h run ends in the evening |
| Tue 8 Dec | The presentation room is not D01's desk: carry D01 there and run a 5-minute live AI check (seated 60 s, empty, walking past); if it fails, record one round there and retrain. Talk (7 min with demo), then submit by 23:59 |

## Where the points come from (target ~64/70)

| Section | Max | Aim | Comes from |
|---|---:|---:|---|
| I Problem | 5 | 5 | Problem statement and users; the 2 evidence points need a real desk count or survey, still not done |
| II Architecture | 5 | 5 | Diagram, message format, desk rule on the gateway, two real nodes |
| II′ Depth | 10 | 10 | E1, E2, E4, E5, E7 (E6 as backup) |
| III Implementation | 20 | 17 | Functionality 7, Field 2 (+1 with real users), Robustness 3, Build 2, UX 3 |
| IV Testing | 10 | 9 | Test plan 3, metrics 4, comparison 2 |
| V Presentation | 10 | 9 | Clear story, live demo in demo mode, individual Q&A |
| VI Video and report | 10 | 9 | Video 4, report 5 |
| **Total** | **70** | **~64** | |

Penalties to avoid: −2 for each missed M1–M8 item, −2 for a late checkpoint video, −5 a day for a late final (none before 06:00 Wednesday).

## Top risks

| Risk | Mitigation |
|---|---|
| The presence model does not beat the if-else baseline | Claim E6 OTA instead of E7; the baseline keeps presence working and the photo verdict still closes the AI loop (M4) |
| The cloud model says `empty` while items are on the desk (false release) | Limit the answer to the three labels; run 20 photo checks with different desk contents; count false releases in the 24 h run; ask again with a second photo before releasing (not in the firmware yet) |
| The internet or the Claude API is down | 15 s timeout, then the plain 30-minute rule; presence runs on the nodes and the gateway without internet; upload rows wait in the RAM buffer |
| A node resets when the servo moves | 5 V 2 A adapter per desk, 1000 µF capacitor at the servo, shared ground; the node's `soak` power check on the adapter before the build |
| Network: campus Wi-Fi is unusable, ESP-NOW must share the hotspot's channel, client isolation blocks photos | Phone hotspot for development and demo; the node follows the gateway's channel; turn client isolation off or switch phones |
| The live demo fails, or the model does not hold in the presentation room | PO-5 delivered 22 Nov; demo mode, a spare hotspot, a backup demo video; a 5-minute AI check in the room on 8 Dec, and one recorded round there with a retrain if it fails |

## Success metrics

| Metric | How we measure | Aim |
|---|---|---|
| Latency | Timestamps from the gateway's state change to the sign turning and the map updating; 20 repeats, mean / min / max. The photo check (photo ≤ 2 s, answer ≤ 10 s) is timed separately | Map ≤ 3 s, not counting the 2 min wait |
| Packet delivery | Missing `seq` numbers over the 24 h run (`rx` and `lost` in the gateway's `state` command) | ≥ 99% after retries |
| AI accuracy | The node's model against the if-else baseline on held-out recordings (split by recording, confusion matrix, both in `ml/report.md`); cloud model on our own photos; false releases in the 24 h run | ≥ 80% and clearly above the baseline |
| Uptime | A `room_env` row every minute from the gateway and OFFLINE rows per node over the 24 h run | ≥ 99% |

All four come out of Supabase with SQL, not from notes taken by hand. The report compares them with our own targets and with QR booking and PIR desk sensors, using our measured numbers.

## Roles

Member names are in [report-draft.md](team/report-draft.md) (section 6); the AI & Vision owner is จิรภัทร นามวงศ์, who is also System Architect & Integration. Each owner answers Q&A on their part, and everyone commits their own code (M8).

| Role | Owns |
|---|---|
| System Architect & Integration | Block diagram, `protocol.h`, the desk rule, end-to-end integration, the demo |
| Embedded Dev, Sensor Node | Node firmware (E1, E2), radar, ToF and servo, both node towers |
| AI & Vision (จิรภัทร นามวงศ์, also System Architect & Integration) | Training data, the node's presence model and its comparison with the baseline (E7, `ml/`), the cloud photo check |
| Embedded Dev, Gateway & Cloud | ESP-NOW and the upload buffer (E4), TLS and secrets (E5), Supabase, Discord, room sensors, gateway box |
| UI/UX Dashboard + PM & Test Lead | Dashboard and QR, Discord channel, test plan, metrics, timeline, checkpoint video, report |

## Where the details live

- [`team/`](team/): [grading.md](team/grading.md) (rubric status), [build-plan.md](team/build-plan.md) (steps and done-when tests), [problems.md](team/problems.md) (open problems and risks), [equipment.md](team/equipment.md) (parts and budget), [report-draft.md](team/report-draft.md)
- [team/order-list.md](team/order-list.md): purchase orders and payments; PO-5 and PO-8 delivered 22 Nov; PO-7 (build materials) and PO-9 (3rd breadboard) both bought, amount, date and payer to fill in
- [guide/](guide/README.md): the build guide, from nothing to done · [wiring/](wiring/): the wiring diagrams
- [../dashboard/](../dashboard/): the live dashboard · [../cloud/metrics.sql](../cloud/metrics.sql): the report's numbers
- [PRODUCT.md](../PRODUCT.md): product summary and principles
