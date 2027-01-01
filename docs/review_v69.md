# Same-run Gate 2 verification | v69

Local `p6-gate2` starts at `c3ae7db8bd8e21f9fc87a54650f212ac415084e3`. [Hosted history](ci_plan.md#github-verification-on-2027-01-01) retains the initial Python failure and the failed Gate 2 run `53130139903`. [Verification steps](ci_plan.md#gate-2-evidence-and-failure-handling) cover S7 validation, S8 reconstruction, independent UR20 and diagnostic archives. No access to final orders. Linux and GitHub v69 not run.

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
python -B tools/replay_cell_ci.py --compare
```

## Windows results | 2027-01-01 JST

Source `c0eadf13ee5177efdf80e20272c403b848945a88`, measured S1 budget `93ad63e852d262649de77b0b7412b50339bb451f`. See `git log -1 --format=%H p6-gate2 -- docs/review_v69.md` and `out/autopilot/progress.md` for the closing commit.

- 83 commands exited zero in 1822.319 s. The offline clone passed 60 steps. Both suites kept all 535 Python tests and passed 11 more. Five protected checks matched 120 archived histories. Six workflow pairs matched byte for byte. All 17 stage digests, fixtures, settings and past results stayed fixed.
- R2025a S1 `cde87f16f386c9321` passed all 757 prior tests twice. Total times 933.378 and 960.162 s, tests 891.062 and 920.724 s. Memory and Simulink passed. Both stages returned ERROR because normcdf was unavailable. Both MATLAB exits were 1, launcher exits 0, `local_dev_check=true` and `s1_complete=false`.
- MATLAB and Python agreed on 1000 pairs (79074 events, 11309 jobs) and 6000 simulated clocks. Seeds 202749500+i, 202751000+i, 2027660000+i for i=1..1000. All 200 v33 cases 1:5:996 matched (77320 events, 13474 jobs).
- The new offline check passed 5 controls, 20 routes and 1231 segments in a clean release copy. The existing local path matched v68. Hosted verification cannot fall back to dist. With no archives, 11 synthetic checks passed. No new S7 or S8 MATLAB run.
- Missing or extra files failed inventory. Wrong run, commit, receipt, version, verdict, checksum and route changes failed before MATLAB. Later replacement failed the archive hash. A damaged last route failed at segment 1. Dropping the download or coupling UR20 caused workflow drift. Readers refused unverified evidence. Sanitized reasons reached the log and failure.json. Valid failed exports stayed byte-identical. Corrupt exports and exports exceeding 64 MiB left only the failure record and checksums.

## Private evidence

- `dist/p1_code_v69.zip` `ae4e633e654ffff54ea7aa76caa46b74aa2ea4f9863a7e0a2721eb685a6e9cb0`
- `out/ci-r/20270101-215425-243661-JST/repo/dist/p1_code_v69.zip` `839552f835b127dbbb4356c1b6ea10fb69ae0d0639f8c184475c77a5d10776a8`
- `dist/T2_v69_S1_local_results.zip` `e5d151e6c70c4cf9d5074cd877edafa81d92ba0738292b9b8cc97b0f0b813576`
- `out/ci-r/20270101-215425-243661-JST/repo/dist/T2_v69_S1_local_results.zip` `be3ceeb68b2a8f2ee295a243a9dfc0cd8551d43db86e525e5cb05209201fe6c2`

Under `out/autopilot/` see `v69-changed.txt` (51 files), `v69-acceptance.txt` (outputs), `v69-negative.json` (39 refusals) and `v69-summary.json` (receipts and decisions) with SHA-256 `68407dcd881a2fd6676577950d5f10023b9f86a8d2301e44ac91988ec85ea5da`. See [decisions](decisions.md). Independent review pending.
