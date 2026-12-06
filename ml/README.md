# The node's presence AI

Each desk node runs its own small neural network (E7, on-device AI): every second it looks at the last 5 s of radar and
distance readings and says how sure it is that someone is sitting at the desk (0–100 %). The score travels to the gateway
in every batch (`ai_score`, protocol v3); the gateway uses it instead of the if-else baseline when `USE_NODE_AI` is 1 in
`firmware/gateway/config.h`, and still asks Claude about a photo before it releases a desk. **It is 1 since 5 Dec 2026:** the model was
retrained on two rounds recorded on the D01 tower (14 recordings, person A, one day) and passed a live test on a new session, 39/39.

**Fair numbers (team decision 6 Dec):** the earlier "model 100 % vs baseline 56.2 %" (and the 19 Nov "93.7 % vs 72.6 %") are withdrawn.
`train.py` scored the baseline with an empty-chair distance of 700 mm, but the tower's real `cal` value is 1396 mm. With 1396 mm
(`--tof-empty`, now the default) the baseline also scores 100 % on the held-out 2-minute recordings (434 windows), like the model. The
model is better when someone sits still for a long time: the baseline reads only radar gates 0–1, which the LD2410 reports as 0 when
still, so it loses a still person after about 50 s, while the node AI held a still person at 100 % for 60 s. A 5-minute sit-still
evaluation recording in `data/eval/` measured both on the same data on 6 Dec: node AI 100 % vs baseline 52 % (the
baseline was first wrong at 59 s); on a 2-minute empty chair, node AI 98.3 % (wrong only in the first 5 s) vs baseline
100 % (`report.md`, Long tests).

```
radar (9 gates move + still) + ToF ── 50 samples (5 s) ── 39 features ── 39 → 8 → 1 network ── 0–100 % ── gateway
```

| File | What it does |
|---|---|
| [`record.py`](record.py) | records labelled data through the gateway's `log` command into `data/` |
| [`train.py`](train.py) | trains the network, tests it on whole recordings it never saw, compares it with the if-else baseline, writes [`../firmware/node/presence_model.h`](../firmware/node/presence_model.h) and [`report.md`](report.md) |
| [`../firmware/node/presence_ai.h`](../firmware/node/presence_ai.h) | the same features and the network in C, run on the node |

Needs Python 3.10+ with `numpy` and `pyserial` (`python -m pip install numpy pyserial`).

## Record, train, flash

The node must sit where it will be used (its real mount: build guide part 10). Data from another position describes
another desk. The first recordings, made on the bench on 18 Nov, are kept in `data/bench/` and are not used for
training (`train.py` reads only the `.csv` files directly in `data/`). The other sub-folders are not trained on either:
`data/desk-19nov/` (the 19 Nov desk recordings, made before the node moved; history only), `data/before-tower/` (a recording from
20 Nov, before the tower was built) and `data/eval/` (new: long evaluation recordings, such as the 5-minute sit-still one, used
only to measure the model and the baseline, never to train). Power only one node while recording, and keep the gateway on USB.

```bash
python ml/record.py person sitting           # 2 min of someone seated
python ml/record.py person typing
python ml/record.py person leaning
python ml/record.py empty chair              # 2 min of an empty chair
python ml/record.py empty bag                # a bag on the chair still counts as empty
python ml/record.py nearby walking           # someone walking past, nobody seated
python ml/train.py                           # writes firmware/node/presence_model.h and ml/report.md
python firmware/flash.py node                # (or --ota) the node now runs the new model
# then set USE_NODE_AI 1 in firmware/gateway/config.h and:
python firmware/flash.py gateway             # the gateway now uses the node's score
```

Record each situation at least **3 times, on different days, with different people** (`--who B`); so far it is 2 rounds, person A, one day (5 Dec). `train.py` holds out
about a third of the recordings of each label for testing, so the test accuracy is on recordings the model never saw.
The bar for E7: at least 80 % and clearly above the if-else baseline (see `report.md`).

## Checking it

- Node Serial Monitor, `status`: `presence AI: 87% sure someone is seated`.
- Gateway Serial Monitor, `state`: `score=0.87 (node AI)`; `(baseline)` means the node sent no score, or `USE_NODE_AI` is 0 (it is 1 since 5 Dec).
- Supabase `desk_events.presence` holds the score at every state change.
- The C and Python features are checked against each other: the scores agree exactly on recorded data.
