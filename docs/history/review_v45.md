# P4 gate-four review guide for v45

The [protocol](../exception_gate.md) is fixed before the evaluation. The [options](../options.md) list is checked in S1. The [decisions](../decisions.md) distinguish verified scanner reductions from explicit quantity edits.

## Offline reproduction

Use new local directories for all trials. The reference comparison takes either a synthetic file or a tuning reference directory followed by the two observed JSONL files produced by MATLAB. All times are JST. Scenario clocks are model seconds.

```text
py -3.13 -B tools/reference_gate4.py --batch out/autopilot/v45-small.jsonl
py -3.13 -B tools/reference_gate4.py --rehearse out/autopilot/v45-pre
addpath('tools')
a = compare_gate4('out/autopilot/v45-small.jsonl',1:2:999)
b = compare_gate4('out/autopilot/v45-small.jsonl',2:2:1000)
c = compare_gate4('out/autopilot/v45-pre',1:2:49)
d = compare_gate4('out/autopilot/v45-pre',2:2:50)
```

The synthetic input source has 20 groups. Each tuning slot r in group k uses a length-50 permutation seeded with 202745000 + 100*k + r. The resulting 1000 jobs include repeated full A executions. The isolated tuning copy has the ordinary staged raw input layout and materializes only the tuning group. Do not include rehearsal histories in the evaluation count.

Both gate-three checks use the v35 ranks and original requests. Run check_gate3_heavy for indices 1 through 20, once disabled and once enabled, in two partitions per configuration. Pass the four directories to the baseline comparison after the retained v36 reference. Index zero is excluded. The resulting certificate is a prerequisite for the only S10 evaluation.

```text
py -3.13 -B tools/reference_gate4.py --baseline out/autopilot/v45-regression.json out/autopilot/v36-ref <four-observation-folders>
```

