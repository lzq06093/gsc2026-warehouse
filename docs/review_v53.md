# Expanded progress search | v53

This first supplementary study repeats the [v44 procedure](history/review_v44.md) with new seeds. There is no new evaluation stage. The [historical correction](../results/p4_stall.md) and [limitations of the argument](progress_argument.md) still apply. The seven base counts increase tenfold. The stall thresholds, operating modes, gate outcomes and intervention limits are unchanged. The original generator takes an optional explicit seed. The two newly observed failures and their corrections are recorded below.

## Frozen scope before the first batch

| Family | Input | Base count | Seed offset | MATLAB controls |
|---|---|---:|---:|---:|
| mixed | Mixed services and disruptions | 100000 | 253000000 | 600 |
| tight | Simultaneous arrivals at the storage limit | 30000 | 253200000 | 300 |
| blocked | Closure during a failure at a constrained cell | 30000 | 253400000 | 300 |
| recall | Simultaneous majority or full return | 20000 | 253600000 | 300 |
| low | Fleet near the battery reserve | 10000 | 253800000 | 245 |
| opposed | Reciprocal lanes plus opposing destination requests | 10000 | 254000000 | 250 |
| large | Five consecutive orders, tuning pilot only | 2000 | 254200000 | 5 |

Add the one-based case index to its offset. The first 200 of each family are the timing sample, already included in 202000. Take the twenty highest scores per family, resolving ties by increasing index. Each head receives exactly 200 proposals. Use the original seed plus 4000000 plus the step number. The order cycles through a stop, a recall and a changed arrival. Continue from the most recent strictly higher score. Identical proposals count as attempts. Distinctness includes case identity, as in v44. The 28000 proposals do not add independent warehouse samples.

For the MATLAB panel, take the highest 200 distinct inputs across all receipts by decreasing quiet time, alphabetical family, increasing index, increasing step. For each additional stratum shuffle with offset plus 150000 and take the first available indices after skipping selected base inputs. The 2200 histories include both physical and administrative events. MATLAB recomputes all seven draws before starting a partition. The independent report checks the global ranking, membership and monotonic parent choices.

Use 3600 seconds as the threshold for both the active quiet gap and uninterrupted motion without task progress. Keep the unfinished and horizon checks. Observe home connectivity, destination reservations, pending head clearance, exclusive recall and request handling. A temporary lack of immediate head space is counted even if the head later moves. A stall or a different violated premise requires investigation before any favorable report. Reduce a stall by the v44 deletion protocol and record the proposed remedy before editing any rule. Repeat the complete affected family and preserve the initial records.

## Reproduction on a private local copy

Use the original authenticated pilot manifest from v46, SHA-256 `0db69266a5478cefa91c632895a8700d3cbc92e8f69671f8ae22e1560f2a99f9`, in out/autopilot/v46-input/pilot_tuning.json. Its 50 anonymized ranks are checked before any large trial. The large group is a pilot. No source dataset, gate orders or reserved evaluation group are needed for this new search. Historical report comparisons have their own prerequisites.

```text
python -B tools/stress_batch.py sample --workers 12
python -B tools/stress_batch.py base --workers 12
python -B tools/stress_batch.py walk --workers 12
python -B tools/stress_batch.py panel --workers 12
```

The sample, remaining base and directed commands can resume. Completed groups of 200 base cases or 20 steps are checksummed and never replaced. Only the parent installs a result under out/autopilot/v53-repeat. Incomplete temporary files are outside the inventory. The final selection has a fresh name and is written once. For each of two isolated MATLAB copies stage only the verified pilot manifest at out/pilot_tuning.json. Add the tools and src folders. Call `compare_stress(input,1:2:2200)` or `compare_stress(input,2:2:2200)`, where input is the absolute path to selected.jsonl. Merge by number, rejecting gaps, errors or duplicates. Save as observed.jsonl beside that file. After S1, create both result files once with `python -B tools/stress_report.py --write`. The report checks the complete base and walk ancestry and replays the 2200 selected observations without calling a dispatcher.

The original 1040 external v33 controls use the two complete input files and compare_islands. Then run the source archive and S1 procedure from the [local guide](walkthrough.md). Reuse only the previous completed gates and pilots for the historical comparisons.

### Segmented directed execution

The command above uses direct Cartesian enumeration. A worker can instead use `python -B tools/stress_batch.py walk --workers 12 --integer-walk`. The option is off by default. It applies only inside a new process pool for the directed walk. The client authenticates and replays prior blocks as before. It recomputes each missing trial from its original parent. No block count, ranking, sampling, rule, deadline in model time or outcome changes.

For integral corners and sides, a positive overlap exceeds the submillimetre tolerance exactly when it is at least one millimetre. Intersect the two sets of indices with positive width. Identify the highest top among those indices. Two integral tops are within tolerance only at equality. On the common top, sum the products of the two widths and compare with the ceiling of the exact fractional minimum times the area. This is equivalent to the original ratio test. Height, mass, rotation and sorted ties retain the original order. Empty contact gives the floor. Outside this integer domain use the original function. An example with two contacting bodies of heights 200 and 199 and a width of 1000 has 799, 800 or 801 units of width at the higher level. The lower level contributes nothing. At 80 percent the first fails and the latter two qualify. If both are at 200, they contribute together.

Each worker keeps up to 2048 exact candidate tables with an immutable copy of the ordered geometry, dimensions, rotations and both masses. The caller receives a new list. Temporary insertion of an old position does not change a cached table. The recovery planner also keeps up to 16384 direct support results indexed by the complete ordered prefix, inherited polygons and candidate. Support is still computed by the same rational routine. Both caches are process-local. The original selector, trial evaluator, movement checks and reporting code are unchanged. Every worker compares the first and then every 127th further table miss byte for byte with the direct enumeration and raises an error on any difference. The independent panel replay always uses the ordinary implementation.

For repeated recalls, up to 128 unchanged proposed return sequences may be reused across trials in one worker. The lookup uses the complete serialized planner state and blocked set as bytes, with no hash truncation, persistence or deserialization. A miss executes the original search and verifies that it changed only the two documented flags, near and fill. A hit restores both flags and gives the caller its own copy of the proposal. All physical attempts, individual motion checks, state changes and inventory audits are executed on every trial. The test with two requested cartons checks all six calls to the motion planner, nine inventory audits, all 2721 physical samples with their input, margin and adaptive step values, action details and final state with and without reuse.

When the same joint coordinates, held dimensions, ordered obstacles and check mode recur, a worker can reuse four exact distances. A new pose or changed obstacle gets a different full byte key. The cache resets at 65536 entries. Every collision decision, including all threshold comparisons, minimum and near-limit updates and the next adaptive step, runs as before. The first hit and every 1021st subsequent hit also repeat the original distance calculation and compare the values bit for bit. No paths, outcomes or histories are reused.

## Checks by hand

- The last mixed case has seed 253000000 + 100000 = 253100000. Its family does not overlap the tight family starting at 253200001. Large case 2000 has remainder nine after subtracting one and dividing by ten. Its first rank is 5 times 9 plus 1. The five ranks are 46 through 50.
- Opposed case 3 gives 1509 minus 1449 = 60 seconds. Changing the recall at step 2 gives 1578 minus 1525 = 53. Although uninterrupted driving increases from 27 to 38 seconds, the score falls. The change cannot become the parent. The 24-second full-feed wait in this example is a temporary failure of immediate access.
- For candidate scores 10, 10, 8, 12, 11, 12, 13 starting at step zero, steps three and six are the only improvements. A tie never replaces the parent. For the four gaps 0, 1, 3, 9 the nearest-rank median is the second value and the 95th percentile is the last.

## Findings recorded before changing the operating rules

The first run used source `19e8f2d8d16ef1485cb9bf0383bede20cb4b75e7`. Two follow-ups changed only a unit check and the inactive CI command inventory. The initial exercise stopped at the first failing block, after 12200 cases including all 2000 large pilot cases. The retained checkout of `95a704d157992d2508c2a0203785d478b3898dfc` completed the other 189800 synthetic controls with exactly the same operating model. No new gate assessment was launched. The pre-change census SHA-256 is `a4a087f77b9b4b2bcbe4d03e43ae34a89ba12c1f5584f72c4222463639fcc6e3`. It covers each encoded receipt plus LF in the seven families' declared order. All ten original and reduced histories are retained in the [new fixture](../tests/fixtures/stress_reduced.json).

| Mixed case | Observation before correction | Deletion attempts | Last single removals | Required terminal observation |
|---|---|---:|---:|---|
| 9070 | A1 failed with an active placement and an existing prefix | 22 | 10 | Keep the first physical carton, complete the return at 817 |
| 16246 | The first placement on the large lane was cancelled | 21 | 13 | Sort the requested carton at 257 |
| 22777 | An active placement was cancelled with E1 enabled | 37 | 13 | Sort at 235 |
| 24559 | E1's unfinished route lost its last approach | 21 | 14 | Return to the dock at 144, with two measured steps |
| 99652 | A1 never recovered and another lane inherited the stale work | 31 | 14 | Assign the return at 745 and complete it at 781 |

