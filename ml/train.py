"""Train the node's presence model and write it as C for the FireBeetle.

    python ml/train.py              train on ml/data/*.csv, write firmware/node/presence_model.h and ml/report.md
    python ml/train.py --dry-run    train and report, but don't overwrite the model header

What it does:
1. Cuts every recording into 5 s windows (50 samples, a new window every 1 s), labels person = 1, empty/nearby = 0.
2. Computes the same 39 features as firmware/node/presence_ai.h (change one, change the other).
3. Holds out whole recordings for testing (about a third per label), so the test never contains seconds the model
   trained on. With fewer than 2 recordings of a label it falls back to the last 30 % of each recording, and says so.
4. Trains a tiny neural network (39 -> 8 ReLU -> 1 sigmoid) with numpy and compares it on the same test windows with
   the gateway's if-else baseline (classifyBaseline in firmware/gateway/desk.cpp, constants from config.h).
5. Writes the weights to firmware/node/presence_model.h and the numbers to ml/report.md.

Needs numpy only. Same input -> same model: the random seed is fixed.
"""

import argparse
import datetime as dt
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "ml" / "data"
HEADER = ROOT / "firmware" / "node" / "presence_model.h"
REPORT = ROOT / "ml" / "report.md"

GATES = 9
WINDOW = 50       # PM_WINDOW in presence_ai.h
STRIDE = 10       # one window per second
HIDDEN = 8
PERSON = {"person": 1, "empty": 0, "nearby": 0}

# the gateway's if-else baseline (firmware/gateway/config.h). The gateway compares the seat distance with each desk's
# own `cal` value, so the empty-chair distance here is the D01 tower's (`cal 1` on 5 Dec 2026: 1396 mm), not
# config.h's 700 mm default: with 700 mm the baseline is judged unfairly (guide 11.5). Change it with --tof-empty.
NEAR_GATES, STILL_ON, MOVE_ON, TOF_DROP = 2, 25, 30, 150
TOF_EMPTY = 1396
NODE_AI_PERSON_PCT, GD_AI_NONE = 50, 255  # gateway config.h / protocol.h: the node's score that counts as "seated"
# Missing ToF readings (0 mm) must not decide the answer. In the first recordings the ToF almost never missed, so
# feature 36 (share of valid readings) had sigma 0.0068 and 30 % missing became -44 sigma: on 7 Dec 04:15 that alone
# turned an empty desk IN_USE for 3 h in an overnight run (its logs were later deleted). So each training window also gets
# TOF_DROP_COPIES copies with a random 5-100 % of its ToF readings set to 0, same label, and no feature's sigma may be
# below SIGMA_FLOOR. Test windows are never changed.
TOF_DROP_COPIES, SIGMA_FLOOR = 2, 0.02
# Long test recordings (record.py --eval) go in <data>/eval/: scored, never trained on.


def load(path):
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    cols = lines[0].split(",")
    rows = [l.split(",") for l in lines[1:] if l.count(",") >= len(cols) - 2]
    move = np.array([[int(r[cols.index(f"move{g}")]) for g in range(GATES)] for r in rows], dtype=np.float64)
    still = np.array([[int(r[cols.index(f"still{g}")]) for g in range(GATES)] for r in rows], dtype=np.float64)
    tof = np.array([int(r[cols.index("tof_mm")]) for r in rows], dtype=np.float64)
    return move, still, tof


