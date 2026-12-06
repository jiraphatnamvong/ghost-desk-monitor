> Part 12 of 14 · produces: desk node D02 working beside D01, with its own ID, sign positions and calibration, and both desks run together for 1 h with no mix-ups · about 2–3 h once FireBeetle #2 is on the bench, plus the 1 h run

# 12. The second node

Two physical nodes running at the same time is the top level of the course's Scalability score (3 points), and one of the things the team never cuts ([`strategy.md`](../strategy.md)). The firmware is the same; only the node's ID differs. The target was D01 and D02 together for 1 h by Fri 27 Nov; that date has passed.

**Status 6 Dec 2026:** 12.1 done (D02 is built on its own breadboard). 12.2 done on 6 Dec: D02 flashed as NODE_ID 2, board, radar, ToF and camera PASS, Wi-Fi up ([log](../../logs/device-tests/2026-12-06_d02_first-flash.txt)). 12.3 (the link to the gateway) is not tested yet: the gateway was off during the flash. The 1 h run is planned for 7 Dec. D02 sits on a low table and is used only for this scalability test; all AI data, the demo and the metrics use D01, and every node runs the same model, trained on D01.

## 12.1 Build it

**Do:**
1. Solder FireBeetle #2's headers (step 4.1). The radar, distance sensor and DC jack for D02 were done in Part 4; if not, do steps 4.2–4.5 now.
2. Wire it exactly like D01: Part 5, steps 5.5–5.11, with the second LD2410, VL53L1X, servo, capacitor, DC jack and adapter.

The kit has two breadboards, one per board type (NODE and GATEWAY), and D01 keeps its breadboard in the final build (step 10.5). **Buy a third MB-102 breadboard for D02** before you start (A247 at allnewstep, 37 baht, or any MB-102 from an electronics shop), plus a few spare jumper wires.

**Check:** the step 5.11 checklist is ticked for D02, and its rails do not beep.

## 12.2 Give it its own ID

**Do:**
1. In [`firmware/node/config.h`](../../firmware/node/config.h), set `#define NODE_ID 2`.
2. Setup B for D02 (adapter in, wire 11 out, USB in), only D02 plugged into the laptop, then `python firmware/flash.py node`.
3. Set `NODE_ID` back to `1` in the file straight away, so the next upload for D01 does not take D02's ID. Never commit it set to 2.

**Check:** D02's boot shows
```
[boot] Ghost-Desk node 2, reset reason …
…
[boot] camera=ok tof=ok radar=ok
…
[ota] ready: Arduino IDE -> Tools -> Port -> ghost-desk-d02 (network port)
```
**If it fails:** a part says FAIL: the same table as step 7.1.

## 12.3 Its own sign positions, power check and link

Each board keeps its own sign positions, so `FACE_US` in `config.h` needs no change: D02's are saved on D02.

**Do:**
1. With the gateway **off** (it would turn the sign back), find and save D02's three faces with `0`, `1`, `2`, `p <us>` and `set <face> <us>` on D02's Serial Monitor (step 7.4).
2. Soak on USB (step 7.5).
3. Start the gateway and power D02 in setup C (step 7.8). The gateway prints
   ```
   [espnow] D02 is …
   [desk] D02 FREE -> FREE (node_joined)
   ```
   and D02's LED turns on.
4. Soak on the adapter alone with the button (step 7.8).
5. Aim its distance sensor at D02's seat, and with that chair empty type `cal 2`.

**Check:**
- [ ] `[cal] D02 empty chair = … mm (saved)`.
- [ ] Both soaks passed; `reboots=` for D02 unchanged.

**If it fails:** `[espnow] D01 now comes from a different board: are two nodes set to NODE_ID 1?`: D02 was flashed with `NODE_ID 1`. Fix the file and flash D02 again (step 12.2). Until you do, the gateway mixes the two desks.

## 12.4 Dashboard and card

**Do:** `dashboard/config.js` already lists `{ id: 2, name: "D02" }` (step 3.6). Open the hosted dashboard and print D02's card if you have not (step 8.5).

**Check:** the room view shows both D01 and D02, each with its own state.

## 12.5 Both desks for an hour

**Do:**
1. Both nodes in setup C, the gateway running, the dashboard open. Demo mode off (`demo auto`, switch off).
2. Type `state` on the gateway and note `rx`, `lost`, `dup` and `reboots` for both desks.
3. Over the hour, sit at one desk only, then the other, then both; leave with and without a bag. Keep a short log: time, desk, what you did.
4. After 1 hour, type `state` again.

**Check:**
- [ ] `state` lists both `D01` and `D02`, each with its own state.
- [ ] Sitting at one desk only changes that desk: on the gateway, on its sign, and on the dashboard.
- [ ] After 1 hour, `lost` stays near 0 for both, `reboots` unchanged, and no row in `desk_events` was written for the wrong desk.
- [ ] Write the hour's numbers into the results sheet (Part 13).

Then repeat the demo walk-through rows 1–3 (step 9.3) on D02, with D01 occupied the whole time: D01 must not change.

---

[← Part 11](11-ai-model.md) · Next: [Part 13 · Test and measure →](13-test-and-measure.md)
