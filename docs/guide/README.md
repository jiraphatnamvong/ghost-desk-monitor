> Start here · the whole path from an empty table to a finished, measured, presented project · read in 10 minutes

# Ghost-Desk Monitor: the build guide

This guide takes the team from a box of parts to the finished project: two desk nodes and a gateway that decide by themselves whether a library desk is really in use, a live dashboard, measured results, and everything the course asks you to hand in. Follow the parts in order. Each part ends with something you can check, so you always know whether you are done.

It replaces the old 60-step `docs/wiring/WIRING.md`. The wire numbers are the same; the step numbers are not.

## What you end up with

| Piece | What it is | Where it is built |
|---|---|---|
| Desk node D01 and D02 | FireBeetle 2 ESP32-S3 with its OV3660 camera, LD2410 radar, VL53L1X distance sensor, and a TD-7120MG servo turning a three-face sign (IN USE · AWAY · FREE). It senses and acts but never decides. | Parts 4, 5, 7, 10, 12 |
| Gateway | Waveshare ESP32-S3-DEV-KIT-N8R8 with SCD41 (CO₂), BH1750 (light) and MAX4466 (sound). It runs the desk rule for every desk, asks the cloud about a desk photo, uploads to Supabase and posts warnings to Discord. | Parts 6, 7, 10 |
| Cloud | Supabase (database and live updates), a Discord webhook for the warnings, the Claude API for the photo check | Part 3 |
| Dashboard | One web page: room map, a page per desk for the QR code, a staff view with the demo switch, printable desk cards | Part 8 |
| AI | Two AIs: each node runs its own small presence model, trained with `ml/` (E7), or the E6 over-the-air update fallback; the gateway runs the cloud photo check (Claude API) and makes every decision | Parts 7, 11 |
| Results | A 24-hour run, failure tests and four metrics from real data | Part 13 |
| Hand-ins | Checkpoint video (Fri 20 Nov), then presentation with live demo, final video, report, source code and peer evaluation (Tue 8 Dec) | Part 14 |

How the desk rule works, the architecture and the points plan are in [`docs/strategy.md`](../strategy.md). This guide is the how-to.

## The whole path