def features(move, still, tof):
    """39 features of one window; must match pmFeatures() in presence_ai.h."""
    f = np.concatenate([move.mean(0) / 100, move.std(0) / 100, still.mean(0) / 100, still.std(0) / 100])
    v = np.sort(tof[tof > 0])
    if len(v):
        m = v / 1000.0
        extra = [len(v) / len(tof), v[len(v) // 2] / 1000.0, m.std()]
    else:
        extra = [0.0, 0.0, 0.0]
    return np.concatenate([f, extra])


def baseline(move, still, tof):
    still_mean = still[:, :NEAR_GATES].mean()
    move_mean = move[:, :NEAR_GATES].mean()
    radar_on = still_mean >= STILL_ON or move_mean >= MOVE_ON
    v = np.sort(tof[tof > 0])
    tof_usable = len(v) >= len(tof) // 2
    tof_on = tof_usable and v[len(v) // 2] + TOF_DROP < TOF_EMPTY
    return int(radar_on and (tof_on or not tof_usable))


def windows(move, still, tof, start, stop):
    for s in range(start, stop - WINDOW + 1, STRIDE):
        e = s + WINDOW
        yield features(move[s:e], still[s:e], tof[s:e]), baseline(move[s:e], still[s:e], tof[s:e])


def drop_tof(tof, share, rng):
    """A copy of a window's ToF readings with about `share` of them set to 0 (no valid reading)."""
    t = tof.copy()
    t[rng.random(len(t)) < share] = 0
    return t


def windows_tof_dropped(move, still, tof, start, stop, rng):
    for s in range(start, stop - WINDOW + 1, STRIDE):
        e = s + WINDOW
        for _ in range(TOF_DROP_COPIES):
            t = drop_tof(tof[s:e], rng.uniform(0.05, 1.0), rng)
            yield features(move[s:e], still[s:e], t), baseline(move[s:e], still[s:e], t)


def evaluate(path, params, mu, sigma):
    """Score one long test recording, window by window, three ways on the same 5 s windows: the trained model
    replayed here, the node's own score as it was logged live (the 'ai' column), and the if-else baseline."""
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    cols = lines[0].split(",")
    rows = [r for r in (l.split(",") for l in lines[1:]) if len(r) == len(cols)]
    move = np.array([[int(r[cols.index(f"move{g}")]) for g in range(GATES)] for r in rows], dtype=np.float64)
    still = np.array([[int(r[cols.index(f"still{g}")]) for g in range(GATES)] for r in rows], dtype=np.float64)
    tof = np.array([int(r[cols.index("tof_mm")]) for r in rows], dtype=np.float64)
    ai = np.array([int(r[cols.index("ai")]) for r in rows]) if "ai" in cols else None
    y = PERSON[path.name.split("_")[0]]
    X, base, live, live_t, t = [], [], [], [], []
    for s in range(0, len(tof) - WINDOW + 1, STRIDE):
        e = s + WINDOW
        X.append(features(move[s:e], still[s:e], tof[s:e]))
        base.append(baseline(move[s:e], still[s:e], tof[s:e]))
        t.append(e / 10)  # seconds from the start of the recording (10 samples a second)
        if ai is not None and ai[e - 1] != GD_AI_NONE:
            live.append(int(ai[e - 1] >= NODE_AI_PERSON_PCT))
            live_t.append(e / 10)
    if not X:
        return None
    model = (predict(params, (np.array(X) - mu) / sigma) >= 0.5).astype(int)
    base, live = np.array(base), np.array(live)

    def acc(p):
        return f"{(p == y).mean():.1%}" if len(p) else "not logged"

    def first_wrong(p, times):
        wrong = np.nonzero(p != y)[0]
        return f"{times[wrong[0]]:.0f} s" if len(wrong) else "never"

    return dict(name=path.name, label=path.name.split("_")[0], n=len(X), model=acc(model),
                model_first=first_wrong(model, t), live=acc(live),
                live_first=first_wrong(live, live_t) if len(live) else "–",
                base=acc(base), base_first=first_wrong(base, t))


def build(files):
    by_label = {}
    for f in files:
        by_label.setdefault(f.name.split("_")[0], []).append(f)
    split_by_file = all(len(v) >= 2 for k, v in by_label.items() if k in PERSON)
    train, test, notes = [], [], []
    rng = np.random.default_rng(11)  # fixed: same data -> same model
    for label, fs in sorted(by_label.items()):
        if label not in PERSON:
            notes.append(f"skipped {len(fs)} file(s) with unknown label '{label}'")
            continue
        fs = sorted(fs)
        test_files = set(fs[2::3]) if split_by_file and len(fs) >= 3 else ({fs[-1]} if split_by_file else set())
        for f in fs:
            move, still, tof = load(f)
            n = len(tof)
            if n < WINDOW:
                notes.append(f"{f.name}: only {n} samples, skipped")
                continue
            y = PERSON[label]
            if split_by_file:
                dest = test if f in test_files else train
                dest += [(x, b, y, f.name) for x, b in windows(move, still, tof, 0, n)]
                if f not in test_files:
                    train += [(x, b, y, f.name) for x, b in windows_tof_dropped(move, still, tof, 0, n, rng)]
            else:
                cut = int(n * 0.7)
                train += [(x, b, y, f.name) for x, b in windows(move, still, tof, 0, cut)]
                train += [(x, b, y, f.name) for x, b in windows_tof_dropped(move, still, tof, 0, cut, rng)]
                test += [(x, b, y, f.name) for x, b in windows(move, still, tof, cut, n)]
    if not split_by_file:
        notes.append("fewer than 2 recordings of some label: tested on the last 30 % of each recording, NOT on unseen "
                     "recordings, so the accuracy below is optimistic. Record more before quoting it.")
    return train, test, notes, split_by_file


def train_mlp(X, y, seed=7, epochs=600, lr=0.01, l2=1e-3):
    rng = np.random.default_rng(seed)
    n, d = X.shape
    W1 = rng.normal(0, np.sqrt(2 / d), (HIDDEN, d))
    b1 = np.zeros(HIDDEN)
    W2 = rng.normal(0, np.sqrt(1 / HIDDEN), HIDDEN)
    b2 = 0.0
    pos = y.mean()
    w = np.where(y == 1, 0.5 / max(pos, 1e-6), 0.5 / max(1 - pos, 1e-6))  # balance the classes
    params = [W1, b1, W2, np.array(b2)]
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]
    for t in range(1, epochs + 1):
        W1, b1, W2, b2 = params
        a = X @ W1.T + b1
        h = np.maximum(a, 0)
        p = 1 / (1 + np.exp(-(h @ W2 + b2)))
        g_out = w * (p - y) / n                       # d(weighted BCE)/d(logit)
        gW2 = h.T @ g_out + l2 * W2
        gb2 = np.array(g_out.sum())
        g_h = np.outer(g_out, W2) * (a > 0)
        gW1 = g_h.T @ X + l2 * W1
        gb1 = g_h.sum(0)
        for i, g in enumerate([gW1, gb1, gW2, gb2]):  # Adam
            m[i] = 0.9 * m[i] + 0.1 * g
            v[i] = 0.999 * v[i] + 0.001 * g * g
            params[i] = params[i] - lr * (m[i] / (1 - 0.9 ** t)) / (np.sqrt(v[i] / (1 - 0.999 ** t)) + 1e-8)
    return params


def predict(params, X):
    W1, b1, W2, b2 = params
    h = np.maximum(X @ W1.T + b1, 0)
    return 1 / (1 + np.exp(-(h @ W2 + b2)))


def scores(y, yhat):
    tp = int(((yhat == 1) & (y == 1)).sum()); tn = int(((yhat == 0) & (y == 0)).sum())
    fp = int(((yhat == 1) & (y == 0)).sum()); fn = int(((yhat == 0) & (y == 1)).sum())
    acc = (tp + tn) / max(len(y), 1)
    prec = tp / max(tp + fp, 1)
    rec = tp / max(tp + fn, 1)
    return dict(acc=acc, prec=prec, rec=rec, tp=tp, tn=tn, fp=fp, fn=fn)


def c_float(x):
    s = f"{float(x):.9g}"  # 9 significant digits round-trip a float32 exactly
    if "." not in s and "e" not in s and "n" not in s:
        s += ".0"  # "1f" is not a C literal, "1.0f" is
    return s + "f"


def c_array(a):
    return ", ".join(c_float(x) for x in np.ravel(a))


def write_header(params, mu, sigma, summary, path=HEADER):
    W1, b1, W2, b2 = [np.asarray(p, dtype=np.float32) for p in params]
    rows = ",\n  ".join("{" + c_array(r) + "}" for r in W1)
    path.write_text(
        "// Written by ml/train.py — do not edit by hand. Retrain: python ml/train.py\n"
        + "".join(f"// {line}\n" for line in summary)
        + "#pragma once\n\n"
        + f"#define PM_MODEL_FEATURES {len(mu)}\n#define PM_HIDDEN {HIDDEN}\n\n"
        + f"static const float pm_mu[PM_MODEL_FEATURES] = {{{c_array(mu)}}};\n"
        + f"static const float pm_sigma[PM_MODEL_FEATURES] = {{{c_array(sigma)}}};\n"
        + f"static const float pm_w1[PM_HIDDEN][PM_MODEL_FEATURES] = {{\n  {rows}}};\n"
        + f"static const float pm_b1[PM_HIDDEN] = {{{c_array(b1)}}};\n"
        + f"static const float pm_w2[PM_HIDDEN] = {{{c_array(W2)}}};\n"
        + f"static const float pm_b2 = {c_float(b2)};\n",
        encoding="utf-8",
    )


def main():
    global TOF_EMPTY
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="don't overwrite firmware/node/presence_model.h")
    ap.add_argument("--data", type=Path, default=DATA, help="folder of recordings (default ml/data)")
    ap.add_argument("--out", type=Path, help="write the model header here instead (for tests)")
    ap.add_argument("--report", type=Path, default=REPORT, help="write the report here (default ml/report.md)")
    ap.add_argument("--tof-empty", type=int, default=TOF_EMPTY,
                    help=f"empty-chair distance in mm for the baseline: the desk's `cal` value (default {TOF_EMPTY})")
    args = ap.parse_args()
    TOF_EMPTY = args.tof_empty

    files = sorted(args.data.glob("*.csv"))
    if not files:
        sys.exit(f"No recordings in {args.data}. Record some first: python ml/record.py person sitting")
    train, test, notes, by_file = build(files)
    labels = {f.name.split("_")[0] for f in files}
    if not ({"person"} <= labels and labels & {"empty", "nearby"}):
        sys.exit("Need recordings of 'person' and of 'empty' (or 'nearby') to train.")

    Xtr = np.array([r[0] for r in train]); ytr = np.array([r[2] for r in train])
    Xte = np.array([r[0] for r in test]); yte = np.array([r[2] for r in test]); bte = np.array([r[1] for r in test])
    mu = Xtr.mean(0)
    sigma = Xtr.std(0)
    sigma[sigma < 1e-3] = 1.0  # a feature that never changes in training must not blow up
    sigma = np.maximum(sigma, SIGMA_FLOOR)  # nor one that almost never changes (see TOF_DROP_COPIES)
    params = train_mlp((Xtr - mu) / sigma, ytr.astype(float))
    m = scores(yte, (predict(params, (Xte - mu) / sigma) >= 0.5).astype(int))
    b = scores(yte, bte)
    mtr = scores(ytr, (predict(params, (Xtr - mu) / sigma) >= 0.5).astype(int))

    today = dt.date.today().isoformat()
    summary = [
        f"trained {today} on {len(files)} recordings: {len(train)} training windows, {len(test)} test windows "
        f"({'held out by recording' if by_file else 'last 30 % of each recording'})",
        f"test accuracy: model {m['acc']:.1%} vs if-else baseline {b['acc']:.1%}",
        f"model precision {m['prec']:.1%}, recall {m['rec']:.1%} (person = positive)",
    ]
    for line in summary:
        print(line)
    for n_ in notes:
        print("note:", n_)

    report = [
        "# Presence model report", "",
        f"Written by `ml/train.py` on {today}. Retrain after recording more data: `python ml/train.py`.", "",
        "| | Model (node, 39 → 8 → 1) | If-else baseline (gateway) |", "|---|---|---|",
        f"| Accuracy | {m['acc']:.1%} | {b['acc']:.1%} |",
        f"| Precision (person) | {m['prec']:.1%} | {b['prec']:.1%} |",
        f"| Recall (person) | {m['rec']:.1%} | {b['rec']:.1%} |",
        f"| Confusion (TP / FP / FN / TN) | {m['tp']} / {m['fp']} / {m['fn']} / {m['tn']} | {b['tp']} / {b['fp']} / {b['fn']} / {b['tn']} |",
        "", f"Training accuracy (same windows it learned from, for spotting over-fitting): {mtr['acc']:.1%}", "",
        f"Test set: {len(test)} windows of 5 s, {'whole recordings the model never saw' if by_file else 'the last 30 % of each recording (optimistic)'}.",
        "", f"Baseline scored with an empty-chair distance of {TOF_EMPTY} mm (the desk's `cal` value; `--tof-empty`).",
        "", "## Recordings", "", "| File | Label | Samples | Used for |", "|---|---|---|---|",
    ]
    test_names = {r[3] for r in test}
    train_names = {r[3] for r in train}
    for f in files:
        use = "test" if f.name in test_names and f.name not in train_names else ("train" if f.name not in test_names else "train + test (time split)")
        report.append(f"| {f.name} | {f.name.split('_')[0]} | {len(load(f)[2])} | {use} |")
    evals = [r for r in (evaluate(f, params, mu, sigma) for f in sorted((args.data / "eval").glob("*.csv"))
                         if f.name.split("_")[0] in PERSON) if r]
    if evals:
        report += [
            "", "## Long tests (ml/data/eval/, never trained on)", "",
            "Each 5 s window scored three ways on the same data: the model replayed here, the node's own score as it "
            "was logged live, and the if-else baseline. First wrong = seconds from the start to the first wrong window.",
            "", "| File | Label | Windows | Model (replayed) | Node AI (live) | Baseline | First wrong: model / node / baseline |",
            "|---|---|---|---|---|---|---|",
        ]
        for r in evals:
            report.append(f"| {r['name']} | {r['label']} | {r['n']} | {r['model']} | {r['live']} | {r['base']} | "
                          f"{r['model_first']} / {r['live_first']} / {r['base_first']} |")
            print(f"eval {r['name']}: model {r['model']}, node AI {r['live']}, baseline {r['base']} "
                  f"(baseline first wrong at {r['base_first']})")
    if notes:
        report += ["", "## Notes", ""] + [f"- {n_}" for n_ in notes]
    args.report.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"report: {args.report}")
    if not args.dry_run:
        out = args.out or HEADER
        write_header(params, mu, sigma, summary, out)
        print(f"model:  {out} (flash the node to use it)")


if __name__ == "__main__":
    main()
