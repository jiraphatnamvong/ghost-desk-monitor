"""Draws the breadboard layouts in breadboard-layout.md: every part and wire at its real hole, one sheet per breadboard.

    python docs/wiring/draw_layout.py            both sheets, SVG + PNG (svg/layout-node.svg, svg/layout-gateway.svg)
    python docs/wiring/draw_layout.py --no-png   SVG only

The pin orders come from draw_wiring.py (the same tables the wiring sheets use, checked against the datasheets and
firmware/*/pins.h). The part positions and wires below must match breadboard-layout.md: change both together.
Rail holes are drawn at every column so each rail wire has an address; on the real board use the rail hole nearest
that column (MB-102 rails come in groups of five).
"""

import sys
from html import escape
from pathlib import Path

import draw_wiring as dw

HERE = Path(__file__).resolve().parent
P = 16                 # one 0.1" breadboard pitch, in px
X0 = 112               # x of column 1
COLS = 63
BT = 140               # top edge of the breadboard
ROWY = {"top+": 20, "top-": 36, "j": 70, "i": 86, "h": 102, "g": 118, "f": 134,
        "e": 182, "d": 198, "c": 214, "b": 230, "a": 246, "bot+": 280, "bot-": 296}
BOARD_H = 316
COLOUR = {"red": "#d1453b", "black": "#2b2b2b", "green": "#2e9e5b", "white": "#ffffff", "orange": "#e8892b",
          "yellow": "#d4a800", "blue": "#2f6fb0", "grey": "#8a9099"}
W = 1240


def cx(col):
    return X0 + (col - 1) * P


def cy(row):
    return BT + ROWY[row]


def hole(spec):
    """'d37' -> (x, y); 'top+21' / 'bot-46' -> the rail hole at that column."""
    for rail in ("top+", "top-", "bot+", "bot-"):
        if spec.startswith(rail):
            return cx(int(spec[len(rail):])), cy(rail)
    return cx(int(spec[1:])), cy(spec[0])


def vtext(sh, x, y, s, size=8.5, fill=dw.INK, weight="400", anchor="middle"):
    sh.top.append(f"<text x='{x:g}' y='{y:g}' font-size='{size}' font-weight='{weight}' fill='{fill}' "
                  f"text-anchor='{anchor}' dominant-baseline='central' transform='rotate(-90 {x:g} {y:g})'>"
                  f"{escape(s)}</text>")


def breadboard(sh, title):
    left, right = cx(1) - 34, cx(COLS) + 34
    dw.rect(sh, left, BT, right - left, BOARD_H, "#f6f4ee", stroke="#c8c3b4", rx=10, sw=1.5, layer=sh.base)
    sh.base.append(f"<rect x='{left + 6}' y='{cy('f') + 16}' width='{right - left - 12}' height='{cy('e') - cy('f') - 32}' "
                   f"fill='#e6e1d3' rx='3'/>")
    sh.text(cx(58), cy("f") + (cy("e") - cy("f")) / 2, "centre gap", 10, fill=dw.MUTED, anchor="middle",
            layer=sh.base)
    for top, sign, colour in (("top+", "+", dw.RAIL_RED), ("top-", "−", "#2f6fb0"), ("bot+", "+", dw.RAIL_RED),
                              ("bot-", "−", "#2f6fb0")):
        y = cy(top)
        off = -8 if sign == "+" else 8
        sh.base.append(f"<line x1='{left + 18}' y1='{y + off}' x2='{right - 18}' y2='{y + off}' stroke='{colour}' "
                       f"stroke-width='1.6'/>")
        sh.text(left + 10, y, sign, 13, "700", fill=colour, anchor="middle", layer=sh.base)
        sh.text(right - 10, y, sign, 13, "700", fill=colour, anchor="middle", layer=sh.base)
    for row in ROWY:
        for c in range(1, COLS + 1):
            x, y = cx(c), cy(row)
            sh.base.append(f"<rect x='{x - 2.5}' y='{y - 2.5}' width='5' height='5' rx='1' fill='#c3c7cd'/>")
        if row in "abcdefghij":
            sh.text(cx(1) - 18, cy(row), row, 10, "700", fill=dw.MUTED, anchor="middle", layer=sh.base)
            sh.text(cx(COLS) + 18, cy(row), row, 10, "700", fill=dw.MUTED, anchor="middle", layer=sh.base)
    for c in [1] + list(range(5, COLS + 1, 5)) + [COLS]:
        sh.text(cx(c), BT + 53, str(c), 9.5, fill=dw.MUTED, anchor="middle", layer=sh.base)
        sh.text(cx(c), BT + 263, str(c), 9.5, fill=dw.MUTED, anchor="middle", layer=sh.base)


