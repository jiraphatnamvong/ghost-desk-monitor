"""Draws the Ghost-Desk wiring diagrams into docs/wiring/svg/ (plus 2x PNGs in docs/wiring/png/ when Chrome or Edge is installed).

    python docs/wiring/draw_wiring.py              all sheets
    python docs/wiring/draw_wiring.py node-2-radar one sheet
    python docs/wiring/draw_wiring.py --no-png     SVG only

One sheet per build step, then one pin map per board:

    node-1-power  node-2-radar  node-3-tof  node-4-servo  node-map
    gateway-1-rails  gateway-2-light  gateway-3-co2  gateway-4-mic  gateway-map

The website's Wiring page inlines these same SVG files, so the docs and the site never disagree.

How a sheet reads:
- Each board and module shows its header pins in their real order with the text printed next to each pin.
  Pins used in this step are bold on a yellow highlight; pins that must stay free say why.
- One coloured line = one jumper. Its number sits on it at both ends and matches the build guide (docs/guide/).
- Where two wires cross, the one on top has a white edge: they do NOT touch.
- Grey wires are already in place from an earlier step.

Sources for every pin order and label (checked 13 Nov 2026):
- FireBeetle 2 ESP32-S3: DFRobot wiki DFR0975 pin diagram. The front silkscreen prints the function name (SCK, D6,
  A0 ...); the GPIO number is printed on the back (IO17/SCK ...). VCC is 5 V in or out.
- Waveshare ESP32-S3-DEV-KIT-N8R8: Waveshare schematic, same header order as Espressif's DevKitC-1; one USB-C
  (USB & UART through an on-board hub); RGB LED on GPIO 38; GPIO 35-37 belong to the octal PSRAM.
- HLK-LD2410 manual V1.02 (pins OUT, TX, RX, GND, VCC; 5 V supply, 3.3 V I/O), cybertice WCMCU-531 photo
  (VCC, GND, SCL, SDA, GPIO1, XSHUT), GY-302 BH1750 (VCC, GND, SCL, SDA, ADDR; ADDR pulled down = 0x23),
  Adafruit MAX4466 (OUT, GND, VCC), Sensirion SCD41 (2.4-5.5 V, 0x62; breakout pin order varies by seller).

Edit the tables and layouts below, never the SVGs. check_against_firmware() refuses to draw if a GPIO number
here disagrees with firmware/node/pins.h or firmware/gateway/pins.h.
"""

from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- style

WIRE = {
    "green": "#2e9e5b", "orange": "#e8892b", "violet": "#7a5cc7", "red": "#d1453b", "black": "#2b2b2b",
    "amber": "#d79b00", "blue": "#2f6fb0", "teal": "#139a9a", "pink": "#d6458a", "white": "#ffffff",
}
INK = "#1d1f24"
MUTED = "#6b6e73"
FAINT = "#b3b8c0"
GHOST = "#c9cdd4"
HILITE = "#ffe94a"
RAIL_RED = "#d1453b"
RAIL_BLUE = "#2f6fb0"
PITCH = 28  # 2.54 mm header pitch, drawn at 28 px


class Sheet:
    def __init__(self, w, h, title, sub):
        self.w, self.h = w, h
        self.base, self.ghosts, self.wires, self.top = [], [], [], []
        self.text(40, 38, title, 22, "700")
        self.text(40, 64, sub, 14, fill=MUTED)

    def text(self, x, y, s, size=14, weight="400", fill=INK, anchor="start", italic=False, layer=None):
        style = " font-style='italic'" if italic else ""
        (self.top if layer is None else layer).append(
            f"<text x='{x:g}' y='{y:g}' font-size='{size}' font-weight='{weight}' fill='{fill}' "
            f"text-anchor='{anchor}' dominant-baseline='central'{style}>{escape(str(s))}</text>")

    def rich(self, x, y, parts, anchor="start", layer=None):
        """One line of text in several styles: parts = [(text, size, weight, fill)]."""
        spans = "".join(f"<tspan font-size='{size}' font-weight='{weight}' fill='{fill}'>{escape(t)}</tspan>"
                        for t, size, weight, fill in parts)
        (self.top if layer is None else layer).append(
            f"<text x='{x:g}' y='{y:g}' text-anchor='{anchor}' dominant-baseline='central'>{spans}</text>")

    def notes(self, x, y, lines, colour=INK):
        """A short block: the first line bold, the rest muted."""
        for i, s in enumerate(lines):
            self.text(x, y + i * 18, s, 12.5, "700" if i == 0 else "400", colour if i == 0 else MUTED)

    def svg(self, label):
        body = "\n".join(self.base + self.ghosts + self.wires + self.top)
        return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {self.w} {self.h}' width='{self.w}' "
                f"height='{self.h}' role='img' aria-label='{escape(label)}' "
                f"font-family='Segoe UI, Helvetica, Arial, sans-serif'>\n"
                f"<rect class='wd-paper' width='{self.w}' height='{self.h}' fill='#ffffff'/>\n{body}\n</svg>\n")


def rect(sh, x, y, w, h, fill, stroke=INK, rx=8, sw=2, layer=None):
    (sh.base if layer is None else layer).append(
        f"<rect x='{x:g}' y='{y:g}' width='{w:g}' height='{h:g}' rx='{rx}' fill='{fill}' stroke='{stroke}' "
        f"stroke-width='{sw}'/>")


def legend(sh, x, y, lines):
    """Right-aligned at x, so the sheet's top-right corner stays clear for the website's Enlarge button."""
    for i, s in enumerate(lines):
        sh.text(x, y + i * 21, s, 13, fill=MUTED, anchor="end")


STEP_LEGEND = ["● = jumper end: onto this pin, or into this hole",
               "Same number = same wire (build guide tables)",
               "Crossing wires do NOT touch (white edge = on top)",
               "Grey = already in place from an earlier step"]


# ---------------------------------------------------------------- headers

class Header:
    """A row of header pins inside a board's edge. side='left': pins on the board's left edge, text to their right.
    side='right': pins on the right edge, text to their left. pins: [(key, printed label, small note or '')]."""

    def __init__(self, x, y0, side, pins):
        self.x, self.y0, self.side = x, y0, side
        self.pins = [p if len(p) == 3 else (p[0], p[1], "") for p in pins]

    def y(self, key):
        for i, (k, _, _) in enumerate(self.pins):
            if k == key:
                return self.y0 + i * PITCH
        raise KeyError(key)

    def at(self, key):
        return (self.x, self.y(key))

    def has(self, key):
        return any(k == key for k, _, _ in self.pins)


