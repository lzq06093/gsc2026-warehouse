# Warehouse pilot review | v47

Read [protocol and hand checks](../experiments_flow.md), [decisions](../decisions.md) and [log](../genai/log.md). The final evaluation is locked. Use only fresh tuning workspaces. Earlier gates are compared from archived bundles only.

```text
python -B tools/reference_jitter.py --export out/autopilot/v47-random
python -B tools/reference_flow_experiments.py --export out/autopilot/v47-controls
addpath('tools')
compare_flow_pilots('out/autopilot/v47-random/inputs.jsonl',1:2:999)
compare_flow_pilots('out/autopilot/v47-random/inputs.jsonl',2:2:1000)
```

Pass both observed.jsonl paths to the --compare mode of reference_jitter.py following the input folder. At the source commit build the code archive, then run run_local.py with explicit stage S1 and timeout 3600. After the S1 development check, run S14, S15 and S16 on the authenticated tuning manifest using separate working directories. Preserve all receipts and the code archive at that revision. The launcher continues session-budget breaks. Use flow_pilot_report.py --write with the independently generated control directory on a fresh destination. The comparison below is read-only.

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
```

## Execution evidence (JST, UTC+9)

Source commit `e690f5247802e7a572cca1abd090b39733079f42`. Resolve the final evidence commit with `git log -1 --format=%H p5-flow-experiments -- docs/review_v47.md`. The full final hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. All 556 S1 tests passed in 678.6658169 s. The full S1 run took 736.404 s. Computation `c5b8e1d84291b1f75`. The local development check passed. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left S1 at ERROR with s1_complete false. MATLAB exited 1 and the launcher exited 0. Formal verification was not run. The 45 command exit codes were all zero. The Python suite passed 305 checks in 379.132 s wall time.

Code `dist/p1_code_v47.zip` SHA-256 `2f247306734e496d094374f05680041a53f0b57ed2838b1b3e016da9a15b8fc2`. Result `dist/T2_v47_S1_local_results.zip` SHA-256 `cc21afb34d79054bd3f22091781bda7250c8e6ab3ea470921299bc17c534d083`.

### What was evaluated

The source above produced S1 and all three stage archives. Use the checker from the evidence commit to replay manual custody after a permanent failure. The original source package predates this reporting fix. The pilot used only the 50 authenticated tuning orders in ten groups of five. Every new trial is marked pilot. No final permission was created. The positive final evaluation path, physical station and official validation were not run. Earlier gate results were compared read-only. Neither S9 nor S10 ran here.

[Protocol and observations](../experiments_flow.md) gives the three hand checks, fixed outcome, projected resources and all design means. The twelve E3 designs follow one-factor changes about the shared reference. There was no change in rank, estimator, method, deadline, home, arrival permutation or supply rule after inspection. The first source commit was a53a20b3dc5c126dbd41c5d9a4408b1185caba90. The second corrected just the pre-draw pool witness in the Python reference and added its regression and decision entry.

REVIEW. Use the seven shared windows on exactly the same carton, including only the sealed part of a load reservation. Failure draws cover the seven ordinary rack units. A real missed clock discloses a delay without revealing the end of that delay. A cancelled, rescued pickup is supported by a dated, retired-unit staff receipt. See [decisions](../decisions.md) for these limits and verified source reuse during the Python checks.

### Stage receipts on 2026-12-29 JST

All three stages reached COMPLETE with MATLAB and launcher exit 0. Elapsed times are wall seconds, with at most two concurrent MATLAB sessions. The original stage directory, including each SHA-256-addressed history under receipts, must remain next to its run record. The ZIP contains the checkpoint commitments. Keep the code package, results, dated local workspace and independent controls together.

| Archive | SHA-256 | Computation | Start | End | Elapsed | Checkpoints | Reused |
|---|---|---|---|---|---:|---:|---:|
| dist/T2_v47_S14_local_results.zip | e295eca97518818bb06fa57f701445346f2ed1b533f24930b304aaf13e5f6cbc | c364e07da016cc8c3 | 01:01:04 | 06:03:06 | 18122.215 | 360 | 255 |
| dist/T2_v47_S15_local_results.zip | 32d2dc3f9d0555b4cf6416485123440b82d8181965c4d4cb918e4eea82ac9dcc | cde753922587372a2 | 01:01:19 | 02:27:49 | 5189.996 | 280 | 0 |
| dist/T2_v47_S16_local_results.zip | 62ad5bc4df3bf1e5d25c1d42fa961f4628dc07fcc85efe911c2e8be9495663f2 | cba0358d132f2b6dc | 02:29:20 | 03:30:25 | 3665.125 | 10 | 0 |

The first S14 session reached the budget after 255 triplets. START_HERE signalled CONTINUE with MATLAB exit 1. The launcher saved the partial archive and resumed at w256 in the same workspace at 04:51:39. The final 360 names appeared once each in the combined log. All 255 prior summary objects and MAT files were identical before and after continuation. The resumed 105 triplets completed on the same code and the final MATLAB exit was zero. The retained partial archive and checksum appear below.

The prespecified panel covered 1080 E3 observations, 94 S15 trials, ten S16 baselines and 70 withdrawals. An additional 186 plus 140 oracle histories were generated separately in 133.877 s. All histories below were compared, with the primary panel preserved. The extra controls never replaced a selected index. The S16 rows use the same 30 cartons at all seven locations, with separate no-request baselines.

| Stage | Histories | Primary replay | Supplemental replay | Events | Completed jobs | Timed services in jitter ledger |
|---|---:|---:|---:|---:|---:|---:|
| S14 | 1080 | 1080 | 0 | 3353528 | 507439 | 930354 |
| S15 | 280 | 94 | 186 | 669455 | 131298 | 0 |
| S16 | 220 | 80 | 140 | 526281 | 103242 | 0 |

The additional local check out/autopilot/trajectory_replay47.py (SHA-256 0b9f979a7d7450bdedb8ee9d2ea9c7ce60ef6d85e3c824605f26401e3c73d17d) decoded the per-vehicle runs of compass steps, starting from the mapped homes. For every second of joint operation it checked for a shared endpoint, including a following vehicle entering the leader's old cell. It checked legal arcs, dwell at both mapped addresses through the actual completion, retirement, outages and closures. Ten synthetic history changes were rejected. The CSV check re-read the individual ZIP summaries and reconciled statuses, clocks, means' inputs, call totals, contrasts and per-case costs. No gate selectors or scheduler were called by the physical replay.

### Independent controls and corrections

All 200 v33 histories at 1:5:996 matched the locked external inputs. The comparison spanned 77320 events, 13474 trips and 13 recoveries, with MATLAB times of 177.2001332 and 155.5705069 s. A later Python-only change left these MATLAB sources unchanged. For synthetic warehouse i use seed 2027473000+i. Cases 1 through 500 cover delay and capacity, the next 280 cover all stress levels, and the remaining 220 give reference and withdrawal histories at all seven positions. The first MATLAB loops took 761.092 and 770.969 s.

The initial comparison matched 992 of 1000 inputs. Cases 785, 827, 876, 888, 901, 926, 969 and 990 differed only in the recorded pre-draw population size. Removing a selected carton also shrank a Python list aliased to the candidate pool when no fresh owner remained. No identity, draw, route or clock changed. Preserving the pre-draw list fixed the witness. Both comparison passes, including the repeat on fresh MATLAB workspaces in 681.087 and 692.712 s, agreed on all 1220 histories, 246104 events, 41124 jobs and 20368 handling receipts. The 17001 additional waits are service overruns. The seven withdrawal counts were 32, 32, 32, 31, 31, 31 and 31. Measured computation time is excluded from identity.

| Local synthetic file under out/autopilot | SHA-256 |
|---|---|
| v47-random/inputs.jsonl and v47-random-corrected/inputs.jsonl | adf6d819fb52549b3e28eba561a3b24b2b8af143846a137965ed2b20677bcfda |
| v47-random/expected.jsonl | cfd3ba27d99bb429f13ff644aff964c2f4d30d04530d700132a7d22fb0d5831d |
| v47-random-corrected/expected.jsonl | ecb67ba3831a67a1643b3381b153646558a5f11981de1d009bc40ae40f536ee1 |

The first tuning reference export produced 463 of 464 files. At w142 the forecast planner passed a fraction to the existing integer-eighths loading interface. The corrected export filled that slot and changed eleven earlier controls in the risk panel (2, 31, 58, 60, 86, 116, 170, 226, 228, 254 and 256). All 452 others were identical. Independent exports before and after the candidate-count correction were byte-identical on all 464 primary controls. Their joint digest is 7e27658f8487a1a44f32acb518e74a3a0066183c21869f53c448b20eebde631d.

An early timing driver lacked two aggregate fields. The burst adapter needed a roster matching the request count. A draft S16 run on group one reported five wrapper errors converting empty structured audit issues to text. The corrected wrapper retained each issue's step, field and value. Its 22 runs took 473.8373 s and matched all eight prespecified group-one controls. A singleton Home segment was normalized to a sequence. Verify that a MATLAB JSON seed is an integer before conversion. A reservation with state loading is still sealed until an actual Load. The preflight included four matched S14 triplets and six S15 warehouses. The sample hand calculation uses the service seed offset of ten. Checkpoint interruptions using stubs kept three completed rows and ran the remaining 357, 277 and 7 once.

The first Python preflight timed out at 900 s. Isolated builds before and after sharing dependency reads produced the same archive and 15 stage labels. Reuse only exact text for lexical analysis and re-read the files before returning. The changed-source check fails if the snapshot is stale. The complete second preflight passed all 304 checks in 674.207 s without increasing the time limit.

### Post-run replay correction

S15 first raised Job completion clock at w064 in the Python report. In w064, w148 and w204, the robot picked up a carton at 589, 583 and 592 s respectively. The failure at 600 s cancelled a trip. The staff receipt at 1200 s establishes the terminal HOLD. A further case w120 was interrupted before pickup. The four fault ledgers match the independent controls. The original counter included only completed trips. It could not reconcile a valid pickup without a robotic delivery.

The evidence commit adds a check for that dated custody transition to flow_pilot_audit.py and a regression to verify_flow_pilots.py. The failed robot must match the input draw, retirement, failure, last restart and rescue. Reconcile all completed jobs plus the witnessed outstanding pickup exactly against the event log. Require the correct owner, HOLD, staff totals, no reassignment or shipment and no later vehicle activity. A handoff before pickup adds zero pickup events. The ten module tests and all 280 S15 histories passed in isolation before applying the change. The simulation, source archive, time budgets, checkpoint labels, controls and measurements were unchanged.

### Deliberate damage

The output below includes the exploratory panel before directed cases were added. The five initial misses were exercised subsequently. Case 36 exposed an extra feed address at event 180. Cases of two and seventeen cartons distinguish half-up exchange count and seed. Eighty extra warehouse trials still did not expose a fixed six-position lookahead. The short-prefix test on indices 1 to 8 with one stacked and two places admits just 2 and 3. The mutant also admitted 4 through 7. The overdue pickup test detects premature travel planning and repeated delay. Four further controls combined a missed pickup or drop with a 30-second stop or outage and matched on both implementations. The drop at 52 s used robot 1 and the pickup at 56 s used robot 3.

MATLAB rejected invalid feed positions with rap:FeedAudit and altered handling rows with rap:JitterAudit. Inconsistent paired layouts raised rap:PilotPair. The Python tests reject wrong task, wait, limit, seed, position, draw count, clock, pairing and completed load. The added rescue cases reject damaged times, destination, owner, retirement, restart, repeated custody and an unmatched pickup in a nonpermanent setting. No failure, unfavorable contrast or human intervention was removed.

### Changed files (91)

```text
README.md
docs/computation_versions.md
docs/decisions.md
docs/experiments_flow.md
docs/genai/log.md
docs/options.md
docs/review_v47.md
results/p5_e3_pilot.csv
results/p5_e5_pilot.csv
results/p5_e8_pilot.csv
results/p5_flow_pilot.json
src/+rap/applyWarehouse.m
src/+rap/assertFinalPermit.m
src/+rap/auditFaults.m
src/+rap/auditIslands.m
src/+rap/auditJitter.m
src/+rap/beginTake.m
src/+rap/codeVersion.m
src/+rap/decideWarehouse.m
src/+rap/faultEvent.m
src/+rap/flowExperiment.m
src/+rap/flowObservation.m
src/+rap/flowPilotArm.m
src/+rap/flowPilotCosts.m
src/+rap/flowPilotInput.m
src/+rap/flowPilotPlan.m
src/+rap/flowPilotProbe.m
src/+rap/flowPilotSpec.m
src/+rap/flowPilotSummary.m
src/+rap/flowPilotTargets.m
src/+rap/flowPilotTrace.m
src/+rap/jitterStep.m
src/+rap/openWarehouse.m
src/+rap/pilotRisk.m
src/+rap/probeS1.m
src/+rap/probeS14.m
src/+rap/probeS15.m
src/+rap/probeS16.m
src/+rap/stageRegistry.m
src/+rap/stageS14.m
src/+rap/stageS15.m
src/+rap/stageS16.m
src/+rap/stressLevels.m
src/+rap/supplySnapshot.m
src/+rap/warehouseEvent.m
stage_versions.json
tests/fixtures/flow_pilots.json
tests/fixtures/jitter.json
tests/flowExperimentTest.m
tests/jitterTest.m
tests/stageRunTest.m
tools/compare_flow_pilots.m
tools/flow_pilot_audit.py
tools/flow_pilot_report.py
tools/package_t1.py
tools/reference_flow_experiments.py
tools/reference_flow_gate.py
tools/reference_islands.py
tools/reference_jitter.py
tools/run_local.py
tools/service_delays.py
tools/supply_model.py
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
```

### Local output

```text
Activation and interruptions
v33 controls {"events":77320,"jobs":13474,"recoveriesLast":13,"matched":200,"seconds":[177.2001332,155.5705069]}
pilot 464 control files byte-identical
All synthetic repeats identical outside computer clocks
Synthetic controls {'events': 246104, 'jobs': 41124, 'services': 20368, 'lateActions': 17001, 'matched': 1220, 'jitter and feedLimit': 500, 'stress': 280, 'location 1': 32, 'seven windows': 220, 'location 3': 32, 'location 5': 31, 'location 7': 31, 'location 2': 32, 'location 4': 31, 'location 6': 31} mismatches 0 []
Partial results_v47_S14_PCWIN64_20261229_045135_288_JST.zip c48d479fbb07153bbe00848aca5a7e471902fb947bcb9a898512f672569b8ed2 255 255 13821.6039319
Timing 0 13817.5481386
Distinct executed jobs 360
Identical 255 initial MAT receipts before and after budget continuation
Primary reports and independent replay
pilot S14 {'ok': 1080, 'reproduced': 1080, 'events': 3353528, 'jobs': 507439, 'delays': 930354}
pilot S15 {'ok': 280, 'reproduced': 94, 'events': 669455, 'jobs': 131298, 'delays': 0}
pilot S16 {'ok': 220, 'reproduced': 80, 'events': 526281, 'jobs': 103242, 'delays': 0}
pilot checked 360 E3 triplets, 280 E5 observations and 210 E8 slots
Elapsed 60.8293618
supplemental S15 {'matched': 186, 'events': 442571, 'jobs': 86786, 'calls': 29}
Elapsed 2.3689589
supplemental S16 {'matched': 140, 'events': 334917, 'jobs': 65695, 'calls': 44}
Elapsed 2.0266129
CSV e3 rows 360 {'ok': 1080}
CSV e5 rows 280 {'ok': 280}
CSV e8 rows 210 {'ok': 210}
Elapsed 0.5526119
Additional physical replay and damaged inputs
rejected illegal arc
rejected extra step
rejected missing step
rejected shared endpoint
rejected rescue cell overlap
rejected short dwell
rejected service overlaps
rejected incorrect stop
rejected failure motion
rejected closed cell
Physical S14 e295eca97518818bb06fa57f701445346f2ed1b533f24930b304aaf13e5f6cbc {'dwellTicks': 10669241, 'services': 1014878, 'runs': 1080, 'tracks': 6660, 'robotSeconds': 42868800, 'lateSeconds': 2550217, 'delays': 930354, 'retirements': 0} in 16.318
Elapsed 16.834306
Physical S15 32d2dc3f9d0555b4cf6416485123440b82d8181965c4d4cb918e4eea82ac9dcc {'dwellTicks': 2100768, 'services': 262596, 'runs': 280, 'tracks': 1960, 'robotSeconds': 10596600, 'lateSeconds': 0, 'delays': 0, 'retirements': 10} in 7.375
Elapsed 7.9348796
Physical S16 62ad5bc4df3bf1e5d25c1d42fa961f4628dc07fcc85efe911c2e8be9495663f2 {'dwellTicks': 1651872, 'services': 206484, 'runs': 220, 'tracks': 1540, 'robotSeconds': 8253000, 'lateSeconds': 0, 'delays': 0, 'retirements': 0} in 4.076
Elapsed 4.652784
Exploratory mutation results before the directed controls
jitter root caught different result
exclusive upper endpoint caught different result
action key caught TypeError unsupported operand type(s) for -: 'NoneType' and 'int'
vehicle-specific draw caught different result
premature travel MISSED
skip overrun caught KeyError 'events'
one more feed MISSED
wrong lane end caught different result
fixed feed lookahead MISSED
forget hold caught different result
release before wait caught different result
deadline leak caught different result
longer handling estimate caught different result
arrival seed caught different result
wrong design caught different result
risk exchange MISSED
risk draw MISSED
wrong robot outage caught different result
rack reserve caught different result
wrong outage count caught different result
urgent caught different result
closure row caught different result
energy caught different result
burst clock caught different result
burst target caught different result
three locations caught different result
same order preference caught different result
midpoint caught different result
sample E5 caught different result
sample E8 caught different result
primary sign caught different result
primary reference caught different result
drop failure caught TypeError must be real number, not NoneType
Elapsed 16.6329652
premature travel caught AssertionError service left a speculative drop
double delay caught AssertionError repeated delay binding
extended lookahead coverage 80 False
risk exchange 2 [[1, 2]] []
risk draw 17 [[7, 17], [11, 14]] [[11, 17], [7, 14]]
one more feed case 36 first differing event 180
fixed feed lookahead needs designed case
six-lookahead mutant caught by two-place prefix regression
Additional report regressions after S15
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

