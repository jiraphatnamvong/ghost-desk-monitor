> Part 11 of 14 · produces: a labelled dataset from your own desk, the node's own presence model (E7) compared with the if-else baseline in `ml/report.md`, or the E6 fallback demonstrated · spread over several days

# 11. The AI model

The project has two AI pieces, one on each board:

| AI | Where it runs | What it decides | Status in the repo |
|---|---|---|---|
| Presence model | on **each desk node** (FireBeetle 2 ESP32-S3), next to its sensors (E7) | how sure it is that someone is seated (0–100 %), every second, from the last 5 s of the radar's 9 + 9 energies and the seat distance | retrained on 5 Dec on recordings made on the D01 tower and running on the node; live test 39/39. The gateway uses its score when `USE_NODE_AI` is 1 (**1 since 5 Dec**) and falls back to the if-else baseline otherwise |
| Photo check | Claude API, called by the gateway | `empty` / `person` / `items_only` at decision time | working (step 7.10) |

The gateway still makes every decision (the desk rule, Part 9); it only takes the presence score from the node.

The photo check alone already closes the loop for M4 (its answer releases a desk or keeps it AWAY). The presence model is what earns E7, and only if it clearly beats the baseline: **≥ 80% on held-out recordings and clearly above the baseline** ([`docs/strategy.md`](../strategy.md)). Fixed thresholds and if-else rules do not count as AI in the course brief, which is exactly why the baseline is the bar to beat.

> **The plan changed on 18 Nov 2026.** Until then this part trained an Edge Impulse model and ran it on the gateway. It now runs on the node, trained by our own short Python script, for three reasons: no Edge Impulse account or export step, the model sits on the MCU right next to the sensors (the clearest reading of E7; the course FAQ 4 also allowed the gateway), and the same features are written in C and in Python and checked against each other (identical scores on 94 windows of real data).

**How the model works.** Every second the node takes the last 5 s of samples (50 at 10 Hz) and turns them into 39 numbers ("features"): for each of the 9 radar gates, the mean and the spread of the moving energy and of the still energy (36), plus three for the distance sensor (the share of valid readings, their median and their spread). A tiny neural network (39 inputs → 8 ReLU → 1 sigmoid, about 330 weights) turns those into one score: how sure it is that someone is seated. The score travels to the gateway in every batch (`ai_score`, protocol v3; 255 = no model yet or not 5 s of data). The gateway calls a desk seated when the score is at least `NODE_AI_PERSON_PCT` (50) in [`firmware/gateway/config.h`](../../firmware/gateway/config.h).

| File | What it does |
|---|---|
| [`ml/record.py`](../../ml/record.py) | records labelled data through the gateway's `log` command into `ml/data/` |
| [`ml/train.py`](../../ml/train.py) | trains the network, tests it on whole recordings it never saw, compares it with the baseline, writes `firmware/node/presence_model.h` and `ml/report.md` |
| [`firmware/node/presence_ai.h`](../../firmware/node/presence_ai.h) | the same 39 features and the network in C, run on the node |
| [`ml/README.md`](../../ml/README.md) | the short version of this part |

**Where it stands (18 Nov):** a **bench v0 model** is on the node, trained on 4 short recordings cut from system test run 2 (sitting / away). Model and baseline both score 100 % on that one-session data, so it proves the pipeline works end to end, **not** the accuracy. The real numbers need the recordings below, made at the mounted desk.

**Update 19 Nov (history):** the first desk recordings (empty chair, sitting, typing, leaning, someone walking past) gave **93.7 %** for the model against **72.6 %** for the baseline (recall 82 % against 21 %), tested on the last 30 % of each recording of one session, so optimistic. **Update 22 Nov:** the node was moved afterwards and the model read 0 % at its new spot, so the gateway was set to the baseline (`USE_NODE_AI 0` in [`firmware/gateway/config.h`](../../firmware/gateway/config.h)). Those 19 Nov numbers are withdrawn, see the 5 Dec update below.

