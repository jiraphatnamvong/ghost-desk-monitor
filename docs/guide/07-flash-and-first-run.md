> Part 7 of 14 · produces: node D01 and the gateway running the real firmware and linked, the sign positions saved, the power supply proven, the chair calibrated and the first photo check answered · about 2–3 h

# 7. Flash and first run

From here on you run the real firmware, [`firmware/node/`](../../firmware/node) and [`firmware/gateway/`](../../firmware/gateway), and read what it prints. Both print a line for every part at start-up, so a fault shows up straight away. Only when a part says **FAIL** do you fall back to that part's one-device test.

Use one Arduino IDE window per board, each with its own Serial Monitor (step 2.7). The power setups (A–E) are in [step 5.4](05-wire-the-node.md#54-which-power-setup-when).

## 7.1 Flash the node

**Do:**
1. Open [`firmware/node/config.h`](../../firmware/node/config.h) and check `#define NODE_ID 1` (this is desk D01).
2. Setup **B**: wire 11 **out**, adapter plugged in (it powers the radar and the servo), then USB from the laptop into the FireBeetle. Only this board plugged into the laptop.
3. Close the node's Serial Monitor if it is open, then from the repo folder:
   ```bash
   python firmware/flash.py node
   ```
4. Open the Serial Monitor on the port `flash.py` printed and press **RST** on the FireBeetle.

**Check:** you see
```
[boot] Ghost-Desk node 1, reset reason …
[wifi] joining <your hotspot>..... ok
[wifi] ip=192.168.… channel=…
[wifi] node MAC …
[boot] camera=ok tof=ok radar=ok
[boot] sign pulses 500 / 1389 / 2278 us. Type help for commands.
[ota] ready: Arduino IDE -> Tools -> Port -> ghost-desk-d01 (network port)
```
then every 10 s a line like
```
[comm] seq=… sent=… lost=0 retries=0 out_edges=… wifi=up ch=…
```
- [ ] The boot line ends without `= BROWNOUT`.
- [ ] `camera=ok tof=ok radar=ok`.
- [ ] Write down the `channel=` number.

Notes:
- The sign pulses are the starting values from `config.h` until you save your own in step 7.4.
- Without `OTA_PASSWORD` in `secrets.h` the last line is `[ota] off (ghost-desk-d01): add #define OTA_PASSWORD "..." to secrets.h to update over Wi-Fi`. That is fine for now.
- Until the gateway runs (step 7.6), the node sends to "everyone" (broadcast), so `lost=0` means nothing yet. The servo moves to face 2 (FREE) at start-up.

**If it fails:** find the line, then do what the table says. A part that says FAIL gets its device test.

| You see | Do this |
|---|---|
| `[cam] init failed 0x… (V1.0 board? set USE_AXP313A 1 in config.h)` and `camera=FAIL` | Unplug everything, open the camera connector's latch, push the ribbon fully and straight in, close the latch, try again. Still failing: run device test **02** (`python firmware/flash.py 02`). If it fails at "camera starts" with error 0x105 and the ribbon is fine, go to step 7.2. |
| `[tof] VL53L1X not found: check SDA=9, SCL=38, VCC=3V3` and `tof=FAIL` | Run device test **04** (setup E). Usual causes: wires 8 and 9 swapped, wire 6 not on `3V3`, wire 7 or 12 missing. |
| `[radar] LD2410 not answering: check TX->17, RX->18, VCC=5V` and `radar=FAIL` | Is the adapter plugged in? (In setup B it is the only thing feeding the radar.) If yes, run device test **03**, which needs setup D: adapter out, USB in, TEMP jumper in. Most common cause: wires 1 and 2 swapped. |
| `[radar] engineering mode FAILED: …` | The wrong radar library is installed: you need MyLD2410 by Iavor Veltchev (step 2.3). |
| `[wifi] joining … FAILED (ESP-NOW stays on channel 1 until it joins)` | Wrong hotspot name or password in `firmware/node/secrets.h`, the hotspot is off, or it is on 5 GHz (step 3.1). |
| `reset reason … = BROWNOUT (power dipped: check the servo supply and the 1000 uF cap)` | Step 7.5's "If it fails". |
| Nothing at all | 115200 baud? Press RST, or close and reopen the Serial Monitor. |

How to run a device test: `python firmware/flash.py 03` (or `02`, `04` …), open the Serial Monitor, and read [`firmware/device-tests/README.md`](../../firmware/device-tests/README.md) for that test. Each test prints numbered checks, says what to look at on the first `FAIL`, retries every 5 s by itself, and ends with `RESULT: PASS`. After it passes, put the bench back the way it was (TEMP jumper out!) and flash the node again.

## 7.2 Only if the camera fails: the AXP313A power chip

Some FireBeetle 2 boards (V1.0) have a power chip that must switch the camera on.

**Do:**
1. Download the **DFRobot_AXP313A** library from DFRobot's GitHub as a .zip. In the IDE: **Sketch → Include Library → Add .ZIP Library**.
2. In [`firmware/node/config.h`](../../firmware/node/config.h), set `#define USE_AXP313A 1`.
3. Flash the node again (step 7.1).

**Check:** `camera=ok` on boot.

## 7.3 Talk to the node

**Do:** in the node's Serial Monitor, type `status`, then `help`.

**Check:**
```
[status] node 1 · camera=ok tof=ok radar=ok · wifi up ch … · gateway not yet · face 2
commands: 0 | 1 | 2 | p <us> | set <face> <us> | faces | faces reset | soak | status
```
Any word the node does not know (like `help`) prints the command list.

| Command | What it does |
|---|---|
| `0` / `1` / `2` | turn the sign to IN USE / AWAY / FREE |
| `p <us>` | send any pulse from 500 to 2500 µs, to find where a face sits square |
| `set <face> <us>` | save that pulse for a face, on the board itself; it survives re-uploads |
| `faces` | show the saved pulses · `faces reset`: back to the `config.h` values |
| `soak` | the power check: 50 moves with the camera and Wi-Fi busy |
| `status` | what started, Wi-Fi, gateway link, current face |

## 7.4 Find the three sign positions

The sign is a three-sided prism. The TD-7120MG turns 270° for pulses from 500 µs (0°) to 2500 µs (270°), and the faces sit at about 0° (IN USE), 120° (AWAY) and 240° (FREE).

Do this **before the gateway runs** (or with it unplugged): once the gateway is linked it owns the sign and turns it back to the desk's state within a few seconds.

**Do (setup B):**
1. Type `0` and press Enter. The node prints `[sign] face 0` and the servo turns to face 0 (IN USE).
2. Now push the **servo horn** on, pointing straight up (face 0 = horn up), and screw it in.
3. Type `1` (AWAY) and `2` (FREE) and watch where the horn stops.
4. If a face is not where you want it, try pulses: `p 1350`, `p 1400`, `p 1420` … (a bigger number turns further). Each prints `[sign] pulse 1400 us (about 122 deg)`.
5. When it looks right, save it: `set 1 1400` (face number, then pulse). The node prints `[sign] saved face 1 = 1400 us` and all three values. Do the same for faces 0 and 2 if needed.

**Check:**
- [ ] Each face stops in the same place every time.
- [ ] The servo goes **silent** about 1 s after each move (the firmware stops the pulses after 0.9 s, which is also the M7 timeout).
- [ ] Press RST: the boot line `[boot] sign pulses …` shows your values.

The values are saved on this board, so you never edit `config.h` for them, and they survive re-uploads. Every servo is slightly different: this servo now stays with this board. You tune again once the real prism is on (step 10.2), because its weight changes where the faces stop.

**If it fails:** `[sign] use: set <face 0-2> <us 500-2500>, e.g. set 1 1400` means the command was typed wrong. The servo does not move at all: adapter plugged in? Wire 13 on `D12`? Wires 14 and 15 on the rails? Device test **05** checks exactly that. It hums all the time: something is pushing on it or the arm rubs.

## 7.5 Soak, part 1: the power check on the bench

The worst moment for the 5 V supply is the servo starting while the camera grabs frames and Wi-Fi is up. `soak` does exactly that, 50 times.

**Do (setup B):** type `soak`. Don't touch the sign.

**Check:**
```
[soak] 50 moves with the camera and Wi-Fi busy (Wi-Fi up). Don't touch the sign.
[soak] 10/50 moves, … photos
…
[soak] 50/50 moves, … photos
[soak] PASS: 50/50 moves, … photos, … missed frames, no restart
```
- [ ] It ends with `[soak] PASS … no restart`, and the line does not add `(camera was off, so this was not the worst case)`.

**If it fails:** the board restarts during the soak: the Serial Monitor starts again at `[boot]` with `= BROWNOUT (power dipped: check the servo supply and the 1000 uF cap)`, and the LED blinks fast for 5 s. Move the capacitor right next to wires 14 and 15 (stripe on −), shorten the 5 V wires, check wire 12 and the adapter (it must say 2 A). If the camera was off, fix the camera first (step 7.1): without it the soak is not the worst case.

## 7.6 Flash the gateway

**Do:**
1. Unplug the node completely (USB and adapter) for now, so only the gateway is plugged into the laptop.
2. Plug the Waveshare's USB-C into the laptop, close its Serial Monitor, and run:
   ```bash
   python firmware/flash.py gateway
   ```
3. Open the Serial Monitor on the port `flash.py` printed (the ESP32-S3's own port, step 2.8) and press RST.

**Check:**
```
[boot] Ghost-Desk gateway, reset reason …, PSRAM 8388608 bytes
[wifi] joining <your hotspot>.... ok
[wifi] gateway MAC … ip=192.168.… channel=…
[desk] presence: the node's own AI model when it sends a score, else the if-else baseline
[ota] ready: Arduino IDE -> Tools -> Port -> ghost-desk-gateway (network port)
[boot] ready. Type help in the Serial Monitor.
[room] SCD41 ok, BH1750 ok
```
The `[room]` line can come a moment before or after the others. Then once a minute:
```
[room] {"co2_ppm":…,"temp_c":…,"rh":…,"lux":…,"sound_level":…,"sound_peak":…}
```
- [ ] PSRAM is not 0, and both room sensors say `ok`.
- [ ] The minute line has numbers, not `null`, for CO₂, temperature, humidity and light.
- [ ] `channel=` is the **same number** as the node's (step 7.1).
- [ ] Supabase → Table Editor → `room_env` gets a row every minute, and `desk_events` has a row with `node_id 0`, `state BOOT`, `reason gateway_boot`. That proves the URL, the anon key and `schema.sql`.
- [ ] Type `help`: it prints `commands: state | demo on|off|auto | log person|empty|nearby|off | cal <node> | snap <node> | face <node> <0 in use|1 away|2 free>`.

**If it fails:**

| You see | Do this |
|---|---|
| `PSRAM 0 bytes` | PSRAM is not OPI: upload with `flash.py`, or set Tools → PSRAM → OPI PSRAM in the IDE (step 2.7). |
| `[wifi] joining … FAILED (will keep retrying; ESP-NOW needs the hotspot's channel)` | Check `firmware/gateway/secrets.h` and the hotspot (step 3.1). |
| `[room] SCD41 NOT FOUND` or `BH1750 NOT FOUND` | Run device test **08** (SCD41) or **07** (BH1750). Usual causes: SCD41 wired by position instead of by its labels; bus columns swapped (wires 14, 15); wire 12 or 13 missing. |
| `sound_level` hardly changes when you clap near it, or a normal clap is huge | Run device test **09**: it shows the level live and says which way to turn the gain screw. |
| `[supabase] … HTTP 401` or `403`, then `[supabase] check SUPABASE_URL / SUPABASE_ANON_KEY in secrets.h and that cloud/schema.sql was run` | Wrong URL or key, or `schema.sql` was not run (step 3.2). |
| Serial Monitor stays blank | The other of the Waveshare's two COM ports (step 2.8). |

The room's live reactions are easiest to see with device tests 07–09, which print twice a second. The firmware only posts a reading once a minute.

## 7.7 Link check: node and gateway

**Do:** keep the gateway on the laptop with its Serial Monitor open. Power the node: setup B (USB into a second USB port, with the node's own IDE window) or setup C (wire 11 in, adapter only; see step 7.8 for how to switch safely).

**Check, on the gateway, within a few seconds:**
```
[espnow] D01 is …
[desk] D01 FREE -> FREE (node_joined)
```
and on the node (if its Serial Monitor is open): `[comm] gateway …, now unicast`.
- [ ] The **LED on the FireBeetle turns on**: the node heard the gateway and switched to direct sends with acknowledgement and retries.
- [ ] After 5 minutes, type `state` on the gateway:
  ```
  demo=off pending_rows=0 wifi=up ch=… ip=… heap_internal=… psram=…
  D01 FREE   person=0 score=… (node AI) present=0s absent=…s face=2 ai=none tof_empty=700mm rx=… lost=0 dup=0 reboots=0
  ```
  `(node AI)` means the node sent a presence score; `(baseline)` shows when it sent none (no model flashed yet, or `USE_NODE_AI` is 0 in the gateway's `config.h`). `rx` keeps going up (one batch a second, so about 300 after 5 minutes), and `lost` stays at **0** or very close.

`node_joined` takes the face the sign already shows: if the sign was on IN USE, the desk starts as IN_USE. That is how a gateway restart keeps every desk's state.

From now on the gateway owns the sign. To turn it by hand, type `face 1 0` on the **gateway** (desk 1, face 0); it prints `[cmd] D01 sign to face 0; the desk rule takes the sign back in 60 s`.

**If it fails:** the gateway never prints `[espnow] D01 is …`: both boards must be on **the same hotspot**, so the gateway's `ch=` in `state` must equal the node's `channel=`. `[espnow] D01 now comes from a different board: are two nodes set to NODE_ID 1?` means exactly that (Part 12).

## 7.8 Soak, part 2: on the adapter alone

Step 7.5 ran the board from USB. This run proves the whole node on the adapter alone, the way it will live on a desk. There is no Serial Monitor without USB, so the board's LED reports, and the gateway counts restarts.

**Do:**
1. Unplug the node's adapter **and** USB (setup A).
2. Put wire **11** in: FireBeetle `VCC` → + rail.
3. Plug in the adapter only (setup C). The board starts by itself. The gateway notices the power cut: if the node was off for more than 10 s it has already printed `[desk] D01 FREE -> OFFLINE (no_reports)` and now prints `[desk] D01 OFFLINE -> FREE (back_online)`; either way it prints `[desk] D01 FREE -> FREE (node_rebooted)` (with the desk's current state in place of FREE). The LED comes on again when the link is back.
4. Type `state` on the gateway and note `reboots=`.
5. Press and hold the board's **user button** (GPIO 47, not RST) for more than 2 s. Let go. The soak starts.
6. Watch the LED: it changes state once per servo move, for 50 moves (about 45 s to a minute).

**Check:**
- [ ] The LED toggled through all 50 moves and then went back to steady on (linked to the gateway), with **no 5-second fast blink** at any point.
- [ ] `state` on the gateway shows the **same** `reboots=` as before, and no new `node_rebooted` line appeared.

**If it fails:** a 5-second fast blink is the board restarting after a brownout, and the gateway prints `[desk] D01 … (node_rebooted)`. Same fixes as step 7.5: the capacitor right beside the servo wires, short 5 V wires, a 2 A adapter, wire 12 in.

From here the node normally runs in setup C. To use its Serial Monitor again: unplug the adapter, **pull wire 11**, then setup B.

## 7.9 Aim the distance sensor and calibrate the empty chair

The gateway decides "someone is in the chair" from two things: radar energy close to the desk, and the distance sensor seeing the seat at least 150 mm closer than when the chair is empty (`TOF_DROP_MM` in [`firmware/gateway/config.h`](../../firmware/gateway/config.h)). So the sensor must look at the seat, and the gateway must know the empty-chair distance.

**Do:**
1. Put the node where it will stay, its distance sensor facing where a seated person's chest will be. A temporary stand is fine (step 10.1 builds the real tower, at the back of the desk turned toward the chair); the point is that it does not move afterwards.
2. Look at the raw readings: type `log empty` on the gateway. It prints a header and then 10 lines a second:
   ```
   label,node,t_ms,move0,move1,move2,move3,move4,move5,move6,move7,move8,still0,still1,still2,still3,still4,still5,still6,still7,still8,tof_mm,ai
   empty,1,…
   ```
   The second-to-last number on each line is the distance in mm (0 = no valid reading); the last is the node's own presence score (0–100, 255 = none yet, Part 11). Type `log off` to stop.
3. Write down the distance for each case (start `log empty`, read a few lines, `log off`):
   - [ ] Empty chair: ______ mm
   - [ ] Someone sitting, light shirt: ______ mm
   - [ ] Someone sitting, dark shirt: ______ mm
   - [ ] A bag on the chair: ______ mm
4. Also check the radar while someone sits still in the chair: `still2` and `still3` (the 15th and 16th values on a line, counting the label as the first) are clearly higher than with the chair empty (on 5 Dec: about 100/100 seated against 12/15 empty). `still0` and `still1` stay 0 even with someone seated: the LD2410 reports no still energy for its two nearest gates ([problems P3](../team/problems.md#p3)).
5. With the chair **empty**, type `cal 1`.

**Check:**
- [ ] Empty and seated differ by **at least 150 mm**, in both shirt colours.
- [ ] `cal 1` prints `[cal] D01 empty chair = … mm (saved)`. It stays saved on the gateway after a reboot and a re-upload. Run it again any time the node is moved.

**If it fails:**
- `[cal] not enough valid ToF readings: is the sensor aimed at the seat?`: the sensor sees nothing in range, or its lens film is still on.
- `[cmd] D01 has not reported yet`: the link from step 7.7 is not up.
- Less than 150 mm difference: the laser hits something else (a screen, the desk edge); turn the node toward the chest or move it closer (step 10.1 gives about 0.64 m seated against 0.96 m empty). Dark clothes reflect less light, so get as close as the mount allows.

## 7.10 The first photo check

When a desk has been empty for 2 minutes, the gateway asks the node for one photo and sends it to the Claude API, which answers `empty`, `person` or `items_only`. `snap 1` does the same on demand.

**Do:**
1. Point the camera down at the desk.
2. Make sure nobody is in the chair or in front of the radar (see the note below), and the desk is clear.
3. Type `snap 1` on the gateway.

**Check, on the gateway:**
```
[desk] D01 photo requested
[photo] D01 … bytes
[vision] …-byte photo, HTTP 200 in … ms
[vision] D01 -> empty
```
and on the node, if its Serial Monitor is open: `[cam] … bytes -> http://192.168.…:80/photo?node=1 : HTTP 200`.
- [ ] `[photo]` follows `photo requested` within about 2 s.
- [ ] `HTTP 200`, and the answer matches what is on the desk.
- [ ] Repeat with a bag on the desk (`items_only`) and with the desk cleared again (`empty`). Write down the time and what was really there for each one: every check is saved as a row in `photo_checks`, and you label it in Part 13.

A `snap` on a desk that is FREE changes nothing. On a desk that is IN_USE, an `empty` answer releases it, exactly as the desk rule would.

**Someone coming back cancels the desk rule's own check** (they are back, so there is nothing to decide): the node then prints `HTTP 409` for its photo and the gateway prints nothing more. That is correct, not a fault. A check you ask for with `snap` always runs, even with someone seated, and its answer then changes nothing: that is how you collect `person` photos for the AI-accuracy numbers (Part 13).

**If it fails:**

| You see | Most likely cause |
|---|---|
| No `[photo]` line; the node prints `[cam] … HTTP -1` | The hotspot isolates its devices from each other (step 3.1), or the boards are on different networks |
| `[cam] SNAP ignored: camera or Wi-Fi down` on the node | `camera=FAIL` at boot, or the node lost Wi-Fi |
| `[vision] … HTTP 401` | Wrong `ANTHROPIC_API_KEY` (step 3.4) |
| `[desk] D01 no photo/answer in 15 s` | The hotspot's internet is slow or down |
| `[vision] request declined (refusal): using the no-AI rule` | The model declined that photo; the desk rule carries on as if there were no answer |

## 7.11 Gate: board #1 is proven

**Check:** steps 7.5, 7.8 (power), 7.9 (radar and distance) and 7.10 (photo reaches the gateway) all passed on board #1. These are the proof-of-concept checks the team set before ordering FireBeetle #2 (PO-5) ([`docs/strategy.md`](../strategy.md), W2).

**Do:** board #2 (PO-5) was delivered on 22 Nov 2026 ([`docs/team/order-list.md`](../team/order-list.md)); run these checks on it too before building D02 (Part 12). If a step failed, tell the team which one.

**Check (for the whole part):**
- [ ] Node: `camera=ok tof=ok radar=ok`, sign faces saved.
- [ ] Soak passed on USB and on the adapter alone.
- [ ] Gateway: both room sensors ok, rows arriving in Supabase.
- [ ] Linked, `lost` near 0, `cal 1` saved, `snap 1` answered.

---

[← Part 6](06-wire-the-gateway.md) · Next: [Part 8 · Dashboard →](08-dashboard.md)