def draw_header(sh, hdr, used=(), earlier=(), reserved=None, nc=(), size=14):
    reserved = reserved or {}
    left = hdr.side == "left"
    for i, (key, label, gpio) in enumerate(hdr.pins):
        y = hdr.y0 + i * PITCH
        x = hdr.x
        on, was = key in used, key in earlier
        tx = x + 14 if left else x - 14
        anchor = "start" if left else "end"
        if on:  # a highlighter pass behind the printed name
            w = 9.4 * len(label) + 10
            hx = tx - 5 if left else tx - w + 5
            rect(sh, hx, y - 11, w, 22, HILITE, stroke="none", rx=3, sw=0)
        colour = INK if (on or was) else FAINT
        sh.base.append(f"<rect x='{x - 6}' y='{y - 6}' width='12' height='12' rx='2' fill='{colour}'/>")
        sh.base.append(f"<rect x='{x - 2.5}' y='{y - 2.5}' width='5' height='5' fill='#ffffff'/>")
        if on:
            main = (label, size, "700", INK)
        elif was:
            main = (label, size - 1, "400", INK)
        else:
            main = (label, size - 1, "400", FAINT if key not in reserved else MUTED)
        extra = []
        if gpio:
            extra.append((f" {gpio} " if left else f" {gpio} ", 10.5, "400", MUTED if (on or was) else FAINT))
        if key in reserved and not on:
            extra.append((f" · {reserved[key]}" if left else f"{reserved[key]} · ", 11, "400", MUTED))
        parts = [main] + extra if left else extra[::-1] + [main]
        sh.rich(tx, y, parts, anchor, layer=sh.base)
        if key in nc:  # a cross just outside the pin: leave it unconnected
            ox = x + 30 if not left else x - 30
            sh.top.append(f"<path d='M{ox - 6} {y - 6} L{ox + 6} {y + 6} M{ox - 6} {y + 6} L{ox + 6} {y - 6}' "
                          f"stroke='{INK}' stroke-width='2.2'/>")
            sh.text(ox + 12 if not left else ox - 12, y, "no wire", 12, fill=MUTED, anchor="start" if not left else "end")


# ---------------------------------------------------------------- wires

def rounded(points, r=12):
    d = f"M{points[0][0]:g} {points[0][1]:g}"
    for i in range(1, len(points) - 1):
        (x0, y0), (x1, y1), (x2, y2) = points[i - 1], points[i], points[i + 1]
        l1 = max(abs(x1 - x0), abs(y1 - y0))
        l2 = max(abs(x2 - x1), abs(y2 - y1))
        rr = min(r, l1 / 2, l2 / 2)
        ax = x1 - rr * ((x1 > x0) - (x1 < x0))
        ay = y1 - rr * ((y1 > y0) - (y1 < y0))
        bx = x1 + rr * ((x2 > x1) - (x2 < x1))
        by = y1 + rr * ((y2 > y1) - (y2 < y1))
        d += f" L{ax:g} {ay:g} Q{x1:g} {y1:g} {bx:g} {by:g}"
    d += f" L{points[-1][0]:g} {points[-1][1]:g}"
    return d


def along(points, dist):
    """The point `dist` px along the polyline (negative = measured from the far end)."""
    pts = points if dist >= 0 else points[::-1]
    dist = abs(dist)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = abs(x1 - x0) + abs(y1 - y0)
        if dist <= seg:
            t = dist / seg if seg else 0
            return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
        dist -= seg
    return pts[-1]


def chip(sh, x, y, n, colour, ghost=False, tag=None):
    """A wire's number on the wire. Grouped with data-wire so the website can light up one wire at a time."""
    tag = tag if tag is not None else str(n)
    if ghost:
        ring, r, w, fill, size = GHOST, 10, 2, MUTED, 11
    else:
        ring, r, w, fill, size = INK if colour == "white" else WIRE[colour], 11.5, 3.2, INK, 12
    sh.top.append(f"<g class='wd-chip{' wd-ghost' if ghost else ''}' data-wire='{tag}'>"
                  f"<circle cx='{x:g}' cy='{y:g}' r='{r}' fill='#ffffff' stroke='{ring}' stroke-width='{w}'/>"
                  f"<text x='{x:g}' y='{y + 0.5:g}' font-size='{size}' font-weight='700' fill='{fill}' "
                  f"text-anchor='middle' dominant-baseline='central'>{escape(str(n))}</text></g>")


def wire(sh, n, colour, points, chips=(40, -34), dashed=False, ghost=False, tag=None):
    """One jumper along orthogonal points. chips: where its number sits, px from the start (+) or the end (-)."""
    d = rounded(points)
    tag = tag if tag is not None else str(n)
    if ghost:
        sh.ghosts.append(f"<g class='wd-wire wd-ghost' data-wire='{tag}'><path d='{d}' fill='none' stroke='{GHOST}' "
                         f"stroke-width='3.5' stroke-linecap='round' stroke-linejoin='round'/></g>")
        chip(sh, *along(points, chips[0]), n, colour, ghost=True, tag=tag)
        return
    dash = " stroke-dasharray='10 7'" if dashed else ""
    core = WIRE[colour]
    edge = INK if colour in ("white", "amber") else core
    sh.wires.append(
        f"<g class='wd-wire' data-wire='{tag}'>"
        f"<path d='{d}' fill='none' stroke='#ffffff' stroke-width='11' stroke-linecap='round' stroke-linejoin='round'/>"
        f"<path d='{d}' fill='none' stroke='{edge}' stroke-width='6.5' stroke-linecap='round' stroke-linejoin='round'{dash}/>"
        f"<path d='{d}' fill='none' stroke='{core}' stroke-width='4' stroke-linecap='round' stroke-linejoin='round'{dash}/>"
        f"<circle cx='{points[0][0]:g}' cy='{points[0][1]:g}' r='5' fill='{INK}'/>"
        f"<circle cx='{points[-1][0]:g}' cy='{points[-1][1]:g}' r='5' fill='{INK}'/></g>")
    for c in chips:
        chip(sh, *along(points, c), n, colour, tag=tag)


# ---------------------------------------------------------------- breadboard rails

class Rails:
    """The breadboard's power rail pair as a strip. Holes come in groups of five like a real MB-102."""

    def __init__(self, sh, y, plus_name, note, x1=120, x2=1250):
        self.sh = sh
        self.top, self.plus, self.minus = y, y + 28, y + 58
        self.holes = []
        x = x1
        while x <= x2:
            for _ in range(5):
                if x <= x2:
                    self.holes.append(x)
                x += PITCH
            x += PITCH  # the gap between groups
        rect(sh, x1 - 40, y, x2 - x1 + 80, 86, "#f5f2ea", stroke="#cfc8b6", rx=6, sw=1.5)
        sh.base.append(f"<line x1='{x1 - 22}' y1='{y + 12}' x2='{x2 + 22}' y2='{y + 12}' stroke='{RAIL_RED}' stroke-width='2.5'/>")
        sh.base.append(f"<line x1='{x1 - 22}' y1='{y + 74}' x2='{x2 + 22}' y2='{y + 74}' stroke='{RAIL_BLUE}' stroke-width='2.5'/>")
        for hx in self.holes:
            for hy in (self.plus, self.minus):
                sh.base.append(f"<rect x='{hx - 3.5}' y='{hy - 3.5}' width='7' height='7' rx='1' fill='#8f887a'/>")
        for ex in (x1 - 28, x2 + 28):
            sh.text(ex, self.plus, "+", 18, "700", RAIL_RED, "middle", layer=sh.base)
            sh.text(ex, self.minus, "−", 20, "700", RAIL_BLUE, "middle", layer=sh.base)
        sh.text(x1 - 40, y + 106, f"Breadboard power rails:  + row (red line) = {plus_name}   ·   − row (blue line) = GND", 13, "700")
        sh.text(x1 - 40, y + 126, note, 12, fill=MUTED)

    def hole(self, x):
        assert x in self.holes, f"{x} is not a rail hole: nearest {min(self.holes, key=lambda h: abs(h - x))}"
        return x

    def p(self, x):
        return (self.hole(x), self.plus)

    def m(self, x):
        return (self.hole(x), self.minus)

    def chips(self, points, start=40):
        """Chips for a wire that ends in a rail hole: one near its start, one just above the strip."""
        return (start, -(points[-1][1] - (self.top - 26)))


