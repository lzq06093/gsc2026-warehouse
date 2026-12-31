# E2 selection with all simple rules | v65

Amendment 4 follows the 200 Gate 1 orders and 50 tuning orders. No final order entered this work. The two E2 primaries remain unchanged. See the [selection rules and hand calculations](experiments_cell.md#e2-all-simple-rules), [analysis plan](analysis_plan.md), [limitations](limitations.md) and [decisions](decisions.md).

To repeat the independent checks use the synthetic batch, archived Gate 1 CSV and two MATLAB ranges in the cell guide. Supply both observed files to `reference_all_rules.py --compare`. Reuse the private v63 and v65 S12 receipts and independent tuning witnesses for the comparison below.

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
python -B tools/reference_free.py
python -B tools/free_report.py --compare out/autopilot/v64-free-reference
python -B tools/reference_all_rules.py
python -B tools/all_rules_report.py --compare out/autopilot/v65-selection
```

## Outcomes

M1RB2 contains the full B1B2 and M1RB menus. Its non-increase within 1e-9 follows from inclusion. Keep the two original 97.5% primary intervals. The added options give a descriptive bound and cannot establish general superiority. At 3 percent the tight-cap mean for the previous M1RB minus B1B2 remains adverse at +0.068206 in Gate 1 and +0.128430 in the pilot.

Each comparison shows the mean ERC difference per order followed by the number of orders with a lower cost. Subtract the named menu from M1RB2. The [paired 95% intervals and source counts](experiments_cell.md#e2-readback-at-3-percent) cover all four comparisons. Only the last column compares equal counts. M1 is an earlier project method.

| Sample | Limit | Pallets | B1B2 | M1RB | B1 | B1B2M1 exploratory |
|---|---|---:|---:|---:|---:|---:|
| Gate 1, 200 | Loose | 486 | -0.450183 / 172 | 0 / 0 | -0.450270 / 172 | -0.439625 / 170 |
| Gate 1, 200 | Tight | 403 | -0.480653 / 129 | -0.548859 / 45 | -1.231789 / 174 | -0.331074 / 127 |
| Pilot, 50 | Loose | 119 | -0.456982 / 44 | 0 / 0 | -0.456982 / 44 | -0.443498 / 44 |
| Pilot, 50 | Tight | 101 | -0.336869 / 31 | -0.465299 / 11 | -0.921782 / 42 | -0.244467 / 31 |

All 12 supplied means matched within 1e-9. Every requested sign count, source count and pallet total matched exactly. B2 supplied 45 historical and 11 tuning choices under the tight limit. The new menu kept the same loose-limit costs as M1RB. For five, nine and thirteen fresh candidates the local means over 200 order-rate pairs were 0.242689, 0.427561 and 0.626250 seconds. First positions occurred 67, 67 and 66 times.

## Local evidence | 2026-12-31 JST

- MATLAB R2025a 25.1.0.2943329. S1 `c68a1a9b257467daf` ran all 745 tests in 763.462 s, 803.036 s overall. All 725 prior names were present. Memory and Simulink passed. The Statistics and Machine Learning Toolbox function normcdf was unavailable. Both S1 receipts show ERROR, local_dev_check true, s1_complete false, MATLAB exit 1 and wrapper exit 0. Formal verification was not run.
- S12 `cca03a5b96d1e6004` ran once, 393.694 s, 50 of 50 tuning probes, zero reuse, COMPLETE. Four risks and four budgets. All 3,400 earlier candidates, 5,600 decisions, 7,575 fills, 1,251 frontier rows and 2,800 prior timed inputs agreed with v63. Both new choices agreed with independent calculations at all 800 pilot and 800 archived order-cap combinations. The historical CSV contains only the 3 percent risk. All 64 new pilot contrasts retained their lower counts. Computing from published precision shifted the means by at most 4.45e-12. The existing gate results, warehouse experiments and other pilots stayed unchanged.
- Synthetic i from 1 to 1000 uses seeds 2027650000 + i and 2027652000 + i. MATLAB and Python agreed on all cost tables and carton orders. All 14,976 selections from 1,872 additional pairwise boundary tables matched integer arithmetic. With new options off, indices 1:5:996 matched 200 legacy histories, 77,320 events and 13,474 trips.
- Of 83 early tests, 37 failed during setup. Explicit empty structure fields fixed both modes. All 83 passed on repeat. Each of 23 faulty MATLAB programs, 14 damaged receipts and 22 Python mutations was detected. Missing B2 gave AllCandidates, putting it first gave AllOrder, picking it on a tie gave AllTie and using B0 plus one gave AllLimit. Other checks caught a changed union minimum, flags, timing inputs and rates. The summary lists each change and diagnostic.
- A damaged Figure 05 initially escaped detection because the new footer repeated a title. The separate title and footer checks now detect it. All 42 chart and table corruptions were caught on both a private layout trial with dummy clocks and the measured pilot. Only measured clocks are reported. The two panels kept 302 SVG elements. The other 42 files in the figure folder stayed byte-identical. See `out/figures-v65` and `out/tables-v65`.
- 81 acceptance commands exited zero in 1680.831 s. The 501 Python checks took 617.443 s including startup. Five restricted comparisons preserved two reports and 120 historical records. The clean offline rehearsal passed 59 steps, including 501 Python tests and 745 MATLAB tests (803.335 s overall). No hosted job ran.

## Traceability

Base `2d40cd262135e69dd26f1ff049f93eba4bd55b39` still awaited review. Selection, testing, analysis and registration source `63ad33a873eea4e33656f465ecdf4c39af5ed4eb`. The title check and regression test were added in `bd91bfa9a9635004c50d0b17a666fa7f74ec59d5`. This revision produced the code archive used by S1, S12 and the clean rehearsal. Commit `e503fee44417421e5af14b0d0aac89a0dc040c18` adds only the four pilot CSVs. The closing commit updates documentation. The measured code ZIP retains the earlier documentation from its source revision. Find its full ID in `out/autopilot/progress.md` or run `git log -1 --format=%H p5-all-rules -- docs/review_v65.md`.

SHA-256 for the private evidence follows. The command file contains every command, output, duration and exit status. The change list covers 75 paths.

- `dist/p1_code_v65.zip` `27b5c2bfbde19d02a206f9f484209f8da84ab214ea246389bc38c3adba3f63f5`
- `dist/T2_v65_S1_local_results.zip` `c535d98f6eb5cf1f0a6481c0ac368444d69100be799d8fe0854d80e49a82796a`
- `dist/T2_v65_S12_local_results.zip` `6d0594080ee6493d9210b6fbb2634bf2e57769cea789dfe95eae8f00acb40b1f`
- `out/ci-r/20261231-165942-541644-JST/repo/dist/T2_v65_S1_local_results.zip` `6c3c05fbabc2ff4444f5d91e54832a6792bb125c84bb362295d314c5794e7e9f`
- `out/autopilot/v65-acceptance.txt` `76876ca153bc741ed773a2af66c4a2b262c42d3698270f703406a1b3903f2ca4`
- `out/autopilot/v65-changed.txt` `3c8bdb17058f25afc6c5df3a9b4ffd2362c5ec53c66c7ba81fb5c6466bbc601a`
- `out/autopilot/v65-summary.json` `c1ff13bdfb95377bc1de0c5556926fc850044efaa2a2361a0ddb2d6a24238263`
