"""Compute the report's metrics from a system-run folder written by tools/record_run.py.

    python tools/run_metrics.py logs/system-runs/2026-12-07_block-a             all nodes seen in the logs
    python tools/run_metrics.py logs/system-runs/2026-12-07_block-a --nodes 1   only D01 (D02 was off)

Reads only the run folder (gateway.log and supabase.log), so the numbers can be checked again later without the
network. Prints the results as Markdown and writes them to <run>/results.md (overwritten on every run).

What it measures, and how:
  Gateway uptime   room_env should arrive every 60 s. Every gap longer than 90 s counts as down time (gap - 60 s).
                   Gateway restarts are the BOOT rows in desk_events.
  Node link        link_stats rows (one per node every 10 min): batches received, lost (gaps in the sequence
                   number), duplicates and node reboots. Packet delivery rate = rx / (rx + lost).
  Desk uptime      share of link_stats windows in which the node was not OFFLINE.
  Uplink delay     each "[desk] Dxx A -> B (reason)" line in gateway.log against the time the logger first saw the
                   matching desk_events row in Supabase (both on the laptop's clock, so no clock offset). The logger
                   polls Supabase every 2 s, so each value is an upper bound: the real delay is up to 2 s less.
                   (created_at is not used here: the gateway stamps it itself when it queues the row.)
  Photo checks     photo_checks rows: answers, HTTP codes and the time the cloud took (ms).
  Room sensors     room_env ranges; SCD41 single shots that gave no reading (the gateway keeps the last value).
"""

import argparse
import datetime as dt
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

TZ = dt.timezone(dt.timedelta(hours=7))  # the laptop's clock in gateway.log / supabase.log is UTC+7
LINE = re.compile(r"^(\d\d):(\d\d):(\d\d)\.(\d{3}) (.*)$")
DESK = re.compile(r"\[desk\] D(\d+) (\S+) -> (\S+) \(([^)]*)\)")


def stamps(path: Path, start: dt.datetime):
    """Yield (local datetime, text) for each timestamped line, rolling the date over at midnight."""
    day, last = start.date(), None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LINE.match(raw)
        if not m:
            continue
        t = dt.time(int(m[1]), int(m[2]), int(m[3]), int(m[4]) * 1000)
        if last is not None and t < last:
            day += dt.timedelta(days=1)
        last = t
        yield dt.datetime.combine(day, t, TZ), m[5]


def created(row) -> dt.datetime:
    return dt.datetime.fromisoformat(row["created_at"]).astimezone(TZ)


