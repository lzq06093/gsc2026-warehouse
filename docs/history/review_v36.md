# v36 heavy-zone review

Compare the enabled and disabled histories in [the heavy-zone protocol](../heavy_zone.md). Keep all earlier gate artifacts unchanged. The new option is off by default. The local hardware model has no verified large-arm reach or collision calculations. No formal evaluation was requested.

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
```

The inherited S6 and S7 checks that materialize ranks 121 through 200 remain deferred by the current input restriction. Their immutable inputs and report checksums are checked separately.


## Execution evidence (JST, UTC+9)

Source commit `bacc0ffe04dfec788293a27cd91fbba86fc793ef`. Resolve the final evidence commit with `git log -1 --format=%H p3-heavy -- docs/review_v36.md`. The full hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. S1 `cade10f6ceea1478a` passed all 441 tests in 393.5174946 s, total 425.126 s. Local development check true. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left the stage at ERROR with s1_complete false. MATLAB exit 1, launcher exit 0. Formal verification was not run. Of 19 planned commands, 17 returned 0. The S6 and S7 comparisons that read all gate ranks were not run in v36. The full Python suite passed 225 checks in 254.725 s wall time.

Code `dist/p1_code_v36.zip` SHA-256 `7e0164b948ee55235ef9566eace5c4aaaa2e42024f0bfb4aa925d973faeba5af`. Result `dist/T2_v36_S1_local_results.zip` SHA-256 `14c866431ec68fc863e9123102459991cbca6aa177451171857bee541682bdf1`.

The fixed external v33 corpora matched 200/200 warehouse histories with 77320 events and 13474 jobs. Errors, mismatches and both audit issue counts were zero. The two runs took 99.2500908 and 87.6090962 s with a combined wall span of 99.261 s. The inputs were supplied as fixed records. No new seed was drawn.

### Heavy option

The new switch is off by default. The arm and station checks cover overhead payload, bottom-support torque and stepwise equilibrium. They cannot establish large-arm reach, obstacle clearance, collision freedom or dynamic load safety. The hardware numbers came from the supplied brief. No network access was used. See [decisions](../decisions.md) and [manual checks](../heavy_zone.md).

MATLAB and the separate Python implementation agreed on 1008 generated warehouses with 158886 events, 26413 trips, 517 station calls and 301 top-down calls. The generator used 20273600 + i, 20275600 + i and 20277600 + 10i + j. Each count from 0 to 5 heavy boxes occurred 168 times. The generated workload included 2520 heavy boxes and 1263 rejected loads. The MATLAB halves took 725.068 and 730.391 s. The independent replay checked each reported step and arm classification. Seven smaller controls included two intentionally Empty orders caused by label failures. All 10 damaged records and 13 temporary Python rule mutations were detected. The synthetic overhead at model second 3600 showed octagonal U2, K8 and A3 and a thick border on the heavy box. The view's dependency check was extended only to read the immutable heavy mask.

### Paired local pilot

The 50 tuning ranks and first 120 gate ranks yielded three eligible heavy orders. Each was paired with the closest four ordinary ranks from the same partition. At the three heavy orders the wait to first placement changed from 110 to 116 s, 315 to 673 s and 579 to 525 s. Intake rejection fell from three to zero. Three departures across the fifteen order occurrences moved one 1800 s slot later, including two of the three heavy orders. Arm 3 utilization rose from 20.56% to 30.06% using summed busy and scenario seconds. Ordinary work accounted for 37.89% of the enabled arm's busy time. A small, intentionally enriched pilot cannot establish a productivity gain.

No new stage was run. The original v35 S9 archive and all earlier reports retained their hashes. The disabled run recovered all 80 event, trip, layout and path hashes in the 20 fixed cases. With the same request identities and times, enabled runs met all six conditions in 20/20 cases and all 38 requests finished. Rejections changed from two occurrences of the same order to zero. The enabled arm served ordinary orders for 31050 of 32666 busy seconds (95.05%), with 22.40% utilization. No shipment moved later in these 20 cases. The larger station executed 28 steps in four retrievals. The MATLAB off and on comparisons including pilots took 4781.379 and 4689.235 s respectively. Preserved results are in results/p3_heavy.json and results/p3_heavy.md. Original S9 computation c3b1eaf4a9f9d47c8 and current warehouse computation c0eb70c3065f9ccc6 are distinct.

### REVIEW

The explicit embargo on ranks 121 through 200 still excludes the inherited S6 and S7 comparisons. Those checks remain pending. Code and result archive digests, older computation files and report bytes were verified separately without reading the reserved ranks. The local source and replay directories are local evidence only. GitHub Actions evaluation remains pending.

### Changed files (69)

```text
README.md
docs/computation_versions.md
docs/data_model.md
docs/decisions.md
docs/flow_gate.md
docs/genai/log.md
docs/heavy_zone.md
docs/limitations.md
docs/rack_arm.md
docs/rack_islands.md
docs/review_v36.md
docs/robot_traffic.md
docs/two_arms.md
docs/warehouse_flow.md
docs/warehouse_view.md
results/p3_heavy.json
results/p3_heavy.md
src/+rap/applyWarehouse.m
src/+rap/auditIslands.m
src/+rap/auditTopDown.m
src/+rap/beginTake.m
src/+rap/bigArm.m
src/+rap/bigArmLoad.m
src/+rap/bookArm.m
src/+rap/codeVersion.m
src/+rap/decideArms.m
src/+rap/decideWarehouse.m
src/+rap/drawIslands.m
src/+rap/flowCase.m
src/+rap/flowRun.m
src/+rap/flowSeal.m
src/+rap/heavyFill.m
src/+rap/heavyMap.m
src/+rap/heavySynthetic.m
src/+rap/inspectBox.m
src/+rap/openIslands.m
src/+rap/openWarehouse.m
src/+rap/probeS1.m
src/+rap/topDownArm.m
src/+rap/validateWarehouse.m
src/+rap/warehouseReport.m
src/+rap/warehouseScene.m
stage_versions.json
tests/fixtures/heavy.json
tests/heavyTest.m
tools/check_gate3_heavy.m
tools/compare_heavy.m
tools/heavy_report.py
tools/package_t1.py
tools/reference_flow_gate.py
tools/reference_heavy.py
tools/reference_islands.py
tools/run_local.py
tools/verify_arm.py
tools/verify_cell.py
tools/verify_flow_gate.py
tools/verify_heavy.py
tools/verify_islands.py
tools/verify_move.py
tools/verify_rack.py
tools/verify_recall.py
tools/verify_recall_flow.py
tools/verify_run.py
tools/verify_safety.py
tools/verify_scene.py
tools/verify_t1.py
tools/verify_traffic.py
tools/verify_two_arms.py
tools/verify_warehouse.py
```

### Local output


```text
Tests [('total', 441), ('passed', 441), ('failed', 0), ('incomplete', 0), ('allPassed', True)]
Other differences []
.....V33_DAMAGE 1 Invalid recall evidence: belt FIFO.
V33_DAMAGE 2 Invalid recall evidence: handler interval.
V33_DAMAGE 3 Invalid recall evidence: slot identity or occupancy.
V33_DAMAGE 4 Invalid recall evidence: heavy island.
V33_DAMAGE 5 Invalid recall evidence: retrieval authorization.
V33_DAMAGE 6 Invalid recall evidence: rejected box handled.
V33_DAMAGE 7 Invalid traffic evidence: wrong-way travel.
V33_DAMAGE 8 Invalid recall evidence: handler interval.
.V33_RACK_DAMAGE 1 limits=1 gaps=[111.3 250.8478806 566.0845984 7.7319372]
V33_RACK_DAMAGE 2 limits=1 gaps=[111.3 217.9219263 177.9221249 -84.3]
V33_RACK_DAMAGE 3 limits=1 gaps=[111.3 126.2638679 284.150792 7.273456852]
V33_RACK_DAMAGE 4 limits=1 gaps=[111.3 59.89701129 298.0949115 36.1958449]
.......V36_DAMAGE 1 Invalid recall evidence: heavy order on UR20 lane.
V36_DAMAGE 2 Invalid recall evidence: heavy island.
V36_DAMAGE 3 Invalid recall evidence: heavy priority.
V36_DAMAGE 4 Invalid recall evidence: UR20 unloaded heavy box.
V36_DAMAGE 5 Invalid recall evidence: heavy door.
V36_DAMAGE 6 Invalid recall evidence: UR20 fetched heavy deck.
V36_LIFT 1 Top-down replay: reverse return order.
V36_LIFT 2 Top-down replay: unload sequence.
V36_LIFT 3 Top-down replay: step time.
V36_LIFT 4 Top-down replay: bounds or mass.
All 431 prior test names and 10 new tests passed.
{"warehouses": 1008, "events": 158886, "trips": 26413, "replays": 517, "topDown": 301, "heavyBoxes": 2520, "rejects": 1263}
wall_s=0.781