The frozen launcher is reserved for a single evaluation. Each completed job has its own checkpoint. Budget continuations use the same working copy and retained references. A prior evaluation lock or archive prevents a new launch. The gate aggregates saved results and does not choose new orders. The independent bundle command rebuilds the external controls for verification only. Generate the rank-only reports once with the writer, then use the comparison below. Render the two projections with film_gate4 from the retained exception-media directory into out/film_v45.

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
```

## First execution evidence (JST, UTC+9)

Source commit `9209583c8f1b5fc5091d84b5b68f3fac34548add`. Resolve the final evidence commit with `git log -1 --format=%H p4-gate4 -- docs/review_v45.md`. The full final hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. All 527 S1 tests passed in 598.9486262 s. The full S1 run took 632.764 s. Computation `c0ff69431c3a75c6e`. The local development check passed. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left S1 at ERROR with s1_complete false. MATLAB exited 1 and the launcher exited 0. Formal verification was not run. The first 37 command exit codes were all zero. The Python suite passed 282 checks in 661.066 s wall time.

Code `dist/p1_code_v45.zip` SHA-256 `76582a4b3f7e19ae593ca55f87df17f1327034a915b10cc43d2e55cfd8d561f3`. Result `dist/T2_v45_S1_local_results.zip` SHA-256 `d0279a7cf4d92d404efb85761dcd8aee1c0d0c01071042ce9a9e7b07f8170c22`.

### First assessment

**Not qualified.** The local run from 2026-12-28 05:17:25 to 08:41:51 took 12265.925 s. The S10 result was COMPLETE and both processes returned zero. Completion means the observations were recorded. A passed every condition. B passed 19 of 20 trials. Only B06 failed, on checks 2 and 4. See `results/p4_exceptions.json`, `results/p4_exceptions_runs.csv` and `results/p4_exceptions.md`. The result archive `dist/T2_v45_S10_local_results.zip` has SHA-256 `70be0a387eab3c9c3fc1e6dbf843b39722a92c9169ca442ddba1718524a573a6`. The saved controls and both checkpoints of the budget continuation belong to one launch, identified by `out/local/S10-gate.lock`.

B06 recorded size screens for O04-018 at second 1690 and O04-017 at second 1740. Both remained at HOLD. They were neither a v41 fault intervention nor a verified separate shipment. K3 itself was offline from second 102 to second 402 and needed no rescue. The original shipping predicate removes HOLD from the candidate set and therefore returned true despite those two missing departures. The inventory and intervention predicates correctly rejected this result. Retain the original six bits. This contradicts the earlier assumption that no ordinary input would need a side route. No changes were made to the frozen assessment. The separately required second assessment must use the same previously observed ranks.

### Pilot, regression and mutations

The tuning-only pilot passed all four and six aggregate checks. The partitions took 7398.774 and 6730.425 seconds. An early synthetic check exposed an empty A1 stand interrupted before a carton was held. The Python restart receipt now identifies the actual pallet. The B18 and B20 inputs use a typed empty manifest to avoid a MATLAB struct assignment mismatch. An unsorted test invocation was refused before execution and corrected. The nine focused MATLAB tests then passed in 81.508 s. An additional 50-job synthetic rehearsal matched both implementations, including the verdict. An in-memory validator test rejected changes to release, input digest, manual moves and negotiation rounds.

The synthetic set from the recipe above was generated twice with identical bytes, SHA-256 `3eca7a9eaf11b8d8b55b627527513ffa02080419198e43125b6519c6fe838b70`. The full-group comparison used contiguous halves 1 through 500 and 501 through 1000 in 2574.764 and 2529.575 s. Reproduce with contiguous groups of 50 to verify all 20 aggregate verdicts. The preflight certificate `out/autopilot/v45-regression.json` covers all events, jobs, deck histories and tracks, both disabled and heavy-enabled. The evaluation never relaunched S9. The original framework and S2 through S8 dependencies remain locked.

REVIEW. The v30 scan interpretation is stated in the [protocol](../exception_gate.md) and [decisions](../decisions.md). Applying an edit-only definition also fails B16, B19 and B20 in both pilot and evaluation. These are scoped local gate trials. No final evaluation, general safety claim or scientific ranking follows.

### First films

The originals under `out/film_v45` were rendered from the saved observations. MATLAB decoded every frame at 1920 by 1080 and 30 fps. Both covers were visually inspected for clock, alert, inventory and activity labels.

| Local file | Frames | Bytes | Elapsed s including validation | SHA-256 |
|---|---:|---:|---:|---|
| exception_b19.mp4 | 778 | 9337242 | 271.046 | 06accde7dd1d0aa045420c7bec2c8ec4643560f62552cbe968dfd35db28ff0ba |
| exception_b20.mp4 | 822 | 8597351 | 344.504 | 96e7c61da17f54caded7cb56813fca8a194f892a9fad923f9d094355100f27ee |

### Changed files (75)

```text
README.md
docs/computation_versions.md
docs/data_model.md
docs/decisions.md
docs/exception_gate.md
docs/genai/log.md
docs/limitations.md
docs/options.md
docs/review_v45.md
results/p4_exceptions.json
results/p4_exceptions.md
results/p4_exceptions_runs.csv
src/+rap/codeVersion.m
src/+rap/gate4Attempt.m
src/+rap/gate4Audit.m
src/+rap/gate4Case.m
src/+rap/gate4Equal.m
src/+rap/gate4Hash.m
src/+rap/gate4Help.m
src/+rap/gate4Input.m
src/+rap/gate4Jobs.m
src/+rap/gate4Match.m
src/+rap/gate4Media.m
src/+rap/gate4Order.m
src/+rap/gate4Scenario.m
src/+rap/gate4Spec.m
src/+rap/gate4Synthetic.m
src/+rap/gate4Verdict.m
src/+rap/gate4Window.m
src/+rap/probeS1.m
src/+rap/probeS10.m
src/+rap/stageRegistry.m
src/+rap/stageS10.m
stage_versions.json
tests/fixtures/gate4.json
tests/fixtures/gate4_b.json
tests/gate4Test.m
tests/stageRunTest.m
tools/compare_gate4.m
tools/exception_report.py
tools/film_gate4.m
tools/gate4_audit.py
tools/gate4_cases.py
tools/package_t1.py
tools/reference_gate4.py
tools/reference_islands.py
tools/reference_stall.py
tools/run_local.py
tools/verify_arm.py
tools/verify_battery.py
tools/verify_cart.py
tools/verify_cell.py
tools/verify_changes.py
tools/verify_faults.py
tools/verify_flow_gate.py
tools/verify_gate.py
tools/verify_gate2.py
tools/verify_gate4.py
tools/verify_heavy.py
tools/verify_islands.py
tools/verify_move.py
tools/verify_oversize.py
tools/verify_priority.py
tools/verify_rack.py
tools/verify_recall.py
tools/verify_recall_flow.py
tools/verify_run.py
tools/verify_safety.py
tools/verify_scene.py
tools/verify_stall.py
tools/verify_supply.py
tools/verify_t1.py
tools/verify_traffic.py
tools/verify_two_arms.py
tools/verify_warehouse.py
```

### Local output

```text
Prior verification
v33 full 1040 matches, 391753 events, 68647 jobs. Partitions in 592.353 and 624.898 s.
Disabled and heavy-enabled fixed histories, 20 each, all 160 hashes matched.
Pilot 50 matches, 118784 events, 23227 jobs, 11 arm calls, 49 requests, 0 late.
Synthetic 1000 matches, 214465 events, 37576 jobs, 467 arm calls, 980 requests, 300 late.
All 20 grouped verdicts matched. Scanner reduction affected 60 jobs.
S10 first run COMPLETE, code version v45, computation cb80caf56a5ecc870.
51/51 completed once, first session 20, continuation reused 20 and added 31.
123493 events, 24170 jobs, 12260 box participations, 12112 ordinary departures.
49 requests, 9 label reductions, 6 staff calls, 5 staff actions, 2 legitimate fault holds.
No recorded loss, duplication, collision, instability or replay mismatch.
B06 215 ordinary boxes, 213 sent. Two size screens with no automatic or authorized staff disposition.
PassA T T T T. PassB T F T F T T. Failed b06. Not qualified.

