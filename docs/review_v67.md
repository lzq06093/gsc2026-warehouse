# MIT and the primary interval | v67

Local branch `p6-license` starts at `2522be8463a2a204009b9d7fcbac0f3b30b99204`. See the [license](../LICENSE), [notices](../THIRD_PARTY_NOTICES.md), [statistical decision](analysis_plan.md#primary-interval) and [implementation choices](decisions.md). The formal sample remains closed. No online action.

For these five historical replays set `WAREHOUSE_ARCHIVE_PREFIX=1` in the command process only. Use it for gate_report and recall_report with --compare, and reference_flow_gate and both reference_gate4 runs with --bundle. Keep it unset for the other commands. This read-only mode requires the original v09 S2 and v29 S7 result and code ZIPs.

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
python -B tools/reference_release.py
python -B tools/release_report.py --compare
python -B tools/reference_stress.py
python -B tools/stress_witness.py --compare out/autopilot/v53-timing.jsonl out/autopilot/v53-witness.jsonl
python -B tools/stress_report.py --compare
python -B tools/reference_capacity.py
python -B tools/capacity_report.py --compare
python -B tools/reference_orbit.py
python -B tools/orbit_report.py --compare
python -B tools/reference_speed.py
python -B tools/reference_properties.py
python -B tools/reference_cart_scan.py
python -B tools/reference_ample.py
python -B tools/ample_report.py --compare out/autopilot/v62-ample-reference
python -B tools/reference_pools.py
python -B tools/pool_report.py --compare out/autopilot/v63-pool-reference
python -B tools/reference_free.py
python -B tools/free_report.py --compare out/autopilot/v64-free-reference
python -B tools/reference_all_rules.py
python -B tools/all_rules_report.py --compare out/autopilot/v65-selection
python -B tools/reference_ready.py
```

## Local check | 2027-01-01 JST

Source `798c5de7b0115a30c35c27692196418a268a69e3`. Timing calibration `824ddfcde533064e4db0a10e26ac7b37a6dec325`. For the closing ID see `out/autopilot/progress.md` or `git log -1 --format=%H p6-license -- docs/review_v67.md`.

- Only the interval field changed in the plan. The undecided fixture preserves the previous bytes. The canonical digest, 16 other stage versions, framework, frozen settings and archived results match v66. Gate 1 keeps its percentile decision. The two license paths require exact bytes. The scan still flags identity fields on eight older commits.
- MATLAB R2025a and Python 3.13 matched 1000 synthetic warehouse pairs, 79074 events, 11309 jobs and 3914 paired times. Seeds 202749500+i and 2027509000+i, i=1..1000. Max error 1.0168e-11. All 3000 control files match v50. Fixed v33 cases 1:5:996 matched 77320 events and 13474 jobs.
- S1 `cde87f16f386c9321` retained all 757 tests. All passed in 774.075 s, 811.433 s total. Clean repeat 819.213 s. Memory and Simulink passed. Both S1 runs returned ERROR, missing normcdf (Statistics and Machine Learning Toolbox). `local_dev_check=true`, `s1_complete=false`. For each S1 run, MATLAB exited 1 and the local launcher exited 0.
- All 82 commands exited zero in 1687.486 s, including 526 tests. Five replays preserved 120 histories and the failed B06. All 60 offline steps passed. The synthetic study matched 72000 intervals. Linux, R2026b, direct download, hosted cache and final evaluation were not run.
- Read back 12 figures and eight tables. Inspected 05 to 07. All 15 CSVs and 59 old assets unchanged. In three-slot E3 versus one-way, only the studentized interval crosses zero. See [pilot details](experiments_flow.md).

## Fault checks

Percentile or studentized as primary gave PrimaryInterval. Altered draws and unknown names gave AnalysisPlan. UndecidedInterval and FinalLocked blocked formal access. Six Python paths refused each invalid case before reading. Swapped endpoints, false emphasis and wrong captions failed display checks. Moved or changed license text was flagged. The checks caught 12 program faults in each language and six more SVG mutations.

## Private evidence

- `dist/p1_code_v67.zip` `339d5ab8419921e23a91fe18bac579d0b9f749966a71865d19e0aa1346a0bb55`
- `dist/T2_v67_S1_local_results.zip` `f7e1624a72d60f450b944f865528ababbe8c8104c49bf4d482241742a2670abd`
- `out/ci-r/20270101-033532-179151-JST/receipt.json` `abd85184ee53bd14da649e265bc951b5cd7ba7ed7716ad9c6609e28fe5f24d64`
- `out/ci-r/20270101-033532-179151-JST/repo/dist/T2_v67_S1_local_results.zip` `ce6bb744d55de4cdbf14803181bb391999e4cd45f52a13ee92f4656102a8141b`

Under `out/autopilot/` see `v67-changed.txt` (67 files), `v67-acceptance.txt` (all output), `v67-negative.json`, `v67-matlab-faults.json` and `v67-summary.json` (paths, checks and hashes). Joint review pending.
