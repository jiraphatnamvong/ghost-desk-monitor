# Presence model report

Written by `ml/train.py` on 2026-12-06. Retrain after recording more data: `python ml/train.py`.

| | Model (node, 39 → 8 → 1) | If-else baseline (gateway) |
|---|---|---|
| Accuracy | 100.0% | 100.0% |
| Precision (person) | 100.0% | 100.0% |
| Recall (person) | 100.0% | 100.0% |
| Confusion (TP / FP / FN / TN) | 202 / 0 / 0 / 232 | 202 / 0 / 0 / 232 |

Training accuracy (same windows it learned from, for spotting over-fitting): 100.0%

Test set: 434 windows of 5 s, whole recordings the model never saw.

Baseline scored with an empty-chair distance of 1396 mm (the desk's `cal` value; `--tof-empty`).

## Recordings

| File | Label | Samples | Used for |
|---|---|---|---|
| empty_bag_A_2026-12-05_1.csv | empty | 1201 | train |
| empty_bag_A_2026-12-05_2.csv | empty | 895 | train |
| empty_chair_A_2026-12-05_1.csv | empty | 1200 | test |
| empty_chair_A_2026-12-05_2.csv | empty | 908 | train |
| nearby_nextdesk_A_2026-12-05_1.csv | nearby | 1200 | train |
| nearby_nextdesk_A_2026-12-05_2.csv | nearby | 900 | train |
| nearby_walking_A_2026-12-05_1.csv | nearby | 1200 | test |
| nearby_walking_A_2026-12-05_2.csv | nearby | 900 | train |
| person_leaning_A_2026-12-05_1.csv | person | 1200 | train |
| person_leaning_A_2026-12-05_2.csv | person | 900 | train |
| person_sitting_A_2026-12-05_1.csv | person | 1200 | test |
| person_sitting_A_2026-12-05_2.csv | person | 900 | train |
| person_typing_A_2026-12-05_1.csv | person | 1200 | train |
| person_typing_A_2026-12-05_2.csv | person | 900 | test |

## Long tests (ml/data/eval/, never trained on)

Each 5 s window scored three ways on the same data: the model replayed here, the node's own score as it was logged live, and the if-else baseline. First wrong = seconds from the start to the first wrong window.

| File | Label | Windows | Model (replayed) | Node AI (live) | Baseline | First wrong: model / node / baseline |
|---|---|---|---|---|---|---|
| empty_chair_A_2026-12-06_1.csv | empty | 115 | 98.3% | 98.3% | 100.0% | 5 s / 5 s / never |
| person_still_A_2026-12-06_1.csv | person | 296 | 100.0% | 100.0% | 52.0% | never / never / 59 s |
