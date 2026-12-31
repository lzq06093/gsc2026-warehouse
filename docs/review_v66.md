# Offline verification preparation | v66

Local branch `v0-ready` starts at `e858e91565caeb8cc4a5bc9f20d01746d95027d8`. The owner reported v64 and v65 accepted. The [workflow plan](ci_plan.md) records inputs, time limits, comparison units, the S14 to S18 impact assessment and hand checks. The [decision log](decisions.md) lists implementation choices. Only S1 changes its computation. There is no new evaluation entry. Linux, R2026b, downloads, actions/cache and hosted execution are **not run**.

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

## Windows results and limits

Source `79a20b9e0a4807a63e07378b8141e9804295e9a5` implements the six repairs. It changes the templates, benchmark and projection metadata, CI helpers, timing tests, package registration, API pages and review guidance. The framework remains `fb74aeca1d133477c`. S2 and every later calculation, config, prior fixtures and results match the base. The only local launcher edit registers the additional test suite.

- Ten solver snapshots passed the tree-type, manifest and content checks. The two v46 entries now use tree b6ef5339f2bf145da6d505b9ba0b6aa8200d319a. MATLAB checked 90 non-S1 job rosters in the selected trees, 2576 positions with 1706 fresh jobs, eight joins and three terminal verdicts. A roster check does not execute a stage.
- MATLAB and Python agreed on 1000 paired synthetic warehouses, using 202749500+i for cases and 202751000+i for partition counts. The baseline and challenge runs covered 79074 events and 11309 jobs. The 39396 challenge events formed 8716 worker lists. All 6000 clock trials with seed 2027660000+i matched, including 4487 permitted and 1513 refused. Fixed v33 indices 1:5:996 retained 200 histories, 77320 events and 13474 jobs.
- The v35 replay generated only f02, f05 and f17 in 658.422 s. Projections matched all three original digests and byte lengths in the plan. All seven current E7 graphs matched v48. Read-back covered 1580 earlier S14-S16 histories. The S18 replay used the v65 calculation retained in v66. Ten challenge histories changed against v49, each first differing at Scan. Keep both S18 groups. No new gate verdict or physical claim follows.
- Tuning pilots only. At 614.396 s the Windows S12 copy matched 7200 choices across the four tables. The v65 comparison excluded 600 measured durations. All six Windows S13 partitions checked both rebuild options. The join reused 50 checkpoints with zero new attempts. All 297 available requests matched. Full comparisons with v64 free and v62 ample had zero maximum absolute difference. The slowest worker took 1429.413 s. A cold minute and the sixfold factor give 148.94 min, below 220 min. No final cohort was opened.
- S1 `c7cc8dbd8e6333a0d` on R2025a retained 745 tests and added 12. All 757 passed in 848.426 s, 888.918 s overall. Memory and Simulink passed. Local development check true. Stage ERROR because normcdf is unavailable. The local launcher keeps its 1200 s session, 120 s reserve and 3600 s stage. Both runs lack the Statistics and Machine Learning Toolbox. In the simulated 1x, 2x and 6x trials, each trial completed all seven probes within one session. At 6x the test cost was 4602 s. Linux eligibility remains unverified.
- Calibration `89de08e21ab66d98acead73b746d031edf2800de` binds the measured S1 timing and estimate. The two code packages differ only in calibration files. All MATLAB computation digests agree. The offline `rehearse_ci.py` run at that commit passed 60 local steps, 523 Python tests and all 757 MATLAB tests in a separate copy. Its S1 took 809.938 s overall with status ERROR. Five historical outcome replays retained the original decisions, including failed B06. The estimate for 93 planned uploads is 172668458 bytes per set. No storage was reserved.
- All 82 acceptance commands exited zero in 1685.628 s. The 523 Python tests took 623.11 s with startup. Five restricted archive comparisons retained two reports and 120 histories. The transcript contains each output, duration and exit code.

## Negative checks

All 55 damaged examples, 19 Python changes and eight isolated MATLAB changes were detected. Each altered function was tested between successful controls. The private summary lists the cases and diagnostics. One mutation harness initially expected a list comparison. Widening the cache path was rejected earlier by the workflow comparison. The harness now checks that precise reason.

| Section | Representative fault and rejection |
|---|---|
| 1 | Replaced both tree IDs with the old commit. The object type check rejected each before manifest access. |
| 2 | Reinstated the short budget, allowed export at 7200, omitted a probe or accepted reuse. The 6x run, deadline, roster and fresh-session checks detected them. |
| 3 | Flipped bytes at the same length or truncated synthetic input. Digest or length failed. A corrupt hit triggered no fetch. |
| 4 | Changed the second event and completion time in each projection. The checker identified the field and first differing byte. Altering the third record admitted no earlier input. |
| 5 | Replaced each of seven action commits with a floating tag or another hash. Both forms failed the revision check. |
| 6 | Changed E2 winners, E4 move counts, stop stage, reason and motion cost. Discrete or tolerance checks failed. Missing or reversed ample rows blocked assembly. |

## Private evidence

The closing commit updates this review, the AI log and handoff. Find its ID in `out/autopilot/progress.md` or with `git log -1 --format=%H v0-ready -- docs/review_v66.md`. The 72 paths, transcripts and local SHA-256 records remain available to the owner.

- `dist/p1_code_v66.zip` `5c1877efaeec69ff788c8f304984841f9fb4514b1486ef78305c0fb1234b0914`
- `dist/T2_v66_S1_local_results.zip` `137b609f748086e6bd040bd358e1b148eefc51fdb73708279264a04e1d3e0d4c`
- `out/ci-r/20270101-015716-113393-JST/repo/dist/p1_code_v66.zip` `cfcebdeee51609f3558189e51cc40b91c677b2072e8e4671e94da38b3d0c372b`
- `out/ci-r/20270101-015716-113393-JST/repo/dist/T2_v66_S1_local_results.zip` `7fa566443260f76e827b42f4e4f5317d4e8d728b74ee61b6ac758da69cf778a3`
- `out/ci-r/20270101-015716-113393-JST/receipt.json` `fce865e0b5c0740b20ae33efbc8c4b82fdf1d623f57bf29c59f70b0c3a1a0dbc`
- `out/v66-testpilot1-20270101-000650-195229-JST/p1/results_v66_S12_PCWIN64_20270101_001659_189_JST.zip` `5ba60ac018aae3d763e582d101e317f09d49077b0187aa6a4c82a921b8ac2f36`
- `out/autopilot/v66-windows/join/p1/results_v66_S13_PCWIN64_20270101_012940_853_JST.zip` `448df8c2fe95e704f5b1d0ea65a47b293a4f9728c7310d49337f9867dfd811f5`
- `out/autopilot/v66-e6/p1/results_v65_S18_PCWIN64_20261231_235746_396_JST.zip` `7c4c80a8629453640bc9d6a5e0da24d9bad3a675a66bfd185fd66365041adeac`
- `out/autopilot/v66-acceptance.txt` `e475d9343be333022b87a67afeee8f4ac3c06f95c8cfe826c49ff9d45cb3287f`
- `out/autopilot/v66-changed.txt` `6aa5e63fa24b298371b25b745829561ef0c2477dc8b80031f537db979ffde0d4`
- `out/autopilot/v66-summary.json` `aad77a3a6c5316eb3dd1aa7609d452f8476b6cbd8cffce8b7aaffbc8862ebf8c`