def dev_board(sh, name, c1, c2, rows, pins, used, usb_note):
    """A dev board straddling the gap. pins = {(row, col): label}. used = set of (row, col) that carry a wire."""
    y1, y2 = cy(rows[0]) - 13, cy(rows[1]) + 13
    sh.wires.append(f"<rect x='{cx(c1) - 11}' y='{y1}' width='{cx(c2) - cx(c1) + 22}' height='{y2 - y1}' rx='6' "
                    f"fill='#23272e' fill-opacity='0.86' stroke='#111' stroke-width='1.5'/>")
    sh.text((cx(c1) + cx(c2)) / 2, (y1 + y2) / 2, name, 13, "700", fill="#ffffff", anchor="middle")
    ux = cx(c1) - 11
    sh.wires.append(f"<rect x='{ux - 30}' y='{(y1 + y2) / 2 - 11}' width='32' height='22' rx='4' fill='#b9bdc4' "
                    f"stroke='#6b6e73' stroke-width='1.2'/>")
    vtext(sh, ux - 44, (y1 + y2) / 2, usb_note, 10, dw.MUTED)
    for (row, col), label in pins.items():
        x, y = cx(col), cy(row)
        on = (row, col) in used
        sh.top.append(f"<circle cx='{x}' cy='{y}' r='{4.2 if on else 3}' fill='{dw.HILITE if on else '#d9dde3'}' "
                      f"stroke='#111' stroke-width='{1.2 if on else 0.6}'/>")
        ty = y + (22 if row == rows[0] else -22)
        vtext(sh, x, ty, label, 8.5, "#ffffff" if not on else dw.HILITE, "700" if on else "400")


def module(sh, name, row, c1, labels, lean, fill, note=""):
    """A breakout with its pins in `row` from column c1, leaning over the gap ('up' or 'down')."""
    c2 = c1 + len(labels) - 1
    ya = cy(row)
    yb = ya - 70 if lean == "up" else ya + 70
    top, bottom = min(ya, yb) - 8, max(ya, yb) + 8
    sh.wires.append(f"<rect x='{cx(c1) - 12}' y='{top}' width='{cx(c2) - cx(c1) + 24}' height='{bottom - top}' rx='5' "
                    f"fill='{fill}' fill-opacity='0.93' stroke='{dw.INK}' stroke-width='1.4'/>")
    far = top + 14 if lean == "up" else bottom - 14
    sh.text((cx(c1) + cx(c2)) / 2, far, name, 11, "700", anchor="middle")
    if note:
        sh.text((cx(c1) + cx(c2)) / 2, far + (13 if lean == "up" else -13), note, 9, fill=dw.MUTED, anchor="middle")
    for i, lab in enumerate(labels):
        x = cx(c1 + i)
        sh.top.append(f"<circle cx='{x}' cy='{ya}' r='4' fill='{dw.HILITE}' stroke='#111' stroke-width='1.1'/>")
        vtext(sh, x, ya + (-20 if lean == "up" else 20), lab, 8.5, dw.INK, "700")


