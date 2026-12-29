# Inbound station geometry | v55

The [study](inbound_station_study.md) and [plan](media/inbound_station.svg) compare a literal datum, raised base and height control. The [examples](../tests/fixtures/inbound_study.json) give 16 point rows and six time rows. No dispatch code, operating layout, clock, gate or arm selection changes. E1 at U2 is a counterfactual UR20 check. The active large arm remains outside this calculation.

## Reproduction

Obtain both incoming deck centres, queue centres, base XY and the physical express centre from the map functions. See the [examples by hand](inbound_station_study.md#why-the-corner-matters). For the three local decks take a 13 by 9 edge-inclusive grid, x from -600 to 600 and y from -400 to 400 in steps of 100 relative to each centre. Use tops 100, 430, 750, 1000, 1200 and 1500. On each belt test 700, 1000 and 1300 along its axis at tops 100 and 430. Check the opposite dock from U1 at 100, 1000 and 1500. These 2121 sites are tested for each of three assumptions, both yaws and both touch and approach. C also checks an ideal belt top of 1000 for comparison. The fixed belt recommendation uses B.

For 1000 synthetic triples take six permutations of the integers 1 through 1000 with seeds 25555001 through 25555006, from the project seeded order. Call the six entries at the same index a through f. Use residue modulo the stated positive divisor. Choose U1 for even a and U2 for odd a. The top is 100 + ((3f + d) mod 1401). Add offsets ((13b mod 1201) - 600, (17c mod 801) - 400) to the door's relative pallet centre. The belt distance is 700 for even d and 1300 for odd d, with top 100 + (f mod 331). Always use the right door for the hypothetical E1 point. Add offsets ((7e mod 1201) - 600, (29b mod 801) - 400) to its relative centre and use the same top as the pallet. Pick A, B or C by c modulo 3 starting at zero. Yaw is 90 times e modulo 2, with the modulo applied before multiplication. Probe touch and a 50 mm lift. These are station probes, separate from the warehouse regressions.

The CSV stores top relative to a common 1200 mm reference mount. Encode A as h + 1200, B as h and C as 1000, then add the approach offset. The physical flange above the base is encoded top + 250 - 1200. Each row records the group, index, relative x and y, encoded top, yaw and reach flag. Group is 100 times the site family plus 10 times the one-based design plus the lift flag. Families 1 through 5 are the three decks, belts and opposite dock. Families 6 through 8 are the random pallet, belt and dock.

Use the two local helpers inbound55.py and inbound55.m under out/autopilot. Python checks the radial interval against [reference_move](../tools/reference_move.py) with a forward position check. MATLAB derives its own rows from the map, checks the selected [vertical branch](../src/+rap/armPosture.m), compares the [general inverse](../src/+rap/armInverse.m) and verifies the full forward transform, with position error below 1e-7 mm and rotation error below 1e-10 on the selected branch. Count other solutions separately. Check each time by the piecewise formula and a separate acceleration-area integral to 1e-9 s. The full keyed tables must agree including rejected rows. The checks, drawing inspection and two full v33 histories are separate from S1.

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
