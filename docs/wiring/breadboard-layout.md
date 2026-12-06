# Breadboard layout: every part and wire by hole

The wiring diagrams say which pin goes to which. This page says **where** everything sits on the two MB-102 breadboards,
so the wires stay short, flat and away from the boards. The connections are the same as the device tests (01–09) that
already passed; only the placement changes. Rebuild one board at a time and run its device tests again after.

## How holes are named here

```
        top rails:   +  ────────────────────────────────────────────  (red line)
                     −  ────────────────────────────────────────────  (blue line)
   column →      1  2  3  4  5 ...                                 63
   row j         ·  ·  ·  ·  ·
   row i         ·  ·  ·  ·  ·        rows f–j: one column of 5 holes is joined
   row h         ·  ·  ·  ·  ·
   row g         ·  ·  ·  ·  ·
   row f         ·  ·  ·  ·  ·
                 ═════════════ centre gap ═════════════
   row e         ·  ·  ·  ·  ·
   ...           rows a–e: one column of 5 holes is joined
   row a         ·  ·  ·  ·  ·
     bottom rails:   +  ────────────────────────────────────────────
                     −  ────────────────────────────────────────────
```

- A hole is **row letter + column number**: `j5` = row j, column 5. Hold the breadboard with column 1 on your left
  and row a nearest you.
- "top +" / "top −" = the rail strip above row j; "bottom +" / "bottom −" = below row a. "top + col 22" = the + rail hole
  above column 22.
- **Check first (once per breadboard):** on many MB-102 boards each rail is **cut in the middle**. Beep it end to end
  with the meter (build guide 5.1). If it is cut, add a short jumper across the cut on all four rails before anything else.
- Modules (radar, ToF, sensors) go in with their **pins in the row next to the gap** (row e or f) and the **module leaning
  over the gap**. That leaves the other 4 holes of each column free for wires.
- The dev boards straddle the gap. Their pins land in rows **b and i**, which leaves **one free hole, a or j**, beside each
  pin. If your board covers a or j on one side, use an M-F jumper onto that pin instead (build guide 5.2).

---

## Node breadboard (FireBeetle 2)

![Node breadboard layout](png/layout-node.png)

[SVG](svg/layout-node.svg), drawn by [`draw_layout.py`](draw_layout.py) from the same positions as the tables below.

### Parts

| Part | Where | Notes |
|---|---|---|
| FireBeetle 2 | columns **1–18**, straddling the gap, **USB-C off the left end** | left header (RST … RX) in **row b**, cols 1–18; right header (VCC … D10) in **row i**, cols 5–18 |
| VL53L1X (ToF) | pins in **row e, cols 26–31**, leaning over the gap | VCC 26 · GND 27 · SCL 28 · SDA 29 · GPIO1 30 · XSHUT 31 |
| LD2410 on its adapter | pins in **row e, cols 36–40**, leaning over the gap | OUT 36 · TX 37 · RX 38 · GND 39 · VCC 40 |
| Servo plug | a **3-pin male header** in **row h, cols 20–22**; the servo cable plugs straight onto it | S (orange/white) on 20 · + (red) on 21 · − (brown/black) on 22. No header strip? Use three short M-F jumpers from the same holes |
| C1 1000 µF | **top + col 23** (long leg) and **top − col 23** (striped leg) | right beside the servo's + and − |
| DC jack leads | **top + col 24** (red) and **top − col 24** (black) | the adapter feeds the top rails next to the servo, clear of the modules leaning over the gap from col 26 |

FireBeetle pin → column, for reference: left header RST 1 · 3V3 2 · NC 3 · GND 4 · NC 5 · SCK(17) 6 · MO(15) 7 · MI(16) 8 ·
SCL(2) 9 · SDA(1) 10 · D9(0) 11 · D7(9) 12 · D6(18) 13 · D5(7) 14 · D3(38) 15 · D2(3) 16 · TX 17 · RX 18;
right header VCC 5 · D+ 6 · D− 7 · D14 8 · A5 9 · A4 10 · A3 11 · A2 12 · A1 13 · A0 14 · D13 15 · D12 16 · D11 17 · D10 18.

### Wires (numbers as in the build guide)

| # | From | To | Colour | Length |
|---|---|---|---|---|
| 1 | radar TX `d37` | FireBeetle SCK `a6` | green | 10 cm |
| 2 | radar RX `c38` | FireBeetle D6 `a13` | white | 10 cm |
| 3 | radar OUT `b36` | FireBeetle MI `a8` | orange | 10 cm |
| 4 | radar VCC `a40` | **bottom +** col 40 | red | short |
| 5 | radar GND `a39` | **bottom −** col 39 | black | short |
| 6 | ToF VCC `d26` | FireBeetle 3V3 `a2` | red | 10 cm |
| 7 | ToF GND `a27` | **bottom −** col 27 | black | short |
| 8 | ToF SCL `c28` | FireBeetle D3 `a15` | yellow | 10 cm |
| 9 | ToF SDA `b29` | FireBeetle D7 `a12` | blue | 10 cm |
| 10 | ToF GPIO1 `d30` | FireBeetle MO `a7` | grey | 10 cm · optional |
| 11 | FireBeetle VCC `j5` | **top +** col 5 | red, **easy to pull** | short · **only when USB is unplugged** |
| 12 | FireBeetle GND `a4` | **bottom −** col 4 | black | short |
| 13 | FireBeetle D12 `j16` | servo S `i20` | orange | short |
| 14 | servo + `i21` | **top +** col 21 | red | short |
| 15 | servo − `i22` | **top −** col 22 | black | short |
| B1 | **top +** col 45 | **bottom +** col 45 | red | over the board, flat |
| B2 | **top −** col 46 | **bottom −** col 46 | black | over the board, flat |

