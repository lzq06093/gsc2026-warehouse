# P2-2 v20 review guide

The [recall station](../recall_model.md) now handles refused loads. The [safety gate](../safety_gate.md) evaluates a proposed operation on a single pallet. P2 remains in progress. The P1 methods, settings, sample and original reports have not changed.

## Reproduction

Use `python -B tools/transitions.py` and `python -B tools/verify_t1.py` for offline checks. The latter includes the recall and safety checks. The two reference programs regenerate their synthetic fixtures in memory by default. Only an explicit `--write` replaces a fixture. Run `START_HERE("S1")` in a fresh code copy for the MATLAB tests. A local development verdict is distinct from a complete stage.

The separate command `python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip` checks the archived report against the original input and existing evidence. It does not execute an experiment. The input and earlier archives are outside the code ZIP.

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `c7ccbf8998579f1c7` |
| S2 | `c9c8fe0401de9e053` |
| S4 | `c5e9d1b5c89c3b5f4` |
| S5 | `ce242df384a857d65` |
| S6 | `c16c8e1c655ad2e38` |

## State exploration

The action set now includes final refusal of each enabled Load. Reverse reachability starts with every pallet shipped or empty and closed. The Python reference explores all three graphs. MATLAB independently explores boxes 5 and 6.

| Boxes | States | Accepted events | Rejected tasks | Can finish |
|---|---:|---:|---:|---:|
| 5, 6 | 125 | 438 | 2,856 | 125 |
| 1, 2, 3 | 1,272 | 6,255 | 38,951 | 1,272 |
| 1, 5, 6 | 3,334 | 17,921 | 127,381 | 3,334 |

The original five request examples, manual handoff and 40 traces are preserved. Ten additional 21-step traces include a temporary refusal, final refusal and release while another pallet is active. The tests compare the full discrete snapshots and exercise corrupted load histories.

## Static checks

Among the twelve fixed layouts only K passes the gate. G, I, J and K admit static equilibrium. The manual repair example deliberately records a refused PlaceBack, then checks that a subsequent Load detects the unsupported box. After repair the first pallet holds boxes 2, 3 and 4 at 24 kg and 400 mm, with three buffer moves and one refusal.

The Python oracle uses integer millimeter geometry, rational clipping and a phase I simplex feasibility test with exact fractions and Bland pivots. Moment equations use a common origin. MATLAB independently solves for nonnegative forces using moments about each box center. The two implementations compare decisions for each full layout and each single removal including all blockers. Identical remnants count once per removal choice. Empty decks are stable and balanced but cannot be loaded.

The generator uses seed 20270105. Each layout has three through nine boxes with dimensions on a 50 mm grid and integer masses from 1 to 30 kg. The force-only set contains 75 random vertical-drop layouts and 25 randomized counterweighted beams with possible extra boxes. Every accepted prefix in this set admits equilibrium. This deliberate stress sample does not estimate real-world failure rates.

| Construction | Stacks | Gate pass, balanced | Gate pass, unbalanced | Gate refusal, balanced | Gate refusal, unbalanced |
|---|---:|---:|---:|---:|---:|
| Stable prefixes | 40 | 275 | 0 | 0 | 0 |
| Contact alone | 40 | 92 | 0 | 61 | 122 |
| Equilibrium prefixes | 100 | 219 | 0 | 445 | 34 |
| Total | 180 | 586 | 0 | 506 | 156 |

All initially approved stacks stayed approved under removal. Of the 100 force-only stacks, 30 lost equilibrium under at least one removal (34 choices). These included 24 of the counterweighted cases and six of the other cases. MATLAB checks both lift queries for each unobstructed box on the initial layouts. The residual guard stops on any value strictly between 1e-9 and 1e-5. See the test transcript markers `V20_FIXED`, `V20_RANDOM`, `V20_RESIDUAL`, `V20_PACK` and `V20_GRAPH`.

The planned-layout test passes every valid synthetic order in `plans_expected.json` through `rap.packOrder`. Each pallet receives 20 subset draws using the project's MRG32k3a permutation and a random cut. The seed begins at `rap.sampling`'s shuffle seed and advances once per draw. Subsets may repeat on small pallets. Remove all selected boxes and their blockers, then test the remaining deck with both rules.

## Diagnostic order

The P1 checker orders diagnostics by record, boxes, pallets, sequence, rotation, outside, height, weight, overlap, support, balance, order and totals. The gate stops after the first failing phase and preserves all issues for that phase. Input format takes precedence over unknown pallet, unknown box and incompatible state.
