# Wiring diagrams

Every wire of the desk node and the room gateway, one build step per sheet. The [build guide](../guide/README.md) walks through them in order, and the website's Wiring page shows the same files.

| Sheet | What it wires | SVG | PNG (print, chat) |
|---|---|---|---|
| Node 1 | DC jack to the power rails (wires 16, 17) | [svg](svg/node-1-power.svg) | [png](png/node-1-power.png) |
| Node 2 | LD2410 radar (wires 1–5, 12, TEMP) | [svg](svg/node-2-radar.svg) | [png](png/node-2-radar.png) |
| Node 3 | VL53L1X distance sensor (wires 6–10) | [svg](svg/node-3-tof.svg) | [png](png/node-3-tof.png) |
| Node 4 | Servo and capacitor (wires 13–15, C1) | [svg](svg/node-4-servo.svg) | [png](png/node-4-servo.png) |
| Node map | Every node wire at once (adds wire 11) | [svg](svg/node-map.svg) | [png](png/node-map.png) |
| Gateway 1 | 3.3 V rails and the I²C bus columns (wires 12–15) | [svg](svg/gateway-1-rails.svg) | [png](png/gateway-1-rails.png) |
| Gateway 2 | BH1750 light sensor (wires 1–4) | [svg](svg/gateway-2-light.svg) | [png](png/gateway-2-light.png) |
| Gateway 3 | SCD41 CO₂ sensor (wires 5–8) | [svg](svg/gateway-3-co2.svg) | [png](png/gateway-3-co2.png) |
| Gateway 4 | MAX4466 microphone (wires 9–11) | [svg](svg/gateway-4-mic.svg) | [png](png/gateway-4-mic.png) |
| Gateway map | Every gateway wire at once | [svg](svg/gateway-map.svg) | [png](png/gateway-map.png) |
| Node layout | Every node part and wire at its breadboard hole | [svg](svg/layout-node.svg) | [png](png/layout-node.png) |
| Gateway layout | Every gateway part and wire at its breadboard hole | [svg](svg/layout-gateway.svg) | [png](png/layout-gateway.png) |

**Where everything sits:** [breadboard-layout.md](breadboard-layout.md) gives every part and wire by breadboard hole (e.g. `j16 → i20`), for a tidy rebuild of both boards.

## Redrawing them

The sheets are drawn by [`draw_wiring.py`](draw_wiring.py) from one table of pins; never edit the SVGs by hand.

```bash
python docs/wiring/draw_wiring.py              # every sheet, SVG + PNG
python docs/wiring/draw_wiring.py node-2-radar # one sheet
python docs/wiring/draw_wiring.py --no-png     # SVG only
python docs/wiring/draw_layout.py              # the two breadboard layout sheets
```

It needs Python 3 (standard library only); the PNGs need Chrome or Edge installed. It refuses to draw if a GPIO number in the script disagrees with `firmware/node/pins.h` or `firmware/gateway/pins.h`. After changing a pin, also update the wire lists in the build guide and `site/lib/wiring.ts`.
