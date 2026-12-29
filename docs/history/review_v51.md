# Manual verification preparation | v51

Read [the plan](../ci_plan.md), [measured inputs](../../ci/benchmarks.json), [decisions](../decisions.md) and the [work log](../genai/log.md). All hosted behavior is unverified. The six templates are inert. Neither registry settings nor prior gate artifacts are changed.

## Reproduction order

1. In a local full-history clone, use the synthetic fixture checks and compare the fixed 200 historical warehouses with indices 1:5:996. Generate 1000 separate synthetic inputs with `python -B tools/reference_weak_spots.py --small out/autopilot/v51-small`. In MATLAB use `addpath('tools','src')` and `compare_ci('out/autopilot/v51-small',1:2:999)` in one session and `compare_ci('out/autopilot/v51-small',2:2:1000)` in another. Compare the resulting two observed.jsonl files with `python -B tools/reference_ci.py --compare out/autopilot/v51-small --logs <odd> <even>`. The synthetic cases use 202749500+i. Each challenge is distributed with 202751000+i. No real experiment is dispatched.
2. At the source commit run `python -B tools/package_t1.py` and `python -B tools/run_local.py --stage S1 --timeout-seconds 3600 --exe <installed-matlab>`. Preserve both files. Keep the known local development result separate from a fully complete environment.
3. With the five original bundles in dist run `python -B tools/rehearse_ci.py --run --exe <installed-matlab> --evidence dist`. Keep the entire private folder under out/ci-r. The checker never launches the other MATLAB jobs. Re-read every archived decision and the smoke PNG. Confirm every required template job and Python check using the commands below. A clean checkout without evidence can run Python and smoke separately, as described in the plan.
4. Compare two actual platform bundles later with `python -B tools/compare_platforms.py <left.zip> <right.zip>`. The same-host and damaged-evidence examples here do not establish OS agreement. No credential or application license is added. All historical report commands are comparisons of recorded data.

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
```

## Execution evidence (JST, UTC+9)

Source commit `60ae4fd60e0ca9880a86cd5f3ac57d6cca757c94`. Resolve the final evidence commit with `git log -1 --format=%H v0-actions -- docs/review_v51.md`. The full final hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. All 601 S1 tests passed in 767.5799314 s. The full S1 run took 804.74 s. Computation `c10b7f7399616d795`. The local development check passed. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left S1 at ERROR with s1_complete false. MATLAB exited 1 and the launcher exited 0. Formal verification was not run. The 61 command exit codes were all zero. The Python suite passed 356 checks in 486.81 s wall time.

Code `dist/p1_code_v51.zip` SHA-256 `b567c3e4fdf12f9ea1585e530e7e35fd1ca28df3003149d5b44d2d0423013c1e`. Result `dist/T2_v51_S1_local_results.zip` SHA-256 `822d53d0d1d56451934da8680031cb4297ef61fd6182b256bde8a05df52b82c2`.

### Trial scope and independent controls

The initial code was `5bfe1eaed61d685dc4339b76a19835012d41bdcf`. A targeted test caught an attempted write from a child checkout to its parent working folder. It failed before a full rehearsal. The child now produces evidence only in its own ignored directory. Only the caller collects the three authorized filenames. Outside, unknown and duplicate writes fail. Two blank Windows Git configuration values did not survive a process-wide test environment mock. Use module-local context objects in those tests. Nothing was changed in local Git settings. The initial MATLAB controls and the 200 historical examples used identical sources, stages, fixtures and solver settings to `60ae4fd60e0ca9880a86cd5f3ac57d6cca757c94`. A commit guard stopped the first comparison wrapper when its source hash changed. After verifying the five changed Python and documentation files, the same untouched logs passed with the new source guard. Both complete warehouse checks then ran again on the clean source. The complete auxiliary files differed. Every difference was a measured wall duration. The pre-existing S18 timing list covers weakRun.seconds (2000 measurements) and data.bargainSeconds (4998). Both are measured by tic and toc. All 672359 discrete values and 186 modeled continuous values matched exactly. A second serialization of each pair with just those host times zeroed in memory was identical. Both original unmodified logs remain available.

Fixed v33 indices 1:5:996 in the combined list of 512 and 528 warehouses. The final match count was 200 with 77320 events, 13474 jobs and 13 runs ending in RobotRecovery. No errors, discrepancies, audit issues or traffic issues. Independent seeded cases used 202749500+i for the warehouse and 202751000+i for the worker count. Each of the 1000 pairs includes the original and the challenge. Their 79074 events and 11309 jobs matched. The 39396 challenge events were assigned to 8716 ordered worker lists. There were 469 dependent verdicts assigned separately at the join. The other 31 even cases kept their verdict on a single worker. The partitions, counts and content matched the external control. All 81 prepared JSON rosters for S2 and above matched the registered MATLAB job names. Checking job names without starting any solver covered 2246 selected positions, 1426 prospective attempts, seven joins and three dependent verdicts. It did not run those stages.

See the three hand checks in [the plan](../ci_plan.md). The first two are in the independent Python control and the native partition tests. The cost and swapped-event examples are Python protocol checks. The 200 synthetic single-carton orders cover all 3400 positions in the offline cost control. A disabled worker-order check alone survived the MATLAB test because the independent union check rejected the same swap. Variants 1 to 4 below are both guards, the union guard alone, the worker guard alone, then neither. Only the double change accepted c, b, a, gate. Sixteen other single changes were detected. The first disposable test tree lacked the expected fixture layout. The corrected copy ran all eight original tests before mutation. Adding a log-prefix case with the same number of lines improved continuity coverage. On the final source all 95 Python-side mutations were detected. For these checks the changed labels below denote the faulty copies and the detecting tests. The five metadata-only examples are benign controls with synthetic host labels. An extra command-line comparison of the two real v49 S18 runs reported 180 checkpoints, 174143 exact values, 8470 continuous values and 2167 host times with zero model difference. Comparing the two local S1 files as complete stages correctly failed with Incomplete stage. No evidence from a different platform was supplied.

### Clean-clone rehearsal

The full rehearsal ran between 2026-12-29T13:39:24.130603+09:00 and 2026-12-29T14:02:34.029270+09:00 in 1389.899 s. All 48 commands returned zero. The independent checkout began without previous data, build or test output, AGENTS.md or active workflows. It ran transitions, verification, all 43 reference modules, the Python record, S1 and the smoke check. Python verification passed 356 tests in 484.439 s in this clone. We compared the code ZIP byte for byte, all 601 test names in order, the nested results and the actual PNG (1168 by 774 pixels). The inspected PNG shows the four marked points from (0, 0) to (3, 9) on an index-squared axis. Its title mentions probabilities but the chart is the original synthetic graphics probe. It does not provide probability estimates. The clone S1 tests took 774.283767 s and the total was 810.878 s. Simulink responded. As in the main run, local_dev_check was true with Statistics unavailable, S1 ERROR and s1_complete false. The clone result ZIP SHA-256 was `b989634e23de8166fc5c1b6cc3cf787be49300b8a7c11bf96317fec71346a262`. These are Windows R2025a development results. The local stage adapter rejected an ordinary Windows invocation. No hosted eligibility, license, MATLAB R2026b setup, external download, action tag or Linux result was tested.

The five original archives were copied into a fresh local folder, checked for length and digest and reassessed. S6 matched all 3400 settings and the recorded numerical conditions 2 to 4. S7 reproduced the second local assessment under the seven-of-seven rule. S9 reproduced the qualified twenty. The first S10 failed at B06. The separate repeat qualified on previously observed ranks. Each independent report was read back against its input. Historical solver trees had 187, 293, 294, 367, 387 members for S9, the two S10 assessments, S17 and S18 respectively. Both decisions remain visible. S17 received a separate local check of the three projection digests and fourteen timing records. No solver result from these stages was replaced.

### Review before any public action

The redacted inventory at the source commit counted 834 checked-out paths, 124 reachable commits, 3 reflog-only commits and 2407 unique historical blobs. There were 0 unexamined objects. Six reachable commits contain one personal address in twelve author or committer fields. Two additional author fields contain a non-domain agent alias. No matched address is reproduced here. Content review found 32 possible excerpts and 470 carton-like structures in synthetic test builders and fixtures. The four paths are tests/dataTest.m, tests/fixtures/orders_small.json, tests/fixtures/split_cases.json and tools/verify_t1.py. The parameter credit in tools/check_arm_model.m warrants provenance review. The same five paths cover all historical content matches. No drive, profile, token-like value or file above 5 MB was flagged. This heuristic cannot establish publication rights or completeness outside local refs and reflogs.

The six inactive templates specify manual dispatch only. The projected allowance is 126975538 bytes for one full set of 84 uploads with 14-day retention. The longest planned split worker estimate is 172 min. Remote storage, product installation and S1 timing remain unmeasured. The tolerance policy, fixed histories, handling of incomplete sessions and judgment calls are recorded in [decisions](../decisions.md). All E1 through E8 observations remain pilot evidence or synthetic tests. No final group, network, upload, public activation, purchase or registration was used.

### User decisions

- Decide how to handle the six historical personal address records and the separate agent alias.
- Verify the original JSON distribution rights and approve an exact direct file URL in place of TODO(url).
- Decide whether to release the three anonymized E7 projections and approve a separate base URL if permitted.
- Confirm public MATLAB eligibility, the exact action versions and remaining runner and storage capacity.
- Review all content and artifacts before authorizing publication or moving the templates into the active workflow directory.

### Changed files (60)

```text
README.md
ci/benchmarks.json
ci/experiments.yml
ci/gate1.yml
ci/gate2.yml
ci/gate3-4.yml
ci/matlab-smoke.yml
ci/python-checks.yml
docs/ci_plan.md
docs/decisions.md
docs/genai/log.md
docs/review_v51.md
src/+rap/ciPartition.m
src/+rap/ciRoster.m
src/+rap/ciSelection.m
src/+rap/codeVersion.m
src/+rap/probeS1.m
stage_versions.json
tests/ciTest.m
tests/fixtures/ci.json
tools/ci_inputs.py
tools/ci_job.py
tools/ci_reports.py
tools/ci_stage.m
tools/ci_workflows.py
tools/compare_ci.m
tools/compare_platforms.py
tools/package_t1.py
tools/reference_ci.py
tools/rehearse_ci.py
tools/run_local.py
tools/scan_release.py
tools/verify_arm.py
tools/verify_battery.py
tools/verify_cart.py
tools/verify_cell.py
tools/verify_changes.py
tools/verify_ci.py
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
tools/verify_supply.py
tools/verify_t1.py
tools/verify_traffic.py
tools/verify_two_arms.py
tools/verify_warehouse.py
```

### Local output

```text
out/v51-mComplete511-20261229-125520-333281-JST 24.162 s
CHECK Original controls 8/8
FOUND left boundary ciTest1/invalid
FOUND last part ciTest2/ordinary
FOUND part cap ciTest3/terminal
FOUND empty worker ciTest4/invalid
FOUND all inputs ciTest5/ordinary
FOUND skip first ciTest6/ordinary
FOUND omit terminal ciTest7/terminal
FOUND terminal distributed ciTest8/terminal
FOUND float ciTest9/invalid
FOUND counts ciTest10/altered
FOUND unique ciTest11/altered
MISSED worker ordering
FOUND early join ciTest13/workerSelection
FOUND cold start ciTest14/wrongWorker
FOUND stage ciTest15/wrongWorker
FOUND verdict ciTest16/wrongWorker
FOUND wrong cohort ciTest17/wrongWorker
out/v51-orderAgain511-20261229-125639-306334-JST 6.315 s
ORDER variant 1 Partition 1 has an incorrect count or checkpoint order.
ORDER variant 2 Incomplete checkpoint union.
ORDER variant 3 Partition 1 has an incorrect count or checkpoint order.
ORDER variant 4 accepted c+b+a+gate
out/v51-old511-20261229-130231-290954-JST 163.687 s
out/islands-512-1-20261229-130239-485-JST
{"startedJST":"2026-12-29 13:02:38.850","tested":103,"matched":103,"errors":0,"mismatches":0,"events":41233,"jobs":7224,"recoveriesLast":8,"trafficIssues":0,"auditIssues":0,"seconds":153.3296252,"endedJST":"2026-12-29 13:05:12.194"}
out/v51-old512-20261229-130231-289951-JST 147.399 s
out/islands-528-4-20261229-130239-584-JST
{"startedJST":"2026-12-29 13:02:38.887","tested":97,"matched":97,"errors":0,"mismatches":0,"events":36087,"jobs":6250,"recoveriesLast":5,"trafficIssues":0,"auditIssues":0,"seconds":136.7073468,"endedJST":"2026-12-29 13:04:55.611"}
out/v51-small511-20261229-130523-879900-JST 484.351 s
out/ci-check-0001-0999-20261229-130530-213-JST
observed.jsonl 83fd3c00dca2ea774bb2d74a84658b287c12b786a6d0a9eb0170e624104c7e72 500 records
out/v51-small512-20261229-130523-881178-JST 482.079 s
out/ci-check-0002-1000-20261229-130530-246-JST
observed.jsonl c0ddd202dc4456db9189da883b746c4059777a6fc8ac05135b1240fd6e68da6d 500 records
out/v51-rosters511-20261229-131341-929578-JST 7.022 s
{'Rosters 81 imported from JSON, 2246 selected positions, 1426 attempted positions, 7 joins, 3 dependent verdicts'}
out/v51-rechecked511-20261229-131357-593260-JST 162.192 s
out/islands-512-1-20261229-131404-321-JST
{"startedJST":"2026-12-29 13:14:03.779","tested":103,"matched":103,"errors":0,"mismatches":0,"events":41233,"jobs":7224,"recoveriesLast":8,"trafficIssues":0,"auditIssues":0,"seconds":152.9600902,"endedJST":"2026-12-29 13:16:36.752"}
out/v51-rechecked512-20261229-131357-594157-JST 146.109 s
out/islands-528-4-20261229-131404-526-JST
{"startedJST":"2026-12-29 13:14:03.923","tested":97,"matched":97,"errors":0,"mismatches":0,"events":36087,"jobs":6250,"recoveriesLast":5,"trafficIssues":0,"auditIssues":0,"seconds":136.5093321,"endedJST":"2026-12-29 13:16:20.446"}
out/v51-repeat511-20261229-131642-691147-JST 486.428 s
out/ci-check-0001-0999-20261229-131649-006-JST
observed.jsonl 284557bd68200a1bf27e3d71d31c75fdf8698282e49345d8655e3f354cd5f394 500 records
out/v51-repeat512-20261229-131642-692072-JST 482.897 s
out/ci-check-0002-1000-20261229-131649-068-JST
observed.jsonl e35d8d37c37cbaa9dcd19d81f5b1b0c4d16dfad890e810bb5d7d4890297176bc 500 records