def spread(xs, fmt="{:.0f}"):
    if not xs:
        return "—"
    f = lambda v: fmt.format(v)
    return f"{f(statistics.mean(xs))} (min {f(min(xs))}, max {f(max(xs))}, n = {len(xs)})"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path, help="the run folder, e.g. logs/system-runs/2026-12-07_block-a")
    ap.add_argument("--nodes", type=int, nargs="*", help="node ids to report (default: every node in link_stats)")
    a = ap.parse_args()

    gw, sb = a.run / "gateway.log", a.run / "supabase.log"
    head = gw.read_text(encoding="utf-8").splitlines()[0]
    m = re.search(r"started (\S+), ([\d.]+) min", head)
    if not m:
        sys.exit(f"no '# ... started <time>, <n> min' header in {gw}")
    start = dt.datetime.fromisoformat(m[1]).replace(tzinfo=TZ)
    planned = float(m[2])

    rows = defaultdict(list)
    for seen, text in stamps(sb, start):
        table, _, js = text.partition(" ")
        try:
            row = json.loads(js)
        except json.JSONDecodeError:
            continue
        row["_seen"] = seen  # when the logger saw the row (laptop clock)
        rows[table].append(row)
    gwlines = list(stamps(gw, start))

    room = sorted(rows["room_env"], key=created)
    if len(room) < 2:
        sys.exit("fewer than 2 room_env rows: nothing to measure yet")
    t0, t1 = created(room[0]), created(room[-1])
    span = (t1 - t0).total_seconds()

    # gateway uptime from the room_env heartbeat
    gaps = []
    for p, q in zip(room, room[1:]):
        g = (created(q) - created(p)).total_seconds()
        if g > 90:
            gaps.append((created(p), g))
    down = sum(g - 60 for _, g in gaps)
    boots = [r for r in rows["desk_events"] if r.get("state") == "BOOT"]

    # node link
    links = defaultdict(list)
    for r in rows["link_stats"]:
        links[r["node_id"]].append(r)
    nodes = a.nodes if a.nodes else sorted(links)

    # uplink latency: gateway.log state change -> desk_events created_at
    events = [r for r in rows["desk_events"] if r.get("state") != "BOOT"]
    lat, used = [], set()
    for when, text in gwlines:
        d = DESK.search(text)
        if not d:
            continue
        node, prev, state, reason = int(d[1]), d[2], d[3], d[4]
        best = None
        for i, r in enumerate(events):
            if i in used or r["node_id"] != node or r["state"] != state or (r.get("reason") or "") != reason:
                continue
            delta = (r["_seen"] - when).total_seconds()
            if -2 <= delta <= 30 and (best is None or abs(delta) < abs(best[1])):
                best = (i, delta)
        if best:
            used.add(best[0])
            lat.append(best[1] * 1000)

    photos = rows["photo_checks"]
    scd_fail = sum(1 for _, t in gwlines if "SCD41 single shot gave no reading" in t)

    out = [f"# Results: {a.run.name}", ""]
    out += [f"Computed by `tools/run_metrics.py` from `gateway.log` and `supabase.log` "
            f"on {dt.datetime.now(TZ):%Y-%m-%d %H:%M} (UTC+7).", ""]
    out += ["| Item | Value |", "|---|---|",
            f"| Run start (script) | {start:%Y-%m-%d %H:%M:%S} |",
            f"| First / last room_env row | {t0:%Y-%m-%d %H:%M:%S} / {t1:%Y-%m-%d %H:%M:%S} |",
            f"| Covered | {span / 3600:.2f} h of {planned / 60:.0f} h planned |", ""]

    out += ["## Gateway", "",
            "| Metric | Value | Method |", "|---|---|---|",
            f"| Uptime | **{100 * (1 - down / span):.2f}%** | room_env heartbeat: {len(room)} rows; "
            f"{len(gaps)} gaps over 90 s, {down:.0f} s down |",
            f"| Restarts | {len(boots)} | BOOT rows in desk_events |",
            f"| SCD41 shots with no reading | {scd_fail} | gateway.log; the last good CO2 value is kept |", ""]
    if gaps:
        out += ["Gaps over 90 s: " + ", ".join(f"{w:%H:%M} ({g:.0f} s)" for w, g in gaps), ""]

    out += ["## Node link (ESP-NOW, node to gateway)", "",
            "| Node | Windows (10 min) | Received | Lost | Duplicates | Node reboots | Packet delivery | Online windows |",
            "|---|---|---|---|---|---|---|---|"]
    for n in nodes:
        L = links.get(n, [])
        rx, lost = sum(r["rx"] for r in L), sum(r["lost"] for r in L)
        dup, reb = sum(r.get("dup", 0) for r in L), sum(r.get("reboots", 0) for r in L)
        on = sum(1 for r in L if not r.get("offline"))
        pdr = f"**{100 * rx / (rx + lost):.3f}%**" if rx + lost else "—"
        upt = f"{on}/{len(L)} ({100 * on / len(L):.1f}%)" if L else "—"
        out.append(f"| D{n:02d} | {len(L)} | {rx} | {lost} | {dup} | {reb} | {pdr} | {upt} |")
    out += ["", "Packet delivery = received / (received + lost). A node sends one batch a second, "
            "so a full 10-minute window holds 600.", ""]

    out += ["## Desk events", ""]
    ev = Counter((f"D{r['node_id']:02d}", r["state"], r.get("reason") or "") for r in events
                 if not a.nodes or r["node_id"] in a.nodes)
    if ev:
        out += ["| Desk | State | Reason | Count |", "|---|---|---|---|"]
        out += [f"| {d} | {s} | {why} | {c} |" for (d, s, why), c in sorted(ev.items())]
    else:
        out.append("No desk state changes in this run.")
    out += ["", f"Gateway state change to row visible in Supabase (ms, upper bound, logger polls every 2 s): "
            f"{spread(lat)}", ""]

    out += ["## Photo checks (cloud AI)", ""]
    if photos:
        ok = [p for p in photos if p.get("http_code") == 200]
        out += [f"- Checks: {len(photos)}; answered (HTTP 200): {len(ok)}",
                "- Answers: " + ", ".join(f"{k} {v}" for k, v in Counter(p["answer"] for p in photos).most_common()),
                f"- Time the cloud took (ms): {spread([p['ms'] for p in ok if p.get('ms') is not None])}",
                "- Accuracy: fill `truth` in Supabase for each check, then compare with `answer`."]
    else:
        out.append("No photo checks in this run.")
    out.append("")

    out += ["## Room sensors", "", "| Reading | Mean | Min | Max |", "|---|---|---|---|"]
    for k, unit in [("co2_ppm", "ppm"), ("temp_c", "°C"), ("rh", "%"), ("lux", "lx"), ("sound_level", "")]:
        xs = [r[k] for r in room if r.get(k) is not None]
        if xs:
            out.append(f"| {k} | {statistics.mean(xs):.1f} {unit} | {min(xs)} | {max(xs)} |")
    out.append("")

    text = "\n".join(out)
    (a.run / "results.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
