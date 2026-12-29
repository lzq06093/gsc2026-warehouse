# P2-5 v24 review guide

Read [the fixed selection and audit protocol](../recall_gate.md) before inspecting any outcomes. B0 is the first option in both selections. The three tiers, seeds and gate window are unchanged. The user required all seven lower cases to close automatically before the first S7 results were available. The correction is recorded at 2026-12-25 19:26 JST.

**Gate 2 is not qualified.** Case 4 ended in an `arrange` handoff, leaving six lower completions out of seven. The handoff in case 2 concerned a middle request and does not affect the fourth condition. The first three conditions hold.

## Reproduction

~~~text
python -B tools/transitions.py
python -B tools/verify_t1.py
python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
python -B tools/recall_report.py --compare dist/T2_v24_S7_local_results.zip
~~~

The comparisons use existing archives. The S7 comparison also reconstructs the requested layouts and motions from gate inputs. The public summaries use only ranks and within-order indices. Keep both raw data and detailed evidence outside version control.

| Component | Computation version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `c071632f2e806e895` |
| S2 | `c9c8fe0401de9e053` |
| S4 | `c5e9d1b5c89c3b5f4` |
| S5 | `ce242df384a857d65` |
| S6 | `c16c8e1c655ad2e38` |
| S7 | `cffc612c2fd94fc63` |

The first S7 evidence is retained as `dist/T2_v24_S7_local_results_first_6of7.zip`. Its verdict used the previous threshold. For the two-run comparison, match all twenty scenario records and layouts, then every action, box number, source, destination, rotation, route, yaw, leg and joint row exactly. Compare final joints, outcomes and all replay measurements separately. Elapsed times and run metadata may differ.

## Review points

- Check that the two earlier motion fixtures are unchanged and the 20 mm boundary example follows route [0 1] at flange heights [700 500].
- Inspect the five V24_AUDIT lines. A, D, E, G and I require 467, 4267, 4667, 3240 and 666 poses. Adding the obstacle in A must yield one collision, -28.250073 mm external clearance and 150 mm joint overlap.
- The old 298 MATLAB cases and 130 offline checks remain. The S1 register includes recallGateTest. DependencyChecks is housed in verify_dependencies.py with its original methods. Local development success and full S1 environment status remain separate.
- Check runtime against 270 seconds for S1, 300 seconds for verify_t1, 60 minutes for S7 and 10 minutes for the read-only recall comparison.
- The standalone film uses synthetic D only. Run `addpath('tools')` and `film_recall()` in MATLAB to create a fresh directory under out with the MP4 and four snapshots. Its illustrative frame timing is independent of the experiment.
