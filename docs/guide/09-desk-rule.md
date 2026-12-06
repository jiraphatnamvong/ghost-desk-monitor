> Part 9 of 14 · produces: the whole desk rule proven in demo mode (sit, away, Discord warning, release, return, power loss, gateway restart), the internet-down test passed, presence thresholds tuned · about 1–2 h

# 9. The desk rule

The gateway runs one copy of the desk rule per desk ([`firmware/gateway/desk.cpp`](../../firmware/gateway/desk.cpp), times in [`config.h`](../../firmware/gateway/config.h)). Demo mode shortens the times so a whole cycle fits in a minute; the logic is the same.

## 9.1 What the rule does

| When | Normal | Demo | What happens |
|---|---|---|---|
| Someone seen without a break | 60 s | 5 s | FREE → **IN_USE**, sign turns to IN USE |
| Nobody seen | 2 min | 10 s | one photo goes to the cloud: `empty` → **FREE** at once · `items_only` → **AWAY** · `person` → stays IN_USE (the camera beats the sensors) · no answer → **AWAY** |
| While AWAY | every 5 min | every 10 s | another photo: `empty` → FREE, `person` → IN_USE |
| While AWAY, someone seen for | 5 s | 5 s | → **IN_USE** (a passer-by is not a return) |
| Nobody seen, while AWAY | 20 min | 20 s | one **Discord** message naming the desk |
| Nobody seen, while AWAY | 30 min | 30 s | → **FREE**; listed on the staff page if belongings were left |
| No data from the node | 10 s | 10 s | **OFFLINE**; the sign keeps its face |
| No photo or answer | 15 s | 15 s | treated as no answer |

The "nobody" times all count from the moment the desk last saw someone. If the cloud never answers, the plain 30-minute rule still runs, so the system works without the internet's AI.

Every change prints one line on the gateway, `[desk] D01 <old> -> <new> (<reason>)`, and becomes one row in Supabase's `desk_events`.

## 9.2 Set up the walk-through

