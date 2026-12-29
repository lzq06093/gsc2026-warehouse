# E6 review guide | v49

Read [the experiment](../weak_spots.md), [frozen hypotheses](../genai/weak_spots.md), [decisions](../decisions.md), [limitations](../limitations.md) and [JST work log](../genai/log.md). The first intervention is the AI proposal commit a13c5c545c6084b2269e8964c558fa5408aeea11. Inspect that commit before the S18 source commit. All discovery inputs are synthetic. Neither gate is relaunched.

## Reproduction order

1. Keep the dated originals. Run the v33 history subset first. Build controls in a new folder with `python -B tools/reference_weak_spots.py --small out/autopilot/v49-small`. In MATLAB use `addpath('tools','src')` from the root, then use separate sessions for `compare_weak('out/autopilot/v49-small',1:2:999)` and `compare_weak('out/autopilot/v49-small',2:2:1000)`. Pass both observed.jsonl paths after `python -B tools/reference_weak_spots.py --compare out/autopilot/v49-small --logs`. Indices 1 through 1000 use the independent seeds 202749500+i. No discovery input is sampled.
2. Build the source ZIP. Run S1 with a 3600 s outside limit. At the source commit use `python -B tools/run_local.py --stage S18 --timeout-seconds 32400 --exe <installed-matlab>`. It runs the interleaved roster from its packaged files. No tuning, gate or final orders enter S18. Use `python -B tools/reference_weak_spots.py --export out/autopilot/v49-controls` for 180 corresponding independent receipts. Inspect the original with `python -B tools/weak_spot_report.py --inspect out/autopilot/v49-controls`.
3. Preserve the original code, S1 and S18 archives under dist/v49-first before the verification pass. Use the v44 deletion procedure and check the hypotheses as documented. The second pass must preserve all inputs, rejections, deadlines and scoring. Its independent destination is out/autopilot/v49-after. The final report writer has exclusive-create semantics. Use `python -B tools/weak_spot_report.py --write` once on the validated evidence. For read-only verification use the commands below.

### Minimized controls

Keep the original three archives from 1129a469ebe6d9ddcc72fbfd99a6168300e032d6 under dist/v49-first. The observation reader now verifies prior withdrawals explicitly. The original independent controls are retained. The E6 controller and the scoring rules are unchanged. For each distinct duration signature take the first appearance in round order. Alternate these by position between v49-reduce-1.jsonl and v49-reduce-2.jsonl in out/autopilot. Each line contains name, key and level. The files refer to all 46 groups. In MATLAB call `reduce_weak(inputFile,"reduce")` on each. The reader also accepts "replay" for a saved sequence of deletion indices. Copy only the resulting 46 receipts into out/autopilot/v49-reduced, retaining immutable originals. Generate the independent controls with the following two commands using new output folders. The second command uses the first command's result. Check the preserved receipts with the report's read-only comparison.

```text
python -B tools/weak_reductions.py --search out/autopilot/v49-reduction-proofs out/autopilot/v49-reduce-1.jsonl out/autopilot/v49-reduce-2.jsonl
python -B tools/weak_reductions.py --witnesses out/autopilot/v49-min-controls out/autopilot/v49-reduction-proofs
```

Run S1 at the updated source commit with the minimized controls, then repeat the complete S18 roster. Use the original controls for the first pass and a fresh independent export for the second. Compare every deterministic field, including nested observations, signatures, requests, physical trajectories, receipts and station actions. Exclude only measured host runtimes and retain the number of negotiation samples. A successful completion stamp records an experiment, including unfavorable observations.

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

## Execution evidence (JST, UTC+9)

Source commit `8fb4aa86d80701bbb48fb3563891dd1bdb1117d1`. Resolve the final evidence commit with `git log -1 --format=%H p5-weak-spots -- docs/review_v49.md`. The full final hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. All 579 S1 tests passed in 839.0199096 s. The full S1 run took 878.1 s. Computation `c5abe9886226db574`. The local development check passed. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left S1 at ERROR with s1_complete false. MATLAB exited 1 and the launcher exited 0. Formal verification was not run. The 50 command exit codes were all zero. The Python suite passed 324 checks in 421.259 s wall time.

Code `dist/p1_code_v49.zip` SHA-256 `cf84212f33b458d974500f842a61a37274ce805ac45aa992b0e4a2892e918837`. Result `dist/T2_v49_S1_local_results.zip` SHA-256 `5ab6baab1d43dcd9bd0617d5332740b42732b71567ad726bddd0a45e06573e9a`.