**Update 5 Dec:** the node AI was retrained on two rounds recorded on the D01 tower: 14 recordings, person A, one day (7 situations × 2 rounds, see the plan below). On 434 held-out windows (whole recordings the model never saw) it scores 100 % (202 TP / 0 FP / 0 FN / 232 TN). A live test on a new session passed 39/39 ([log](../../logs/device-tests/2026-12-05_node-ai_live-test.txt)): seated still 100 % for 60 s, empty 0 %, walking past 0 %. `USE_NODE_AI` is 1 in `firmware/gateway/config.h` since 5 Dec, so the gateway decides from the node's score; the if-else baseline is the fallback. The limits: one person, one day, one desk. **Fair comparison (team decision 6 Dec):** the earlier "model 100 % vs baseline 56.2 %" is withdrawn, because `ml/train.py` scored the baseline with an empty-chair distance of 700 mm, while the tower's real `cal` value is 1396 mm. With 1396 mm the baseline also scores 100 % on the short held-out recordings. Where the model is better is a person who sits still for a long time: the baseline reads only radar gates 0–1, which the LD2410 reports as 0 when still ([problems.md](../team/problems.md) P3), so it loses a still person after about 50 s (5 Dec aim check), while the node AI held a still person at 100 % for 60 s. A 5-minute sit-still recording in `ml/data/eval/` (long evaluation recordings, never trained on) that measures both on the same data is planned for 6 Dec; its numbers are to fill in.

**8 Dec:** the presentation room is not D01's desk. Carry D01 there and run a 5-minute live AI check (seated 60 s, empty, walking past). If it fails, record one round there and retrain.

