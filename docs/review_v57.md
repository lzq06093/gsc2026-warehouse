# Warehouse capacity | v57 pilot

The [pilot design](capacity_pilot.md) specifies the panel, endpoint contrasts, service assumptions, hand checks and local replay. The first 50 tuning ranks are the only non-synthetic input. Only the existing, authenticated numeric pilot manifest is staged in the private MATLAB copies. No new stage, gate, equipment allocation or dispatch policy is introduced.

## Checks

- Run the [MATLAB suite](../tests/capacityTest.m) on the four [examples](../tests/fixtures/capacity.json). The second stock trace also exercises the independent [failure tests](../tools/verify_capacity.py). The earlier timing controls remain registered.
- Use 1000 synthetic five-order warehouses. Case i has seed 2027570000 + i. The first three values of a seeded permutation of 512 select fleet size, width and rack time by residues modulo 5, 5 and 6, respectively. Even indices have stock before notice. With seed plus 30 take another permutation. Consume one entry per order for 1 plus residue modulo 3 cartons. Each carton consumes four entries. Take residues modulo 101, 61, 121 and 6, then add 500, 340, 100 and 2 for length, width and height in mm and mass in kg.
- Compare every keyed run. Reconstruct usable addresses, service and custody clocks, per-island counts, robot assignment intervals, loads, departure clocks, signed differences and paired eligibility from the inputs and trace. Compare all events, jobs, tracks, decks, arrivals, workload, requests and lane assignments with the Python engine. The observer reads no route or placement choices from the independent engine. Compare both original v33 warehouse collections as a separate regression.
- Run local S1, then the fixed tuning panel using compare_capacity and reference_capacity. The independent Python implementation supplies a rack service duration in its explicit fixed-supply input. The default clock remains unchanged. In MATLAB only the local duration changes and all normal audits remain in force.
- Keep every accepted plan and matched arrival order fixed within a group. Compare the ten ordinary reference histories to S16. Inspect the [report builder](../tools/capacity_report.py) and read the saved drawing at full size before completion. All numerical findings remain pilot.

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
```