### Locked design and archives

The [proposal record](../genai/weak_spots.md) and all sixty Codex inputs were committed at `a13c5c545c6084b2269e8964c558fa5408aeea11` before any proposal trial. The full equal-attempt design and scoring were committed at `229e99f79ec3ee18af384919cfdab1d7b9fd4759`. The source for the first S18 run was `1129a469ebe6d9ddcc72fbfd99a6168300e032d6`. It only renamed a policy variable in the generator after the class block checker read it as a methods declaration. All 187 transitive files for the external comparisons stayed byte-identical. No approved examples, previous results, input limits or seeds were changed.

The initial S1 passed 578/578 tests in 812.1844396 s and took 844.702 s overall, computation `c1ccef3d62eb6d0bd`. The statistics probe produced the same environment ERROR as in the final S1. The three files in dist/v49-first are the original archives. Their SHA-256 values follow.

| Initial archive | SHA-256 |
|---|---|
| p1_code_v49.zip | `cd612b0236eac617a043d582c7ae9d66a0dca959a95d8b25f7316158b3e1983e` |
| T2_v49_S1_local_results.zip | `5d21ab07c7284070ebe772f2813f9301f2e0905ba40746270f04aac9ba7a0aa6` |
| T2_v49_S18_local_results.zip | `9453fd2502387b92cd1dfb86be03cf7fbd103b1457e0bfc3ddc5589782d0ba0a` |

Both S18 launches used `ced9bba4ef0606cf6`. All 192 calculation members agreed byte for byte. The original ran 08:43:40 to 08:53:10 JST on 2026-12-29 in 570.261 s. The complete repeat ran 10:10:50 to 10:20:04 in 553.806 s. The repeat archive dist/T2_v49_S18_local_results.zip has SHA-256 `393d914cfe660017287dfb16f074ab9d1f3bcca43536d541831234b115984942`. Each process exited 0 with 180 completed slots and no reuse. The 171 valid inputs yielded both histories. Every rejection and all non-timing fields, including the simulated timestamps and control receipts, were unchanged. Verification removes only measured host seconds from that equality check. The report reader pins both sets of original source and result hashes. No actual orders, outside services, optional Claude panel, fresh gate or formal release verification were used for E6.

### Interpretation and review priorities

Read the [study](../../results/p5_weak_spots.md), [input and output definitions](../weak_spots.md) and [decisions](../decisions.md). The first pass is the E6 result. REVIEW the uniform finite draws, the 55 unordered rule pairs plus five repeated pairings, and the treatment of supply and heavy mass in the clean reference. Invalid random jobs 05, 12, 16, 19, 21, 37, 52 and 57 combined two incompatible robot interruption modes. Job 46 would remove the whole fleet. All nine still consumed their slots. The 46 signatures include overlapping exposures, with 49 alerts across all three panels. Codex had fewer distinct signatures than random draws. No significance or broad safety claim is warranted.

REVIEW the primary inclusive twofold cutoff, the separate threefold count, the episode rather than a single fault as the grouping unit, and the matching staff receipts. The longest active quiet periods were 60, 60 and 623 seconds in source order. All staff transfers were explained. Every hit was a duration alert. The supplementary last shipment comparison was added after observation and did not affect scores. Thirty-two alerts coincided with a later ordinary shipment. Thirteen had the same shipment clock. Four had no ordinary shipment. These are different quantities. Only level 1 was observed. No controller rule was modified to clear the alerts.

The original reader rejected random20 and random60 with a return timing error although the engines agreed. The public request came after the recorded return. A new one-carton example failed under the old rule. The opt-in check requires a prior drop or cancellation, its order event, a physically completed withdrawal, stable custody, the same destination and an accepted request at the later clock. Altering the cause, carton, withdrawal clock, disposition, request result, destination, completion time, membership or custody now fails. The older gate path still rejects the special case. The two original observations were read again without modifying them. All 342 histories (171 pairs) agreed with independent simulation in each pass.

### Reduction and negative checks

The earlier v44 candidate enumerator and the MATLAB deletion search independently reached identical paths for all 46 representatives, including random13 and ai15 with no possible preserving deletion. Two final cases had no eligible candidates. None of the other final neighbors preserved the same signature. The [reduced controls](../../tests/fixtures/e6_minimized.json) have SHA-256 `34a509f8bb8b0446fd57d053e53a8380527a59f7171e21e6293564f790816097`. All 46 still trip the twofold check and are retained for regression. This is single-deletion minimality. Each independent reduced result was replayed on its own. No repeated deletion trial is an extra proposal.

