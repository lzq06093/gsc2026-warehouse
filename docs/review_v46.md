# P5 pallet experiments review | v46 pilot

See the [pallet protocol](experiments_cell.md), [decision record](decisions.md) and [work log](genai/log.md). Keep the independent controls outside the source package. Use distinct fresh folders for regeneration. The earlier gate comparisons are read-only. The tests and all three new stages use no final orders.

```text
py -3.13 -B tools/reference_pallet.py --export out/autopilot/v46-ind
py -3.13 -B tools/reference_repair.py --export out/autopilot/v46-repairs-pilot
py -3.13 -B tools/reference_pallet.py --batch out/autopilot/v46-batch.jsonl
py -3.13 -B tools/reference_repair.py --batch out/autopilot/v46-repair-small.jsonl
addpath('tools')
compare_pallet_pilots('out/autopilot/v46-batch.jsonl','pallet',1:1000)
compare_pallet_pilots('out/autopilot/v46-repair-small.jsonl','repair',1:1000)
```

Use the full paths returned by the two comparisons with audit_pilots.synthetic. The helper checks that every case appears exactly once. Each synthetic sample profile uses 257 replicates. The tuning pilot uses the full 100000 draws per pallet.

For local execution, archive the clean source with `python -B tools/package_t1.py` at the code commit. Run `python -B tools/run_local.py --stage S1 --timeout-seconds 3600` first. For the explicit tuning pilots choose S11, S12 or S13 with a timeout long enough for the full batch. Each order has one checkpoint. To continue an interrupted original work copy, enter its p1 folder in MATLAB and call START_HERE with the same explicit stage. The launcher continues session-budget breaks automatically. Keep the pre-evidence archive and local results. Use the exclusive writer on a fresh destination only, then compare the saved files below. No final configuration file belongs in a pilot run.

## Acceptance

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
python -B tools/reference_cart.py
python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
python -B tools/reference_changes.py
python -B tools/reference_faults.py
python -B tools/reference_battery.py
python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
python -B tools/reference_supply.py
python -B tools/reference_supply_small.py
python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
python -B tools/reference_stall.py
python -B tools/stall_report.py --compare out/autopilot/v44-set2 out/autopilot/v44-directed2 out/autopilot/v44-selected2.jsonl out/autopilot/v44-observed.jsonl
python -B tools/reference_gate4.py
python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
python -B tools/reference_pallet.py
python -B tools/reference_repair.py
python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
```
