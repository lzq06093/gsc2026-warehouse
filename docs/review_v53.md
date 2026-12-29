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
