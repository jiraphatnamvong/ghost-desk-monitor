"""Record labelled training data for the node's presence model, through the gateway.

    python ml/record.py person sitting            2 minutes of "someone seated", situation "sitting"
    python ml/record.py empty chair --seconds 90  90 s of an empty chair
    python ml/record.py nearby walking --who B    someone walking past; "B" = who did it
    python ml/record.py person still --seconds 300 --eval
                                                  5 min of sitting still, saved to ml/data/eval/ (test only)

Labels: person (someone in this chair) · empty (nobody in it, bags count as empty) · nearby (someone close but not
seated here). The gateway must be on USB and the node running. Only rows from --node (default 1) are kept, so another
powered node does not get the label too.

It sends "log <label>" to the gateway, keeps every CSV line it prints (10 a second: move0..8, still0..8, tof_mm, ai),
sends "log off" at the end and saves ml/data/<label>_<situation>_<who>_<date>_<n>.csv. Then run ml/train.py.
Needs pyserial and Python 3.10+. The port is opened without touching DTR/RTS, so the gateway does not restart.
"""

import argparse
import datetime as dt
import sys
import time
from pathlib import Path

import serial
from serial.tools import list_ports

DATA = Path(__file__).resolve().parent / "data"
LABELS = ("person", "empty", "nearby")
ESPRESSIF_USB = 0x303A  # the ESP32-S3's own USB port; the Waveshare's CH343 port shows a different vendor


def find_port():
    ports = [p for p in list_ports.comports() if p.vid == ESPRESSIF_USB]
    if len(ports) == 1:
        return ports[0].device
    sys.exit("Can't tell which port is the gateway: plug in only the gateway, or pass --port COMx.")


def open_quietly(port):
    s = serial.Serial()
    s.port, s.baudrate, s.timeout = port, 115200, 0.2
    s.dtr = False  # opening with DTR/RTS asserted can restart an ESP32-S3
    s.rts = False
    s.open()
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("label", choices=LABELS)
    ap.add_argument("situation", help="one word for what was going on, e.g. sitting, typing, leaning, chair, bag, walking")
    ap.add_argument("--seconds", type=int, default=120)
    ap.add_argument("--who", default="A", help="who was in the recording (a letter is enough)")
    ap.add_argument("--node", type=int, default=1,
                    help="keep only this desk's rows (default 1): the gateway logs every node it hears, and another "
                         "powered node's rows would get this label too")
    ap.add_argument("--port")
    ap.add_argument("--countdown", type=int, default=5, help="seconds to get into position before recording starts")
    ap.add_argument("--eval", action="store_true",
                    help="save to ml/data/eval/: a long test recording that train.py scores but never trains on")
    args = ap.parse_args()

    folder = DATA / "eval" if args.eval else DATA
    folder.mkdir(parents=True, exist_ok=True)
    day = dt.date.today().isoformat()
    stem = f"{args.label}_{args.situation}_{args.who}_{day}"
    n = 1 + len(list(folder.glob(stem + "_*.csv")))
    out = folder / f"{stem}_{n}.csv"

    port = args.port or find_port()
    s = open_quietly(port)
    for i in range(args.countdown, 0, -1):
        print(f"starting in {i} s: {args.label} / {args.situation}", flush=True)
        time.sleep(1)
    s.reset_input_buffer()
    s.write(f"log {args.label}\n".encode())

    header, rows, buf = None, [], b""
    t_end = time.time() + args.seconds
    next_note = time.time() + 10
    while time.time() < t_end:
        buf += s.read(4096)
        *lines, buf = buf.split(b"\n")
        for raw in lines:
            line = raw.decode(errors="replace").strip()
            if line.startswith("label,node,"):
                header = line
            elif line.startswith(f"{args.label},{args.node},"):
                rows.append(line)
        if time.time() >= next_note:
            left = int(t_end - time.time())
            ai = rows[-1].rsplit(",", 1)[-1] if rows and header and header.endswith(",ai") else "?"
            print(f"  {len(rows):5d} samples, {left:3d} s left, node AI now {ai}", flush=True)
            next_note += 10
    s.write(b"log off\n")
    time.sleep(0.3)
    s.close()

    if not rows:
        sys.exit("No samples arrived: is the node powered and linked? (gateway 'state' should list D01)")
    header = header or "label,node,t_ms," + ",".join(f"move{g}" for g in range(9)) + "," + ",".join(f"still{g}" for g in range(9)) + ",tof_mm,ai"
    out.write_text(header + "\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(f"saved {len(rows)} samples ({len(rows) / 10:.0f} s) to {out.relative_to(DATA.parent.parent)}")


if __name__ == "__main__":
    main()
