> Reference · symptom → most likely cause → fix, for every part of the build, with the exact lines the firmware prints · look things up as you need them

# Troubleshooting

Find the line you see (Ctrl+F works well), fix the most likely cause first, and change **one thing at a time**. Power off before you move a wire. If a part reports FAIL at start-up, its one-device test in [`firmware/device-tests/`](../../firmware/device-tests/README.md) narrows it down to that part and its few wires.

Still stuck: copy the whole Serial Monitor output from the `[boot]` line down and send it to the team, with a photo of the bench.

## Uploading and the Serial Monitor

| You see | Most likely cause | Fix | Part |
|---|---|---|---|
| `No board found. Plug it in with a USB-C cable that carries data …` | charge-only cable, or the board is not in download mode | another cable; hold BOOT, tap RST, release BOOT | 2.6 |
| `More than one board is plugged in (…). Unplug all but one, or add --port COMx.` | two boards on the laptop | unplug one, or add `--port COMx` | 2.6 |
| `Can't find arduino-cli. …` | Arduino IDE 2 is not installed in the usual place | install it, or set `ARDUINO_CLI` to the path of its `arduino-cli` | 2.1 |
| `… needs secrets.h: copy secrets.h.example beside it and fill it in …` | no `secrets.h` in that sketch folder | step 2.5 | 2.5 |
| `No sketch matches '…'` / `'…' matches N sketches` | the name given to `flash.py` | `python firmware/flash.py --list`, use a longer name | 2.6 |
| Compile error `Copy secrets.h.example to secrets.h …` | same, when compiling from the IDE | step 2.5 | 2.5 |
| Compile error naming `MyLD2410.h`, `VL53L1X.h` or `ArduinoJson.h` | a library is missing | step 2.3 | 2.3 |
| Odd linker error, or "file is being used by another process" | a stale build | run the same `flash.py` command with `--clean` | 2.6 |
| Upload: `Failed to connect`, or hangs at `Connecting…` | the board did not enter download mode, or the Serial Monitor holds the port | close the Serial Monitor; hold BOOT, tap RST, release BOOT, upload again | 2.7 |
| Serial Monitor blank | wrong baud, port reconnected, or (Waveshare) the wrong one of its two ports | 115200; close and reopen; press RST; try the other COM port | 2.8 |
| Typed commands do nothing | line ending is not New Line | set **New Line** | 2.8 |

## The node at start-up

| You see | Most likely cause | Fix | Part |
|---|---|---|---|
| `camera=FAIL`, `[cam] init failed 0x105 …` | camera ribbon not in, latch open, or a V1.0 board needing its power chip | reseat the ribbon; device test 02; then step 7.2 (AXP313A) | 7.1, 7.2 |
| `[cam] init failed 0x106 …` | ribbon half in or crooked, or something wired to a camera pin | reseat it straight; nothing on `SDA`, `SCL`, `A0`–`A3`, `D5` | 5.3, 7.1 |
| `[tof] VL53L1X not found: check SDA=9, SCL=38, VCC=3V3` | wires 8 and 9 swapped or on the camera's `SDA`/`SCL`, wire 6 not on `3V3`, no GND | device test 04 | 5.8 |
| `[radar] LD2410 not answering: check TX->17, RX->18, VCC=5V` | adapter unplugged (setup B), wires 1 and 2 swapped, no GND (wire 12) | plug the adapter in; device test 03 (setup D) | 5.7 |
| `[radar] engineering mode FAILED: … (install MyLD2410 by Iavor Veltchev)` | wrong radar library | step 2.3 | 2.3 |
| `[wifi] joining … FAILED (ESP-NOW stays on channel 1 until it joins)` | wrong hotspot name or password, hotspot off, or the hotspot on 5 GHz (iPhone: turn on Maximize Compatibility; Android: AP band 2.4 GHz) | `firmware/node/secrets.h`, step 3.1 | 3.1 |
| `reset reason … = BROWNOUT (power dipped: …)` and a 5 s fast LED blink | the 5 V dipped when the servo moved | C1 right beside wires 14 and 15, stripe on −; short 5 V wires; 2 A adapter; wire 12 in | 7.5 |
| `[espnow] init failed, restarting` | the radio did not start | let it restart; if it repeats, power-cycle the board | |
| `[ota] off (ghost-desk-d0…): add #define OTA_PASSWORD "..." to secrets.h …` | no `OTA_PASSWORD` in `secrets.h` | only matters for updates over Wi-Fi | 2.5, 11.6 |

