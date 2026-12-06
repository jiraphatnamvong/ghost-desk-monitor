# Desk setup

Where the test desk's parts stand, how the node tower and the prism sign are built, and the numbers that aim the
sensors. The wiring of the boards themselves is in [`../wiring/`](../wiring/README.md); the build steps are in
[guide part 10](../guide/10-final-build.md).

| File | What it is |
|---|---|
| [desk-setup.html](desk-setup.html) · [light](desk-setup-light.html) | The interactive figures: Fig 1 your desk, Fig 2 the node tower, Fig 3 the prism sign up close |
| [sign-drawing-a4.pdf](sign-drawing-a4.pdf) | A4 drawing sheet of the prism sign: pinned exploded view, parts list, specification, build steps |
| [prism-net/](prism-net/) | Printable A4 net of the prism, cut with scissors and fold: one page per desk, D01 and D02 |
| [print/](print/) | The print pack: [desk-cards.pdf](print/desk-cards.pdf) (the QR desk cards) and [camera-notice-a4.pdf](print/camera-notice-a4.pdf) (the camera notice for each desk; source `camera-notice-a4.tex`) |
| [png/](png/) | Stills of Fig 1, Fig 2 and Fig 3 (taken apart too) for this page, the build guide and the report |
| [build.mjs](build.mjs), [sign.mjs](sign.mjs) | Draw the figures (Fig 3 lives in `sign.mjs`); `kit/` is the vendored anatomy kit they use |
| [sign-sheet.mjs](sign-sheet.mjs) | The spec the anatomy kit's print script turns into the A4 sheet |

## Rebuilding

```bash
node docs/desk-setup/build.mjs            # desk-setup.html (dark)
node docs/desk-setup/build.mjs --light    # desk-setup-light.html, needed for the PNGs and the sheet
node <anatomy skill>/scripts/print.mjs docs/desk-setup/sign-sheet.mjs --format drawing --png
```

The sheet's print script also writes `sign-drawing-a4.html`, its source page; it is not kept in Git.

The info site shows the three figures from `site/public/figures/`. After changing a figure, re-export them with
`node docs/desk-setup/build.mjs --light --embed site/public/figures` (and copy a new `sign-drawing-a4.pdf` there too).

## Where the node stands

The radar and the ToF measure what they face. Lying flat on the desk they measure the ceiling, so the AI learns the
ceiling. [**See the interactive figures**](desk-setup.html) (built by [`build.mjs`](build.mjs), which
computes every number below from the same geometry it draws). Fig 1 is the test desk in a student room (156 × 55 cm,
75 cm high, estimated from a photo: change `DESK` in the script after measuring); Fig 2 is the node tower, which comes
apart on a click; Fig 3 is the prism sign up close (what holds what), also printed as an
[A4 drawing sheet](sign-drawing-a4.pdf) with its parts list and build steps.

| Someone seated | Chair empty |
|---|---|
| ![Seated](png/desk-setup-seated.png) | ![Empty](png/desk-setup-empty.png) |

| The node tower | Taken apart |
|---|---|
| ![Tower](png/desk-setup-tower.png) | ![Tower apart](png/desk-setup-tower-apart.png) |

- **One tower carries the node and the sign**: a parcel box (size 2A stood on its side: 20 × 12 × 14 cm) on foam-tape pads, a book inside for
  weight. No foam board, no screws. Moving the tower moves everything without changing the aim.
- **The node: the breadboard on two velcro strips, straight on the box front**, its **bottom edge 6 cm above the
  desk**. No plate, no wedge, no lean: at that height the sensors sit at about chest height (about 84 cm above the
  floor), so they look straight at a seated chest and, with the chair empty, at the chair's back (62–86 cm).
- **The sign turns about an upright axis**, like a lighthouse: the TD-7120MG servo stands on the centre of the box top,
  shaft up, on a square of double-sided foam tape and a bead of glue. A prism of printed card (7 cm sides, 10 cm tall,
  open top), cut and folded from the [A4 net](prism-net/), sits on the servo's round horn, glued under its doubled
  bottom cap. With an upright shaft, gravity cannot turn the prism, so it needs no balancing.
- **The stop** (safety rule M7): a toothpick glued into one prism corner, 1 cm up, sticking out 1.5 cm, meets a 9 cm
  piece of skewer glued upright in the box top, 5 cm from the shaft and 18° past where the pin stops at FREE. The
  prism's corners (4.04 cm from the shaft) clear the post.
- **Beside the laptop screen, not behind it** (at the back of the desk, right of the laptop), so the screen does not
  block the ToF laser or the camera, and the adapter reaches the power strip.
- **Turned about 30° toward the chair**, so the board faces a seated person's chest 0.75 m away.
- In the **drawn geometry** the ToF reads about 0.64 m to the chest and 0.96 m to the empty chair's back (a 32 cm jump);
  the real D01 tower measured below gives 0.67 m and 1.40 m. A seated person's breathing shows up in radar **gates 2–6**,
  not in gates 0–1 (see the measurement below). If the empty reading is much longer than expected, the beam passes over
  the chair: move the board 2 cm lower. If it is much shorter, it hits the desk: move it higher.
- **Measured on the real D01 tower (5 Dec 2026)**, a 2A parcel box (20 × 12 × 14 cm) with the board 6 cm up: ToF
  **1396 mm empty** (`cal 1`) and **about 670 mm seated**, a 726 mm drop. The empty reading passes over the chair back
  to the wall, which the presence check does not mind. The radar's still energy for gates 0–1 is always 0 on the
  LD2410; a seated person shows up in gates 2–6 instead (still2/still3 about 100 seated, 12/15 empty). Full log:
  [`logs/device-tests/2026-12-05_node-tower_aim-check.txt`](../../logs/device-tests/2026-12-05_node-tower_aim-check.txt).
- Bend the camera ribbon so the camera looks **down at the desk top and the chair**: that is where the photo check looks
  for a bag or a person.
- The **gateway** goes at the back left, about 70° off the radar's axis (outside its ±60° field), on the laptop's USB.
- No mirror or fan in front of the radar. **Tape the box's outline on the desk and the chair's spot on the floor**: the
  AI model learns this exact position, so record the training data here and retrain if it moves.
