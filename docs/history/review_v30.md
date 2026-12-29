# Review of scan-before-pack operation

The [two-arm simulation](../two_arms.md) adds a single S1 suite. It uses synthetic schedules throughout. The original 373 MATLAB tests and 176 Python checks remain in place. The package timestamp is fixed for reproducibility.

## Controls

Compare 27 warehouses with 1,638 events and 266 jobs in two_arm_expected.json and two_arm_more.json. Check seven split controls, five additional single-arm warehouses with 1,140 events and 303 jobs, and both settings of the disabled switch for the 21 previous cases. The real planner example uses synthetic boxes with one scan recall, one extraction and one unreadable label. Twenty seeded schedules include robot stops and exceptions. Inspect the independent replay and traffic audits and the damaged evidence controls.

The Python reference reconstructs schedules from input, original plans and supplied arm answers. Use `python -B tools/reference_two_arms.py --input A.json --output B.json` with the same case format. Supply name, robots, slotCount, stops, recalls, labels, orders, pallets and arm. Replies match the exact time, pallet ID and ordered wanted list. An absent answer stops execution. With no arguments the reference compares all three files byte for byte. Only explicit --write regenerates them.

## Local development

Run S1 only from a clean code commit using `tools/run_local.py --stage S1` and the installed MATLAB executable. Retain the archive. Check the test transcript, development verdict and stage status separately. A missing statistics toolbox can leave the environment probe at ERROR even when every test passes. The time budgets are 600 seconds for S1 and 500 seconds for verify_t1.py. Record the measured durations and checksums in the work log. Formal validation remains pending.

## Read-only checks

The three report comparisons use retained archives. The first two may read original input files for provenance. Do not rerun those stages. The [framework and version checks](../computation_versions.md) must leave all stages beyond S1 unchanged.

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
```