All 57 Python mutations and 26 MATLAB source mutations were caught. The Python checks changed schemas, field values, conflicts, pairs, seeds, battery charge, masses, times, nominal resets, precedence, custody, thresholds, ordering and the cumulative and per-level counts. A repeated signature initially exposed that distinct-per-level counts needed their own assertion. The MATLAB probes changed the two interval boundaries, the threefold marker, severity order, tie side, exposure times, collision and station checks, shipment and event counts, alarm ordering, the horizon, four deletion fields and ordering, roster order, geometry, mass, due dates and reference activation. Unconditional deletion survived the heavy-only predicate. The two-carton predicate caught it with [1 1 1 1] instead of [2 4]. The 17 deliberate MATLAB evidence changes triggered the indicated loss, duplication, collision, shipment, ledger, physical, count, custody, stall and staff alarms. Two early synthetic checks also corrected source-prefix parsing and a reference alias tie. Neither was used for proposal selection.

### Changed files (76)

```text
README.md
docs/decisions.md
docs/genai/ai_scenarios.json
docs/genai/log.md
docs/genai/random_scenarios.json
docs/genai/rule_scenarios.json
docs/genai/scenario_schema.json
docs/genai/weak_spots.md
docs/review_v49.md
docs/weak_spots.md
results/p5_weak_spots.csv
results/p5_weak_spots.json
results/p5_weak_spots.md
src/+rap/codeVersion.m
src/+rap/probeS1.m
src/+rap/probeS18.m
src/+rap/readScenario.m
src/+rap/scenarioControl.m
src/+rap/scenarioPanel.m
src/+rap/stageRegistry.m
src/+rap/stageS18.m
src/+rap/validateScenario.m
src/+rap/weakCase.m
src/+rap/weakChildren.m
src/+rap/weakFamilies.m
src/+rap/weakFreeze.m
src/+rap/weakGrade.m
src/+rap/weakInput.m
src/+rap/weakMetrics.m
src/+rap/weakReduce.m
src/+rap/weakRoster.m
src/+rap/weakRun.m
stage_versions.json
tests/fixtures/e6_minimized.json
tests/fixtures/weak_spots.json
tests/stageRunTest.m
tests/weakSpotTest.m
tools/compare_weak.m
tools/package_t1.py
tools/reduce_weak.m
tools/reference_flow_gate.py
tools/reference_scenarios.py
tools/reference_weak_spots.py
tools/run_local.py
tools/verify_arm.py
tools/verify_battery.py
tools/verify_cart.py
tools/verify_cell.py
tools/verify_changes.py
tools/verify_faults.py
tools/verify_flow_gate.py
tools/verify_flow_pilots.py
tools/verify_gate.py
tools/verify_gate2.py
tools/verify_gate4.py
tools/verify_heavy.py
tools/verify_islands.py
tools/verify_move.py
tools/verify_oversize.py
tools/verify_pilots.py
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
tools/verify_weak_spots.py
tools/weak_reductions.py
tools/weak_spot_report.py
```

### Local output

