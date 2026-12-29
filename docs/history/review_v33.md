# Rack arm review, v33

The [local side-grip calculation](../rack_arm.md) and [island handling changes](../rack_islands.md) belong to S1 only. The rows layout retains its previous controls. The island view is scheduled for v34. Gate 3 follows later.

## Synthetic controls

Check all 299 station records within 0.00001 and all 20 island histories against the two supplied files, including 2712 events, 452 jobs, paths, plans, requests, extraction replies, problems and reports. The Python island reference reads scheduled inputs and arm answers. Without arguments it compares both files byte for byte. The rack reference recomputes the ten groups numerically. Keep the supplied controls intact for review.

The MATLAB rack suite exercises forward recovery on 800 targets, 5000 intermediate motion checks, both endpoint heights, mirrored coordinates, admission margins and malformed inputs. Narrowing the opening, raising belt boxes, skipping the diagonal and requiring 60 mm must each fail. The island suite retains the seven damaged histories by applying equivalent changes to the new boundary case. The eighth test completes two rack actions 18 seconds apart and must report handler interval.

## Separate checks after the code commit

Use no more than two simultaneous MATLAB sessions. Run the full height sweep and both external synthetic corpora before S1. Keep the two random input files outside this project. Use a fresh output folder per call.

```matlab
addpath('tools')
[folder,report] = check_rack();
[folder,summary] = compare_islands(file);
```

Require 1704 paths and three changes without failures. Verify slot, lane and change clearances, the 1.8 acceleration cap and the 42 second budget. For each external file reconcile cases.jsonl with summary.json including names and counts. Require 512 and 528 matching cases, 189211 and 202542 events, 33184 and 35463 jobs and zero errors, mismatches, traffic or island issues.

Next run S1 from the code commit. The 25 suites have 417 tests including all 406 prior test names. The time limits are 600 seconds for S1 and 500 seconds for verify_t1.py. A missing statistics toolbox can leave stage status ERROR despite a successful local development check. Keep formal validation separate.

## Read-only acceptance

Do not rerun later stages. Only the report commands may read external original inputs to verify existing evidence.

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
python -B tools/reference_islands.py
python -B tools/reference_rack.py
```

See the [work log](../genai/log.md) for execution records and [limits](../limitations.md) for the boundaries of these results.
