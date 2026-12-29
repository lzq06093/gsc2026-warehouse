# v35 warehouse gate review

Follow [the protocol](../flow_gate.md). The first evaluation uses the first sixty gate ranks. Complete tuning rehearsal and freeze the code before evaluation. The reports describe local development only. Formal GitHub Actions verification remains pending.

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
```

Record each result separately, including anything not run. The earlier S6 and S7 comparison commands require the entire 200-order partition. The v35 restriction on ranks 121 through 200 takes priority for this release. Preserve the earlier report hashes and postpone commands that materialize the reserved input.


## Execution evidence (JST, UTC+9)

Source commit `7fc5ea7b4fd39b3bfd46fe1f1e3f763ea4ab63eb`. Resolve the final evidence commit with `git log -1 --format=%H p3-gate3 -- docs/review_v35.md`. The full hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. S1 `c565a04d813e4c9c8` passed all 431 tests in 351.2674847 s, total 383.167 s. Local development check true. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left the stage at ERROR with s1_complete false. MATLAB exit 1, launcher exit 0. Formal verification was not run. Of 17 planned commands, 15 returned 0. The S6 and S7 comparisons that read all gate ranks were not run in v35. The full Python suite passed 219 checks in 276.786 s wall time.

Code `dist/p1_code_v35.zip` SHA-256 `c3d750be1154a87e8609cfd20b360f065ca150846c6741eabe852eafb9a22c84`. Result `dist/T2_v35_S1_local_results.zip` SHA-256 `fa6b5157941a0f44f8bbc2868c2c77fccba395d7894443e89ecb701fa9a12851`.

The fixed external v33 corpora matched 1040/1040 warehouse histories with 391753 events and 68647 jobs. Errors, mismatches and both audit issue counts were zero. The two runs took 502.1509832 and 533.8907316 s with a combined wall span of 533.951 s. The inputs were supplied as fixed records. No new seed was drawn.

### Tuning rehearsal and synthetic controls

The tuning-only rehearsal ran once for 20 cases before freezing. All six requirements held in the rehearsal (48010 events, 9396 trips, 12 extractions and 133199 checked poses). Total MATLAB rehearsal time including input preparation was 4356.630 s. No warehouse rule changed after the pilot. The separate 1000 synthetic five-order warehouses at seeds 20273501 through 20274500 matched all 113728 events, 17958 trips, 286 calls and 177780 poses, cases 1 through 14 then 15 through 1000. The synthetic 21-job batch and still-image projection ran separately from real evaluation. Synthetic metadata substitutions for version, checkpoint identity and status were rejected.

The first synthetic development pass exposed incorrect expectations for a repeat seed, a mutation target and a two-label Empty order. Corrected the examples against the fixed formulas and retained the negative order. A same-order case now detects repeated use of a box even when there is no fresh order left. Of 26 initial rule mutations that one was missed. After adding this case and an intake-rejected label control all 27 were caught. The independent check also tests the exact numeric seed when MATLAB encodes an integer as a JSON float. A fractional change is rejected. See [decisions](../decisions.md) and [manual cases](../flow_gate.md).

### Gate 3 local evaluation

**Qualified locally**. S9 `c3b1eaf4a9f9d47c8` used the first 60 gate ranks, one invocation with 21 attempted jobs and 0 reused. Start 2026-12-26T23:34:40.322675+09:00, end 2026-12-27T00:41:50.595431+09:00, elapsed 4030.315 s, MATLAB and launcher exits 0. The separate development root reports previousStagesComplete false. The result is `dist/T2_v35_S9_local_results.zip`, SHA-256 `bc76e096c3143b654ef3a43c08d458220f6c63fdb540452b39b5959096ae7313`. No second evaluation. No final evaluation sample. Formal GitHub Actions evaluation remains pending.

All 20 cases passed all six checks. The observed flows cover 5158 box occurrences, 52527 events, 39252 distinct event times summed across cases and 10290 jobs. There were 5110 shipments, 38 completed requests (18 at RET and 20 at problem pallets), 8 other scan exceptions and two intake rejections for arm load, box 163 in case 18 and box 52 in case 19. The order sets overlap. Do not interpret these counts as unique orders or boxes. No lateness or manual handoffs. No extra or split pallets. One fallback in case 12 selected box 119 on a robot at second 6753 instead of a rack. Request waits ranged from 12 to 2168 s. Replaying 12 extractions checked 59072 poses. No inventory losses, duplicates, collisions, instability or replay mismatches were observed. The exercise cannot establish that all other histories will finish.

The full case table, utilization fractions, delays, rejected boxes, choices and hashes are in the three p3_flow reports. The independent six-worker reconstruction used only the tested prefix. No gate observations were used to adjust decisions.

### Film

Checkpoint f18 was replayed directly to `out/film_v35/flow_18.mp4` with `out/film_v35/cover.png` at second 4035. Anonymous order labels, local gate title, pending recalls and robot stops were inspected. The synthetic rehearsal exposed a truncated repeated pallet prefix. The renderer now shortens that prefix without changing the records. The film is silent and uses nonuniform samples for short actions. Decoded 1282 frames at 1920 by 1080, 30 fps. The movie occupies 12275779 bytes. Rendering took 281.3811221 seconds and the render plus decode check took 288.4684265 seconds.

### REVIEW

The inherited S6 and S7 tools read all 200 gate orders. The explicit v35 embargo on ranks 121 through 200 takes precedence. These two commands were not run. No checks were removed from their implementations. The archived checksums and frozen paths were compared independently. Run both full comparisons in a later authorized release.

### Changed files (64)

```text
README.md
docs/computation_versions.md
docs/data_model.md
docs/decisions.md
docs/flow_gate.md
docs/genai/log.md
docs/limitations.md
docs/rack_arm.md
docs/rack_islands.md
docs/review_v35.md
docs/robot_traffic.md
docs/two_arms.md
docs/warehouse_flow.md
docs/warehouse_view.md
results/p3_flow.json
results/p3_flow.md
results/p3_flow_runs.csv
src/+rap/codeVersion.m
src/+rap/flowAttempts.m
src/+rap/flowCase.m
src/+rap/flowCondition.m
src/+rap/flowCrosscheck.m
src/+rap/flowDwell.m
src/+rap/flowEvidence.m
src/+rap/flowRecordArm.m
src/+rap/flowScenario.m
src/+rap/flowSelect.m
src/+rap/flowVerdict.m
src/+rap/probeS1.m
src/+rap/probeS9.m
src/+rap/stageRegistry.m
src/+rap/stageS1.m
src/+rap/stageS9.m
src/+rap/warehouseArm.m
stage_versions.json
tests/fixtures/flow_gate.json
tests/flowGateTest.m
tests/recoveryTest.m
tests/stageRunTest.m
tools/compare_flow.m
tools/film_gate3.m
tools/flow_report.py
tools/package_t1.py
tools/reference_flow_gate.py
tools/reference_islands.py
tools/rehearse_gate3.m
tools/run_local.py
tools/verify_arm.py
tools/verify_cell.py
tools/verify_flow_gate.py
tools/verify_gate.py
tools/verify_gate2.py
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
Tests [('total', 431), ('passed', 431), ('failed', 0), ('incomplete', 0), ('allPassed', True)]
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
....V35_DAMAGE 1 unfinished [0 1 1 1 1 1]
V35_DAMAGE 2 duplicate [1 0 1 1 1 1]
V35_DAMAGE 3 unstable [1 1 0 1 1 1]
V35_DAMAGE 4 handoff [1 1 1 0 1 1]
V35_DAMAGE 5 ordinary exception [1 1 1 1 0 1]
V35_DAMAGE 6 changed log [1 1 1 1 1 0]
All 424 prior test names and 7 new tests passed.
rehearsal 01 all six checks pass, seconds=133.964
rehearsal 02 all six checks pass, seconds=125.455
rehearsal 03 all six checks pass, seconds=113.587
rehearsal 04 all six checks pass, seconds=128.567
rehearsal 05 all six checks pass, seconds=284.370
rehearsal 06 all six checks pass, seconds=371.960
rehearsal 07 all six checks pass, seconds=95.306
rehearsal 08 all six checks pass, seconds=255.931
rehearsal 09 all six checks pass, seconds=141.921
rehearsal 10 all six checks pass, seconds=134.556
rehearsal 11 all six checks pass, seconds=110.519
rehearsal 12 all six checks pass, seconds=338.255
rehearsal 13 all six checks pass, seconds=331.256
rehearsal 14 all six checks pass, seconds=178.289
rehearsal 15 all six checks pass, seconds=433.727
rehearsal 16 all six checks pass, seconds=360.314
rehearsal 17 all six checks pass, seconds=86.051
rehearsal 18 all six checks pass, seconds=188.795
rehearsal 19 all six checks pass, seconds=208.599
rehearsal 20 all six checks pass, seconds=307.695
rehearsal events=48010 trips=9396 calls=12 poses=133199
wall_s=0.323