Control damage and independent mutations
A1 input SHA -> 1
A2 count, A3 pose, A4 ERC -> 2
A5 missing stock -> 3
A6 rounds, A7 repeated digest -> 4
B1 stall -> 1
B2 collision -> 2
B3 pre-load shipment -> 3
B4 staff calls, B5 staff moves -> 4
B6 missed shipment -> 5
B7 disagreement -> 6
B8 side-route recall -> 5
B9 wrong midpoint -> 2
Reference checks also detected omitted retries, excess transfers and a mismatched manual request.
rank caught
arrival caught
stock caught
shortened stops caught
fixed recall time caught
request member caught
outage duration caught
failed vehicle caught
occupied midpoint caught
indefinite caught
A2 midpoint caught
right aisle caught
overlap caught
charge caught
stock urgency caught
express selection caught
cancellation caught
ten requests caught ValueError
five labels caught
heavy recall caught
oversize return caught
incident window caught
combined caught
group SHA caught
paired placement caught
repeat caught
round cap caught
event exhaustion caught
physical checks caught
request delivery caught
manual count caught
scanner rule caught
shipping caught
agreement caught
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.06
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
test_audit_values (verify_gate2.Gate2Checks.test_audit_values) ... ok
test_gate2_baseline_and_rotation (verify_gate2.Gate2Checks.test_gate2_baseline_and_rotation) ... ok
test_gate2_rebuild_packing (verify_gate2.Gate2Checks.test_gate2_rebuild_packing) ... ok
test_gate2_reject_invalid_evidence (verify_gate2.Gate2Checks.test_gate2_reject_invalid_evidence) ... ok
test_gate2_release (verify_gate2.Gate2Checks.test_gate2_release) ... ok
test_gate2_requires_every_lower_close (verify_gate2.Gate2Checks.test_gate2_requires_every_lower_close) ... ok
test_gate2_tiers (verify_gate2.Gate2Checks.test_gate2_tiers) ... ok
test_gate2_unfavorable_and_read_only (verify_gate2.Gate2Checks.test_gate2_unfavorable_and_read_only) ... ok
test_design (verify_gate4.Gate4Checks.test_design) ... ok
test_guard (verify_gate4.Gate4Checks.test_guard) ... ok
test_occupied_windows (verify_gate4.Gate4Checks.test_occupied_windows) ... ok
test_options (verify_gate4.Gate4Checks.test_options) ... ok
test_pair_damage (verify_gate4.Gate4Checks.test_pair_damage) ... ok
test_recovery_damage (verify_gate4.Gate4Checks.test_recovery_damage) ... ok
test_scope (verify_gate4.Gate4Checks.test_scope) ... ok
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

----------------------------------------------------------------------
Ran 282 tests in 660.597s