**Before you record anything:** the node must sit in its real position, on the node tower, turned toward the chair with the radar and the distance sensor facing a seated chest (step [10.1](10-final-build.md#101-build-the-tower-and-aim-it)). Data recorded from a different position does not describe the real desk. Do not move the tower after recording.

## 11.1 Record data

`ml/record.py` sends `log <label>` to the gateway, keeps the CSV lines it prints (10 a second), sends `log off` at the end and saves the file in `ml/data/`.

**Do:**
1. Once per laptop: install Python 3.10+ and run `python -m pip install numpy pyserial`.
2. Only **one node** powered while you record: the log prints rows from every node, all with the same label. Keep the gateway on USB, and **close Arduino IDE's Serial Monitor** (only one program can hold the port).
3. Run one recording, for example
   ```
   python ml/record.py person sitting --who A
   ```
   It counts down 5 s, then records for 2 minutes (`--seconds 90` for less). Every 10 s it prints how many samples it has and the node's current score. At the end:
   ```
   saved 1200 samples (120 s) to ml/data/person_sitting_A_2026-11-20_1.csv
   ```
4. Repeat for each situation in the plan below, with `empty` and `nearby` as the label says. The first word is the label (`person`, `empty` or `nearby`), the second is one word for the situation, `--who` is a letter for the person.

**If it fails:** `Can't tell which port is the gateway`: unplug the node from the laptop, or pass `--port COMx`. `No samples arrived`: the node is not linked; check the gateway's `state` lists D01.

Each file name already says label, situation, who, date and number. Keep `ml/data/` in the repo, so everyone trains on the same files.

### Recording plan

Record each situation **at least 3 times, on different days, with different people and different shirt colours** (done so far: 2 rounds, person A, one day, 5 Dec; a third round on another day or with a second person was replaced by the 5-minute sit-still evaluation) (dark clothes reflect less light into the distance sensor).

| Done | Situation | Command |
|---|---|---|
| [x] | sitting still and reading | `python ml/record.py person sitting` |
| [x] | typing | `python ml/record.py person typing` |
| [x] | leaning back | `python ml/record.py person leaning` |
| [x] | empty chair | `python ml/record.py empty chair` |
| [x] | bag or jacket on the chair | `python ml/record.py empty bag` |
| [x] | someone at the next desk | `python ml/record.py nearby nextdesk` |
| [x] | someone walking past | `python ml/record.py nearby walking` |

Ticked = 2 rounds recorded on the D01 tower, person A, 5 Dec (`ml/data/*_A_2026-12-05_*.csv`).

`empty` and `nearby` both mean "nobody in this chair"; the model only has to output how sure it is of `person`.

## 11.2 Train and read the report

**Do:**
1. `python ml/train.py`. It prints three lines, for example
   ```
   trained 2026-11-20 on 21 recordings: … training windows, … test windows (held out by recording)
   test accuracy: model 91.2% vs if-else baseline 78.4%
   model precision 93.0%, recall 88.5% (person = positive)
   ```
   and writes `firmware/node/presence_model.h` (the weights, as C) and `ml/report.md` (the numbers). `--dry-run` writes only the report.
2. Open `ml/report.md`.

What it does: cuts every recording into 5 s windows (a new one every second), **holds out about a third of the recordings of each label** for testing (whole files the model never saw in training), trains the network, then scores the model and the if-else baseline on the same test windows.

**Check:**
- [ ] The report's test set says "whole recordings the model never saw". If it says "the last 30 % of each recording (optimistic)", some label has fewer than 2 recordings: record more.
- [ ] The Recordings table lists every file, and every label has at least one file marked `test`.
- [ ] Training accuracy is not far above test accuracy. A big gap means the model learned those exact recordings, not the situation: record more people and days.

Why whole recordings: seconds next to each other in one recording are nearly identical, so a random split puts almost the same window in training and in testing and overstates accuracy.

## 11.3 Flash the node

The model is compiled into the node's firmware, so a new model means a new upload.

**Do:** `python firmware/flash.py node` (USB), or `python firmware/flash.py node --ota` over Wi-Fi once OTA is set up (step 11.6). With two nodes, flash both: each runs its own copy.

**Check:** on the node's Serial Monitor, type `status`. After 5 s it prints
```
[status] presence AI: 87% sure someone is seated
```

## 11.4 Check it on the gateway

**Do:**
1. Switch the score on: set `#define USE_NODE_AI 1` in [`firmware/gateway/config.h`](../../firmware/gateway/config.h) and `python firmware/flash.py gateway`. While it is 0 the gateway ignores every node score and its boot line says `[desk] presence: the if-else baseline (USE_NODE_AI is 0)`.
2. Gateway boot line:
   ```
   [desk] presence: the node's own AI model when it sends a score, else the if-else baseline
   ```
3. Type `state`. The desk line shows where the score came from: `score=0.87 (node AI)`, or `score=… (baseline)` when the node sent no score.
4. Sit, leave, put a bag on the chair: `score=` follows within a few seconds.
4. In Supabase, `desk_events.presence` holds the score at every state change. `log` lines now end with an `ai` column (the node's score, 255 = none).

**If it fails:**
- `(baseline)` all the time: `USE_NODE_AI` is still 0 in the gateway's `config.h` (step 11.4, then flash the gateway); or the node's `status` says `no model yet` (no `presence_model.h`: run `ml/train.py` and flash the node), or the node was flashed before the model existed (flash it again).
- The desk disappears or shows `OFFLINE` after flashing only one board: the node and gateway run different protocol versions (v3 added `ai_score`), and the gateway silently drops batches of the wrong version or size. Flash **both** from the same checkout.
- `waiting for 5 s of samples` that never ends: the node is not sampling; check `radar=` and `tof=` in its `status`.
- The score is wrong for one situation (for example high for a bag): record more of that situation, retrain, flash.

## 11.5 Compare with the baseline

The report needs both numbers on the **same** held-out recordings ([`strategy.md`](../strategy.md), success metrics). `ml/report.md` already does this: the baseline is the gateway's `classifyBaseline()` rule, run in Python on exactly the test windows the model sees.

**Report these numbers** (copy them from `ml/report.md` into the results sheet, Part 13):
- **Accuracy** of the model and of the baseline: the share of test windows called right.
- **Precision (person)**: of the windows called "seated", how many really were. Low precision = desks held for nobody.
- **Recall (person)**: of the windows where someone sat, how many were caught. Low recall = a seated person's desk marked empty.
- **Confusion matrix** (TP / FP / FN / TN) for both.
- How many recordings, people and days the test set has (from the Recordings table).

Two things to know about the baseline column: it uses the starting thresholds at the top of `train.py` (`STILL_ON` 25, `MOVE_ON` 30, `TOF_DROP` 150) and an empty-chair distance that must match your `cal` value. `train.py` now uses the D01 tower's **1396 mm** (`cal 1` on 5 Dec); it used 700 mm before, which judged the baseline unfairly. Pass your own value with `--tof-empty <mm>`, and change the constants in `train.py` if you tuned `config.h`.

**Live check:** repeat walk-through rows 1–4 of [step 9.3](09-desk-rule.md#93-the-walk-through) and watch `state` (`score=… (node AI)`).

**Check:**
- [ ] Model accuracy ≥ 80% and clearly above the baseline on the same files → claim **E7**. Write both confusion matrices into the results sheet (Part 13).
- [ ] Otherwise → step 11.6.

[`build-plan.md`](../team/build-plan.md) step D3 also asks for inference within 100 ms and an hour without a crash. The network is a few hundred multiply-adds per second, well under 1 ms on the ESP32-S3; the firmware does not print the time. An hour without a crash shows as no new `BOOT` row for that node or the gateway (`node_id` 0) in `desk_events` during that hour, and again over the 24 h run.

## 11.6 The fallback: E6 (updates over Wi-Fi) instead of E7

[`docs/strategy.md`](../strategy.md) set the E7 gate at Fri 13 Nov: if the model does not clearly beat the baseline, the team claims **E6 OTA** instead. What that means:

- Presence keeps running on the if-else baseline (or the node's score, if it is good enough to keep). The system works exactly as in Part 9.
- M4 is still met: the cloud photo check decides releases (closed loop).
- E6 is earned by **demonstrating a firmware update over the air** and explaining how it works (report and Q&A).
- The course counts at most 5 E-items. Strategy also lists E6 as a spare once E7 has passed, so the OTA demo is worth preparing either way. A new model is also a good OTA demo: retrain, then `flash.py node --ota`.

Both firmwares have it (ArduinoOTA). It is on only when `secrets.h` defines `OTA_PASSWORD` (step 2.5).

**Do:**
1. Check the board's boot line: `[ota] ready: Arduino IDE -> Tools -> Port -> ghost-desk-gateway (network port)` on the gateway, `ghost-desk-d01` / `ghost-desk-d02` on the nodes. If it says `[ota] off (…)`, add `#define OTA_PASSWORD "…"` to that board's `secrets.h` and upload once **over USB** (the first upload after adding the password must be over USB).
2. Put the laptop on the **same hotspot** as the boards.
3. Make a small visible change to the sketch (or retrain the model).
4. Upload over Wi-Fi: `python firmware/flash.py node --ota` (or `gateway --ota`). It reads the password from that sketch's `secrets.h`. If the board's name does not resolve, give its IP: `--ota 172.20.10.13`. (Arduino IDE also works: **Tools → Port** → the network port named after the board → **Upload**, type the password.)

**Check:** if the board's USB Serial Monitor is open, it prints `[ota] update starting: don't unplug`, then `[ota] update done, restarting`, and the board restarts running the new sketch (the change is visible).

**If it fails:** `[ota] update failed, error … (wrong password?)`: the password does not match the board's `OTA_PASSWORD`. `OTA upload failed` from `flash.py`, or the network port does not appear: the laptop is on a different network, the hotspot isolates its devices (step 3.1), or the name does not resolve (pass the IP). `No OTA_PASSWORD in …`: add it to that sketch's `secrets.h`.

**Check (for the whole part):**
- [x] The recording plan is complete, every file in `ml/data/` (2 rounds, 5 Dec).
- [x] The node runs the trained model (`status`, `state` shows `(node AI)`) and `ml/report.md` compares it with the baseline on the same files, **or** E6 is chosen and an over-the-air update has been demonstrated.
- [ ] The decision and both sets of numbers are written down for the report (the sit-still evaluation numbers are to fill in).

---

[← Part 10](10-final-build.md) · Next: [Part 12 · Second node →](12-second-node.md)