```text
v33 indices 1:5:996. Original 103 + 97 = 200 matched, 77320 events, 13474 jobs, 13 last-step recoveries.
Seconds per block, first 145.7390822 and 127.5060538. Repeat 139.6474109 and 111.1128137.
Paired auxiliaries i=1..1000 using 202749500+i. Randomized order counts and one incident family or supply policy.
Independent projection files and reference histories identical in both Python exports (2000 files).
MATLAB 1000+1000 matched twice. 79074 events. 11309 jobs. All auxiliary grades L0.
First MATLAB halves 448.632 and 446.609 seconds. Repeat 829.387 seconds.
Second MATLAB and first receipt comparison identical excluding measured host clock values.
Preflight 321 checks, one variable name triggered the class block scan. The same 321 checks passed after renaming.
Final preflight 324 passed in 596.821 seconds. No earlier assertions removed.
E6 initial 12 MATLAB tests passed in 5.39437 s. With all 46 minimized controls 13 passed in 86.18949 s.
S18 paired study. 180 slots, 9 rejections, 342 histories, 38898 events, 6409 jobs, 83 station calls per pass.
Independent controls were byte-identical across both 180-file exports.
Deterministic roster SHA-256 c100a3142119d6eca01d7a93e2f685218aee93b6ae1cb6451ffab27a961a920b.
Duration alerts after the initial pass and repeat, ordered L0/L1/L2/L3/L4.
random 29/22/0/0/0  unique L1=21  first=1   triple=2  staff=30 required=30
rule   49/11/0/0/0  unique L1=10  first=5   triple=0  staff=5  required=5
ai     44/16/0/0/0  unique L1=16  first=13  triple=6  staff=15 required=15
Duration minimization tried 2251 candidates and accepted 352 deletions. Final neighborhood size 271.
Reduced witnesses 46, cartons 126, paired comparisons 92, events 3215, jobs 402, search exceptions 0.
Independent timing search 56.693 s. MATLAB worker wall seconds 4614.167 and 2212.472.
Mutation results on auxiliary receipts
charge Different observation
rev events[0] value
wrong arrivals[0] value
idonly duplicate or unknown arrival
missing Different observation
state Different observation
clock event clock totals
route tracks[0] value
digest inputSha value
stall Different observation
job Different observation
classifier Different severity or signature
grouping Different severity or signature
nominal Different observation
source Premises
label labels width
side Oversize busyS
requests Different observation
counts report.battery.minimum width
19
Damage results on the initial S18 summary
unapproved release => Incomplete S18 or changed proposal panel
stage => Incomplete S18 or changed proposal panel
calculation => Incomplete S18 or changed proposal panel
run => Incomplete S18 or changed proposal panel
resume => Incomplete S18 or changed proposal panel
boolean count => Incomplete S18 or changed proposal panel
signature => Incomplete S18 or changed proposal panel
non-finite clock => Incomplete S18 or changed proposal panel
missing => Incomplete S18 or changed proposal panel
reorder => Expected ordered E6 checkpoint rule01
duplicate => Expected ordered E6 checkpoint rule01
halted => Expected ordered E6 checkpoint random01
retry => Expected ordered E6 checkpoint random01
run label => Expected ordered E6 checkpoint ai01
duration => Inconsistent durations
ordinal => Checkpoint identity random01
source => Checkpoint identity random01
off budget => A rejected attempt ran
refused => Changed admission random05
redrawn => Changed admission random05
clean only => Missing pair
false level => Severity or group random01
changed group => Severity or group random01
changed wait => Grading evidence random01
missing event => Grading evidence random01
changed proposals => Incomplete S18 or changed proposal panel
Rejected 26 archive mutations and accepted the untouched run.
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.054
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
Ran 324 tests in 420.802s

OK
Text-level checks only. MATLAB was not executed.
wall_s=421.259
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
wall_s=3.66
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
wall_s=179.793
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=3.901
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.635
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
wall_s=1.898
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.246
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.479
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.192
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.369
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.126
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.186
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.08
exit 0
```

```text
$ python -B tools/reference_flow_gate.py
Gate 3 synthetic controls match (5 scenarios).
wall_s=0.589
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=3.074
gate 02 events=2494 jobs=489 seconds=2.119
gate 03 events=2613 jobs=513 seconds=3.980
gate 04 events=2900 jobs=570 seconds=8.057
gate 05 events=2958 jobs=580 seconds=6.633
gate 06 events=2537 jobs=498 seconds=3.949
gate 07 events=2318 jobs=455 seconds=5.065
gate 08 events=2417 jobs=472 seconds=5.418
gate 09 events=3240 jobs=636 seconds=10.874
gate 10 events=3178 jobs=626 seconds=15.392
gate 11 events=2722 jobs=536 seconds=11.749
gate 12 events=2440 jobs=478 seconds=7.686
gate 13 events=2526 jobs=494 seconds=6.089
gate 14 events=2797 jobs=549 seconds=7.939
gate 15 events=2770 jobs=542 seconds=43.067
gate 16 events=2758 jobs=539 seconds=20.682
gate 17 events=2296 jobs=449 seconds=7.058
gate 18 events=1832 jobs=356 seconds=3.008
gate 19 events=2301 jobs=448 seconds=14.453
gate 20 events=2733 jobs=532 seconds=8.491
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=58.876
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.322
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.61
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.37
exit 0
```

```text
$ python -B tools/reference_oversize.py
15 synthetic oversize examples reproduced.
wall_s=0.125
exit 0
```

```text
$ python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
Matched 2000 synthetic histories and 10 synthetic report groups. {'items': 19960, 'events': 221069, 'legs': 57567, 'diverted': 622, 'braking': 210, 'returned': 11314, 'sent': 5805, 'rejected': 2841, 'late': 3382}
Synthetic report identical
wall_s=4.33
exit 0
```

