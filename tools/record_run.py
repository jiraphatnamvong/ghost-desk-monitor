"""Log a whole-system test run: the gateway's Serial output and every new Supabase row, written as they arrive.

    python tools/record_run.py walkout --minutes 4 --demo     4 min with demo mode on (off again at the end)
    python tools/record_run.py day1 --minutes 1440            a 24 h run (normal timers)
    python tools/record_run.py day1 --minutes 1440 --samples  ... and keep the raw samples (in logs/raw/, not in git)

Writes logs/system-runs/<date>_<name>/ (logs/README.md has the rules):
  run.md        when, how long, demo mode, the firmware commit; add your notes under "What was done"
  gateway.log   every gateway line (states, photos, Claude answers, Discord, room readings) with the laptop's time
  supabase.log  every new desk_events, photo_checks, room_env and link_stats row
  samples.csv   the raw 10 Hz samples (move0..8, still0..8, tof_mm, ai) for runs up to 30 min; longer runs only
                with --samples, and then into logs/raw/<date>_<name>/ (about 70 MB a day: too big for git)
The gateway must be on USB (or pass --port COMx to log a node instead). The script holds the port, so to type a command
(snap 1, status, demo on) write it as a line in <run folder>/cmd.txt: it is sent within 2 s and logged. Stop early with Ctrl+C: what was logged is kept. A run folder that already exists is never
overwritten: pick a new name. Needs pyserial; reads the Supabase URL and anon key from firmware/gateway/secrets.h.
"""

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import serial
from serial.tools import list_ports

ROOT = Path(__file__).resolve().parent.parent
TABLES = {  # table -> columns worth logging
    "desk_events": "id,created_at,node_id,state,prev_state,reason,absent_s,ai_class,presence,demo",
    "photo_checks": "id,created_at,node_id,answer,http_code,ms,photo_bytes,manual,demo",
    "room_env": "id,created_at,co2_ppm,temp_c,rh,lux,sound_level,sound_peak",
    "link_stats": "id,created_at,node_id,rx,lost,dup,reboots,offline",
}


def secrets():
    text = (ROOT / "firmware/gateway/secrets.h").read_text(encoding="utf-8")
    return dict(re.findall(r'#define\s+(\w+)\s+"([^"]*)"', text))


class Supabase:
    def __init__(self, url, key):
        self.url, self.h = url, {"apikey": key, "Authorization": f"Bearer {key}", "Content-Type": "application/json"}

    def get(self, query):
        req = urllib.request.Request(f"{self.url}/rest/v1/{query}", headers=self.h)
        return json.loads(urllib.request.urlopen(req, timeout=10).read())

    def set_demo(self, on, tries=12):
        """Switch demo mode; retry for about 2 min, because the internet may be down (a Wi-Fi-loss test)."""
        req = urllib.request.Request(f"{self.url}/rest/v1/settings?id=eq.1", data=json.dumps({"demo_mode": on}).encode(),
                                     headers={**self.h, "Prefer": "return=minimal"}, method="PATCH")
        for i in range(tries):
            try:
                urllib.request.urlopen(req, timeout=10)
                return True
            except OSError as e:  # URLError and timeouts are OSErrors
                print(f"  demo_mode -> {on} failed ({e}); retry {i + 1}/{tries}", flush=True)
                time.sleep(10)
        print(f"  WARNING: demo_mode is still {not on}: switch it with the dashboard's Staff page", flush=True)
        return False


def gateway_port():
    ports = [p.device for p in list_ports.comports() if p.vid == 0x303A]
    if len(ports) != 1:
        sys.exit("Plug in only the gateway (its ESP32-S3 USB port), or pass --port COMx.")
    return ports[0]


