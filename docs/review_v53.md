# Expanded progress search | v53

This first supplementary study repeats the [v44 procedure](history/review_v44.md) with new seeds. There is no new evaluation stage. The [historical correction](../results/p4_stall.md) and [limitations of the argument](progress_argument.md) still apply. All baseline decisions, thresholds, operating modes and fallback rules are unchanged. The only addition to the original generator is an optional explicit seed.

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

The sample, remaining base and directed commands can resume. Completed groups of 200 base cases or 20 steps are checksummed and never replaced. Only the parent installs a result under out/autopilot/v53-search. Incomplete temporary files are outside the inventory. The final selection has a fresh name and is written once. For each of two isolated MATLAB copies stage only the verified pilot manifest at out/pilot_tuning.json. Add the tools and src folders. Call `compare_stress(input,1:2:2200)` or `compare_stress(input,2:2:2200)`, where input is the absolute path to selected.jsonl. Merge by number, rejecting gaps, errors or duplicates. Save as observed.jsonl beside that file. After S1, create both result files once with `python -B tools/stress_report.py --write`. The report checks the complete base and walk ancestry and replays the 2200 selected observations without calling a dispatcher.

The original 1040 external v33 controls use the two complete input files and compare_islands. Then run the source archive and S1 procedure from the [local guide](walkthrough.md). Reuse only the previous completed gates and pilots for the historical comparisons.

## Checks by hand

- The last mixed case has seed 253000000 + 100000 = 253100000. Its family does not overlap the tight family starting at 253200001. Large case 2000 has remainder nine after subtracting one and dividing by ten. Its first rank is 5 times 9 plus 1. The five ranks are 46 through 50.
- Opposed case 3 gives 1509 minus 1449 = 60 seconds. Changing the recall at step 2 gives 1578 minus 1525 = 53. Although uninterrupted driving increases from 27 to 38 seconds, the score falls. The change cannot become the parent. The 24-second full-feed wait in this example is a temporary failure of immediate access.
- For candidate scores 10, 10, 8, 12, 11, 12, 13 starting at step zero, steps three and six are the only improvements. A tie never replaces the parent. For the four gaps 0, 1, 3, 9 the nearest-rank median is the second value and the 95th percentile is the last.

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
python -B tools/stress_report.py --compare
```