```text
$ python -B tools/reference_priority.py
Six service-class controls matched.
wall_s=0.449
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
wall_s=0.353
exit 0
```

```text
$ python -B tools/reference_cart.py
Express controls matched. Loaded and empty minima and corner radius (15, 17, 1741.4074767267998)
wall_s=0.719
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.318
exit 0
```

```text
$ python -B tools/reference_changes.py
Order-change controls match.
wall_s=0.606
exit 0
```

```text
$ python -B tools/reference_faults.py
Fault controls matched.
wall_s=0.543
exit 0
```

```text
$ python -B tools/reference_battery.py
Battery controls matched.
wall_s=0.326
exit 0
```

```text
$ python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
Battery pilot runs 80 failed 0
| full | 20 | 144000 | 144000 | 3409 | 0 | 27323 | 43700 | 20 |
| half | 20 | 144000 | 144000 | 3549 | 0 | 226506 | 21265 | 20 |
| thirty | 20 | 144000 | 144000 | 3549 | 0 | 295777 | 11905 | 20 |
| mixed | 20 | 149400 | 149400 | 3417 | 44 | 253115 | 4680 | 20 |
wall_s=0.433
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.479
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.05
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
wall_s=2.507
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
wall_s=14.768
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=1.565
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 3.446
gate a02_fixed 2448 481 0 3.624
gate a03_oneway 2448 480 0 4.35
gate a02_twoway 2454 483 0 4.806
gate a02_oneway 2456 483 0 4.861
gate a03_twoway 2448 480 0 1.498
gate a01_fixed 2601 510 0 5.24
gate a01_oneway 2601 510 0 6.405
gate a01_twoway 2601 510 0 6.409
gate a04_fixed 2166 425 0 4.081
gate a04_oneway 2166 425 0 4.866
gate a04_twoway 2170 426 0 4.678
gate a06_fixed 2332 459 0 5.175
gate a05_fixed 2891 568 0 7.421
gate a06_oneway 2328 458 0 6.14
gate a06_twoway 2327 457 0 6.015
gate a05_oneway 2891 568 0 8.943
gate a05_twoway 2891 568 0 8.988
gate a07_fixed 2790 546 0 7.139
gate a07_oneway 2788 546 0 8.792
gate a09_fixed 2683 524 1 5.2
gate a07_twoway 2788 546 0 8.51
gate a08_fixed 2225 434 1 8.639
gate a08_oneway 2227 435 1 8.955
gate a08_twoway 2227 435 1 9.126
gate b03 2456 481 0 0.988
gate a10_fixed 2575 505 0 5.763
gate a10_oneway 2577 505 0 6.833
gate b02 2602 510 0 4.756
gate a09_oneway 2683 524 1 12.133
gate a10_twoway 2570 503 0 6.603
gate b01 2595 509 0 6.777
gate a09_twoway 2683 524 1 11.989
gate b04 2699 530 0 5.124
gate b05 2461 486 0 5.363
gate b07 2160 425 0 3.566
gate b08 2641 518 0 3.996
gate b06 2165 424 0 4.52
gate b10 2379 466 0 4.395
gate b12 2563 503 0 3.371
gate b16 2232 437 0 2.362
gate b14 2257 442 0 3.411
gate b11 2335 460 0 5.006
gate b09 2873 565 0 7.162
gate b15 2197 429 2 4.054
gate b13 2378 444 0 6.424
gate b20 1302 231 0 3.312
gate b17 2695 529 0 4.479
gate b18 2447 480 0 4.829
gate b19 2573 503 0 5.118
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=48.523
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=3.279
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
repeat a03_fixed 2448 480 0 3.449
repeat a02_fixed 2460 484 0 3.661
repeat a03_oneway 2448 480 0 4.486
repeat a02_twoway 2460 484 0 4.879
repeat a01_fixed 2601 510 0 4.998
repeat a02_oneway 2460 484 0 5.04
repeat a03_twoway 2448 480 0 1.673
repeat a01_oneway 2601 510 0 6.37
repeat a01_twoway 2601 510 0 6.373
repeat a04_fixed 2170 426 0 3.782
repeat a04_oneway 2162 424 0 4.693
repeat a04_twoway 2162 424 0 4.752
repeat a06_fixed 2343 459 1 5.592
repeat a05_fixed 2891 568 0 7.382
repeat a06_oneway 2332 458 0 6.542
repeat a05_oneway 2891 568 0 8.517
repeat a05_twoway 2891 568 0 8.745
repeat a06_twoway 2344 459 1 6.735
repeat a07_fixed 2786 546 0 7.221
repeat a08_fixed 2227 435 1 4.691
repeat a07_oneway 2786 546 0 8.542
repeat a08_oneway 2230 436 1 5.817
repeat a08_twoway 2226 436 1 5.598
repeat a07_twoway 2786 546 0 8.58
repeat a10_fixed 2588 507 1 5.931
repeat a10_oneway 2584 507 0 7.0
repeat b02 2602 510 0 4.712
repeat a10_twoway 2584 507 0 6.95
repeat b01 2597 509 0 6.654
repeat b03 2465 483 0 5.099
repeat b07 2166 425 0 3.407
repeat b09 2881 567 0 0.335
repeat b05 2461 486 0 5.154
repeat b04 2698 530 0 5.338
repeat a09_fixed 2685 524 1 16.735
repeat b06 2169 425 0 5.02
repeat b11 2330 458 0 0.905
repeat a09_oneway 2683 524 1 17.92
repeat b08 2638 517 0 4.275
repeat b10 2375 465 0 4.623
repeat b14 2261 443 0 3.543
repeat a09_twoway 2683 524 1 18.009
repeat b16 2241 437 0 2.394
repeat b12 2571 505 0 5.074
repeat b19 2574 504 0 2.183
repeat b20 1330 236 0 2.458
repeat b17 2697 529 0 4.785
repeat b18 2458 482 0 4.81
repeat b13 2334 433 0 10.304
repeat b15 2192 428 1 11.719
Rebuilt all 50 S10 controls, qualified True failed []
wall_s=53.855
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
S10 v45 cfcff680e49e8b682 reports=identical qualified=True failed=[]
wall_s=3.293
exit 0
```

