# Paired statistics and chart review | v50

Read [the analysis notes](analysis_plan.md), [prespecified comparisons](../config/analysis_plan.json), [decisions](decisions.md), [coverage](../results/p5_interval_study.md) and the [JST work log](genai/log.md). Pilot displays use the released anonymized measurements. There is no new stage. The interval setting remains undecided. Retain both attempts of Gates 2 and 4.

## Reproduction

1. Start from the source commit after the earlier analysis-plan commit. Do not regenerate any experiment or gate data. For the fixed v33 subset compare indices 1 through 996 with stride 5 on the concatenated files. For additional synthetic trials use `python -B tools/reference_statistics.py --small out/autopilot/v50-small` with a new destination. The control uses seed 202749500+i, i from 1 through 1000, and paired seed 2027509000+i. Run `addpath('tools','src')` in MATLAB. Call `compare_statistics('out/autopilot/v50-small',1:2:999)` and `compare_statistics('out/autopilot/v50-small',2:2:1000)` in separate sessions. Pass both paired.jsonl files to `python -B tools/reference_statistics.py --compare out/autopilot/v50-small --logs <odd> <even>`. Compare both original histories plus the seconds from each synthetic arrival to the last event naming that carton. This comparison is an auxiliary numerical test.
2. In a fresh output tree create out/autopilot/v50-controls and out/autopilot/v50-matlab. Run `python -B tools/reference_statistics.py --study out/autopilot/v50-controls/coverage.csv`. In MATLAB use `addpath('tools'); folder = compare_statistics();` and copy coverage.csv from that folder into the empty v50-matlab folder. Use `python -B tools/interval_report.py --write` only for initial creation. Use the comparison below when a report exists. Both generators work on artificial numbers only.
3. Run `addpath('tools'); folder = make_figures();` for the complete gallery. Read back every PNG. Check headings, signs, markers, limits, captions, eligible denominators, warnings, small labels and the gate chronology. Run `python -B tools/make_tables.py` with the first complete figure set present. The figure audit independently constructs the numbers, examines CSVs, parses SVG text and geometry, decodes PNGs and compares README assertions with recorded evidence.
4. Build a clean code ZIP and use `python -B tools/run_local.py --stage S1 --timeout-seconds 3600 --exe <installed-matlab>`. Preserve the original code and result archives before changing the log. The following acceptance commands depend on earlier local evidence. Read-only comparisons are distinct from fresh evaluations.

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
```
