> Part 1 of 14 · produces: every part checked, labelled and photographed, and a multimeter you know how to use · about 1 h

# 1. Parts and tools

You build **two desk nodes** (desks D01 and D02) and **one gateway**. Every part, its price, its shop and its order status is in [`docs/team/equipment.md`](../team/equipment.md); the purchase orders are in [`docs/team/order-list.md`](../team/order-list.md). This part only checks that you have them.

What goes where:

| Unit | Parts |
|---|---|
| Desk node (× 2) | FireBeetle 2 ESP32-S3 with OV3660 camera · HLK-LD2410 radar on a 2.54 mm adapter board · VL53L1X distance sensor · TD-7120MG servo turning the three-face sign · 1000 µF capacitor · female DC jack · 5 V 2 A adapter |
| Gateway (× 1) | Waveshare ESP32-S3-DEV-KIT-N8R8 · SCD41 (CO₂, temperature, humidity) · GY-302 BH1750 (light) · MAX4466 (microphone) · a 5 V phone charger and USB-C cable |

## 1.1 Check the parts

**Do:** lay everything on the table and tick it off.

- [ ] FireBeetle 2 ESP32-S3 **with** the OV3660 camera (board #1). Board #2 is order PO-5, delivered 22 Nov 2026 ([`docs/team/order-list.md`](../team/order-list.md)).
- [ ] Waveshare ESP32-S3-DEV-KIT-**N8R8** (check "N8R8" is printed on it)
- [ ] HLK-LD2410 radar × 2 and the 2.54 mm pin adapter boards × 4 (2 are spares)
- [ ] VL53L1X (WCMCU-531) × 2
- [ ] TD-7120MG servo × 2 (the label says 0–270°)
- [ ] 5 V 2 A adapter × 2 and female DC jack 5.5 × 2.5 mm × 2
- [ ] 1000 µF 50 V capacitor × 2
- [ ] SCD41, GY-302 BH1750, MAX4466 (one each)
- [ ] MB-102 breadboard × 2, jumper wires M-F / M-M / F-F (20 each), pin header 1 × 40 × 3
- [ ] Terminal block KF301-2P × 4 and perfboard 7 × 9 cm × 3 (bought for a soldered final build; not used: the team keeps the breadboard, decided 22 Nov 2026)
- [ ] A third MB-102 breadboard for D02 (not in the kit: see Part 12)
- [ ] A USB-C cable that carries **data** (a charge-only cable shows no COM port), and a 5 V phone charger for the gateway
- [ ] Tools: soldering kit, solder, desoldering wick, DT9205A multimeter **with a 9 V battery**, cutters, wire stripper, screwdriver set

The materials for the final build (a parcel box, the printed prism net on card, a glue gun and a glue stick, velcro, foam tape, a toothpick and a skewer, a QR card stand, a box for the gateway, cable ties, heat-shrink, labels) are listed in [Part 10](10-final-build.md); the older list is under "Small parts" in [`equipment.md`](../team/equipment.md#small-parts). You need them in Part 10, not now.

**Check:**
- [ ] Nothing is missing. Take one photo of everything (section 7 of [`docs/team/order-list.md`](../team/order-list.md) asks for it).
- [ ] Plug the USB-C cable into a board and the laptop: a new COM port appears (Arduino IDE → Tools → Port, once Part 2 is done). If none appears, it is a charge-only cable.

**If it fails:** tell the team which part is missing today. Parts 2, 3 and 6 can go ahead without the node parts, and Part 5 without the gateway parts.

## 1.2 Get the multimeter ready

You use the meter in Parts 4, 5 and 6 to find the DC jack's + lug, to check for shorts before every power-up, and to measure the rails.

**Do:**
1. Fit the 9 V battery (the shop page does not say one is included).
2. Black probe in **COM**, red probe in **VΩ**.
3. Learn the two settings you will use:

| Setting | Dial | What it tells you |
|---|---|---|
| Voltage | **20** in the **V⎓** (DC) section | the voltage between the two probes; a minus sign means the probes are the other way round |
| Continuity | the **diode / beep** symbol | it beeps when the two probes are connected through a wire or a short |

**Check:**
- [ ] On beep, touch the two probe tips together: it beeps. Apart, it is silent.
- [ ] On 20 V DC with the probes apart, it reads 0 (or close to it). You measure the adapters for real on the DC jack in step 4.4.

**If it fails:** no display at all means the battery is flat or not clipped on.

## 1.3 Keep the kits apart

**Do:**
- [ ] Put each node's parts in its own bag or box, labelled **D01** and **D02**.
- [ ] Once a servo has been tuned on a board (step 7.4), it stays with that board: the sign positions are saved on the board, and every servo is slightly different.

---

[← Guide home](README.md) · Next: [Part 2 · Software →](02-software.md)