```text
$ python -B tools/reference_pallet.py
pilot E1/E2 uniform, enumeration, sampling and capacity controls matched.
wall_s=0.297
exit 0
```

```text
$ python -B tools/reference_repair.py
pilot repair motion and stability examples matched.
wall_s=1.928
exit 0
```

```text
$ python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
pilot 10 files, E1/E2 50 orders each with four rates, E4 {'scenarios': 297, 'missing': 3, 'independent': 100, 'singleRemovals': 2357, 'independentRemovals': 100, 'disagreements': 73, 'kinds': {'4': 50, '5': 50, '6': 50, '1': 49, '2': 49, '3': 49}, 'restoreFailures': {'0': 59, '1': 232, '2': 6}, 'rebuild': {'automatic': 73, 'moves': 4607, 'seconds': 69670.79058783219, 'added': 2, 'minMargin': 5}, 'restore': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}, 'local': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}}
wall_s=23.358
exit 0
```

```text
$ python -B tools/reference_jitter.py
Physical feed prefix, timed pickup and drop and common-carton controls matched.
wall_s=0.413
exit 0
```

```text
$ python -B tools/reference_flow_experiments.py
pilot E3 settings, E5 levels, E8 windows and synthetic controls matched.
wall_s=0.307
exit 0
```

```text
$ python -B tools/flow_pilot_report.py --compare out/autopilot/v47-controls
pilot S14 {'ok': 1080, 'reproduced': 1080, 'events': 3353528, 'jobs': 507439, 'delays': 930354}
pilot S15 {'ok': 280, 'reproduced': 94, 'events': 669455, 'jobs': 131298, 'delays': 0}
pilot S16 {'ok': 220, 'reproduced': 80, 'events': 526281, 'jobs': 103242, 'delays': 0}
pilot checked 360 E3 triplets, 280 E5 observations and 210 E8 slots
wall_s=58.715
exit 0
```

```text
$ python -B tools/reference_execution.py
Four synthetic floor schedules and eight grant tables matched.
wall_s=0.324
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
wall_s=18.797
exit 0
```

```text
$ python -B tools/reference_scenarios.py
random 60 invalid [(5, 'overlap'), (12, 'overlap'), (16, 'overlap'), (19, 'overlap'), (21, 'overlap'), (37, 'overlap'), (46, 'fleet'), (52, 'overlap'), (57, 'overlap')]
rule 60 invalid []
ai 60 invalid []
wall_s=0.286
exit 0
```

```text
$ python -B tools/reference_weak_spots.py
Weak-spot schema, hand projection and 46 reduced duration controls matched.
wall_s=2.475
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
wall_s=2.026
exit 0
```