# Rail holes start at x=120 and come in fives: 120 148 176 204 232 · 288 316 344 372 400 · 456 484 512 540 568 ·
# 624 652 680 708 736 · 792 820 848 876 904 · 960 988 1016 1044 1072 · 1128 1156 1184 1212 1240


# ---------------------------------------------------------------- boards

# (GPIO key, text on the front of the board, GPIO number printed on the back)
FB_LEFT = [("RST", "RST", ""), ("3V3", "3V3", ""), ("NC", "NC", ""), ("GND", "GND", ""), ("NC2", "NC", ""),
           ("17", "SCK", "GPIO17"), ("15", "MO", "GPIO15"), ("16", "MI", "GPIO16"), ("2", "SCL", "GPIO2"),
           ("1", "SDA", "GPIO1"), ("0", "D9", "GPIO0"), ("9", "D7", "GPIO9"), ("18", "D6", "GPIO18"),
           ("7", "D5", "GPIO7"), ("38", "D3", "GPIO38"), ("3", "D2", "GPIO3"), ("43", "TX", "GPIO43"),
           ("44", "RX", "GPIO44")]
FB_RIGHT = [("VCC", "VCC", "5 V in/out"), ("D+", "D+", ""), ("D-", "D−", ""), ("47", "D14", "GPIO47"),
            ("11", "A5", "GPIO11"), ("10", "A4", "GPIO10"), ("8", "A3", "GPIO8"), ("6", "A2", "GPIO6"),
            ("5", "A1", "GPIO5"), ("4", "A0", "GPIO4"), ("21", "D13", "GPIO21"), ("12", "D12", "GPIO12"),
            ("13", "D11", "GPIO13"), ("14", "D10", "GPIO14")]
FB_RIGHT_OFFSET = 4  # the right header starts level with the left header's 5th pin
FB_RESERVED = {"1": "camera", "2": "camera", "4": "camera", "5": "camera", "6": "camera", "7": "camera",
               "8": "camera", "0": "boot", "3": "boot", "21": "LED", "47": "button", "43": "serial",
               "44": "serial", "D+": "USB", "D-": "USB"}


class FireBeetle:
    """DFRobot FireBeetle 2 ESP32-S3 (DFR0975), face up, USB-C at the top."""

    def __init__(self, sh, x, y):
        self.sh, self.x, self.y, self.w = sh, x, y, 300
        self.left = Header(x + 18, y + 72, "left", FB_LEFT)
        self.right = Header(x + self.w - 18, y + 72 + FB_RIGHT_OFFSET * PITCH, "right", FB_RIGHT)
        self.h = 72 + len(FB_LEFT) * PITCH + 20

    def draw(self, used=(), earlier=(), note="face up · USB-C at the top"):
        sh, x, y = self.sh, self.x, self.y
        rect(sh, x + self.w / 2 - 26, y - 12, 52, 22, "#c9ccd2", rx=5, sw=1.5)
        sh.text(x + self.w / 2, y - 26, "USB-C", 11, fill=MUTED, anchor="middle")
        rect(sh, x, y, self.w, self.h, "#eef0f3")
        sh.text(x + self.w / 2, y + 26, "FireBeetle 2 ESP32-S3", 16, "700", anchor="middle")
        sh.text(x + self.w / 2, y + 46, note, 11.5, fill=MUTED, anchor="middle")
        sh.text(x + self.w / 2, y + self.h - 12, "OV2640 camera on its ribbon: no wires", 10.5, fill=MUTED, anchor="middle")
        draw_header(sh, self.left, used, earlier, FB_RESERVED)
        draw_header(sh, self.right, used, earlier, FB_RESERVED)

    def pin(self, key):
        return (self.left if self.left.has(key) else self.right).at(key)

    def side(self, key):
        return "left" if self.left.has(key) else "right"


WS_LEFT = [("3V3", "3V3"), ("3V3b", "3V3"), ("RST", "RST"), ("4", "4"), ("5", "5"), ("6", "6"), ("7", "7"),
           ("15", "15"), ("16", "16"), ("17", "17"), ("18", "18"), ("8", "8"), ("3", "3"), ("46", "46"), ("9", "9"),
           ("10", "10"), ("11", "11"), ("12", "12"), ("13", "13"), ("14", "14"), ("5V", "5V"), ("GND", "GND")]
WS_RIGHT = [("GNDr1", "GND"), ("TX", "TX"), ("RX", "RX"), ("1", "1"), ("2", "2"), ("42", "42"), ("41", "41"),
            ("40", "40"), ("39", "39"), ("38", "38"), ("37", "37"), ("36", "36"), ("35", "35"), ("0", "0"),
            ("45", "45"), ("48", "48"), ("47", "47"), ("21", "21"), ("20", "20"), ("19", "19"), ("GNDr2", "GND"),
            ("GNDr3", "GND")]
WS_RESERVED = {"0": "boot", "3": "boot", "45": "boot", "46": "boot", "19": "USB", "20": "USB", "35": "PSRAM",
               "36": "PSRAM", "37": "PSRAM", "38": "RGB LED", "TX": "serial", "RX": "serial"}


class Waveshare:
    """Waveshare ESP32-S3-DEV-KIT-N8R8 (DevKitC-1 header order), face up, antenna at the top, USB-C at the bottom."""

    def __init__(self, sh, x, y):
        self.sh, self.x, self.y, self.w = sh, x, y, 280
        self.left = Header(x + 18, y + 96, "left", WS_LEFT)
        self.right = Header(x + self.w - 18, y + 96, "right", WS_RIGHT)
        self.h = 96 + len(WS_LEFT) * PITCH + 18

    def draw(self, used=(), earlier=()):
        sh, x, y = self.sh, self.x, self.y
        rect(sh, x, y, self.w, self.h, "#eef0f3")
        rect(sh, x + 70, y + 8, 140, 22, "#dfe2e7", stroke="#9aa0a8", rx=2, sw=1.2)
        sh.text(x + 140, y + 19, "antenna end", 10, fill=MUTED, anchor="middle")
        rect(sh, x + 40, y + 30, 200, 52, "#dfe2e7", stroke="#9aa0a8", rx=2, sw=1.2)
        sh.text(x + 140, y + 48, "Waveshare ESP32-S3", 14, "700", anchor="middle")
        sh.text(x + 140, y + 66, "DEV-KIT-N8R8 · WROOM-1 module", 10, fill=MUTED, anchor="middle")
        by = y + self.h
        rect(sh, x + 114, by - 10, 52, 22, "#c9ccd2", rx=5, sw=1.5)
        sh.text(x + 140, by + 26, "USB-C (USB & UART) · phone charger 5 V", 11, fill=MUTED, anchor="middle")
        draw_header(sh, self.left, used, earlier, WS_RESERVED)
        draw_header(sh, self.right, used, earlier, WS_RESERVED)

    def pin(self, key):
        return (self.left if self.left.has(key) else self.right).at(key)


