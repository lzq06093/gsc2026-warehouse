# Python comparison and workflow reporting | v68

Local `p6-linux` starts at `7b03d0c0e7735fa3681f1bea78559f18702a4bea`. Commit `38ebe590bf5de5f7b0a498375e65b3624440ebbe` adds only six exact copies. [GitHub run records](ci_plan.md#github-verification-on-2027-01-01) describe the earlier public MATLAB success and six Python failures. See [decisions](decisions.md). No final orders were accessed.

Set `WAREHOUSE_ARCHIVE_PREFIX=1` only for gate_report and recall_report with --compare, reference_flow_gate and both reference_gate4 commands with --bundle. These five historical checks require the v09 S2 and v29 S7 result and code ZIPs. Leave the setting unset otherwise.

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

## Windows results | 2027-01-01 JST

Source `ba86fb9249afbfe8418f9f9358b7f2593c743083`, measured budget `96e157c855720c5433240ffc7795c1656ea562c4`. Resolve the closing commit with `git log -1 --format=%H p6-linux -- docs/review_v68.md` or see `out/autopilot/progress.md`.

All six regenerated Windows files matched v67 byte for byte (3453 floats, Python 3.13.15). Counts include all 17 new-pallet cases. The individual L comparison is a subset.

| File or control | Floats | Max abs | Same bytes |
|---|---:|---:|---|
| audit_expected.json | 39 | 0 | yes |
| cell_expected.json | 2040 | 0 | yes |
| rebuild_free.json | 160 | 0 | yes |
| repair_pilots.json | 138 | 0 | yes |
| run_expected.json | 431 | 0 | yes |
| new_pallet_expected.json | 645 | 0 | yes |
| S7 L | 72 | 0 | yes |

- All 82 commands exited zero in 1771.155 s. All 526 prior Python tests and nine new ones passed. The clean local clone passed 60 steps including all 55 references. Five historical checks matched 120 retained histories.
- Windows MATLAB R2025a S1 `cde87f16f386c9321` kept all 757 tests. All passed twice. Overall 882.898 and 862.760 s. Tests 844.019 and 822.630 s. Memory and Simulink passed. Both S1 stages returned ERROR because normcdf is missing. `local_dev_check=true`, `s1_complete=false`. Both MATLAB exits were 1 and both local launcher exits were 0.
- MATLAB and Python matched 1000 synthetic pairs, 79074 events and 11309 jobs. All 6000 simulated clocks agreed. Seeds 202749500+i, 202751000+i, 2027660000+i for i=1..1000. The 200 fixed v33 cases 1:5:996 matched 77320 events and 13474 jobs.
- L accepted nextafter and a simulated 4.55e-13 mm shift. A 1e-6 shift failed on magnitude, +1 on value, swapped or missing keys on structure, 3.0 for 3 on type, NaN and infinity on finiteness. No relative allowance. Caught 21 code faults and eight template changes.
- All 57 steps ran despite three simulated failures. Only unverified.zip remained, listing each failed command. Missing, extra and one-byte workflow changes blocked rehearsal. The other five workflow bodies match v67. The island check passed on its own without an existing out directory. Linux, hosted v68, download, cache and final evaluation were not run.

## Private evidence

- `dist/p1_code_v68.zip` `f549a3f0856d08ab4dd83657d29b16a4ddf675e5a751f41e630a47a40f75d23f`
- `dist/T2_v68_S1_local_results.zip` `091d8c9a9736e388e8993fad063daa3cc3b1ac6dc6b3ccd4c4abcaa0562e08b0`
- `out/ci-r/20270101-143415-520539-JST/repo/dist/T2_v68_S1_local_results.zip` `8671b7970f773a0e738c363456a0ed2f65d5b6bef765a0aeb675ad32054fcd7f`

Under `out/autopilot/` see `v68-changed.txt` (69 paths), `v68-acceptance.txt` (outputs) and `v68-summary.json` (checks, hashes and failures).

Summary SHA-256 `fe0d34bfe4d0196c315d7c7c5c195e6eba6ad4fb4e01ef913ed413a7be3d65c9`. Independent review pending.