OK
Text-level checks only. MATLAB was not executed.
wall_s=661.066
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
wall_s=3.721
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
wall_s=255.208
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=4.035
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.676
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
wall_s=1.929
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
wall_s=0.492
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.206
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.4
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.133
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.184
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.079
exit 0
```

```text
$ python -B tools/reference_flow_gate.py
Gate 3 synthetic controls match (5 scenarios).
wall_s=0.61
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=3.054
gate 02 events=2494 jobs=489 seconds=2.166
gate 03 events=2613 jobs=513 seconds=4.124
gate 04 events=2900 jobs=570 seconds=8.379
gate 05 events=2958 jobs=580 seconds=6.778
gate 06 events=2537 jobs=498 seconds=4.085
gate 07 events=2318 jobs=455 seconds=5.301
gate 08 events=2417 jobs=472 seconds=5.542
gate 09 events=3240 jobs=636 seconds=11.223
gate 10 events=3178 jobs=626 seconds=15.992
gate 11 events=2722 jobs=536 seconds=12.123
gate 12 events=2440 jobs=478 seconds=7.830
gate 13 events=2526 jobs=494 seconds=6.192
gate 14 events=2797 jobs=549 seconds=8.221
gate 15 events=2770 jobs=542 seconds=54.420
gate 16 events=2758 jobs=539 seconds=21.430
gate 17 events=2296 jobs=449 seconds=7.523
gate 18 events=1832 jobs=356 seconds=3.033
gate 19 events=2301 jobs=448 seconds=16.303
gate 20 events=2733 jobs=532 seconds=7.094
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=70.707
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.34
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.615
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.379
exit 0
```

```text
$ python -B tools/reference_oversize.py
15 synthetic oversize examples reproduced.
wall_s=0.127
exit 0
```

```text
$ python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
Matched 2000 synthetic histories and 10 synthetic report groups. {'items': 19960, 'events': 221069, 'legs': 57567, 'diverted': 622, 'braking': 210, 'returned': 11314, 'sent': 5805, 'rejected': 2841, 'late': 3382}
Synthetic report identical
wall_s=5.119
exit 0
```

```text
$ python -B tools/reference_priority.py
Six service-class controls matched.
wall_s=0.46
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
wall_s=0.323
exit 0
```

```text
$ python -B tools/reference_cart.py
Express controls matched. Loaded and empty minima and corner radius (15, 17, 1741.4074767267998)
wall_s=0.721
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.314
exit 0
```

```text
$ python -B tools/reference_changes.py
Order-change controls match.
wall_s=0.631
exit 0
```

```text
$ python -B tools/reference_faults.py
Fault controls matched.
wall_s=0.546
exit 0
```

```text
$ python -B tools/reference_battery.py
Battery controls matched.
wall_s=0.356
exit 0
```

```text
$ python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
Battery pilot runs 80 failed 0
| full | 20 | 144000 | 144000 | 3409 | 0 | 27323 | 43700 | 20 |
| half | 20 | 144000 | 144000 | 3549 | 0 | 226506 | 21265 | 20 |
| thirty | 20 | 144000 | 144000 | 3549 | 0 | 295777 | 11905 | 20 |
| mixed | 20 | 149400 | 149400 | 3417 | 44 | 253115 | 4680 | 20 |
wall_s=0.449
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.492
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.06
exit 0
```

```text
$ python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
Supply pilot 60 failed 0
[{'method': 'fixed', 'earlier': 0, 'equal': 20, 'later': 0, 'lastPlaceS': 115454, 'waitS': 41115, 'emptyS': 160018, 'negotiations': 0, 'medianUs': 0, 'maxUs': 0}, {'method': 'oneway', 'earlier': 14, 'equal': 0, 'later': 6, 'lastPlaceS': 113923, 'waitS': 33764, 'emptyS': 160287, 'negotiations': 4712, 'medianUs': 3239.5, 'maxUs': 70322}, {'method': 'twoway', 'earlier': 16, 'equal': 0, 'later': 4, 'lastPlaceS': 113344, 'waitS': 31711, 'emptyS': 158354, 'negotiations': 4712, 'medianUs': 3805.0, 'maxUs': 21086}]
wall_s=0.662
exit 0
```

```text
$ python -B tools/reference_stall.py
Matched 11 stress controls and 50 reduced opposed examples.
wall_s=2.644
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
wall_s=20.869
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=1.277
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 3.569
gate a02_fixed 2448 481 0 3.795
gate a03_oneway 2448 480 0 4.739
gate a02_twoway 2454 483 0 4.862
gate a03_twoway 2448 480 0 1.58
gate a02_oneway 2456 483 0 5.211
gate a01_fixed 2601 510 0 5.335
gate a01_twoway 2601 510 0 6.662
gate a01_oneway 2601 510 0 6.826
gate a04_fixed 2166 425 0 4.028
gate a04_oneway 2166 425 0 4.948
gate a04_twoway 2170 426 0 4.995
gate a06_fixed 2332 459 0 5.445
gate a05_fixed 2891 568 0 7.628
gate a06_oneway 2328 458 0 6.538
gate a05_oneway 2891 568 0 8.994
gate a06_twoway 2327 457 0 6.394
gate a05_twoway 2891 568 0 9.027
gate a07_fixed 2790 546 0 7.563
gate a07_oneway 2788 546 0 8.688
gate a09_fixed 2683 524 1 5.408
gate a07_twoway 2788 546 0 8.749
gate a08_fixed 2225 434 1 8.736
gate a08_oneway 2227 435 1 9.277
gate a08_twoway 2227 435 1 9.195
gate a10_fixed 2575 505 0 5.734
gate b03 2456 481 0 0.908
gate a10_oneway 2577 505 0 6.92
gate a09_oneway 2683 524 1 12.475
gate b02 2602 510 0 4.933
gate a10_twoway 2570 503 0 7.11
gate b01 2595 509 0 7.013
gate a09_twoway 2683 524 1 12.336
gate b04 2699 530 0 5.413
gate b05 2461 486 0 5.423
gate b07 2160 425 0 3.811
gate b06 2165 424 0 4.766
gate b08 2641 518 0 5.422
gate b10 2379 466 0 4.478
gate b11 2335 460 0 5.294
gate b12 2563 503 0 5.206
gate b14 2257 442 0 4.661
gate b15 2197 429 2 4.012
gate b09 2873 565 0 7.455
gate b16 2232 437 0 2.833
gate b17 2695 529 0 4.389
gate b20 1302 231 0 3.558
gate b18 2447 480 0 4.192
gate b13 2378 444 0 10.911
gate b19 2573 503 0 6.167
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=55.782
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=3.46
exit 0
```

## Second assessment procedure

Preserve the first verdict, its 37 commands, materials and their original evidence commit. The second release adds the two final commands above. It reuses all 80 previously observed ranks. It does not establish performance on unseen data. The only procedural changes are the specified seed prefixes and the common v37 fallback. See the [protocol](../exception_gate.md) for transfers. The archived selector `gate4Scenario.m` has SHA-256 `de309ff7a36af4604375297dbb12d16f2934607979ec175b2bf3418eab8bc802` in both releases.

The practice pilot is restricted to the tuning 50. Use clean local output folders. The synthetic schedule uses the same 20 groups and original seeded geometry generator. In each group's A01, A02, B04, B06, B07, B09, B11, B15 and B18, the first one to three cartons exercise size, weight and big-arm limits. This includes stocking, through arrivals, occupied side aisles, emergency stops, battery use and pre-load requests. In both languages T1 through T13 damage the following evidence in order. Remove an ID, reverse the sequence, duplicate an ID, add a human move, mark rejection, delete departure, delete load, move arrival, ship a return, delete its request, duplicate shipment, claim an invalid transfer, remove the entire route. Each must fail inventory, custody and shipment. An over-limit item must also fail.

```text
py -3.13 -B tools/reference_gate4.py --practice out/autopilot/v45-practice
py -3.13 -B tools/reference_gate4.py --practice-batch out/autopilot/v45-practice-braked.jsonl
addpath('tools')
a = compare_gate4('out/autopilot/v45-practice',1:2:49,'practice')
b = compare_gate4('out/autopilot/v45-practice',2:2:50,'practice')
c = compare_gate4('out/autopilot/v45-practice-braked.jsonl',1:500,'practice')
d = compare_gate4('out/autopilot/v45-practice-braked.jsonl',501:1000,'practice')
```

Run the two independent comparisons with `tools/reference_gate4.py --compare`, using the source followed by both observed JSONL files. Run the disabled and heavy-enabled gate-three checks again on the second freeze. Use a new `v45-regression-repeat.json` certificate. Keep both one-use locks. The second code ZIP has suffix `_repeat` and S1 and S10 local bundles have suffix `_2`. The first bundle must be present and unqualified for the second stage. Rendering reads only the respective saved media projections.

## Second execution evidence (JST, UTC+9)

### Outcome

**Qualified on the second local assessment. The first assessment remains unqualified.** Both use exactly the same 80 previously observed gate ranks. The first three reports were preserved at `4124c3aacda606c1456c1deb2fe7f253d77d5176`. The common route was introduced in `162fd2082a853d5d6a00663f636e288e2e8110db`. The second frozen code is `7fdd7020ed8f0dee076d48bc3ed5693bcca6e388`. Resolve the final handoff with `git log -1 --format=%H p4-gate4 -- docs/review_v45.md`. The local progress ledger also records that hash.

The second assessment used 202720 and 202721, with every rank, omission, method and script-selection rule unchanged. All ten triples shared input fingerprints. The first five matched on pallet count, all poses and ERC. Each A run matched its second execution byte for byte. All 20 B trials met all six conditions. The independent histories matched on all 50 jobs. The group has 123601 events, 24186 transport jobs and 10 arm calls. No lost or duplicate cartons, collisions, unstable placements or station mismatches were recorded. No operational failure was hidden as a skipped job.

Each trial was separately reconciled. Across repeated simulations there were 12260 ordinary box participations, including the added heavy cartons. The ordinary area shipped 12110. Two transferred cartons had verified side departures. The remaining counts were 49 pre-load requests, 89 retained after edits, nine verified scanner reductions and one fault-related hold. There were six calls and four manual actions. The additional synthetic aisle items are separate from these quantities. As in the first series the edit-only test would fail B16, B19 and B20. The v30 interpretation remains a REVIEW decision.

In B06 the K3 outage began at second 292 and lasted 300 seconds. O04-018 arrived at 1480 and loaded at 3120. O04-017 arrived at 1750 and loaded at 3060. Both departed at 3600. All 215 original cartons have accounted departures. The seed change and service change occurred together. This cannot isolate either effect or establish an efficiency ranking.

Local MATLAB R2025a ran from 15:00:20 to 18:30:00 JST on 2026-12-28. The result was COMPLETE in 12584.200 s. The 51 distinct jobs appear once each in the log. A continuation reused 20 and added 31. Both exit codes were zero. An independent recheck uses the saved bundles. Do not start another evaluation. The resulting files are `results/p4_exceptions_repeat_runs.csv`, `results/p4_exceptions_repeat.json` and `results/p4_exceptions_repeat.md`.

| Second artifact | SHA-256 |
|---|---|
| dist/p1_code_v45_repeat.zip | 9753cbf5bf12f3e846d84215856ef4f4326b5c25df684d941b6c4be3125e40de |
| dist/T2_v45_S1_local_results_2.zip | 4ca63fac72b1b89e75c2318aa6987e5583ed9dee5da753c1d065e11526eeb7c3 |
| dist/T2_v45_S10_local_results_2.zip | 001ba4901e0ca0a6f33c5a0244fc4c1d4e55d9f4a862c45eafe4969b5b115a17 |

S1 `c359e84a4e17ff2c8` passed all 530 project tests, including every prior test name, in 744.2991698 s. Elapsed time was 805.407 s. The Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left the overall S1 status ERROR with s1_complete false. Simulink passed its probe. MATLAB exited 1 and the launcher exited 0. Local development passed. Formal verification was not run. S10 computation `cfcff680e49e8b682` is distinct from the first. The framework and S2 through S8 remain unchanged.

### Development and corrections

1. Before a second assessment, practice used 50 tuning trials. All matched, including the 30 A method runs and their duplicates. The partitions took 8380.946 and 7779.833 s. Observed 118838 events, 23245 jobs, eight arm calls and 49 requests. No late requests or diversions occurred. All ten aggregate checks passed under the declared rule. Edit-only failures remained B16, B19 and B20.
2. The first synthetic damage pass found that an absent side manifest could leave the shipment bit true. The new procedure requires the terminal receipt as well. Another test counted transferred cartons outside the ordinary ledger before they arrived. The first control setup failed. Sampling now asserts full ordinary inventory until arrival and deducts each transfer at its screen. All 11 initial controls passed after repair. The 2001 mm item remains unqualified. No real gate run was made for debugging.
3. The first 1000-job comparison matched 999. Case 545 alone failed. A brake landing differed by 9.095e-13 mm. The same value was the next drive origin. The first set of observed logs and controls is preserved. The independently calculated source changed only in the carrier legs of this one synthetic case. No comparison tolerance was relaxed. A one-step floating-point perturbation now fails the Python and MATLAB comparison. The existing Python v37 path is still the default. All 680 internal times across the ordered dock pairs were checked against the independent area integration. Regenerating the 50 practice controls after the correction produced byte-identical files and verified the entire pilot a second time.
4. The final 12 focused MATLAB checks passed in 95.430 s. The Python preflight passed 287 tests. The 1040 full v33 histories matched both times. In the last run the two partitions took 626.917 and 663.143 s with 391753 events and 68647 jobs. All 1000 matched on the second comparison including the 20 aggregated verdicts. Same input generator, 208816 events, 36459 jobs, 448 station calls, 980 requests, 300 late and 60 scanner-reduction trials. The halves took 2624.239 and 2563.617 s. Of 507 transfers, 260 were for size, 169 for weight and 78 for the big arm. There were 470 departures and 37 returns. Two independent generations of the same revised fixture had SHA-256 `2bb3441bb4d54a1e644b22b296ada44bfc72c3d3e7330f56b581b45def715680`.
5. All 160 fixed-history digests matched. Verify `out/autopilot/v45-regression-repeat.json` with certificate digest `4c7f44d5c9693e3985a360e9ed9a62ffa90f084f88af6fbb3a1c5f5f4f30312f`. Neither formal S9 nor the first S10 was rerun. Two fresh video renders used only the saved observations from the second assessment.

All 13 transfer mutations described above failed checks 2, 4 and 5. All seven A and nine B mutations retain their original labels. The following 21 independent mutations changed the expected outcomes. Boolean vectors show completion, inventory, request, human custody and shipment in order.

```text
new prefix caught
size bypass caught
tuning risk ordinal caught
drop automatic fallback caught
incidental manifest caught
receipt order caught [True, False, True, False, False] [True, True, True, True, False]
manual caught [True, False, True, False, False] [True, True, True, True, True]
state caught [True, False, True, False, False] [True, True, True, True, False]
source time caught [True, False, True, False, False] [True, True, True, True, True]
shipment check caught [True, False, True, False, False] [True, False, True, False, True]
duplicate receipt caught [True, False, True, False, False] [True, True, True, True, True]
return time caught [True, False, True, False, False] [True, True, True, True, True]
removal not recorded caught [True, False, True, False, False] [True, True, True, True, True]
unverified loader caught [True, False, True, False, False] [True, True, True, True, True]
malformed input caught [True, False, True, False, False] [True, True, True, True, True]
under-count verified shipment caught [True, True, True, True, False]
return turned shipment caught [True, True, False, True, False]
incorrect staff assignment caught [True, True, True, False, True]
header offset caught [True, False, True, False, False]
arrival boundary caught [True, False, True, False, False]
quantity equality caught [True, True, True, True, False]
```

### Second films

The local renders in `out/film_v45/repeat/` label the reused orders in the header. MATLAB decoded every frame. Both covers were inspected for clock, activity, incident and service labels. Both recordings have 1920 by 1080 frames at 30 fps.

| Film | Frames | Bytes | Seconds including validation | SHA-256 |
|---|---:|---:|---:|---|
| exception_b19.mp4 | 790 | 9518466 | 286.477 | 4b9366d3672723d3b8340f69b5b6a61fc65bcc3f91f64d4b1fb32b4d859c6411 |
| exception_b20.mp4 | 824 | 8656239 | 359.551 | 0d247b14f704288fe7b6d74d19d6ea88af30f326093b7115782432168b5422aa |

### Changes since the first evidence commit (32)

```text
README.md
docs/decisions.md
docs/exception_gate.md
docs/genai/log.md
docs/limitations.md
docs/review_v45.md
results/p4_exceptions_repeat.json
results/p4_exceptions_repeat.md
results/p4_exceptions_repeat_runs.csv
src/+rap/codeVersion.m
src/+rap/gate4Attempt.m
src/+rap/gate4Audit.m
src/+rap/gate4Case.m
src/+rap/gate4Diversion.m
src/+rap/gate4Help.m
src/+rap/gate4Input.m
src/+rap/gate4Media.m
src/+rap/gate4Spec.m
stage_versions.json
tests/fixtures/gate4_brake.json
tests/fixtures/gate4_transfer.json
tests/gate4Test.m
tools/compare_gate4.m
tools/exception_report.py
tools/gate4_audit.py
tools/gate4_cases.py
tools/package_t1.py
tools/reference_gate4.py
tools/reference_oversize.py
tools/run_local.py
tools/verify_gate4.py
tools/verify_t1.py
```

### Second acceptance run

All 39 commands returned zero in 1030.816 s. Both verdicts reproduced independently. Python passed 287 tests.

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.067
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

----------------------------------------------------------------------
Ran 287 tests in 601.789s

OK
Text-level checks only. MATLAB was not executed.
wall_s=602.35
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
wall_s=3.865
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
wall_s=201.978
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=4.008
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.671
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
wall_s=1.923
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.253
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.495
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.205
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.378
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.137
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.202
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.091
exit 0
```

