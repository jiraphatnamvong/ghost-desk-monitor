# 2026-11-18_run1

- Setup: bench, old breadboard layout; node on its 5 V adapter (cold start), gateway on USB; demo mode on
- Length: about 3 min (recorded before `record_run.py` existed: `gateway.log` holds the raw samples inline)

## What was done

Sat about 30 s, left (out of the radar's view) for about 100 s, came back at about 130 s.

## Result

**FAIL.** The radar stayed in basic mode after the cold start on the adapter: `move0 = 100`, every other gate 0, the same
whether someone sat there or not. D01 stayed IN_USE the whole run and Supabase got no new rows. Fixed in
`fix(node): keep the radar in engineering mode` (the node now re-enables engineering mode every 3 s).
