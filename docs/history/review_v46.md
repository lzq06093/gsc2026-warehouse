# P5 pallet experiments review | v46 pilot

See the [pallet protocol](../experiments_cell.md), [decision record](../decisions.md) and [work log](../genai/log.md). Keep the independent controls outside the source package. Use distinct fresh folders for regeneration. The earlier gate comparisons are read-only. The tests and all three new stages use no final orders.

```text
py -3.13 -B tools/reference_pallet.py --export out/autopilot/v46-ind
py -3.13 -B tools/reference_repair.py --export out/autopilot/v46-repairs-pilot
py -3.13 -B tools/reference_pallet.py --batch out/autopilot/v46-batch.jsonl
py -3.13 -B tools/reference_repair.py --batch out/autopilot/v46-repair-small.jsonl
addpath('tools')
compare_pallet_pilots('out/autopilot/v46-batch.jsonl','pallet',1:1000)
compare_pallet_pilots('out/autopilot/v46-repair-small.jsonl','repair',1:1000)
```

Use the full paths returned by the two comparisons with audit_pilots.synthetic. The helper checks that every case appears exactly once. Each synthetic sample profile uses 257 replicates. The tuning pilot uses the full 100000 draws per pallet.

For local execution, archive the clean source with `python -B tools/package_t1.py` at the code commit. Run `python -B tools/run_local.py --stage S1 --timeout-seconds 3600` first. For the explicit tuning pilots choose S11, S12 or S13 with a timeout long enough for the full batch. Each order has one checkpoint. To continue an interrupted original work copy, enter its p1 folder in MATLAB and call START_HERE with the same explicit stage. The launcher continues session-budget breaks automatically. Keep the pre-evidence archive and local results. Use the exclusive writer on a fresh destination only, then compare the saved files below. No final configuration file belongs in a pilot run.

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
```

## Execution evidence (JST, UTC+9)

Source commit `67a0be8b20a665c6448c914217650c49cbdd02c0`. Resolve the final evidence commit with `git log -1 --format=%H p5-cell-experiments -- docs/review_v46.md`. The full final hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. All 542 S1 tests passed in 765.9747185 s. The full S1 run took 800.468 s. Computation `c989b16108d83b9f6`. The local development check passed. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left S1 at ERROR with s1_complete false. MATLAB exited 1 and the launcher exited 0. Formal verification was not run. The 42 command exit codes were all zero. The Python suite passed 295 checks in 831.961 s wall time.

Code `dist/p1_code_v46.zip` SHA-256 `eb93d89130e264cbb6b159032c9fb72153525a65aebc0fce22148bafa47680a3`. Result `dist/T2_v46_S1_local_results.zip` SHA-256 `5b6596d151095b24d4e09a6104a1d0176ecb0f7da96feb365c6ee44db1e249e3`.

### Scope and design review

Only tuning data and synthetic controls were used for new experiments. The negative permission tests created no approval. No pilot work folder contained the source order file. The valid final-reader data path, reserved evaluation, and physical station were not run. Read [pilot methods, hand checks, timings and limits](../experiments_cell.md) before interpreting these development-only numbers. The original gate reports were compared with their archived results. S9 and S10 were not launched.

REVIEW. The project chose the existing two buffers, strict pose preflight and a terminal handoff on an exhausted path. Unstable or inaccessible strict restoration is marked and uses the same local start. The rebuild baseline retains original ordinals for B0. A partial prefix before handoff has no observed human completion time. These decisions, the probability coupling, the two budget definitions, threshold ranks and seeds are listed in [decisions](../decisions.md).

### Initial series and resolution

The first source commit was `0b5eb867d6ae5924597a5b4ae85dd025044cb90a`. The first S1 used 746.0098508 seconds for project tests. The unavailable statistics probe left the same local-only status as the corrected run. First S11 and S12 were complete. The S13 run of 2026-12-28T20:29:09 to 21:13:41 reported rap:PlacementInput on ranks 8, 9 and 13 only. MATLAB and the launcher returned 1. Each of the three affected orders had a one-carton last deck. A scalar indexed by false produced a zero-by-zero array. The contact solver requires a zero-by-one vector for an empty deck. No other stage reported this problem.

All original archives were moved intact into dist/v46-first and checked before and after. Times in both tables are seconds.

| File under dist/v46-first | SHA-256 | Computation | Elapsed | Status |
|---|---|---|---:|---|
| p1_code_v46.zip | 6be2f1a7628233bc4640210636d426597d7d7328421b0d6ec8397274c90f1f7f | - | - | code |
| T2_v46_S1_local_results.zip | d066a5062bd5474e07d719335981a8c6651950c95893bf3f76864a4ea39cabe9 | c1ddce5706e48e097 | 794.626 | 542/542, ERROR |
| T2_v46_S11_local_results.zip | 436705a320b34cb00e0d0a905242d6c4ac546d7f643848b353d77014562c305f | c5529190711c312e1 | 100.702 | 50/50 |
| T2_v46_S12_local_results.zip | a777df607f19b3ff9acdd28cd1b93fa055579dc5b44722d2ae69a3756a855981 | ca7a949223567a876 | 196.107 | 50/50 |
| T2_v46_S13_local_results.zip | 3f2757f9d889465776636eb4cc74915b6b0faecc4f1b11c55edeaafea1a21c2d | c9cb2b3530362cc61 | 2671.709 | 47/50, ERROR |

The isolated single-carton case reproduced the original exception. The new assertion failed on the original implementation in repairTest/removal. Selecting the column explicitly returned [1 1 1 0 1 1 0] with zero residual. All four repair tests then passed. The three isolated surveys (39, 53 and 56 rows) agreed with the corrected S13, including the 1, 3 and 2 differences respectively. The contact solver and all thresholds stayed unchanged. The original 47 successful S13 detail objects and the 100 S11 and S12 detail objects agreed with the new ones, excluding run metadata. The repeated S1 and pilot results refer to one consistent source package.

### Corrected tuning pilot

All three stages were COMPLETE, each with 50 distinct fresh checkpoints, MATLAB and launcher exit 0, and the same authenticated tuning input. The numeric input SHA-256 was 0db69266a5478cefa91c632895a8700d3cbc92e8f69671f8ae22e1560f2a99f9. The 50 tuning keys were checked against the v16 S5 archive and the frozen key digest. Synthetic checkpoint interruptions on all three stages resumed after 3 completed and 47 remaining, with no duplicate execution.

| Archive | SHA-256 | Computation | Elapsed | Work | Longest order |
|---|---|---|---:|---:|---:|
| dist/T2_v46_S11_local_results.zip | 09b1abc00b733669295976c620c60b17e822df94ff9dd9ec3b02a43a9db9298f | c5529190711c312e1 | 94.277 | 77.0390559 | 3.6151636 |
| dist/T2_v46_S12_local_results.zip | 61f72aef084d10a1aa14c6a2a7393cf58e448846f85780af326864c22a3523f6 | ca7a949223567a876 | 196.06 | 175.0523627 | 7.3443656 |
| dist/T2_v46_S13_local_results.zip | 613e7bd62dadf813bac19bfe89ff543f8b6428fde466b8c293affcabcc62f4d7 | cb9b716b92c066e19 | 2680.782 | 2656.064619 | 182.4763672 |

E1 and E2 matched the independent full calculations, including every subset check, sample moment, interval, fill, choice and frontier. Every removal and trace was replayed for E4. The two prespecified panels of 100 matched. After the singleton error, a supplemental local check used the complement, with no changes to the primary records. For each remaining paired trial call reference_repair.controls on the independently computed deck, original indices and requested IDs. For each remaining deletion compare reference_safety.stable and its exact rational balanced predicate with the two reported flags. Include blocked-lift and custody checks. All 297 triplets and 2357 deletions matched. A separate parse of all nine CSVs agreed with the full-precision stages within the display precision. The summary records 73 genuine disagreements between the two different stability definitions, all retained.

### Controls, deliberate damage and recovered errors

The v33 controls used global indices 1:5:996, split as 1:5:511 and 4:5:484 in the two authenticated input files. Original and corrected runs both matched 200/200 warehouses, 77320 events and 13474 trips. MATLAB comparison times were initially 164.2374 and 142.7777, then 151.4595854 and 133.5242217 seconds.

The controls below were run twice under the two code revisions. All original observations matched again. Use one-based index i. The E1/E2 seed was 202746000+i with 257 synthetic draws. The E4 seeds were 202746900+i for boxes and 202750000+i for requests, with fixed anchors 1 through 3. The synthetic source hashes were 2c287e2eceb8bedaf077713049831bb558fadf38628ce660898eb3d6f2859feb and a5aef335e3af2b6ae0fc90ded905baaf9a3b7ba8d1cbc726ea25738da00c4bf1. Initial MATLAB loops took 282.187 and 770.974 s. Corrected loops took 268.633 and 719.612 s. The new checks cover every deletion, including 335 singleton controls.

The six pinned permit changes were rejected. With commit equality replaced by true in an isolated copy, finalLockTest/mismatch failed as required. Budget mutations (cost, minus-one miss, frontier and fill) raised rap:PilotBudget. Timing raised rap:RepairTiming. A covered lift, wrong return, wrong replacement or pallet identity raised rap:RepairTrace. The extra deletion replay rejected altered obstruction, geometric state, equilibrium and residual. The numerical E1, selection and motion changes below were also detected. The initial tuning key search was narrowed to object keys. The MATLAB launcher used registry strings to avoid a cell-valued label. A list-valued equilibrium key in Python was converted to immutable rows. The exact sample selection stayed byte-identical (SHA-256 3db66d39be7d775face467889078d827d04bc7a50ce57f76cda2ea5fe7e88463). This normalization was also tested on nested JSON rows in the supplemental synthetic audit. An earlier Python preflight disputed a changed diagnostic prefix on three negative inputs. The expected diagnostic was restored, and all 295 tests passed before the first S1.

A separate CSV verifier initially accumulated seconds using plain incremental addition. This differed from the archived sum by one to three last-place units. Adding the exact recorded binary values as rational numbers and rounding once reproduced every total without changing any reported number. Nine additional bridge controls (SHA-256 8ccdf7956d62503a0e4966a05d05bc0d714e9192411650a523761411e473ba00) are specified in the pallet protocol. They were added after noticing that the 59 strict pilot successes required no buffer action. No scenario, decision or criterion was changed. Total time for the sequential command list was 1365.761 s.

### Changed files (89)

```text
README.md
docs/decisions.md
docs/experiments_cell.md
docs/genai/log.md
docs/review_v46.md
results/p5_cell_pilot.json
results/p5_e1_01_pilot.csv
results/p5_e1_03_pilot.csv
results/p5_e1_05_pilot.csv
results/p5_e1_10_pilot.csv
results/p5_e2_01_pilot.csv
results/p5_e2_03_pilot.csv
results/p5_e2_05_pilot.csv
results/p5_e2_10_pilot.csv
results/p5_e4_pilot.csv
src/+rap/assertFinalPermit.m
src/+rap/auditBudget.m
src/+rap/auditRepair.m
src/+rap/budgetExperiment.m
src/+rap/codeVersion.m
src/+rap/enumerateErc.m
src/+rap/ercControl.m
src/+rap/ercExperiment.m
src/+rap/ercSample.m
src/+rap/finalOrders.m
src/+rap/palletExample.m
src/+rap/pilotBoxes.m
src/+rap/pilotDecks.m
src/+rap/pilotOrder.m
src/+rap/pilotPlan.m
src/+rap/pilotStratum.m
src/+rap/probeS1.m
src/+rap/probeS11.m
src/+rap/probeS12.m
src/+rap/probeS13.m
src/+rap/removalSurvey.m
src/+rap/repairExample.m
src/+rap/repairExperiment.m
src/+rap/repairLedger.m
src/+rap/repairMargin.m
src/+rap/repairPlans.m
src/+rap/repairRequests.m
src/+rap/seededUniform.m
src/+rap/stageRegistry.m
src/+rap/stageS11.m
src/+rap/stageS12.m
src/+rap/stageS13.m
stage_versions.json
tests/ercExperimentTest.m
tests/finalLockTest.m
tests/fixtures/pallet_pilots.json
tests/fixtures/repair_pilots.json
tests/repairTest.m
tests/stageRunTest.m
tools/audit_pilots.py
tools/compare_pallet_pilots.m
tools/package_t1.py
tools/pallet_report.py
tools/reference_pallet.py
tools/reference_repair.py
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
```

### Local output

```text
Corrected synthetic audit
pilot {'choices': 80000, 'sampleRows': 4000, 'matched': 1000}
unchanged pre-existing observations 1000
pilot {'removals': 1997, 'singleton': 335, 'motions': 6877, 'restoreFailed': 353, 'matched': 1000}
unchanged pre-existing observations 1000
Damaged program and evidence
uniform warmup caught
uniform divisor caught
risks caught
low probability caught
pair tax caught
own exemption caught
variance caught
stratum caught
minus-one caught
budget fallback caught
frontier caught
paired cap caught
exhaustive threshold caught
restore failure caught
unloading order caught
motion count caught
grip caught
minimum clearance caught
staff receipt caught
E1 corruption 5 caught
E1 corruption 8 caught
E1 corruption 11 caught
E1 corruption 13 caught
E1 corruption 15 caught
E1 corruption 18 caught
E1 corruption 23 caught
First and corrected archives
S11 unchanged detail objects 50 newly resolved []
S12 unchanged detail objects 50 newly resolved []
S13 unchanged detail objects 47 newly resolved [8, 9, 13]
pilot extended audit {'additional cases': 197, 'additional removals': 2257, 'paired': 297, 'removals': 2357, 'motion legs': 105175, 'actions': 14713}
Elapsed 33.6042257
CSV and totals
rebuild exact rational time rounded once 69670.79058783219
restore exact rational time rounded once 73009.33512706138
local exact rational time rounded once 73009.33512706138
{'pallet-rate': 476, 'order-rates': 200, 'picks': 4000, 'front points': 1251, 'removals': 2357, 'trials': 297, 'policies': 891, 'missing': 3, 'discordance': 73}
geometric,static {(0, 0): 1605, (1, 1): 679, (0, 1): 73}
all stages [('S11', 1.502952), ('S12', 3.364585), ('S13', 47.780808)]
pilot checksum check a0bffdc520ac16b3618b9c6768fe43c910a84307a57f87f10dfdac6211414ade
Nine supplemental bridge cases
pilot {'removals': 27, 'singleton': 0, 'motions': 99, 'restoreFailed': 3, 'matched': 9}
1 0 0 3 [20, 0, 150, 0] False
2 0 0 3 [70, 0, 150, 0] False
3 0 0 3 [100, 0, 150, 0] False
4 0 0 3 [150, 0, 150, 0] False
5 0 0 3 [170, 0, 150, 0] False
6 0 0 3 [220, 0, 150, 0] False
7 1 0 3 [0, 300, 0, 0] True
8 1 0 3 [0, 300, 0, 0] True
9 1 0 3 [0, 300, 0, 0] True
strict 6 distinct, 3 fallbacks
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.079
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