Python damage checks and metadata controls
changed ref cap test_rosters
changed ref zero test_rosters
changed ref verdict test_rosters
changed ref numbering test_rosters
changed ref strings test_rosters
changed ref order test_rosters
changed ref union test_rosters
changed ref methods test_rosters
changed cross amount test_abstract_cross_platform
changed cross number test_abstract_cross_platform
changed cross float-all test_abstract_cross_platform
changed cross timing test_abstract_cross_platform
changed cross events test_abstract_cross_platform
changed cross length test_abstract_cross_platform
changed cross method test_invalid_records
changed cross complete test_invalid_records
changed cross counts test_invalid_records
changed cross mandatory test_invalid_records
changed cross attempt test_invalid_records
changed cross case test_input_integrity
changed cross checksum test_input_integrity
changed cross trace test_abstract_cross_platform
changed cross clock test_abstract_cross_platform
changed inputs length test_input_integrity
changed inputs checksum test_input_integrity
changed inputs identity test_worker_barrier
changed inputs foreign test_worker_barrier
changed inputs role test_rehearsal_is_narrow
changed inputs zero test_rehearsal_is_narrow
changed scan binary test_scanner_preserves_privacy
changed scan mail test_scanner_preserves_privacy
changed scan vendor test_scanner_preserves_privacy
changed scan sensitive test_scanner_preserves_privacy
changed scan login test_scanner_preserves_privacy
changed scan author test_scanner_preserves_privacy
changed reports continuity test_fresh_sessions
changed reports cumulative test_fresh_sessions
changed reports order test_fresh_sessions
changed reports prefix test_fresh_sessions
changed reports shipment test_synthetic_placements
changed worker outside-child test_local_receipt_boundary
changed worker wrong-receipt test_local_receipt_boundary
changed rehearsal collect-unknown test_local_receipt_boundary
changed rehearsal collect-no-copy test_local_receipt_boundary
yaml activation Workflow drift gate3-4
yaml privilege Workflow drift gate3-4
yaml auth Workflow drift gate3-4
yaml revision Workflow drift gate3-4
yaml clean Workflow drift gate3-4
yaml retention Workflow drift gate3-4
yaml pools Workflow drift gate3-4
yaml wait Workflow drift gate3-4
yaml order Workflow drift gate3-4
yaml code Workflow drift gate3-4
yaml upload Workflow drift gate3-4
yaml secret Workflow drift gate3-4
yaml extra Workflow drift gate3-4
rehearsal early Unapproved local step
rehearsal shell Unapproved local step
rehearsal write Unapproved local step
transport s6-truncated Input length mismatch
transport s6-different Input checksum mismatch
order s6 Checkpoint identity or order o001
decision s6 pallets differs at gateIndex 1, B0.
platform s6 S6/o001.pallets[0] exceeds 0.0
metadata-only s6 {'stage': 'S6', 'compute': 'c16c8e1c655ad2e38', 'checkpoints': 201, 'sameHostLabel': False, 'exact': 15820, 'continuous': 5828, 'hostTimings': 3400, 'maxAbsolute': 0}
transport s7-truncated Input length mismatch
transport s7-different Input checksum mismatch
order s7 Checkpoint identity or order x01
decision s7 Gate 2 outcome
platform s7 S7/gate.done[0] exceeds 0.0
metadata-only s7 {'stage': 'S7', 'compute': 'c1709230b687edfeb', 'checkpoints': 27, 'sameHostLabel': False, 'exact': 23244, 'continuous': 30776, 'hostTimings': 52, 'maxAbsolute': 0}
transport s9-truncated Input length mismatch
transport s9-different Input checksum mismatch
order s9 Checkpoint identity or order f01
decision s9 Invalid S9 verdict.
platform s9 S9/gate.qualified discrete value
metadata-only s9 {'stage': 'S9', 'compute': 'c3b1eaf4a9f9d47c8', 'checkpoints': 21, 'sameHostLabel': False, 'exact': 97281, 'continuous': 7862, 'hostTimings': 20, 'maxAbsolute': 0}
transport s10-first-truncated Input length mismatch
transport s10-first-different Input checksum mismatch
order s10-first Checkpoint identity or order a01_fixed
decision s10-first Gate does not follow from the 50 checkpoints
platform s10-first S10/gate.qualified discrete value
metadata-only s10-first {'stage': 'S10', 'compute': 'cb80caf56a5ecc870', 'checkpoints': 51, 'sameHostLabel': False, 'exact': 242881, 'continuous': 1998, 'hostTimings': 0, 'maxAbsolute': 0}
transport s10-repeat-truncated Input length mismatch
transport s10-repeat-different Input checksum mismatch
order s10-repeat Checkpoint identity or order a01_fixed
decision s10-repeat Gate does not follow from the 50 checkpoints
platform s10-repeat S10/gate.qualified discrete value
metadata-only s10-repeat {'stage': 'S10', 'compute': 'cfcff680e49e8b682', 'checkpoints': 51, 'sameHostLabel': False, 'exact': 244504, 'continuous': 5417, 'hostTimings': 0, 'maxAbsolute': 0}
tree s9 Frozen manifest digest
source s9 Different frozen source
tree s10-first Frozen manifest digest
source s10-first Different frozen source
tree s10-repeat Frozen manifest digest
source s10-repeat Different frozen source
tree s17 Frozen manifest digest
source s17 Different frozen source
tree s18 Frozen manifest digest
source s18 Different frozen source
Total 95 {'changed': 44, 'yaml': 13, 'rehearsal': 3, 'transport': 10, 'order': 5, 'decision': 5, 'platform': 5, 'tree': 5, 'source': 5} missed []