## The node while running

| You see | Most likely cause | Fix | Part |
|---|---|---|---|
| The LED never turns on | the gateway has not answered yet | see "Node and gateway link" below | 7.7 |
| Typing `0`/`1`/`2` turns the sign, then it turns back | the gateway owns the sign once linked | use `face <node> <0/1/2>` on the gateway, or tune with the gateway off | 7.4, 7.7 |
| `[sign] use: set <face 0-2> <us 500-2500>, e.g. set 1 1400` | the `set` command was typed wrong | `set <face> <us>` | 7.4 |
| The servo does not move | adapter not plugged in, wire 13 not on `D12`, wires 14/15 not on the rails | check those; device test 05 | 5.9 |
| The servo hums all the time | it should go quiet about 1 s after a move; constant hum means the prism is rubbing | give the prism a few mm of room from the stop post and the box; if it wobbles, re-glue the horn on the cap's centre mark | 10.2 |
| The board restarts when the servo moves | brownout | as BROWNOUT above | 7.5 |
| `[soak] PASS … (camera was off, so this was not the worst case)` | the camera did not start | fix the camera, soak again | 7.1 |
| `[cam] SNAP ignored: camera or Wi-Fi down` | `camera=FAIL` at boot, or Wi-Fi lost | boot line; hotspot | 7.10 |
| `[cam] capture failed` | the camera did not return a frame | reseat the ribbon; device test 02 | 7.1 |
| `[cam] … HTTP -1` | the node cannot reach the gateway: the hotspot isolates its devices, or different networks | turn client isolation off, or use another phone | 3.1 |
| `[cam] … HTTP 409` | the gateway was not waiting for a photo any more: someone was seen, so the check was cancelled | normal; for a test photo keep the chair and the radar's view empty | 7.10 |

## The gateway at start-up

| You see | Most likely cause | Fix | Part |
|---|---|---|---|
| `PSRAM 0 bytes` | PSRAM not set to OPI | upload with `flash.py`, or Tools → PSRAM → OPI PSRAM | 2.7 |
| `[wifi] joining … FAILED (will keep retrying; …)` | wrong hotspot details, hotspot off, or the hotspot on 5 GHz (switch it to 2.4 GHz, as above) | `firmware/gateway/secrets.h`, step 3.1 | 3.1 |
| `[room] SCD41 NOT FOUND` | SCD41 wired by position instead of its labels, VCC or GND missing, bus columns swapped | wire by the labels; device test 08 | 6.4 |
| `[room] BH1750 NOT FOUND` | wires 3/4 in the wrong bus columns, VCC or GND missing | device test 07 | 6.3 |
| Both `NOT FOUND` | wires 14 and 15 swapped at the board, wire 12 or 13 missing | device test 07 | 6.1 |
| `state` shows `score=… (baseline)`, never `(node AI)` | `USE_NODE_AI` is 0 in the gateway's `config.h` (it has been 1 since 5 Dec); or the node has no `presence_model.h` (its `status` says `no model yet`), or it was flashed before the model existed | set `USE_NODE_AI 1`, `python firmware/flash.py gateway`; otherwise `python ml/train.py`, then `python firmware/flash.py node` | 11.2–11.4 |
| The desk vanishes or goes `OFFLINE` after flashing only one board | node and gateway on different protocol versions (v3 added `ai_score`): the gateway drops the batches silently | flash both boards from the same checkout | 11.4 |
| Node `status`: `waiting for 5 s of samples` that never ends | the node is not sampling | check `radar=` and `tof=` in the same `status` line | 7.2 |
| `(node AI)` score stuck high or low, or wrong for one situation | too little or unrepresentative training data, or the node was moved after recording | record more of that situation at the mounted desk, retrain, flash the node | 11.1–11.3 |
| Compile stops: `presence_model.h was trained on other features` | the features in `presence_ai.h` changed after the last training | `python ml/train.py` again | 11.2 |

## Room readings

