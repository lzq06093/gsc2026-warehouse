# Candidate pools for E2 | v63

The original M1R versus B1 comparison stays first. The new matched-count comparison and descriptive bound were specified after observing the original 200 Gate 1 and 50 tuning cases. The final group was never selected for analysis or evaluation. Gate reanalysis is exploratory. The new S12 run is a tuning pilot. See [methods and hand controls](experiments_cell.md), [intervals](analysis_plan.md), [limits](limitations.md) and [decisions](decisions.md).

Use `reference_pools.py --batch` with a fresh JSONL file for 1000 synthetic orders and cost tables. In MATLAB run `compare_pools(file,1:500,gateCSV)` and `compare_pools(file,501:1000)`. Gate input is the existing `results/p1_gate_runs.csv`. Pass the input and both observed files to `reference_pools.py --compare`. See the cell experiment guide for independent tuning controls.

For these five historical replays set `WAREHOUSE_ARCHIVE_PREFIX=1` in the command process only. Use it for gate_report and recall_report with --compare, and reference_flow_gate and both reference_gate4 runs with --bundle. Keep it unset for the other commands. This read-only mode requires the original v09 S2 and v29 S7 result and code ZIPs.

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
python -B tools/reference_capacity.py
python -B tools/capacity_report.py --compare
python -B tools/reference_orbit.py
python -B tools/orbit_report.py --compare
python -B tools/reference_speed.py
python -B tools/reference_properties.py
python -B tools/reference_cart_scan.py
python -B tools/reference_ample.py
python -B tools/ample_report.py --compare out/autopilot/v62-ample-reference
python -B tools/reference_pools.py
python -B tools/pool_report.py --compare out/autopilot/v63-pool-reference
```

## Outcomes

The result depends on the pallet budget. In both the 200-order exploratory replay and the 50-order pilot, M1RB had the lower mean at the loose cap and B1B2 had the lower mean at the tight cap. Neither sample supports a claim about unseen orders.

| Check | Observation |
|---|---|
| Exploratory Gate 1 at 3 percent | All 3400 archived candidate rows, 200 orders and four limits matched. The eight specified means agree to 1e-9. Other rates were unavailable for this archive. |
| Loose, M1RB minus B1B2 | -0.450182803493 per order, 172 lower, 28 tied, 0 higher. B1, M1R and M1RB used 500, 481 and 486 pallets. |
| Tight, M1RB minus B1B2 | +0.068206203712, 129 lower, 26 tied, 45 higher. Pallet totals 404, 403 and 403. |
| Loose 3 percent pilot, original primary | M1R minus B1 -0.134605609882. 44 lower, 0 tied, 6 higher. |
| Matched nine-plan primary | M1RB minus B1B2 -0.456982021200. 44 lower, 6 tied, 0 higher. Tight exploratory mean +0.128429906. |
| Descriptive bound | M1RB minus B1 -0.456982021200. 44 lower and 6 tied. No significance claim. |
| Clocks | Mean five and nine candidate times 0.256559 and 0.452082 s over 200 paired order and rate observations. Mean change +0.195523 s. |
| S12 | c2d4430e25a0e26f3, one local run of 50 tuning orders in 282.487 s. 800 rate and cap cells matched. All five prior methods and four earlier CSVs were preserved. |
| Synthetic | 1000 orders, 16000 cells. Separately 1000 cost tables, 4000 cells. MATLAB, Python and decimal replay agreed. |
| Earlier controls | 1040 matched, 391753 events and 68647 trips. |
| S1 | c4eb4db971ffac8d6. All 705 tests including the previous 688 passed in 765.3364617 s, total 801.338 s. |
| S1 in last clean copy | cf455ee0ef2baf377. Same 705 names passed in 790.253 s, total 825.344 s. Simulink passed in all three runs. |
| Validation | 77 commands exited zero in 1663.128 s. Python tests 472. Corrected clean copy passed 57 steps, ten source snapshots and five archived assessments. |

Both primaries use 97.5% intervals for 95% nominal family coverage. Both panels in figure 05 use the same order positions and vertical scale. See `out/figures-v63` for 12 plots and 48 estimates in `e2_conditions.csv`, `out/tables-v63` for six tables and guides, and the [cell study](experiments_cell.md) for the hand examples and times.

### Failure controls and decisions

Omitting B1 produced `rap:PoolCandidates`. Using B0 plus one in place of actual B1 produced `rap:PoolLimit`. Taking more pallets on a tie and reversing an exact tie both gave `rap:PoolTie`. A missing legacy miss flag gave `rap:PoolBasis`. A wrong score and a lost requested miss gave `rap:PoolChoice`. Invalid duration and a changed timed plan both gave `rap:PoolTiming`. Reordered rates gave `rap:PoolEvidence`. The checks detected all ten altered records and all 18 MATLAB and 12 Python program changes.

Each of two plot trials rejected 16 faults. Missing policy or role, wrong coordinates, rescaled stems and the wrong interval title failed visible checks. Five paired CSV changes identified the wrong field and row. Invalid clock, sequence, historical value, cap, membership and minimum failed the individual source checks. The local manifest maps each error to its evidence.

REVIEW the feasible minimum. In 369 constructed cells old M1R had no feasible candidate. In 111 of these the over-limit fallback cost less than B1. Exclude an infeasible fallback when checking the common-cap identity. Keep its recorded value and miss flag. No such miss occurred in the gate, tuning or physical synthetic controls. Both portfolios call `rap.pickPlan` with the original absolute tie tolerance. Table and carton seeds are 2027630000 and 2027632000 plus index. Alternate the timed groups by rank and rate index. The clock excludes shared setup and final selection.

The block check flagged the local label list `methods` as a declaration. Commit `6494e01cbcab77e86391c496c6fa669787e9aa9b` renamed it to `intervalNames` and updated S1. The next copy passed all 467 checks and 705 S1 tests. S1 took 832.182 s. The redraw matched 49 of 50 files including figures 04 and 05. In the figure 03 PNG, 88 of 5.7 million pixels changed color. Its vector and data matched.

REVIEW `1d3077fbaa2e00ad5844d3b81c28609b4c81be95`. Historic v61 and v62 comparisons parsed the shared population before filtering. The v63 replay checks pinned receipts for that input, verifies the same preflight code and decodes only the requested gate records. S6 and S7 outputs and 120 S9 and S10 files matched both prior runs. Five new tests cover this option. All stage dependencies match the label fix. This mode decodes Gate 1 ranks 1-200 for S6 and S7, 1-60 for S9 and 121-200 for both S10 replays.

MATLAB R2025a ran locally. The missing Statistics and Machine Learning Toolbox left the normcdf probe unavailable. S1 returned MATLAB exit 1, launcher exit 0, local_dev_check true and s1_complete false with status ERROR. S12 completed locally. Retuning, original gate reruns, other experiments, external verification and final evaluation were not run.

## Receipts

Pilot source `c5482428975b3965f665040647fe6c2071712dc9`. Pilot commit `c2c5affb7648fa10e291fe31840350eb461519a3` adds only the four CSVs. Obtain the final commit with `git log -1 --format=%H p5-rule-backed -- docs/review_v63.md`. The local progress file records it too. See the file list for the E2 methods, analysis, checks and reports. The last clean ZIPs are under `out/ci-r/20261231-040239-319519-JST/repo/dist`. The main dist folder retains the pilot build.

- Intermediate `out/ci-r/20261231-033558-952647-JST/repo/dist/T2_v63_S1_local_results.zip` SHA-256 `eb1da499b7e6e94cb2bc65dd3daafc72640c2ff11f7c42bf60817ee5053be497`
- Clean `p1_code_v63.zip` SHA-256 `83807d739720d5559b28a8c726ea3a980747f8b3b9c66cf4daf7926718f9299f`
- Clean `T2_v63_S1_local_results.zip` SHA-256 `8b470953a2fb626e9050cd9b03e407dc88b9683bc778290eeb33b72e97b3b254`

- `dist/p1_code_v63.zip` SHA-256 `edd5a8731fd1967b83b50302d38516312ccac34eea5988d0dda02b63794c56a5`
- `dist/T2_v63_S1_local_results.zip` SHA-256 `8261dcbf8b01d7e8062f84f023ef68f43802ac3bbd9987d05697266aa93677ee`
- `dist/T2_v63_S12_local_results.zip` SHA-256 `d2f4807819658ac9224938ebf53dbbe096a0aaa50500cb4faa94b5502ae66eee`
- `out/autopilot/v63-acceptance.txt` SHA-256 `28327539ef88400fa03b91064d80b369d788c61731b707fb162b34172901cc2a`
- `out/autopilot/v63-changed.txt` SHA-256 `82ad86c18ed301df1be66e4975f478a5b5d5dd32ff08ab186c5f8728e7aa55e4`
- `out/autopilot/v63-summary.json` SHA-256 `e2576fbc738197539e9c6fe8d38f3a5795386a5665cccb70be200e94e670a9e1`