def module(sh, x, y, w, h, title, sub, pins, fill, y_first, used=(), nc=(), decor=None):
    """A breakout board with its header on the right edge. Returns the Header."""
    rect(sh, x, y, w, h, fill)
    sh.text(x + 16, y + 22, title, 15, "700")
    if sub:
        sh.text(x + 16, y + 41, sub, 11.5, fill=MUTED)
    hdr = Header(x + w - 16, y_first, "right", pins)
    if decor:
        decor(sh)
    draw_header(sh, hdr, used, nc=nc)
    return hdr


MOD_X, MOD_W = 180, 210  # every module sits here; its pins are at x = 374
PIN_X = MOD_X + MOD_W - 16


# ---------------------------------------------------------------- node

NODE_W, NODE_H = 1400, 1000
FB_X, FB_Y = 720, 120
NODE_RAILS_Y = 846
LD_PINS = [("OUT", "OUT"), ("TX", "TX"), ("RX", "RX"), ("GND", "GND"), ("VCC", "VCC")]
TOF_PINS = [("VCC", "VCC"), ("GND", "GND"), ("SCL", "SCL"), ("SDA", "SDA"), ("GPIO1", "GPIO1"), ("XSHUT", "XSHUT")]


def node_base(title, sub, lines=STEP_LEGEND):
    sh = Sheet(NODE_W, NODE_H, title, sub)
    legend(sh, 1316, 30, lines)
    return sh, FireBeetle(sh, FB_X, FB_Y), Rails(
        sh, NODE_RAILS_Y, "5 V", "Fed by the DC jack (wires 16, 17). If the rail is split in the middle, bridge the gap with a short jumper.")


def dc_jack(sh, rails, ghost=False):
    """Female barrel jack beside the right end of the rails, with the adapter plugged in."""
    ink = MUTED if ghost else INK
    line = GHOST if ghost else INK
    rect(sh, 1300, rails.top - 120, 92, 46, "#ffffff", stroke=line, rx=6)
    sh.text(1346, rails.top - 104, "adapter", 12, "700", ink, "middle")
    sh.text(1346, rails.top - 87, "5 V 2 A", 12, fill=MUTED, anchor="middle")
    sh.base.append(f"<path d='M1346 {rails.top - 74} V{rails.top - 14}' stroke='{line}' stroke-width='6' fill='none'/>")
    rect(sh, 1316, rails.top - 14, 60, 92, "#ffffff", stroke=line, rx=6)
    sh.text(1346, rails.top + 56, "DC jack", 11.5, "700", ink, "middle")
    sh.text(1308, rails.plus - 12, "+", 14, "700", RAIL_RED, "middle")
    sh.text(1308, rails.minus + 13, "−", 15, "700", RAIL_BLUE, "middle")
    wire(sh, 16, "red", [(1316, rails.plus), rails.p(1240)], chips=(-38,), ghost=ghost)
    wire(sh, 17, "black", [(1316, rails.minus), rails.m(1240)], chips=(-38,), ghost=ghost)


def node_1_power():
    sh = Sheet(NODE_W, 420, "Node step 1 · DC jack to the power rails (wires 16, 17)",
               "Adapter unplugged while you wire. Before the first power-up, + row to − row must NOT beep on the meter.")
    legend(sh, 1316, 30, STEP_LEGEND[:3])
    rails = Rails(sh, 220, "5 V", "These two rows feed the radar, the servo and, at the end, the FireBeetle (wire 11).")
    dc_jack(sh, rails)
    sh.notes(780, 120, ["Find the jack's + lug with the meter first (build guide, soldering)",
                        "Solder red to the + lug, black to the − lug, a header pin on each end.",
                        "Then: adapter in, meter on 20 V DC across the rows → 4.9–5.3 V. Adapter out."])
    return sh


def ld2410(sh, y_first):
    y = y_first - 74

    def decor(s):
        rect(s, MOD_X + 24, y + 58, 40, 150, "#2b5fb4", stroke="#173b78", rx=3, sw=1.5)
        for k in range(3):
            s.base.append(f"<rect x='{MOD_X + 34}' y='{y + 74 + k * 40}' width='20' height='20' fill='#d9b44a'/>")
        s.text(MOD_X + 44, y + 222, "gold squares face", 10.5, fill=MUTED, anchor="middle")
        s.text(MOD_X + 44, y + 236, "the person", 10.5, fill=MUTED, anchor="middle")
    return module(sh, MOD_X, y, MOD_W, 252, "HLK-LD2410 radar", "on its 2.54 mm adapter · 5 V supply", LD_PINS,
                  "#e3efe6", y_first, used={k for k, _ in LD_PINS}, decor=decor)


def node_2_radar():
    sh, fb, rails = node_base("Node step 2 · LD2410 radar (wires 1–5, 12 and the TEMP jumper)",
                              "Powered from USB for this test: adapter unplugged, TEMP jumper in. Take TEMP out when the test passes.")
    fb.draw({"17", "18", "16", "GND", "VCC"})
    dc_jack(sh, rails, ghost=True)
    pin = fb.pin
    ld = ld2410(sh, pin("16")[1])  # OUT sits level with MI (GPIO 16), so wire 3 runs straight
    wire(sh, 3, "violet", [ld.at("OUT"), pin("16")])
    wire(sh, 1, "green", [ld.at("TX"), (580, ld.y("TX")), (580, pin("17")[1]), pin("17")])
    wire(sh, 2, "orange", [ld.at("RX"), (620, ld.y("RX")), (620, pin("18")[1]), pin("18")])
    p5 = [ld.at("GND"), (512, ld.y("GND")), rails.m(512)]
    wire(sh, 5, "black", p5, chips=rails.chips(p5))
    p4 = [ld.at("VCC"), (456, ld.y("VCC")), rails.p(456)]
    wire(sh, 4, "red", p4, chips=rails.chips(p4))
    p12 = [pin("GND"), (120, pin("GND")[1]), rails.m(120)]
    wire(sh, 12, "black", p12, chips=rails.chips(p12))
    vy = pin("VCC")[1]
    temp = [pin("VCC"), (1072, vy), rails.p(1072)]
    wire(sh, "T", "red", temp, chips=rails.chips(temp), dashed=True, tag="temp")
    sh.notes(1092, vy + 40, ["TEMP jumper (dashed): test only", "VCC → + rail lets USB power the radar.",
                             "Unplug USB, then pull TEMP out before", "the adapter is ever plugged in."], RAIL_RED)
    sh.notes(MOD_X, ld.y("VCC") + 120, ["TX → RX crossover is correct:", "radar TX → SCK (GPIO 17, receive)",
                                        "radar RX → D6 (GPIO 18, send)"])
    return sh


