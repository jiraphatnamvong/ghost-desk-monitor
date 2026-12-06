> Part 4 of 14 · produces: header pins on every board, each LD2410 on its adapter board, a DC jack with leads and a marked + lug for each desk · about 1–1.5 h

# 4. Soldering

Do both node sets now (two radars, two VL53L1X, two DC jacks), even though FireBeetle #2 may not have arrived: it saves a session later.

## How to solder a joint

Set the iron to about **330 °C**. Wipe the tip on the damp sponge and put a little solder on the tip (tinning). For each joint:

1. Touch the tip to the pad **and** the pin together for 1–2 s.
2. Feed solder into the joint, not onto the iron.
3. Take the solder away, then the iron.

A good joint is a shiny little cone; a bad one is a ball or dull grey. Use the desoldering wick to remove a blob that joins two pins. Put the iron back in its stand every time you let go of it.

## 4.1 Headers on the FireBeetle 2 (if they are not already on)

**Do:**
1. Push the **long** ends of two header strips into the breadboard, spaced to match the board's two rows of holes.
2. Lay the FireBeetle on top, printed side up, so the short ends poke through.
3. Solder **one corner pin** of each strip and check the board sits flat. If it is crooked, re-melt that one pin and press it flat.
4. Solder the rest of the pins.

**Check:** every pin has a shiny cone, and no two neighbours are joined (beep-test any that look close: they must not beep).

## 4.2 LD2410 onto its adapter board

The LD2410's own pins are too fine for a breadboard, so it sits on a 2.54 mm adapter board.

**Do:**
1. Look at the LD2410's pin labels and write them down **in the order you see them**. The Hi-Link manual gives pins 1 to 5 as **OUT · TX · RX · GND · VCC**; trust the printing on your board.
2. Push the LD2410's small pins into the adapter's fine-pitch holes, solder them, and trim the leftover legs.
3. Solder a 5-pin header into the adapter's 2.54 mm side.
4. Write the pin names on the adapter with a marker or a strip of tape, in the same order as the LD2410.

**Check:** beep from each LD2410 pin to its 2.54 mm pin. All five beep, and no pin beeps to its neighbour.

The side with the gold squares is the antenna: later it faces the person in the chair.

## 4.3 Headers on the sensor boards

**Do:** same method as step 4.1 for each board:

- [ ] VL53L1X × 2 (6 pins: VCC GND SCL SDA GPIO1 XSHUT)
- [ ] BH1750 (5 pins)
- [ ] SCD41 (4 pins; **read this board's own labels**: the order differs between sellers)
- [ ] MAX4466 (3 pins)

**Check:** shiny cones, no bridges, and you can read every pin label.

## 4.4 Find which DC jack lug is +

A female DC jack has 2 or 3 metal lugs. You need to know which one carries +5 V before anything is connected to it.

**Do:**
1. Plug the adapter into the wall and push its plug into the jack.
2. Meter on **20 V DC**. Hold the black probe on one lug and the red probe on another, trying each pair.
3. When it reads **+5.0 V** (no minus sign), the red probe is on the **+** lug and the black probe on the **−** lug. A reading of −5 V means swap them.
4. Unplug the adapter. Mark the + lug with red tape.

**Check:** you know which lug is +, and it is marked. Repeat for the second jack and adapter.

## 4.5 Leads on the DC jack

**Do:**
1. Strip 5 mm off a red and a black wire, each about 15 cm long. (The equipment list suggests cutting up M-M jumper wires for these leads.)
2. Solder **red to the + lug** and **black to the − lug**. If there is a third lug, leave it empty.
3. Solder a single header pin onto the far end of each wire, so it plugs into the breadboard. Insulate the lugs with tape or heat-shrink.
4. Plug the adapter in and measure across the two header pins.

**Check:** red pin to black pin reads **+4.9 to +5.3 V**. Unplug the adapter. Repeat for the second jack.

**If it fails:** a minus sign means red and black are on the wrong lugs (go back to step 4.4). Nothing at all: a joint is not making contact, or the adapter is not on.

## 4.6 Look at the capacitor

**Do:** find the **stripe** on each 1000 µF capacitor. The leg on the striped side is **−** and is also the shorter one. Do not trim the legs yet: the long leg is how you tell + from − on the breadboard.

**Check (for the whole part):**
- [ ] FireBeetle 2 and every sensor board has headers; no bridged pins.
- [ ] Both LD2410s are on adapters, with their pin names written on.
- [ ] Both DC jacks have leads, the + lug is marked, and each reads +4.9 to +5.3 V.

---

[← Part 3](03-cloud.md) · Next: [Part 5 · Wire the node →](05-wire-the-node.md)