**Do:**
1. Node D01 in setup C (adapter only, wire 11 in), linked to the gateway (LED on).
2. Gateway on the laptop, Serial Monitor open.
3. The dashboard's room view open on a screen, and the staff view in another tab.
4. Everyone's phone with Discord open on the warnings channel.
5. Desk clear, chair empty. Type `demo on` on the gateway: it prints `[cmd] demo on`, and `state` shows `demo=on`. (Or use the staff view's switch; then the gateway prints `[settings] demo_mode -> on`.)

## 9.3 The walk-through

Act out each row. Wait for each row to finish before the next. Times are seconds after you sit or leave; the photo check itself adds a few seconds.

| Done | You do | Gateway Serial Monitor | Sign | Dashboard |
|---|---|---|---|---|
| [ ] | **1.** Sit down and stay 10 s | `[desk] D01 FREE -> IN_USE (seated)` | turns to IN USE | D01 **In use**, "Someone is here · since …" |
| [ ] | **2.** Put a bag on the desk, get up and walk out of the radar's view. Stay away. | at ~10 s: `[desk] D01 photo requested`, `[photo] D01 … bytes`, `[vision] D01 -> items_only`, `[desk] D01 IN_USE -> AWAY (items_only)` | turns to AWAY | **Away**, "belongings on the desk", "released in …" |
| | (row 2 continued) | at ~20 s: `[desk] D01 AWAY -> AWAY (warning_sent)`, then `[discord] webhook HTTP 200`. Another photo check may run; it changes nothing while the bag is there. | stays AWAY | "Discord warning sent" · **every phone gets the Discord message** (below) |
| | (row 2 continued) | at ~30 s: `[desk] D01 AWAY -> FREE (timeout_items_left)` | turns to FREE | **Free**, "Released … · belongings left on it" · staff view: "D01 released at … with belongings still on it (demo)" |
| [ ] | **3.** Take the bag away. Sit until IN_USE, then leave with everything (clear desk) | at ~10 s: photo, `[vision] D01 -> empty`, `[desk] D01 IN_USE -> FREE (empty)` | turns to FREE at once | **Free**, "Free since …" |
| [ ] | **4.** Sit until IN_USE, leave a bag, walk away. When it says AWAY (~13 s), come back and sit, before the 20 s warning | about 5 s after the gateway sees you again: `[desk] D01 AWAY -> IN_USE (returned)` | back to IN USE | **In use** |
| [ ] | **5.** While D01 is IN_USE, pull the node's adapter out. Wait 15 s, then plug it back in. | after 10 s: `[desk] D01 IN_USE -> OFFLINE (no_reports)` · after plugging in: `[desk] D01 OFFLINE -> IN_USE (back_online)`, `[desk] D01 IN_USE -> IN_USE (node_rebooted)` | keeps its face while off; on restart it goes to FREE, then the gateway turns it back | **No signal**, staff view: "D01 silent since …: check its adapter"; then back to its state |
| [ ] | **6.** Sit until IN_USE and stay. Press **RST** on the gateway. | the gateway boots again, then `[espnow] D01 is …`, `[desk] D01 IN_USE -> IN_USE (node_joined)` | does not move | D01 stays **In use** |

Row 6 shows that a gateway restart keeps each desk's state: on first contact the gateway trusts the face the sign already shows.

The Discord message is in Thai, starts with a ⚠️ and names the desk. In demo mode it reads like:
```
⚠️ โต๊ะ D01: ไม่มีคนนั่งมา 20 วินาที แล้ว ถ้ายังไม่กลับ ระบบจะปล่อยโต๊ะให้คนอื่นในอีก 10 วินาที
```
("Desk D01: nobody has sat here for 20 seconds; if you don't come back, the desk is released to someone else in 10 seconds.") With normal times it says 20 นาที and 10 นาที (minutes). The numbers can be a second off in demo mode.

**Check:**
- [ ] Every row ticked.
- [ ] Each `[desk]` line also appears as a row in Supabase → Table Editor → `desk_events`, with `demo` = true.
- [ ] Each photo check left a row in `photo_checks`. Write down what was really on the desk for each (you label them in Part 13).

**When you are done:** type `demo auto` (it prints `[cmd] demo follows Supabase settings`) and make sure the staff view's switch is **off**. Leaving demo on by accident spoils the 24 h run.

**If it fails:**
- Sitting does not become IN_USE, or an empty chair does: step 9.5.
- No `[photo]` or no answer: step 7.10's table.
- No Discord notification but `[discord] webhook HTTP 200`: the message is in the channel, but that phone has not joined the server or has the channel muted (step 3.3). `[discord] webhook HTTP 401` or `404`, then `[discord] check DISCORD_WEBHOOK_URL in secrets.h`: the URL is wrong or the webhook was deleted.
- The dashboard does not change: check it says **Live**; then Part 8.

## 9.4 The internet-down test

The gateway keeps the desk rule running without the internet and keeps up to 300 rows in RAM until it can upload them (E4). Each row carries the time it really happened, from the gateway's own clock (set from the internet at start-up).

**Do:**
1. Demo mode on (step 9.2). Type `state` and note `pending_rows` (normally 0).
2. On the hotspot phone, turn **mobile data off** for 5 minutes. Keep the hotspot itself on.
3. During those 5 minutes: sit and leave a couple of times, once with a bag. Type `state` now and then.
4. Turn mobile data back on.

**Check, while it is off:**
- [ ] `state` shows `pending_rows` growing.
- [ ] The sign still follows you: the desk rule runs on the gateway.
- [ ] A photo check gets no answer (`[vision] D01 -> none`, or `[desk] D01 no photo/answer in 15 s`), so leaving goes `IN_USE -> AWAY (no_ai)` and then, 30 s after you left, `AWAY -> FREE (timeout)`. This is the no-AI fallback.
- Lines like `[supabase] … HTTP -1` (a negative code means no connection) are expected now. A Discord warning that cannot be sent within 2 minutes is dropped on purpose: `[discord] warning waited too long (internet down?): dropped, its times would be wrong`.

**Check, after it is back on:**
- [ ] Within a minute, `pending_rows` drops to 0.
- [ ] The missing rows appear in `desk_events` with the times they really happened, and the dashboard catches up by itself.

**If it fails:** `pending_rows` stays high after the internet is back: check `[supabase]` lines for an HTTP error code (troubleshooting). Do not test with a wrong Supabase key: a 401 or 403 makes the gateway **drop** rows instead of keeping them (it treats any 4xx except 429 as a bad row), so those rows are lost.

Type `demo auto` when done.

## 9.5 Tune the presence thresholds

Presence comes from the node's own AI model (Part 11) whenever the node sends a score and `USE_NODE_AI` is 1 in [`config.h`](../../firmware/gateway/config.h); `state` then shows `score=… (node AI)` and the thresholds below are not used. `USE_NODE_AI` has been 1 since 5 Dec 2026 (the model was retrained on the D01 tower); set it to 0 and these thresholds decide instead. When a node sends no score (no model on it yet, or less than 5 s of samples), the gateway falls back to the if-else baseline in `classifyBaseline()` in [`desk.cpp`](../../firmware/gateway/desk.cpp), and `state` shows `(baseline)`. The baseline is also the bar the model must beat. Over the last 5 s (50 samples):

- **radar on:** the mean still energy of the two nearest range gates (0 to 1.5 m from the radar) is at least `STILL_ENERGY_ON`, **or** their mean moving energy is at least `MOVE_ENERGY_ON`;
- **distance on:** the median seat distance is at least `TOF_DROP_MM` closer than the empty chair (`cal`);
- **someone is seated** when radar on **and** distance on. If the distance sensor gives no valid reading for most of the window, the radar alone decides.

A bag on the chair fails the radar test; a person at the next desk fails the distance test.

| Define in [`firmware/gateway/config.h`](../../firmware/gateway/config.h) | Starts at |
|---|---|
| `STILL_ENERGY_ON` | 25 |
| `MOVE_ENERGY_ON` | 30 |
| `TOF_DROP_MM` | 150 |
| `NEAR_GATES` | 2 (gates 0–1) |

**Do:** sit, leave, put a bag on the chair, have someone stand at the next desk. Each time, type `state` and look at `person=` (1 = seated) and `score=`. To see why, type `log person` for a few seconds (step 7.9 explains the columns), then `log off`.

| Symptom | Look at | Change |
|---|---|---|
| Seated, but `person=0` | `tof_mm` is not 150 mm below `tof_empty` | re-aim the sensor, then `cal 1` again with the chair empty |
| Seated, but `person=0` | `move0`/`move1` stay low | lower `MOVE_ENERGY_ON`; check nothing metal is in front of the radar. Do not look at `still0`/`still1`: the LD2410 always reports them as 0 (problems.md P3), so a person who sits still is lost by this baseline after about 50 s. That is the case the node AI handles (it uses gates 2–6 too) |
| Empty chair or bag, but `person=1` | the radar sees someone nearby | raise `STILL_ENERGY_ON` / `MOVE_ENERGY_ON` |
| Someone at the next desk counts | the distance is not valid, so the radar decides alone | re-aim the distance sensor at the seat |

After a change, upload the gateway again (`python firmware/flash.py gateway`). The `cal` value survives the upload. Then repeat rows 1–4 of the walk-through. Commit the new thresholds so everyone has them.

**Check (for the whole part):**
- [ ] Walk-through rows 1–6 ticked, rows seen in `desk_events`.
- [ ] Internet-down test passed.
- [ ] Sitting, leaving, a bag and a neighbour each give the right `person=` value.
- [ ] Demo mode is back on `auto` and the switch is off.

---

[← Part 8](08-dashboard.md) · Next: [Part 10 · Final build →](10-final-build.md)