def vl53l1x(sh, y_first):
    y = y_first - 74

    def decor(s):
        rect(s, MOD_X + 34, y + 120, 46, 30, "#2b2b2b", stroke="none", rx=4, sw=0)
        s.base.append(f"<circle cx='{MOD_X + 47}' cy='{y + 135}' r='6' fill='#5d6b7a'/>")
        s.base.append(f"<circle cx='{MOD_X + 67}' cy='{y + 135}' r='6' fill='#5d6b7a'/>")
        s.text(MOD_X + 57, y + 166, "peel the film off", 10.5, fill=MUTED, anchor="middle")
    return module(sh, MOD_X, y, MOD_W, 250, "VL53L1X distance", "WCMCU-531 · power it from 3.3 V", TOF_PINS,
                  "#ece8f4", y_first, used={"VCC", "GND", "SCL", "SDA", "GPIO1"}, nc={"XSHUT"}, decor=decor)


def node_3_tof():
    sh, fb, rails = node_base("Node step 3 · VL53L1X distance sensor (wires 6–10)",
                              "USB only. VCC → the 3V3 pin, not the 5 V rail. SDA → D7, SCL → D3, not the pins printed SDA / SCL (camera).")
    fb.draw({"3V3", "38", "9", "15"}, earlier={"GND"})
    pin = fb.pin
    wire(sh, 12, "black", [pin("GND"), (120, pin("GND")[1]), rails.m(120)], ghost=True)
    tof = vl53l1x(sh, pin("9")[1] - 3 * PITCH)  # SDA sits level with D7 (GPIO 9), so wire 9 runs straight
    wire(sh, 9, "teal", [tof.at("SDA"), pin("9")])
    wire(sh, 8, "blue", [tof.at("SCL"), (600, tof.y("SCL")), (600, pin("38")[1]), pin("38")])
    wire(sh, 10, "pink", [tof.at("GPIO1"), (650, tof.y("GPIO1")), (650, pin("15")[1]), pin("15")])
    wire(sh, 6, "amber", [tof.at("VCC"), (540, tof.y("VCC")), (540, pin("3V3")[1]), pin("3V3")])
    top = tof.y("VCC") - 74 - 20
    p7 = [tof.at("GND"), (490, tof.y("GND")), (490, top), (148, top), rails.m(148)]
    wire(sh, 7, "black", p7, chips=rails.chips(p7))
    sh.notes(MOD_X + 20, tof.y("XSHUT") + 74, ["GPIO1 (wire 10) is optional:", "the firmware reads the distance over",
                                               "I²C and doesn't use this pin yet.", "XSHUT gets no wire."])
    return sh


def servo_plug(sh, x, y):
    """The servo's 3-socket plug at (x, y), S / + / − from the top, with the servo body to its right."""
    rect(sh, x - 14, y - 26, 34, 108, "#2b2b2b", stroke="none", rx=4, sw=0)
    for i, label in enumerate(("S", "+", "−")):
        cy = y + i * PITCH
        sh.base.append(f"<rect x='{x - 6}' y='{cy - 6}' width='12' height='12' rx='2' fill='#ffffff'/>")
        sh.text(x + 12, cy, label, 13, "700", "#ffffff", "middle")
    for i, c in enumerate(("#e8892b", "#d1453b", "#8a5a2b")):
        sh.base.append(f"<path d='M{x + 20} {y + i * PITCH} H{x + 64}' stroke='{c}' stroke-width='4'/>")
    rect(sh, x + 64, y - 30, 124, 116, "#f6efe6")
    sh.base.append(f"<circle cx='{x + 156}' cy='{y + 58}' r='18' fill='#ffffff' stroke='{INK}' stroke-width='2'/>")
    sh.text(x + 78, y - 10, "Servo", 15, "700")
    sh.text(x + 78, y + 10, "TD-7120MG", 11.5, fill=MUTED)
    sh.text(x + 78, y + 28, "no horn yet", 11.5, fill=MUTED)
    sh.text(x - 14, y - 40, "plug", 11.5, fill=MUTED)
    sh.text(x + 188, y + 104, "orange = S (signal) · red = + · brown = −", 11.5, fill=MUTED, anchor="end")
    return Header(x, y, "right", [("S", "S"), ("P", "+"), ("N", "−")])


def capacitor(sh, rails, plus_x, minus_x):
    """C1 standing over the rails: long leg (+) in the + row, striped short leg (−) in the − row."""
    px, mx = rails.hole(plus_x), rails.hole(minus_x)
    top = rails.top - 96
    rect(sh, px - 10, top, mx - px + 20, 58, "#2c3e66", stroke=INK, rx=9, sw=1.5, layer=sh.top)
    rect(sh, mx - 4, top, 14, 58, "#cfd6e4", stroke="none", rx=4, sw=0, layer=sh.top)
    sh.text(mx + 3, top + 29, "−", 13, "700", INK, "middle")
    sh.text(px + 2, top + 29, "+", 13, "700", "#ffffff", "middle")
    for lx, ly in ((px, rails.plus), (mx, rails.minus)):
        sh.wires.append(f"<path d='M{lx} {top + 58} V{ly}' stroke='#8d939b' stroke-width='3' fill='none'/>"
                        f"<circle cx='{lx}' cy='{ly}' r='4.5' fill='{INK}'/>")
    sh.notes(px - 20, top - 4, ["C1 1000 µF", "stripe + short leg = −", "right beside wires 14, 15"])
    sh.top[-3:] = [t.replace("text-anchor='start'", "text-anchor='end'") for t in sh.top[-3:]]


def node_4_servo():
    sh, fb, rails = node_base("Node step 4 · Servo and capacitor (wires 13–15, C1)",
                              "Adapter in and wire 11 OUT, then USB in: the board runs on USB, the servo on the adapter, and they share GND.")
    fb.draw({"12"}, earlier={"GND"})
    pin = fb.pin
    wire(sh, 12, "black", [pin("GND"), (120, pin("GND")[1]), rails.m(120)], ghost=True)
    dc_jack(sh, rails, ghost=True)
    plug = servo_plug(sh, 1200, pin("12")[1])  # S sits level with D12 (GPIO 12), so wire 13 runs straight
    wire(sh, 13, "white", [plug.at("S"), pin("12")])
    p14 = [plug.at("P"), (1128, plug.y("P")), rails.p(1128)]
    wire(sh, 14, "red", p14, chips=rails.chips(p14, 30))
    p15 = [plug.at("N"), (1156, plug.y("N")), rails.m(1156)]
    wire(sh, 15, "black", p15, chips=rails.chips(p15, 30))
    capacitor(sh, rails, 1044, 1072)
    vy = pin("VCC")[1]
    sh.notes(fb.x + fb.w + 24, vy - 8, ["VCC: no wire while USB is in.", "Wire 11 is the last wire: see the map."],
             RAIL_RED)
    return sh