Python independent comparison
Auxiliary {'events': 79074, 'jobs': 11309, 'compared': 2000, 'valid': 1000, 'level0': 1000} differences or serious issues 0 []
Verified worker partitions {'warehouses': 1000, 'events': 39396, 'parts': 8716, 'terminals': 469}
Elapsed 2.5125015

Host timing differences and digests after in-memory normalization
{
  "seen": 1000,
  "metrics": {
    "exact": 672359,
    "timings": 6998,
    "continuous": 186,
    "maximum": 0
  },
  "differences": {
    "seconds": 2000,
    "bargainSeconds": 4998
  },
  "normalized": [
    "bd8100faabba606680b7c060da97180208a49b584c6f8e5a31b76bcc187647f6",
    "32f07ef048151e936157149275b57ff33a240486648b6314468b3c11c85c2fc0"
  ]
}
out/ci-r/20261229-133924-129808-JST 2026-12-29T13:39:24.130603+09:00 to 2026-12-29T14:02:34.029270+09:00
receipt.json cb48e8093f197b02d0953cd9f9711ccaa148382463c345347015d4eaea8eb6aa
01.log python -B tools/transitions.py 0.061 s exit 0
02.log python -B tools/verify_t1.py 484.439 s exit 0
03.log python -B tools/reference_arm.py 1.699 s exit 0
04.log python -B tools/reference_audit.py 7.634 s exit 0
05.log python -B tools/reference_battery.py 0.352 s exit 0
06.log python -B tools/reference_cart.py 0.736 s exit 0
07.log python -B tools/reference_cell.py 1.644 s exit 0
08.log python -B tools/reference_changes.py 0.63 s exit 0
09.log python -B tools/reference_ci.py 0.144 s exit 0
10.log python -B tools/reference_compare.py 2.835 s exit 0
11.log python -B tools/reference_erc.py 0.43 s exit 0
12.log python -B tools/reference_execution.py 0.337 s exit 0
13.log python -B tools/reference_faults.py 0.56 s exit 0
14.log python -B tools/reference_figures.py 0.786 s exit 0
15.log python -B tools/reference_flow_experiments.py 0.317 s exit 0
16.log python -B tools/reference_flow_gate.py 0.594 s exit 0
17.log python -B tools/reference_gate4.py 1.624 s exit 0
18.log python -B tools/reference_heavy.py 0.622 s exit 0
19.log python -B tools/reference_islands.py 0.389 s exit 0
20.log python -B tools/reference_jitter.py 0.419 s exit 0
21.log python -B tools/reference_methods.py 1.755 s exit 0
22.log python -B tools/reference_move.py 13.49 s exit 0
23.log python -B tools/reference_orders.py 0.118 s exit 0
24.log python -B tools/reference_oversize.py 0.129 s exit 0
25.log python -B tools/reference_packing.py 0.363 s exit 0
26.log python -B tools/reference_pallet.py 0.324 s exit 0
27.log python -B tools/reference_priority.py 0.465 s exit 0
28.log python -B tools/reference_rack.py 0.137 s exit 0
29.log python -B tools/reference_rack_film.py 0.086 s exit 0
30.log python -B tools/reference_recall.py 0.28 s exit 0
31.log python -B tools/reference_recall_flow.py 0.275 s exit 0
32.log python -B tools/reference_repair.py 1.96 s exit 0
33.log python -B tools/reference_run.py 11.438 s exit 0
34.log python -B tools/reference_safety.py 9.439 s exit 0
35.log python -B tools/reference_scenarios.py 0.297 s exit 0
36.log python -B tools/reference_scene.py 0.204 s exit 0
37.log python -B tools/reference_small.py 1.301 s exit 0
38.log python -B tools/reference_stall.py 2.643 s exit 0
39.log python -B tools/reference_statistics.py 0.276 s exit 0
40.log python -B tools/reference_supply.py 0.519 s exit 0
41.log python -B tools/reference_supply_small.py 1.189 s exit 0
42.log python -B tools/reference_traffic.py 1.937 s exit 0
43.log python -B tools/reference_two_arms.py 0.519 s exit 0
44.log python -B tools/reference_warehouse.py 1.67 s exit 0
45.log python -B tools/reference_weak_spots.py 2.591 s exit 0
46.log python -B tools/ci_job.py python 0.19 s exit 0
47.log START_HERE('S1') 811.024 s exit 0
48.log python -B tools/ci_job.py smoke 2.511 s exit 0
s10-first cb80caf56a5ecc870 70be0a387eab3c9c3fc1e6dbf843b39722a92c9169ca442ddba1718524a573a6
s10-repeat cfcff680e49e8b682 001ba4901e0ca0a6f33c5a0244fc4c1d4e55d9f4a862c45eafe4969b5b115a17
s6 c16c8e1c655ad2e38 336c5489b34aeb40fca5cbf5a9590b267748ddd627febf796ae33c37879e4a11
s7 c1709230b687edfeb 33d01c3f8dfcde211397a597a149021a28f638cb5add99942193426bf218a2d5
s9 c3b1eaf4a9f9d47c8 bc76e096c3143b654ef3a43c08d458220f6c63fdb540452b39b5959096ae7313

