# Manual verification preparation | v51

Read [the plan](ci_plan.md), [measured inputs](../ci/benchmarks.json), [decisions](decisions.md) and the [work log](genai/log.md). All hosted behavior is unverified. The six templates are inert. Neither registry settings nor prior gate artifacts are changed.

## Reproduction order

1. In a local full-history clone, use the synthetic fixture checks and compare the fixed 200 historical warehouses with indices 1:5:996. Generate 1000 separate synthetic inputs with `python -B tools/reference_weak_spots.py --small out/autopilot/v51-small`. In MATLAB use `addpath('tools','src')` and `compare_ci('out/autopilot/v51-small',1:2:999)` in one session and `compare_ci('out/autopilot/v51-small',2:2:1000)` in another. Compare the resulting two observed.jsonl files with `python -B tools/reference_ci.py --compare out/autopilot/v51-small --logs <odd> <even>`. The synthetic cases use 202749500+i. Each challenge is distributed with 202751000+i. No real experiment is dispatched.
2. At the source commit run `python -B tools/package_t1.py` and `python -B tools/run_local.py --stage S1 --timeout-seconds 3600 --exe <installed-matlab>`. Preserve both files. Keep the known local development result separate from a fully complete environment.
3. With the five original bundles in dist run `python -B tools/rehearse_ci.py --run --exe <installed-matlab> --evidence dist`. Keep the entire private folder under out/ci-r. The checker never launches the other MATLAB jobs. Re-read every archived decision and the smoke PNG. Confirm every required template job and Python check using the commands below. A clean checkout without evidence can run Python and smoke separately, as described in the plan.
4. Compare two actual platform bundles later with `python -B tools/compare_platforms.py <left.zip> <right.zip>`. The same-host and damaged-evidence examples here do not establish OS agreement. No credential or application license is added. All historical report commands are comparisons of recorded data.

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
python -B tools/reference_jitter.py
python -B tools/reference_flow_experiments.py
python -B tools/flow_pilot_report.py --compare out/autopilot/v47-controls
python -B tools/reference_execution.py
python -B tools/warehouse_model_report.py --compare
python -B tools/reference_scenarios.py
python -B tools/reference_weak_spots.py
python -B tools/weak_spot_report.py --compare
python -B tools/reference_statistics.py
python -B tools/reference_figures.py
python -B tools/interval_report.py --compare
python -B tools/figure_report.py --compare
python -B tools/make_tables.py --compare
python -B tools/reference_ci.py
python -B tools/ci_workflows.py --compare
python -B tools/ci_inputs.py --compare
python -B tools/compare_platforms.py --compare
python -B tools/rehearse_ci.py --compare
python -B tools/scan_release.py --compare
```