# ---------------------------------------------------------------- pin maps (every wire at once)

def pill(sh, x, y, n, colour, text, note="", anchor="left", w=232):
    """A callout: wire number in its colour + where the other end goes. anchor='left': the pill ends at x."""
    bx = x - w if anchor == "left" else x
    rect(sh, bx, y - 12.5, w, 25, "#ffffff", stroke=INK if colour == "white" else WIRE[colour], rx=12.5, sw=2.2,
         layer=sh.top)
    cx = bx + 15
    sh.top.append(f"<circle cx='{cx}' cy='{y}' r='9.5' fill='{WIRE[colour]}' stroke='{INK}' stroke-width='1.2'/>")
    sh.text(cx, y + 0.5, n, 11, "700", INK if colour in ("white", "amber") else "#ffffff", "middle")
    parts = [(text, 12.5, "700", INK)] + ([(f"  {note}", 11, "400", MUTED)] if note else [])
    sh.rich(bx + 31, y, parts)


def leader(sh, a, b, colour, dashed=False, end=None):
    dash = " stroke-dasharray='9 6'" if dashed else ""
    pts = f"M{a[0]} {a[1]} L{b[0]} {b[1]}" + (f" L{end[0]} {end[1]}" if end else "")
    sh.wires.append(f"<path d='{pts}' fill='none' stroke='{INK if colour == 'white' else WIRE[colour]}' "
                    f"stroke-width='4' stroke-linecap='round' stroke-linejoin='round'{dash}/>"
                    f"<circle cx='{a[0]}' cy='{a[1]}' r='5' fill='{INK}'/>")


def rail_taps(sh, rails, taps, dashed=()):
    """taps: [(wire, colour, what, '+' or '−', hole x)] drawn as pills above the strip, each joined to its hole."""
    levels = {"+": rails.top - 80, "−": rails.top - 38}
    for n, colour, what, row, hx in taps:
        y = levels[row]
        hy = rails.plus if row == "+" else rails.minus
        leader(sh, (rails.hole(hx), hy), (hx, y), colour, dashed=(n in dashed), end=(hx - 14, y))
        pill(sh, hx - 14, y, n, colour, what, w=170)


NODE_MAP = {  # pin: (wire, colour, other end, note)
    "3V3": ("6", "amber", "VL53L1X VCC", "3.3 V"),
    "GND": ("12", "black", "− rail", ""),
    "17": ("1", "green", "LD2410 TX", ""),
    "15": ("10", "pink", "VL53L1X GPIO1", "optional"),
    "16": ("3", "violet", "LD2410 OUT", ""),
    "9": ("9", "teal", "VL53L1X SDA", ""),
    "18": ("2", "orange", "LD2410 RX", ""),
    "38": ("8", "blue", "VL53L1X SCL", ""),
    "VCC": ("11", "red", "+ rail (5 V in)", "only with USB unplugged"),
    "12": ("13", "white", "servo S (orange)", ""),
}


def node_map():
    sh, fb, rails = node_base("Node · every wire at once: check this before running from the adapter",
                              "17 wires and C1. Running from the adapter: wire 11 in, USB out. USB plugged in: wire 11 out, always.",
                              ["Each pill = one jumper on that pin: number, colour, other end",
                               "Dashed = wire 11: only while USB is unplugged",
                               "Never wire a pin marked camera, boot, serial or USB"])
    fb.draw(set(NODE_MAP), note="every used pin is highlighted")
    for key, (n, colour, to, note) in NODE_MAP.items():
        x, y = fb.pin(key)
        left = fb.side(key) == "left"
        ex = x - 96 if left else x + 96
        leader(sh, (x, y), (ex, y), colour, dashed=(n == "11"))
        pill(sh, ex, y, n, colour, to, note, "left" if left else "right")
    rail_taps(sh, rails, [
        ("4", "red", "LD2410 VCC", "+", 316), ("11", "red", "FireBeetle VCC", "+", 540),
        ("14", "red", "servo +", "+", 988), ("16", "red", "DC jack +", "+", 1240),
        ("12", "black", "FireBeetle GND", "−", 288), ("7", "black", "VL53L1X GND", "−", 512),
        ("5", "black", "LD2410 GND", "−", 736), ("15", "black", "servo −", "−", 960), ("17", "black", "DC jack −", "−", 1184),
    ], dashed=("11",))
    sh.notes(40, 640, ["C1 1000 µF stands across the", "rails right beside wires 14 and 15:",
                       "long leg in +, striped leg in −.", "Any hole in a row works: each row", "is one long wire."])
    return sh


# ---------------------------------------------------------------- gateway

GW_W, GW_H = 1400, 1090
WS_X, WS_Y = 760, 140
GW_RAILS_Y = 940
LUX_PINS = [("VCC", "VCC"), ("GND", "GND"), ("SCL", "SCL"), ("SDA", "SDA"), ("ADDR", "ADDR")]
CO2_PINS = [("VCC", "VCC"), ("GND", "GND"), ("SCL", "SCL"), ("SDA", "SDA")]
MIC_PINS = [("OUT", "OUT"), ("GND", "GND"), ("VCC", "VCC")]

# The I²C bus = two breadboard columns, one in each half of the board, so their holes can never touch.
SCL_X, SDA_X = 590, 640
SCL_ROWS = [460, 488, 516, 544, 572]  # holes a–e, top half
SDA_ROWS = [628, 656, 684, 712, 740]  # holes f–j, bottom half


def gw_base(title, sub, lines=STEP_LEGEND, h=GW_H, rails_y=GW_RAILS_Y):
    sh = Sheet(GW_W, h, title, sub)
    legend(sh, 1316, 30, lines)
    return sh, Waveshare(sh, WS_X, WS_Y), Rails(
        sh, rails_y, "3.3 V", "Fed by the Waveshare's 3V3 pin (wire 12). Nothing on the gateway uses 5 V. Bridge the rail if it is split in the middle.")


def bus_columns(sh):
    rect(sh, 528, 432, 166, 336, "#f5f2ea", stroke="#cfc8b6", rx=6, sw=1.5)
    sh.base.append("<rect x='528' y='590' width='166' height='20' fill='#e6e0d0'/>")
    sh.text(611, 600, "centre gap", 10, fill=MUTED, anchor="middle", layer=sh.base)
    for cx, rows, colour, name, ty in ((SCL_X, SCL_ROWS, WIRE["blue"], "SCL bus", 420),
                                       (SDA_X, SDA_ROWS, WIRE["teal"], "SDA bus", 782)):
        sh.base.append(f"<rect x='{cx - 11}' y='{rows[0] - 15}' width='22' height='{rows[-1] - rows[0] + 30}' "
                       f"rx='11' fill='#ffffff' stroke='{colour}' stroke-width='2.5'/>")
        for cy in rows:
            sh.base.append(f"<rect x='{cx - 3.5}' y='{cy - 3.5}' width='7' height='7' rx='1' fill='#8f887a'/>")
        sh.text(cx, ty, name, 12, "700", colour, "middle")
    sh.notes(1092, 560, ["Bus columns: in one breadboard column", "the 5 holes are joined. SCL bus = one",
                         "column above the centre gap, SDA bus =", "one column below it. Tape a label on each."])


