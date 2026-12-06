> Part 5 of 14 · produces: desk node D01 wired on its breadboard (17 numbered wires and the capacitor), checked wire by wire before any power-up · about 1.5–2 h

# 5. Wire the node

You wire the whole node in four steps, then check every wire against the map. You do not power it up to run firmware in this part: Part 7 does that, once the gateway is wired too. If a device ever reports FAIL later, its one-device test ([`firmware/device-tests/`](../../firmware/device-tests/README.md)) uses these same wire numbers.

Every wire has one number everywhere: in this guide, on the diagrams in [`docs/wiring/png/`](../wiring/png), on the website's Wiring page and in the device tests. The colours below match the diagrams; any colour works, but keeping them makes checking easier.

## 5.1 Safety rules

Read them out loud once, as a team.

1. **Never power the node from USB and the adapter at the same time.** Wire 11 (FireBeetle `VCC` → + rail) is the only link between them. **Whenever USB is plugged into the FireBeetle, wire 11 is unplugged.** Two supplies joined through a pin can push current into each other.
2. **Wire with the power off.** Unplug USB and the adapter, add wires, check, then power up.
3. **5 V vs 3.3 V.** Only three things go on 5 V: the LD2410 VCC, the servo red wire and the FireBeetle VCC. The VL53L1X and **everything on the gateway** use 3.3 V.
4. **The capacitor has a direction.** The stripe and the short leg are **−** and go to GND. Backwards, it can pop.
5. **All grounds are joined.** Adapter −, FireBeetle GND, servo black or brown, and sensor GNDs all meet on the − rail. Without a shared ground the servo's signal is distorted.
6. If anything gets hot or smells: **unplug everything first**, then look.

## 5.2 Breadboard basics

The MB-102 breadboard:
- The middle has numbered **columns**. In each column, holes **a–e** are joined together, and holes **f–j** are joined together. The gap in the middle separates the two halves.
- The long rows along the edges are the **rails**: the red line is **+**, the blue line is **−**. On many MB-102 boards each rail is **cut in half** in the middle.
- On the node, use the bottom rail pair: **+ = 5 V**, **− = GND**.

**Do:**
- [ ] Meter on beep (step 1.2). Beep each rail from end to end. If one half does not beep with the other, put a short jumper across the gap so the whole rail is one piece. Do this on **both** breadboards.
- [ ] Label one breadboard **NODE** and the other **GATEWAY**.

**Check:** each rail beeps end to end; + and − never beep to each other.

## 5.3 Where the FireBeetle goes, and how its pins are named

Try pushing the FireBeetle across the middle gap of the breadboard.
- **If at least one hole is still free beside each pin,** leave it there and wire into those free holes with M-M jumpers.
- **If not,** keep it off the breadboard beside it and use **M-F** jumpers: the M end goes in the breadboard, the F end slides onto the FireBeetle pin.

The steps name each FireBeetle pin by the text printed next to it on the **front** of the board, with its GPIO number in brackets: `SCK` (GPIO 17). The GPIO number itself is printed on the **back** (`IO17/SCK`). The diagrams show the board face up with USB-C at the top. **Always match by the printed label, never by counting pins.**

**Never wire anything to these FireBeetle pins:** `SDA` (GPIO 1), `SCL` (GPIO 2), `A0` (GPIO 4), `A1` (GPIO 5), `A2` (GPIO 6), `D5` (GPIO 7), `A3` (GPIO 8): the camera uses them. Also leave `D9` (GPIO 0) and `D2` (GPIO 3) (start-up pins), `TX`/`RX` (serial) and the USB pins alone. GPIO 35–37 belong to the memory and are not on the headers.

## 5.4 Which power setup when

Every later step names one of these setups. Change setups only with everything unplugged (rule 2).

| Setup | Adapter | USB | Wire 11 | TEMP jumper | Used for |
|---|---|---|---|---|---|
| **A · Wiring** | out | out | – | – | adding, moving or checking any wire |
| **B · Bench** | in | in | **out** | out | flashing and running the node firmware, tuning the sign, the soak on Serial, device test 05 |
| **C · Adapter only** | in | out | **in** | out | the adapter-only soak, the demo, the 24 h run, the final build |
| **D · Radar test** | out | in | out | **in** | device test 03 only: the radar needs 5 V, and TEMP lets USB feed the + rail |
| **E · USB only** | out | in | out | out | device tests 01, 02, 04 |

