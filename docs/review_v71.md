# Pallet sequence search | v71

Local branch `p7-pack-search` from `c122d4064813a0e44c41790a06579e69a7f6c0c3`. Only S1 and the local S19 have new computation labels. See [search protocol](experiments_cell.md#s19-pallet-sequence-search), [limitations](limitations.md) and [decisions](decisions.md).

## Acceptance

Use the prerequisites in [v70](review_v70.md). Set `WAREHOUSE_ARCHIVE_PREFIX=1` only for commands 3, 4, 16, 36 and 38. Commands 85 and 86 require the original local evidence. Keep all inputs and generated plans private.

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
python -B tools/reference_ready.py
python -B tools/replay_cell_ci.py --compare
python -B tools/reference_pack_search.py
python -B tools/reference_pack_search.py --s2
python -B tools/search_report.py --compare dist/T2_v71_S19_local_results.zip
```

## Local record | 2027-01-02 JST

Tested source `20549e7edc6e95f6da956830f57eda9e00d74933`. Find the closing commit with `git log -1 --format=%H p7-pack-search -- docs/review_v71.md` or the private progress log. Only this review, the handoff, AI log and pilot tables in the experiment document follow the tested source. The code ZIP retains its source documentation.

### Scope and decisions

The new code is in `src/+rap/{packSearch,searchMove,searchExperiment,searchGroups,stageS19,probeS19}.m`, `tools/compare_pack_search.m` and `tools/{reference_pack_search,audit_pack_search,search_report,verify_pack_search}.py`. See `tests/packSearchTest.m` and the new `pack_search.json` fixture. Other changes cover the launcher, inventories, comparisons, regression tests and documentation. The private list covers all 68 paths changed from v70.

Both implementations derived the two [identifier commitments](experiments_cell.md#two-unopened-groups) from S2 uniqueIds alone and confirmed disjointness. Both groups and the final evaluation remained locked. Only the earlier 50-rank projection was staged for S19. Odd ranks ran M1RS first, even ranks B1B2S first. Each method built its own menu before the 30 and 100 readings. Column zero denotes a search win. Trial zero keeps the frozen plan, including its mu weight. No new REVIEW decision.

Framework `fb74aeca1d133477c`, all 16 prior non-S1 stage manifests, old methods and fixtures, settings, analysis plan, results and six workflow pairs are unchanged. The v69 timing observations remain in place. S19 is local and still unregistered for CI.

### Search checks

- For synthetic i = 1 to 1000, rank 60000 + i gave seed 2027750000 + i. Both methods and caps ran 20 trials each. MATLAB and Python matched all 80000 proposals, 4000 fallbacks and 4000 answers, with maximum ERC difference 4.441e-16. Of these, 44009 were accepted and 15026 exceeded the limit. Search won 2173 times. The fallback won strictly 51 times.
- S19 `c107612e409d45ce2` was COMPLETE in 748.999 s, MATLAB exit 0. The pilot used 50 checkpoints and seed 2027690000 + rank. The independent reference agreed on every acceptance, pallet count, weight and permutation for 20000 trials, every fallback and all 400 selected plans. Maximum ERC gap 3.5527136788e-15. The [pilot tables](experiments_cell.md#s19-pilot-results-on-the-original-tuning-orders) match the supplied means and paired differences within 4.2788e-13, with exact totals, sign counts and strict fallback ranks.
- The separate audit checked inventory, loading, overlap, inherited support, mass, height, caps, ERC and both dominance rules. The 200 starts and 200 fallback choices also match the prior 3 percent S12 table. A separate check reconstructed all direct and indirect blocking relations from carton coordinates. It repriced 8000 synthetic and 600 pilot plans with maximum difference about 1.7764e-15.
- The unchanged v33 sample 1:5:996 matched all 200 histories (77320 events and 13474 jobs). The five protected archive checks matched both reports and all 120 saved traces.

### Faults detected

The clean MATLAB control passed 22 new tests. All 16 altered copies failed at the expected checks without incomplete tests. All 21 Python faults and 29 altered synthetic records were detected. The private index records individual diagnostics. The other faults included using the wrong tolerance, replacing the best on ties, reading the wrong iteration and ignoring disagreement within an S10 repeat. The edited records triggered method order, menu, cap, carton custody, rotation and independent ERC errors. At trials 1, 10 and 20, separate changes to acceptance, counts, ERC, lambda or a sequence each identified the affected field.

| Fault | MATLAB check or witness |
|---|---|
| Reuse a refused sequence or weight | allTrialColumns, rejectedSteps |
| Require strict decrease | tiesAndReadoutTimes, acceptanceWindow |
| Use requested count instead of B1 | effectivePalletBound |
| Skip unused draws or shift the stream | allTrialColumns |
| Let B1B2S change lambda or start from risk columns | lambdaBoundaries, distinctStarts |
| Lose B2 or change tie priority | b2SavesBoth (630), preferFallbackOnTie (146) |
| Insert the block using n | cutAndInsertGaps |
| Sort high-risk boxes by ID | currentHighRiskOrder |

The [hosted history](ci_plan.md#public-v70-results-on-2027-01-02-jst) retains the earlier failed runs and subsequent v70 outcomes. Between two Linux exports the S10 repeat count was 29/30 for the first series and 28/30 for the second, using an unverified second-series diagnostic for comparison only. The first-series b06 failure remains. Both hashes within each pair must agree and `equal` must be true. Across the same two host labels, S14 to S16 matched 360/1080, 275/280 and 205/220 fingerprints. Regression tests caught omission of each of the 20 saved S9 rows, a standard library line reported in place of its project caller and exposed zero-padded identifiers. The value 0.123456 remained readable.

### Acceptance and receipts

Windows MATLAB R2025a (25.1.0.2943329). S1 `c9b09541d68c41061` passed 779 tests including all prior 757, taking 814.493 s total (770.482 s in tests) and 638.435 s in the clean copy. Both met the 60 s allowance over the final v70 run of 851.600 s. The below-normal launcher used logical CPUs 8 to 15 during other host work. Host load varied between runs. Memory and Simulink passed. Both runs lacked Statistics and Machine Learning Toolbox for normcdf. **S1 ERROR**, MATLAB exit 1, launcher exit 0, `local_dev_check=true`, `s1_complete=false`.

All 86 commands exited zero in 1924.826 s. Python 3.13.15 passed 581 tests, including all 563 earlier tests, in 628.609 s with startup. The 20000-proposal replay took 237.980 s. The offline copy passed 60 steps and five archive checks. Hosted v71, new gate runs, E1 to E8 reruns and final evaluation were **not run**. No budget selected and no adoption decision.

Private SHA-256 records

- `dist/p1_code_v71.zip` `ce0a01088fcb830a342832c7a11384ca6d190c3e4e3fe4e32a40dccba077d8cc`
- `dist/T2_v71_S1_local_results.zip` `e233e295f6a40f7429819a3961221d5e3dc399a9614632134034246afe7bf8f3`
- `dist/T2_v71_S19_local_results.zip` `6af1897718a5dd243dfa3d15714c53f9cb61178d6eefcf9823ad60391b81b835`
- `out/ci-r/20270102-101209-117313-JST/repo/dist/T2_v71_S1_local_results.zip` `1464e4d33f7b41903a58ebad4a6b116e72802cab2095763a5ca8c560e39f2fd3`
- `out/autopilot/v71-acceptance.txt` `a70e2cb25cb9b62714c5c1fba81c208eb82ddc27ec84f989510a87102fe8870a`
- `out/autopilot/v71-summary.json` `ee3870c949867a698e93c10e661d958afd5e584f91e92eeaa48f762d62c1aa7d`

See also `v71-changed.txt`, `v71-damage-index.txt`, `v71-metrics.json` and `progress.md` in that directory. The closing review passed 122 focused checks. The reviewer controls dispatch.
