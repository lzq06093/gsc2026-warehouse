# Unconditional transport count and flexible rebuilding | v64

Amendment 3 follows the v62 tuning pilot. No final orders entered the analysis. See [policy and hand examples](experiments_cell.md), [paired samples](analysis_plan.md), [limitations](limitations.md) and [decisions](decisions.md). A bound on transports gives no bound on seconds.

In a fresh private folder generate 1000 synthetic requests with `reference_free.py --batch`. Run `compare_free(file,1:500)` and `compare_free(file,501:1000)` in MATLAB. Pass the input and both observed JSONL files to `reference_free.py --compare`. Use the existing v62 receipt and the independent tuning export described in the cell guide.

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
```

## Outcomes

**Pilot only.** Local used 4,212 moves against a full rebuild minimum of 15,484. The only tie was the triple at tuning rank 38. Both counts were 57. Time is local minus rebuildFree for automatic pairs. The move difference is charged local minus 2n - r for every available request. Signs count requests below, at and above the bound. No local handoff occurred. Stops give count, phase and final refusal.

| Request | All | Time pairs | Local stops | Free stops | Mean time difference (s) | Median time difference (s) | Mean move difference | Signs |
|---|---|---|---|---|---|---|---|---|
| lower | 49 | 32 | 0 | 17 refill/place | -325.902334 | -338.643980 | -29.306122 | 49 / 0 / 0 |
| middle | 49 | 24 | 0 | 25 refill/place | -567.910707 | -539.227277 | -48.571429 | 49 / 0 / 0 |
| upper | 49 | 32 | 0 | 17 refill/place | -590.005313 | -608.290921 | -46.448980 | 49 / 0 / 0 |
| pair | 50 | 26 | 0 | 24 refill/place | -386.874311 | -387.750870 | -37.240000 | 50 / 0 / 0 |
| triple | 50 | 24 | 0 | 26 refill/place | -336.381628 | -353.261517 | -29.000000 | 49 / 1 / 0 |
| batch | 50 | 27 | 0 | 23 refill/place | -424.380488 | -439.814733 | -37.360000 | 50 / 0 / 0 |
| all | 297 | 165 | 0 | 132 refill/place | -439.570097 | -424.852226 | -37.952862 | 296 / 1 / 0 |

Both lower-tier comparisons use 97.5% intervals for nominal 95% family coverage. Other classes are exploratory. See [intervals, both references and all stops](experiments_cell.md#v64-tuning-results--pilot) and [the CSV](../results/p5_e4_free_pilot.csv).

Free retained all 142 distinct successes of the two earlier rebuilds and completed 23 more requests. All 165 successes used exactly 2n - r moves. All 132 handoffs occurred at B0 placement. Unload handoffs fell to zero. B0 does not check arm access. Layout failures cannot all be credited to local. The ideal store has no service delay. Staff time is unknown.

Ample had 140 unload pick, 15 refill place and 13 refill approach stops. The v62 checkpoints and CSV were reused. The three common plans matched exactly in 891 comparisons, including actions and segments. All 2,357 removal records including residuals matched. The Python reference verified 18,608 free trials, including 4,133 refusals. The peak absolute clock difference was 3.41e-13 s. All 13 reference summaries matched.

## Verification

- Synthetic. The 1000-request bank used eight fixed controls, then seeds 2027640000 and 2027642000 plus index. Another 128 wide decks used 2027646000 and 2027647000 plus index. All 1128 agreed, with 29 local and 160 free handoffs retained. The two MATLAB passes produced byte-identical records. The 1040 v33 controls matched all 391753 events and 68647 trips.
- Faults. Attempting a buried lift gave `rap:FreeCovered`. Using 2n gave `test:MoveBound`. Dropping local handoffs gave `test:RetainAll`. Ignoring a pending lower overlap gave `rap:FreeSupport`. Python reported covered unload, full rebuild lower bound, retain all and missing lower target. All 24 MATLAB and 21 Python changes were detected. Eleven mock port sequences agreed, including success on pose eight. See the summary for each error.
- Corrections. Corrected a test conflating one return target with eight storage poses. B0 put two survivors side by side. Retained this order control and added stacked targets. Checking all trials before priority now diagnoses blocked attempts after the last eligible refusal. Scheduling stayed unchanged. All 67 focused MATLAB and 75 Python tests passed.
- Figures. Fixed midpoint label rounding only. Checks rejected 39 injected faults on each of the synthetic and pilot panels. See `out/figures-v64` for 12 plots and 28 E4 rows, and `out/tables-v64` for seven tables and guides.
- S1 `c91de520ff3a3fad1`. All 725 tests including the original 705 passed in 803.982 s. Overall 839.921 s. Both clean runs passed 725 in 820.423 and 816.601 s overall. Simulink passed each time. Missing Statistics and Machine Learning Toolbox left normcdf unavailable. S1 status ERROR, local_dev_check true, s1_complete false. MATLAB exit 1, launcher exit 0.
- S13 `cb5a8cc67c33ed8bf`. One local tuning run, 50 fresh probes in 3674.081 s overall. MATLAB R2025a and Python 3.13. The 79 commands exited zero in 1641.876 s. The clean rehearsal passed 58 commands, 10 source checks and five archived assessments. All 485 Python tests passed in both clean runs and in acceptance. The restricted historical checks matched both earlier reports and 120 warehouse histories.
- No other stage, final evaluation, hosted check or external delivery was run. The interval choice remains open. Await independent review.

## Receipts

Initial source `579dae54b7dde07156380fd1601fda38fa8d1ae5`. Diagnostic and test revision `5e92c4f58644d07a2f9f3166a7270af14ebaf32a` produced both ZIP results. Commit `2885404721b81dd8a35360b5e336d083cf891266` adds only the pilot CSV. The first clean run found two stale Python checks in 485 tests. Revision `d7a499eabc720c8a682f09bbfdbe45742ad9f5f8` added compare_free to the tool list and pinned the new S1 registration. The v63 hash check remains. Revision `6ef0b81976dda4f66e22485aa3f46b1719a92332` distinguishes 296 requests from 11,272 saved moves. Neither edit changed MATLAB or reran S13. Obtain the closing commit with `git log -1 --format=%H p5-rebuild-bound -- docs/review_v64.md`. Its full ID is in `out/autopilot/progress.md`. See the file list for the calculation, reporting, test and documentation changes.

SHA-256 digests of the private receipts follow.

- `dist/p1_code_v64.zip` `089222204ae2e9f6c70663cf017fb1e96023f5f92894ca1a7b1551781da8f7d3`
- `dist/T2_v64_S1_local_results.zip` `ce3fdc0b26df0dd2180e080971960bdd4bc00020b6e55a523816561378f059f8`
- `dist/T2_v64_S13_local_results.zip` `d13fe8d95381bc09fe8fb05d048909559dcf4ece72aadd5a0bfc392d7c1d7f23`
- Intermediate clean `p1_code_v64.zip` under `out/ci-r/20261231-081919-528696-JST/repo/dist` `e4954e4ae452d6f3f8bbacdedbcd1c1eeab422e517a953dbd7d5e250367645f4`
- Intermediate clean `T2_v64_S1_local_results.zip` `a22417d3e531e98a60cc6076243958d0108a9c9de5b9e94aae1898bb595f89fd`
- Final clean `p1_code_v64.zip` beside the next receipt `23137af880ed3b3a215fcd725b9f4143654aa16f4f7ca6631a0bbcd207131d39`
- `out/ci-r/20261231-084832-048596-JST/repo/dist/T2_v64_S1_local_results.zip` `3145a5b8918e951953acb757671cbd166c8e79759bcd7b2c001a03d5236d985e`
- `out/autopilot/v64-acceptance.txt` `2a11e93acdcb71b7aaeb1c4695a824b928856f5a6596f588cccf411429dbb39a`
- `out/autopilot/v64-changed.txt` `8065f4bd03fcc20959e5629dae115187084c18a5b953b1a99a583d89e3ce450d`
- `out/autopilot/v64-summary.json` `e311c7f5126d50403200eb091fed236179dfe801c6da93366a37916f9d593c00`