def now():
    return dt.datetime.now().strftime("%H:%M:%S.%f")[:-3]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("name", help="short run name, e.g. run3")
    ap.add_argument("--minutes", type=float, default=4)
    ap.add_argument("--demo", action="store_true", help="demo mode on during the run, off again at the end")
    ap.add_argument("--port")
    ap.add_argument("--samples", action="store_true", help="keep raw samples for a run over 30 min (into logs/raw/)")
    ap.add_argument("--no-samples", action="store_true", help="don't record raw samples at all")
    args = ap.parse_args()

    run = f"{dt.date.today().isoformat()}_{args.name}"
    out = ROOT / "logs" / "system-runs" / run
    if out.exists():
        sys.exit(f"{out.relative_to(ROOT)} already exists: pick another name so two runs never mix")
    out.mkdir(parents=True)
    keep_samples = not args.no_samples and (args.minutes <= 30 or args.samples)
    sample_dir = out if args.minutes <= 30 else ROOT / "logs" / "raw" / run
    try:
        commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "firmware"], capture_output=True, text=True).stdout.strip()
    except OSError:
        commit, dirty = "unknown", ""
    started = dt.datetime.now().isoformat(timespec="seconds")
    (out / "run.md").write_text(
        f"# {run}\n\n"
        f"- Started: {started}\n- Planned length: {args.minutes} min\n- Demo mode: {'on' if args.demo else 'as set in Supabase'}\n"
        f"- Firmware: commit `{commit}`{' with uncommitted firmware changes' if dirty else ''}\n"
        f"- Raw samples: {('`samples.csv` here' if sample_dir == out else f'`logs/raw/{run}/samples.csv` (not in git)') if keep_samples else 'not recorded'}\n\n"
        "## What was done\n\n(who, where the node stood, what happened when: fill this in)\n\n## Result\n\n(fill this in)\n",
        encoding="utf-8")
    s = secrets()
    db = Supabase(s["SUPABASE_URL"], s["SUPABASE_ANON_KEY"])
    last = {t: (db.get(f"{t}?select=id&order=id.desc&limit=1") or [{"id": 0}])[0]["id"] for t in TABLES}

    ser = serial.Serial()
    ser.port, ser.baudrate, ser.timeout = args.port or gateway_port(), 115200, 0.2
    ser.dtr = ser.rts = False  # don't restart the gateway when opening the port
    ser.open()

    glog = open(out / "gateway.log", "a", encoding="utf-8", buffering=1)
    slog = open(out / "supabase.log", "a", encoding="utf-8", buffering=1)
    samples = None
    if keep_samples:
        sample_dir.mkdir(parents=True, exist_ok=True)
        samples = open(sample_dir / "samples.csv", "a", encoding="utf-8", buffering=1)
    for f in (glog, slog):
        f.write(f"# {args.name} started {dt.datetime.now().isoformat(timespec='seconds')}, {args.minutes} min, demo={'on' if args.demo else 'unchanged'}\n")
    if args.demo:
        db.set_demo(True)
        slog.write(f"{now()} settings demo_mode -> true\n")
    ser.write(b"state\n")
    time.sleep(0.3)
    if samples:
        ser.write(b"log test\n")
    print(f"logging to {out.relative_to(ROOT)} for {args.minutes} min (Ctrl+C stops early)", flush=True)

    end = time.time() + args.minutes * 60
    next_poll, buf = 0.0, b""
    try:
        while time.time() < end:
            try:
                buf += ser.read(4096) if ser.is_open else b""
            except serial.SerialException:  # unplugged (a power-cut test): keep logging Supabase, reopen later
                ser.close()
                glog.write(f"{now()} [record_run] port lost, Supabase logging goes on\n")
                print("  port lost: still logging Supabase, will reopen the port when it is back", flush=True)
            if not ser.is_open:
                try:
                    time.sleep(0.5)
                    ser.open()
                    glog.write(f"{now()} [record_run] port back\n")
                    print("  port back", flush=True)
                except serial.SerialException:
                    pass
            *lines, buf = buf.split(b"\n")
            for raw in lines:
                line = raw.decode(errors="replace").rstrip("\r")
                if not line:
                    continue
                if line.startswith(("test,", "label,node,")):  # raw samples and their header go to samples.csv
                    if samples:  # the first column (the "test" label) becomes the laptop's time
                        first = "laptop_time" if line.startswith("label,") else now()
                        samples.write(first + line[line.index(","):] + "\n")
                    continue
                glog.write(f"{now()} {line}\n")
                print(f"  gw  {line[:110]}", flush=True)
            if time.time() >= next_poll:
                next_poll = time.time() + 2
                cmd_file = out / "cmd.txt"  # commands for the board while the port is held: write lines here
                if cmd_file.exists() and ser.is_open:
                    for cmd in cmd_file.read_text(encoding="utf-8").splitlines():
                        if cmd.strip():
                            ser.write(cmd.strip().encode() + b"\n")
                            glog.write(f"{now()} > {cmd.strip()}\n")
                            time.sleep(0.3)
                    cmd_file.unlink()
                for table, cols in TABLES.items():
                    try:
                        for row in db.get(f"{table}?select={cols}&id=gt.{last[table]}&order=id.asc"):
                            last[table] = row["id"]
                            slog.write(f"{now()} {table} {json.dumps(row, ensure_ascii=False)}\n")
                            if table in ("desk_events", "photo_checks"):
                                print(f"  db  {table} {row}", flush=True)
                    except Exception as e:  # keep logging through a network hiccup
                        slog.write(f"{now()} poll error {table}: {e}\n")
    except KeyboardInterrupt:
        print("stopped early")
    finally:
        try:  # the board may have been unplugged: still close the logs and switch demo mode back
            ser.write(b"log off\n")
            time.sleep(0.3)
            ser.write(b"state\n")
            time.sleep(0.5)
            tail = ser.read(4096).decode(errors="replace")
        except serial.SerialException:
            tail = "[record_run] the board's port went away"
        for line in tail.splitlines():
            if line.strip() and not line.startswith(("test,", "label,node,")):
                glog.write(f"{now()} {line.rstrip()}\n")
        ser.close()
        if args.demo:
            db.set_demo(False)
            slog.write(f"{now()} settings demo_mode -> false\n")
        ended = dt.datetime.now().isoformat(timespec="seconds")
        for f in (glog, slog):
            f.write(f"# ended {ended}\n")
            f.close()
        if samples:
            samples.close()
        with open(out / "run.md", "r+", encoding="utf-8") as f:
            text = f.read().replace("- Planned length:", f"- Ended: {ended}\n- Planned length:", 1)
            f.seek(0), f.write(text), f.truncate()
        print(f"saved: {out.relative_to(ROOT)}/ (run.md, gateway.log, supabase.log"
              f"{', samples.csv' if samples and sample_dir == out else ''})"
              f"{f'; raw samples in {sample_dir.relative_to(ROOT)}' if samples and sample_dir != out else ''}")


if __name__ == "__main__":
    main()
