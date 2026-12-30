# Paired warehouse input changes | v60

The [study design](warehouse_properties.md) gives all five questions, hand calculations, seeds, comparison conventions and local commands. The [hand cases](../tests/fixtures/properties.json) and [fixed Python totals](../tests/fixtures/property_totals.json) are synthetic. No warehouse behavior is changed. The extra MATLAB function compares completed records.

## Independent evidence

- Use 1000 distinct original inputs, 200 for each property, in ascending index order. Produce the paired inputs and reference histories with the existing independent Python simulator. MATLAB verifies the draws, constructs its own transformed inputs and checks both histories against the expected events, jobs, tracks, placements, labels, requests and reports. Run the traffic and island audits for both sides. Also observe reservations in the spare-slot variants. Check the full v33 regression separately.
- Replay the actual MATLAB event, job and vehicle records with no simulation. Compare the digest and facts on each line. Rerun the comparison with fresh Python reference simulations. A change in the schedule, identifiers, custody or supplied pair must be visible.
- Score literal translation and the absolute-calendar prediction separately. Include every leading truck cycle and all initial idle samples. Preserve the literal failures. The active-slot counterexample is a precondition check separate from the random panel.
- The ten focused Python checks and twelve additional MATLAB methods cover input changes, count and identity changes, timing and record corruption, a used address and scanner and due-date boundaries. No result in this study uses a final order, decision gate or tuning calculation.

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
```

## Execution evidence (JST, UTC+9)

Source commit `c59d1c1eead96fceec58fad536eefc34b8fa037d`. Resolve the final evidence commit with `git log -1 --format=%H p6-properties -- docs/review_v60.md`. The full final hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. All 661 S1 tests passed in 772.8725966 s. The full S1 run took 809.371 s. Computation `c098112ea3e645c30`. The local development check passed. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left S1 at ERROR with s1_complete false. MATLAB exited 1 and the launcher exited 0. Formal verification was not run. The 72 command exit codes were all zero. The Python suite passed 431 checks in 579.301 s wall time.

Code `dist/p1_code_v60.zip` SHA-256 `2b3b73c8c815b390436df366d50304baa7197afb33786f4bbd7b22b6f2753a53`. Result `dist/T2_v60_S1_local_results.zip` SHA-256 `2fc45d5d135726dbb9b25cfb9d1795e5c0676732016cc661b914967d112fc676`.

### Findings

Five disjoint sets of 200 original synthetic warehouses gave 1000 pairs. The base inputs are distinct even with the case name removed. Seeds were 2027600001 through 2027601000. Two to eight cartons and one to seven vehicles per original gave 5002 cartons. Both MATLAB halves matched the independent reference at every checked field. Both input groups of 500 pairs were also verified with the Python scheduler disabled. All 109424 posted events, 17400 transport jobs and 102876 replay clocks agreed. The additional reservation observers are separate checks on the 200 spare-slot variants.

| Input change | Literal property | Predicted full behavior | Events before and after | Vehicle jobs per side |
|---|---:|---:|---:|---:|
| Consistent carton renaming | 200/200 | 200/200 | 9368 / 9368 | 1485 |
| Whole truck periods | 0/200 | 200/200 | 9419 / 10217 | 1490 |
| One unused slot | 200/200 | 200/200 | 11036 / 11036 | 1824 |
| Common deadline increase | 200/200 | 200/200 | 12298 / 12298 | 1980 |
| Label record order | 200/200 | 200/200 | 12192 / 12192 | 1921 |

The complete time history did not translate in any of the 200 pairs. The first truck still opens at 1200 s and leaves at 1800 s. Inserting one, two and three periods in 67, 67 and 66 cases creates 399 extra empty openings and departures. Each of the 798 additional events, the continuing event serials and the longer initial rest of every vehicle matched the separate calendar calculation. All original random cases ended at 1800. The additional delayed-notice hand case ended at 3600 and its three-period counterpart at 9000. This distinction preserves the negative result.

The 900 renamed cartons kept their physical assignments, with no tied arrivals. In the spare tests all 912 cartons visited the racks and the observers never reported a reservation at the added address. Enabling a useful third slot in the separate two-carton control advanced the second shelving operation from 111 to 102 s. The new slot was in use and the guard rejected the pair. For the 400 orders with changed deadlines, the total late time fell from 102788 to 37358 s with the same operations. That arithmetic change follows directly from moving the due dates. The label tests retained all 400 problem records.

An independent check of 17125920 vehicle positions found no shared cell, opposed move or inconsistent pickup or drop in these histories. A first auxiliary probe assumed consecutive serials. In case 6 the sequence skipped ID 13 after a reset. A vehicle failure can cancel pending completions. The supplemental check now requires unique positive serials in the exact independently predicted order and a recorded failure in every affected history. It found 1088 skipped serials across 692 histories. A job-by-job check matched every executed handoff. The original project checks remained in force.

All 16 altered MATLAB readers below were detected. Separate input, expected-behavior and posted-record corruptions on every one of the 1000 pairs were rejected with the intended diagnostics. Entries prefixed with permitted identify the bad reader accepting an invalid record that the original rejected. The flag mutation mislabeled a literal time failure as a success. Other faults rejected a valid example with the indicated diagnostic. The supplemental traffic check also rejected shared-cell, swapped-edge and wrong-cargo records. The Python controls changed identifiers, times, stopping intervals, ownership and receipt fields one at a time. A pre-commit check found a repeated API entry, which was corrected without changing the check. All 409 package sources now have one indexed entry.

The offline rehearsal in a clean checkout recovered eight historical source snapshots and five earlier outcomes. All 54 commands returned zero. Its 431 Python and 661 MATLAB test names matched the primary lists in order, and the code archive was byte-identical. No hosted workflow ran. The same missing statistics function prevented formal S1 completion.

A separate extraction of the v60 source ZIP started without the data or results directories. Reading every MATLAB companion and native help entry gave 409 distinct names and 75 inline contracts. The four synthetic demonstrations ran in 35.134 s after the help pass. The pallet example inspected 1857 poses. The warehouse returned one carton at 221 s and shipped seven. Two-way supply sealed the last pallet at 976 instead of 978 s, and both trucks left at 1800 s. The workcell followed 7044 pre-terminal samples over 14.088 s with one grip and release. Both rendered images were opened and visually inspected. All original archive members remained byte-identical after the examples.

The fixed v33 regression matched 1040 earlier warehouse histories, 391753 events, 68647 vehicle jobs and 43 last-resort recoveries. No event, route or placement difference or replay finding was reported. The timing of these checks does not contribute to the simulation clock. The operating stage definitions, frozen inputs, earlier fixtures and all earlier results are intact.

### Changed files (49)

```text
README.md
ci/python-checks.yml
docs/api/ijklmnop.md
docs/api/index.md
docs/decisions.md
docs/genai/log_2.md
docs/index.md
docs/review_v60.md
docs/warehouse_properties.md
src/+rap/codeVersion.m
src/+rap/probeS1.m
src/+rap/propertyPair.m
stage_versions.json
tests/fixtures/properties.json
tests/fixtures/property_totals.json
tests/propertyTest.m
tools/compare_properties.m
tools/package_t1.py
tools/reference_properties.py
tools/run_local.py
tools/verify_arm.py
tools/verify_battery.py
tools/verify_cart.py
tools/verify_cell.py
tools/verify_changes.py
tools/verify_faults.py
tools/verify_flow_gate.py
tools/verify_flow_pilots.py
tools/verify_gate4.py
tools/verify_heavy.py
tools/verify_islands.py
tools/verify_move.py
tools/verify_oversize.py
tools/verify_pilots.py
tools/verify_priority.py
tools/verify_properties.py
tools/verify_rack.py
tools/verify_recall.py
tools/verify_recall_flow.py
tools/verify_run.py
tools/verify_safety.py
tools/verify_scene.py
tools/verify_stall.py
tools/verify_stress.py
tools/verify_supply.py
tools/verify_t1.py
tools/verify_traffic.py
tools/verify_two_arms.py
tools/verify_warehouse.py
```

### Local output

```text
Only CI template change ['+       - name: "Check reference_properties.py"', '+         run: "python -B tools/reference_properties.py"']
New S1 members ['src/+rap/propertyPair.m', 'tests/fixtures/properties.json', 'tests/fixtures/property_totals.json', 'tests/propertyTest.m']
All operating stages and framework match prior release
v60-pairs1 2026-12-30T08:34:35.920947+09:00 2026-12-30T08:36:56.030311+09:00 140.109
v60-pairs2 2026-12-30T08:34:35.920429+09:00 2026-12-30T08:36:57.322082+09:00 141.402
v60-direct1 2026-12-30T08:37:03.370824+09:00 2026-12-30T08:37:13.401002+09:00 10.03
v60-old601 2026-12-30T08:37:26.622523+09:00 2026-12-30T08:47:45.522740+09:00 618.9
v60-old602 2026-12-30T08:37:26.579152+09:00 2026-12-30T08:48:19.930336+09:00 653.351
v60-readback1 2026-12-30T09:26:28.893866+09:00 2026-12-30T09:28:13.633666+09:00 104.74