```text
$ python -B tools/reference_flow_gate.py
Gate 3 synthetic controls match (5 scenarios).
wall_s=0.598
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=3.010
gate 02 events=2494 jobs=489 seconds=2.162
gate 03 events=2613 jobs=513 seconds=4.038
gate 04 events=2900 jobs=570 seconds=8.238
gate 05 events=2958 jobs=580 seconds=6.653
gate 06 events=2537 jobs=498 seconds=3.967
gate 07 events=2318 jobs=455 seconds=5.108
gate 08 events=2417 jobs=472 seconds=5.233
gate 09 events=3240 jobs=636 seconds=10.784
gate 10 events=3178 jobs=626 seconds=15.121
gate 11 events=2722 jobs=536 seconds=11.724
gate 12 events=2440 jobs=478 seconds=7.314
gate 13 events=2526 jobs=494 seconds=5.814
gate 14 events=2797 jobs=549 seconds=7.981
gate 15 events=2770 jobs=542 seconds=44.803
gate 16 events=2758 jobs=539 seconds=20.617
gate 17 events=2296 jobs=449 seconds=7.174
gate 18 events=1832 jobs=356 seconds=2.985
gate 19 events=2301 jobs=448 seconds=14.867
gate 20 events=2733 jobs=532 seconds=8.226
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=60.597
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.348
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.643
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.662
exit 0
```