UR20 exception caught
fork torque caught
overhead caught
big arm limit caught
UR20 eligibility caught
priority caught
ordinary reuse caught
upward closure caught
unload order caught
xy tie caught
extraction time caught
reverse order caught
new pallet duration caught

fixed
off {'armBusyS': 32488, 'endS': 145800, 'manual': 0, 'rejected': 2, 'ordinaryS': 31354, 'returned': 38, 'steps': 0, 'topDown': 0, 'events': 52527, 'trips': 10290} utilization 0.222826 ordinaryShare 0.965095
f18 off {'rank': 56, 'heavy': True, 'readyS': 3600, 'releaseS': 4953, 'firstPlacedS': 5064, 'waitS': 1464, 'closedS': 5599, 'shippedS': 7200, 'state': 'Shipped'}
f19 off {'rank': 56, 'heavy': True, 'readyS': 680, 'releaseS': 721, 'firstPlacedS': 825, 'waitS': 145, 'closedS': 2890, 'shippedS': 3600, 'state': 'Shipped'}
on {'armBusyS': 32666, 'endS': 145800, 'manual': 0, 'rejected': 0, 'ordinaryS': 31050, 'returned': 38, 'steps': 28, 'topDown': 4, 'events': 52548, 'trips': 10294} utilization 0.224047 ordinaryShare 0.950530
f18 on {'rank': 56, 'heavy': True, 'readyS': 3600, 'releaseS': 4953, 'firstPlacedS': 5381, 'waitS': 1781, 'closedS': 6229, 'shippedS': 7200, 'state': 'Shipped'}
f19 on {'rank': 56, 'heavy': True, 'readyS': 680, 'releaseS': 735, 'firstPlacedS': 870, 'waitS': 190, 'closedS': 2769, 'shippedS': 3600, 'state': 'Shipped'}
pilot
off {'armBusyS': 3700, 'endS': 18000, 'manual': 0, 'rejected': 3, 'ordinaryS': 3510, 'returned': 0, 'steps': 0, 'topDown': 0, 'events': 7577, 'trips': 1488} utilization 0.205556 ordinaryShare 0.948649
gate-056 off {'rank': 56, 'heavy': True, 'readyS': 1090, 'releaseS': 1277, 'firstPlacedS': 1405, 'waitS': 315, 'closedS': 2117, 'shippedS': 3600, 'state': 'Shipped'}
gate-092 off {'rank': 92, 'heavy': True, 'readyS': 2200, 'releaseS': 2612, 'firstPlacedS': 2779, 'waitS': 579, 'closedS': 3792, 'shippedS': 5400, 'state': 'Shipped'}
rehearsal-001 off {'rank': 1, 'heavy': True, 'readyS': 380, 'releaseS': 398, 'firstPlacedS': 490, 'waitS': 110, 'closedS': 1114, 'shippedS': 1800, 'state': 'Shipped'}
on {'armBusyS': 5410, 'endS': 18000, 'manual': 0, 'rejected': 0, 'ordinaryS': 2050, 'returned': 0, 'steps': 0, 'topDown': 0, 'events': 7612, 'trips': 1496} utilization 0.300556 ordinaryShare 0.378928
gate-056 on {'rank': 56, 'heavy': True, 'readyS': 1090, 'releaseS': 1278, 'firstPlacedS': 1763, 'waitS': 673, 'closedS': 2598, 'shippedS': 3600, 'state': 'Shipped'}
gate-092 on {'rank': 92, 'heavy': True, 'readyS': 2200, 'releaseS': 2622, 'firstPlacedS': 2725, 'waitS': 525, 'closedS': 4953, 'shippedS': 7200, 'state': 'Shipped'}
rehearsal-001 on {'rank': 1, 'heavy': True, 'readyS': 380, 'releaseS': 398, 'firstPlacedS': 496, 'waitS': 116, 'closedS': 1495, 'shippedS': 3600, 'state': 'Shipped'}
later shipments [('gate-092', 92, 5400, 7200), ('rehearsal-001', 1, 1800, 3600), ('rehearsal-001', 4, 3600, 5400)]
results\p3_heavy.json 5e503a46f700a94e70cbb08ff7659037bebd2baddbc27ce623839ceb7d3665bd
results\p3_heavy.md 4820cd5aadcb7d8cce051e53755398c2165694689d88487b753c7182302b138e
Original S9 bc76e096c3143b654ef3a43c08d458220f6c63fdb540452b39b5959096ae7313