Input pairs60.jsonl 9492792 2ba2657c7fba61246e47f4b30299b2c5833d451c601a8cbdd989ca6cabc3261d
Input results.jsonl 2681133 c3c05360d226525c92fa6aa630f6a51ed1ae7a06914658dc7d6fc2df1f33fa9f
Input results.jsonl 2745876 5a1c427582f0f6935b80682d649307dc5622285288e0c7d4db39c3caaf571eda
Four hand scenarios, five comparisons, one working-slot counterexample and five seeded pairs matched.
Independent replay clocks: 102876
rename {'cases': 200, 'literal': 200, 'predicted': 200, 'oldEvents': 9368, 'newEvents': 9368, 'oldJobs': 1485, 'newJobs': 1485, 'lateBefore': 19754, 'lateAfter': 19754, 'recalls': 50, 'problems': 39, 'shelved': 405}
clock {'cases': 200, 'literal': 0, 'predicted': 200, 'oldEvents': 9419, 'newEvents': 10217, 'oldJobs': 1490, 'newJobs': 1490, 'lateBefore': 17902, 'lateAfter': 17902, 'recalls': 50, 'problems': 39, 'shelved': 407}
spare {'cases': 200, 'literal': 200, 'predicted': 200, 'oldEvents': 11036, 'newEvents': 11036, 'oldJobs': 1824, 'newJobs': 1824, 'lateBefore': 16814, 'lateAfter': 16814, 'recalls': 0, 'problems': 40, 'shelved': 912}
due {'cases': 200, 'literal': 200, 'predicted': 200, 'oldEvents': 12298, 'newEvents': 12298, 'oldJobs': 1980, 'newJobs': 1980, 'lateBefore': 102788, 'lateAfter': 37358, 'recalls': 50, 'problems': 37, 'shelved': 576}
labels {'cases': 200, 'literal': 200, 'predicted': 200, 'oldEvents': 12192, 'newEvents': 12192, 'oldJobs': 1921, 'newJobs': 1921, 'lateBefore': 17341, 'lateAfter': 17341, 'recalls': 0, 'problems': 400, 'shelved': 559}
MATLAB evidence and fresh reference match.
Read-only replay matched. No scheduler invoked.
Independent observations {'events': 109424, 'jobs': 17400, 'poses': 17125920, 'ticks': 4320200, 'moves': 538604, 'missingSerials': 1088, 'historiesWithGap': 692}
Extra cycles 399 {1: 67, 2: 67, 3: 66} checks {'changed references, same paths': 200, 'same posted observations': 600}
No duplicate cells, opposite edges or contradictory pick and drop entries in these observed ticks.
Altered occupancy, edge swap and cargo rejected.
Altered records rejected {'input': 1000, 'predicted': 1000, 'posted': 1000} shifted inputs {'arrival time': 100, 'stop length': 100}
Actual-observation rejection counts {'variant tracks': 167, 'original jobs': 167, 'variant events': 167, 'original tracks': 167, 'variant jobs': 166, 'original events': 166}
Caught badIdentity.propertyPair => rap:PropertyEvent
Caught badCalendar.propertyPair => rap:PropertyClock
Caught badId.propertyPair => rap:PropertyEvent
Caught badOneSecond.propertyPair => rap:PropertyEvent
Caught badTrack.propertyPair => rap:PropertyTrack
Caught badFloor.propertyPair => rap:PropertyReport
Caught badJob.propertyPair => rap:PropertyJob
Caught badRevision.propertyPair => rap:PropertyDeck
Caught badRequest.propertyPair => rap:PropertyRequest
Caught badProblem.propertyPair => rap:PropertyProblem
Caught badSpare.propertyPair => permitted-reservation
Caught badLabel.propertyPair => permitted-label-timing
Caught badFlag.propertyPair => overstated-literal
Caught badDropID.propertyPair => permitted-identifier
Caught badDates.propertyPair => rap:PropertyReport
Caught badLateGrid.propertyPair => rap:PropertyClock
Offline rehearsal 20261230-092831-015651-JST c59d1c1eead96fceec58fad536eefc34b8fa037d 2026-12-30T09:28:31.016250+09:00 2026-12-30T09:53:12.411142+09:00
Matched code 2b3b73c8c815b390436df366d50304baa7197afb33786f4bbd7b22b6f2753a53 rehearsal record 35e3340b3c40a2668d99c8ded1d0ee68b8f3301fce9ba4245c7e747cf9a6776e
Steps 54 exit zero tests 661 S1 ERROR hosted False prior outcomes 5 snapshots 8
Separate offline S1 receipt b1bf20af266d01aa66bc5a5cd27b07cee124db68452f6a876d11adfcdb6c734f
Verified all 54 offline log digests. Ordered test rosters matched exactly, with 431 Python and 661 MATLAB passes per run.
Verified SHA-256 and 873 source members against tested checkout.
Source-only check 873 2b3b73c8c815b390436df366d50304baa7197afb33786f4bbd7b22b6f2753a53
walkthrough.json 16971 bec57be3fab7a424e3ee09b87aa529965cccc81c0d8251975d21d599f3070cf1
walkthrough_b20.json 27647 af7a072cb1667086ff27dabe3c2f8586c2841850f99adbd451d4bd478e70061e
fixed 82 14 221 978
twoway 82 14 219 976
Workcell ticks 16966 turns [-180, -180, 180] grip [3.376, 17.024, 24.928] release [11.338000000000001, 21.074, 30.8]
Rack duration, pick and place (59.624090965769774, [5.671287739784599, 39.07238701523697], [23.66578997724966, 53.94099754227159])
Synthetic walkthroughs matched, including all B20 events.
pallet.png 81429 d483a33f870a6eadaea21f8e1381b9235b26bcfaca599254a2e62b322d5f8a25
warehouse.png 109008 ed70b1cc6517bd836a764a1ced35869517d85ab5ad4eee7328acd07fa983b9b2
bargain.csv 90 0ae38bb741321a00f03e35492e29de7b83b1509e54d440df5ac3b64e790239b2
pallet_cell.slx 381070 25d86d065c268dbd4c5e36c259f6fc0a062924c99f2305252804bcf8fbff4ae8
API entries 409 native 409 inline contracts 75
One pallet / planned ERC 0.056980 moves / Buffer > Extract > PlaceBack > Home > Close
Carton 1 returned. Carton 2 placed back. 1857 poses checked.
Synthetic warehouse / R1 offline / request 125 s / returned 221 s
Synthetic pair / two-way minus fixed / last seal -2 s / departure +0 s
Synthetic A / 7044 samples before termination / 14.088 s / 1 grip and 1 release
Image 1600 x 900 channels 3
Image 1920 x 1080 channels 3
Package demos matched. Poses 1857 events 82 grip 1 release 1 elapsed 35.134 s
All packaged members unchanged after demonstration.
Legacy comparison {"events":391753,"jobs":68647,"recoveriesLast":43,"matched":1040,"seconds":[609.7534197,644.5039987]}
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.057
exit 0
```

```text
$ python -B tools/verify_t1.py
rack.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
rack.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15

