# P1 T8 v18 review guide

This release closes the local P1 implementation work. The previously selected methods, parameters and original three gate files remain fixed. Formal execution in GitHub Actions and the separate literature search remain outstanding.

| Component | Identifier |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `c23371f63a5fbb3a7` |
| S2 | `c9c8fe0401de9e053` |
| S4 | `c5e9d1b5c89c3b5f4` |
| S5 | `ce242df384a857d65` |
| S6 | `c16c8e1c655ad2e38` |

## Changed behavior

The only box transition removed is Loaded to Held. A loaded box ships even when a recall arrives. Held remains an isolated label. The event scheduler, recall workflow and position frames are P2 work. The original shared stage inputs and nine framework sources retain their prior bytes.

The Python preflight checks the rounded mean and sample standard deviation of boxes per order. Test the three malformed JSON cases and the exact validation identifiers in the data suite. For the ranking test, Python sorts 4,352 distinct drops globally with rational arithmetic. MATLAB compares the entire ranking and score components against that reference and against two independently scored halves. The new example crosses the 4,096-row block boundary.

## Reading the evidence

Read the [limitations](../limitations.md) alongside the [original comparison](../../results/p1_gate.md). The [sensitivity intervals](../../results/p1_gate_reference.json) are post hoc. They do not enter the decision. The [data model](../data_model.md#closeout-checks) records the two v18 conventions.

The gate verifier tests changes to provenance, measurements, tied selections, decisions, checksums and missing files. A comparison must leave the input and output directories untouched. Compare mode fully verifies the candidate bundle and checks numerical agreement. Rebuild mode establishes internal consistency only. Earlier releases require their original code ZIPs and unchanged computation inputs.

## Diagnostic order

The placement audit reports record, boxes, pallets, sequence, rotation, outside, height, weight, overlap, support, balance, order and totals. The separate support audit uses exact rational geometry, with the additional grid check described in the data model.