Synthetic matches=1000 events=113728 trips=17958 calls=286 poses=177780
wall_s=0.973

COMPLETE 21 0
synthetic verdict True [True, True, True, True, True, True]
report sizes [33283, 72244, 14099]
computeVersion rejected Invalid S9 checkpoint f01.
name rejected Invalid S9 checkpoint f01.
status rejected Invalid S9 checkpoint f01.
Rehearsed warehouse computations match local sources

gate stride detected
tuning stride detected
second offset detected
cap inclusive detected
stock notice detected
arrival permutation detected
deadline detected
failure onset detected
failure length detected
failure identity detected
intake eligibility detected
label seed detected
label precedence detected
category detected
min dwell detected
strictly later detected
fresh order detected
same box detected
fallback wrap detected by ValueError
midpoint detected
queue detected
conservation detected
unstable detected
machine detected
ordinary detected
equality detected
empty exemption detected

S6 code and result SHA-256, 3 reports, comparator and computation bytes unchanged 336c5489b34aeb40fca5cbf5a9590b267748ddd627febf796ae33c37879e4a11
S7 code and result SHA-256, 3 reports, comparator and computation bytes unchanged 33d01c3f8dfcde211397a597a149021a28f638cb5add99942193426bf218a2d5
Input and frozen SHA-256 unchanged. Integrity only. No legacy raw rank reconstruction.

