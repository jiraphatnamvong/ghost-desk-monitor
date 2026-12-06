> Part 10 of 14 · produces: the node tower (a box with the node on its front and the prism sign on top) aimed at the chair, the node kept on its breadboard and made travel-safe, the gateway in its box · several sessions in W4 (21–27 Nov); the AI model (Part 11) is recorded on the finished tower

# 10. Final build: making the hardware

This part is written for someone who has **never built hardware before**. Every part is explained in plain words, and
every step says what to do, how to check it, and what to do if it goes wrong. You do not need to know anything yet.

**What "making the hardware" means.** Until now the electronics have lived on a breadboard on the table. Now you give
them a body: something that stands on the desk, points the sensors at the chair, holds the sign up and can be carried
to another room without falling apart. Engineers call this **prototyping**: building a working first version out of
cheap, easy materials (here a cardboard box, a printed card sheet, tape and a little glue), testing it, and fixing what
does not work. It is like building with LEGO, except you cut your own bricks.

**Kept simple on purpose (redesigned 22 Nov 2026).** No foam board, no knife work, no screws: the breadboard sticks
straight onto the box, and the sign is a printed card tube you cut out with scissors and stand on the servo. Plan on
about **1–2 hours** for the tower and the sign together.

Course points this earns: **Build Quality (3 points)**: neat wiring, a tidy body, easy to move without breaking.

The drawings for this part are in [`../desk-setup/`](../desk-setup/README.md). Open
[the interactive figures](../desk-setup/desk-setup.html) (VS Code: the Live Preview extension; or double-click the file)
and click them: they come apart so you can see every piece.

| What you build | Picture |
|---|---|
| The whole desk: where everything goes | ![Your desk](../desk-setup/png/desk-setup-empty.png) |
| The node tower | ![The tower](../desk-setup/png/desk-setup-tower.png) |
| The prism sign, up close | ![The sign](../desk-setup/png/desk-setup-sign.png) |

## 10.0 Meet the parts (read this first)

Think of the node as a little robot that sits on the desk. It has a **brain**, **senses**, a **hand** and a **body**.

### The electronics: the robot

| Part | What it is, in plain words | Where it is |
|---|---|---|
| **FireBeetle 2 ESP32-S3** | The **brain**: a tiny computer. It reads the sensors, decides nothing by itself, and talks to the gateway by radio | Left end of the breadboard |
| **OV3660 camera** | The **eye**: takes one photo when the gateway asks "is there a bag on the desk?". It hangs from the brain on a thin flat cable (the **ribbon**) | On the ribbon, bent to look down |
| **LD2410 radar** | **Feels people**: it sends out radio waves and notices tiny movements, even the chest moving when someone breathes | On the breadboard, gold squares facing the chair |
| **VL53L1X distance sensor** (the **ToF**) | A **tiny laser tape measure**: it measures how far away the thing in front of it is. A person in the chair is closer than the empty chair's back | On the breadboard, little black window facing the chair |
| **TD-7120MG servo** | The **hand**: a small motor that turns to an exact angle you choose and stops there. Ours can turn up to 270° | Standing on the box top, turning post up |
| **Horn** | The small **plastic wheel** that comes in the servo's bag. It pushes onto the servo's turning post and turns with it | Between the servo and the prism |
| **Shaft** (spline) | The short **turning post** on top of the servo. It has fine teeth (the spline) so the horn cannot slip | Sticks out of the servo |
| **Breadboard** | A **plastic board full of holes** that grip wire ends, so you can build a circuit without soldering | On the tower's front |
| **1000 µF capacitor** | A **small energy bucket** next to the servo. When the servo starts it gulps power; the bucket gives it that gulp so the brain does not reset | Next to the servo plug |
| **5 V 2 A adapter** + **DC jack** | The **food**: a wall plug that gives the node power, and the round socket it plugs into | Power strip → breadboard |

### The building materials: the body