B1 and B2 join the top rails (fed by the adapter) to the bottom rails (radar, ToF ground, FireBeetle ground).

What changed from the old build: the servo plugs onto a header instead of hanging on three loose jumpers; every wire
to the FireBeetle leaves from the free hole right beside its pin and runs along the bottom edge; the adapter, servo and
capacitor sit together at the top left.

### Where the node stands

Mount the breadboard on velcro straight on the tower's box front, its bottom edge 6 cm above the desk and facing a seated chest, never flat on the desk: the radar
and the ToF measure what they face. Where it goes on the desk, how the node tower and the prism sign are built and the
aiming numbers are in [`../desk-setup/`](../desk-setup/README.md).

---

## Gateway breadboard (Waveshare)

![Gateway breadboard layout](png/layout-gateway.png)

[SVG](svg/layout-gateway.svg)

### Parts

| Part | Where | Notes |
|---|---|---|
| Waveshare ESP32-S3 | columns **1–22**, straddling the gap, **USB-C off the left end**, antenna end to the right | the used header (GND … 3V3) in **row i** (free hole j); the other header in row b, unused |
| MAX4466 mic | pins in **row f, cols 25–27**, leaning over the gap | OUT 25 · GND 26 · VCC 27 |
| BH1750 light | pins in **row f, cols 31–35**, leaning over the gap, sensor facing up | VCC 31 · GND 32 · SCL 33 · SDA 34 · ADDR 35 (no wire) |
| SCD41 CO₂ | pins in **row f, cols 50–53**, leaning over the gap | VCC 50 · GND 51 · SCL 52 · SDA 53 **if your board's labels are in that order**; otherwise keep the four columns and follow the labels |

Waveshare pin → column (the used header): GND 1 · 5V 2 · 14 3 · 13 4 · 12 5 · 11 6 · 10 7 · **9 (SCL) 8** · 46 9 · 3 10 ·
**8 (SDA) 11** · 18 12 · 17 13 · 16 14 · 15 15 · 7 16 · 6 17 · 5 18 · **4 (mic) 19** · RST 20 · 3V3 21 · **3V3 22**.

The SCD41 sits far from the ESP32 on purpose: the board's own heat made it read warm. It also keeps the mic away from
the SCD41's current pulses.

### Wires

| # | From | To | Colour | Length |
|---|---|---|---|---|
| 12 | Waveshare 3V3 `j22` | **top +** col 22 | red | short |
| 13 | Waveshare GND `j1` | **top −** col 1 | black | short |
| 9 | Waveshare 4 `j19` | mic OUT `h25` | orange | short |
| 10 | mic GND `j26` | **top −** col 26 | black | short |
| 11 | mic VCC `j27` | **top +** col 27 | red | short |
| 1 | BH1750 VCC `j31` | **top +** col 31 | red | short |
| 2 | BH1750 GND `j32` | **top −** col 32 | black | short |
| 15 | Waveshare 9 `j8` | BH1750 SCL `h33` | yellow | 10 cm |
| 14 | Waveshare 8 `j11` | BH1750 SDA `h34` | blue | 10 cm |
| 7 | BH1750 SCL `g33` | SCD41 SCL `h52` | yellow | 10 cm |
| 8 | BH1750 SDA `g34` | SCD41 SDA `h53` | blue | 10 cm |
| 5 | SCD41 VCC `j50` | **top +** col 50 | red | short |
| 6 | SCD41 GND `j51` | **top −** col 51 | black | short |

Wires 3 and 4 are gone: the BH1750's own SCL and SDA columns are now the I²C bus. The board's SCL (15) and SDA (14)
come in there, and 7 and 8 carry the bus on to the SCD41. Everything on this board runs on 3.3 V from the top rails;
the bottom rails are not used.

---

## After rebuilding

1. Meter on beep: each wire end to end, and every rail end to end.
2. Node: device tests **03, 04, 05** (`python firmware/flash.py 03` …), or just the node firmware's `status`.
   Gateway: device tests **07, 08, 09**.
3. Then the system run: `python tools/record_run.py <name> --demo`.

## Shopping note

Flat wiring is neatest with a **pre-cut jumper wire kit** (the U-shaped ones in many lengths, about 40–60 baht) instead of
10 cm Dupont wires. The layout above works with either; with Dupont wires, run them along the board edges in the order
of the table and avoid looping them over the dev boards.