def jumper(sh, n, colour, a, b, at=0.5):
    """One jumper from hole a to hole b, drawn as a low arc. Its number sits at `at` (0 = start, 1 = end) along the
    arc; a wire that only drops into a rail gets its number just outside the board edge (staggered for neighbours)."""
    (x1, y1), (x2, y2) = hole(a), hole(b)
    c = COLOUR[colour]
    span = abs(x2 - x1)
    rail = b[:3] in ("top", "bot") and not a[:3] in ("top", "bot")
    if span < 2:  # straight up or down (rail taps, bridges)
        d = f"M{x1},{y1} L{x2},{y2}"
        mx, my = x1, (y1 + y2) / 2
        if rail:
            col = int(b[4:])
            step = 22 if col % 2 else 44
            my = BT - step + 4 if b.startswith("top") else BT + BOARD_H + step - 4
            edge = BT if b.startswith("top") else BT + BOARD_H
            sh.wires.append(f"<line x1='{x2}' y1='{y2}' x2='{mx}' y2='{my}' stroke='{c if colour != 'white' else '#9aa0a8'}' "
                            f"stroke-width='1' stroke-dasharray='2 2'/>")
    else:
        lift = min(20, 8 + span * 0.04)
        side = 1 if min(y1, y2) > cy("e") - 4 else -1  # bottom-half wires bow toward the bottom edge
        k1 = (x1 + (x2 - x1) * 0.25, max(y1, y2) + side * lift if side > 0 else min(y1, y2) - lift)
        k2 = (x1 + (x2 - x1) * 0.75, k1[1])
        d = f"M{x1},{y1} C{k1[0]:.1f},{k1[1]:.1f} {k2[0]:.1f},{k2[1]:.1f} {x2},{y2}"
        u = at
        bez = lambda p0, p1, p2, p3: (1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u ** 2 * p2 + u ** 3 * p3
        mx, my = bez(x1, k1[0], k2[0], x2), bez(y1, k1[1], k2[1], y2)
    sh.wires.append(f"<path d='{d}' fill='none' stroke='#ffffff' stroke-width='6.5' stroke-linecap='round'/>")
    sh.wires.append(f"<path d='{d}' fill='none' stroke='{c}' stroke-width='3.6' stroke-linecap='round'"
                    f"{' stroke-opacity=\"1\"' if colour != 'white' else ''}/>")
    if colour == "white":
        sh.wires.append(f"<path d='{d}' fill='none' stroke='#9aa0a8' stroke-width='0.8' stroke-dasharray='3 3'/>")
    for x, y in ((x1, y1), (x2, y2)):
        sh.top.append(f"<circle cx='{x}' cy='{y}' r='3.4' fill='{c}' stroke='#111' stroke-width='1'/>")
    sh.top.append(f"<circle cx='{mx:.1f}' cy='{my:.1f}' r='9' fill='#ffffff' stroke='{c if colour != 'white' else '#6b6e73'}' "
                  f"stroke-width='2'/>")
    sh.text(mx, my, n, 9 if len(n) < 3 else 7.5, "700", anchor="middle")


def wire_list(sh, y, wires):
    sh.text(40, y, "Wires (number · from → to · colour)", 13, "700")
    per_col = (len(wires) + 2) // 3
    for i, (n, colour, a, b, note) in enumerate(wires):
        col, row = divmod(i, per_col)
        x, yy = 40 + col * 400, y + 26 + row * 21
        c = COLOUR[colour]
        sh.top.append(f"<circle cx='{x + 9}' cy='{yy}' r='9' fill='#ffffff' stroke='{c if colour != 'white' else '#6b6e73'}' stroke-width='2'/>")
        sh.text(x + 9, yy, n, 9 if len(n) < 3 else 7.5, "700", anchor="middle")
        sh.rich(x + 26, yy, [(f"{a} → {b}", 12.5, "700", dw.INK), (f"  {colour}{' · ' + note if note else ''}", 11.5, "400", dw.MUTED)])
    return y + 26 + per_col * 21


# ---------------------------------------------------------------- node

NODE_WIRES = [
    ("1", "green", "d37", "a6", "radar TX → SCK"),
    ("2", "white", "c38", "a13", "radar RX → D6"),
    ("3", "orange", "b36", "a8", "radar OUT → MI"),
    ("4", "red", "a40", "bot+40", "radar VCC"),
    ("5", "black", "a39", "bot-39", "radar GND"),
    ("6", "red", "d26", "a2", "ToF VCC → 3V3"),
    ("7", "black", "a27", "bot-27", "ToF GND"),
    ("8", "yellow", "c28", "a15", "ToF SCL → D3"),
    ("9", "blue", "b29", "a12", "ToF SDA → D7"),
    ("10", "grey", "d30", "a7", "ToF GPIO1 → MO, optional"),
    ("11", "red", "j5", "top+5", "VCC: only without USB"),
    ("12", "black", "a4", "bot-4", "FireBeetle GND"),
    ("13", "orange", "j16", "i20", "D12 → servo S"),
    ("14", "red", "i21", "top+21", "servo +"),
    ("15", "black", "i22", "top-22", "servo −"),
    ("B1", "red", "top+45", "bot+45", "rail bridge"),
    ("B2", "black", "top-46", "bot-46", "rail bridge"),
]


# where each long wire's number sits along it, so the numbers don't pile up
NODE_AT = {"1": 0.12, "2": 0.62, "3": 0.25, "6": 0.33, "8": 0.3, "9": 0.12, "10": 0.75, "13": 0.5}
GW_AT = {"15": 0.3, "14": 0.62, "9": 0.8, "7": 0.35, "8": 0.7}


def node_sheet():
    sh = dw.Sheet(W, 782, "Node breadboard layout · FireBeetle 2",
                  "Every part and wire at its hole. Same connections as device tests 01–05; see breadboard-layout.md.")
    breadboard(sh, "node")
    pins = {}
    for i, (_, front, _) in enumerate(dw.FB_LEFT):
        pins[("b", 1 + i)] = front
    for i, (_, front, _) in enumerate(dw.FB_RIGHT):
        pins[("i", 1 + dw.FB_RIGHT_OFFSET + i)] = front
    used = {("b", c) for c in (2, 4, 6, 7, 8, 12, 13, 15)} | {("i", 5), ("i", 16)}
    dev_board(sh, "FireBeetle 2 ESP32-S3", 1, 18, ("i", "b"), pins, used, "USB-C")
    module(sh, "VL53L1X", "e", 26, ["VCC", "GND", "SCL", "SDA", "GPIO1", "XSHUT"], "up", "#e9e2f5", "window facing out")
    module(sh, "LD2410", "e", 36, ["OUT", "TX", "RX", "GND", "VCC"], "up", "#e3efe6", "antenna facing out")
    # servo header on row h, cols 20-22
    x1, x2, y = cx(20) - 9, cx(22) + 9, cy("h")
    sh.wires.append(f"<rect x='{x1}' y='{y - 9}' width='{x2 - x1}' height='18' rx='3' fill='#2b2b2b'/>")
    for c, lab, col in ((20, "S", "#e8892b"), (21, "+", "#d1453b"), (22, "−", "#6b4f3a")):
        sh.top.append(f"<circle cx='{cx(c)}' cy='{y}' r='3.6' fill='{col}' stroke='#fff' stroke-width='1'/>")
    sh.text(cx(21.5), cy("g") + 2, "servo plug", 9.5, "700", anchor="middle")
    sh.text(cx(21.5), cy("f"), "S · + · −", 9, fill=dw.MUTED, anchor="middle")
    # C1 across the top rails at col 23, DC jack at col 24
    yc = (cy("top+") + cy("top-")) / 2
    sh.top.append(f"<rect x='{cx(23) - 7}' y='{cy('top+') - 4}' width='14' height='{cy('top-') - cy('top+') + 8}' rx='6' "
                  f"fill='#1f3d7a' stroke='#111' stroke-width='1'/>")
    sh.top.append(f"<rect x='{cx(23) - 7}' y='{cy('top-') - 6}' width='14' height='6' fill='#d9dde3'/>")
    sh.text(cx(19.6), BT - 30, "C1 1000 µF", 10, "700", anchor="end")
    sh.text(cx(19.6), BT - 17, "stripe on −", 9, fill=dw.MUTED, anchor="end")
    sh.wires.append(f"<line x1='{cx(19.8)}' y1='{BT - 24}' x2='{cx(23) - 6}' y2='{cy("top+") - 6}' stroke='{dw.MUTED}' stroke-width='1'/>")
    for rail, colour in (("top+", "#d1453b"), ("top-", "#2b2b2b")):
        sh.wires.append(f"<path d='M{cx(24) + 0.5},{cy(rail)} C{cx(24) + 30},{cy(rail) - 30} {cx(27)},{BT - 30} {cx(29)},{BT - 32}' "
                        f"fill='none' stroke='{colour}' stroke-width='3.2'/>")
        sh.top.append(f"<circle cx='{cx(24)}' cy='{cy(rail)}' r='3.4' fill='{colour}' stroke='#111' stroke-width='1'/>")
    sh.text(cx(30), BT - 32, "DC jack 5 V 2 A (16 red, 17 black)", 10, "700")
    for n, colour, a, b, _ in NODE_WIRES:
        jumper(sh, n, colour, a, b, NODE_AT.get(n, 0.5))
    end = wire_list(sh, BT + BOARD_H + 70, [(n, c, a, b, note) for n, c, a, b, note in NODE_WIRES])
    sh.notes(40, end + 14, [
        "Before wiring: beep each rail end to end; if it is cut in the middle, bridge the cut on all four rails.",
        "Wire 11 goes in only when the node runs on the adapter with USB unplugged. Never both at once.",
        "For testing, stand this breadboard on its top long edge with the sensors facing the chair at seat height.",
    ])
    return sh


# ---------------------------------------------------------------- gateway

GW_WIRES = [
    ("12", "red", "j22", "top+22", "3V3 → + rail"),
    ("13", "black", "j1", "top-1", "GND → − rail"),
    ("9", "orange", "j19", "h25", "GPIO 4 → mic OUT"),
    ("10", "black", "j26", "top-26", "mic GND"),
    ("11", "red", "j27", "top+27", "mic VCC"),
    ("1", "red", "j31", "top+31", "BH1750 VCC"),
    ("2", "black", "j32", "top-32", "BH1750 GND"),
    ("15", "yellow", "j8", "h33", "GPIO 9 (SCL) → bus"),
    ("14", "blue", "j11", "h34", "GPIO 8 (SDA) → bus"),
    ("7", "yellow", "g33", "h52", "SCL bus → SCD41"),
    ("8", "blue", "g34", "h53", "SDA bus → SCD41"),
    ("5", "red", "j50", "top+50", "SCD41 VCC"),
    ("6", "black", "j51", "top-51", "SCD41 GND"),
]


def gateway_sheet():
    sh = dw.Sheet(W, 742, "Gateway breadboard layout · Waveshare ESP32-S3",
                  "Every part and wire at its hole. Same connections as device tests 06–09; all 3.3 V on the top rails.")
    breadboard(sh, "gateway")
    pins = {}
    for i, (_, label) in enumerate(dw.WS_LEFT):
        pins[("i", 22 - i)] = label
    for i, (_, label) in enumerate(dw.WS_RIGHT):
        pins[("b", 22 - i)] = label
    used = {("i", c) for c in (1, 8, 11, 19, 22)}
    dev_board(sh, "Waveshare ESP32-S3 · antenna end →", 1, 22, ("i", "b"), pins, used, "USB-C")
    module(sh, "MAX4466", "f", 25, ["OUT", "GND", "VCC"], "down", "#f5e6ea")
    module(sh, "BH1750", "f", 31, ["VCC", "GND", "SCL", "SDA", "ADDR"], "down", "#e4ecf8", "sensor facing up")
    module(sh, "SCD41", "f", 50, ["VCC", "GND", "SCL", "SDA"], "down", "#e6f2ec", "check its labels")
    for n, colour, a, b, _ in GW_WIRES:
        jumper(sh, n, colour, a, b, GW_AT.get(n, 0.5))
    end = wire_list(sh, BT + BOARD_H + 70, GW_WIRES)
    sh.notes(40, end + 14, [
        "The BH1750's SCL and SDA columns are the I²C bus: 15 and 14 come in there, 7 and 8 go on to the SCD41.",
        "The SCD41 sits far from the ESP32 (its heat made the temperature read high) and from the mic.",
        "If the + and − rails are cut in the middle, bridge the cut: the SCD41 is on the right half.",
    ])
    return sh


def main():
    out = HERE / "svg"
    out.mkdir(exist_ok=True)
    for name, make, label in (("layout-node", node_sheet, "Node breadboard layout"),
                              ("layout-gateway", gateway_sheet, "Gateway breadboard layout")):
        path = out / f"{name}.svg"
        path.write_text(make().svg(label), encoding="utf-8")
        print(f"wrote {path.relative_to(HERE)}")
        if "--no-png" not in sys.argv:
            dw.write_png(path)


if __name__ == "__main__":
    main()