S9 v35 c3b1eaf4a9f9d47c8 reports=written qualified=True failed=[]
wall_s=0.349

intake [(18, [{'box': 163, 'reason': 'armLoad'}]), (19, [{'box': 52, 'reason': 'armLoad'}])]
fallback [(12, {'wanted': 'rack', 'actual': 'robot', 'box': 119, 'startS': 6747, 'endS': 6760, 'timeS': 6753, 'candidates': 110, 'selected': 12, 'state': 'Completed', 'waitS': 34})]
late orders []
recall wait range 12 2168
handovers 0 shipments 5110
problems {'recall': 20, 'unreadable': 4, 'mismatch': 4, 'pallets': 21}
p3_flow_runs.csv 34175 c7b92dfa3e9414c0fca4bf23334c06eee762c42afb90cebbc9ff64e152db5e3c
p3_flow.json 73218 5c6231813a2c56515f8ad9c9f05690bdd5d8c7f24b8212a8e4f786c1c045b230
p3_flow.md 14565 e13db14b88148095b120d00b0ce5e1b94322d91b4c080c07408121daf6e1c4e0
zip metadata
S9 False 0 3968.5642876 21
S9 per-job seconds, f01 to f20 and gate [268.711, 94.344, 115.933, 147.252, 296.872, 226.258, 104.088, 206.312, 193.734, 205.28, 157.615, 228.634, 235.846, 152.436, 432.088, 201.559, 127.478, 132.457, 161.811, 278.814, 0.272]
stops in 18 [[7, 4200, 120], [4, 4800, 180], [2, 5400, 240]]
18 requests [{'wanted': 'rack', 'actual': 'rack', 'box': 66, 'startS': 3600, 'endS': 4311, 'timeS': 3955, 'candidates': 178, 'selected': 66, 'state': 'Completed', 'waitS': 96}, {'wanted': 'robot', 'actual': 'robot', 'box': 175, 'startS': 5464, 'endS': 5482, 'timeS': 5473, 'candidates': 144, 'selected': 140, 'state': 'Completed', 'waitS': 12}, {'wanted': 'feed', 'actual': 'feed', 'box': 153, 'startS': 5535, 'endS': 5583, 'timeS': 5559, 'candidates': 2, 'selected': 1, 'state': 'Completed', 'waitS': 20}]

{"renderSeconds":281.3811221,"frames":1282,"width":1920,"height":1080,"fps":30,"bytes":12275779,"elapsedSeconds":288.4684265,"startedJST":"20261227-004208-344","endedJST":"20261227-004656-822"}
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.047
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
Ran 219 tests in 276.426s

OK
Text-level checks only. MATLAB was not executed.
rack.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
rack.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=276.786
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
wall_s=3.729
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.859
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
wall_s=2.069
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.259
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.507
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.219
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.388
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
wall_s=0.182
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.078
exit 0
```

```text
$ python -B tools/reference_flow_gate.py
Gate 3 synthetic controls match (5 scenarios).
wall_s=0.605
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=3.085
gate 02 events=2494 jobs=489 seconds=2.278
gate 03 events=2613 jobs=513 seconds=3.704
gate 04 events=2900 jobs=570 seconds=6.329
gate 05 events=2958 jobs=580 seconds=5.310
gate 06 events=2537 jobs=498 seconds=3.677
gate 07 events=2318 jobs=455 seconds=3.659
gate 08 events=2417 jobs=472 seconds=3.443
gate 09 events=3240 jobs=636 seconds=7.083
gate 10 events=3178 jobs=626 seconds=9.964
gate 11 events=2722 jobs=536 seconds=7.619
gate 12 events=2440 jobs=478 seconds=5.158
gate 13 events=2526 jobs=494 seconds=3.879
gate 14 events=2797 jobs=549 seconds=5.258
gate 15 events=2770 jobs=542 seconds=46.831
gate 16 events=2758 jobs=539 seconds=14.501
gate 17 events=2296 jobs=449 seconds=4.767
gate 18 events=1832 jobs=356 seconds=1.890
gate 19 events=2301 jobs=448 seconds=10.251
gate 20 events=2733 jobs=532 seconds=5.564
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=58.876
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.341
exit 0
```