Setup B is safe because wire 11 is out: the board runs from USB, the radar and servo run from the adapter, and the two supplies share only GND.

## 5.5 Node step 1: rails and DC jack (wires 16, 17)

![Node step 1: DC jack to the rails](../wiring/png/node-1-power.png)

**You need:** the DC jack with leads (step 4.5), its adapter, the meter. Setup A.

**Do:**
- [ ] Wire **16** (red): DC jack **+** lead → **+ rail**, at the right-hand end
- [ ] Wire **17** (black): DC jack **−** lead → **− rail**, at the right-hand end

**Check:**
1. **Before power:** meter on beep, probes on the + rail and the − rail. **It must NOT beep.** A beep means something is shorting the rails: find it before going on.
2. Plug the adapter in and measure + rail to − rail: **4.9–5.3 V**.
3. **Unplug the adapter.**

## 5.6 Place the radar and the distance sensor

**Do:**
1. Push the LD2410 adapter's 5 header pins into the breadboard on the left, all in **row e**, each in its own column (for example columns 5–9).
2. Push the VL53L1X's 6 header pins into **row e** further along (for example columns 15–20), with the sensor window facing up and away from you.
3. Write down which column is which pin. A strip of tape on the breadboard works well.

You now plug jumpers into rows a–d of the **same column** as each pin.

## 5.7 Node step 2: the LD2410 radar (wires 1–5, 12)

![Node step 2: radar](../wiring/png/node-2-radar.png)

**Do (setup A):**
- [ ] Wire **1** (green): LD2410 **TX** → FireBeetle `SCK` (GPIO 17)
- [ ] Wire **2** (orange): LD2410 **RX** → FireBeetle `D6` (GPIO 18)
- [ ] Wire **3** (violet): LD2410 **OUT** → FireBeetle `MI` (GPIO 16)
- [ ] Wire **4** (red): LD2410 **VCC** → **+ rail** (5 V)
- [ ] Wire **5** (black): LD2410 **GND** → **− rail**
- [ ] Wire **12** (black): FireBeetle `GND` → **− rail** (it stays for good)

TX goes to the board's *receive* pin (GPIO 17) and RX to its *send* pin (GPIO 18). They cross over, and that is correct. The radar needs 5 V but talks at 3.3 V, which the ESP32-S3 accepts.

The diagram also shows the dashed **TEMP** jumper (FireBeetle `VCC` → + rail). You only need it for device test 03 (setup D: adapter **unplugged**, USB in), and it comes out as soon as that test passes. It joins the same two points as wire 11, so leaving it in would connect USB and the adapter the moment both are plugged in, which rule 1 forbids. Mark it with a strip of tape: "TEMP".

**Check:** beep the + and − rails again: no steady beep.

## 5.8 Node step 3: the VL53L1X distance sensor (wires 6–10)

![Node step 3: distance sensor](../wiring/png/node-3-tof.png)

**Do (setup A):**
- [ ] Wire **6** (yellow): VL53L1X **VCC** → FireBeetle `3V3`. **3.3 V, not the 5 V rail.**
- [ ] Wire **7** (black): VL53L1X **GND** → **− rail**
- [ ] Wire **8** (blue): VL53L1X **SCL** → FireBeetle `D3` (GPIO 38)
- [ ] Wire **9** (teal): VL53L1X **SDA** → FireBeetle `D7` (GPIO 9)
- [ ] Wire **10** (pink, optional): VL53L1X **GPIO1** → FireBeetle `MO` (GPIO 15). The firmware does not use it yet.
- [ ] VL53L1X **XSHUT**: leave it **unconnected**

Wires 8 and 9 do **not** go to the pins printed `SDA` (GPIO 1) / `SCL` (GPIO 2), even though those are named SDA and SCL. Those belong to the camera; the distance sensor gets its own pair.

Peel the protective film off the VL53L1X lens if there is one, and keep wires away from the lens.

