# Image export and evidence checks | v70

`p6-arm-image` from `942e02a`. [Notes](ci_plan.md#ur20-export-and-graphics-audit), [decisions](decisions.md). Set `WAREHOUSE_ARCHIVE_PREFIX=1` only for commands 3, 4, 16, 36 and 38. See [v69](review_v69.md) for local prerequisites.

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
python -B tools/reference_ready.py
python -B tools/replay_cell_ci.py --compare
```

## Local record | 2027-01-01 to 2027-01-02 02:11 JST

Tested source `5d86298c25139d1db112a93f7462f1d7517950fc`. Prior v70 commits `9431b70cc1e6e28e5d6e67f60e14a69e20910bfb` (UR20) and `a79d0fcfd54ace4305fcbd245464cb2120a98d9c` (S10). Use `git log -1 --format=%H p6-arm-image -- docs/review_v70.md` for the closing documentation commit. Only the review, handoff and AI log follow the tested source.

### Exports and workflow order

- Windows MATLAB R2025a (25.1.0.2943329) and Robotics System Toolbox 25.1 passed all three UR20 paths on 1000 poses, seed 20270106. Largest position difference 4.024901e-7 mm, largest rotation element difference 6.151434e-10. The 1e-6 mm and 1e-9 limits apply unchanged. After show, one visible empty text UIControl, no Table or JavaWrapper. Adding `-noui` changed zero of 1920000 pixels in the two 1600 x 1200 PNGs. The standalone check's [export](ci_plan.md#ur20-export-and-graphics-audit) differed only in timestamps. File `out/arm-20270101-234046-199-JST/ur20_tree.png`, SHA-256 `04b07fc4054bbe49bb3ba1c9506405504a97f1d6ff1a6e16a64fdfffe5727926`.
- The independent [display check](ci_plan.md#simulink-display-check) produced a nonblank 679 x 385 PNG using Simulink 25.1 at `out/display-20270102-004447-750-JST/diagram.png`. Only this mandatory job and S17 start Xvfb before MATLAB. S17 follows the independent S18 and current jobs. The S1 job, UR20 workflow and relative order of all other experiments are unchanged. Of the six workflows only `matlab-smoke` and `experiments` differ from v69. All six template pairs match byte for byte.
- The [supplied run records](ci_plan.md#public-v69-update-on-2027-01-01-jst) show Gate 2 run 53150670316 failed at UR20 export despite passing S7, S8 and all pose checks. Trial 53136205814 failed printing s01. Twelve other S17 summaries matched v48 at displayed precision. All three historical commitments matched. Headless Linux, Xvfb, a fresh S17, GitHub v70 and final evaluation were **not run** here.

### Offline evidence

- Run 53136201986 failed the old first-series S10 digest comparison. Replaying all 15 verified parts covered 50 scenarios and reproduced the verdict including the **b06 failure**. Every within-host pair agreed. Only a08_twoway differed across platforms (29/30). Both Windows series matched 30/30. No second hosted series was supplied. Check the [60 arm clearance values](ci_plan.md#s10-repeat-evidence-and-clearances) at 1e-7 mm and all 18 call positions, including three top-down calls without distances. No supplied archive enters Git.
- S7, S8 and S13 differences peaked at 0, 5.6844e-14 and 1.1369e-13. S14 to S16 had zero numerical differences outside timings. Equal trace counts were 360/1080, 276/280 and 214/220. Substitution of the negotiation clock alone reproduced all 720 differing S14 hashes. On one platform allow unequal hashes only for S14 oneway or twoway if this measured clock differs. The precise cause for S15 and S16 remains unconfirmed. See [the audit](ci_plan.md#audit-of-other-platform-sensitive-records).
- Three hand checks. A 1e-6 change to a segment length exceeds 1e-9 by 1000 times. A 1e-6 mm clearance change exceeds 1e-7 mm tenfold. Removing the initial top-down call with no arm distances changes the next ordinal from 2 to 1, which fails even when all four distances agree.
- The 230 negative checks cover 19 initial code faults, 25 S10/S8 faults, 21 display or trace changes, 57 S13 edits, 93 S10/S8 data edits and 15 workflow edits. Examples include lost `-noui`, wrong columns, a 26-checkpoint S7 claim, a false condition, a visible directory, unmasked IDs, lost decimals, invalid repeat pairs, changed clearances, bad display order and ignored job failures.

### Local acceptance and private evidence

All 83 commands returned zero in 2329.929 s. All 563 Python tests passed, including the original 546. Each clean rehearsal completed 60 local steps and verified five historical outcomes. The five protected prefix commands matched prior reports and 120 archived traces. MATLAB and Python matched 1000 pairs (79074 events, 11309 jobs), 6000 clock decisions and 200 v33 cases 1:5:996 (77320 events, 13474 jobs). Seeds 202749500+i, 202751000+i and 2027660000+i for i=1..1000.

S1 `cde87f16f386c9321` passed the same 757 tests in each run. Before the supplements, the main run took 906.458 s and its clean copy 913.988 s. The final clean run took 851.6 s (810.408 s in tests). Memory and Simulink passed. All three S1 runs returned **ERROR** because `normcdf` needs the missing Statistics and Machine Learning Toolbox. MATLAB exited 1 and the launcher 0. `local_dev_check=true`, `s1_complete=false`. The v69 S1 timing reference, all 17 calculation versions, settings, results and existing fixtures are unchanged.

Final tested files under `out/ci-r/20270102-005836-940055-JST/repo/dist/`

- `p1_code_v70.zip` SHA-256 `432a13faefae4c8360d082fa5b74caee0bc26b187e7c4cae86c48e818819dbda`
- `T2_v70_S1_local_results.zip` SHA-256 `8b3dcfd1ff02ff895e77b416a6eb218438144bb0c34f0c672efdd0e17a916a1a`

The primary dist retains the first code ZIP (SHA-256 `512f9992d2e37c637a199e87bbb42f1aee0257734e9b39222032d2b983fd34da`) and S1 result (`2c00b874ad5a0820229f71ca2629e0f251d28c33dffcddbe1682f2fd5809cc03`). Its clean copy at `out/ci-r/20270102-000916-969845-JST/repo/dist/` used that same code ZIP. Its own S1 result has SHA-256 `891def51212a28b23ed3f4b136b3c9c54cfcc9834d48bcc50e8f96cd2b53e7ff`.

Under `out/autopilot/` see `v70-changed.txt` (53 paths), `v70-acceptance.txt`, `v70-damage-index.txt`, `v70-hosted-replay.json`, `v70-traces.json` and `v70-summary.json` (SHA-256 `350d892b5a8b82151025a5fdd79f4977816228c26e31a94ba9a7cf6035f5d393`). Independent review pending.