```text
$ python -B tools/reference_oversize.py
15 synthetic oversize examples reproduced.
wall_s=0.141
exit 0
```

```text
$ python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
Matched 2000 synthetic histories and 10 synthetic report groups. {'items': 19960, 'events': 221069, 'legs': 57567, 'diverted': 622, 'braking': 210, 'returned': 11314, 'sent': 5805, 'rejected': 2841, 'late': 3382}
Synthetic report identical
wall_s=5.142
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
wall_s=0.694
exit 0
```

```text
$ python -B tools/reference_cart.py
Express controls matched. Loaded and empty minima and corner radius (15, 17, 1741.4074767267998)
wall_s=0.728
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.577
exit 0
```

```text
$ python -B tools/reference_changes.py
Order-change controls match.
wall_s=0.645
exit 0
```

```text
$ python -B tools/reference_faults.py
Fault controls matched.
wall_s=0.563
exit 0
```

```text
$ python -B tools/reference_battery.py
Battery controls matched.
wall_s=0.361
exit 0
```

```text
$ python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
Battery pilot runs 80 failed 0
| full | 20 | 144000 | 144000 | 3409 | 0 | 27323 | 43700 | 20 |
| half | 20 | 144000 | 144000 | 3549 | 0 | 226506 | 21265 | 20 |
| thirty | 20 | 144000 | 144000 | 3549 | 0 | 295777 | 11905 | 20 |
| mixed | 20 | 149400 | 149400 | 3417 | 44 | 253115 | 4680 | 20 |
wall_s=1.106
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.505
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.066
exit 0
```