----------------------------------------------------------------------
Ran 10 tests in 3.860s

All stage source lists and bytes unchanged
OK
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

----------------------------------------------------------------------
Ran 305 tests in 378.676s

OK
Text-level checks only. MATLAB was not executed.
wall_s=379.132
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
wall_s=3.565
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
wall_s=183.222
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=3.692
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.653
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
wall_s=1.891
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.241
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.48
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.198
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.38
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.129
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.185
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
wall_s=0.598
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=3.024
gate 02 events=2494 jobs=489 seconds=2.141
gate 03 events=2613 jobs=513 seconds=4.016
gate 04 events=2900 jobs=570 seconds=8.227
gate 05 events=2958 jobs=580 seconds=6.933
gate 06 events=2537 jobs=498 seconds=4.089
gate 07 events=2318 jobs=455 seconds=5.125
gate 08 events=2417 jobs=472 seconds=5.442
gate 09 events=3240 jobs=636 seconds=10.919
gate 10 events=3178 jobs=626 seconds=15.649
gate 11 events=2722 jobs=536 seconds=12.206
gate 12 events=2440 jobs=478 seconds=7.705
gate 13 events=2526 jobs=494 seconds=6.098
gate 14 events=2797 jobs=549 seconds=8.049
gate 15 events=2770 jobs=542 seconds=44.010
gate 16 events=2758 jobs=539 seconds=20.756
gate 17 events=2296 jobs=449 seconds=7.301
gate 18 events=1832 jobs=356 seconds=3.008
gate 19 events=2301 jobs=448 seconds=13.542
gate 20 events=2733 jobs=532 seconds=6.891
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=60.095
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.341
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.614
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
wall_s=0.13
exit 0
```

```text
$ python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
Matched 2000 synthetic histories and 10 synthetic report groups. {'items': 19960, 'events': 221069, 'legs': 57567, 'diverted': 622, 'braking': 210, 'returned': 11314, 'sent': 5805, 'rejected': 2841, 'late': 3382}
Synthetic report identical
wall_s=4.364
exit 0
```

```text
$ python -B tools/reference_priority.py
Six service-class controls matched.
wall_s=0.441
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
wall_s=0.694
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.315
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
wall_s=0.541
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
wall_s=0.444
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.475
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.039
exit 0
```

```text
$ python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
Supply pilot 60 failed 0
[{'method': 'fixed', 'earlier': 0, 'equal': 20, 'later': 0, 'lastPlaceS': 115454, 'waitS': 41115, 'emptyS': 160018, 'negotiations': 0, 'medianUs': 0, 'maxUs': 0}, {'method': 'oneway', 'earlier': 14, 'equal': 0, 'later': 6, 'lastPlaceS': 113923, 'waitS': 33764, 'emptyS': 160287, 'negotiations': 4712, 'medianUs': 3239.5, 'maxUs': 70322}, {'method': 'twoway', 'earlier': 16, 'equal': 0, 'later': 4, 'lastPlaceS': 113344, 'waitS': 31711, 'emptyS': 158354, 'negotiations': 4712, 'medianUs': 3805.0, 'maxUs': 21086}]
wall_s=0.65
exit 0
```

```text
$ python -B tools/reference_stall.py
Matched 11 stress controls and 50 reduced opposed examples.
wall_s=2.529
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
wall_s=15.172
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=1.593
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 3.55
gate a02_fixed 2448 481 0 3.662
gate a03_oneway 2448 480 0 4.685
gate a02_twoway 2454 483 0 4.742
gate a03_twoway 2448 480 0 1.566
gate a02_oneway 2456 483 0 5.247
gate a01_fixed 2601 510 0 5.306
gate a01_twoway 2601 510 0 6.489
gate a01_oneway 2601 510 0 6.702
gate a04_fixed 2166 425 0 4.085
gate a04_oneway 2166 425 0 4.938
gate a04_twoway 2170 426 0 4.97
gate a06_fixed 2332 459 0 5.449
gate a05_fixed 2891 568 0 7.683
gate a06_oneway 2328 458 0 6.563
gate a06_twoway 2327 457 0 6.344
gate a05_oneway 2891 568 0 9.172
gate a05_twoway 2891 568 0 9.142
gate a07_fixed 2790 546 0 7.612
gate a07_oneway 2788 546 0 8.806
gate a09_fixed 2683 524 1 5.346
gate a07_twoway 2788 546 0 8.756
gate a08_fixed 2225 434 1 8.771
gate a08_oneway 2227 435 1 9.319
gate a08_twoway 2227 435 1 9.199
gate b03 2456 481 0 0.97
gate a10_fixed 2575 505 0 5.995
gate a10_oneway 2577 505 0 7.095
gate a09_oneway 2683 524 1 12.436
gate b02 2602 510 0 4.934
gate a10_twoway 2570 503 0 7.017
gate b01 2595 509 0 6.85
gate a09_twoway 2683 524 1 12.418
gate b04 2699 530 0 5.498
gate b05 2461 486 0 5.443
gate b07 2160 425 0 3.829
gate b06 2165 424 0 4.997
gate b10 2379 466 0 4.523
gate b08 2641 518 0 5.59
gate b12 2563 503 0 3.467
gate b11 2335 460 0 5.195
gate b09 2873 565 0 7.417
gate b14 2257 442 0 4.595
gate b16 2232 437 0 2.774
gate b15 2197 429 2 4.08
gate b13 2378 444 0 6.693
gate b17 2695 529 0 4.752
gate b18 2447 480 0 4.81
gate b20 1302 231 0 3.229
gate b19 2573 503 0 7.2
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=52.785
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=3.292
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
repeat a03_fixed 2448 480 0 3.548
repeat a02_fixed 2460 484 0 3.737
repeat a03_oneway 2448 480 0 4.597
repeat a02_twoway 2460 484 0 4.9
repeat a02_oneway 2460 484 0 5.09
repeat a03_twoway 2448 480 0 1.658
repeat a01_fixed 2601 510 0 5.374
repeat a01_twoway 2601 510 0 6.497
repeat a01_oneway 2601 510 0 6.597
repeat a04_fixed 2170 426 0 4.01
repeat a04_oneway 2162 424 0 4.806
repeat a04_twoway 2162 424 0 4.798
repeat a06_fixed 2343 459 1 5.877
repeat a05_fixed 2891 568 0 7.726
repeat a06_oneway 2332 458 0 6.688
repeat a05_oneway 2891 568 0 9.145
repeat a05_twoway 2891 568 0 9.144
repeat a06_twoway 2344 459 1 6.836
repeat a07_fixed 2786 546 0 7.428
repeat a08_fixed 2227 435 1 4.962
repeat a07_oneway 2786 546 0 8.844
repeat a08_oneway 2230 436 1 5.791
repeat a08_twoway 2226 436 1 5.789
repeat a07_twoway 2786 546 0 8.76
repeat a10_fixed 2588 507 1 6.128
repeat b03 2465 483 0 0.318
repeat a10_oneway 2584 507 0 7.181
repeat b02 2602 510 0 4.796
repeat a10_twoway 2584 507 0 7.179
repeat b01 2597 509 0 7.077
repeat b04 2698 530 0 5.497
repeat b07 2166 425 0 3.849
repeat b09 2881 567 0 0.381
repeat b06 2169 425 0 4.984
repeat b05 2461 486 0 5.548
repeat b08 2638 517 0 4.408
repeat a09_fixed 2685 524 1 17.351
repeat a09_oneway 2683 524 1 18.488
repeat b12 2571 505 0 2.578
repeat a09_twoway 2683 524 1 18.368
repeat b14 2261 443 0 3.725
repeat b11 2330 458 0 5.31
repeat b16 2241 437 0 2.529
repeat b10 2375 465 0 6.09
repeat b20 1330 236 0 2.708
repeat b13 2334 433 0 6.951
repeat b17 2697 529 0 4.777
repeat b18 2458 482 0 4.662
repeat b19 2574 504 0 7.32
repeat b15 2192 428 1 12.552
Rebuilt all 50 S10 controls, qualified True failed []
wall_s=55.186
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
S10 v45 cfcff680e49e8b682 reports=identical qualified=True failed=[]
wall_s=3.343
exit 0
```

```text
$ python -B tools/reference_pallet.py
pilot E1/E2 uniform, enumeration, sampling and capacity controls matched.
wall_s=0.287
exit 0
```

```text
$ python -B tools/reference_repair.py
pilot repair motion and stability examples matched.
wall_s=1.945
exit 0
```

```text
$ python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
pilot 10 files, E1/E2 50 orders each with four rates, E4 {'scenarios': 297, 'missing': 3, 'independent': 100, 'singleRemovals': 2357, 'independentRemovals': 100, 'disagreements': 73, 'kinds': {'4': 50, '5': 50, '6': 50, '1': 49, '2': 49, '3': 49}, 'restoreFailures': {'0': 59, '1': 232, '2': 6}, 'rebuild': {'automatic': 73, 'moves': 4607, 'seconds': 69670.79058783219, 'added': 2, 'minMargin': 5}, 'restore': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}, 'local': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}}
wall_s=24.386
exit 0
```

```text
$ python -B tools/reference_jitter.py
Physical feed prefix, timed pickup and drop and common-carton controls matched.
wall_s=0.421
exit 0
```

```text
$ python -B tools/reference_flow_experiments.py
pilot E3 settings, E5 levels, E8 windows and synthetic controls matched.
wall_s=0.293
exit 0
```

```text
$ python -B tools/flow_pilot_report.py --compare out/autopilot/v47-controls
pilot S14 {'ok': 1080, 'reproduced': 1080, 'events': 3353528, 'jobs': 507439, 'delays': 930354}
pilot S15 {'ok': 280, 'reproduced': 94, 'events': 669455, 'jobs': 131298, 'delays': 0}
pilot S16 {'ok': 220, 'reproduced': 80, 'events': 526281, 'jobs': 103242, 'delays': 0}
pilot checked 360 E3 triplets, 280 E5 observations and 210 E8 slots
wall_s=60.628
exit 0
```
