# E6 review guide | v49

Read [the experiment](weak_spots.md), [frozen hypotheses](genai/weak_spots.md), [decisions](decisions.md), [limitations](limitations.md) and [JST work log](genai/log.md). The first intervention is the AI proposal commit a13c5c545c6084b2269e8964c558fa5408aeea11. Inspect that commit before the S18 source commit. All discovery inputs are synthetic. Neither gate is relaunched.

## Reproduction order

1. Keep the dated originals. Run the v33 history subset first. Build controls in a new folder with `python -B tools/reference_weak_spots.py --small out/autopilot/v49-small`. In MATLAB use `addpath('tools','src')` from the root, then use separate sessions for `compare_weak('out/autopilot/v49-small',1:2:999)` and `compare_weak('out/autopilot/v49-small',2:2:1000)`. Pass both observed.jsonl paths after `python -B tools/reference_weak_spots.py --compare out/autopilot/v49-small --logs`. Indices 1 through 1000 use the independent seeds 202749500+i. No discovery input is sampled.
2. Build the source ZIP. Run S1 with a 3600 s outside limit. At the source commit use `python -B tools/run_local.py --stage S18 --timeout-seconds 32400 --exe <installed-matlab>`. It runs the interleaved roster from its packaged files. No tuning, gate or final orders enter S18. Use `python -B tools/reference_weak_spots.py --export out/autopilot/v49-controls` for 180 corresponding independent receipts. Inspect the original with `python -B tools/weak_spot_report.py --inspect out/autopilot/v49-controls`.
3. Preserve the original code, S1 and S18 archives under dist/v49-first before the verification pass. Use the v44 deletion procedure and check the hypotheses as documented. The second pass must preserve all inputs, rejections, deadlines and scoring. Its independent destination is out/autopilot/v49-after. The final report writer has exclusive-create semantics. Use `python -B tools/weak_spot_report.py --write` once on the validated evidence. For read-only verification use the commands below.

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
```