| You see | Most likely cause | Fix | Part |
|---|---|---|---|
| `co2_ppm` is `null` or stuck at 0 | the first reading takes about 5 s; if it stays, the SCD41 pin order is wrong | wire by its labels; device test 08 | 6.4 |
| `lux` is `null` | BH1750 not answering | device test 07 | 6.3 |
| `sound_level` hardly moves | gain too low, or wire 9 not on `4` | device test 09; turn the gain screw clockwise | 6.5 |
| A normal clap clips (device test 09 says `TOO LOUD`) | gain too high | turn the gain screw counter-clockwise | 6.5 |
| Readings stop following the room once boxed | the box top is closed or covered (or, in a closed box, no vent for the SCD41, no window for the BH1750, no hole for the mic) | open the top, as in step 10.6 | 10.6 |

## Node and gateway link

| You see | Most likely cause | Fix | Part |
|---|---|---|---|
| The gateway never prints `[espnow] D01 is …` | the boards are on different networks or channels | same hotspot for both; the gateway's `ch=` in `state` must equal the node's `channel=` | 7.7 |
| `[espnow] D01 now comes from a different board: are two nodes set to NODE_ID 1?` | two nodes flashed with the same ID | set `NODE_ID 2` for D02 and flash it again | 12.2 |
| `[espnow] D01 cmd … failed after 3 retries` | the node did not acknowledge a command (off, rebooting, out of range) | check the node is on and linked | |
| `[cmd] D01 has not reported yet` | `cal`, `snap` or `face` for a node the gateway has not heard | link first | 7.7 |
| `lost` keeps growing in `state` | weak signal or interference | move the boards closer; keep the hotspot near; record it for packet delivery | 13.6 |
| `reboots` keeps growing | the node restarts: brownout | soak it; check the power | 7.8 |

## Calibration and the desk rule

| You see | Most likely cause | Fix | Part |
|---|---|---|---|
| `[cal] not enough valid ToF readings: is the sensor aimed at the seat?` | the sensor sees nothing in range, or the lens film is on | aim it at the seat, peel the film | 7.9 |
| Sitting never becomes IN_USE | distance not 150 mm below the empty chair, or radar energies below the thresholds | step 9.5 | 9.5 |
| An empty chair, a bag or a neighbour counts as seated | thresholds too low, or the distance sensor misses the seat | step 9.5 | 9.5 |
| A desk stays IN_USE long after everyone left | presence still sees someone; check `state` `person=` | step 9.5 | 9.5 |
| Demo times don't apply | demo mode off, or overridden on Serial | `demo on`, or `demo auto` to follow the switch | 9.2 |
| The staff view's switch does nothing to the gateway | `demo on`/`demo off` typed earlier overrides it | type `demo auto` | 8.3 |
| A desk was released at once after demo mode was switched on | it had been away longer than 30 s | switch demo mode while desks are free | 8.3 |

## Photo check (Claude API)

| You see | Most likely cause | Fix | Part |
|---|---|---|---|
| `photo requested` but no `[photo]` line | the node cannot reach the gateway (client isolation), or someone was seen and the check was cancelled | step 3.1; see `[cam] … HTTP 409` above | 7.10 |
| `[desk] D01 no photo/answer in 15 s` | the hotspot's internet is slow or down | check mobile data | 7.10 |
| `[vision] … HTTP 401` | wrong `ANTHROPIC_API_KEY` | step 3.4 | 3.4 |
| `[vision] … HTTP` with another error code, then a line of error text | the account cannot make requests (usage, quota), or the request was refused | read the error text; check the account | 3.4 |
| `[vision] request declined (refusal): using the no-AI rule` | the model declined that photo | nothing to fix; the desk goes AWAY and the 30-minute rule applies | 9.1 |
| `[photo] cloud check busy, dropped` | the gateway already had two photos waiting for the cloud | that check gets no answer (after 15 s it counts as no answer); often → the internet is slow | 7.10 |
| Wrong answers (e.g. `empty` with a bag on the desk) | camera angle, lighting, the bag out of frame | check the framing (step 10.1); count it as a false release | 13.5 |

## Supabase and Discord

