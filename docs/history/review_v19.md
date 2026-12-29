# P2-1 v19 review guide

P2 has started with a discrete state model for one automatic pallet station. Read the [recall model](../recall_model.md) for the event formats, dispatch priorities and safety handoffs. The tests use synthetic orders. There is no collision test, stability assessment after a move, motion plan, replacement search or new pallet assignment.

## Verification

Run `python -B tools/transitions.py` and `python -B tools/verify_t1.py` for offline checks. The recall cases are in `tools/verify_recall.py`. The standalone reference command `python -B tools/reference_recall.py` reproduces the synthetic fixture in memory. The optional `--write` flag regenerates that fixture only. The separate read-only check of the archived P1 S6 evidence is `python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip`. It requires the original input and local archives. No new experiment is performed.

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `c218e50ae254e8422` |
| S2 | `c9c8fe0401de9e053` |
| S4 | `c5e9d1b5c89c3b5f4` |
| S5 | `ce242df384a857d65` |
| S6 | `c16c8e1c655ad2e38` |

## State exploration

The Python model enumerates every request, final refusal of each rejectable offered task and every box or pallet completion for each actor. The state key includes physical and recall states, deck order, pallet states and manual flags, active pallet, buffer order and outstanding request order. A reverse search starts at states where each pallet has shipped or is empty and closed.

| Synthetic boxes | States | Accepted events | Rejected tasks | States with a path to finish |
|---|---:|---:|---:|---:|
| 5, 6 | 62 | 195 | 1,429 | 62 |
| 1, 2, 3 | 482 | 2,195 | 14,817 | 482 |
| 1, 5, 6 | 779 | 3,766 | 29,925 | 779 |

The MATLAB suite independently traverses the first graph. It also checks the five simultaneous request sequences and the full manual handoff. That trace ends with counts 2, 0, 1, 1, 0, 2, 2, 1 in the documented order. Check the transcript lines starting with `V19_` for coverage, graph counts, ERC and rejected damaged ledgers.

## Trace coverage

Each of the 40 random traces has 21 events across two or three pallets. A compact snapshot records the operation, outcome, physical and recall states, pallet modes, active index, deck order, buffer, requests, enabled tasks and counters. The MATLAB test checks every step, including the log and positions. The random stream uses seed 20261226. A separate exact calculation with seed 20261225 compares every independent request subset on 40 stacks of three through seven boxes against the product formula for expected extra moves.

- Box states covered are OnPallet, Buffered, InTransit, Returned, Loaded and Shipped. Received, Stored, Staged and Held are outside this P2 station. Held remains isolated.
- Pallet states covered are Open, Closed, Loaded and Shipped.
- Recall states covered are None, Requested, InProgress, HandedToHuman and Completed.

## Diagnostic order

The unchanged P1 placement checker reports record, boxes, pallets, sequence, rotation, outside, height, weight, overlap, support, balance, order and totals. The P2 ledger audit checks the discrete facts after a successful event. See the [event error order](../recall_model.md#counts-and-failure-order) for rejected inputs.