def bus_jumpers(sh, ws, ghost=False):
    pin = ws.pin
    # 15 leaves the SCL column for GPIO 9; 14 climbs from the SDA column to GPIO 8 and crosses it once.
    wire(sh, 15, "blue", [(SCL_X, SCL_ROWS[4]), (690, SCL_ROWS[4]), (690, pin("9")[1]), pin("9")], ghost=ghost)
    wire(sh, 14, "teal", [(SDA_X, SDA_ROWS[4]), (724, SDA_ROWS[4]), (724, pin("8")[1]), pin("8")], ghost=ghost)


def gw_power(sh, ws, rails, ghost=False):
    pin = ws.pin
    p12 = [pin("3V3"), (700, pin("3V3")[1]), (700, 112), (1072, 112), rails.p(1072)]
    wire(sh, 12, "amber", p12, chips=rails.chips(p12), ghost=ghost)
    p13 = [pin("GND"), (708, pin("GND")[1]), rails.m(708)]
    wire(sh, 13, "black", p13, chips=rails.chips(p13, 30), ghost=ghost)


def gateway_1_rails():
    sh, ws, rails = gw_base("Gateway step 1 · 3.3 V rails and the I²C bus columns (wires 12–15)",
                            "USB unplugged while you wire. Then USB in: + row to − row should read 3.2–3.4 V.")
    ws.draw({"3V3", "GND", "8", "9"})
    bus_columns(sh)
    gw_power(sh, ws, rails)
    bus_jumpers(sh, ws)
    sh.notes(1092, 420, ["Wires 14 and 15 cross; they never touch.", "Use the 3V3 pin at the top left and",
                         "the GND pin at the bottom left."])
    return sh


def lux_module(sh, y_first):
    y = y_first - 72

    def decor(s):
        rect(s, MOD_X + 40, y + 110, 30, 30, "#2b2b2b", stroke="none", rx=3, sw=0)
    return module(sh, MOD_X, y, MOD_W, 216, "BH1750 light", "GY-302 · I²C 0x23 · 3.3 V", LUX_PINS, "#e4ecf8",
                  y_first, used={"VCC", "GND", "SCL", "SDA"}, nc={"ADDR"}, decor=decor)


def wrap_power(sh, rails, hdr, top, vcc, gnd, vcc_hole, gnd_hole):
    """VCC and GND are a module's top pins: run them over the module and down its left side to the rails."""
    pv = [hdr.at("VCC"), (PIN_X + 51, hdr.y("VCC")), (PIN_X + 51, top + 22), (vcc_hole, top + 22), rails.p(vcc_hole)]
    pg = [hdr.at("GND"), (PIN_X + 81, hdr.y("GND")), (PIN_X + 81, top), (gnd_hole, top), rails.m(gnd_hole)]
    wire(sh, vcc, "amber", pv, chips=rails.chips(pv, 26))
    wire(sh, gnd, "black", pg, chips=rails.chips(pg, 26))


def gateway_2_light():
    sh, ws, rails = gw_base("Gateway step 2 · BH1750 light sensor (wires 1–4)",
                            "SCL and SDA go into the bus columns from step 1, not straight to the board. ADDR gets no wire (address 0x23).")
    ws.draw(earlier={"3V3", "GND", "8", "9"})
    bus_columns(sh)
    gw_power(sh, ws, rails, ghost=True)
    bus_jumpers(sh, ws, ghost=True)
    lux = lux_module(sh, SCL_ROWS[1] - 2 * PITCH)  # SCL sits level with SCL-bus hole b
    wire(sh, 3, "blue", [lux.at("SCL"), (SCL_X, SCL_ROWS[1])])
    wire(sh, 4, "teal", [lux.at("SDA"), (540, lux.y("SDA")), (540, SDA_ROWS[1]), (SDA_X, SDA_ROWS[1])])
    wrap_power(sh, rails, lux, lux.y("VCC") - 72 - 42, "1", "2", 148, 120)
    return sh


def co2_module(sh, y_first):
    y = y_first - 70

    def decor(s):
        rect(s, MOD_X + 30, y + 92, 44, 44, "#d7dbe0", stroke="#8a8f98", rx=4, sw=1.2)
        s.text(MOD_X + 16, y + 158, "Wire by the names printed", 11, "700", RAIL_RED)
        s.text(MOD_X + 16, y + 173, "on YOUR board: order varies.", 11, fill=RAIL_RED)
    return module(sh, MOD_X, y, MOD_W, 190, "SCD41 CO₂", "I²C 0x62 · 3.3 V", CO2_PINS, "#e6f2ea", y_first,
                  used={k for k, _ in CO2_PINS}, decor=decor)


def gateway_3_co2():
    sh, ws, rails = gw_base("Gateway step 3 · SCD41 CO₂ sensor (wires 5–8)",
                            "Same bus columns as the BH1750, the next free hole down. The pin order shown is the common one: check yours.")
    ws.draw(earlier={"3V3", "GND", "8", "9"})
    bus_columns(sh)
    gw_power(sh, ws, rails, ghost=True)
    bus_jumpers(sh, ws, ghost=True)
    co2 = co2_module(sh, SCL_ROWS[2] - 2 * PITCH)  # SCL sits level with SCL-bus hole c
    wire(sh, 7, "blue", [co2.at("SCL"), (SCL_X, SCL_ROWS[2])])
    wire(sh, 8, "teal", [co2.at("SDA"), (540, co2.y("SDA")), (540, SDA_ROWS[2]), (SDA_X, SDA_ROWS[2])])
    wrap_power(sh, rails, co2, co2.y("VCC") - 70 - 42, "5", "6", 204, 176)
    sh.notes(1092, 420, ["No pull-up resistors on your SCD41", "board? Keep the BH1750 wired too:",
                         "its 4.7 kΩ pull-ups serve both."])
    return sh


def mic_module(sh, y_first):
    y = y_first - 72

    def decor(s):
        s.base.append(f"<circle cx='{MOD_X + 60}' cy='{y + 104}' r='26' fill='#3a3a3a' stroke='{INK}' stroke-width='1.5'/>")
        s.base.append(f"<circle cx='{MOD_X + 60}' cy='{y + 104}' r='10' fill='#6b6b6b'/>")
    return module(sh, MOD_X, y, MOD_W, 160, "MAX4466 microphone", "analog out · 3.3 V", MIC_PINS, "#efe8f6",
                  y_first, used={k for k, _ in MIC_PINS}, decor=decor)