```text
$ python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
Supply pilot 60 failed 0
[{'method': 'fixed', 'earlier': 0, 'equal': 20, 'later': 0, 'lastPlaceS': 115454, 'waitS': 41115, 'emptyS': 160018, 'negotiations': 0, 'medianUs': 0, 'maxUs': 0}, {'method': 'oneway', 'earlier': 14, 'equal': 0, 'later': 6, 'lastPlaceS': 113923, 'waitS': 33764, 'emptyS': 160287, 'negotiations': 4712, 'medianUs': 3239.5, 'maxUs': 70322}, {'method': 'twoway', 'earlier': 16, 'equal': 0, 'later': 4, 'lastPlaceS': 113344, 'waitS': 31711, 'emptyS': 158354, 'negotiations': 4712, 'medianUs': 3805.0, 'maxUs': 21086}]
wall_s=1.358
exit 0
```

```text
$ python -B tools/reference_stall.py
Matched 11 stress controls and 50 reduced opposed examples.
wall_s=2.644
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
wall_s=20.1
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=1.595
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 3.92
gate a02_fixed 2448 481 0 4.09
gate a03_oneway 2448 480 0 4.802
gate a02_twoway 2454 483 0 4.981
gate a01_fixed 2601 510 0 5.403
gate a02_oneway 2456 483 0 5.404
gate a03_twoway 2448 480 0 1.497
gate a01_twoway 2601 510 0 6.422
gate a01_oneway 2601 510 0 6.869
gate a04_fixed 2166 425 0 3.845
gate a04_oneway 2166 425 0 4.707
gate a04_twoway 2170 426 0 4.66
gate a06_fixed 2332 459 0 5.218
gate a05_fixed 2891 568 0 7.324
gate a06_oneway 2328 458 0 6.177
gate a06_twoway 2327 457 0 5.976
gate a05_oneway 2891 568 0 8.645
gate a05_twoway 2891 568 0 8.782
gate a07_fixed 2790 546 0 7.156
gate a07_oneway 2788 546 0 8.337
gate a09_fixed 2683 524 1 5.044
gate a07_twoway 2788 546 0 8.339
gate a08_fixed 2225 434 1 8.35
gate b01 2595 509 0 0.338
gate a08_oneway 2227 435 1 8.863
gate a08_twoway 2227 435 1 8.715
gate a10_fixed 2575 505 0 5.514
gate a10_oneway 2577 505 0 6.685
gate b02 2602 510 0 4.631
gate a09_oneway 2683 524 1 11.938
gate a10_twoway 2570 503 0 6.667
gate b03 2456 481 0 5.008
gate b04 2699 530 0 5.11
gate a09_twoway 2683 524 1 11.916
gate b05 2461 486 0 5.163
gate b11 2335 460 0 1.521
gate b07 2160 425 0 3.677
gate b08 2641 518 0 4.137
gate b06 2165 424 0 4.711
gate b17 2695 529 0 0.34
gate b15 2197 429 2 2.254
gate b14 2257 442 0 3.38
gate b10 2379 466 0 5.749
gate b16 2232 437 0 2.445
gate b12 2563 503 0 4.887
gate b09 2873 565 0 7.09
gate b18 2447 480 0 2.981
gate b13 2378 444 0 6.027
gate b20 1302 231 0 3.292
gate b19 2573 503 0 7.744
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=51.85
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=3.43
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
repeat a03_fixed 2448 480 0 3.582
repeat a02_fixed 2460 484 0 3.773
repeat a03_oneway 2448 480 0 4.716
repeat a02_twoway 2460 484 0 4.976
repeat a02_oneway 2460 484 0 5.09
repeat a03_twoway 2448 480 0 1.681
repeat a01_fixed 2601 510 0 5.347
repeat a01_twoway 2601 510 0 6.517
repeat a01_oneway 2601 510 0 6.619
repeat a04_fixed 2170 426 0 3.9
repeat a04_oneway 2162 424 0 4.836
repeat a04_twoway 2162 424 0 4.702
repeat a06_fixed 2343 459 1 5.739
repeat a05_fixed 2891 568 0 7.563
repeat a06_oneway 2332 458 0 6.737
repeat a06_twoway 2344 459 1 6.512
repeat a05_oneway 2891 568 0 9.073
repeat a05_twoway 2891 568 0 9.09
repeat a07_fixed 2786 546 0 7.383
repeat a08_fixed 2227 435 1 4.958
repeat a07_oneway 2786 546 0 8.742
repeat a08_oneway 2230 436 1 5.801
repeat a08_twoway 2226 436 1 5.652
repeat a07_twoway 2786 546 0 8.602
repeat a10_fixed 2588 507 1 5.793
repeat b03 2465 483 0 0.329
repeat b02 2602 510 0 4.595
repeat a10_oneway 2584 507 0 7.024
repeat a10_twoway 2584 507 0 7.133
repeat b01 2597 509 0 6.966
repeat b04 2698 530 0 5.516
repeat b09 2881 567 0 0.372
repeat b07 2166 425 0 3.778
repeat b06 2169 425 0 4.751
repeat b05 2461 486 0 5.35
repeat b11 2330 458 0 0.973
repeat b08 2638 517 0 4.267
repeat a09_fixed 2685 524 1 16.965
repeat a09_oneway 2683 524 1 18.114
repeat b17 2697 529 0 0.994
repeat b16 2241 437 0 2.441
repeat b10 2375 465 0 4.661
repeat b14 2261 443 0 3.562
repeat a09_twoway 2683 524 1 18.033
repeat b12 2571 505 0 5.031
repeat b20 1330 236 0 2.452
repeat b13 2334 433 0 6.607
repeat b18 2458 482 0 3.947
repeat b19 2574 504 0 6.912
repeat b15 2192 428 1 11.108
Rebuilt all 50 S10 controls, qualified True failed []
wall_s=53.822
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
S10 v45 cfcff680e49e8b682 reports=identical qualified=True failed=[]
wall_s=3.552
exit 0
```
