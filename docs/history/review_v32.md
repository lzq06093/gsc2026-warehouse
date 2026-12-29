# Rack island review

This release adds an optional [island flow](../rack_islands.md) in S1 only. The row layout retains the earlier controls. The island view and arm geometry checks are reserved for v33. Gate 3 follows completion of the new layout.

## Fixed controls

Compare the two island fixtures against the Python computation and the MATLAB run. Require 25 complete histories, 3065 events and 517 robot jobs. Compare event IDs, jobs, complete paths, plans, requests, extraction calls, problem boxes and reports. Check all 36 restricted directed edges and the coordinate controls. The suite includes live-state snapshots, a physical planner call on synthetic stock, a quiet single-box order, immediate manual rejection, twenty seeded schedules and diagnostic assertions for damaged histories.

Use `python -B tools/reference_islands.py --input A.json --output B.json` with scheduled orders, stops, recalls, labels, original pallet plans and arm answers. No arguments checks the two stored records byte for byte. Only --write regenerates them.

## Separate MATLAB comparison

After committing the code, pass each external synthetic JSON path to the standalone tool in a separate MATLAB session. Run no more than two MATLAB sessions at once. Keep both input files outside the repository.

```matlab
addpath('tools')
[folder,summary] = compare_islands(file);
```

Each invocation creates a new folder under out with cases.jsonl and summary.json. Check every case name and status. Require 504 and 522 matching warehouses, 163993 and 169576 events, 28223 and 29024 jobs, zero exceptions, zero mismatches and no island or traffic audit issues. Run S1 next from the exact code commit. Distinguish the local development check from stage completion. A missing statistics toolbox may leave the stage at ERROR even with all tests passing. The time limits are 600 seconds for S1 and 500 seconds for verify_t1.py.

## Read-only checks

The report commands read previous evidence. Do not recalculate any later stage. Preserve the framework and all computation versions other than S1.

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
```

See the [work log](../genai/log.md) for the local run records. Formal validation remains pending.