Validated 23 pairs. Files 46
Report sizes [57161, 10159]
f18 [(1, 1210, 1210), (0, 1850, 1210)]
f19 [(1, 1828, 694), (0, 1726, 750)]
gate-056 [(1, 1130, 1130), (0, 1420, 740)]
gate-092 [(1, 1690, 1500), (0, 2520, 690)]
rehearsal-001 [(1, 880, 880), (0, 1470, 620)]
off 23
on 23

Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.398

S6 code and result SHA-256, 3 reports, comparator and computation bytes unchanged 336c5489b34aeb40fca5cbf5a9590b267748ddd627febf796ae33c37879e4a11
S7 code and result SHA-256, 3 reports, comparator and computation bytes unchanged 33d01c3f8dfcde211397a597a149021a28f638cb5add99942193426bf218a2d5
Input and frozen SHA-256 unchanged. Integrity only. No legacy raw rank reconstruction.
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.043
exit 0
```

```text
$ python -B tools/verify_t1.py
test_fixed_kinematics (verify_arm.ArmChecks.test_fixed_kinematics) ... ok
test_model_and_scope (verify_arm.ArmChecks.test_model_and_scope) ... ok
test_pose_and_interpolation_coverage (verify_arm.ArmChecks.test_pose_and_interpolation_coverage) ... ok
test_reproducible_geometry (verify_arm.ArmChecks.test_reproducible_geometry) ... ok
test_station_clearances (verify_arm.ArmChecks.test_station_clearances) ... ok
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
test_checkpoint_defense (verify_flow_gate.FlowGateChecks.test_checkpoint_defense) ... ok
test_input_control (verify_flow_gate.FlowGateChecks.test_input_control) ... ok
test_intervals_and_choice (verify_flow_gate.FlowGateChecks.test_intervals_and_choice) ... ok
test_pose_and_trace_evidence (verify_flow_gate.FlowGateChecks.test_pose_and_trace_evidence) ... ok
test_scope (verify_flow_gate.FlowGateChecks.test_scope) ... ok
test_six_corruptions (verify_flow_gate.FlowGateChecks.test_six_corruptions) ... ok
test_audit_values (verify_gate2.Gate2Checks.test_audit_values) ... ok
test_gate2_baseline_and_rotation (verify_gate2.Gate2Checks.test_gate2_baseline_and_rotation) ... ok
test_gate2_rebuild_packing (verify_gate2.Gate2Checks.test_gate2_rebuild_packing) ... ok
test_gate2_reject_invalid_evidence (verify_gate2.Gate2Checks.test_gate2_reject_invalid_evidence) ... ok
test_gate2_release (verify_gate2.Gate2Checks.test_gate2_release) ... ok
test_gate2_requires_every_lower_close (verify_gate2.Gate2Checks.test_gate2_requires_every_lower_close) ... ok
test_gate2_tiers (verify_gate2.Gate2Checks.test_gate2_tiers) ... ok
test_gate2_unfavorable_and_read_only (verify_gate2.Gate2Checks.test_gate2_unfavorable_and_read_only) ... ok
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
test_data_references_stay_local (__main__.OrderChecks.test_data_references_stay_local) ... ok
test_frozen_suites_and_data_test_integration (__main__.OrderChecks.test_frozen_suites_and_data_test_integration) ... ok
test_recall_grid_and_alternative_rules (__main__.OrderChecks.test_recall_grid_and_alternative_rules) ... ok
test_reference_bytes_and_fixture_scope (__main__.OrderChecks.test_reference_bytes_and_fixture_scope) ... ok
test_reject_each_random_function (__main__.OrderChecks.test_reject_each_random_function) ... ok
test_s2_settings_and_output_boundary (__main__.OrderChecks.test_s2_settings_and_output_boundary) ... ok
test_wrong_rules_change_the_answer (__main__.OrderChecks.test_wrong_rules_change_the_answer) ... ok
test_candidate_coverage_and_examples (__main__.PackingChecks.test_candidate_coverage_and_examples) ... ok
test_each_wrong_candidate_rule_changes_the_list (__main__.PackingChecks.test_each_wrong_candidate_rule_changes_the_list) ... ok
test_each_wrong_support_rule_changes_a_verdict (__main__.PackingChecks.test_each_wrong_support_rule_changes_a_verdict) ... ok
test_geometry_archive_and_frozen_versions (__main__.PackingChecks.test_geometry_archive_and_frozen_versions) ... ok
test_support_coverage_and_output_format (__main__.PackingChecks.test_support_coverage_and_output_format) ... ok
test_checker_independence (__main__.PlanChecks.test_checker_independence) ... ok
test_every_diagnostic_is_necessary (__main__.PlanChecks.test_every_diagnostic_is_necessary) ... ok
test_frozen_geometry_and_test_additions (__main__.PlanChecks.test_frozen_geometry_and_test_additions) ... ok
test_plan_reference_and_release (__main__.PlanChecks.test_plan_reference_and_release) ... ok
test_wrong_loading_decisions (__main__.PlanChecks.test_wrong_loading_decisions) ... ok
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
test_launch_and_freeze_in_scratch (__main__.StageRunChecks.test_launch_and_freeze_in_scratch) ... ok
test_prefix_oracle (__main__.StageRunChecks.test_prefix_oracle) ... ok
test_registration_and_reader_boundary (__main__.StageRunChecks.test_registration_and_reader_boundary) ... ok
test_reject_mutated_rows (__main__.StageRunChecks.test_reject_mutated_rows) ... ok
test_reject_mutated_tune (__main__.StageRunChecks.test_reject_mutated_tune) ... ok
test_timing_boundaries (__main__.StageRunChecks.test_timing_boundaries) ... ok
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

