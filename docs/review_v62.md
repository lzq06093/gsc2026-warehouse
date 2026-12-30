# Revised E3 and E4 pilot comparisons | v62

These changes followed earlier observations from the ten tuning warehouses and the two-table rebuild. They were made before examining any final order. The [analysis plan](analysis_plan.md) and [decision record](decisions.md) state the amended estimands and the undecided interval method. Use the [cell](experiments_cell.md) and [warehouse](experiments_flow.md) notes for controls and hand calculations.

The independent reference uses the original S13 sample of 100 cases selected with seed 20274681. Recompute with `python -B tools/reference_ample.py --export out/autopilot/v62-ample-reference` and a fresh directory. For synthetic controls, generate 1000 cases with `--batch`, run `compare_ample` on disjoint sets covering 1 to 1000, and pass the input followed by both observed files to `--compare`. The seed is 2027620000 plus index for geometry and 2027622000 plus index for requests. No S14 run is needed.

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
```

## Results | pilot

Both changes were made after observing tuning outcomes. No final observation informed selection. Local repair was faster in the 24 completed lower-tier pairs against ample storage. The other 25 available lower requests required staff for that baseline. Staff time is unknown. This conditional comparison cannot establish a benefit on all requests.

| Check | Local evidence |
|---|---|
| E3 primary, two-way minus fixed | Design 5 first, six positions, -9.03 s. Design 10, three positions, -123.77 s. Each used ten warehouse means of three arrivals and 97.5% intervals. |
| E3 secondary, minus one-way | +6.10 and -58.20 s in the same order. All interval methods are retained. |
| E4 lower, local minus ample | -353.50 s on 24 of 49. Handoffs 0 and 25. |
| E4 lower, local minus two tables | -389.20 s on 22 of 49. Handoffs 0 and 27. |
| E4 all six classes | 297 available. Local paired with ample 129 and with two tables 73. Local and restore each had 0 handoffs, ample 168 and two tables 224. |
| Two automatic rebuilds | 60 matched. Ample used fewer moves in 16, equal in 44, more in 0. Total reduction 39 transports. |
| S13 | cf54d53ee36e4a3eb, 50 of 50 tuning jobs, 2620.77 s. One launch. 100 independent matched cases and 1188 full trace audits. |
| Synthetic repairs | Eight fixtures, then 1000 matched inputs and 4000 policy records. 4487 ample moves and 77 handoffs in each rebuild. No extra moves in 923 comparable cases. |
| Synthetic tables | 100 panels, 1000 warehouse means, 600 paired summaries, 4800 rows. Maximum difference 4.27e-13 or less. |
| History | 1040 of 1040 v33 cases matched. 391753 events, 68647 jobs. |
| S1 | c3833bbcdd1a2a726, 688 of 688 tests in 886.5476321 s, 929.806 s overall. Includes all 676 prior cases. |
| Readback | Twelve 3000 by 1900 rasters and SVGs, 300 visible checks, 20 README and pilot claims, five tables. Maximum data error below 4e-12. |
| Acceptance | All 75 commands exited zero in 1519.971 s. All 453 Python tests passed. |
| Offline rehearsal | 56 steps, nine historical source snapshots, five preserved outcomes, 688 S1 tests. |

The two successful rebuild sets differ. Only ample finished 69 cases. Only two tables finished 13, all involving an ample handoff during refill. Neither finished 155. Four-way bars use 18 shared lower cases. Figure 01 puts outbound at the top. Figure 06 leads with 2, 3, 4 and 6 slots. Figure 07 shows four methods. Figures and tables are under `out/figures-v62` and `out/tables-v62`. Table-only stress controls use seed 2027624000 plus panel index.

## Faults and decisions

The MATLAB trace changes produced, in order, `Access move in ample storage`, `Ample unload order`, `Duration mismatch`, `Unexpected extraction`, `Outside buffer`, `Unstable transfer`, `Missing acquisition or release` and `Incomplete disposition`. Python rejected a shift, two unload errors, a wrong return, unstable deposit, deck mismatch and unknown table. All 23 MATLAB and 18 Python program variations were detected. Four further changes to MATLAB output and seven changes to Python checks were detected. Each one-bit change to a force receipt gave `Force replay differs`.

Each chart trial caught 17 defects. Wrong vertical order and reversed lanes failed the floor checks. Heading and slot order failed the supply checks. The missing fourth label failed the displayed counts. The twelve CSV errors each identified the affected number or label, column and row, including design, sample size, coverage, role, handoffs and conditional effects. Detailed mappings are in the local receipt.

Input 155 exposed a lost quarter-turn in Python. Two tests reproduced it. Storing the explicit angle changed only that field in cases 155, 267 and 466. The full bank ran again. The independent tuning sample matched its first copy byte for byte.

REVIEW the [force check](experiments_cell.md). The initial report stopped on 19 unequal binary residuals at rank 28. At 16 and eight computation threads the separate replays matched their respective 2357-row vectors bit for bit. All 59 deletions on that pallet agreed with rational equilibrium. The largest absolute change was 5.70e-17 or less. No decision or old trajectory changed. The former CSV reproduced byte for byte. Preserve both private force files alongside the sample.

The first S1 ran all 688 tests but lacked time for the Simulink probe before the reserve. The repeat used the identical ZIP and budgets on less busy processors. Simulink passed. Both the repeat and the clean rehearsal passed the local development check. The missing Statistics and Machine Learning Toolbox left normcdf unavailable. MATLAB returned 1 and S1 remained ERROR with s1_complete false. The launcher returned zero. S14, official validation, remote work and final evaluation were not run.

## Local receipts

Tested computation `4159db49b84d7d864a7ae738d29349afe9956124`. The [pilot CSV](../results/p5_e4_ample_pilot.csv) and reporting revision `0aa7f9d12f8395842a5988a978fbd0d73888f199` add force evidence checks and documentation. The rehearsal package differs from the stage package only in three tool files and three documents. All files in the stage manifests and all calculation identifiers agree. Resolve the final evidence commit with `git log -1 --format=%H p5-fair-baselines -- docs/review_v62.md`. Changes include the optional full rebuild, reference and replay, analysis plan, figures, tables, CI snapshots, controls and registration.

- `dist/p1_code_v62.zip` SHA-256 `17d5ab1f6aa60e83ee99c5ee4d8dbe96084d97a7e6fc495583218edc8c98c434`
- `dist/T2_v62_S1_local_results.zip` SHA-256 `bfa32896e485ad36aaa1275585f627921ef8f47319cabb9bf11cadd6828c2fc4`
- `dist/T2_v62_S13_local_results.zip` SHA-256 `8bdb92d9428e44abca1b074ba31c1286333905f42fe2eed55c784c6aeb679e1d`
- `out/autopilot/v62-s1-first/T2_v62_S1_local_results.zip` SHA-256 `74981adc36adfcfba8fa47562f269846cce5b49f6619b96ac623cb66f91d9a03`
- `out/autopilot/v62-acceptance.txt` SHA-256 `a824a6e5da2c1fd7344685def135a655358ddd235a57896a93c83e7bf906fb87`
- `out/autopilot/v62-changed.txt` SHA-256 `64f72a2c3f5cef28cadfac898aac2caa2733a4cdb96a46f32bc9c89928253c08`
- `out/autopilot/v62-summary.json` SHA-256 `9c0f178f4f4161fde5cec3e8dfd96ce12a43ae066e8518c0ed992ed32a839387`