Times are for one person doing the part for the first time. "In parallel" means two people can work at the same time without waiting for each other. Roles are the ones in [`docs/strategy.md`](../strategy.md#roles).

| Part | What it produces | Time | Who · in parallel with | Target (strategy.md) |
|---|---|---|---|---|
| [1. Parts and tools](01-parts-and-tools.md) | Every part checked and photographed, the meter ready | ~1 h | PM & Test Lead · with 2 and 3 | done before wiring |
| [2. Software](02-software.md) | A laptop that compiles and uploads both sketches; `secrets.h` files made | ~1 h | Everyone, on their own laptop · with 1 | done before wiring |
| [3. Cloud and hotspot](03-cloud.md) | The hotspot, Supabase tables, Discord warnings channel everyone joins, Claude API key, keys filled in | ~1–1.5 h | Gateway & Cloud, Dashboard & PM · with 4–6 | before Part 7 |
| [4. Soldering](04-soldering.md) | Headers on every board, the radar on its adapter, a DC jack with leads | ~1–1.5 h | Node dev · with 3 | before Part 5 |
| [5. Wire the node](05-wire-the-node.md) | Desk node D01 wired on its breadboard, every wire checked | ~1.5–2 h | Node dev · with 6 | before Part 7 |
| [6. Wire the gateway](06-wire-the-gateway.md) | The gateway and its three room sensors wired, all on 3.3 V | ~1 h | Gateway & Cloud · with 5 | before Part 7 |
| [7. Flash and first run](07-flash-and-first-run.md) | Both boards running the real firmware and linked, sign positions saved, power proven, chair calibrated, first photo check | ~2–3 h | Node dev + Gateway & Cloud together | W3, by Fri 20 Nov |
| [8. Dashboard](08-dashboard.md) | The dashboard hosted online, desk cards printed | ~1 h | Dashboard & PM · with 4–7 once Part 3 is done | W3, by Fri 20 Nov |
| [9. The desk rule](09-desk-rule.md) | The full sit / leave / warn / release cycle proven in demo mode, the internet-down test passed, thresholds tuned | ~1–2 h | Architect | W3, by Fri 20 Nov |
| [10. Final build](10-final-build.md) | The node tower aimed at the chair, the prism sign, the breadboard made travel-safe, the gateway in its box | several sessions | Node dev (nodes), Gateway & Cloud (gateway box) · with 12 | W4, by Fri 27 Nov |
| [11. AI model](11-ai-model.md) | A labelled dataset recorded on the finished tower, the node's own presence model compared with the baseline, or the E6 fallback | spread over days | AI & Vision · with 12 | gate was Fri 13 Nov (see 11.6) |
| [12. Second node](12-second-node.md) | Desk D02 working beside D01 for 1 h with no mix-ups | ~2–3 h + the 1 h run | Node dev · with 10 and 11 | Fri 27 Nov |
| [13. Test and measure](13-test-and-measure.md) | Test plan run, 24 h run, metrics from `cloud/metrics.sql`, results sheet | W5 | PM & Test Lead, everyone helps | freeze Mon 30 Nov, done Fri 4 Dec |
| [14. Deliver](14-deliver.md) | Checkpoint video; presentation, final video, report, source code, peer evaluation | W3 (checkpoint), W6 | PM & Test Lead; everyone for Q&A | Fri 20 Nov · Tue 8 Dec 23:59 |
| [Troubleshooting](troubleshooting.md) | Symptom → cause → fix for everything above | when needed | anyone | |

**Status 6 Dec 2026:** the dates in the last column have passed. Remaining plan: 6 Dec the still-sit evaluation, gateway box and the start of the 24 h run; 7 Dec metrics, robustness tests, the two-node test and filming; 8 Dec a 5-minute AI check in the presentation room, the talk and the submission by 23:59. Boxes below that are still empty are not checked yet (Parts 1, 3, 9 and 13 have no tick evidence on file), not necessarily not done.

The final build (Part 10) comes before the AI model (Part 11) on purpose: the AI learns what the sensors see from one exact spot, so the tower must be built and aimed before you record, and must not move afterwards.

## Progress checklist

Tick these in this file as the team finishes them (`- [ ]` → `- [x]`), and commit, so whoever picks up next knows where you are.

**Bench**
- [ ] 1 · All parts on the table, photographed, meter working
- [x] 2 · `python firmware/flash.py node --check` and `... gateway --check` both compile
- [ ] 3 · Supabase tables made, Discord channel joined by everyone, all keys in `secrets.h` and `config.js`
- [x] 4 · Headers soldered, LD2410 on its adapter, DC jack + lug found and marked
- [x] 5 · Node D01 wired, rails do not beep, every wire ticked on the map
- [x] 6 · Gateway wired, 3.2–3.4 V on its rails, every wire ticked on the map

**Running**
- [x] 7 · Node boot line says `camera=ok tof=ok radar=ok`
- [x] 7 · Gateway linked: `[espnow] D01 is …`, node LED on, `lost` near 0 after 5 min
- [x] 7 · Sign faces saved with `set`, soak passed on USB and on the adapter alone
- [x] 7 · `cal 1` saved, first `snap 1` answered correctly
- [x] 8 · Dashboard hosted (https://ghost-desk-monitor.vercel.app); desk cards: the print pack is in `docs/desk-setup/print/`, tick when printed
- [ ] 9 · Every row of the demo walk-through ticked, internet-down test passed
- [x] 14.1 · Checkpoint video submitted (Fri 20 Nov, 23:59): done

**Complete**
- [ ] 10 · Node towers and gateway box built, each moved and set up again (partly done 6 Dec: both towers built, gateway box planned 6–7 Dec)
- [x] 11 · Model trained on recordings made on the finished tower, on the nodes, `USE_NODE_AI 1` and the gateway re-flashed, compared with the baseline in `ml/report.md` (done 5 Dec, live test 39/39; the 5-minute sit-still evaluation is planned 6 Dec)
- [ ] 12 · D01 and D02 together for 1 h with no mix-ups (D02 flashed 6 Dec; link to the gateway not tested yet)
- [ ] 13 · Feature freeze, failure tests written up, 24 h run done, metrics recorded
- [ ] 14 · Presentation rehearsed twice; slides, report, video, code and peer evaluations submitted (Tue 8 Dec, 23:59)

## How each step is written

Every step has the same parts:

- **Do:** the actions, one at a time.
- **Check:** what you should see. Do not go on until it is true. Where the firmware prints something, the guide quotes it exactly; `…` stands for a number or address that differs on your bench, and `<…>` for your own value.
- **If it fails:** the usual causes, most likely first. The full list is in [troubleshooting.md](troubleshooting.md).

Things to tick are checkbox lists (`- [ ]`). Steps are numbered by part (step 7.4 is in Part 7), and other parts point at them by that number.

The Serial Monitor is always **115200 baud** with line ending **New Line** (Part 2). "Type `state`" means: type it in the Serial Monitor's input box and press Enter.

## Safety rules, short form

The full rules, with the reasons, are in [Part 5](05-wire-the-node.md#51-safety-rules). Read them before you touch a wire.

1. **Never USB and wire 11 at the same time.** Wire 11 (FireBeetle VCC → + rail) is the only link between USB and the adapter. USB plugged into the FireBeetle means wire 11 is out.
2. **Wire with the power off.** Unplug USB and the adapter before adding or moving any wire.
3. **5 V only for three things:** LD2410 VCC, servo red, FireBeetle VCC. The VL53L1X and everything on the gateway use 3.3 V.
4. **The capacitor has a direction:** stripe and short leg = −.
5. **All grounds are joined** on the − rail.
6. **Hot or smelling?** Unplug everything first, then look.

The course's own safety rule that applies here (M7): a moving part must be able to stop safely. The servo stops driving 0.9 s after each move (`SERVO_HOLD_MS` in [`firmware/node/config.h`](../../firmware/node/config.h)), and the final prism gets a toothpick pin-and-post stop (step 10.2).

## Where to get help

1. [troubleshooting.md](troubleshooting.md): look up the exact line the Serial Monitor printed.
2. A part reports FAIL at start-up: run that part's one-device test, [`firmware/device-tests/README.md`](../../firmware/device-tests/README.md) (Part 7 says when).
3. Still stuck: copy the whole Serial Monitor output from the `[boot]` line down and send it to the team chat, with a photo of the bench.
4. A problem that will take more than a day: add it to [`docs/team/problems.md`](../team/problems.md) (its last section says how).

Where things live: firmware in [`firmware/`](../../firmware), database in [`cloud/`](../../cloud), dashboard in [`dashboard/`](../../dashboard), wiring diagrams in [`docs/wiring/png/`](../wiring/png) (SVG versions in `docs/wiring/svg/`), parts in [`docs/team/equipment.md`](../team/equipment.md), team plan in [`docs/team/build-plan.md`](../team/build-plan.md), Git workflow in the repo [`README.md`](../../README.md).

---

Next: [Part 1 · Parts and tools →](01-parts-and-tools.md)