Two runs on the same machine and a deliberately rejected comparison
$ python -B tools/compare_platforms.py dist/v49-first/T2_v49_S18_local_results.zip dist/T2_v49_S18_local_results.zip
{"checkpoints": 180, "compute": "ced9bba4ef0606cf6", "continuous": 8470, "exact": 174143, "hostTimings": 2167, "maxAbsolute": 0, "sameHostLabel": true, "stage": "S18"}
Compared the supplied records. This comparison cannot certify either host.
exit 0
$ python -B tools/compare_platforms.py dist/T2_v51_S1_local_results.zip out/ci-r/20261229-133924-129808-JST/repo/dist/T2_v51_S1_local_results.zip
Mismatch or invalid bundle. Incomplete stage
exit 1 (expected, both S1 files are incomplete)
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.053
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
Ran 356 tests in 486.109s

OK
Text-level checks only. MATLAB was not executed.
wall_s=486.81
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
wall_s=3.896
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
wall_s=186.664
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=4.049
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.686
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
wall_s=1.927
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.251
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.488
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.199
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.375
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
wall_s=0.195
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
wall_s=0.588
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=3.159
gate 02 events=2494 jobs=489 seconds=2.158
gate 03 events=2613 jobs=513 seconds=4.129
gate 04 events=2900 jobs=570 seconds=8.306
gate 05 events=2958 jobs=580 seconds=6.723
gate 06 events=2537 jobs=498 seconds=4.066
gate 07 events=2318 jobs=455 seconds=5.050
gate 08 events=2417 jobs=472 seconds=5.425
gate 09 events=3240 jobs=636 seconds=10.492
gate 10 events=3178 jobs=626 seconds=15.361
gate 11 events=2722 jobs=536 seconds=11.842
gate 12 events=2440 jobs=478 seconds=7.599
gate 13 events=2526 jobs=494 seconds=5.938
gate 14 events=2797 jobs=549 seconds=7.981
gate 15 events=2770 jobs=542 seconds=44.533
gate 16 events=2758 jobs=539 seconds=20.993
gate 17 events=2296 jobs=449 seconds=6.726
gate 18 events=1832 jobs=356 seconds=2.920
gate 19 events=2301 jobs=448 seconds=14.364
gate 20 events=2733 jobs=532 seconds=6.771
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=60.517
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.337
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.617
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.372
exit 0
```

```text
$ python -B tools/reference_oversize.py
15 synthetic oversize examples reproduced.
wall_s=0.121
exit 0
```

```text
$ python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
Matched 2000 synthetic histories and 10 synthetic report groups. {'items': 19960, 'events': 221069, 'legs': 57567, 'diverted': 622, 'braking': 210, 'returned': 11314, 'sent': 5805, 'rejected': 2841, 'late': 3382}
Synthetic report identical
wall_s=4.526
exit 0
```

```text
$ python -B tools/reference_priority.py
Six service-class controls matched.
wall_s=0.454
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
wall_s=0.328
exit 0
```

```text
$ python -B tools/reference_cart.py
Express controls matched. Loaded and empty minima and corner radius (15, 17, 1741.4074767267998)
wall_s=0.732
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.324
exit 0
```

```text
$ python -B tools/reference_changes.py
Order-change controls match.
wall_s=0.666
exit 0
```

```text
$ python -B tools/reference_faults.py
Fault controls matched.
wall_s=0.551
exit 0
```

```text
$ python -B tools/reference_battery.py
Battery controls matched.
wall_s=0.33
exit 0
```

```text
$ python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
Battery pilot runs 80 failed 0
| full | 20 | 144000 | 144000 | 3409 | 0 | 27323 | 43700 | 20 |
| half | 20 | 144000 | 144000 | 3549 | 0 | 226506 | 21265 | 20 |
| thirty | 20 | 144000 | 144000 | 3549 | 0 | 295777 | 11905 | 20 |
| mixed | 20 | 149400 | 149400 | 3417 | 44 | 253115 | 4680 | 20 |
wall_s=0.429
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.493
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.051
exit 0
```

```text
$ python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
Supply pilot 60 failed 0
[{'method': 'fixed', 'earlier': 0, 'equal': 20, 'later': 0, 'lastPlaceS': 115454, 'waitS': 41115, 'emptyS': 160018, 'negotiations': 0, 'medianUs': 0, 'maxUs': 0}, {'method': 'oneway', 'earlier': 14, 'equal': 0, 'later': 6, 'lastPlaceS': 113923, 'waitS': 33764, 'emptyS': 160287, 'negotiations': 4712, 'medianUs': 3239.5, 'maxUs': 70322}, {'method': 'twoway', 'earlier': 16, 'equal': 0, 'later': 4, 'lastPlaceS': 113344, 'waitS': 31711, 'emptyS': 158354, 'negotiations': 4712, 'medianUs': 3805.0, 'maxUs': 21086}]
wall_s=0.666
exit 0
```

```text
$ python -B tools/reference_stall.py
Matched 11 stress controls and 50 reduced opposed examples.
wall_s=2.556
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
wall_s=15.129
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=1.589
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 3.531
gate a02_fixed 2448 481 0 3.787
gate a03_oneway 2448 480 0 4.662
gate a02_twoway 2454 483 0 4.756
gate a03_twoway 2448 480 0 1.58
gate a02_oneway 2456 483 0 5.169
gate a01_fixed 2601 510 0 5.315
gate a01_twoway 2601 510 0 6.423
gate a01_oneway 2601 510 0 6.684
gate a04_fixed 2166 425 0 4.033
gate a04_oneway 2166 425 0 4.942
gate a04_twoway 2170 426 0 4.958
gate a06_fixed 2332 459 0 5.461
gate a05_fixed 2891 568 0 7.764
gate a06_oneway 2328 458 0 6.581
gate a06_twoway 2327 457 0 6.421
gate a05_oneway 2891 568 0 9.149
gate a05_twoway 2891 568 0 9.183
gate a07_fixed 2790 546 0 7.561
gate a07_oneway 2788 546 0 8.84
gate a09_fixed 2683 524 1 5.314
gate a07_twoway 2788 546 0 8.811
gate a08_fixed 2225 434 1 8.776
gate a08_oneway 2227 435 1 9.26
gate a08_twoway 2227 435 1 9.272
gate b03 2456 481 0 0.972
gate a10_fixed 2575 505 0 5.978
gate a10_oneway 2577 505 0 7.029
gate a09_oneway 2683 524 1 12.459
gate b02 2602 510 0 4.948
gate a10_twoway 2570 503 0 6.942
gate b01 2595 509 0 6.971
gate a09_twoway 2683 524 1 12.494
gate b04 2699 530 0 5.413
gate b05 2461 486 0 5.477
gate b07 2160 425 0 3.85
gate b06 2165 424 0 4.858
gate b08 2641 518 0 5.62
gate b10 2379 466 0 4.575
gate b12 2563 503 0 3.514
gate b11 2335 460 0 5.257
gate b09 2873 565 0 7.359
gate b14 2257 442 0 4.588
gate b15 2197 429 2 4.031
gate b16 2232 437 0 2.944
gate b13 2378 444 0 6.562
gate b17 2695 529 0 4.75
gate b18 2447 480 0 4.796
gate b20 1302 231 0 3.45
gate b19 2573 503 0 6.988
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=52.827
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=3.314
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
repeat a03_fixed 2448 480 0 3.514
repeat a02_fixed 2460 484 0 3.763
repeat a03_oneway 2448 480 0 4.57
repeat a02_twoway 2460 484 0 4.943
repeat a02_oneway 2460 484 0 5.137
repeat a03_twoway 2448 480 0 1.662
repeat a01_fixed 2601 510 0 5.261
repeat a01_twoway 2601 510 0 6.448
repeat a01_oneway 2601 510 0 6.835
repeat a04_fixed 2170 426 0 4.095
repeat a04_oneway 2162 424 0 4.829
repeat a04_twoway 2162 424 0 4.756
repeat a06_fixed 2343 459 1 5.842
repeat a05_fixed 2891 568 0 7.745
repeat a06_oneway 2332 458 0 6.694
repeat a05_twoway 2891 568 0 9.036
repeat a05_oneway 2891 568 0 9.126
repeat a06_twoway 2344 459 1 6.808
repeat a07_fixed 2786 546 0 7.502
repeat a08_fixed 2227 435 1 4.989
repeat a07_oneway 2786 546 0 8.902
repeat a08_oneway 2230 436 1 5.926
repeat a08_twoway 2226 436 1 5.717
repeat b01 2597 509 0 0.412
repeat a07_twoway 2786 546 0 8.713
repeat a10_fixed 2588 507 1 6.102
repeat b02 2602 510 0 4.793
repeat a10_oneway 2584 507 0 7.087
repeat b03 2465 483 0 5.283
repeat a10_twoway 2584 507 0 7.25
repeat b04 2698 530 0 5.331
repeat b09 2881 567 0 0.383
repeat b07 2166 425 0 3.911
repeat b06 2169 425 0 4.837
repeat b05 2461 486 0 5.505
repeat b11 2330 458 0 0.954
repeat a09_fixed 2685 524 1 17.271
repeat b08 2638 517 0 5.753
repeat a09_oneway 2683 524 1 18.478
repeat b17 2697 529 0 1.011
repeat b10 2375 465 0 4.85
repeat a09_twoway 2683 524 1 18.4
repeat b16 2241 437 0 2.984
repeat b12 2571 505 0 5.18
repeat b14 2261 443 0 4.817
repeat b19 2574 504 0 2.126
repeat b20 1330 236 0 2.501
repeat b18 2458 482 0 4.049
repeat b13 2334 433 0 10.503
repeat b15 2192 428 1 12.013
Rebuilt all 50 S10 controls, qualified True failed []
wall_s=54.574
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
S10 v45 cfcff680e49e8b682 reports=identical qualified=True failed=[]
wall_s=3.361
exit 0
```

```text
$ python -B tools/reference_pallet.py
pilot E1/E2 uniform, enumeration, sampling and capacity controls matched.
wall_s=0.291
exit 0
```

```text
$ python -B tools/reference_repair.py
pilot repair motion and stability examples matched.
wall_s=1.946
exit 0
```

```text
$ python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
pilot 10 files, E1/E2 50 orders each with four rates, E4 {'scenarios': 297, 'missing': 3, 'independent': 100, 'singleRemovals': 2357, 'independentRemovals': 100, 'disagreements': 73, 'kinds': {'4': 50, '5': 50, '6': 50, '1': 49, '2': 49, '3': 49}, 'restoreFailures': {'0': 59, '1': 232, '2': 6}, 'rebuild': {'automatic': 73, 'moves': 4607, 'seconds': 69670.79058783219, 'added': 2, 'minMargin': 5}, 'restore': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}, 'local': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}}
wall_s=23.949
exit 0
```

```text
$ python -B tools/reference_jitter.py
Physical feed prefix, timed pickup and drop and common-carton controls matched.
wall_s=0.427
exit 0
```

```text
$ python -B tools/reference_flow_experiments.py
pilot E3 settings, E5 levels, E8 windows and synthetic controls matched.
wall_s=0.294
exit 0
```

```text
$ python -B tools/flow_pilot_report.py --compare out/autopilot/v47-controls
pilot S14 {'ok': 1080, 'reproduced': 1080, 'events': 3353528, 'jobs': 507439, 'delays': 930354}
pilot S15 {'ok': 280, 'reproduced': 94, 'events': 669455, 'jobs': 131298, 'delays': 0}
pilot S16 {'ok': 220, 'reproduced': 80, 'events': 526281, 'jobs': 103242, 'delays': 0}
pilot checked 360 E3 triplets, 280 E5 observations and 210 E8 slots
wall_s=60.522
exit 0
```

```text
$ python -B tools/reference_execution.py
Four synthetic floor schedules and eight grant tables matched.
wall_s=0.342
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
wall_s=19.417
exit 0
```

```text
$ python -B tools/reference_scenarios.py
random 60 invalid [(5, 'overlap'), (12, 'overlap'), (16, 'overlap'), (19, 'overlap'), (21, 'overlap'), (37, 'overlap'), (46, 'fleet'), (52, 'overlap'), (57, 'overlap')]
rule 60 invalid []
ai 60 invalid []
wall_s=0.306
exit 0
```

```text
$ python -B tools/reference_weak_spots.py
Weak-spot schema, hand projection and 46 reduced duration controls matched.
wall_s=2.529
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
wall_s=2.054
exit 0
```

```text
$ python -B tools/reference_statistics.py
Five synthetic paired controls, three interval methods and 10000 replicates matched.
wall_s=0.262
exit 0
```

```text
$ python -B tools/reference_figures.py
Recomputed 12 figure datasets with 923 rows
E2 n 50 mean difference -0.13460560988244 interval selection undecided
E3 n 10 mean difference -9.03333333333344 interval selection undecided
E4 n 22 mean difference -389.20128075872725 interval selection undecided
wall_s=0.765
exit 0
```

```text
$ python -B tools/interval_report.py --compare
Matched 24000 samples, 72000 intervals and all 36 tail tallies. Max absolute discrepancy 8.554268404736831e-14
wall_s=1.953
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
Read back 12 PNGs and SVGs, 577 labels. README matches 19 CSV claims. Max numeric error 1.8189894035458565e-12
wall_s=2.305
exit 0
```

```text
$ python -B tools/make_tables.py --compare
README claims matched 19
Matched all figure data, maximum absolute difference 1.8189894035458565e-12
Verified 5 Markdown files in pilot mode.
wall_s=1.921
exit 0
```

```text
$ python -B tools/reference_ci.py
Ten partition examples including the 256-worker boundary matched.
wall_s=0.135
exit 0
```

```text
$ python -B tools/ci_workflows.py --compare
Verified 6 manual templates, 43 independent Python entries, 84 artifact uploads in the plan. Historical payload estimate 41467673 budget 126975538 bytes.
wall_s=0.161
exit 0
```

```text
$ python -B tools/ci_inputs.py --compare
Verified local historical MATLAB source trees and computation digests {'s9': 187, 's10-first': 293, 's10-repeat': 294, 's17': 367, 's18': 387}
wall_s=0.781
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
wall_s=0.913
exit 0
```

```text
$ python -B tools/rehearse_ci.py --compare
Rehearsal 20261229-133924-129808-JST v51 Python steps 46 S1 tests 601 local status ERROR S1 complete False hosted False
Read back five archived decisions, including the failed B06 and the separate repeat.
wall_s=9.727
exit 0
```

```text
$ python -B tools/scan_release.py --compare
{"checkoutMaximumBytes": 128360, "checkoutPaths": 834, "codeFiles": 613, "head": "60ae4fd60e0ca9880a86cd5f3ac57d6cca757c94", "identities": {"affectedCommits": 8, "authorEmailFields": 6, "bothOther": 6, "commits": 127, "commitsWithEmail": 6, "committerEmailFields": 6, "identityFields": 14, "noreplyOnlyCommits": 119, "otherAuthor": 8, "otherCommitter": 6, "otherNonDomainFields": 2, "reachableAffected": 8, "reachableCommits": 124, "reflogOnlyCommits": 3, "uniqueNonNoreplyEmails": 1, "uniqueOtherIdentities": 2}, "limitPerSection": 120, "limitations": "Paths and matching values are masked where sensitive. The scan cannot determine authorship, rights or absence of secrets.", "maximumBytes": 130896, "scope": "Checkout plus every commit reachable from local refs and reflogs", "totals": {"checkout": {"code_provenance_review": 1, "possible_raw_excerpt": 32, "raw_carton_object": 470}, "historicalBlobs": {"code_provenance_review": 1, "possible_raw_excerpt": 72, "raw_carton_object": 560}}, "trees": 125, "uniqueBlobs": 2407, "unreadObjects": 0}
Read-only inventory. Counts need manual review. No publication decision.
wall_s=10.366
exit 0
```
