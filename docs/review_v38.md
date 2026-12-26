# v38 island service priority review

See the [service protocol](priority.md) and [decisions](decisions.md). This release adds no new stage. Preserve the historical gate archives and results. Use S1 for local development only. Compare historical gate-three schedules as ordinary warehouse runs with the optional features off.

## Reproduction

Generate a fresh input with `python -B tools/reference_priority.py --batch INPUT`. In MATLAB add tools to the path, then call `compare_priority(INPUT,1:500)` and `compare_priority(INPUT,501:1000)`. Compare both observed files using `python -B tools/reference_priority.py --compare INPUT FIRST SECOND`. The only negative ordinary condition expected is check five on index 1 or 2 with an injected label failure. These are synthetic stress cases.

For the paired tuning pilot generate a fresh controls directory with `python -B tools/priority_report.py --prepare REFS`. Run `check_priority(REFS,false)` and `check_priority(REFS,true)`. Compare with `python -B tools/priority_report.py --compare REFS OFF ON`. The report writer refuses to overwrite existing results. Keep the 50-order prefix and use only the stored prior archives for the earlier report checks.

## Acceptance commands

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
python -B tools/make_film_case.py
python -B tools/reference_rack_film.py
python -B tools/reference_flow_gate.py
python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
python -B tools/reference_heavy.py
python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
python -B tools/reference_oversize.py
python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
python -B tools/reference_priority.py
python -B tools/priority_report.py --compare out/autopilot/v38-ref out/autopilot/v38-off out/autopilot/v38-on
```