| Material | What it is | What we use it for |
|---|---|---|
| **Parcel box** (cardboard) | A post-office box | The tower: everything sits on it |
| **Printed prism net** | One A4 sheet of thin card (180–220 g) printed with the sign's three coloured faces and its caps: [prism-net-a4.pdf](../desk-setup/prism-net/prism-net-a4.pdf), one page per desk | The prism sign: cut out, fold, glue |
| **Glue stick** or clear tape | Ordinary paper glue | Closing the card tube |
| **Low-temperature glue gun** | Melts glue sticks; the glue sets in a minute | The horn under the prism, the servo's foot, the stop |
| **Velcro** (hook-and-loop) | Two strips that stick to each other and pull apart | Holding the breadboard so it can come off |
| **Double-sided foam tape** | Sticky on both sides, a little squashy | Sticking the box to the desk and the servo to the box |
| **Masking tape** | Paper tape that peels off cleanly | Marking where things go |
| **Toothpick** and **bamboo skewer** | A wooden toothpick and a kebab skewer | The sign's stop: the pin and the post |

### The tools

Scissors · ruler · ballpoint pen (to score the folds) · low-temperature glue gun · a long thin screwdriver (for the
horn's centre screw). No knife needed. Card prints at any print shop if your printer cannot take it.

> **Safety, always.**
> - The glue gun's tip and fresh glue burn. Put the gun on its stand, not on its side.
> - **Safety rule 1:** wire 11 (the adapter's 5 V to the FireBeetle) goes in **only** when USB is unplugged. Never both
>   at once. On the finished tower it stays pullable (see 10.5).
> - Unplug the node before you touch the servo or the wiring.

## 10.1 Build the tower and aim it

The AI in Part 11 learns what the sensors see from one exact spot. So you build the tower and fix its aim **first**,
then record. If the tower moves later, you record again.

![The tower, taken apart](../desk-setup/png/desk-setup-tower-apart.png)

**You need:** a parcel box with a face at least 17 cm wide and 12–30 cm tall, and at least 10 cm deep. The standard
Thai size **2A** (14 × 20 × 12 cm) stood on its 20 × 12 cm side is the one used for D01 (5 Dec): 20 wide, 12 deep,
14 tall. Size C (20 × 30 × 11 cm, stood on end) also fits. Also velcro, double-sided foam tape, packing tape, masking
tape, a weight (a small book, a power bank or a bag of coins), a ruler.

**Do:**
1. **The box.** Put the weight inside and seal the box with **packing tape** (masking tape lets go after a few days),
   seam at the back.
2. **The node.** Stick two velcro strips on the box front and the matching strips on the back of the breadboard. Press
   the breadboard on, centred left to right, with its **bottom edge 6 cm above the desk**. That puts the sensors at
   about chest height, so they look straight ahead: no plate, no wedge, no lean. (Velcro, not glue: it has to come off
   again.)
3. **The camera.** Stick the camera on the box front **1–2 cm above the breadboard**, near the FireBeetle, with a small
   square of foam tape on the back of its little board, and 2–3 more layers under its top edge so it looks **down at
   the desk top and the chair** (about 40°). Tape the middle of the ribbon flat with one strip of masking tape so it
   stops wobbling. Never fold the ribbon sharply or tape over the lens: the ribbon cracks.
4. **Place it.** Put the box at the **back of the desk, right of the laptop**, where the mirror was. Not behind the
   screen: the screen would block the laser. Take the mirror and anything shiny off the desk; metal and mirrors confuse
   the radar.
5. **Turn it.** Turn the box about **30° toward the chair**, so the breadboard faces where your chest is when you sit.
6. **Fix it.** Stick the box down with foam tape. Draw round it with **masking tape**, and tape an L at each front leg
   of the empty, pushed-in chair. Take a photo. These marks let you put everything back exactly.

**Check** (gateway on USB, Serial Monitor open; commands from Part 7):
- [ ] With the chair **empty**, type `cal 1`: it prints `[cal] D01 empty chair = … mm (saved)`.
- [ ] Sit down: the distance drops by **at least 150 mm**. The figure is drawn geometry (0.96 m empty, 0.64 m to a chest); on
  the real D01 tower (5 Dec) it was measured at 1.40 m empty and 0.67 m seated.
- [ ] Sit still: `log person` shows `still2` and `still3` far above their empty values. (If the gateway runs the if-else
  baseline, `state` drops to `person=0` after about 50 s, because the baseline only reads gates 0–1 and the LD2410
  reports still energy there as 0; the camera check then keeps the desk IN_USE. That is the baseline's limit, not the
  tower's: [problems P3](../team/problems.md#p3). With `USE_NODE_AI 1`, as since 5 Dec, the node's model also reads
  gates 2–6 and holds a still person: 100 % for 60 s in the 5 Dec live test.)
- [ ] The camera sees the desk top and the chair. The firmware never stores a photo; to look through the camera, use
  the CameraWebServer example ("Want to see the picture?" under test 02 in
  [`firmware/device-tests/README.md`](../../firmware/device-tests/README.md)), then flash the node again.

**If it goes wrong:** move the breadboard on its velcro, then `cal 1` again.
- The empty-chair distance is **much longer than the chair** (well over 1 m): the laser goes over the chair's back to
  the wall. Move the breadboard **2 cm lower**.
- The empty-chair distance is **short** (under about 0.5 m): the laser hits the desk top. Move the breadboard **2 cm
  higher**.
- The distance barely changes when you sit: the laser hits the laptop screen. Slide the tower 5 cm right or turn it a
  little more toward you.
- `still2`/`still3` barely change when you sit: the radar faces the wrong way (gold squares must face you) or
  something metal is in front of it.
- Both boards print `[wifi] joining … FAILED`: the phone hotspot is on 5 GHz. Switch it to 2.4 GHz (iPhone: Maximize
  Compatibility; Android: AP band 2.4 GHz); the boards rejoin by themselves.

Write down the box height, the turn and the breadboard's height: the report needs them.

## 10.2 The prism sign

The sign is a **triangular tube of printed card** with three coloured faces: **pink IN USE**, **yellow AWAY**,
**green FREE**. It **stands upright on the servo** like a little lighthouse, and the servo turns it a third of a turn
(120°) at a time so a different face points at the room. Because it turns about an upright line, its own weight cannot
turn it, so it does not need careful balancing; and at about 6 g it is nothing for the servo.

![The sign, taken apart](../desk-setup/png/desk-setup-sign-apart.png)

What holds what: **prism → horn (glue) → shaft → servo → foam tape → box top**. The printable sheet
[sign-drawing-a4.pdf](../desk-setup/sign-drawing-a4.pdf) has this picture with numbered parts and the sizes.

**You need:** the printed net ([prism-net-a4.pdf](../desk-setup/prism-net/prism-net-a4.pdf), your desk's page) on
180–220 g card, scissors, a ruler, a ballpoint pen, a glue stick, the glue gun, the servo with its round horn,
double-sided foam tape, 1 toothpick, 1 bamboo skewer.

**Do:**
1. **Print the net** at **100 % (Actual size)** on thin card. The bar at the top must measure 5.0 cm; if not, the
   printer scaled it. (A print shop can print on card if your printer cannot.)
2. **Make the tube.** Cut along the solid lines. Score the dashed lines with the pen along the ruler (press firmly, so
   the card folds cleanly), fold them away from the print, and glue the side tab inside the IN USE edge: a triangular
   tube, print outside, words upright.
3. **Close the bottom.** Fold the three bottom tabs in. Glue the **bottom cap** under them, then the **doubler** under
   the cap, centre marks outside. The top stays open.
4. **Glue the horn on.** First poke a **hole about 5 mm wide through the centre cross** (cap and doubler together)
   with the skewer: the horn's centre screw goes in through it later. Then put the round horn under the bottom,
   **flat side against the card, hub (the collar with the toothed hole) facing down**, its centre hole under the card's
   hole, and fix it with the glue gun. Be generous: a full ring of glue round the horn's edge, since thin card holds
   only where the glue is; keep glue out of the centre hole.
   **Check:** hold the horn and spin the prism. It turns evenly, without wobbling.
5. **Stand the servo on the box.** Turning post up, over the **middle of the box top**. Two layers of foam tape under its
   foot, press it down, then run a bead of glue round the foot. Lead the servo's cable down the box's right side to the
   breadboard's servo plug.
6. **Put the prism on.** Plug in the node (USB or adapter, never both). On the node's Serial Monitor type `0`: the servo
   goes to 0°. Press the horn onto the turning post with **pink IN USE facing the chair**, then tighten the horn's
   centre screw with a long thin screwdriver through the open top.
7. **Check the order.** Type `1`: yellow AWAY should face the chair. Type `2`: green FREE. If AWAY and FREE come up the
   other way round, your servo turns the other way; swap them in software: `set 1 2278` then `set 2 1389`.
8. **Square the faces.** `p <us>` tries a position (for example `p 1400`), `set <face> <us>` saves it (for example
   `set 1 1400`), `faces` shows what is saved.
9. **The stop.** Glue a toothpick into the corner marked **pin** on the net, 1 cm above the bottom, pointing straight
   out, about 1.5 cm sticking out. Type `p 2278` (the face that is turned furthest), see where the pin is, and push a
   **9 cm piece of skewer** upright into the box top, **5 cm from the turning post** and a little further along the way
   the sign turns (the **post**). Glue it. If the servo ever turns too far, the pin hits the post. This is the course's
   safety rule for moving parts (M7), together with the firmware stopping the servo 0.9 s after each move.
   **Test:** `p 2500` turns to the very end: the pin meets the post and stops.

**Check:**
- [ ] Each face sits straight toward the room and stops in the same place every time.
- [ ] The servo goes quiet about 1 s after each move.
- [ ] `soak` (50 moves) finishes with no restart.

**If it goes wrong:**
- The prism wobbles as it turns: the horn is not on the centre mark. Pull the prism off, re-glue the horn.
- The servo hums all the time: the prism rubs the post or the box; give it a few millimetres of space.
- The servo tilts or comes loose: more glue round its foot.
- The node restarts when the sign turns (`BROWNOUT` on the Serial Monitor): the 1000 µF capacitor is missing or the
  wrong way round (stripe on −), or the node runs on USB instead of the adapter.

## 10.3 Look after the camera and the distance sensor

- Keep the distance sensor's little black window **uncovered**. Plastic or clear sheet in front of it reflects the
  laser back and the distance goes wrong.
- If you add a cover over the board later, cut a hole for the camera lens and leave the sensor's window open.
- After any change, `cal 1` again with the chair empty.

## 10.4 Check the radar

The radar sits on the breadboard, so it moves with the tower. Every time the tower is moved or rebuilt, sit still for
one minute and check `state` shows `person=1` the whole time. Keep fans, curtains and mirrors out of its view.

## 10.5 Make the breadboard travel-safe

The team keeps the circuit on its breadboard (decided 22 Nov 2026): no perfboard, no soldering. A breadboard holds
each wire only by friction, so a bump can pull one out. These steps stop that.

**Do:**
1. **Push every wire and module all the way in.** A part half in its hole works on the table and fails after a move.
2. **Short, flat wires.** Where a jumper loops high, swap it for a shorter one or bend it flat along the board, so
   nothing snags.
3. **Tape across the rows.** A strip of masking tape over the long wires holds them down. Leave the FireBeetle's USB-C
   port, the radar, the distance sensor's window, the camera and wire 11 uncovered.
4. **Take the pull off the board.** Cable-tie the servo lead and the adapter's DC lead to the box with a little slack,
   so a tug on a cable pulls the box, not a wire out of the breadboard.
5. **Keep wire 11 easy to pull.** It comes out before USB goes in (safety rule 1). A small tab of tape on it helps.
6. **Keep the 1000 µF capacitor** across the servo's + and − beside the servo plug, stripe on −, as on the bench.
7. **Photograph the board** from above, close enough to read the hole numbers. If a wire falls out, put it back from
   the photo and the [breadboard layout](../wiring/breadboard-layout.md).

You rarely need USB on a finished node: updates go over Wi-Fi ([step 11.6](11-ai-model.md#116-the-fallback-e6-updates-over-wi-fi-instead-of-e7)).

**Check:**
- [ ] Hold the tower and tilt it gently each way: no wire moves, and the node stays linked (LED on).
- [ ] Every connection in the step 5.11 table still beeps end to end.
- [ ] Adapter in (USB out): the node boots, links to the gateway, and `soak` passes.

**If it goes wrong:** a part reports `FAIL` or the node restarts after a move: a wire has slipped. Compare the board
with your photo, then run that part's device test ([`firmware/device-tests/`](../../firmware/device-tests/README.md)).

The second node needs its own breadboard: the kit has only two (one for D01, one for the gateway). See
[Part 12](12-second-node.md).

## 10.6 The gateway box

The gateway measures the room (CO₂, light, sound), so its box must **let air, light and sound in**.

**Do:**
**Status 6 Dec:** the gateway is still on a bare breadboard. A **size B parcel box** is planned for it on 6–7 Dec (the owner buys it on 6 Dec); tick the checks below once it is in.

1. The gateway is on a breadboard too: peel the paper off the breadboard's sticky back and stick it to the floor of a
   parcel box (no standoffs needed). Leave the jumper wires plugged in.
2. **Leave the top open**: fold the lid flaps down inside the box (or cut them off). Air, light and sound then reach
   the sensors with no holes to cut, and the USB-C cable runs over the edge.
3. Label every wire as in [`firmware/gateway/pins.h`](../../firmware/gateway/pins.h).
4. Power it from a **5 V phone charger**, so it runs 24 h without a laptop.

Want it closed instead (the drawing on the site's Hardware page shows this version)? Then cut a **vent** for the SCD41,
a **clear window or hole** over the BH1750, a **hole** by the microphone and a **slot** for the USB-C cable.

**Check:**
- [ ] Breathe near the box, cover it with your hand and clap: CO₂, light and sound change in the next minute's `[room]`
  line or on the dashboard.
- [ ] The box can be moved and set up in a new place **within 5 minutes**.

If the readings stop following the room once boxed, something blocks the opening ([troubleshooting](troubleshooting.md)).

## 10.7 Finish

- [ ] Cable ties, heat-shrink and foam tape: nothing hangs loose.
- [ ] A label on the end of every wire.
- [ ] Each desk's QR card in a small stand next to the tower ([step 8.5](08-dashboard.md) prints the cards).
- [ ] A small notice at each desk: there is a camera, it takes a photo only when the desk is checked, and photos are not
  stored ([`problems.md`](../team/problems.md) F5). Print the pack in [`docs/desk-setup/print/`](../desk-setup/print):
  [`desk-cards.pdf`](../desk-setup/print/desk-cards.pdf) (the QR cards) and
  [`camera-notice-a4.pdf`](../desk-setup/print/camera-notice-a4.pdf) (the camera notice).

## 10.8 Done-when test: move it

**Do:** carry the whole desk setup (tower, sign, QR card) to another room, set it up again, and time it.

**Check:**
- [ ] Set up again **within 10 minutes**, and everything works: the boot line says `camera=ok tof=ok radar=ok`, the link
  LED is on, `cal 1` run again with the chair empty, the sign's faces still straight, one `snap 1` answered correctly.
- [ ] The gateway box moved and set up within 5 minutes (10.6).

**Check (for the whole part):**
- [ ] Tower built, aimed and its sizes written down (before Part 11's recording).
- [ ] Sign on, faces tuned, `soak` passed.
- [ ] Breadboard made travel-safe (10.5); gateway in its box.
- [ ] The move test passed.

## Words you will meet

| Word | Meaning |
|---|---|
| Prototype | A working first version, made quickly from easy materials, to test and improve |
| Mechanical design | Deciding the shapes and sizes, and how the parts hold each other |
| Fabrication | Making the parts: cutting, gluing, drilling |
| Assembly | Putting the made parts together in the right order |
| Enclosure | The box or case that holds and protects electronics |
| Form factor | A device's physical shape and size, e.g. "a 20 × 12 × 14 cm tower" |
| Horn, shaft, spline | The servo's plastic wheel, its turning post, and the fine teeth on that post |
| Brown-out | The power dipping for a moment so the board restarts |

---

[← Part 9](09-desk-rule.md) · Next: [Part 11 · AI model →](11-ai-model.md)
