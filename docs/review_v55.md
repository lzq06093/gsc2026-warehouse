# Inbound station geometry | v55

The [study](inbound_station_study.md) and [plan](media/inbound_station.svg) compare a literal datum, raised base and height control. The [examples](../tests/fixtures/inbound_study.json) give 16 point rows and six time rows. No dispatch code, operating layout, clock, gate or arm selection changes. E1 at U2 is a counterfactual UR20 check. The active large arm remains outside this calculation.

## Reproduction

Obtain both incoming deck centres, queue centres, base XY and the physical express centre from the map functions. See the [examples by hand](inbound_station_study.md#why-the-corner-matters). For the three local decks take a 13 by 9 edge-inclusive grid, x from -600 to 600 and y from -400 to 400 in steps of 100 relative to each centre. Use tops 100, 430, 750, 1000, 1200 and 1500. On each belt test 700, 1000 and 1300 along its axis at tops 100 and 430. Check the opposite dock from U1 at 100, 1000 and 1500. These 2121 sites are tested for each of three assumptions, both yaws and both touch and approach. C also checks an ideal belt top of 1000 for comparison. The fixed belt recommendation uses B.

For 1000 synthetic triples take six permutations of the integers 1 through 1000 with seeds 25555001 through 25555006, from the project seeded order. Call the six entries at the same index a through f. Use residue modulo the stated positive divisor. Choose U1 for even a and U2 for odd a. The top is 100 + ((3f + d) mod 1401). Add offsets ((13b mod 1201) - 600, (17c mod 801) - 400) to the door's relative pallet centre. The belt distance is 700 for even d and 1300 for odd d, with top 100 + (f mod 331). Always use the right door for the hypothetical E1 point. Add offsets ((7e mod 1201) - 600, (29b mod 801) - 400) to its relative centre and use the same top as the pallet. Pick A, B or C by c modulo 3 starting at zero. Yaw is 90 times e modulo 2, with the modulo applied before multiplication. Probe touch and a 50 mm lift. These are station probes, separate from the warehouse regressions.

The CSV stores top relative to a common 1200 mm reference mount. Encode A as h + 1200, B as h and C as 1000, then add the approach offset. The physical flange above the base is encoded top + 250 - 1200. Each row records the group, index, relative x and y, encoded top, yaw and reach flag. Group is 100 times the site family plus 10 times the one-based design plus the lift flag. Families 1 through 5 are the three decks, belts and opposite dock. Families 6 through 8 are the random pallet, belt and dock.

Use the two local helpers inbound55.py and inbound55.m under out/autopilot. Python checks the radial interval against [reference_move](../tools/reference_move.py) with a forward position check. MATLAB derives its own rows from the map, checks the selected [vertical branch](../src/+rap/armPosture.m), compares the [general inverse](../src/+rap/armInverse.m) and verifies the full forward transform, with position error below 1e-7 mm and rotation error below 1e-10 on the selected branch. Count other solutions separately. Check each time by the piecewise formula and a separate acceleration-area integral to 1e-9 s. The full keyed tables must agree including rejected rows. The checks, drawing inspection and two full v33 histories are separate from S1.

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
```

## Execution evidence (JST, UTC+9)

Source commit `7d3ba7e5397ac53a40e0edc80430fab5e72b94ce`. Resolve the final evidence commit with `git log -1 --format=%H p3-inbound-study -- docs/review_v55.md`. The full final hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. All 624 S1 tests passed in 710.6045985 s. The full S1 run took 744.715 s. Computation `ce523272e2ed181b6`. The local development check passed. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left S1 at ERROR with s1_complete false. MATLAB exited 1 and the launcher exited 0. Formal verification was not run. The 66 command exit codes were all zero. The Python suite passed 395 checks in 510.189 s wall time.

Code `dist/p1_code_v55.zip` SHA-256 `588352ba9192cd8b967369437b978446d0145b8b7902d9b9055c2a250856f9c8`. Result `dist/T2_v55_S1_local_results.zip` SHA-256 `02be460d73a606aba161b49c48d4526e197e2a1d05d83433d586351cd3319382`.

### Local findings

The Python and MATLAB tables agreed on all 31452 poses, including 3721 rejections on the selected branch. The general inverse returned other solutions for 23 of those rejections. In each of the 23 additional cases the elbow value 1 - k squared is between 0.00189266 and 0.00991403, below the required 0.01. The radial bound computed separately by margin55.py explains the difference. These solutions have no operational approval. The largest accepted forward errors were 1.23e-12 mm and 7.22e-16 in the rotation entries after rounding. The 2121 fixed sites gave 25452 poses. The remaining 6000 were 1000 synthetic station triples. Across the random tests with both contact and approach required, the chosen branch accepted 903 of 1000 incoming points, all 1000 belt points and 883 of 1000 dock points. Those totals combine three hypothetical mounts. They do not estimate service rates.

Both implementations agreed with 16 hand poses and six timing entries. The far IN corner fails at 448 mm and succeeds at 449 mm with the raised base. At the UR20 dock comparison, 1222 passes and 1223 fails due to the approach. The large arm in the real express configuration has no such proof. All sampled local corners work when presented at 1000 mm. Levelling can add up to 5.5 seconds from neutral under the assumed speed. A 600 mm belt pitch adds an estimated 2.2 seconds when it advances and cannot accommodate a 670 mm side along travel at both stops simultaneously.

The local audit55.py reconstructed the published grid tallies at both yaws. It rejected a missing row, duplicate key, altered x, altered height, changed yaw and changed reach flag. Eight further mutations used only nominal radius, missed or imposed the mount, skipped one endpoint at a time, shifted by one millimetre in each direction or used the routing centre. Six timing mutations changed the confirmation allowance. All twenty checks rejected the intended error. The SVG was rendered locally at 1600 by 960 and inspected. This release does not verify link or load clearance, grip, the actual pedestal, dock tolerances or any new motion.

The independent working copies are recorded below. The v33 comparison recovered 1040 original histories, 391753 events, 68647 transport jobs and 43 last-resort recoveries. All compared events, routes, jobs and pallet histories agreed. The timing of the local comparison is separate from the model clock. Only the release label changed within src. The fixture added to the package updates S1 identification. Every other stage entry and the framework remain identical to the previous release.

### Changed files (39)

```text
README.md
docs/decisions.md
docs/genai/log.md
docs/inbound_station_study.md
docs/index.md
docs/media/inbound_station.svg
docs/review_v55.md
src/+rap/codeVersion.m
stage_versions.json
tests/fixtures/inbound_study.json
tools/package_t1.py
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
Version only in MATLAB source. Fixture tests/fixtures/inbound_study.json
Local drawing proof inbound-viewFinal.png b5956dee7b2fa8b16003395b65c407df5925c4cccdb47b18c5637b5c10561ae3
v55-stationCheck1 2026-12-30T01:15:07.225135+09:00 2026-12-30T01:15:19.174512+09:00 11.949
v55-old551 2026-12-30T01:15:22.582973+09:00 2026-12-30T01:23:04.510741+09:00 461.928
v55-old552 2026-12-30T01:15:22.582834+09:00 2026-12-30T01:23:34.463983+09:00 491.881

Window 1000 0 1000.0 A upper 1142.5703 B -328.5703 2342.5703
Window 1600 400 1649.2423 A upper 365.597 B 448.403 1565.597
Window 700 0 700.0 A upper 1286.2214 B -472.2214 2486.2214
Window 1300 0 1300.0 A upper 903.7189 B -89.7189 2103.7189
Window 500 950 1073.5455 A upper 1094.4546 B -280.4546 2294.4546
Window 1100 1350 1741.4075 A upper 22.1209 B 791.8791 1222.1209
Tables inbound55 31452 27731 digest d8d8b74e3fca4e01204b95418e245ce7212e1a6ac1d100d2f5521b5b4e959fc0
Groups [((110, 0), 476), ((110, 1), 928), ((111, 0), 516), ((111, 1), 888), ((120, 0), 40), ((120, 1), 1364), ((121, 0), 36), ((121, 1), 1368), ((130, 1), 1404), ((131, 1), 1404), ((210, 0), 476), ((210, 1), 928), ((211, 0), 516), ((211, 1), 888), ((220, 0), 40), ((220, 1), 1364), ((221, 0), 36), ((221, 1), 1368), ((230, 1), 1404), ((231, 1), 1404), ((310, 0), 514), ((310, 1), 890), ((311, 0), 560), ((311, 1), 844), ((320, 0), 38), ((320, 1), 1366), ((321, 0), 32), ((321, 1), 1372), ((330, 1), 1404), ((331, 1), 1404), ((410, 1), 24), ((411, 1), 24), ((420, 1), 24), ((421, 1), 24), ((430, 1), 24), ((431, 1), 24), ((510, 0), 6), ((511, 0), 6), ((520, 0), 6), ((521, 0), 6), ((530, 0), 6), ((531, 0), 6), ((610, 0), 84), ((610, 1), 249), ((611, 0), 93), ((611, 1), 240), ((620, 0), 4), ((620, 1), 330), ((621, 0), 2), ((621, 1), 332), ((630, 1), 333), ((631, 1), 333), ((710, 1), 333), ((711, 1), 333), ((720, 1), 334), ((721, 1), 334), ((730, 1), 333), ((731, 1), 333), ((810, 0), 104), ((810, 1), 229), ((811, 0), 114), ((811, 1), 219), ((820, 0), 3), ((820, 1), 331), ((821, 0), 1), ((821, 1), 333), ((830, 1), 333), ((831, 1), 333)]
Touch and approach [(11, 888, 1404), (12, 1364, 1404), (13, 1404, 1404), (21, 888, 1404), (22, 1364, 1404), (23, 1404, 1404), (31, 844, 1404), (32, 1364, 1404), (33, 1404, 1404), (41, 24, 24), (42, 24, 24), (43, 24, 24), (51, 0, 6), (52, 0, 6), (53, 0, 6), (61, 240, 333), (62, 330, 334), (63, 333, 333), (71, 333, 333), (72, 334, 334), (73, 333, 333), (81, 219, 333), (82, 331, 334), (83, 333, 333)]
Grid 1 1 [117, 113, 97, 72, 45, 0]
Grid 1 2 [99, 115, 117, 117, 117, 117]
Grid 1 3 [117, 117, 117, 117, 117, 117]
Grid 2 1 [117, 113, 97, 72, 45, 0]
Grid 2 2 [99, 115, 117, 117, 117, 117]
Grid 2 3 [117, 117, 117, 117, 117, 117]
Grid 3 1 [116, 113, 100, 66, 27, 0]
Grid 3 2 [103, 114, 116, 117, 117, 115]
Grid 3 3 [117, 117, 117, 117, 117, 117]
MATLAB table signed db4932debcaaecc7e6822bcd49cf946a2e5a537d5efee49783feb1739ae5e6bc wall 11.949
POINTS rows=31452 selected=27731 otherIK=23 maxPositionMm=1.22746257603e-12 maxRotation=7.21644966006e-16
STUDY inbound 31452 poses from 2121 sites and 1000 randomized triples, 16 fixture points and 6 transfers
Detected row count
Detected pose identity
Detected coordinate or height
Detected coordinate or height
Detected pose identity
Detected reach result
Matched 31452 points {'1': 27731, '0': 3721}
docs/inbound_station_study.md 9423 8611dcbd27bd40dfd4366b2f7261636717a7cc2943c3a91e427487855ee63eed
docs/media/inbound_station.svg 15310 db831d3feeea3573c3f45aa5798bb53d9bb8c262de3db79489fb56182d619619
tests/fixtures/inbound_study.json 1736 8e182583bc5bd8334ecc6f811586f47e04440ad865821c4c2b4179a7d8bdae31
Detected point coverage
Variant radius only 7
Detected point coverage
Variant mount omitted 5
Detected point coverage
Variant always elevated 1
Detected point coverage
Variant approach omitted 1
Detected point coverage
Variant contact omitted 1
Detected point coverage
Variant one mm high 2
Detected point coverage
Variant one mm low 2
Detected point coverage
Variant route centre 3
Detected clock
Detected clock
Detected clock
Detected clock
Detected clock
Detected clock
Printed grids and independent contact windows agree. Damage controls detected 20
B radial band cosine bounds -0.9864481669922404 0.9747373490666866
C envelope cosine bounds -0.9864481669922404 0.9499066304043471
General-inverse subset outside elbow guard 23
Families {111: 2, 211: 2, 310: 6, 311: 6, 320: 2, 610: 2, 611: 1, 810: 1, 811: 1}
Range of 1 - cosine squared over additional points 0.0018926622359711764 0.009914028633720928
No positive result reclassified
Legacy histories {"events":391753,"jobs":68647,"recoveriesLast":43,"matched":1040,"seconds":[452.9408128,483.3313315]}
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.056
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
Ran 395 tests in 509.598s

OK
Text-level checks only. MATLAB was not executed.
wall_s=510.189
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
wall_s=3.858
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
wall_s=159.365
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=4.165
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.699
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
wall_s=1.946
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.258
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.51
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
wall_s=0.388
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.141
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.193
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.085
exit 0
```

```text
$ python -B tools/reference_flow_gate.py
Gate 3 synthetic controls match (5 scenarios).
wall_s=0.603
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=2.986
gate 02 events=2494 jobs=489 seconds=2.167
gate 03 events=2613 jobs=513 seconds=3.577
gate 04 events=2900 jobs=570 seconds=6.076
gate 05 events=2958 jobs=580 seconds=5.110
gate 06 events=2537 jobs=498 seconds=3.580
gate 07 events=2318 jobs=455 seconds=3.380
gate 08 events=2417 jobs=472 seconds=3.299
gate 09 events=3240 jobs=636 seconds=6.605
gate 10 events=3178 jobs=626 seconds=9.255
gate 11 events=2722 jobs=536 seconds=7.084
gate 12 events=2440 jobs=478 seconds=4.652
gate 13 events=2526 jobs=494 seconds=3.677
gate 14 events=2797 jobs=549 seconds=4.785
gate 15 events=2770 jobs=542 seconds=35.002
gate 16 events=2758 jobs=539 seconds=13.397
gate 17 events=2296 jobs=449 seconds=4.438
gate 18 events=1832 jobs=356 seconds=1.867
gate 19 events=2301 jobs=448 seconds=9.748
gate 20 events=2733 jobs=532 seconds=5.231
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=46.454
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.344
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.637
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.416
exit 0
```

```text
$ python -B tools/reference_oversize.py
15 synthetic oversize examples reproduced.
wall_s=0.137
exit 0
```

```text
$ python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
Matched 2000 synthetic histories and 10 synthetic report groups. {'items': 19960, 'events': 221069, 'legs': 57567, 'diverted': 622, 'braking': 210, 'returned': 11314, 'sent': 5805, 'rejected': 2841, 'late': 3382}
Synthetic report identical
wall_s=4.302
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
wall_s=0.368
exit 0
```

```text
$ python -B tools/reference_cart.py
Express controls matched. Loaded and empty minima and corner radius (15, 17, 1741.4074767267998)
wall_s=0.724
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.35
exit 0
```

```text
$ python -B tools/reference_changes.py
Order-change controls match.
wall_s=0.632
exit 0
```

```text
$ python -B tools/reference_faults.py
Fault controls matched.
wall_s=0.562
exit 0
```

```text
$ python -B tools/reference_battery.py
Battery controls matched.
wall_s=0.346
exit 0
```

```text
$ python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
Battery pilot runs 80 failed 0
| full | 20 | 144000 | 144000 | 3409 | 0 | 27323 | 43700 | 20 |
| half | 20 | 144000 | 144000 | 3549 | 0 | 226506 | 21265 | 20 |
| thirty | 20 | 144000 | 144000 | 3549 | 0 | 295777 | 11905 | 20 |
| mixed | 20 | 149400 | 149400 | 3417 | 44 | 253115 | 4680 | 20 |
wall_s=0.512
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.494
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.065
exit 0
```

```text
$ python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
Supply pilot 60 failed 0
[{'method': 'fixed', 'earlier': 0, 'equal': 20, 'later': 0, 'lastPlaceS': 115454, 'waitS': 41115, 'emptyS': 160018, 'negotiations': 0, 'medianUs': 0, 'maxUs': 0}, {'method': 'oneway', 'earlier': 14, 'equal': 0, 'later': 6, 'lastPlaceS': 113923, 'waitS': 33764, 'emptyS': 160287, 'negotiations': 4712, 'medianUs': 3239.5, 'maxUs': 70322}, {'method': 'twoway', 'earlier': 16, 'equal': 0, 'later': 4, 'lastPlaceS': 113344, 'waitS': 31711, 'emptyS': 158354, 'negotiations': 4712, 'medianUs': 3805.0, 'maxUs': 21086}]
wall_s=0.727
exit 0
```

```text
$ python -B tools/reference_stall.py
Matched 11 stress controls and 50 reduced opposed examples.
wall_s=2.616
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
wall_s=14.457
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=1.63
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 3.294
gate a02_fixed 2448 481 0 3.334
gate a03_oneway 2448 480 0 3.933
gate a02_twoway 2454 483 0 4.1
gate a02_oneway 2456 483 0 4.266
gate a03_twoway 2448 480 0 0.966
gate a01_fixed 2601 510 0 4.355
gate a01_twoway 2601 510 0 5.052
gate a01_oneway 2601 510 0 5.263
gate a04_fixed 2166 425 0 2.484
gate a04_oneway 2166 425 0 3.007
gate a04_twoway 2170 426 0 3.011
gate a06_fixed 2332 459 0 3.353
gate a05_fixed 2891 568 0 4.648
gate a06_oneway 2328 458 0 4.057
gate a06_twoway 2327 457 0 3.88
gate a05_oneway 2891 568 0 5.612
gate a05_twoway 2891 568 0 5.628
gate a07_fixed 2790 546 0 4.542
gate a07_oneway 2788 546 0 5.378
gate a09_fixed 2683 524 1 3.248
gate a07_twoway 2788 546 0 5.329
gate a08_fixed 2225 434 1 5.45
gate a08_oneway 2227 435 1 5.873
gate a08_twoway 2227 435 1 5.744
gate b03 2456 481 0 0.59
gate a10_fixed 2575 505 0 3.54
gate a10_oneway 2577 505 0 4.27
gate a09_oneway 2683 524 1 7.806
gate a10_twoway 2570 503 0 4.248
gate b02 2602 510 0 2.914
gate b01 2595 509 0 4.125
gate a09_twoway 2683 524 1 7.777
gate b04 2699 530 0 3.263
gate b05 2461 486 0 3.438
gate b07 2160 425 0 2.341
gate b06 2165 424 0 2.766
gate b10 2379 466 0 2.749
gate b08 2641 518 0 3.369
gate b12 2563 503 0 2.139
gate b11 2335 460 0 3.185
gate b09 2873 565 0 4.497
gate b15 2197 429 2 2.503
gate b14 2257 442 0 2.789
gate b16 2232 437 0 1.784
gate b13 2378 444 0 3.857
gate b17 2695 529 0 2.957
gate b18 2447 480 0 3.033
gate b20 1302 231 0 2.208
gate b19 2573 503 0 5.721
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=38.7
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=3.351
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
repeat a03_fixed 2448 480 0 3.263
repeat a02_fixed 2460 484 0 3.375
repeat a03_oneway 2448 480 0 3.926
repeat a02_twoway 2460 484 0 4.087
repeat a02_oneway 2460 484 0 4.245
repeat a01_fixed 2601 510 0 4.289
repeat a03_twoway 2448 480 0 1.027
repeat a01_twoway 2601 510 0 5.023
repeat a01_oneway 2601 510 0 5.188
repeat a04_fixed 2170 426 0 2.49
repeat a04_oneway 2162 424 0 2.924
repeat a04_twoway 2162 424 0 2.94
repeat a06_fixed 2343 459 1 3.582
repeat a05_fixed 2891 568 0 4.655
repeat a06_oneway 2332 458 0 4.155
repeat a05_oneway 2891 568 0 5.537
repeat a05_twoway 2891 568 0 5.538
repeat a06_twoway 2344 459 1 4.174
repeat a07_fixed 2786 546 0 4.513
repeat a08_fixed 2227 435 1 3.05
repeat a07_oneway 2786 546 0 5.338
repeat a08_oneway 2230 436 1 3.635
repeat a08_twoway 2226 436 1 3.538
repeat b01 2597 509 0 0.247
repeat a07_twoway 2786 546 0 5.24
repeat a10_fixed 2588 507 1 3.653
repeat b02 2602 510 0 2.922
repeat a10_oneway 2584 507 0 4.293
repeat b03 2465 483 0 3.167
repeat a10_twoway 2584 507 0 4.365
repeat b04 2698 530 0 3.284
repeat b09 2881 567 0 0.246
repeat b07 2166 425 0 2.349
repeat b06 2169 425 0 2.901
repeat b05 2461 486 0 3.347
repeat b11 2330 458 0 0.632
repeat b08 2638 517 0 3.398
repeat a09_fixed 2685 524 1 10.95
repeat a09_oneway 2683 524 1 11.728
repeat b10 2375 465 0 2.839
repeat b16 2241 437 0 1.544
repeat b17 2697 529 0 0.642
repeat b12 2571 505 0 3.1
repeat b14 2261 443 0 2.893
repeat a09_twoway 2683 524 1 11.655
repeat b20 1330 236 0 1.575
repeat b18 2458 482 0 2.334
repeat b13 2334 433 0 6.056
repeat b19 2574 504 0 4.385
repeat b15 2192 428 1 7.687
Rebuilt all 50 S10 controls, qualified True failed []
wall_s=39.049
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
S10 v45 cfcff680e49e8b682 reports=identical qualified=True failed=[]
wall_s=3.386
exit 0
```

```text
$ python -B tools/reference_pallet.py
pilot E1/E2 uniform, enumeration, sampling and capacity controls matched.
wall_s=0.317
exit 0
```

```text
$ python -B tools/reference_repair.py
pilot repair motion and stability examples matched.
wall_s=1.994
exit 0
```

```text
$ python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
pilot 10 files, E1/E2 50 orders each with four rates, E4 {'scenarios': 297, 'missing': 3, 'independent': 100, 'singleRemovals': 2357, 'independentRemovals': 100, 'disagreements': 73, 'kinds': {'4': 50, '5': 50, '6': 50, '1': 49, '2': 49, '3': 49}, 'restoreFailures': {'0': 59, '1': 232, '2': 6}, 'rebuild': {'automatic': 73, 'moves': 4607, 'seconds': 69670.79058783219, 'added': 2, 'minMargin': 5}, 'restore': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}, 'local': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}}
wall_s=23.11
exit 0
```

```text
$ python -B tools/reference_jitter.py
Physical feed prefix, timed pickup and drop and common-carton controls matched.
wall_s=0.418
exit 0
```

```text
$ python -B tools/reference_flow_experiments.py
pilot E3 settings, E5 levels, E8 windows and synthetic controls matched.
wall_s=0.313
exit 0
```

```text
$ python -B tools/flow_pilot_report.py --compare out/autopilot/v47-controls
pilot S14 {'ok': 1080, 'reproduced': 1080, 'events': 3353528, 'jobs': 507439, 'delays': 930354}
pilot S15 {'ok': 280, 'reproduced': 94, 'events': 669455, 'jobs': 131298, 'delays': 0}
pilot S16 {'ok': 220, 'reproduced': 80, 'events': 526281, 'jobs': 103242, 'delays': 0}
pilot checked 360 E3 triplets, 280 E5 observations and 210 E8 slots
wall_s=56.08
exit 0
```

```text
$ python -B tools/reference_execution.py
Four synthetic floor schedules and eight grant tables matched.
wall_s=0.33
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
wall_s=18.102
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
wall_s=2.544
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
wall_s=2.044
exit 0
```

```text
$ python -B tools/reference_statistics.py
Five synthetic paired controls, three interval methods and 10000 replicates matched.
wall_s=0.266
exit 0
```

```text
$ python -B tools/reference_figures.py
Recomputed 12 figure datasets with 923 rows
E2 n 50 mean difference -0.13460560988244 interval selection undecided
E3 n 10 mean difference -9.03333333333344 interval selection undecided
E4 n 22 mean difference -389.20128075872725 interval selection undecided
wall_s=0.767
exit 0
```

```text
$ python -B tools/interval_report.py --compare
Matched 24000 samples, 72000 intervals and all 36 tail tallies. Max absolute discrepancy 8.554268404736831e-14
wall_s=1.941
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
wall_s=2.285
exit 0
```

```text
$ python -B tools/make_tables.py --compare
README and linked pilot claims matched 19
Matched all figure data, maximum absolute difference 1.8189894035458565e-12
Verified 5 Markdown files in pilot mode.
wall_s=1.929
exit 0
```

```text
$ python -B tools/reference_ci.py
Ten partition examples including the 256-worker boundary matched.
wall_s=0.125
exit 0
```

```text
$ python -B tools/ci_workflows.py --compare
Verified 6 manual templates, 45 independent Python entries, 84 artifact uploads in the plan. Historical payload estimate 41467673 budget 126975538 bytes.
wall_s=0.144
exit 0
```

```text
$ python -B tools/ci_inputs.py --compare
Verified local historical MATLAB source trees and computation digests {'s9': 187, 's10-first': 293, 's10-repeat': 294, 's14': 344, 's15': 344, 's16': 344, 's17': 367, 's18': 387}
wall_s=1.286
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
wall_s=0.923
exit 0
```

```text
$ python -B tools/rehearse_ci.py --compare
Rehearsal 20261229-230918-849835-JST v53 Python steps 48 S1 tests 624 local status ERROR S1 complete False hosted False
Read back five archived decisions, including the failed B06 and the separate repeat.
wall_s=9.737
exit 0
```

```text
$ python -B tools/scan_release.py --compare
{"checkoutMaximumBytes": 128360, "checkoutPaths": 939, "codeFiles": 643, "head": "7d3ba7e5397ac53a40e0edc80430fab5e72b94ce", "identities": {"affectedCommits": 8, "authorEmailFields": 6, "bothOther": 6, "commits": 142, "commitsWithEmail": 6, "committerEmailFields": 6, "identityFields": 14, "noreplyOnlyCommits": 134, "otherAuthor": 8, "otherCommitter": 6, "otherNonDomainFields": 2, "reachableAffected": 8, "reachableCommits": 139, "reflogOnlyCommits": 3, "uniqueNonNoreplyEmails": 1, "uniqueOtherIdentities": 2}, "limitPerSection": 120, "limitations": "Paths and matching values are masked where sensitive. The scan cannot determine authorship, rights or absence of secrets.", "maximumBytes": 130896, "scope": "Checkout plus every commit reachable from local refs and reflogs", "totals": {"checkout": {"code_provenance_review": 1, "possible_raw_excerpt": 32, "raw_carton_object": 470}, "historicalBlobs": {"code_provenance_review": 1, "possible_raw_excerpt": 77, "raw_carton_object": 570}}, "trees": 140, "uniqueBlobs": 2824, "unreadObjects": 0}
Read-only inventory. Counts need manual review. No publication decision.
wall_s=12.827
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
wall_s=1.282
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
wall_s=1.048
exit 0
```

```text
$ python -B tools/reference_stress.py
Verified 5 original and reduced pairs after repair.
Checked 10 synthetic histories and the expanded design.
Base 202000 directed 28000 panel 2200
wall_s=0.659
exit 0
```

```text
$ python -B tools/stress_witness.py --compare out/autopilot/v53-timing.jsonl out/autopilot/v53-witness.jsonl
Targeted 1000 distinct interruption inputs 1000 {'retry': 208, 'Sort': 837, 'route': 792, 'Drop': 163} {'exchanges': 0, 'events': 84497, 'jobs': 12625, 'side': 0, 'reciprocal': 0, 'ticks': 78429, 'calls': 0, 'requests': 1000}
wall_s=4.617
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
wall_s=254.682
exit 0
```