def gateway_4_mic():
    sh, ws, rails = gw_base("Gateway step 4 · MAX4466 microphone (wires 9–11)",
                            "OUT goes to GPIO 4, an ADC1 pin: ADC2 pins stop reading once Wi-Fi is on.")
    ws.draw({"4"}, earlier={"3V3", "GND"})
    gw_power(sh, ws, rails, ghost=True)
    mic = mic_module(sh, ws.pin("4")[1])  # OUT sits level with GPIO 4
    wire(sh, 9, "violet", [mic.at("OUT"), ws.pin("4")])
    p10 = [mic.at("GND"), (512, mic.y("GND")), rails.m(512)]
    wire(sh, 10, "black", p10, chips=rails.chips(p10))
    p11 = [mic.at("VCC"), (456, mic.y("VCC")), rails.p(456)]
    wire(sh, 11, "amber", p11, chips=rails.chips(p11))
    sh.notes(1092, 420, ["Gain: the tiny screw on the back.", "The reading rests near 2000 (half of",
                         "4095); a clap should swing it clearly."])
    return sh


GW_MAP = {
    "3V3": ("12", "amber", "+ rail (3.3 V)", "feeds every sensor"),
    "4": ("9", "violet", "MAX4466 OUT", ""),
    "8": ("14", "teal", "SDA bus column", "→ 2 sensors"),
    "9": ("15", "blue", "SCL bus column", "→ 2 sensors"),
    "GND": ("13", "black", "− rail", ""),
}


def gateway_map():
    sh, ws, rails = gw_base("Gateway · every wire at once: check this before the first power-up",
                            "15 wires, all on 3.3 V. The board itself runs on a 5 V phone charger in its USB-C port.",
                            ["Each pill = one jumper: number, colour, other end",
                             "Bus columns and rails list every wire in them",
                             "Never wire a pin marked boot, USB, PSRAM or RGB LED"], h=GW_H + 60, rails_y=GW_RAILS_Y + 60)
    ws.draw(set(GW_MAP))
    for key, (n, colour, to, note) in GW_MAP.items():
        x, y = ws.pin(key)
        leader(sh, (x, y), (x - 96, y), colour)
        pill(sh, x - 96, y, n, colour, to, note)
    for i, (col, colour, items) in enumerate((
            ("SCL bus column (above the centre gap)", "blue", [("3", "BH1750 SCL"), ("7", "SCD41 SCL"), ("15", "to GPIO 9")]),
            ("SDA bus column (below the centre gap)", "teal", [("4", "BH1750 SDA"), ("8", "SCD41 SDA"), ("14", "to GPIO 8")]))):
        y0 = 300 + i * 220
        sh.text(1080, y0, col, 13, "700", WIRE[colour])
        for k, (n, what) in enumerate(items):
            pill(sh, 1080, y0 + 36 + k * 44, n, colour, what, anchor="right", w=200)
    rail_taps(sh, rails, [
        ("1", "amber", "BH1750 VCC", "+", 316), ("5", "amber", "SCD41 VCC", "+", 540),
        ("11", "amber", "MAX4466 VCC", "+", 988), ("12", "amber", "Waveshare 3V3", "+", 1212),
        ("2", "black", "BH1750 GND", "−", 288), ("6", "black", "SCD41 GND", "−", 512),
        ("10", "black", "MAX4466 GND", "−", 736), ("13", "black", "Waveshare GND", "−", 960),
    ])
    return sh


# ---------------------------------------------------------------- checks and output

SHEETS = {
    "node-1-power": (node_1_power, "Node step 1: DC jack to the breadboard power rails"),
    "node-2-radar": (node_2_radar, "Node step 2: LD2410 radar to the FireBeetle 2"),
    "node-3-tof": (node_3_tof, "Node step 3: VL53L1X distance sensor to the FireBeetle 2"),
    "node-4-servo": (node_4_servo, "Node step 4: servo and capacitor"),
    "node-map": (node_map, "Node pin map: every wire on the FireBeetle 2"),
    "gateway-1-rails": (gateway_1_rails, "Gateway step 1: 3.3 V rails and I2C bus columns"),
    "gateway-2-light": (gateway_2_light, "Gateway step 2: BH1750 light sensor"),
    "gateway-3-co2": (gateway_3_co2, "Gateway step 3: SCD41 CO2 sensor"),
    "gateway-4-mic": (gateway_4_mic, "Gateway step 4: MAX4466 microphone"),
    "gateway-map": (gateway_map, "Gateway pin map: every wire on the Waveshare board"),
}


def check_against_firmware():
    """Refuse to draw sheets that disagree with the pins the firmware actually uses."""
    import re

    def defines(path):
        text = (HERE.parents[1] / "firmware" / path).read_text(encoding="utf-8")
        return {m[0]: m[1] for m in re.findall(r"#define\s+(PIN_\w+)\s+(\d+)", text)}

    node, gw = defines("node/pins.h"), defines("gateway/pins.h")
    drawn_node = {"PIN_LD_RX": "17", "PIN_LD_TX": "18", "PIN_LD_OUT": "16", "PIN_TOF_SDA": "9",
                  "PIN_TOF_SCL": "38", "PIN_TOF_INT": "15", "PIN_SERVO": "12"}
    drawn_gw = {"PIN_I2C_SDA": "8", "PIN_I2C_SCL": "9", "PIN_MIC": "4"}
    for name, gpio in drawn_node.items():
        assert node.get(name) == gpio, f"node/pins.h {name}={node.get(name)} but the sheets draw GPIO {gpio}"
        assert gpio in NODE_MAP and gpio not in FB_RESERVED, f"node GPIO {gpio} missing from the map, or reserved"
    for name, gpio in drawn_gw.items():
        assert gw.get(name) == gpio, f"gateway/pins.h {name}={gw.get(name)} but the sheets draw GPIO {gpio}"
        assert gpio in GW_MAP and gpio not in WS_RESERVED, f"gateway GPIO {gpio} missing from the map, or reserved"


BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome", "chromium", "chromium-browser", "microsoft-edge",
]


def write_png(svg_path, scale=2):
    """Renders the SVG to a PNG beside it with headless Chrome or Edge (2x, for printing and chat)."""
    import re
    import shutil
    import subprocess
    import tempfile

    browser = next((b for b in BROWSERS if Path(b).exists() or shutil.which(b)), None)
    if not browser:
        print("no Chrome or Edge found: skipped", svg_path.with_suffix(".png").name)
        return
    svg = svg_path.read_text(encoding="utf-8")
    w, h = map(int, re.search(r"viewBox='0 0 (\d+) (\d+)'", svg).groups())
    png = HERE / "png" / f"{svg_path.stem}.png"
    png.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "sheet.html"
        page.write_text(f"<!doctype html><meta charset='utf-8'><body style='margin:0'>{svg}</body>", encoding="utf-8")
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--force-device-scale-factor={scale}", f"--window-size={w},{h}",
                        f"--screenshot={png}", page.as_uri()], check=True, capture_output=True, timeout=120)
    print("wrote", png.relative_to(HERE))


if __name__ == "__main__":
    import sys

    check_against_firmware()
    args = set(sys.argv[1:])
    png = "--no-png" not in args
    only = args - {"--no-png"}
    for name, (make, label) in SHEETS.items():
        if only and name not in only:
            continue
        path = HERE / "svg" / f"{name}.svg"
        path.parent.mkdir(exist_ok=True)
        path.write_text(make().svg(label), encoding="utf-8")
        print("wrote", path.relative_to(HERE))
        if png:
            write_png(path)