----------------------------------------------------------------------
Ran 295 tests in 831.231s

OK
Text-level checks only. MATLAB was not executed.
wall_s=831.961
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
wall_s=5.798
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
wall_s=229.45
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=7.271
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=2.364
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
wall_s=2.742
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.387
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.746
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.291
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.586
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.209
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.301
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.127
exit 0
```

```text
$ python -B tools/reference_flow_gate.py
Gate 3 synthetic controls match (5 scenarios).
wall_s=0.888
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=4.499
gate 02 events=2494 jobs=489 seconds=3.295
gate 03 events=2613 jobs=513 seconds=5.492
gate 04 events=2900 jobs=570 seconds=9.546
gate 05 events=2958 jobs=580 seconds=7.920
gate 06 events=2537 jobs=498 seconds=5.500
gate 07 events=2318 jobs=455 seconds=5.350
gate 08 events=2417 jobs=472 seconds=5.147
gate 09 events=3240 jobs=636 seconds=10.538
gate 10 events=3178 jobs=626 seconds=15.032
gate 11 events=2722 jobs=536 seconds=11.365
gate 12 events=2440 jobs=478 seconds=7.530
gate 13 events=2526 jobs=494 seconds=5.947
gate 14 events=2797 jobs=549 seconds=7.725
gate 15 events=2770 jobs=542 seconds=52.198
gate 16 events=2758 jobs=539 seconds=21.107
gate 17 events=2296 jobs=449 seconds=7.214
gate 18 events=1832 jobs=356 seconds=2.941
gate 19 events=2301 jobs=448 seconds=15.347
gate 20 events=2733 jobs=532 seconds=6.598
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=70.279
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.506
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.931
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.623
exit 0
```

```text
$ python -B tools/reference_oversize.py
15 synthetic oversize examples reproduced.
wall_s=0.211
exit 0
```

```text
$ python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
Matched 2000 synthetic histories and 10 synthetic report groups. {'items': 19960, 'events': 221069, 'legs': 57567, 'diverted': 622, 'braking': 210, 'returned': 11314, 'sent': 5805, 'rejected': 2841, 'late': 3382}
Synthetic report identical
wall_s=6.324
exit 0
```

```text
$ python -B tools/reference_priority.py
Six service-class controls matched.
wall_s=0.688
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
wall_s=0.519
exit 0
```

```text
$ python -B tools/reference_cart.py
Express controls matched. Loaded and empty minima and corner radius (15, 17, 1741.4074767267998)
wall_s=1.08
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.507
exit 0
```

```text
$ python -B tools/reference_changes.py
Order-change controls match.
wall_s=0.925
exit 0
```

```text
$ python -B tools/reference_faults.py
Fault controls matched.
wall_s=0.815
exit 0
```

```text
$ python -B tools/reference_battery.py
Battery controls matched.
wall_s=0.499
exit 0
```

```text
$ python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
Battery pilot runs 80 failed 0
| full | 20 | 144000 | 144000 | 3409 | 0 | 27323 | 43700 | 20 |
| half | 20 | 144000 | 144000 | 3549 | 0 | 226506 | 21265 | 20 |
| thirty | 20 | 144000 | 144000 | 3549 | 0 | 295777 | 11905 | 20 |
| mixed | 20 | 149400 | 149400 | 3417 | 44 | 253115 | 4680 | 20 |
wall_s=0.763
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.724
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.509
exit 0
```

```text
$ python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
Supply pilot 60 failed 0
[{'method': 'fixed', 'earlier': 0, 'equal': 20, 'later': 0, 'lastPlaceS': 115454, 'waitS': 41115, 'emptyS': 160018, 'negotiations': 0, 'medianUs': 0, 'maxUs': 0}, {'method': 'oneway', 'earlier': 14, 'equal': 0, 'later': 6, 'lastPlaceS': 113923, 'waitS': 33764, 'emptyS': 160287, 'negotiations': 4712, 'medianUs': 3239.5, 'maxUs': 70322}, {'method': 'twoway', 'earlier': 16, 'equal': 0, 'later': 4, 'lastPlaceS': 113344, 'waitS': 31711, 'emptyS': 158354, 'negotiations': 4712, 'medianUs': 3805.0, 'maxUs': 21086}]
wall_s=1.016
exit 0
```

```text
$ python -B tools/reference_stall.py
Matched 11 stress controls and 50 reduced opposed examples.
wall_s=3.79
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
wall_s=22.186
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=2.377
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 5.065
gate a02_fixed 2448 481 0 5.225
gate a03_oneway 2448 480 0 6.28
gate a02_twoway 2454 483 0 6.307
gate a02_oneway 2456 483 0 6.618
gate a01_fixed 2601 510 0 6.73
gate a03_twoway 2448 480 0 1.645
gate a01_twoway 2601 510 0 7.922
gate a01_oneway 2601 510 0 8.248
gate a04_fixed 2166 425 0 4.027
gate a04_twoway 2170 426 0 4.854
gate a04_oneway 2166 425 0 4.888
gate a06_fixed 2332 459 0 5.378
gate a05_fixed 2891 568 0 7.615
gate a06_oneway 2328 458 0 6.562
gate a06_twoway 2327 457 0 6.348
gate a05_oneway 2891 568 0 8.982
gate a05_twoway 2891 568 0 9.152
gate a07_fixed 2790 546 0 7.396
gate a07_oneway 2788 546 0 8.735
gate a09_fixed 2683 524 1 5.148
gate a07_twoway 2788 546 0 8.647
gate a08_fixed 2225 434 1 8.649
gate a08_oneway 2227 435 1 9.309
gate a08_twoway 2227 435 1 9.184
gate b03 2456 481 0 0.991
gate a10_fixed 2575 505 0 5.886
gate b05 2461 486 0 0.632
gate a10_oneway 2577 505 0 6.881
gate a09_oneway 2683 524 1 12.48
gate a10_twoway 2570 503 0 6.918
gate b02 2602 510 0 4.807
gate b01 2595 509 0 6.752
gate a09_twoway 2683 524 1 12.249
gate b06 2165 424 0 4.393
gate b04 2699 530 0 5.325
gate b07 2160 425 0 3.754
gate b08 2641 518 0 4.233
gate b14 2257 442 0 3.42
gate b11 2335 460 0 5.079
gate b10 2379 466 0 5.878
gate b16 2232 437 0 2.501
gate b15 2197 429 2 3.953
gate b12 2563 503 0 5.008
gate b09 2873 565 0 7.273
gate b13 2378 444 0 6.354
gate b20 1302 231 0 3.552
gate b17 2695 529 0 4.705
gate b18 2447 480 0 4.716
gate b19 2573 503 0 8.919
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=59.209
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=4.734
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
repeat a03_fixed 2448 480 0 5.072
repeat a02_fixed 2460 484 0 5.179
repeat a03_oneway 2448 480 0 6.004
repeat a02_twoway 2460 484 0 6.399
repeat a02_oneway 2460 484 0 6.6
repeat a01_fixed 2601 510 0 6.778
repeat a03_twoway 2448 480 0 1.69
repeat a01_twoway 2601 510 0 7.74
repeat a01_oneway 2601 510 0 8.042
repeat a04_fixed 2170 426 0 4.005
repeat a04_oneway 2162 424 0 4.695
repeat a04_twoway 2162 424 0 4.701
repeat a06_fixed 2343 459 1 5.712
repeat a05_fixed 2891 568 0 7.552
repeat a06_oneway 2332 458 0 6.568
repeat a05_oneway 2891 568 0 8.996
repeat a05_twoway 2891 568 0 8.972
repeat a06_twoway 2344 459 1 6.71
repeat a07_fixed 2786 546 0 7.257
repeat a08_fixed 2227 435 1 4.853
repeat a07_oneway 2786 546 0 8.618
repeat a08_oneway 2230 436 1 5.694
repeat a08_twoway 2226 436 1 5.685
repeat b01 2597 509 0 0.411
repeat a07_twoway 2786 546 0 8.433
repeat a10_fixed 2588 507 1 5.913
repeat b02 2602 510 0 4.629
repeat a10_oneway 2584 507 0 7.001
repeat b03 2465 483 0 5.17
repeat a10_twoway 2584 507 0 7.129
repeat b04 2698 530 0 5.351
repeat b09 2881 567 0 0.404
repeat b07 2166 425 0 3.705
repeat b06 2169 425 0 4.642
repeat b11 2330 458 0 0.982
repeat b05 2461 486 0 5.364
repeat b08 2638 517 0 5.453
repeat a09_fixed 2685 524 1 17.245
repeat a09_oneway 2683 524 1 18.374
repeat b17 2697 529 0 1.039
repeat b10 2375 465 0 4.718
repeat b14 2261 443 0 3.599
repeat b16 2241 437 0 2.537
repeat a09_twoway 2683 524 1 18.234
repeat b12 2571 505 0 5.092
repeat b19 2574 504 0 2.194
repeat b20 1330 236 0 2.563
repeat b13 2334 433 0 6.593
repeat b18 2458 482 0 4.022
repeat b15 2192 428 1 11.351
Rebuilt all 50 S10 controls, qualified True failed []
wall_s=59.605
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
S10 v45 cfcff680e49e8b682 reports=identical qualified=True failed=[]
wall_s=4.753
exit 0
```

```text
$ python -B tools/reference_pallet.py
pilot E1/E2 uniform, enumeration, sampling and capacity controls matched.
wall_s=0.444
exit 0
```

```text
$ python -B tools/reference_repair.py
pilot repair motion and stability examples matched.
wall_s=2.925
exit 0
```

```text
$ python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
pilot 10 files, E1/E2 50 orders each with four rates, E4 {'scenarios': 297, 'missing': 3, 'independent': 100, 'singleRemovals': 2357, 'independentRemovals': 100, 'disagreements': 73, 'kinds': {'4': 50, '5': 50, '6': 50, '1': 49, '2': 49, '3': 49}, 'restoreFailures': {'0': 59, '1': 232, '2': 6}, 'rebuild': {'automatic': 73, 'moves': 4607, 'seconds': 69670.79058783219, 'added': 2, 'minMargin': 5}, 'restore': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}, 'local': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}}
wall_s=34.619
exit 0
```