Each of the four placement cases reached 86400 with the next event at 87600. The carton had already gone to a problem pallet. The open pallet continued to wait for it. Reopen processing of a still-pending request for the exact staged member when its Place action is cancelled. Keep completed placements, ordinary service and all other operations intact. See the [causal argument](progress_argument.md#interruption-at-an-outbound-arm).

Case 24559 was a separate problem. At 133 the carrier's future schedule changed. At 134 it had a new return booking for 162. Its retained position reached the dock at 140, just as the closure was lifted. The old Python solver indexed an empty route. In MATLAB the 131 retries at seconds 140 through 270 included the forced reset. This observation is a prefix, without a claim that MATLAB ran it through the horizon. A proper final approach must clear the neighbor and anchor throughout both moves. The alternative is to retry. This [service convention](progress_argument.md#a-disrupted-visit-to-the-carriers-destination) needs review. It preserves all traffic and event checks and adds a four-second operation at an intermediate visit. The first four cases and the fifth are separate observations.

The 64 terminal neighbors each failed to reproduce the associated issue on the original solver. These are deletion-minimal inputs under the listed operations. No global claim of minimality is made. All original and reduced cases passed the repaired MATLAB and Python checks on 821 events and 120 transport jobs. An independent audit checks the original cancellation time, feed, physical prefix, absence from subsequent decks, completion and terminal-approach occupancy. The closed four-second window [140,144] includes five sampled positions.

### Additional synthetic controls

Use `python -B tools/stress_witness.py --write out/autopilot/v53-timing.jsonl` once. In MATLAB run `addpath('tools')` and `folder=compare_witness('out/autopilot/v53-timing.jsonl')`. Retain the indexed file from folder under out/autopilot/v53-witness.jsonl. These stress controls are outside the main census. The 1000 inputs use four reduced templates, each 250 times, varying request time inside Place, failure time strictly after the request but before completion, and its duration. Use seed 268530000 plus trial number and the same shuffled list to disambiguate any duplicate input tuple. Never select a duration by feasibility after execution. Keep permanent loss and 601-second cases away from the protected heavy arm. A second set of 1000 reservation examples alternates terminals with serially generated holds and closed neighbors. Its seed is 268532000 plus trial number. The [decisions](decisions.md) record the discovery and both fixes before implementation.

The old blocks remain at out/autopilot/v53-search/base and out/autopilot/v53-failures/pre-fix. The two inventories are disjoint. For reproduction on an earlier checkout, the original commands stop at the first failing group. To observe the remaining pre-change members, use the same stress_batch.task on every absent base block with its original name, index and key. Preserve all bad records using stress_batch.seal and do not count an attempted group twice. Keep all code and block hashes. The original large cases were completed before this diagnostic continuation. The local continuation log is in out/autopilot/v53-failures/census-b.log. Use the new commands above on the corrected source for an independent complete rerun.

S9, S10 and S14 through S18 have new computation identities because of the shared routing and failure handlers. The previous reports refer to their original manifests. Nothing in these changes modifies S2 through S8, S11 to S13, the nine-file framework, frozen parameters, the floor, original results or earlier fixtures. No new evaluation or new release of any historical gate is implied.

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

Source commit `1ee3d96e097d6b8f8c5a5622b0c9d41e987d4d8f`. Resolve the final evidence commit with `git log -1 --format=%H p4-stall-expanded -- docs/review_v53.md`. The full final hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. All 624 S1 tests passed in 972.906608 s. The full S1 run took 1025.056 s. Computation `caa2bb04c90027501`. The local development check passed. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left S1 at ERROR with s1_complete false. MATLAB exited 1 and the launcher exited 0. Formal verification was not run. The 66 command exit codes were all zero. The Python suite passed 395 checks in 797.609 s wall time.

Code `dist/p1_code_v53.zip` SHA-256 `d8394ca926ad33915bcd70d9964fe80493c9a6c7debc48d0129af513a036a022`. Result `dist/T2_v53_S1_local_results.zip` SHA-256 `57bdf9ad6b914a0c78a7720071efc4c3df2f4a06981954919403815da7d36b43`.

### First observations and scope

All seven 200-case samples counted towards the 202000 base cases. Before any repair the first sample took 159.542 s. Its extrapolated remainder was 2402.376 s. The initial batch stopped at the first failed block. A source-only copy containing just Python initially lacked config.m. The complete 819-entry copy matched the Git objects of `95a704d157992d2508c2a0203785d478b3898dfc`. It finished the remaining synthetic records in 1095.089 s. These are the same predeclared inputs. The separate two-case MATLAB preflight checked one pilot and one synthetic job within a header-only roster. They do not add two more observations to the main result.

The four horizon controls and the separate terminal-passage failure were reproduced in both implementations. The earlier MATLAB logs for 24559 were deliberately inspected only through second 270. The Python trace stopped at the empty route. No terminal time is claimed for those old traces. The original receipts, first failing block, census and deletion logs remain under out/autopilot/v53-search and v53-failures. Each reduced case is minimal under the admissible deletion operations. The fixed entrance and operating constraints were not relaxed.

The corrections in `fe1ffbf7e400d1119b6301abcd4f4e2a1d09dc25` passed 41 focused MATLAB tests. Across the five original and five reduced cases a second implementation checked 821 events and 120 jobs. The two v33 replays, each covering all 1040 cases, recovered all 391753 events and 68647 jobs, with 43 last-resort recoveries, no audit issues and no traffic issues. Host elapsed seconds differed for every case. Every other key in each case receipt matched. The correction advanced only the declared dependency identities for S1, S9, S10 and S14 through S18. Commit `b99c0fab236edcf90d95258146e5f49179537e5f` updated the historical source checks and inactive workflow registration. The later optional worker changed only the directed-search tool, its tests and its documentation. Neither follow-up altered the MATLAB dispatchers.

### Targeted controls outside the search

The first draft of the independently generated timing controls had 965 distinct tuples. The first boundary test detected that the 601-second special case was assigned to an arm for which that duration was excluded. The subsequent schedule used a fixed deterministic permutation and rotated the boundary samples across all eligible templates. There are 1000 distinct combinations of reduced model, request time, failure time and duration. They yielded 837 problem-pallet sorts and 163 returns by vehicle. The 599 and 600 second cases were sorted by arm. All 33 observations at 601 and all 33 permanent failures went through the ordinary return route. All 84497 events, 12625 jobs and 1000 return receipts agreed. The MATLAB comparison took 1358.555 s within a 1374.601 s session. The private input has SHA-256 `9e82e32801126d561e4b7ff921f8883f86d7dbaa2c22f974bbe419d3b1645603`.

The 1000 local E1 reservation problems test only a resumed leg. A separate graph search included a bit for whether the vehicle had actually left the anchor and reconstructed all occupied intervals. It recovered 20 immediate approaches, 772 delayed approaches and 208 cases with no safe reservation. An unavailable path returns to the retry policy. This local calculation does not imply that every future lane configuration will eventually clear.

### Negative checks and records for review

The first 57 isolated Python variants left three undetected. The new controls now include the final permitted step, a repeated top input which promotes the first control draw, and a local destination to isolate the initial output guard. Two early unit checks used automatically cleaned default temporary folders. The revised checks require the project's output directory. All 57 variants were then distinguished. Seven malformed rosters or snapshots were rejected before the full panel. Another 27 MATLAB roster and snapshot changes were detected. A first private runner failed before testing because nested strings decoded as nested cells. Its second run used a fixed 27 by 4 table with the same checks.

The additional repair tests distinguished all 26 Python and 20 MATLAB changes. One early change specification matched two lines. It was narrowed to the assignment. The MATLAB runner initially assumed that a reduced case with no edits had an edit structure. It now follows the original conditional context entry. No change was made to an operating decision, control value or acceptance threshold in response to a runner error. The first two local packaging checks that caught a missing command in the dormant template passed on repeat, along with the other 32 checks.

After the shared correction one of 128 checks refused a mismatched S14 computation. The archived comparisons for S14 to S16 now use the original v47 source. The 344 members per stage matched the retained code ZIP and historical Git tree. Nine altered manifest digests, aggregate digests or member counts failed. All 129 checks including the new guard passed. The three worker and three join templates request history. The templates remain inactive. Historical estimates, checkpoints, reports, setup choices and deployment status are unchanged. Formal cross-platform execution, real equipment tests and the final evaluation were not run.

### Timing controls for directed changes

The base repeat used the original worker code at `b99c0fab236edcf90d95258146e5f49179537e5f`. The directed command started at 19:34 JST. It wrote 138 groups within the first 15 minutes. Two additional pilot groups remained busy. A separate 150-second stack observation showed a physical reassembly search at model time 2350. The duration of that host observation is unrelated to the 3600-second stall criterion. No model event was forced and no stalled trial was discarded.

At 20:36 JST the optional integer worker was added in `19daee24306f2ff71acf3ecd1018a44e01dda32d`. No MATLAB file or stage identifier changed in that commit. On 1041 tables including 1000 randomized stacks, ordered serialization matched for 286180 rows, including 34201 elevated choices and 138644 quarter-turn choices. The direct and indexed enumeration took a cumulative 7.953 and 0.4925 s in that synthetic timing check. These host observations depend on load. Both the initial overlap and support checks and the final full option independently replayed the first 2760 completed proposals against the direct output. Their identical serialized records represent 997784 events and 176288 jobs. No diagnostic replay was counted as an additional search trial.

The first comparison instrument counted all gap evaluations and found 5458 across two executions where it expected 5462. Four hypothetical grasp queries occurred only during the first proposal search. The corrected check requires 2731 and 2727 queries, respectively. All 2721 actual motion samples were separately present and identical on each run, including the 2511 joint and 210 straight samples. The synthetic and negative tests check uncached and cached results independently. An initial private mutation harness used a separate globals dictionary that prevented one intentional test substitution. Rebinding the changed initializer to the original module isolated its real effect. The complete set of 40 changes was detected by the relevant tests. All 24 focused checks passed. The base, sample and final panel commands each refused the walk-only option.

Three additional pilot observations cover case 226 at steps 14 and 15, and case 1456 at step 10. The former pair have the same motion search inputs at 2449 despite differing warehouse histories. The latter required a return search at 2350. The ordinary proposal search with only candidate memoization, the integer implementation and the direct directed record agreed on the step-10 digest. In the 226 pair the byte comparison included both 343323-byte full observations, with distinct digests, and another fresh run of step 15. A hit restores a proposal only. No physical attempt, inventory audit or collision decision is omitted. These controls expose the limitations of elapsed-time extrapolation from the initial base sample.

At 20:43 JST the original coordinator was stopped after checking its PID, start time, launcher, shell invocation and worker identities. The client had installed 140 immutable groups for 2800 proposals. The entire inventory remained byte-identical. The controlled interruption returned exit -1. The first 2800 receipts were revalidated, including all 35 strict parent changes. At 20:50:59 JST the directed command resumed on 10 workers using `--integer-walk`. The 25200 remaining proposals completed at 21:36:50 JST. The separate standard replay used 10 workers without that option. No concurrent second process pool ran. The 20-step pilot groups 226 and 1456 each matched twice more, with one extra match for 636 and 696. Three additional large controls separately matched in MATLAB and the independent replay, without replacing any of the 2200 panel cases. No new operating rule was introduced during this timing work.

### Independent geometry and input ancestry

The unchanged MATLAB `rap.candidates` function reproduced all 286180 candidates on 1041 synthetic tables, first with the original row order, then with the row order reversed. Each ordered output agreed with both Python enumerators. The input includes integer contacts at and below the support threshold and equal top faces.

For an additional audit, a separate script ranked the original head candidates by gap and index. MATLAB independently generated all 256-element permutations needed for the 28000 change receipts and retained their first four entries. The change seed is the base seed plus 4000000 plus the step. Neighboring base indices can reuse a seed at different steps. There were 9578 distinct seeds, 450 of them used for twenty scheduled proposals each. Treat these as dependent, adaptive stress attempts. They cannot establish a population stall probability.

The first extra reconstruction flagged recall case 1, step 2. The MATLAB prefix was 218, 234, 55, 252. The original generator correctly kept cartons 7, 2 and 3 at second 2, followed by 4 at second 18. The private checker had omitted sorting after rescheduling an existing request. One stable sort now follows either operation in that checker. No generator or receipt changed. The corrected check matched the first 8340 available inputs, then every proposal in the completed search, including 57 strict improvements, 17556 ties and 222 unchanged parents. 2772 proposed inputs had been observed earlier under the same case identity. All their complete receipts agreed after excluding the step number.

### Offline rehearsal and first acceptance attempt

The primary local S1 run used source `19daee24306f2ff71acf3ecd1018a44e01dda32d`. The first 59 acceptance commands returned zero. Command 60, `python -B tools/rehearse_ci.py --compare`, stopped with Historical solver files changed. The five counts for S9, the first and repeated S10, S17 and S18 still matched. The v52 rehearsal had no entries for the three newly pinned v47 pilot solvers. Keep the older receipt and its failed comparison in out/autopilot/v53-commands. No requirement was waived.

The expanded reports alone were committed at `1ee3d96e097d6b8f8c5a5622b0c9d41e987d4d8f` to supply a clean tree. They are outside the code ZIP. All 822 code members and the complete ZIP match the original source. The new offline rehearsal used that clean commit. It ran all 50 steps, including the Python tests, fixture comparisons and a second copy of S1. The fresh S1 took 989.013 s. Its 624 passing test names and statistics-probe failure match the first run. The private rehearsal receipt is out/ci-r/20261229-230918-849835-JST/receipt.json. The new source inventory covers all eight snapshots. Every one of the five archived outcomes agrees with the previous rehearsal. This did not run any historical stage. The complete acceptance list was repeated on the report commit, including the new rehearsal and comparison of both expanded report files. The full successful command output follows.

### Coverage after the fixes

The [expanded report](../results/p4_stall_extended.md) and [distributions](../results/p4_stall_extended.json) cover 202000 bases and 28000 directed attempts. There were 227228 distinct inputs when retaining the case identifiers. In the large pilot, timing and perturbations change but the same 50 tuning orders recur. The first 1400 base checks took 146.444 s. The full remainder ran in 2397.021 s including block readback. The original and repaired censuses used the same case IDs. Exactly 201995 previously complete receipts agreed byte for byte, including the four history digests. All five newly repaired originals agreed with their new minimal-case fixture controls. The base run represented 21679522 events. The directed attempts represented 10859684 events and 57 accepted improvements.

The longest active gap was 96 s from 1672 to 1768 in tight 11, step 77. The longest continuous motion without progress was 75 s. Across 1340 directed attempts where head access was temporarily denied, 2177 episodes cleared, with a longest duration of 54 s. This remains a counterexample to unconditional immediate access. No further stall was observed under the repaired rule in the checked population. No universal conclusion about progress follows.

The MATLAB comparison used 200 distinct highest-gap cases and 2000 additional stratified bases. Both 1100-case partitions matched. Independent replay verified 212816 events, 35754 jobs, 2048 requests, 360 physical calls and 56 reciprocal reassignments. Full partition wall times were 1929.317 and 2051.92 s. The input proof hashes, observations, local block summaries, timing and driver diagnostics are below. Gaps, travel and displacement refer to simulated time. Elapsed values are host observations. Each process pool was limited to twelve workers. The MATLAB processes were limited to two sessions.

### Historical controls

For the twenty previously recorded v35 schedules, a separate local replay reconstructed precisely the sixty gate ranks required by the archived requests. It checked the S6 archive digest against the historical result and decoded only the sixty keys required for the regression. The numeric projection preserved product equality, positions in the original shuffle, high-risk counts and sequence sums. Both partitions verified all sixty risk controls before replay. This did not start S9. With the options disabled, all 80 history digests matched again across 52527 events and 10290 jobs. Pairing these with the saved heavy-enabled v45 checks reproduced the 160-digest certificate. The heavy-enabled half was read from existing evidence. The original and repeated S10 histories were checked separately, with no alteration to the unsuccessful original verdict or the later tests on the same observed ranks.

### Changed files (66)

```text
README.md
ci/benchmarks.json
ci/experiments.yml
ci/python-checks.yml
docs/ci_plan.md
docs/decisions.md
docs/express_cart.md
docs/faults.md
docs/genai/log.md
docs/index.md
docs/progress_argument.md
docs/review_v53.md
results/p4_stall_extended.json
results/p4_stall_extended.md
src/+rap/cartRoute.m
src/+rap/codeVersion.m
src/+rap/faultEvent.m
src/+rap/probeS1.m
stage_versions.json
tests/fixtures/stress.json
tests/fixtures/stress_reduced.json
tests/stallTest.m
tests/stressTest.m
tools/ci_inputs.py
tools/ci_workflows.py
tools/compare_stress.m
tools/compare_witness.m
tools/express_route.py
tools/package_t1.py
tools/reference_islands.py
tools/reference_stress.py
tools/run_local.py
tools/stall_cases.py
tools/stress_batch.py
tools/stress_cases.py
tools/stress_report.py
tools/stress_witness.py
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
tools/verify_stress.py
tools/verify_supply.py
tools/verify_t1.py
tools/verify_traffic.py
tools/verify_two_arms.py
tools/verify_warehouse.py
```

### Local output

```text
v53-stresspre1 2026-12-29T18:01:26.681909+09:00 2026-12-29T18:01:57.943640+09:00 31.262 0
v53-prefinal1 2026-12-29T18:04:56.016977+09:00 2026-12-29T18:05:30.457329+09:00 34.44 0
v53-roster1 2026-12-29T18:07:10.520672+09:00 2026-12-29T18:09:46.121581+09:00 155.601 0
v53-guards1 2026-12-29T18:22:25.674835+09:00 2026-12-29T18:22:33.399930+09:00 7.725 1
v53-guardsB1 2026-12-29T18:22:47.063504+09:00 2026-12-29T18:23:04.615979+09:00 17.552 0
v53-initialStall1 2026-12-29T18:30:28.667464+09:00 2026-12-29T18:30:39.896621+09:00 11.229 0
v53-badPrior1 2026-12-29T18:36:01.116915+09:00 2026-12-29T18:36:24.744359+09:00 23.627 0
v53-lastPrior1 2026-12-29T18:38:54.846481+09:00 2026-12-29T18:39:07.995785+09:00 13.149 0
v53-repaired1 2026-12-29T18:40:35.405065+09:00 2026-12-29T18:41:03.948590+09:00 28.544 0
v53-fixTests1 2026-12-29T18:46:24.554950+09:00 2026-12-29T18:48:57.540491+09:00 152.986 0
v53-handlerGuards1 2026-12-29T19:04:13.988997+09:00 2026-12-29T19:04:23.105790+09:00 9.117 1
v53-handlerB1 2026-12-29T19:04:37.129717+09:00 2026-12-29T19:04:50.107622+09:00 12.978 0
v53-followControls1 2026-12-29T19:04:56.386426+09:00 2026-12-29T19:27:50.987270+09:00 1374.601 0
Case 2 t=155 loc=F1-2 processed=0 returning=0 arm=Place lane=1 placed=1 remaining=O02-001 status=Released
Case 2 t=161 loc=F1-2 processed=1 returning=0 arm=Place lane=1 placed=1 remaining=O02-001 status=Released
Case 2 t=167 loc=F1-2 processed=1 returning=0 arm=Idle lane=1 placed=1 remaining=O02-001 status=Released
Case 2 t=767 loc=F1-2 processed=1 returning=0 arm=Scan lane=1 placed=1 remaining=O02-001 status=Released
Case 2 t=769 loc=F1-2 processed=1 returning=0 arm=Sort lane=1 placed=1 remaining=O02-001 status=Released
Case 2 t=787 loc=Q1-P01 processed=1 returning=0 arm=Idle lane=1 placed=1 remaining=O02-001 status=Released
Case 2 t=1800 loc=Q1-P01 processed=1 returning=0 arm=Idle lane=1 placed=1 remaining=O02-001 status=Released
Case 2 t=86400 loc=Q1-P01 processed=1 returning=0 arm=Idle lane=1 placed=1 remaining=O02-001 status=Released
CONTROL 9070 variant 1 phase 0
OBSERVED 9070 1 rap:WarehouseStalled Event horizon exceeded at 87600.
CONTROL 9070 variant 2 phase 0
OBSERVED 9070 2 rap:WarehouseStalled Event horizon exceeded at 87600.
CONTROL 16246 variant 1 phase 0
OBSERVED 16246 1 rap:WarehouseStalled Event horizon exceeded at 87600.
CONTROL 16246 variant 2 phase 0
OBSERVED 16246 2 rap:WarehouseStalled Event horizon exceeded at 87600.
CONTROL 22777 variant 1 phase 0
OBSERVED 22777 1 rap:WarehouseStalled Event horizon exceeded at 87600.
CONTROL 22777 variant 2 phase 0
OBSERVED 22777 2 rap:WarehouseStalled Event horizon exceeded at 87600.
CONTROL 24559 variant 1 phase 0
Observed prefix through 270. Arrival pending CartBack
CONTROL 24559 variant 2 phase 0
Observed prefix through 270. Arrival pending CartBack
CONTROL 99652 variant 1 phase 0
OBSERVED 99652 1 rap:WarehouseStalled Event horizon exceeded at 87600.
CONTROL 99652 variant 2 phase 0
OBSERVED 99652 2 rap:WarehouseStalled Event horizon exceeded at 87600.
CONTROL 9070 original clock=1800 gap=0 moves=7
CONTROL 9070 reduced clock=1800 gap=0 moves=7
CONTROL 16246 original clock=1929 gap=7 moves=16
CONTROL 16246 reduced clock=1935 gap=7 moves=16
CONTROL 22777 original clock=1958 gap=6 moves=10
CONTROL 22777 reduced clock=1930 gap=8 moves=10
CONTROL 24559 original clock=1800 gap=11 moves=7
CONTROL 24559 reduced clock=1800 gap=15 moves=7
CONTROL 99652 original clock=1940 gap=0 moves=21
CONTROL 99652 reduced clock=1940 gap=0 moves=19
Rejection missing = test:StressSize
Rejection identity = test:StressSeed
Rejection wrongRanks = test:StressPilot
Rejection visible = test:StressPilot
Rejection rank = test:StressRank
Rejection draw = test:StressDraw
Rejection duration = test:Stress
9070 original {'exchanges': 0, 'events': 56, 'jobs': 7, 'side': 1, 'reciprocal': 0, 'ticks': 50, 'calls': 0, 'requests': 1}
9070 reduced {'exchanges': 0, 'events': 56, 'jobs': 7, 'side': 0, 'reciprocal': 0, 'ticks': 52, 'calls': 0, 'requests': 1}
16246 original {'exchanges': 0, 'events': 104, 'jobs': 16, 'side': 1, 'reciprocal': 0, 'ticks': 86, 'calls': 0, 'requests': 1}
16246 reduced {'exchanges': 0, 'events': 101, 'jobs': 16, 'side': 0, 'reciprocal': 0, 'ticks': 92, 'calls': 0, 'requests': 1}
22777 original {'exchanges': 0, 'events': 86, 'jobs': 10, 'side': 1, 'reciprocal': 0, 'ticks': 78, 'calls': 0, 'requests': 1}
22777 reduced {'exchanges': 0, 'events': 78, 'jobs': 10, 'side': 0, 'reciprocal': 0, 'ticks': 76, 'calls': 0, 'requests': 1}
24559 original {'exchanges': 0, 'events': 60, 'jobs': 7, 'side': 1, 'reciprocal': 0, 'ticks': 56, 'calls': 0, 'requests': 1}
24559 reduced {'exchanges': 0, 'events': 57, 'jobs': 7, 'side': 0, 'reciprocal': 0, 'ticks': 53, 'calls': 0, 'requests': 1}
99652 original {'exchanges': 0, 'events': 118, 'jobs': 21, 'side': 1, 'reciprocal': 0, 'ticks': 109, 'calls': 0, 'requests': 1}
99652 reduced {'exchanges': 0, 'events': 105, 'jobs': 19, 'side': 0, 'reciprocal': 0, 'ticks': 98, 'calls': 0, 'requests': 1}
Total {'exchanges': 0, 'events': 821, 'jobs': 120, 'side': 5, 'reciprocal': 0, 'ticks': 750, 'calls': 0, 'requests': 10}
Legacy original run {"events":391753,"jobs":68647,"recoveriesLast":43,"matched":1040,"seconds":[668.4028385,717.4555484]}
Legacy repaired run {"events":391753,"jobs":68647,"recoveriesLast":43,"matched":1040,"seconds":[623.8836959,675.5463682]}
Targeted 1000 distinct interruption inputs 1000 {'retry': 208, 'Sort': 837, 'route': 792, 'Drop': 163} {'exchanges': 0, 'events': 84497, 'jobs': 12625, 'side': 0, 'reciprocal': 0, 'ticks': 78429, 'calls': 0, 'requests': 1000}
out/witness-20261229-190504-508-JST/observed.jsonl 51e840081e23e95bb1830931b1a5c0f0a65ece2b04a8ab0beeb719e3ca126520 8906570
Time-expanded graph {'no continuation': 208, 'wait then clear': 772, 'cleared at first tick': 20}
Distinct outage inputs 1000 families {9070: 250, 16246: 250, 22777: 250, 99652: 250}
Terminal operation by duration {('599', 'Sort'): 49, ('600', 'Sort'): 50, ('601', 'Drop'): 33, ('other', 'Drop'): 97, ('other', 'Sort'): 738, ('permanent', 'Drop'): 33}
First isolated set, three initially survived. All 57 were distinguished on repeat.
input budget test_design
input seed test_design
input draw test_design
input heads test_design
input sample test_design
input walk test_design
input prefix test_prefix_guard
input rank-lower test_design
input rank-upper test_design
input integer test_design
input ancestry-step test_interrupted_chain
input zero-step test_strict_parent
input max-step test_strict_parent
input order test_strict_parent
input fingerprint test_interrupted_chain
input pref-origin test_design
input strict test_strict_parent
input priority test_tie_order
input family test_tie_order
input step-tie test_roster
input distinct test_roster
input head-count test_roster
input strata test_roster
input unresolved test_receipts
input problem test_receipts
driver base-stop test_design
driver base-limit test_design
driver out-path test_blocks
driver checksum test_blocks
driver seed test_interrupted_chain
driver step test_interrupted_chain
driver fail test_receipts
driver last test_strict_parent
driver proposal test_strict_parent
driver update test_strict_parent
driver length test_interrupted_chain
audit size test_design
audit offset test_design
audit seals test_blocks
audit key test_blocks
audit zone test_blocks
audit trial test_receipts
audit status test_receipts
audit quiet test_receipts
audit drive test_receipts
audit time test_receipts
audit premises test_receipts
audit waits test_receipts
audit evidence test_receipts
audit dedup test_tie_order
audit best test_tie_order
audit panel-size test_roster
replay lineage test_trace
replay position test_trace
replay step test_trace
replay materialized test_trace
replay duration test_trace
RESULT {'input': 25, 'driver': 11, 'audit': 16, 'replay': 5} 57 survived []
DAMAGE extra original=test:StressSize variant=accepted caught=1
DAMAGE id original=test:StressSeed variant=accepted caught=1
DAMAGE seed original=test:StressSeed variant=accepted caught=1
DAMAGE base0 original=test:StressSeed variant=accepted caught=1
DAMAGE tail original=accepted variant=test:StressSeed caught=1
DAMAGE indexHalf original=test:StressSeed variant=accepted caught=1
DAMAGE negative original=test:StressSeed variant=accepted caught=1
DAMAGE last original=accepted variant=test:StressSeed caught=1
DAMAGE half original=test:StressSeed variant=accepted caught=1
DAMAGE group original=test:StressPilot variant=accepted caught=1
DAMAGE anonymous original=test:StressPilot variant=accepted caught=1
DAMAGE descending original=accepted variant=test:StressRank caught=1
DAMAGE priority original=test:StressRank variant=accepted caught=1
DAMAGE duplicate original=test:StressRank variant=accepted caught=1
DAMAGE quota original=test:StressDraw variant=accepted caught=1
DAMAGE baseOnly original=test:StressDraw variant=accepted caught=1
DAMAGE permutation original=test:StressDraw variant=accepted caught=1
DAMAGE controlSeed original=accepted variant=test:StressDraw caught=1
DAMAGE score original=test:StressClock variant=accepted caught=1
DAMAGE start original=test:StressClock variant=accepted caught=1
DAMAGE end original=test:StressClock variant=accepted caught=1
DAMAGE move original=test:StressClock variant=accepted caught=1
DAMAGE flags original=test:StressClock variant=accepted caught=1
DAMAGE robots original=test:StressClock variant=accepted caught=1
DAMAGE belts original=test:StressClock variant=accepted caught=1
DAMAGE all original=test:Stress variant=accepted caught=1
DAMAGE active original=test:Stress variant=accepted caught=1
Detected 27 of 27 guards
Additional code changes covering the two corrections
CAUGHT arm hold ['limit', 'limit', 'limit', 'limit']
CAUGHT arm other-activity ['limit', 'limit', 'limit', 'limit']
CAUGHT arm wrong-queue ['limit', 'limit', 'limit', 'limit']
CAUGHT arm closed-request ['limit', 'limit', 'limit', 'limit']
CAUGHT arm returning ['limit', 'limit', 'limit', 'limit']
CAUGHT cart skip limit
CAUGHT cart entry limit
CAUGHT cart phased IndexError list index out of range
CAUGHT cart timing ValueError Physical return leg
CAUGHT cart early ValueError Physical return leg
CAUGHT cart same ValueError Physical return leg
CAUGHT cart alternate ValueError Physical return leg
CAUGHT cart missing-cells anchor 2
CAUGHT cart blocked anchor 1
CAUGHT cart busy anchor 2
CAUGHT check request ['cancelled_place']
CAUGHT check stacked ['cancelled_place']
CAUGHT check pending ['cancelled_place']
CAUGHT check removed ['cancelled_place']
CAUGHT check place ['cancelled_place']
CAUGHT check clock ['cancelled_place']
CAUGHT check leg ['terminal_evidence']
CAUGHT check arrival ['terminal_evidence']
CAUGHT check collision ['terminal_evidence']
CAUGHT check same-bin ['perturbations']
CAUGHT check coverage ['perturbations']
TOTAL {'arm': 5, 'cart': 10, 'check': 11} 26 survivors []
ARM valid current=1 changed=0
ARM scan current=1 changed=0
ARM unrelated current=1 changed=0
ARM returning current=1 changed=0
ARM completed current=1 changed=0
ARM moved current=1 changed=0
ARM absent current=1 changed=0
ARM wrongTarget current=1 changed=0
CART loop current=1 changed=0
CART closure current=1 changed=0
CART last-sample current=1 changed=0
CART delay current=1 changed=0
CART short current=1 changed=0
CART goal current=1 changed=0
CART tie current=1 changed=0
CART swept current=1 changed=0
CART unavailable current=1 changed=0
CART entry current=1 changed=0
CART return current=1 changed=0
CART fresh current=1 changed=0
Archived decision evidence, without any new stage launch
S9 {'histories': 20, 'events': 52527, 'jobs': 10290}
S10 {'histories': 50, 'events': 123493, 'jobs': 24170, 'outages': 3, 'inFlight': 1, 'cartSteps': 160, 'terminal': 10}
S10-repeat {'histories': 50, 'events': 123601, 'jobs': 24186, 'outages': 3, 'inFlight': 1, 'cartSteps': 192, 'terminal': 12}
Earlier gate-three comparisons {'cases': 20, 'disabled': 80, 'heavy': 80, 'digest': '4c7f44d5c9693e3985a360e9ed9a62ffa90f084f88af6fbb3a1c5f5f4f30312f'}
Original blocks preserved 140 12cd1aa81c438cc093e038ab8c632ac8647801981e7c94937b133ae9ac62af38
First 2760 rows replayed with contact tables
{'blocked': 400, 'large': 360, 'low': 400, 'mixed': 400, 'opposed': 400, 'recall': 400, 'tight': 400} 997784 176288 1011.81 9a4579a349671b2ebccaf676c781f192262cdfa7364f2000573571029ca71b4e
Elapsed 1012.5376865

First 2760 rows with the final worker
13 distances {'stored': 379936, 'reused': 540086, 'checked': 529}
Exact {'blocked': 400, 'large': 360, 'low': 400, 'mixed': 400, 'opposed': 400, 'recall': 400, 'tight': 400} 997784 176288 737.844 9a4579a349671b2ebccaf676c781f192262cdfa7364f2000573571029ca71b4e
Elapsed 738.8663319

Timing controls, outside primary inventory
226 14 gap 60 seconds 110.344 entries 0 5 events 2237 jobs 398 digest a8209a02d72a5256f6e738b9013184e3472a862ac98f00b9e1e46b4629a4b67b file 295a9a999946f0807db9826b98ffadb0feb9fa23ec7e42f322019445e4a7cbe5
226 15 gap 60 seconds 43.652 entries 5 5 events 2237 jobs 398 digest 9a464bb8186e4caf8d88b472935f2f34b656c46f99c44f77b4c387134617b86b file 91018227ab46a779ee9b352a6bd9f6fda4b3f57efe0a25b0876b69adba938b2a
1456 10 gap 13 seconds 176.696 entries 5 9 events 2243 jobs 399 digest 4ec3cb23b12f722d14b850440a112fa10217d714c7a98a49e7ee9323bba3fb2e file 9bd3807b5f74c991d30102aaeb701a78bc0331050756b00610025a37ff1e5e67
Elapsed 331.4123991
Entire observation matched 226 14 elapsed 113.796 {'stored': 91152, 'reused': 5130, 'checked': 6} 343323
Entire observation matched 226 15 elapsed 22.11 {'stored': 115196, 'reused': 30478, 'checked': 30} 343323
Entire observation matched 226 15 elapsed 1.901 {'stored': 115196, 'reused': 79870, 'checked': 79} 343323
Elapsed 138.404252
v53-slowControls1 1 elapsed 1485.798 {'exchanges': 0, 'events': 2237, 'jobs': 398, 'side': 1, 'reciprocal': 0, 'ticks': 1689, 'calls': 1, 'requests': 2} 728956c80af74b6ba152ffc0eac067672e57c5131b8c812abc0b923408cba64c
sealed 226 14 434674b641a2d554e73766db081bbd9e8553a88e2de957f4b3f50093b29a8fc1
v53-slowControls1 2 elapsed 1485.798 {'exchanges': 0, 'events': 2237, 'jobs': 398, 'side': 1, 'reciprocal': 0, 'ticks': 1689, 'calls': 1, 'requests': 2} 656e2115deec9e6816efeb520bcb41a2846c895e26b8058fe2cff49507b79d16
sealed 226 15 ff149335fce30e3450a3f92e780a1ae28c36ce31cb66e4acdf749643a3056c0f
v53-slowControls2 3 elapsed 739.647 {'exchanges': 0, 'events': 2243, 'jobs': 399, 'side': 1, 'reciprocal': 0, 'ticks': 1594, 'calls': 1, 'requests': 2} da01dfda980fe9a1d4a1fd9cb131ab89cf1f869447f5836ec35b8a3195cac7b0
sealed 1456 10 1d77428b2a3a547bdf47c2758db110b1cf2b638a45ab4787029799d260b9a567
Additional initial 20-step pilot blocks, repeat count and exact digest
{"226":[2,"658c1a6abef1403093136debd740575ab21aafd3fd2ede6b00b1de48bb49ae46"],"636":[1,"00dce3857954ff647b19015f615330b3bf79b1faa71dae5f9db50d2eaf304c8e"],"696":[1,"a8b61f4fb6b9e2c4a3e36c3729d4c2fd388a3b0414ccd60899423bcdefe3c91a"],"1456":[2,"4c7ad227799077d39846b585947fd5cf223219905d887db1e61d4f465795b3b9"]}
Directed worker variants and unit tests
CAUGHT integer rotation table 1
CAUGHT integer sort x table 1
CAUGHT integer sort angle table 1
CAUGHT integer zero starts table 1
CAUGHT integer left limit table 1
CAUGHT integer quarter turn table 2
CAUGHT integer one axis table 4
CAUGHT integer support tie table 7
CAUGHT integer weight tie table 8
CAUGHT integer height tie table 10
CAUGHT integer highest table 12
CAUGHT integer touch table 17
CAUGHT integer equal tops table 19
CAUGHT integer all levels table 21
CAUGHT integer omit ceiling table 263
CAUGHT integer empty deck height tie table 1034
CAUGHT process mutable list ['test_exact_store']
CAUGHT process omit projection ['test_projection_guard']
CAUGHT process skip repeat guard ['test_projection_guard']
CAUGHT process forget stock ['test_exact_store', 'test_projection_guard']
CAUGHT process omit mass ['test_exact_store', 'test_projection_guard']
CAUGHT process drop hulls ['test_exact_store']
CAUGHT process omit fallback ['test_exact_store']
CAUGHT process disable cache ['test_exact_store']
Variants 24 survivors []
CAUGHT forget blocked ['test_proposal_identity']
CAUGHT forget flags ['test_proposal_identity']
CAUGHT mutable hit ['test_proposal_identity']
CAUGHT mutable miss ['test_proposal_identity', 'test_motion_repeated']
CAUGHT missing bound ['test_proposal_identity']
CAUGHT ignore write ['test_proposal_identity']
CAUGHT disable reuse ['test_motion_repeated']
CAUGHT omit pose ['test_distance_inputs']
CAUGHT omit held box ['test_distance_inputs']
CAUGHT omit obstacles ['test_distance_inputs']
CAUGHT omit order ['test_distance_inputs']
CAUGHT omit sample mode ['test_distance_inputs']
CAUGHT miss first guard ['test_distance_inputs', 'test_distance_rechecks']
CAUGHT miss second guard ['test_distance_rechecks']
CAUGHT forgive mismatched check ['test_distance_rechecks']
CAUGHT return stale limit ['test_distance_inputs', 'test_distance_rechecks']
........................
----------------------------------------------------------------------
Ran 24 tests in 18.416s

OK


Synthetic input 277908 376a19f9e15e97bf236970eda8235e02064adeba34c8325f963c48ee069243af
Three-way ordered candidate rows 1041 286180 8688732ecd426d01749f5f1dce774502a9f9ea83690ae538de19ebeb4b34b0af MATLAB run seconds 26.936 5d2db7bdd917f6d52ea69f69c0d33808762583edff52f38fe8c4f0fcb0f25113
Elapsed 11.9025313
Leaders 140 changes 28000 distinct seeds 9578 draw multiplicities {1: 5686, 2: 2099, 3: 569, 4: 196, 5: 44, 6: 28, 7: 60, 8: 43, 9: 41, 10: 24, 11: 41, 12: 43, 13: 60, 14: 28, 15: 54, 16: 39, 17: 39, 18: 18, 19: 16, 20: 450} head list 6626e979769edc3d92d4e764ddfad84dd74ca05fd711ce8099acada2d73487c7
MATLAB prefixes 9578 23dc33e82892c750366f176b35b61f2b7add1d59c2f64b4a25854b4f97d0c8e7 elapsed 26.936
Draw reconstruction {'mixed': 4000, 'tight': 4000, 'blocked': 4000, 'recall': 4000, 'low': 4000, 'opposed': 4000, 'large': 4000} {'ties': 17556, 'improved': 57, 'duplicate': 2772, 'unchangedParent': 222} 42e093f71c169ea7effea423ba8a39110960c9f8e1e521e0fc75b0acc1a3738e
Elapsed 9.6381574
First acceptance attempt {"start":"2026-12-29T22:42:32.788354+09:00","end":"2026-12-29T23:05:48.483796+09:00","count":60,"passed":59,"failed":"python -B tools/rehearse_ci.py --compare","reason":"Historical solver files changed","preflight":767.524,"exit":1}
Fresh offline rehearsal {"start":"2026-12-29T23:09:18.850617+09:00","end":"2026-12-29T23:38:46.211553+09:00","ref":"1ee3d96e097d6b8f8c5a5622b0c9d41e987d4d8f","steps":50,"summary":{"complete":false,"hosted":false,"image":"probe.png","missing":["Statistics and Machine Learning Toolbox"],"package":"T2_v53_S1_local_results.zip","passed":624,"sha256":"cfa4550a4bdc701c6bcf5ed06c5c942a3127cc5959f6f34775f24c984924f915","stageStatus":"ERROR"},"elapsed":989.013,"identities":{"s9":187,"s10-first":293,"s10-repeat":294,"s14":344,"s15":344,"s16":344,"s17":367,"s18":387},"commands":[0.093,664.205,3.089,8.858,0.438,0.874,2.017,0.778,0.158,3.338,0.526,0.386,0.675,1,0.384,0.719,1.898,0.761,0.449,0.526,2.05,16.088,0.176,0.174,0.512,0.432,0.622,0.161,0.103,0.354,0.323,1.672,2.438,13.179,11.019,0.37,0.261,1.522,3.134,0.346,0.802,0.568,1.342,2.325,0.574,1.998,3.123,0.236,989.175,3.589],"sha":"95a0fcf509b7e219bd5102327a78d0fc2e08369e47b5ca9d2f77ae5942ded931"}
Pre-change sample, durations and extrapolation {"sample":[["mixed",0.904,451,60,41,17588],["tight",1.166,173,60,37,25600],["blocked",0.472,70,60,41,10873],["recall",2.392,236,60,56,10578],["low",0.786,38,12,48,18266],["opposed",1.214,59,60,34,24600],["large",152.49,1372,17,57,407529]],"projectedRemaining":2402.376}
Post-change sample {"sampleDurations":{"mixed":0.995,"tight":1.205,"blocked":0.502,"recall":2.489,"low":0.764,"opposed":1.168,"large":139.203},"expected":2344.754}
The base and directed tables list family, attempts, median, P95, peak, motion, delayed trials, episodes, longest wait, index, step, beginning and end, events and jobs.
base mixed 100000 0 18 76 75 0 0 0 41997 0 772 848 8979462 1273009
base tight 30000 60 60 60 44 0 0 0 1 0 1599 1659 3840678 720000
base blocked 30000 0 60 60 62 0 0 0 52 0 272 332 1612032 237569
base recall 20000 36 60 60 67 0 0 0 1 0 203 263 1009035 177248
base low 10000 0 8 15 54 0 0 0 2872 0 2219 2234 933178 149263
base opposed 10000 46 60 60 45 0 0 0 3 0 1449 1509 1230000 240000
base large 2000 10 14 60 63 0 0 0 443 0 3948 4008 4075137 752492
base Total attempts 202000 Events 21679522 Jobs 3549581 Delays 0
v53-audit-base.json ea135e33c5cd424b92d7f80651b13818d8ee02797538cfa82b53be2d78e191e5

walk mixed 4000 60 72 95 43 0 0 0 41997 9 753 848 444177 46508
walk tight 4000 60 78 96 47 0 0 0 11 77 1672 1768 516154 96000
walk blocked 4000 60 60 60 50 0 0 0 52 2 272 332 247633 37253
walk recall 4000 60 60 60 58 0 0 0 1 1 203 263 249102 40538
walk low 4000 9 18 20 54 0 0 0 4168 16 2216 2236 446723 73333
walk opposed 4000 60 60 60 63 1340 2177 54 3 1 1449 1509 596494 111577
walk large 4000 17 60 60 63 0 0 0 226 14 4721 4781 8359401 1515914
walk Total attempts 28000 Events 10859684 Jobs 1921123 Delays 1340
v53-audit-walk.json 0b88f891d6af4e6478f012c2f7940e3aec79bf9eeca153fa7996bb4f8c6900f3

Case selection {"input":"349a7ec63d6befbde13cd6ff682d334d8ab5a53b34910a696c9e50b6afb086d3","roster":"500019aca5d041edf95def3437fb5d8be463a05e9a364253cebd79bbfbcdc92a","highest":{"tight":115,"mixed":85},"first":["tight",11,77],"score":96,"parts":[{"events":105260,"jobs":17692,"large":2,"size":1100},{"events":107556,"jobs":18062,"large":3,"size":1100}]}
MATLAB comparison {"totals":{"exchanges":56,"events":212816,"jobs":35754,"side":690,"reciprocal":250,"ticks":177027,"calls":360,"requests":2048},"count":2200,"sources":[{"id":"v53-cmpStress1-20261229-213945-688168-JST","start":"2026-12-29T21:39:46.493641+09:00","end":"2026-12-29T22:11:55.810531+09:00","elapsed":1929.317,"items":1100,"bytes":11971611,"sha256":"5af96730192bd94c4aa9e2897d0d8acf60323849ee450ae88baa39be94c5015c"},{"id":"v53-cmpStress2-20261229-213945-691261-JST","start":"2026-12-29T21:39:46.493610+09:00","end":"2026-12-29T22:13:58.413700+09:00","elapsed":2051.92,"items":1100,"bytes":12322695,"sha256":"86b2551f7789ee8aeee600008a3703ca3cf1b41672c5584e9926be2f12a42cb3"}],"bytes":24292106,"sha256":"ff9b09556e79ee6e3310b299c26006bc921f6473b20df2371a701099569cabda"}
Fixed history comparison {"proof":{"cases":20,"disabled":80,"heavy":80,"digest":"4c7f44d5c9693e3985a360e9ed9a62ffa90f084f88af6fbb3a1c5f5f4f30312f"},"replayed":{"events":52527,"jobs":10290,"hashes":80,"flows":20},"seconds":[3347.104,2975.421]}
Reports {"before":{"sha256":"a4a087f77b9b4b2bcbe4d03e43ae34a89ba12c1f5584f72c4222463639fcc6e3","count":202000,"unchanged":201995,"limits":[9070,16246,22777,99652],"emptyReturn":[24559],"deletionAttempts":132,"finalNeighbors":64},"unique":227228,"totals":{"exchanges":56,"events":212816,"jobs":35754,"side":690,"reciprocal":250,"ticks":177027,"calls":360,"requests":2048},"increases":57,"panel":"500019aca5d041edf95def3437fb5d8be463a05e9a364253cebd79bbfbcdc92a","peak":["tight",11,77],"gap":96,"digests":{"p4_stall_extended.json":"e69da15fa54606f07087dc53f2d63276a1c4fb69bf146e3328c23d3a715c1b9b","p4_stall_extended.md":"0ff83fb61851c5bb86fb1fe7a4a0357ff6b54d926b7ed0650090eeeca886d472"}}
2026-12-29T20:51:01.767+09:00 Through step 20 trials 2800 strict improvements 35
2026-12-29T20:54:38.941+09:00 Through step 40 trials 5600 strict improvements 44
2026-12-29T21:02:52.765+09:00 Through step 60 trials 8400 strict improvements 45
2026-12-29T21:07:47.118+09:00 Through step 80 trials 11200 strict improvements 49
2026-12-29T21:09:45.555+09:00 Through step 100 trials 14000 strict improvements 50
2026-12-29T21:19:13.871+09:00 Through step 120 trials 16800 strict improvements 52
2026-12-29T21:20:52.755+09:00 Through step 140 trials 19600 strict improvements 54
2026-12-29T21:26:59.991+09:00 Through step 160 trials 22400 strict improvements 56
2026-12-29T21:33:05.183+09:00 Through step 180 trials 25200 strict improvements 57
2026-12-29T21:36:50.308+09:00 Through step 200 trials 28000 strict improvements 57
2026-12-29T21:36:50.782+09:00 Done walk 2751.018 seconds
2026-12-29T21:39:20.439+09:00 Selected SHA-256 349a7ec63d6befbde13cd6ff682d334d8ab5a53b34910a696c9e50b6afb086d3
2026-12-29T21:39:20.680+09:00 Done panel 30.916 seconds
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
Elapsed 324.0365101
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.064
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
Ran 395 tests in 796.862s

OK
Text-level checks only. MATLAB was not executed.
wall_s=797.609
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
wall_s=5.57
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
wall_s=210.376
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=5.577
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=2.111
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
wall_s=2.261
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.28
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.6
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.252
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.458
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.166
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.244
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.102
exit 0
```

```text
$ python -B tools/reference_flow_gate.py
Gate 3 synthetic controls match (5 scenarios).
wall_s=0.729
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=4.472
gate 02 events=2494 jobs=489 seconds=3.256
gate 03 events=2613 jobs=513 seconds=5.543
gate 04 events=2900 jobs=570 seconds=9.453
gate 05 events=2958 jobs=580 seconds=7.900
gate 06 events=2537 jobs=498 seconds=5.466
gate 07 events=2318 jobs=455 seconds=5.256
gate 08 events=2417 jobs=472 seconds=5.178
gate 09 events=3240 jobs=636 seconds=10.442
gate 10 events=3178 jobs=626 seconds=15.047
gate 11 events=2722 jobs=536 seconds=11.347
gate 12 events=2440 jobs=478 seconds=7.440
gate 13 events=2526 jobs=494 seconds=5.910
gate 14 events=2797 jobs=549 seconds=7.763
gate 15 events=2770 jobs=542 seconds=46.362
gate 16 events=2758 jobs=539 seconds=20.051
gate 17 events=2296 jobs=449 seconds=6.913
gate 18 events=1832 jobs=356 seconds=2.869
gate 19 events=2301 jobs=448 seconds=14.488
gate 20 events=2733 jobs=532 seconds=6.265
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=63.831
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.4
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.7
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.458
exit 0
```

```text
$ python -B tools/reference_oversize.py
15 synthetic oversize examples reproduced.
wall_s=0.139
exit 0
```

```text
$ python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
Matched 2000 synthetic histories and 10 synthetic report groups. {'items': 19960, 'events': 221069, 'legs': 57567, 'diverted': 622, 'braking': 210, 'returned': 11314, 'sent': 5805, 'rejected': 2841, 'late': 3382}
Synthetic report identical
wall_s=5.221
exit 0
```

```text
$ python -B tools/reference_priority.py
Six service-class controls matched.
wall_s=0.554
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
wall_s=0.386
exit 0
```

```text
$ python -B tools/reference_cart.py
Express controls matched. Loaded and empty minima and corner radius (15, 17, 1741.4074767267998)
wall_s=0.844
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.387
exit 0
```

```text
$ python -B tools/reference_changes.py
Order-change controls match.
wall_s=0.762
exit 0
```

```text
$ python -B tools/reference_faults.py
Fault controls matched.
wall_s=0.643
exit 0
```

```text
$ python -B tools/reference_battery.py
Battery controls matched.
wall_s=0.38
exit 0
```

```text
$ python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
Battery pilot runs 80 failed 0
| full | 20 | 144000 | 144000 | 3409 | 0 | 27323 | 43700 | 20 |
| half | 20 | 144000 | 144000 | 3549 | 0 | 226506 | 21265 | 20 |
| thirty | 20 | 144000 | 144000 | 3549 | 0 | 295777 | 11905 | 20 |
| mixed | 20 | 149400 | 149400 | 3417 | 44 | 253115 | 4680 | 20 |
wall_s=0.564
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.606
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.311
exit 0
```

```text
$ python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
Supply pilot 60 failed 0
[{'method': 'fixed', 'earlier': 0, 'equal': 20, 'later': 0, 'lastPlaceS': 115454, 'waitS': 41115, 'emptyS': 160018, 'negotiations': 0, 'medianUs': 0, 'maxUs': 0}, {'method': 'oneway', 'earlier': 14, 'equal': 0, 'later': 6, 'lastPlaceS': 113923, 'waitS': 33764, 'emptyS': 160287, 'negotiations': 4712, 'medianUs': 3239.5, 'maxUs': 70322}, {'method': 'twoway', 'earlier': 16, 'equal': 0, 'later': 4, 'lastPlaceS': 113344, 'waitS': 31711, 'emptyS': 158354, 'negotiations': 4712, 'medianUs': 3805.0, 'maxUs': 21086}]
wall_s=0.8
exit 0
```

```text
$ python -B tools/reference_stall.py
Matched 11 stress controls and 50 reduced opposed examples.
wall_s=3.002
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
wall_s=17.474
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=1.883
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 5.307
gate a02_fixed 2448 481 0 5.424
gate a03_oneway 2448 480 0 6.352
gate a02_twoway 2454 483 0 6.545
gate a03_twoway 2448 480 0 1.593
gate a02_oneway 2456 483 0 6.921
gate a01_fixed 2601 510 0 7.013
gate a01_twoway 2601 510 0 8.203
gate a01_oneway 2601 510 0 8.426
gate a04_fixed 2166 425 0 4.11
gate a04_oneway 2166 425 0 4.915
gate a04_twoway 2170 426 0 4.965
gate a06_fixed 2332 459 0 5.39
gate a05_fixed 2891 568 0 7.708
gate a06_oneway 2328 458 0 6.478
gate a06_twoway 2327 457 0 6.334
gate a05_oneway 2891 568 0 9.037
gate a05_twoway 2891 568 0 9.07
gate a07_fixed 2790 546 0 7.481
gate a07_oneway 2788 546 0 8.764
gate a09_fixed 2683 524 1 5.31
gate a07_twoway 2788 546 0 8.704
gate a08_fixed 2225 434 1 8.8
gate a08_oneway 2227 435 1 9.327
gate a08_twoway 2227 435 1 9.281
gate b03 2456 481 0 0.98
gate a10_fixed 2575 505 0 5.917
gate a10_oneway 2577 505 0 7.048
gate a09_oneway 2683 524 1 12.538
gate b02 2602 510 0 4.819
gate a10_twoway 2570 503 0 6.94
gate b01 2595 509 0 6.826
gate a09_twoway 2683 524 1 12.516
gate b04 2699 530 0 5.387
gate b05 2461 486 0 5.393
gate b07 2160 425 0 3.78
gate b06 2165 424 0 4.85
gate b08 2641 518 0 5.453
gate b10 2379 466 0 4.463
gate b12 2563 503 0 3.456
gate b11 2335 460 0 5.119
gate b09 2873 565 0 7.3
gate b14 2257 442 0 4.527
gate b15 2197 429 2 4.041
gate b16 2232 437 0 2.875
gate b13 2378 444 0 6.475
gate b17 2695 529 0 4.557
gate b18 2447 480 0 4.735
gate b20 1302 231 0 3.351
gate b19 2573 503 0 7.51
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=56.798
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=3.801
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
repeat a03_fixed 2448 480 0 5.113
repeat a02_fixed 2460 484 0 5.246
repeat a03_oneway 2448 480 0 6.15
repeat a02_twoway 2460 484 0 6.51
repeat a02_oneway 2460 484 0 6.575
repeat a03_twoway 2448 480 0 1.653
repeat a01_fixed 2601 510 0 6.794
repeat a01_twoway 2601 510 0 7.903
repeat a01_oneway 2601 510 0 8.149
repeat a04_fixed 2170 426 0 4.037
repeat a04_oneway 2162 424 0 4.816
repeat a04_twoway 2162 424 0 4.761
repeat a06_fixed 2343 459 1 5.764
repeat a05_fixed 2891 568 0 7.602
repeat a06_oneway 2332 458 0 6.687
repeat a05_twoway 2891 568 0 8.959
repeat a05_oneway 2891 568 0 9.008
repeat a06_twoway 2344 459 1 6.676
repeat a07_fixed 2786 546 0 7.468
repeat a08_fixed 2227 435 1 4.936
repeat a07_oneway 2786 546 0 8.734
repeat a08_oneway 2230 436 1 5.851
repeat a08_twoway 2226 436 1 5.786
repeat b01 2597 509 0 0.424
repeat a07_twoway 2786 546 0 8.664
repeat a10_fixed 2588 507 1 6.054
repeat b02 2602 510 0 4.689
repeat a10_oneway 2584 507 0 7.165
repeat b03 2465 483 0 5.269
repeat a10_twoway 2584 507 0 7.184
repeat b04 2698 530 0 5.338
repeat b09 2881 567 0 0.385
repeat b07 2166 425 0 3.813
repeat b06 2169 425 0 4.733
repeat b05 2461 486 0 5.341
repeat b11 2330 458 0 1.002
repeat a09_fixed 2685 524 1 17.361
repeat b08 2638 517 0 5.567
repeat a09_oneway 2683 524 1 18.582
repeat b17 2697 529 0 1.018
repeat b10 2375 465 0 4.713
repeat b16 2241 437 0 2.95
repeat b12 2571 505 0 5.145
repeat a09_twoway 2683 524 1 18.673
repeat b14 2261 443 0 4.786
repeat b19 2574 504 0 2.268
repeat b20 1330 236 0 2.594
repeat b18 2458 482 0 4.018
repeat b13 2334 433 0 9.788
repeat b15 2192 428 1 12.102
Rebuilt all 50 S10 controls, qualified True failed []
wall_s=57.929
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
S10 v45 cfcff680e49e8b682 reports=identical qualified=True failed=[]
wall_s=3.915
exit 0
```

```text
$ python -B tools/reference_pallet.py
pilot E1/E2 uniform, enumeration, sampling and capacity controls matched.
wall_s=0.392
exit 0
```

```text
$ python -B tools/reference_repair.py
pilot repair motion and stability examples matched.
wall_s=2.292
exit 0
```

```text
$ python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
pilot 10 files, E1/E2 50 orders each with four rates, E4 {'scenarios': 297, 'missing': 3, 'independent': 100, 'singleRemovals': 2357, 'independentRemovals': 100, 'disagreements': 73, 'kinds': {'4': 50, '5': 50, '6': 50, '1': 49, '2': 49, '3': 49}, 'restoreFailures': {'0': 59, '1': 232, '2': 6}, 'rebuild': {'automatic': 73, 'moves': 4607, 'seconds': 69670.79058783219, 'added': 2, 'minMargin': 5}, 'restore': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}, 'local': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}}
wall_s=28.602
exit 0
```

```text
$ python -B tools/reference_jitter.py
Physical feed prefix, timed pickup and drop and common-carton controls matched.
wall_s=0.469
exit 0
```

```text
$ python -B tools/reference_flow_experiments.py
pilot E3 settings, E5 levels, E8 windows and synthetic controls matched.
wall_s=0.398
exit 0
```

```text
$ python -B tools/flow_pilot_report.py --compare out/autopilot/v47-controls
pilot S14 {'ok': 1080, 'reproduced': 1080, 'events': 3353528, 'jobs': 507439, 'delays': 930354}
pilot S15 {'ok': 280, 'reproduced': 94, 'events': 669455, 'jobs': 131298, 'delays': 0}
pilot S16 {'ok': 220, 'reproduced': 80, 'events': 526281, 'jobs': 103242, 'delays': 0}
pilot checked 360 E3 triplets, 280 E5 observations and 210 E8 slots
wall_s=71.48
exit 0
```

```text
$ python -B tools/reference_execution.py
Four synthetic floor schedules and eight grant tables matched.
wall_s=0.37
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
wall_s=22.736
exit 0
```

```text
$ python -B tools/reference_scenarios.py
random 60 invalid [(5, 'overlap'), (12, 'overlap'), (16, 'overlap'), (19, 'overlap'), (21, 'overlap'), (37, 'overlap'), (46, 'fleet'), (52, 'overlap'), (57, 'overlap')]
rule 60 invalid []
ai 60 invalid []
wall_s=0.331
exit 0
```

```text
$ python -B tools/reference_weak_spots.py
Weak-spot schema, hand projection and 46 reduced duration controls matched.
wall_s=3.077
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
wall_s=2.549
exit 0
```

```text
$ python -B tools/reference_statistics.py
Five synthetic paired controls, three interval methods and 10000 replicates matched.
wall_s=0.295
exit 0
```

```text
$ python -B tools/reference_figures.py
Recomputed 12 figure datasets with 923 rows
E2 n 50 mean difference -0.13460560988244 interval selection undecided
E3 n 10 mean difference -9.03333333333344 interval selection undecided
E4 n 22 mean difference -389.20128075872725 interval selection undecided
wall_s=0.935
exit 0
```

```text
$ python -B tools/interval_report.py --compare
Matched 24000 samples, 72000 intervals and all 36 tail tallies. Max absolute discrepancy 8.554268404736831e-14
wall_s=2.449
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
wall_s=2.705
exit 0
```

```text
$ python -B tools/make_tables.py --compare
README and linked pilot claims matched 19
Matched all figure data, maximum absolute difference 1.8189894035458565e-12
Verified 5 Markdown files in pilot mode.
wall_s=2.362
exit 0
```

```text
$ python -B tools/reference_ci.py
Ten partition examples including the 256-worker boundary matched.
wall_s=0.143
exit 0
```

```text
$ python -B tools/ci_workflows.py --compare
Verified 6 manual templates, 45 independent Python entries, 84 artifact uploads in the plan. Historical payload estimate 41467673 budget 126975538 bytes.
wall_s=0.165
exit 0
```

```text
$ python -B tools/ci_inputs.py --compare
Verified local historical MATLAB source trees and computation digests {'s9': 187, 's10-first': 293, 's10-repeat': 294, 's14': 344, 's15': 344, 's16': 344, 's17': 367, 's18': 387}
wall_s=1.209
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
wall_s=1.058
exit 0
```

```text
$ python -B tools/rehearse_ci.py --compare
Rehearsal 20261229-230918-849835-JST v53 Python steps 48 S1 tests 624 local status ERROR S1 complete False hosted False
Read back five archived decisions, including the failed B06 and the separate repeat.
wall_s=11.542
exit 0
```

```text
$ python -B tools/scan_release.py --compare
{"checkoutMaximumBytes": 128360, "checkoutPaths": 931, "codeFiles": 643, "head": "1ee3d96e097d6b8f8c5a5622b0c9d41e987d4d8f", "identities": {"affectedCommits": 8, "authorEmailFields": 6, "bothOther": 6, "commits": 138, "commitsWithEmail": 6, "committerEmailFields": 6, "identityFields": 14, "noreplyOnlyCommits": 130, "otherAuthor": 8, "otherCommitter": 6, "otherNonDomainFields": 2, "reachableAffected": 8, "reachableCommits": 135, "reflogOnlyCommits": 3, "uniqueNonNoreplyEmails": 1, "uniqueOtherIdentities": 2}, "limitPerSection": 120, "limitations": "Paths and matching values are masked where sensitive. The scan cannot determine authorship, rights or absence of secrets.", "maximumBytes": 130896, "scope": "Checkout plus every commit reachable from local refs and reflogs", "totals": {"checkout": {"code_provenance_review": 1, "possible_raw_excerpt": 32, "raw_carton_object": 470}, "historicalBlobs": {"code_provenance_review": 1, "possible_raw_excerpt": 75, "raw_carton_object": 566}}, "trees": 136, "uniqueBlobs": 2743, "unreadObjects": 0}
Read-only inventory. Counts need manual review. No publication decision.
wall_s=13.013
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
wall_s=1.528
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
wall_s=1.326
exit 0
```

```text
$ python -B tools/reference_stress.py
Verified 5 original and reduced pairs after repair.
Checked 10 synthetic histories and the expanded design.
Base 202000 directed 28000 panel 2200
wall_s=0.769
exit 0
```

```text
$ python -B tools/stress_witness.py --compare out/autopilot/v53-timing.jsonl out/autopilot/v53-witness.jsonl
Targeted 1000 distinct interruption inputs 1000 {'retry': 208, 'Sort': 837, 'route': 792, 'Drop': 163} {'exchanges': 0, 'events': 84497, 'jobs': 12625, 'side': 0, 'reciprocal': 0, 'ticks': 78429, 'calls': 0, 'requests': 1000}
wall_s=5.424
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
wall_s=321.926
exit 0
```