test_fixed_kinematics (verify_arm.ArmChecks.test_fixed_kinematics) ... ok
test_model_and_scope (verify_arm.ArmChecks.test_model_and_scope) ... ok
test_pose_and_interpolation_coverage (verify_arm.ArmChecks.test_pose_and_interpolation_coverage) ... ok
test_reproducible_geometry (verify_arm.ArmChecks.test_reproducible_geometry) ... ok
test_station_clearances (verify_arm.ArmChecks.test_station_clearances) ... ok
test_controls (verify_battery.BatteryChecks.test_controls) ... ok
test_defaults (verify_battery.BatteryChecks.test_defaults) ... ok
test_limits (verify_battery.BatteryChecks.test_limits) ... ok
test_pilot (verify_battery.BatteryChecks.test_pilot) ... ok
test_priority (verify_battery.BatteryChecks.test_priority) ... ok
test_scope (verify_battery.BatteryChecks.test_scope) ... ok
test_defaults_and_changed_rack (verify_capacity.CapacityChecks.test_defaults_and_changed_rack) ... ok
test_design_changes (verify_capacity.CapacityChecks.test_design_changes) ... ok
test_design_coverage (verify_capacity.CapacityChecks.test_design_coverage) ... ok
test_lock (verify_capacity.CapacityChecks.test_lock) ... ok
test_membership_and_history (verify_capacity.CapacityChecks.test_membership_and_history) ... ok
test_paired_sign_and_missing (verify_capacity.CapacityChecks.test_paired_sign_and_missing) ... ok
test_rack_service (verify_capacity.CapacityChecks.test_rack_service) ... ok
test_receipt (verify_capacity.CapacityChecks.test_receipt) ... ok
test_stamp_or_reference (verify_capacity.CapacityChecks.test_stamp_or_reference) ... ok
test_timing_and_metrics (verify_capacity.CapacityChecks.test_timing_and_metrics) ... ok
test_vehicle_limit (verify_capacity.CapacityChecks.test_vehicle_limit) ... ok
test_clearance (verify_cart.CartChecks.test_clearance) ... ok
test_clock (verify_cart.CartChecks.test_clock) ... ok
test_collection (verify_cart.CartChecks.test_collection) ... ok
test_evidence_scope (verify_cart.CartChecks.test_evidence_scope) ... ok
test_pilot (verify_cart.CartChecks.test_pilot) ... ok
test_sweep_and_priority (verify_cart.CartChecks.test_sweep_and_priority) ... ok
test_archived_release_advances_to_route_check (verify_cell.CellChecks.test_archived_release_advances_to_route_check) ... ok
test_current_launcher_rejects_old_release (verify_cell.CellChecks.test_current_launcher_rejects_old_release) ... ok
test_evidence_damage (verify_cell.CellChecks.test_evidence_damage) ... ok
test_limit_boundaries (verify_cell.CellChecks.test_limit_boundaries) ... ok
test_model_scope (verify_cell.CellChecks.test_model_scope) ... ok
test_report_fields (verify_cell.CellChecks.test_report_fields) ... ok
test_session_continuation (verify_cell.CellChecks.test_session_continuation) ... ok
test_synthetic_timing (verify_cell.CellChecks.test_synthetic_timing) ... ok
test_time_parameters (verify_cell.CellChecks.test_time_parameters) ... ok
test_trajectory_kinematics (verify_cell.CellChecks.test_trajectory_kinematics) ... ok
test_histories (verify_changes.ChangeChecks.test_histories) ... ok
test_invalid (verify_changes.ChangeChecks.test_invalid) ... ok
test_metadata (verify_changes.ChangeChecks.test_metadata) ... ok
test_scope (verify_changes.ChangeChecks.test_scope) ... ok
test_stock_and_returns (verify_changes.ChangeChecks.test_stock_and_returns) ... ok
test_abstract_cross_platform (verify_ci.CiChecks.test_abstract_cross_platform) ... ok
test_arm_limit (verify_ci.CiChecks.test_arm_limit) ... ok
test_automatic_budget_break (verify_ci.CiChecks.test_automatic_budget_break) ... ok
test_fresh_sessions (verify_ci.CiChecks.test_fresh_sessions) ... ok
test_historical_pilot_binding (verify_ci.CiChecks.test_historical_pilot_binding) ... ok
test_input_integrity (verify_ci.CiChecks.test_input_integrity) ... ok
test_invalid_records (verify_ci.CiChecks.test_invalid_records) ... ok
test_local_receipt_boundary (verify_ci.CiChecks.test_local_receipt_boundary) ... ok
test_registration (verify_ci.CiChecks.test_registration) ... ok
test_rehearsal_is_narrow (verify_ci.CiChecks.test_rehearsal_is_narrow) ... ok
test_rosters (verify_ci.CiChecks.test_rosters) ... ok
test_scanner_preserves_privacy (verify_ci.CiChecks.test_scanner_preserves_privacy) ... ok
test_synthetic_placements (verify_ci.CiChecks.test_synthetic_placements) ... ok
test_worker_barrier (verify_ci.CiChecks.test_worker_barrier) ... ok
test_workflow_contract (verify_ci.CiChecks.test_workflow_contract) ... ok
test_yaml_rejections (verify_ci.CiChecks.test_yaml_rejections) ... ok
test_each_incorrect_rule_changes_an_answer (__main__.ComparisonChecks.test_each_incorrect_rule_changes_an_answer) ... ok
test_eighth_suite_and_dependencies (__main__.ComparisonChecks.test_eighth_suite_and_dependencies) ... ok
test_reference_bytes_and_reconstruction (__main__.ComparisonChecks.test_reference_bytes_and_reconstruction) ... ok
test_worked_comparisons (__main__.ComparisonChecks.test_worked_comparisons) ... ok
test_c1_root_member (verify_dependencies.DependencyChecks.test_c1_root_member) ... ok
test_c1_source_locations (verify_dependencies.DependencyChecks.test_c1_source_locations) ... ok
test_c1_untracked_stage_helper (verify_dependencies.DependencyChecks.test_c1_untracked_stage_helper) ... ok
test_c2_injected_concatenations (verify_dependencies.DependencyChecks.test_c2_injected_concatenations) ... ok
test_c2_lexical_cases (verify_dependencies.DependencyChecks.test_c2_lexical_cases) ... ok
test_c3_document_characters (verify_dependencies.DependencyChecks.test_c3_document_characters) ... ok
test_chapter4_docs_and_python (verify_dependencies.DependencyChecks.test_chapter4_docs_and_python) ... ok
test_chapter4_framework_only (verify_dependencies.DependencyChecks.test_chapter4_framework_only) ... ok
test_chapter4_omitted_dependency (verify_dependencies.DependencyChecks.test_chapter4_omitted_dependency) ... ok
test_chapter4_own_computation (verify_dependencies.DependencyChecks.test_chapter4_own_computation) ... ok
test_chapter4_register_stage (verify_dependencies.DependencyChecks.test_chapter4_register_stage) ... ok
test_chapter4_registry_extra_code (verify_dependencies.DependencyChecks.test_chapter4_registry_extra_code) ... ok
test_chapter4_revision (verify_dependencies.DependencyChecks.test_chapter4_revision) ... ok
test_chapter4_shared_computation (verify_dependencies.DependencyChecks.test_chapter4_shared_computation) ... ok
test_chapter4_unlisted_fixture (verify_dependencies.DependencyChecks.test_chapter4_unlisted_fixture) ... ok
test_forbidden_and_unreachable_dependencies (verify_dependencies.DependencyChecks.test_forbidden_and_unreachable_dependencies) ... ok
test_manifest_types_and_stage_contract (verify_dependencies.DependencyChecks.test_manifest_types_and_stage_contract) ... ok
test_missing_case_and_dynamic_references (verify_dependencies.DependencyChecks.test_missing_case_and_dynamic_references) ... ok
test_windows_layout_and_manual_check_syntax (verify_dependencies.DependencyChecks.test_windows_layout_and_manual_check_syntax) ... ok
test_all_eleven_decisions (__main__.DevelopmentChecks.test_all_eleven_decisions) ... ok
test_collect_synthetic_results (__main__.DevelopmentChecks.test_collect_synthetic_results) ... ok
test_evidence_pack_and_non_overwrite (__main__.DevelopmentChecks.test_evidence_pack_and_non_overwrite) ... ok
test_missing_or_ambiguous_evidence (__main__.DevelopmentChecks.test_missing_or_ambiguous_evidence) ... ok
test_required_environment_and_image (__main__.DevelopmentChecks.test_required_environment_and_image) ... ok
test_statistics_inventory_shapes (__main__.DevelopmentChecks.test_statistics_inventory_shapes) ... ok
test_all_ten_wrong_rules_change_outputs (__main__.ErcChecks.test_all_ten_wrong_rules_change_outputs) ... ok
test_exact_reference_bytes_and_coverage (__main__.ErcChecks.test_exact_reference_bytes_and_coverage) ... ok
test_release_and_fifth_suite (__main__.ErcChecks.test_release_and_fifth_suite) ... ok
test_dag (verify_execution.ExecutionChecks.test_dag) ... ok
test_roster_and_scope (verify_execution.ExecutionChecks.test_roster_and_scope) ... ok
test_rotating_rectangles (verify_execution.ExecutionChecks.test_rotating_rectangles) ... ok
test_source_tree_and_flat_receipts (verify_execution.ExecutionChecks.test_source_tree_and_flat_receipts) ... ok
test_speed_and_turn (verify_execution.ExecutionChecks.test_speed_and_turn) ... ok
test_synthetic (verify_execution.ExecutionChecks.test_synthetic) ... ok
test_ungranted_cell (verify_execution.ExecutionChecks.test_ungranted_cell) ... ok
test_approach (verify_faults.FaultChecks.test_approach) ... ok
test_connectivity (verify_faults.FaultChecks.test_connectivity) ... ok
test_histories (verify_faults.FaultChecks.test_histories) ... ok
test_inputs (verify_faults.FaultChecks.test_inputs) ... ok
test_scope (verify_faults.FaultChecks.test_scope) ... ok
test_staff (verify_faults.FaultChecks.test_staff) ... ok
test_checkpoint_defense (verify_flow_gate.FlowGateChecks.test_checkpoint_defense) ... ok
test_input_control (verify_flow_gate.FlowGateChecks.test_input_control) ... ok
test_intervals_and_choice (verify_flow_gate.FlowGateChecks.test_intervals_and_choice) ... ok
test_pose_and_trace_evidence (verify_flow_gate.FlowGateChecks.test_pose_and_trace_evidence) ... ok
test_scope (verify_flow_gate.FlowGateChecks.test_scope) ... ok
test_six_corruptions (verify_flow_gate.FlowGateChecks.test_six_corruptions) ... ok
test_action_keys (verify_flow_pilots.FlowPilotChecks.test_action_keys) ... ok
test_cancelled_transport (verify_flow_pilots.FlowPilotChecks.test_cancelled_transport) ... ok
test_input_rates_and_clocks (verify_flow_pilots.FlowPilotChecks.test_input_rates_and_clocks) ... ok
test_inventories (verify_flow_pilots.FlowPilotChecks.test_inventories) ... ok
test_location_damage (verify_flow_pilots.FlowPilotChecks.test_location_damage) ... ok
test_no_optimistic_alias (verify_flow_pilots.FlowPilotChecks.test_no_optimistic_alias) ... ok
test_pairs (verify_flow_pilots.FlowPilotChecks.test_pairs) ... ok
test_receipt_mutations (verify_flow_pilots.FlowPilotChecks.test_receipt_mutations) ... ok
test_roster (verify_flow_pilots.FlowPilotChecks.test_roster) ... ok
test_source_snapshot (verify_flow_pilots.FlowPilotChecks.test_source_snapshot) ... ok
test_audit_values (verify_gate2.Gate2Checks.test_audit_values) ... ok
test_gate2_baseline_and_rotation (verify_gate2.Gate2Checks.test_gate2_baseline_and_rotation) ... ok
test_gate2_rebuild_packing (verify_gate2.Gate2Checks.test_gate2_rebuild_packing) ... ok
test_gate2_reject_invalid_evidence (verify_gate2.Gate2Checks.test_gate2_reject_invalid_evidence) ... ok
test_gate2_release (verify_gate2.Gate2Checks.test_gate2_release) ... ok
test_gate2_requires_every_lower_close (verify_gate2.Gate2Checks.test_gate2_requires_every_lower_close) ... ok
test_gate2_tiers (verify_gate2.Gate2Checks.test_gate2_tiers) ... ok
test_gate2_unfavorable_and_read_only (verify_gate2.Gate2Checks.test_gate2_unfavorable_and_read_only) ... ok
test_braking_transfer (verify_gate4.Gate4Checks.test_braking_transfer) ... ok
test_design (verify_gate4.Gate4Checks.test_design) ... ok
test_frozen_attempt (verify_gate4.Gate4Checks.test_frozen_attempt) ... ok
test_guard (verify_gate4.Gate4Checks.test_guard) ... ok
test_occupied_windows (verify_gate4.Gate4Checks.test_occupied_windows) ... ok
test_options (verify_gate4.Gate4Checks.test_options) ... ok
test_pair_damage (verify_gate4.Gate4Checks.test_pair_damage) ... ok
test_recovery_damage (verify_gate4.Gate4Checks.test_recovery_damage) ... ok
test_rotation_and_transfer (verify_gate4.Gate4Checks.test_rotation_and_transfer) ... ok
test_scope (verify_gate4.Gate4Checks.test_scope) ... ok
test_transfer_damage (verify_gate4.Gate4Checks.test_transfer_damage) ... ok
test_unroutable_screen (verify_gate4.Gate4Checks.test_unroutable_screen) ... ok
test_archive_compatibility (verify_gate.synthetic_checks.<locals>.GateChecks.test_archive_compatibility) ... ok
test_box_count_preflight_before_launch (verify_gate.synthetic_checks.<locals>.GateChecks.test_box_count_preflight_before_launch) ... ok
test_comparison_mode (verify_gate.synthetic_checks.<locals>.GateChecks.test_comparison_mode) ... ok
test_decision_boundaries (verify_gate.synthetic_checks.<locals>.GateChecks.test_decision_boundaries) ... ok
test_invalid_evidence (verify_gate.synthetic_checks.<locals>.GateChecks.test_invalid_evidence) ... ok
test_post_hoc_reference (verify_gate.synthetic_checks.<locals>.GateChecks.test_post_hoc_reference) ... ok
test_provisional_report_and_rebuild (verify_gate.synthetic_checks.<locals>.GateChecks.test_provisional_report_and_rebuild) ... ok
test_reader_and_manifest (verify_gate.synthetic_checks.<locals>.GateChecks.test_reader_and_manifest) ... ok
test_reference_statistics (verify_gate.synthetic_checks.<locals>.GateChecks.test_reference_statistics) ... ok
test_column (verify_heavy.HeavyChecks.test_column) ... ok
test_load (verify_heavy.HeavyChecks.test_load) ... ok
test_priority_and_fallback (verify_heavy.HeavyChecks.test_priority_and_fallback) ... ok
test_registrations (verify_heavy.HeavyChecks.test_registrations) ... ok
test_selection (verify_heavy.HeavyChecks.test_selection) ... ok
test_spare (verify_heavy.HeavyChecks.test_spare) ... ok
test_aisles (verify_islands.IslandChecks.test_aisles) ... ok
test_external_mode (verify_islands.IslandChecks.test_external_mode) ... ok
test_full_records (verify_islands.IslandChecks.test_full_records) ... ok
test_handler_intervals (verify_islands.IslandChecks.test_handler_intervals) ... ok
test_handling_totals (verify_islands.IslandChecks.test_handling_totals) ... ok
test_mass_and_dimensions (verify_islands.IslandChecks.test_mass_and_dimensions) ... ok
test_release (verify_islands.IslandChecks.test_release) ... ok
test_row_map_and_legacy (verify_islands.IslandChecks.test_row_map_and_legacy) ... ok
test_trajectories (verify_islands.IslandChecks.test_trajectories) ... ok
test_all_samples (verify_island_scene.IslandSceneChecks.test_all_samples) ... ok
test_camera_timing (verify_island_scene.IslandSceneChecks.test_camera_timing) ... ok
test_film_history (verify_island_scene.IslandSceneChecks.test_film_history) ... ok
test_hand_checks (verify_island_scene.IslandSceneChecks.test_hand_checks) ... ok
test_mutations (verify_island_scene.IslandSceneChecks.test_mutations) ... ok
test_scope (verify_island_scene.IslandSceneChecks.test_scope) ... ok
test_sparse (verify_island_scene.IslandSceneChecks.test_sparse) ... ok
test_attach_interrupt_aborts_suspended_process (__main__.LauncherChecks.test_attach_interrupt_aborts_suspended_process) ... ok
test_clear_failure_retains_exit_and_logs (__main__.LauncherChecks.test_clear_failure_retains_exit_and_logs) ... ok
test_default_stage_and_missing_toolbox_exit_zero (__main__.LauncherChecks.test_default_stage_and_missing_toolbox_exit_zero) ... ok
test_failed_check_overrides_process_success (__main__.LauncherChecks.test_failed_check_overrides_process_success) ... ok
test_setting_failure_prevents_launch (__main__.LauncherChecks.test_setting_failure_prevents_launch) ... ok
test_timeout_terminates_only_the_owned_job_and_retains_evidence (__main__.LauncherChecks.test_timeout_terminates_only_the_owned_job_and_retains_evidence) ... ok
test_wait_interrupt_keeps_kill_on_close (__main__.LauncherChecks.test_wait_interrupt_keeps_kill_on_close) ... ok
test_automatic_box_pairs (__main__.LocalReview.test_automatic_box_pairs) ... ok
test_code_zip_in_memory (__main__.LocalReview.test_code_zip_in_memory) ... ok
test_delimiter_checker_itself (__main__.LocalReview.test_delimiter_checker_itself) ... ok
test_documentation_damage_rejected (__main__.LocalReview.test_documentation_damage_rejected) ... ok
test_documentation_integrity (__main__.LocalReview.test_documentation_integrity) ... ok
test_empty_or_commented_assertions_rejected (__main__.LocalReview.test_empty_or_commented_assertions_rejected) ... ok
test_entry_and_s1 (__main__.LocalReview.test_entry_and_s1) ... ok
test_matlab_block_balance (__main__.LocalReview.test_matlab_block_balance) ... ok
test_matlab_delimiters (__main__.LocalReview.test_matlab_delimiters) ... ok
test_matlab_manifest (__main__.LocalReview.test_matlab_manifest) ... ok
test_numeric_contract (__main__.LocalReview.test_numeric_contract) ... ok
test_pallet_pairs (__main__.LocalReview.test_pallet_pairs) ... ok
test_platform_independent_entry (__main__.LocalReview.test_platform_independent_entry) ... ok
test_reference (__main__.LocalReview.test_reference) ... ok
test_rejects_carriage_returns (__main__.LocalReview.test_rejects_carriage_returns) ... ok
test_schema_coverage (__main__.LocalReview.test_schema_coverage) ... ok
test_t1_boundary (__main__.LocalReview.test_t1_boundary) ... ok
test_test_inventory (__main__.LocalReview.test_test_inventory) ... ok
test_version_binding (__main__.LocalReview.test_version_binding) ... ok
test_all_method_links_and_results (__main__.MethodChecks.test_all_method_links_and_results) ... ok
test_all_nine_wrong_ordering_rules (__main__.MethodChecks.test_all_nine_wrong_ordering_rules) ... ok
test_all_ordering_witnesses (__main__.MethodChecks.test_all_ordering_witnesses) ... ok
test_methods_release_and_frozen_code (__main__.MethodChecks.test_methods_release_and_frozen_code) ... ok
test_fixed_and_dense (verify_move.MoveChecks.test_fixed_and_dense) ... ok
test_independent_pose_sample (verify_move.MoveChecks.test_independent_pose_sample) ... ok
test_posture_and_gap_inventory (verify_move.MoveChecks.test_posture_and_gap_inventory) ... ok
test_random_moves (verify_move.MoveChecks.test_random_moves) ... ok
test_reviewed_geometry_and_arm_suite (verify_move.MoveChecks.test_reviewed_geometry_and_arm_suite) ... ok
test_scope_and_collector (verify_move.MoveChecks.test_scope_and_collector) ... ok
test_actor_literal_only (verify_new_pallet.NewPalletChecks.test_actor_literal_only) ... ok
test_first_reports (verify_new_pallet.NewPalletChecks.test_first_reports) ... ok
test_handoff_and_limit (verify_new_pallet.NewPalletChecks.test_handoff_and_limit) ... ok
test_original_moves (verify_new_pallet.NewPalletChecks.test_original_moves) ... ok
test_stage_isolation (verify_new_pallet.NewPalletChecks.test_stage_isolation) ... ok
test_synthetic_projection (verify_new_pallet.NewPalletChecks.test_synthetic_projection) ... ok
test_analytic_clock (verify_orbit.OrbitChecks.test_analytic_clock) ... ok
test_boxes (verify_orbit.OrbitChecks.test_boxes) ... ok
test_changing_ownership (verify_orbit.OrbitChecks.test_changing_ownership) ... ok
test_grip_and_wrist (verify_orbit.OrbitChecks.test_grip_and_wrist) ... ok
test_ledger_and_rig (verify_orbit.OrbitChecks.test_ledger_and_rig) ... ok
test_membership (verify_orbit.OrbitChecks.test_membership) ... ok
test_projection (verify_orbit.OrbitChecks.test_projection) ... ok
test_timing_and_actor (verify_orbit.OrbitChecks.test_timing_and_actor) ... ok
test_data_references_stay_local (__main__.OrderChecks.test_data_references_stay_local) ... ok
test_frozen_suites_and_data_test_integration (__main__.OrderChecks.test_frozen_suites_and_data_test_integration) ... ok
test_recall_grid_and_alternative_rules (__main__.OrderChecks.test_recall_grid_and_alternative_rules) ... ok
test_reference_bytes_and_fixture_scope (__main__.OrderChecks.test_reference_bytes_and_fixture_scope) ... ok
test_reject_each_random_function (__main__.OrderChecks.test_reject_each_random_function) ... ok
test_s2_settings_and_output_boundary (__main__.OrderChecks.test_s2_settings_and_output_boundary) ... ok
test_wrong_rules_change_the_answer (__main__.OrderChecks.test_wrong_rules_change_the_answer) ... ok
test_boundaries (verify_oversize.OversizeChecks.test_boundaries) ... ok
test_capacity_and_priority (verify_oversize.OversizeChecks.test_capacity_and_priority) ... ok
test_controls (verify_oversize.OversizeChecks.test_controls) ... ok
test_integration (verify_oversize.OversizeChecks.test_integration) ... ok
test_isolation (verify_oversize.OversizeChecks.test_isolation) ... ok
test_candidate_coverage_and_examples (__main__.PackingChecks.test_candidate_coverage_and_examples) ... ok
test_each_wrong_candidate_rule_changes_the_list (__main__.PackingChecks.test_each_wrong_candidate_rule_changes_the_list) ... ok
test_each_wrong_support_rule_changes_a_verdict (__main__.PackingChecks.test_each_wrong_support_rule_changes_a_verdict) ... ok
test_geometry_archive_and_frozen_versions (__main__.PackingChecks.test_geometry_archive_and_frozen_versions) ... ok
test_support_coverage_and_output_format (__main__.PackingChecks.test_support_coverage_and_output_format) ... ok
test_exact_samples (verify_pilots.PilotChecks.test_exact_samples) ... ok
test_input_identity (verify_pilots.PilotChecks.test_input_identity) ... ok
test_lock_damage (verify_pilots.PilotChecks.test_lock_damage) ... ok
test_pallet_damage (verify_pilots.PilotChecks.test_pallet_damage) ... ok
test_pilot_scope (verify_pilots.PilotChecks.test_pilot_scope) ... ok
test_replay (verify_pilots.PilotChecks.test_replay) ... ok
test_risk_stream (verify_pilots.PilotChecks.test_risk_stream) ... ok
test_sampler_and_stability (verify_pilots.PilotChecks.test_sampler_and_stability) ... ok
test_checker_independence (__main__.PlanChecks.test_checker_independence) ... ok
test_every_diagnostic_is_necessary (__main__.PlanChecks.test_every_diagnostic_is_necessary) ... ok
test_frozen_geometry_and_test_additions (__main__.PlanChecks.test_frozen_geometry_and_test_additions) ... ok
test_plan_reference_and_release (__main__.PlanChecks.test_plan_reference_and_release) ... ok
test_wrong_loading_decisions (__main__.PlanChecks.test_wrong_loading_decisions) ... ok
test_backlog (verify_priority.PriorityChecks.test_backlog) ... ok
test_fixture (verify_priority.PriorityChecks.test_fixture) ... ok
test_ordering (verify_priority.PriorityChecks.test_ordering) ... ok
test_pair (verify_priority.PriorityChecks.test_pair) ... ok
test_scope (verify_priority.PriorityChecks.test_scope) ... ok
test_seconds (verify_priority.PriorityChecks.test_seconds) ... ok
test_clock_fields_and_stop_length (verify_properties.PropertyChecks.test_clock_fields_and_stop_length) ... ok
test_control_binding (verify_properties.PropertyChecks.test_control_binding) ... ok
test_delayed_release (verify_properties.PropertyChecks.test_delayed_release) ... ok
test_due_and_labels (verify_properties.PropertyChecks.test_due_and_labels) ... ok
test_extra_address (verify_properties.PropertyChecks.test_extra_address) ... ok
test_missing_receipt_or_reservation (verify_properties.PropertyChecks.test_missing_receipt_or_reservation) ... ok
test_name_cycle (verify_properties.PropertyChecks.test_name_cycle) ... ok
test_no_scheduler_in_replay (verify_properties.PropertyChecks.test_no_scheduler_in_replay) ... ok
test_seed_groups (verify_properties.PropertyChecks.test_seed_groups) ... ok
test_truck_and_serials (verify_properties.PropertyChecks.test_truck_and_serials) ... ok
test_chords_and_timing (verify_rack.RackChecks.test_chords_and_timing) ... ok
test_controls (verify_rack.RackChecks.test_controls) ... ok
test_inverse_and_limits (verify_rack.RackChecks.test_inverse_and_limits) ... ok
test_scope (verify_rack.RackChecks.test_scope) ... ok
test_suction_boundaries (verify_rack.RackChecks.test_suction_boundaries) ... ok
test_surface_contact (verify_rack.RackChecks.test_surface_contact) ... ok
test_write_and_detect (verify_rack.RackChecks.test_write_and_detect) ... ok
test_fractional_erc (verify_recall.RecallChecks.test_fractional_erc) ... ok
test_order_and_traces (verify_recall.RecallChecks.test_order_and_traces) ... ok
test_p2_scope (verify_recall.RecallChecks.test_p2_scope) ... ok
test_reference_and_terminal_reachability (verify_recall.RecallChecks.test_reference_and_terminal_reachability) ... ok
test_recall_flow_arm_key (verify_recall_flow.RecallFlowChecks.test_recall_flow_arm_key) ... ok
test_recall_flow_edits (verify_recall_flow.RecallFlowChecks.test_recall_flow_edits) ... ok
test_recall_flow_examples (verify_recall_flow.RecallFlowChecks.test_recall_flow_examples) ... ok
test_recall_flow_exchange (verify_recall_flow.RecallFlowChecks.test_recall_flow_exchange) ... ok
test_recall_flow_refit (verify_recall_flow.RecallFlowChecks.test_recall_flow_refit) ... ok
test_recall_flow_scope (verify_recall_flow.RecallFlowChecks.test_recall_flow_scope) ... ok
test_recall_regression_route_digest (verify_recall_flow.RecallFlowChecks.test_recall_regression_route_digest) ... ok
test_activation_boundary (verify_release.ReleaseChecks.test_activation_boundary) ... ok
test_aisle_replay (verify_release.ReleaseChecks.test_aisle_replay) ... ok
test_b20_incidents (verify_release.ReleaseChecks.test_b20_incidents) ... ok
test_decoder_receipt (verify_release.ReleaseChecks.test_decoder_receipt) ... ok
test_documentation_and_paths (verify_release.ReleaseChecks.test_documentation_and_paths) ... ok
test_film_schedules (verify_release.ReleaseChecks.test_film_schedules) ... ok
test_help_for_every_source (verify_release.ReleaseChecks.test_help_for_every_source) ... ok
test_paired_clock_evidence (verify_release.ReleaseChecks.test_paired_clock_evidence) ... ok
test_pallet_evidence (verify_release.ReleaseChecks.test_pallet_evidence) ... ok
test_prior_replays_protected (verify_release.ReleaseChecks.test_prior_replays_protected) ... ok
test_real_transfer_reference (verify_release.ReleaseChecks.test_real_transfer_reference) ... ok
test_synthetic_previews (verify_release.ReleaseChecks.test_synthetic_previews) ... ok
test_walkthrough_rebuilt (verify_release.ReleaseChecks.test_walkthrough_rebuilt) ... ok
test_writer_profile (verify_release.ReleaseChecks.test_writer_profile) ... ok
test_run_audit_damage (verify_run.RunChecks.test_run_audit_damage) ... ok
test_run_fixed (verify_run.RunChecks.test_run_fixed) ... ok
test_run_random (verify_run.RunChecks.test_run_random) ... ok
test_run_reproduction (verify_run.RunChecks.test_run_reproduction) ... ok
test_run_scope (verify_run.RunChecks.test_run_scope) ... ok
test_s2_each_scalar_and_each_risk_entry (__main__.S2Checks.test_s2_each_scalar_and_each_risk_entry) ... ok
test_s2_invalid_input_never_launches (__main__.S2Checks.test_s2_invalid_input_never_launches) ... ok
test_s2_launcher_success_timeout_and_changed_source (__main__.S2Checks.test_s2_launcher_success_timeout_and_changed_source) ... ok
test_s2_link_and_copy (__main__.S2Checks.test_s2_link_and_copy) ... ok
test_s2_oracle_and_prior_stage (__main__.S2Checks.test_s2_oracle_and_prior_stage) ... ok
test_s2_reuse_missing_extra_and_malformed (__main__.S2Checks.test_s2_reuse_missing_extra_and_malformed) ... ok
test_exact_linear_program (verify_safety.SafetyChecks.test_exact_linear_program) ... ok
test_gate_boundaries (verify_safety.SafetyChecks.test_gate_boundaries) ... ok
test_load_history_and_legacy_traces (verify_safety.SafetyChecks.test_load_history_and_legacy_traces) ... ok
test_random_decks_and_all_removals (verify_safety.SafetyChecks.test_random_decks_and_all_removals) ... ok
test_twelve_layouts (verify_safety.SafetyChecks.test_twelve_layouts) ... ok
test_additional_warehouses (verify_scene.SceneChecks.test_additional_warehouses) ... ok
test_projections (verify_scene.SceneChecks.test_projections) ... ok
test_queue_fix (verify_scene.SceneChecks.test_queue_fix) ... ok
test_read_only_sampling (verify_scene.SceneChecks.test_read_only_sampling) ... ok
test_scene_evidence (verify_scene.SceneChecks.test_scene_evidence) ... ok
test_scene_inputs (verify_scene.SceneChecks.test_scene_inputs) ... ok
test_scene_scope (verify_scene.SceneChecks.test_scene_scope) ... ok
test_exhaustive_worked_values (__main__.SmallChecks.test_exhaustive_worked_values) ... ok
test_fixed_sample_and_release (__main__.SmallChecks.test_fixed_sample_and_release) ... ok
test_precision_and_solver_use (__main__.SmallChecks.test_precision_and_solver_use) ... ok
test_small_mutation_witnesses (__main__.SmallChecks.test_small_mutation_witnesses) ... ok
test_small_suite (__main__.SmallChecks.test_small_suite) ... ok
test_content_and_index_binding (verify_speed.SpeedChecks.test_content_and_index_binding) ... ok
test_every_field (verify_speed.SpeedChecks.test_every_field) ... ok
test_hand_marks (verify_speed.SpeedChecks.test_hand_marks) ... ok
test_movement_without_count_change (verify_speed.SpeedChecks.test_movement_without_count_change) ... ok
test_no_stale_frame (verify_speed.SpeedChecks.test_no_stale_frame) ... ok
test_pairs_and_medians (verify_speed.SpeedChecks.test_pairs_and_medians) ... ok
test_unchanged_digest_is_insufficient (verify_speed.SpeedChecks.test_unchanged_digest_is_insufficient) ... ok
test_launch_and_freeze_in_scratch (__main__.StageRunChecks.test_launch_and_freeze_in_scratch) ... ok
test_prefix_oracle (__main__.StageRunChecks.test_prefix_oracle) ... ok
test_registration_and_reader_boundary (__main__.StageRunChecks.test_registration_and_reader_boundary) ... ok
test_reject_mutated_rows (__main__.StageRunChecks.test_reject_mutated_rows) ... ok
test_reject_mutated_tune (__main__.StageRunChecks.test_reject_mutated_tune) ... ok
test_timing_boundaries (__main__.StageRunChecks.test_timing_boundaries) ... ok
test_direction (verify_stall.StallChecks.test_direction) ... ok
test_drive (verify_stall.StallChecks.test_drive) ... ok
test_first_cart_lift (verify_stall.StallChecks.test_first_cart_lift) ... ok
test_generators (verify_stall.StallChecks.test_generators) ... ok
test_late_problem_request (verify_stall.StallChecks.test_late_problem_request) ... ok
test_premises (verify_stall.StallChecks.test_premises) ... ok
test_quiet_and_unfinished (verify_stall.StallChecks.test_quiet_and_unfinished) ... ok
test_receipts (verify_stall.StallChecks.test_receipts) ... ok
test_reduced (verify_stall.StallChecks.test_reduced) ... ok
test_scope (verify_stall.StallChecks.test_scope) ... ok
test_coverage (verify_statistics.StatisticsChecks.test_coverage) ... ok
test_damaged_summary (verify_statistics.StatisticsChecks.test_damaged_summary) ... ok
test_distribution (verify_statistics.StatisticsChecks.test_distribution) ... ok
test_floor_and_stack (verify_statistics.StatisticsChecks.test_floor_and_stack) ... ok
test_gates_retain_failures (verify_statistics.StatisticsChecks.test_gates_retain_failures) ... ok
test_hand_pairs (verify_statistics.StatisticsChecks.test_hand_pairs) ... ok
test_input_errors (verify_statistics.StatisticsChecks.test_input_errors) ... ok
test_locked_contrasts (verify_statistics.StatisticsChecks.test_locked_contrasts) ... ok
test_pallet_costs_and_individual_limit (verify_statistics.StatisticsChecks.test_pallet_costs_and_individual_limit) ... ok
test_proposal_duplicates (verify_statistics.StatisticsChecks.test_proposal_duplicates) ... ok
test_registration (verify_statistics.StatisticsChecks.test_registration) ... ok
test_report_faults (verify_statistics.StatisticsChecks.test_report_faults) ... ok
test_supply_clusters (verify_statistics.StatisticsChecks.test_supply_clusters) ... ok
test_two_repair_populations (verify_statistics.StatisticsChecks.test_two_repair_populations) ... ok
test_unequal_neighbors (verify_statistics.StatisticsChecks.test_unequal_neighbors) ... ok
test_unique_destinations (verify_statistics.StatisticsChecks.test_unique_destinations) ... ok
test_weighted_sampling (verify_statistics.StatisticsChecks.test_weighted_sampling) ... ok
test_blocks (verify_stress.StressChecks.test_blocks) ... ok
test_cancelled_place (verify_stress.StressChecks.test_cancelled_place) ... ok
test_design (verify_stress.StressChecks.test_design) ... ok
test_distance_inputs (verify_stress.StressChecks.test_distance_inputs) ... ok
test_distance_rechecks (verify_stress.StressChecks.test_distance_rechecks) ... ok
test_exact_store (verify_stress.StressChecks.test_exact_store) ... ok
test_final_step (verify_stress.StressChecks.test_final_step) ... ok
test_interrupted_chain (verify_stress.StressChecks.test_interrupted_chain) ... ok
test_minimal_controls (verify_stress.StressChecks.test_minimal_controls) ... ok
test_motion_repeated (verify_stress.StressChecks.test_motion_repeated) ... ok
test_new_cases (verify_stress.StressChecks.test_new_cases) ... ok
test_perturbations (verify_stress.StressChecks.test_perturbations) ... ok
test_prefix_guard (verify_stress.StressChecks.test_prefix_guard) ... ok
test_preserved_controls (verify_stress.StressChecks.test_preserved_controls) ... ok
test_projection (verify_stress.StressChecks.test_projection) ... ok
test_projection_guard (verify_stress.StressChecks.test_projection_guard) ... ok
test_proposal_identity (verify_stress.StressChecks.test_proposal_identity) ... ok
test_receipts (verify_stress.StressChecks.test_receipts) ... ok
test_roster (verify_stress.StressChecks.test_roster) ... ok
test_scope (verify_stress.StressChecks.test_scope) ... ok
test_strict_parent (verify_stress.StressChecks.test_strict_parent) ... ok
test_terminal_evidence (verify_stress.StressChecks.test_terminal_evidence) ... ok
test_tie_order (verify_stress.StressChecks.test_tie_order) ... ok
test_trace (verify_stress.StressChecks.test_trace) ... ok
test_controls (verify_supply.SupplyChecks.test_controls) ... ok
test_deadlines (verify_supply.SupplyChecks.test_deadlines) ... ok
test_physics (verify_supply.SupplyChecks.test_physics) ... ok
test_queue (verify_supply.SupplyChecks.test_queue) ... ok
test_scope (verify_supply.SupplyChecks.test_scope) ... ok
test_small (verify_supply.SupplyChecks.test_small) ... ok
test_reference_traffic (verify_traffic.TrafficChecks.test_reference_traffic) ... ok
test_route_priorities (verify_traffic.TrafficChecks.test_route_priorities) ... ok
test_stop_rules (verify_traffic.TrafficChecks.test_stop_rules) ... ok
test_traffic_boundaries (verify_traffic.TrafficChecks.test_traffic_boundaries) ... ok
test_traffic_cli (verify_traffic.TrafficChecks.test_traffic_cli) ... ok
test_traffic_damage (verify_traffic.TrafficChecks.test_traffic_damage) ... ok
test_traffic_tracks (verify_traffic.TrafficChecks.test_traffic_tracks) ... ok
test_external_input (verify_two_arms.TwoArmChecks.test_external_input) ... ok
test_grid_and_inventory (verify_two_arms.TwoArmChecks.test_grid_and_inventory) ... ok
test_reject_wrong_evidence (verify_two_arms.TwoArmChecks.test_reject_wrong_evidence) ... ok
test_reject_wrong_input (verify_two_arms.TwoArmChecks.test_reject_wrong_input) ... ok
test_scan_and_load_boundaries (verify_two_arms.TwoArmChecks.test_scan_and_load_boundaries) ... ok
test_two_arm_fixtures (verify_two_arms.TwoArmChecks.test_two_arm_fixtures) ... ok
test_two_arm_scope (verify_two_arms.TwoArmChecks.test_two_arm_scope) ... ok
test_log_edits (verify_warehouse.WarehouseChecks.test_log_edits) ... ok
test_prescribed_sequence (verify_warehouse.WarehouseChecks.test_prescribed_sequence) ... ok
test_warehouse_boundaries (verify_warehouse.WarehouseChecks.test_warehouse_boundaries) ... ok
test_warehouse_examples (verify_warehouse.WarehouseChecks.test_warehouse_examples) ... ok
test_warehouse_exchange (verify_warehouse.WarehouseChecks.test_warehouse_exchange) ... ok
test_warehouse_grid (verify_warehouse.WarehouseChecks.test_warehouse_grid) ... ok
test_warehouse_scope (verify_warehouse.WarehouseChecks.test_warehouse_scope) ... ok
test_warehouse_truck_capacity (verify_warehouse.WarehouseChecks.test_warehouse_truck_capacity) ... ok
test_curve_and_rejection (verify_weak_spots.WeakSpotChecks.test_curve_and_rejection) ... ok
test_damage (verify_weak_spots.WeakSpotChecks.test_damage) ... ok
test_earlier_physical_return (verify_weak_spots.WeakSpotChecks.test_earlier_physical_return) ... ok
test_frozen_physics_and_reduction (verify_weak_spots.WeakSpotChecks.test_frozen_physics_and_reduction) ... ok
test_justification (verify_weak_spots.WeakSpotChecks.test_justification) ... ok
test_last_shipment_is_supplemental (verify_weak_spots.WeakSpotChecks.test_last_shipment_is_supplemental) ... ok
test_registration (verify_weak_spots.WeakSpotChecks.test_registration) ... ok
test_severity (verify_weak_spots.WeakSpotChecks.test_severity) ... ok
test_three_panels (verify_weak_spots.WeakSpotChecks.test_three_panels) ... ok
test_thresholds (verify_weak_spots.WeakSpotChecks.test_thresholds) ... ok
test_unchanged_timing_alerts (verify_weak_spots.WeakSpotChecks.test_unchanged_timing_alerts) ... ok
test_wrong_grade_and_type (verify_weak_spots.WeakSpotChecks.test_wrong_grade_and_type) ... ok

