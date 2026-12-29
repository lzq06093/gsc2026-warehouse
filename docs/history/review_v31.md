# Review of the warehouse overview

The v31 [view](../warehouse_view.md) samples the event history. Gate 3 belongs to v32 after layout review. No real warehouse orders are used in the new tests.

## Regression and controls

The additional control s700122 ends with R3 recovering at second 1976 after departure at second 1800. MATLAB versions of this project from v28 through v30 could stop on an empty event queue during route invalidation. In v31 the type comparison uses string({W.events.type}) to preserve the correct type with zero rows. No traffic policy changes.

The two-arm suite checks 34 warehouses with 3504 events and 695 jobs. It verifies the exact messages for nine damaged histories. The scene suite checks 574 snapshots from eight warehouses, per-event conservation, sparse sampling, status and count read-back, constant artist count, a translated map, invalid input and PNG dimensions.

## External comparison

After the code commit and before S1, run the separate comparison on the supplied synthetic corpus. Keep the source outside the repository. Its SHA-256 is `017aae8bb23415fff5738c1388c598f51a06b1d5e3d15fc7e9c2e612d53bf901`.

```matlab
addpath('tools')
[folder,summary] = compare_two_arms(file);
```

The optional second argument selects disjoint increasing indices. Use at most two MATLAB instances. Each run writes cases.jsonl and summary.json to a new folder under out. Compare every history using the same reader, supplied plans, original arm answers and checks as twoArmTest. Replay the two-arm evidence independently and verify the ten inventory counts at every distinct event second. Require 1200 matches, 245931 events, 56745 transport jobs, 29 final recoveries, zero errors, zero mismatches and no audit issues.

## Local checks

Run S1 alone in a fresh copy. Check the local development verdict and the stage status separately. Missing Statistics and Machine Learning Toolbox can leave S1 at ERROR despite passing all tests. Run film_warehouse after the tests. Inspect the still and decoded video at model seconds 0, 600, 1200 and 1800. The limits are 600 seconds for S1 and 500 seconds for verify_t1.py.

The three comparisons below read retained evidence. There is no new computational stage. Keep prior results, settings and test names.

```text
python -B tools/transitions.py
python -B tools/verify_t1.py
python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
python -B tools/recall_report.py --compare dist/T2_v29_S7_local_results.zip
python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
python -B tools/reference_warehouse.py
python -B tools/reference_traffic.py
python -B tools/reference_recall_flow.py
python -B tools/reference_two_arms.py
python -B tools/reference_scene.py
```

Run `python -B tools/reference_scene.py --input A.json --output B.json` to reconstruct additional cases with a times row per full recorded history. Each output case has name and scenes. With no arguments the tool compares the two stored projections. Only --write regenerates them.

## Local evidence on 2026-12-26 (JST)

Two disjoint MATLAB R2025a runs covered indices 1 through 600 and 601 through 1200 from 14:36:03.849 to 14:40:34.215. All 1200 case names were distinct and matched the supplied records. The comparison covered 245931 events and 56745 transport jobs, including 29 runs ending in robot recovery. All 223426 distinct event-time snapshots conserved inventory. There were zero errors, mismatches or replay issues. The two segments took 269.094 and 270.350 seconds. Their elapsed span was 270.366 seconds.

S1 took 310.694 seconds with 394 passing tests, including all 386 previous tests. Local development checks passed. The unavailable statistics toolbox left the stage at ERROR. The film contained 1801 decoded frames at 1920 by 1080 and 30 fps. Inspection of the still and decoded seconds 0, 600, 1200, 1338 and 1800 found no missing content, clipped text or text overlap. See the [work log](../genai/log.md) for archive checksums.

## Final verification after the Python output correction

The first command-line comparison reproduced every value but serialized the new supplemental case and report keys in the earlier release's order. The updated Python reference preserves the supplied field order and still checks all bytes. Its regression check now covers that serialization. No fixture, MATLAB file, rule or computation version changed.

Use the last run for review. The full external comparison from 14:59:42.468 to 15:04:21.629 JST on 2026-12-26 matched all 1200 records, including 29 final recovery cases. Both segments reproduced the first run's per-case counts and verdicts. Elapsed time was 279.161 seconds, with 245931 events, 56745 jobs, 223426 conserved inventories and zero errors, mismatches or audit issues. S1 passed all 394 tests in a 305.511-second local run. The statistics probe still left S1 incomplete. The second film read-back confirmed all 1801 frames. The two video media payloads match. The still and the five decoded images match except for timestamps.

Keep the initial release and evidence. The final code archive is `dist/p1_code_v31_83ec6f9.zip`. Its matching local evidence is `dist/T2_v31_S1_local_results_2.zip`.