| You see | Most likely cause | Fix | Part |
|---|---|---|---|
| `[supabase] … HTTP 401` or `403`, then `[supabase] check SUPABASE_URL / SUPABASE_ANON_KEY in secrets.h and that cloud/schema.sql was run` | wrong URL or key, or `schema.sql` not run. These rows are **dropped**, not kept | fix the key, upload again | 3.2 |
| `[supabase] <table> HTTP 4xx` with a message about a column | the database is older than the firmware | run `cloud/schema.sql` again (safe to re-run) | 3.2 |
| `[supabase] … HTTP -1` (any negative code) | no internet; the rows are kept and retried | wait; check mobile data | 9.4 |
| `pending_rows` stays high | the internet is down, or every post fails | the `[supabase]` lines say which | 9.4 |
| `[discord] webhook HTTP 401` or `404`, then `[discord] check DISCORD_WEBHOOK_URL in secrets.h` | wrong webhook URL, or the webhook was deleted. The warning is **dropped** | copy the webhook URL again, or make a new webhook | 3.3 |
| `[discord] warning waited too long (internet down?): dropped, its times would be wrong` | the warning could not be sent within 2 minutes | expected during an internet outage | 9.4 |
| `[discord] webhook HTTP 200` but a phone gets nothing | that phone has not joined the server, or the channel is muted | step 3.3 | 3.3 |
| `[discord] webhook HTTP 429`, then `[discord] rate limited: trying again in … ms` | too many posts in a short time; the gateway waits as long as Discord asks, for up to 2 minutes | nothing to fix; space out demo cycles | 3.3 |
| The same warning shows twice in the channel | a post timed out after Discord had already posted it, so the gateway sent it again (Discord has no retry key) | nothing to fix | |

## Dashboard

| You see | Most likely cause | Fix | Part |
|---|---|---|---|
| "Set up the dashboard", top right "Not set up" | no `config.js`, or it still has the example URL | step 3.6 | 3.6 |
| "The Supabase library did not load: check the internet connection." | the page loads its libraries from the internet | check the connection | 8.1 |
| "Can't read the database: … Check config.js and that cloud/schema.sql was run." | wrong URL or key, or `schema.sql` not run | step 3.2, 3.6 | 8.1 |
| "Could not change demo mode: …" | the anon key cannot update `settings` | run `schema.sql` again | 8.3 |
| Top right stays "Connecting…" or "Reconnecting…" | no live connection to Supabase | wait; reload; check the internet | 8.1 |
| "The gateway has been silent for …. Check its power and Wi-Fi." | no room row for over 3 minutes | check the gateway is on and online | 7.6 |
| A desk shows "No signal" | the gateway marked it OFFLINE (no data for 10 s) | check that node's adapter | 9.3 |
| The cards page warns "This page is opened from your computer, so phones can't reach these codes. …" | opened from the file or a local address | print from the hosted address | 8.5 |
| "The QR library did not load: check the internet connection." | the QR library did not load | check the connection, reload | 8.5 |
| "Gateway to this screen" shows no numbers | no live update since the page was opened | keep the Staff view open during state changes | 13.6 |

## Updates over Wi-Fi (OTA)

| You see | Most likely cause | Fix | Part |
|---|---|---|---|
| No network port under Tools → Port | the laptop is on another network, the hotspot isolates its devices, or OTA is off on that board | same hotspot; client isolation off; check the boot line says `[ota] ready` | 11.6 |
| `[ota] update failed, error … (wrong password?)` | the password typed is not `OTA_PASSWORD` | type the one in that board's `secrets.h` | 11.6 |
| The upload goes through but the board misbehaves | the IDE's Tools settings for that sketch differ from `sketch.yaml` | set them as in step 2.7 | 2.7 |

## Hardware checks with the meter

| Check | Expect | If not |
|---|---|---|
| Node + rail to − rail, power off, on beep | no steady beep (a short beep while C1 charges is fine) | a short: remove the last step's wires one at a time; check C1 is not backwards |
| Node rails, adapter in, USB out, wire 11 out | 4.9–5.3 V | DC jack leads (step 4.5), wires 16/17 |
| Gateway rails, USB in | 3.2–3.4 V | wire 12 on the top-left `3V3`, wire 13 on the bottom-left `GND` |
| DC jack red to black | +4.9 to +5.3 V | a minus sign means the leads are on the wrong lugs (step 4.4) |
| Any jumper end to end, on beep | beeps | replace the jumper |

---

[← Guide home](README.md)