----------------------------------------------------------------------
Ran 431 tests in 578.680s

OK
Text-level checks only. MATLAB was not executed.
wall_s=579.301
exit 0
```

```text
$ python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
codeVersion stored=v17 bundle=v17
computeVersion stored=c16c8e1c655ad2e38 bundle=c16c8e1c655ad2e38
frameworkVersion stored=fb74aeca1d133477c bundle=fb74aeca1d133477c
matlabVersion stored=25.1.0.2943329 (R2025a) bundle=25.1.0.2943329 (R2025a)
platform stored=PCWIN64 bundle=PCWIN64
codeZipSha256 stored=921d6f766581f311ad654eb91a92ce3c378ed71296259c0bec304784642d6ec7 bundle=921d6f766581f311ad654eb91a92ce3c378ed71296259c0bec304784642d6ec7
resultBundleSha256 stored=336c5489b34aeb40fca5cbf5a9590b267748ddd627febf796ae33c37879e4a11 bundle=336c5489b34aeb40fca5cbf5a9590b267748ddd627febf796ae33c37879e4a11
dataSha256 stored=6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc bundle=6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc
frozenSha256 stored=494d496207966693373e7ee7c3529e8649e1fbfe936e28693431cb4225c78960 bundle=494d496207966693373e7ee7c3529e8649e1fbfe936e28693431cb4225c78960
csvSha256 stored=5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a bundle=5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a
Reproduced all four comparisons and gate conditions for 200 orders.
wall_s=3.888
exit 0
```

```text
$ python -B tools/recall_report.py --compare dist/T2_v29_S7_local_results.zip
codeVersion stored=v29 bundle=v29
computeVersion stored=c1709230b687edfeb bundle=c1709230b687edfeb
frameworkVersion stored=fb74aeca1d133477c bundle=fb74aeca1d133477c
matlabVersion stored=25.1.0.2943329 (R2025a) bundle=25.1.0.2943329 (R2025a)
platform stored=PCWIN64 bundle=PCWIN64
codeZipSha256 stored=a390e749220ba78650228325088e600d7cadb101d66c6f689e7ad379f69423c3 bundle=a390e749220ba78650228325088e600d7cadb101d66c6f689e7ad379f69423c3
resultBundleSha256 stored=33d01c3f8dfcde211397a597a149021a28f638cb5add99942193426bf218a2d5 bundle=33d01c3f8dfcde211397a597a149021a28f638cb5add99942193426bf218a2d5
dataSha256 stored=6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc bundle=6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc
frozenSha256 stored=494d496207966693373e7ee7c3529e8649e1fbfe936e28693431cb4225c78960 bundle=494d496207966693373e7ee7c3529e8649e1fbfe936e28693431cb4225c78960
gateCsvSha256 stored=5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a bundle=5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a
Reproduced 6 controls, 20 scenarios, layouts, motion sequences and all four conditions.
Preliminary local gate 2: qualified
{"collisions": 0, "unstable": 0, "mismatches": 0, "done": [7, 7, 6], "conditions": [true, true, true, true], "qualified": true}
wall_s=178.654
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=4.296
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.648
exit 0
```

```text
$ python -B tools/reference_traffic.py
small-traffic events=34 jobs=8 extraS=0 reroutes=0
rejected-traffic events=66 jobs=16 extraS=25 reroutes=0
shelves-traffic events=204 jobs=56 extraS=180 reroutes=0
busy-traffic events=729 jobs=232 extraS=882 reroutes=0
stops events=237 jobs=66 extraS=701 reroutes=10
Reproduced five warehouses and twenty traffic jams.
wall_s=1.924
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.257
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.491
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.193
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.381
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.138
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.19
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.082
exit 0
```

```text
$ python -B tools/reference_flow_gate.py
Gate 3 synthetic controls match (5 scenarios).
wall_s=0.593
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=3.008
gate 02 events=2494 jobs=489 seconds=2.139
gate 03 events=2613 jobs=513 seconds=4.076
gate 04 events=2900 jobs=570 seconds=8.175
gate 05 events=2958 jobs=580 seconds=6.636
gate 06 events=2537 jobs=498 seconds=3.970
gate 07 events=2318 jobs=455 seconds=5.114
gate 08 events=2417 jobs=472 seconds=5.384
gate 09 events=3240 jobs=636 seconds=10.814
gate 10 events=3178 jobs=626 seconds=15.464
gate 11 events=2722 jobs=536 seconds=11.816
gate 12 events=2440 jobs=478 seconds=7.633
gate 13 events=2526 jobs=494 seconds=6.009
gate 14 events=2797 jobs=549 seconds=7.979
gate 15 events=2770 jobs=542 seconds=43.116
gate 16 events=2758 jobs=539 seconds=20.180
gate 17 events=2296 jobs=449 seconds=6.883
gate 18 events=1832 jobs=356 seconds=2.971
gate 19 events=2301 jobs=448 seconds=14.539
gate 20 events=2733 jobs=532 seconds=7.079
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=59.004
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.35
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.606
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.377
exit 0
```

```text
$ python -B tools/reference_oversize.py
15 synthetic oversize examples reproduced.
wall_s=0.124
exit 0
```

```text
$ python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
Matched 2000 synthetic histories and 10 synthetic report groups. {'items': 19960, 'events': 221069, 'legs': 57567, 'diverted': 622, 'braking': 210, 'returned': 11314, 'sent': 5805, 'rejected': 2841, 'late': 3382}
Synthetic report identical
wall_s=4.441
exit 0
```

```text
$ python -B tools/reference_priority.py
Six service-class controls matched.
wall_s=0.466
exit 0
```

```text
$ python -B tools/priority_report.py --compare out/autopilot/v38-ref out/autopilot/v38-off out/autopilot/v38-on
Local pilot pairs 20 failed runs 0
{'mode': 'stock', 'group': 'urgent', 'count': 10, 'earlier': 9, 'same': 1, 'later': 0, 'missing': 0, 'savedS': 16200, 'delayedS': 0, 'netSavedS': 16200}
{'mode': 'stock', 'group': 'other', 'count': 40, 'earlier': 10, 'same': 13, 'later': 17, 'missing': 0, 'savedS': 18000, 'delayedS': 30600, 'netSavedS': -12600}
{'mode': 'through', 'group': 'urgent', 'count': 10, 'earlier': 0, 'same': 10, 'later': 0, 'missing': 0, 'savedS': 0, 'delayedS': 0, 'netSavedS': 0}
{'mode': 'through', 'group': 'other', 'count': 40, 'earlier': 1, 'same': 39, 'later': 0, 'missing': 0, 'savedS': 1800, 'delayedS': 0, 'netSavedS': 1800}
{'mode': 'both', 'group': 'urgent', 'count': 20, 'earlier': 9, 'same': 11, 'later': 0, 'missing': 0, 'savedS': 16200, 'delayedS': 0, 'netSavedS': 16200}
{'mode': 'both', 'group': 'other', 'count': 80, 'earlier': 11, 'same': 52, 'later': 17, 'missing': 0, 'savedS': 19800, 'delayedS': 30600, 'netSavedS': -10800}
wall_s=0.321
exit 0
```

```text
$ python -B tools/reference_cart.py
Express controls matched. Loaded and empty minima and corner radius (15, 17, 1741.4074767267998)
wall_s=0.718
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.31
exit 0
```

```text
$ python -B tools/reference_changes.py
Order-change controls match.
wall_s=0.638
exit 0
```

```text
$ python -B tools/reference_faults.py
Fault controls matched.
wall_s=0.545
exit 0
```

```text
$ python -B tools/reference_battery.py
Battery controls matched.
wall_s=0.341
exit 0
```

```text
$ python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
Battery pilot runs 80 failed 0
| full | 20 | 144000 | 144000 | 3409 | 0 | 27323 | 43700 | 20 |
| half | 20 | 144000 | 144000 | 3549 | 0 | 226506 | 21265 | 20 |
| thirty | 20 | 144000 | 144000 | 3549 | 0 | 295777 | 11905 | 20 |
| mixed | 20 | 149400 | 149400 | 3417 | 44 | 253115 | 4680 | 20 |
wall_s=0.432
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.503
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.054
exit 0
```

```text
$ python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
Supply pilot 60 failed 0
[{'method': 'fixed', 'earlier': 0, 'equal': 20, 'later': 0, 'lastPlaceS': 115454, 'waitS': 41115, 'emptyS': 160018, 'negotiations': 0, 'medianUs': 0, 'maxUs': 0}, {'method': 'oneway', 'earlier': 14, 'equal': 0, 'later': 6, 'lastPlaceS': 113923, 'waitS': 33764, 'emptyS': 160287, 'negotiations': 4712, 'medianUs': 3239.5, 'maxUs': 70322}, {'method': 'twoway', 'earlier': 16, 'equal': 0, 'later': 4, 'lastPlaceS': 113344, 'waitS': 31711, 'emptyS': 158354, 'negotiations': 4712, 'medianUs': 3805.0, 'maxUs': 21086}]
wall_s=0.656
exit 0
```

```text
$ python -B tools/reference_stall.py
Matched 11 stress controls and 50 reduced opposed examples.
wall_s=2.582
exit 0
```

```text
$ python -B tools/stall_report.py --compare out/autopilot/v44-set2 out/autopilot/v44-directed2 out/autopilot/v44-selected2.jsonl out/autopilot/v44-observed.jsonl
Matched 2200 {'exchanges': 69, 'events': 208939, 'jobs': 34534, 'side': 732, 'reciprocal': 250, 'ticks': 173779, 'calls': 323, 'requests': 2061}
mixed 10000 4000 0 129 152
tight 3000 4000 0 60 78
blocked 3000 4000 0 60 60
recall 2000 4000 0 60 60
low 1000 4000 0 14 21
opposed 1000 4000 1340 60 60
large 200 4000 0 17 20
wall_s=14.911
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=1.579
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 3.523
gate a02_fixed 2448 481 0 3.722
gate a03_oneway 2448 480 0 4.727
gate a02_twoway 2454 483 0 4.834
gate a03_twoway 2448 480 0 1.58
gate a02_oneway 2456 483 0 5.22
gate a01_fixed 2601 510 0 5.318
gate a01_twoway 2601 510 0 6.574
gate a01_oneway 2601 510 0 6.753
gate a04_fixed 2166 425 0 4.09
gate a04_oneway 2166 425 0 5.008
gate a04_twoway 2170 426 0 4.923
gate a06_fixed 2332 459 0 5.48
gate a05_fixed 2891 568 0 7.764
gate a06_oneway 2328 458 0 6.545
gate a06_twoway 2327 457 0 6.381
gate a05_oneway 2891 568 0 9.157
gate a05_twoway 2891 568 0 9.197
gate a07_fixed 2790 546 0 7.589
gate a07_oneway 2788 546 0 8.829
gate a09_fixed 2683 524 1 5.332
gate a07_twoway 2788 546 0 8.817
gate a08_fixed 2225 434 1 8.765
gate a08_oneway 2227 435 1 9.33
gate a08_twoway 2227 435 1 9.232
gate b03 2456 481 0 0.957
gate a10_fixed 2575 505 0 5.95
gate a10_oneway 2577 505 0 6.972
gate a09_oneway 2683 524 1 12.395
gate b02 2602 510 0 4.881
gate a10_twoway 2570 503 0 6.995
gate b01 2595 509 0 6.963
gate a09_twoway 2683 524 1 12.411
gate b04 2699 530 0 5.48
gate b05 2461 486 0 5.384
gate b07 2160 425 0 3.83
gate b06 2165 424 0 4.942
gate b08 2641 518 0 5.524
gate b10 2379 466 0 4.571
gate b12 2563 503 0 3.458
gate b11 2335 460 0 5.277
gate b14 2257 442 0 4.559
gate b09 2873 565 0 7.464
gate b15 2197 429 2 4.03
gate b16 2232 437 0 2.902
gate b13 2378 444 0 6.616
gate b17 2695 529 0 4.756
gate b18 2447 480 0 4.837
gate b20 1302 231 0 3.053
gate b19 2573 503 0 7.118
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=52.875
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=3.307
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
repeat a03_fixed 2448 480 0 3.395
repeat a02_fixed 2460 484 0 3.737
repeat a03_oneway 2448 480 0 4.603
repeat a03_twoway 2448 480 0 1.617
repeat a02_twoway 2460 484 0 5.051
repeat a02_oneway 2460 484 0 5.188
repeat a01_fixed 2601 510 0 5.224
repeat a01_twoway 2601 510 0 6.442
repeat a01_oneway 2601 510 0 6.609
repeat a04_fixed 2170 426 0 4.104
repeat a04_oneway 2162 424 0 4.862
repeat a04_twoway 2162 424 0 4.822
repeat a06_fixed 2343 459 1 5.839
repeat a05_fixed 2891 568 0 7.771
repeat a06_oneway 2332 458 0 6.664
repeat a05_twoway 2891 568 0 9.07
repeat a05_oneway 2891 568 0 9.148
repeat a06_twoway 2344 459 1 6.783
repeat a07_fixed 2786 546 0 7.524
repeat a08_fixed 2227 435 1 4.996
repeat a07_oneway 2786 546 0 8.851
repeat a08_oneway 2230 436 1 5.882
repeat a08_twoway 2226 436 1 5.748
repeat b01 2597 509 0 0.406
repeat a07_twoway 2786 546 0 8.642
repeat a10_fixed 2588 507 1 6.089
repeat b02 2602 510 0 4.771
repeat a10_oneway 2584 507 0 7.202
repeat b03 2465 483 0 5.365
repeat a10_twoway 2584 507 0 7.205
repeat b04 2698 530 0 5.543
repeat b09 2881 567 0 0.395
repeat b07 2166 425 0 3.864
repeat b06 2169 425 0 4.471
repeat b05 2461 486 0 5.402
repeat b11 2330 458 0 1.023
repeat a09_fixed 2685 524 1 17.408
repeat b08 2638 517 0 5.647
repeat a09_oneway 2683 524 1 18.42
repeat b17 2697 529 0 1.017
repeat b10 2375 465 0 4.873
repeat b16 2241 437 0 2.936
repeat a09_twoway 2683 524 1 18.36
repeat b12 2571 505 0 5.183
repeat b14 2261 443 0 4.822
repeat b19 2574 504 0 2.159
repeat b20 1330 236 0 2.256
repeat b18 2458 482 0 4.258
repeat b13 2334 433 0 9.858
repeat b15 2192 428 1 11.809
Rebuilt all 50 S10 controls, qualified True failed []
wall_s=54.287
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
S10 v45 cfcff680e49e8b682 reports=identical qualified=True failed=[]
wall_s=3.364
exit 0
```

```text
$ python -B tools/reference_pallet.py
pilot E1/E2 uniform, enumeration, sampling and capacity controls matched.
wall_s=0.311
exit 0
```

```text
$ python -B tools/reference_repair.py
pilot repair motion and stability examples matched.
wall_s=1.955
exit 0
```

```text
$ python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
pilot 10 files, E1/E2 50 orders each with four rates, E4 {'scenarios': 297, 'missing': 3, 'independent': 100, 'singleRemovals': 2357, 'independentRemovals': 100, 'disagreements': 73, 'kinds': {'4': 50, '5': 50, '6': 50, '1': 49, '2': 49, '3': 49}, 'restoreFailures': {'0': 59, '1': 232, '2': 6}, 'rebuild': {'automatic': 73, 'moves': 4607, 'seconds': 69670.79058783219, 'added': 2, 'minMargin': 5}, 'restore': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}, 'local': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}}
wall_s=23.254
exit 0
```

```text
$ python -B tools/reference_jitter.py
Physical feed prefix, timed pickup and drop and common-carton controls matched.
wall_s=0.406
exit 0
```

```text
$ python -B tools/reference_flow_experiments.py
pilot E3 settings, E5 levels, E8 windows and synthetic controls matched.
wall_s=0.309
exit 0
```

```text
$ python -B tools/flow_pilot_report.py --compare out/autopilot/v47-controls
pilot S14 {'ok': 1080, 'reproduced': 1080, 'events': 3353528, 'jobs': 507439, 'delays': 930354}
pilot S15 {'ok': 280, 'reproduced': 94, 'events': 669455, 'jobs': 131298, 'delays': 0}
pilot S16 {'ok': 220, 'reproduced': 80, 'events': 526281, 'jobs': 103242, 'delays': 0}
pilot checked 360 E3 triplets, 280 E5 observations and 210 E8 slots
wall_s=58.179
exit 0
```

```text
$ python -B tools/reference_execution.py
Four synthetic floor schedules and eight grant tables matched.
wall_s=0.319
exit 0
```

```text
$ python -B tools/warehouse_model_report.py --compare
E7 s01 63 60 [36001, 36001] clearance mm 113.8253636405585
E7 s02 378 514 [36001, 36001] clearance mm 101.62513674910801
E7 s03 1130 1739 [36001, 36001] clearance mm 93.29803251854929
E7 s04 2148 3617 [36001, 36001] clearance mm 94.47492171490313
E7 g02 21036 38504 [174534, 174611] clearance mm 90.77078773805974
E7 g05 26509 46148 [263013, 263090] clearance mm 97.97276464355565
E7 g17 19188 35296 [160002, 160079] clearance mm 88.19720900851802
All recorded profiles and precedence graphs matched {'samples': 1483337, 'near': 2400, 'trials': 14, 'cartons': 1604, 'decks': 98}
wall_s=18.655
exit 0
```

```text
$ python -B tools/reference_scenarios.py
random 60 invalid [(5, 'overlap'), (12, 'overlap'), (16, 'overlap'), (19, 'overlap'), (21, 'overlap'), (37, 'overlap'), (46, 'fleet'), (52, 'overlap'), (57, 'overlap')]
rule 60 invalid []
ai 60 invalid []
wall_s=0.281
exit 0
```

```text
$ python -B tools/reference_weak_spots.py
Weak-spot schema, hand projection and 46 reduced duration controls matched.
wall_s=2.5
exit 0
```

```text
$ python -B tools/weak_spot_report.py --compare
before ced9bba4ef0606cf6 180 attempts, 46 distinct groups. {'events': 38898, 'jobs': 6409, 'compared': 342, 'valid': 171, 'rejected': 9}
random invalid 9 first 1 L0-L4 [29, 22, 0, 0, 0] unique L1-L4 [21, 0, 0, 0]
rule invalid 0 first 5 L0-L4 [49, 11, 0, 0, 0] unique L1-L4 [10, 0, 0, 0]
ai invalid 0 first 13 L0-L4 [44, 16, 0, 0, 0] unique L1-L4 [16, 0, 0, 0]
after ced9bba4ef0606cf6 180 attempts, 46 distinct groups. {'events': 38898, 'jobs': 6409, 'compared': 342, 'valid': 171, 'rejected': 9}
random invalid 9 first 1 L0-L4 [29, 22, 0, 0, 0] unique L1-L4 [21, 0, 0, 0]
rule invalid 0 first 5 L0-L4 [49, 11, 0, 0, 0] unique L1-L4 [10, 0, 0, 0]
ai invalid 0 first 13 L0-L4 [44, 16, 0, 0, 0] unique L1-L4 [16, 0, 0, 0]
Reductions {'events': 3215, 'jobs': 402, 'compared': 92, 'valid': 46, 'attempts': 2251, 'final': 271, 'deletions': 352, 'searchExceptions': 0}
wall_s=2.034
exit 0
```

```text
$ python -B tools/reference_statistics.py
Five synthetic paired controls, three interval methods and 10000 replicates matched.
wall_s=0.281
exit 0
```

```text
$ python -B tools/reference_figures.py
Recomputed 12 figure datasets with 923 rows
E2 n 50 mean difference -0.13460560988244 interval selection undecided
E3 n 10 mean difference -9.03333333333344 interval selection undecided
E4 n 22 mean difference -389.20128075872725 interval selection undecided
wall_s=0.78
exit 0
```

```text
$ python -B tools/interval_report.py --compare
Matched 24000 samples, 72000 intervals and all 36 tail tallies. Max absolute discrepancy 8.554268404736831e-14
wall_s=1.932
exit 0
```

```text
$ python -B tools/figure_report.py --compare
01_floor 35 rows 256 colors 51 text objects
02_erc 3 rows 256 colors 30 text objects
03_e1_sampling 476 rows 256 colors 31 text objects
04_e2_tradeoff 80 rows 256 colors 61 text objects
05_e2_differences 50 rows 256 colors 45 text objects
06_e3_supply 36 rows 256 colors 66 text objects
07_e4_repair 9 rows 256 colors 56 text objects
08_e5_stress 28 rows 256 colors 76 text objects
09_e8_recall 7 rows 256 colors 36 text objects
10_e6_discovery 180 rows 256 colors 33 text objects
11_e7_timing 14 rows 256 colors 65 text objects
12_gates 5 rows 256 colors 27 text objects
270 visible number and caption checks matched.
Read back 12 PNGs and SVGs, 577 labels. README and linked pilot page match 19 CSV claims. Max numeric error 1.8189894035458565e-12
wall_s=2.294
exit 0
```

```text
$ python -B tools/make_tables.py --compare
README and linked pilot claims matched 19
Matched all figure data, maximum absolute difference 1.8189894035458565e-12
Verified 5 Markdown files in pilot mode.
wall_s=1.924
exit 0
```

```text
$ python -B tools/reference_ci.py
Ten partition examples including the 256-worker boundary matched.
wall_s=0.127
exit 0
```

```text
$ python -B tools/ci_workflows.py --compare
Verified 6 manual templates, 49 independent Python entries, 84 artifact uploads in the plan. Historical payload estimate 41467673 budget 126975538 bytes.
wall_s=0.138
exit 0
```

```text
$ python -B tools/ci_inputs.py --compare
Verified local historical MATLAB source trees and computation digests {'s9': 187, 's10-first': 293, 's10-repeat': 294, 's14': 344, 's15': 344, 's16': 344, 's17': 367, 's18': 387}
wall_s=1.201
exit 0
```

```text
$ python -B tools/compare_platforms.py --compare
s6 {"checkpoints": 201, "compute": "c16c8e1c655ad2e38", "continuous": 5828, "exact": 15820, "hostTimings": 3400, "maxAbsolute": 0, "sameHostLabel": true, "stage": "S6"}
s7 {"checkpoints": 27, "compute": "c1709230b687edfeb", "continuous": 30776, "exact": 23244, "hostTimings": 52, "maxAbsolute": 0, "sameHostLabel": true, "stage": "S7"}
s9 {"checkpoints": 21, "compute": "c3b1eaf4a9f9d47c8", "continuous": 7862, "exact": 97281, "hostTimings": 20, "maxAbsolute": 0, "sameHostLabel": true, "stage": "S9"}
s10-first {"checkpoints": 51, "compute": "cb80caf56a5ecc870", "continuous": 1998, "exact": 242881, "hostTimings": 0, "maxAbsolute": 0, "sameHostLabel": true, "stage": "S10"}
s10-repeat {"checkpoints": 51, "compute": "cfcff680e49e8b682", "continuous": 5417, "exact": 244504, "hostTimings": 0, "maxAbsolute": 0, "sameHostLabel": true, "stage": "S10"}
Same-host packaging checks only. No other platform was run.
wall_s=0.92
exit 0
```

```text
$ python -B tools/rehearse_ci.py --compare
Rehearsal 20261230-043610-478464-JST v57 Python steps 49 S1 tests 632 local status ERROR S1 complete False hosted False
Read back five archived decisions, including the failed B06 and the separate repeat.
wall_s=9.859
exit 0
```

```text
$ python -B tools/scan_release.py --compare
{"checkoutMaximumBytes": 128360, "checkoutPaths": 990, "codeFiles": 676, "head": "c59d1c1eead96fceec58fad536eefc34b8fa037d", "identities": {"affectedCommits": 8, "authorEmailFields": 6, "bothOther": 6, "commits": 151, "commitsWithEmail": 6, "committerEmailFields": 6, "identityFields": 14, "noreplyOnlyCommits": 143, "otherAuthor": 8, "otherCommitter": 6, "otherNonDomainFields": 2, "reachableAffected": 8, "reachableCommits": 148, "reflogOnlyCommits": 3, "uniqueNonNoreplyEmails": 1, "uniqueOtherIdentities": 2}, "limitPerSection": 120, "limitations": "Paths and matching values are masked where sensitive. The scan cannot determine authorship, rights or absence of secrets.", "maximumBytes": 130896, "scope": "Checkout plus every commit reachable from local refs and reflogs", "totals": {"checkout": {"code_provenance_review": 1, "possible_raw_excerpt": 32, "raw_carton_object": 470}, "historicalBlobs": {"code_provenance_review": 1, "possible_raw_excerpt": 81, "raw_carton_object": 578}}, "trees": 149, "uniqueBlobs": 3045, "unreadObjects": 0}
Read-only inventory. Counts need manual review. No publication decision.
wall_s=13.887
exit 0
```

```text
$ python -B tools/reference_release.py
walkthrough.json 16971 bec57be3fab7a424e3ee09b87aa529965cccc81c0d8251975d21d599f3070cf1
walkthrough_b20.json 27647 af7a072cb1667086ff27dabe3c2f8586c2841850f99adbd451d4bd478e70061e
fixed 82 14 221 978
twoway 82 14 219 976
Workcell ticks 16966 turns [-180, -180, 180] grip [3.376, 17.024, 24.928] release [11.338000000000001, 21.074, 30.8]
Rack duration, pick and place (59.624090965769774, [5.671287739784599, 39.07238701523697], [23.66578997724966, 53.94099754227159])
Synthetic walkthroughs matched, including all B20 events.
wall_s=1.28
exit 0
```

```text
$ python -B tools/release_report.py --compare
Aisle seconds 3601 vehicle occupancy differences vs old overlay 265
overview 3600 frames 119.9998667 s 26390494 bytes 98357d14e9f1ba6b06284bef623bb0cc0d0205f5428f64b3238d845669d7c731
cell 720 frames 23.9999667 s 5616574 bytes e87e11c1f3298d71e595c996cb4929281566b7733b8d7ca2ea98543644769c6a
rack 895 frames 29.8333000 s 9707611 bytes 45d3f28dd1ab9763f420309499d4c75c88e37759496dc7d862f9c736b97be24c
timing 900 frames 29.9999667 s 6192638 bytes d57790875da8d9cc24f9fa69457b739d1c4865e235b453ef9e1a049465a4f6b6
aisle 720 frames 23.9999667 s 2700687 bytes 40308638789ab451f62fcb53a9dc507c29e42e61a452fc0fc6691bfe14a1f453
cart 720 frames 23.9999667 s 2858240 bytes 229c2c70e16fb202a48c8383bcbae75b25d94231667ee7fa2d5eaed20617f96d
H.264 only, 1920 x 1080, 30 fps nominal. 7555 frames 85 source samples 53466244 bytes. Decoder receipts and local inventory match.
wall_s=1.036
exit 0
```

```text
$ python -B tools/reference_stress.py
Verified 5 original and reduced pairs after repair.
Checked 10 synthetic histories and the expanded design.
Base 202000 directed 28000 panel 2200
wall_s=0.661
exit 0
```

```text
$ python -B tools/stress_witness.py --compare out/autopilot/v53-timing.jsonl out/autopilot/v53-witness.jsonl
Targeted 1000 distinct interruption inputs 1000 {'retry': 208, 'Sort': 837, 'route': 792, 'Drop': 163} {'exchanges': 0, 'events': 84497, 'jobs': 12625, 'side': 0, 'reciprocal': 0, 'ticks': 78429, 'calls': 0, 'requests': 1000}
wall_s=4.97
exit 0
```

```text
$ python -B tools/stress_report.py --compare
mixed 100000 4000 verified
tight 30000 4000 verified
blocked 30000 4000 verified
recall 20000 4000 verified
low 10000 4000 verified
opposed 10000 4000 verified
large 2000 4000 verified
Pre-change census {'sha256': 'a4a087f77b9b4b2bcbe4d03e43ae34a89ba12c1f5584f72c4222463639fcc6e3', 'count': 202000, 'unchanged': 201995, 'limits': [9070, 16246, 22777, 99652], 'emptyReturn': [24559], 'deletionAttempts': 132, 'finalNeighbors': 64}
Verified 2200 {'exchanges': 56, 'events': 212816, 'jobs': 35754, 'side': 690, 'reciprocal': 250, 'ticks': 177027, 'calls': 360, 'requests': 2048} distinct inputs 227228
Peak ['tight', 11, 77] 96
mixed base 100000 directed 4000 stalls 0 accepted 1
tight base 30000 directed 4000 stalls 0 accepted 7
blocked base 30000 directed 4000 stalls 0 accepted 0
recall base 20000 directed 4000 stalls 0 accepted 0
low base 10000 directed 4000 stalls 0 accepted 24
opposed base 10000 directed 4000 stalls 0 accepted 0
large base 2000 directed 4000 stalls 0 accepted 25
wall_s=281.86
exit 0
```

```text
$ python -B tools/reference_capacity.py
pilot capacity design 150 settings in ten groups. Synthetic controls agree.
wall_s=0.414
exit 0
```

```text
$ python -B tools/capacity_report.py --compare
pilot replay tuning 250
pilot replay tuning 500
pilot replay tuning 750
pilot replay tuning 1000
pilot replay tuning 1250
pilot replay tuning 1500
pilot tuning {'trials': 1500, 'events': 3596263, 'jobs': 705009, 'rackOperations': 699611, 'held': 0, 'anchors': 10} paired trace digest 17bc04ae417e4b0a2cdf0e7112f71627d1da3dad971989e325b83aa8b4b6143e
pilot capacity_pilot.csv 19797 586685297d53e96c01e6a9b2872b40024fccdbff9b818b1619feef5bf0e95436
pilot capacity_pilot.svg 68360 bbc3e39ba3e18acc640c6f516c600848e686e6cce7207c301d57d26f22889651
pilot fleet {'pairs': 300, 'end': 2538, 'seal': 2580.3166666666666, 'late': 0, 'gain': 287, 'same': 13, 'loss': 0, 'low': 0, 'high': 5400}
pilot feeds {'pairs': 300, 'end': 1344, 'seal': 1360.9833333333333, 'late': 0, 'gain': 204, 'same': 96, 'loss': 0, 'low': 0, 'high': 3600}
pilot rack {'pairs': 250, 'end': 583.2, 'seal': 666.944, 'late': 0, 'gain': 81, 'same': 169, 'loss': 0, 'low': 0, 'high': 1800}
wall_s=28.659
exit 0
```

```text
$ python -B tools/reference_orbit.py
13 independent synthetic keyframes with all 8 rack poses. No video generated.
wall_s=0.382
exit 0
```

```text
$ python -B tools/orbit_report.py --compare
Camera envelope [220.055, 146.931, 1699.945, 966.762]
Orbit {'frames': 1080, 'angleChanges': 840, 'stopped': 450, 'trips': 6670, 'heldSamples': 4866, 'cartons': 69070} max joint error 4.1808e-12 max carton step mm 259.797
No sampled carton overlap. Motion digest 80a8708f053a3415a56d0ac81252236158e1dced8bf663d29c8db11c2129818e
MATLAB 3D synthetic source, silent H.264, 1920 x 1080, 30 fps, 35.99993 s
144467288 bytes 84cc7d3c2e857e3c7cc559fe0a8e10cf7cd0456e441b4c18174abf512646522f 18 decoded samples
wall_s=1.03
exit 0
```

```text
$ python -B tools/reference_speed.py
Single-carton hand checks: 24
wall_s=0.196
exit 0
```

```text
$ python -B tools/reference_properties.py
Four hand scenarios, five comparisons, one working-slot counterexample and five seeded pairs matched.
rename {'cases': 200, 'literal': 200, 'predicted': 200, 'oldEvents': 9368, 'newEvents': 9368, 'oldJobs': 1485, 'newJobs': 1485, 'lateBefore': 19754, 'lateAfter': 19754, 'recalls': 50, 'problems': 39, 'shelved': 405}
clock {'cases': 200, 'literal': 0, 'predicted': 200, 'oldEvents': 9419, 'newEvents': 10217, 'oldJobs': 1490, 'newJobs': 1490, 'lateBefore': 17902, 'lateAfter': 17902, 'recalls': 50, 'problems': 39, 'shelved': 407}
spare {'cases': 200, 'literal': 200, 'predicted': 200, 'oldEvents': 11036, 'newEvents': 11036, 'oldJobs': 1824, 'newJobs': 1824, 'lateBefore': 16814, 'lateAfter': 16814, 'recalls': 0, 'problems': 40, 'shelved': 912}
due {'cases': 200, 'literal': 200, 'predicted': 200, 'oldEvents': 12298, 'newEvents': 12298, 'oldJobs': 1980, 'newJobs': 1980, 'lateBefore': 102788, 'lateAfter': 37358, 'recalls': 50, 'problems': 37, 'shelved': 576}
labels {'cases': 200, 'literal': 200, 'predicted': 200, 'oldEvents': 12192, 'newEvents': 12192, 'oldJobs': 1921, 'newJobs': 1921, 'lateBefore': 17341, 'lateAfter': 17341, 'recalls': 0, 'problems': 400, 'shelved': 559}
Independent reference only.
wall_s=9.821
exit 0
```
