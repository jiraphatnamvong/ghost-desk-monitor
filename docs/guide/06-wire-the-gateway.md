> Part 6 of 14 · produces: the gateway wired on its breadboard with its three room sensors (15 numbered wires, all on 3.3 V) · about 1 h

# 6. Wire the gateway

Someone else can do this part at the same time as Part 5. Wire on the **GATEWAY** breadboard (step 5.2 covers how a breadboard works and the rail beep test). Its rails are **+ = 3.3 V** and **− = GND**. **Nothing on the gateway uses 5 V.** The board itself runs from its USB-C port: the laptop on the bench, a 5 V phone charger for long runs.

The board in the diagrams lies with the antenna end at the top and the USB-C port at the bottom. Its pins are printed with their GPIO numbers. Two pins matter for power: **`3V3` is the top-left pin** and the **`GND` you use is the bottom-left pin**.

**Never wire anything to these Waveshare pins:** 0, 3, 45, 46 (start-up), 19, 20 (USB), 35, 36, 37 (memory), 38 (the RGB LED).

The safety rules of [step 5.1](05-wire-the-node.md#51-safety-rules) apply here too: wire with the USB cable unplugged.

## 6.1 Gateway step 1: 3.3 V rails and the I²C bus columns (wires 12–15)

![Gateway step 1: rails and bus columns](../wiring/png/gateway-1-rails.png)

The two I²C sensors share two wires, SDA and SCL. Each bus gets a breadboard column of its own: the five holes of a column are joined, so every wire in that column is on that bus.

**Do (USB unplugged):**
1. Pick one free column **above** the centre gap and label it **"SCL bus"**, and one free column **below** the centre gap and label it **"SDA bus"**. With the gap between them, the two buses can never touch.
2. Add the wires:
   - [ ] Wire **12** (yellow): Waveshare `3V3` (top-left pin) → **+ rail**
   - [ ] Wire **13** (black): Waveshare `GND` (bottom-left pin) → **− rail**
   - [ ] Wire **14** (teal): **SDA bus** column → Waveshare `8`
   - [ ] Wire **15** (blue): **SCL bus** column → Waveshare `9`

Wires 14 and 15 cross on the way to the board; that is fine.

**Check:**
1. Meter on beep: + rail to − rail must **not** beep, and the SDA bus column must not beep to the SCL bus column.
2. Plug the Waveshare's USB into the laptop and measure + rail to − rail: **3.2–3.4 V**.
3. Unplug USB.

## 6.2 Place the three sensors

**Do:** push the BH1750, SCD41 and MAX4466 headers into row e of the breadboard, each in its own columns. Write down which column is which pin.

## 6.3 Gateway step 2: BH1750 light sensor (wires 1–4)

![Gateway step 2: BH1750](../wiring/png/gateway-2-light.png)

SCL and SDA go into the bus columns, not straight to the board.

**Do (USB unplugged):**
- [ ] Wire **1** (yellow): BH1750 **VCC** → + rail (3.3 V)
- [ ] Wire **2** (black): BH1750 **GND** → − rail
- [ ] Wire **3** (blue): BH1750 **SCL** → **SCL bus** column
- [ ] Wire **4** (teal): BH1750 **SDA** → **SDA bus** column
- [ ] BH1750 **ADDR**: leave it **unconnected**. That keeps its address at 0x23.

## 6.4 Gateway step 3: SCD41 CO₂ sensor (wires 5–8)

![Gateway step 3: SCD41](../wiring/png/gateway-3-co2.png)

SCD41 boards from different sellers order their pins differently. **Wire by the names printed on your board**, not by position. The diagram uses the common order VCC · GND · SCL · SDA.

**Do (USB unplugged):** each into the next free hole of its rail or bus column.
- [ ] Wire **5** (yellow): SCD41 **VCC** → + rail (3.3 V)
- [ ] Wire **6** (black): SCD41 **GND** → − rail
- [ ] Wire **7** (blue): SCD41 **SCL** → **SCL bus** column
- [ ] Wire **8** (teal): SCD41 **SDA** → **SDA bus** column

Its address is 0x62, so it shares the bus with the BH1750 (0x23) without a clash. If your SCD41 board has no pull-up resistors of its own, keep the BH1750 wired: its pull-ups serve both.

## 6.5 Gateway step 4: MAX4466 microphone (wires 9–11)

![Gateway step 4: MAX4466](../wiring/png/gateway-4-mic.png)

OUT goes to GPIO 4, an ADC1 pin: ADC2 pins stop reading once Wi-Fi is on. At rest the output sits at half the supply, about 1.65 V.

**Do (USB unplugged):**
- [ ] Wire **9** (violet): MAX4466 **OUT** → Waveshare `4`
- [ ] Wire **10** (black): MAX4466 **GND** → − rail
- [ ] Wire **11** (yellow): MAX4466 **VCC** → + rail (3.3 V)

The tiny screw on the back of the MAX4466 sets the gain. Leave it for now; step 7.6 says when to turn it.

## 6.6 Every gateway wire, checked

**Do (USB unplugged):** go down the list and touch each wire as you tick it, then compare the bench with the map.

| Done | # | From | To |
|---|---|---|---|
| [ ] | 1 | BH1750 VCC | + rail (3.3 V) |
| [ ] | 2 | BH1750 GND | − rail |
| [ ] | 3 | BH1750 SCL | SCL bus column (→ `9`) |
| [ ] | 4 | BH1750 SDA | SDA bus column (→ `8`) |
| [ ] | 5 | SCD41 VCC | + rail |
| [ ] | 6 | SCD41 GND | − rail |
| [ ] | 7 | SCD41 SCL | SCL bus column (→ `9`) |
| [ ] | 8 | SCD41 SDA | SDA bus column (→ `8`) |
| [ ] | 9 | MAX4466 OUT | `4` |
| [ ] | 10 | MAX4466 GND | − rail |
| [ ] | 11 | MAX4466 VCC | + rail |
| [ ] | 12 | Waveshare `3V3` (top left) | + rail |
| [ ] | 13 | Waveshare `GND` (bottom left) | − rail |
| [ ] | 14 | SDA bus column | Waveshare `8` |
| [ ] | 15 | SCL bus column | Waveshare `9` |
| [ ] | – | BH1750 ADDR | no wire |

![Gateway: every wire at once](../wiring/png/gateway-map.png)

Wire numbers restart on each board: gateway wire 11 (MAX4466 VCC) is an ordinary wire. "Dashed = only while USB is unplugged" is the **node's** wire 11.

**Check:**
- [ ] + rail to − rail: no beep. SDA bus to SCL bus: no beep.
- [ ] Nothing on a pin from the "never wire" list above.
- [ ] USB in: + rail to − rail reads 3.2–3.4 V. Unplug again.

**If it fails:** a beep between the bus columns means a wire landed in the wrong column or a bus column sits on the wrong side of the gap. No 3.3 V: wire 12 is not on the top-left `3V3` pin, or wire 13 is not on the bottom-left `GND`.

The sensors are proven in step 7.6, when the gateway firmware reports `[room] SCD41 ok, BH1750 ok` and posts its first readings.

---

[← Part 5](05-wire-the-node.md) · Next: [Part 7 · Flash and first run →](07-flash-and-first-run.md)
