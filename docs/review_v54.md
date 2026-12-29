# Outbound station geometry | v54

This [study](outbound_station_study.md) and [plan](media/outbound_station.svg) compare three unapproved handoff arrangements. The [fixed examples](../tests/fixtures/outbound_study.json) contain pose and time rows. There is no new warehouse option, stage or runtime code. Only the release label, inventory, documentation, fixture and corresponding release checks change. Registering the new fixture changes the S1 digest. No operating-model computation changes.

## Reproduction

Read the six x coordinates from the island map separately for each bank. Subtract their mean. Confirm that the feed address and vehicle stop have different y coordinates. Use the [hand calculations](outbound_station_study.md#reach-calculation) to check the end span, the two nests, the outer deck corner and the deliberately low negative control. For each fixture delay, use the first field as feed x in mm and the next three as A, B and C times in seconds. Also evaluate 350 and 650 mm/s. The independent Python calculation uses the triangular or trapezoidal split. The MATLAB calculation integrates both ramps and the nonnegative remaining distance. Require absolute agreement better than 1e-8 seconds before rounding on the six base rows.

The 1000 synthetic stations use six separate permutations of 1 through 1000 from rap.seededOrder with seeds 25454001 through 25454006. Name the six values at each index a through f. Select the feed by a modulo 6, top by 100 plus b modulo 331, concept by c modulo 3 and yaw by e modulo 2 times 90. A deck target has signed x magnitude 500 plus e modulo 801, negative for even d. Its y is (17 f modulo 1201) minus 600. Its top is 100 plus ((b + 13 d) modulo 1401). Test the direct reach, indexed pick, indexed lift, deck placement and deck lift. The fixture is deterministic. These synthetic point tests do not count as order trials.

Also take a 100 mm grid over both deck rectangles including their edges with tops 100, 150, 430, 480, 750, 1500 and 1550. Check all five transfer stops and all six unreleased feeds at tops 100, 150, 430 and 480. Test both yaw choices on the grid. Compare the independent geometric interval with the Python [posture oracle](../tools/reference_move.py), MATLAB [selected branch](../src/+rap/armPosture.m) and [general inverse](../src/+rap/armInverse.m). Require joint limits, forward error below 1e-7 mm and orientation error below 1e-10 on accepted points. A different principal solution would be counted separately. Compare every keyed row including rejected poses.

The local analysis helpers live under out/autopilot. Run outbound54.py and then outbound54 in a private MATLAB copy with the src folder and helper directory on the path. Compare its CSV with the Python table and inspect the rasterized SVG. These checks are outside S1. Run the two complete v33 random files as an unchanged-history control. No new data collection, external product, measured machine cycle or physical safety approval is implied.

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
