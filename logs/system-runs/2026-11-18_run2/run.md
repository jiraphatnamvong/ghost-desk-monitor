# 2026-11-18_run2

- Setup: bench, old breadboard layout; node on its adapter (cold start) with the radar fix, gateway on USB; demo mode on
- Length: about 3 min (raw samples inline in `gateway.log`)

## What was done

The same walk-out as run 1: sat about 35 s, left, came back at about 145 s.

## Result

**PASS.** All 9 radar gates live. Away → photo (49.6 KB) → Claude `empty`, HTTP 200 in 4.5 s → `IN_USE -> FREE (empty)`
14 s after leaving; back → `FREE -> IN_USE (seated)`. 241 batches, 0 lost, 0 duplicates, 0 reboots.

Finding for calibration: `still0` and `still1` (0–1.5 m) read 0 the whole run, sitting or not, so the near-gate rule
only sees movement there. Check the still energy once the node is mounted.