----------------------------------------------------------------------
Ran 225 tests in 254.390s

OK
Text-level checks only. MATLAB was not executed.
rack.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
rack.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=254.725
exit 0
```

```text
$ python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
not run. This version reserves ranks 121 through 200. Integrity checked separately.
```

```text
$ python -B tools/recall_report.py --compare dist/T2_v29_S7_local_results.zip
not run. This version reserves ranks 121 through 200. Integrity checked separately.
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=3.356
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.77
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
wall_s=2.012
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.243
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.486
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.182
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.372
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.124
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.172
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.071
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
gate 01 events=2697 jobs=528 seconds=2.960
gate 02 events=2494 jobs=489 seconds=2.141
gate 03 events=2613 jobs=513 seconds=3.566
gate 04 events=2900 jobs=570 seconds=6.065
gate 05 events=2958 jobs=580 seconds=5.122
gate 06 events=2537 jobs=498 seconds=3.547
gate 07 events=2318 jobs=455 seconds=3.329
gate 08 events=2417 jobs=472 seconds=3.283
gate 09 events=3240 jobs=636 seconds=6.622
gate 10 events=3178 jobs=626 seconds=9.233
gate 11 events=2722 jobs=536 seconds=7.117
gate 12 events=2440 jobs=478 seconds=4.631
gate 13 events=2526 jobs=494 seconds=3.620
gate 14 events=2797 jobs=549 seconds=4.798
gate 15 events=2770 jobs=542 seconds=34.430
gate 16 events=2758 jobs=539 seconds=13.252
gate 17 events=2296 jobs=449 seconds=4.366
gate 18 events=1832 jobs=356 seconds=1.810
gate 19 events=2301 jobs=448 seconds=9.716
gate 20 events=2733 jobs=532 seconds=5.189
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=45.749
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.307
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.58
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.351
exit 0
```