**Check:** beep the rails again: no steady beep.

## 5.9 Node step 4: servo and capacitor (wires 13–15, C1)

![Node step 4: servo and capacitor](../wiring/png/node-4-servo.png)

**You need:** the servo with **no horn or arm on it yet**, the 1000 µF capacitor, a white, a red and a black jumper.

The servo draws its power straight from the 5 V rail, never from a board pin. The capacitor stands across the rails right beside the servo wires and covers the current spike when the servo starts moving, so the board does not reset.

**Do (setup A):**
- [ ] Wire **13** (white): servo **S**, the signal (orange or white wire) → FireBeetle `D12` (GPIO 12)
- [ ] Wire **14** (red): servo **+** (red wire) → **+ rail**
- [ ] Wire **15** (black): servo **−** (brown or black wire) → **− rail**
- [ ] **C1** long leg (+) → **+ rail**, in the hole right next to wire 14
- [ ] **C1** striped leg (−) → **− rail**, in the hole right next to wire 15

**Check (power off):** beep + rail to − rail. It may beep for a moment while the capacitor charges from the meter, then stop. A **steady** beep means a short, often a backwards capacitor.

## 5.10 Wire 11: the last wire, and why it is allowed

Wire 11 (red, dashed on the map): FireBeetle `VCC` → **+ rail**. It feeds the board from the adapter, so the node runs with no USB cable (setup C).

DFRobot's wiki for the FireBeetle 2 ESP32-S3 (DFR0975) lists VCC as both a **5 V DC input** and an output (the USB voltage while USB powers the board), so the adapter may feed the board through VCC. The wiki does not say whether a diode separates USB from VCC, which is why rule 1 stays: **never USB and wire 11 at the same time.**

**Do:** nothing yet. Wire 11 goes in for the first time in step 7.8. Lay it beside the board, labelled "11 · only with USB out".

**Check:** you can say why wire 11 comes out whenever USB goes in.

## 5.11 Every node wire, checked

**Do (setup A):** go down this list and touch each wire as you tick it. Then compare the bench with the map below, pin by pin.

| Done | # | From | To |
|---|---|---|---|
| [ ] | 1 | LD2410 TX | `SCK` (GPIO 17) |
| [ ] | 2 | LD2410 RX | `D6` (GPIO 18) |
| [ ] | 3 | LD2410 OUT | `MI` (GPIO 16) |
| [ ] | 4 | LD2410 VCC | + rail (5 V) |
| [ ] | 5 | LD2410 GND | − rail |
| [ ] | 6 | VL53L1X VCC | `3V3` |
| [ ] | 7 | VL53L1X GND | − rail |
| [ ] | 8 | VL53L1X SCL | `D3` (GPIO 38) |
| [ ] | 9 | VL53L1X SDA | `D7` (GPIO 9) |
| [ ] | 10 | VL53L1X GPIO1 | `MO` (GPIO 15), optional |
| [ ] | 11 | FireBeetle `VCC` | + rail, **only when USB is unplugged** (not in yet) |
| [ ] | 12 | FireBeetle `GND` | − rail |
| [ ] | 13 | Servo S (orange or white) | `D12` (GPIO 12) |
| [ ] | 14 | Servo + (red) | + rail |
| [ ] | 15 | Servo − (brown or black) | − rail |
| [ ] | 16 | DC jack + | + rail |
| [ ] | 17 | DC jack − | − rail |
| [ ] | C1 | Capacitor + / − | + rail / − rail, beside wires 14 / 15, stripe on − |
| [ ] | – | TEMP jumper | **not** in |

![Node: every wire at once](../wiring/png/node-map.png)

**Check before the first power-up:**
- [ ] + rail to − rail: no steady beep.
- [ ] Nothing is on a camera pin (step 5.3).
- [ ] Adapter in, USB out, wire 11 out: + rail to − rail reads 4.9–5.3 V. Unplug the adapter again.

**If it fails:** a steady beep after adding a step's wires means that step's wires hold the short: take them out one at a time until the beep stops. Wrong voltage: go back to step 5.5.

---

[← Part 4](04-soldering.md) · Next: [Part 6 · Wire the gateway →](06-wire-the-gateway.md)
