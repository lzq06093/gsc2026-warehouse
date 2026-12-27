# P4 gate-four review guide for v45

The [protocol](exception_gate.md) is fixed before the evaluation. The [options](options.md) list is checked in S1. The [decisions](decisions.md) distinguish verified scanner reductions from explicit quantity edits.

## Offline reproduction

Use new local directories for all trials. The reference comparison takes either a synthetic file or a tuning reference directory followed by the two observed JSONL files produced by MATLAB. All times are JST. Scenario clocks are model seconds.

```text
py -3.13 -B tools/reference_gate4.py --batch out/autopilot/v45-small.jsonl
py -3.13 -B tools/reference_gate4.py --rehearse out/autopilot/v45-pre
addpath('tools')
a = compare_gate4('out/autopilot/v45-small.jsonl',1:2:999)
b = compare_gate4('out/autopilot/v45-small.jsonl',2:2:1000)
c = compare_gate4('out/autopilot/v45-pre',1:2:49)
d = compare_gate4('out/autopilot/v45-pre',2:2:50)
```

The synthetic input source has 20 groups. Each tuning slot r in group k uses a length-50 permutation seeded with 202745000 + 100*k + r. The resulting 1000 jobs include repeated full A executions. The isolated tuning copy has the ordinary staged raw input layout and materializes only the tuning group. Do not include rehearsal histories in the evaluation count.

Both gate-three checks use the v35 ranks and original requests. Run check_gate3_heavy for indices 1 through 20, once disabled and once enabled, in two partitions per configuration. Pass the four directories to the baseline comparison after the retained v36 reference. Index zero is excluded. The resulting certificate is a prerequisite for the only S10 evaluation.

```text
py -3.13 -B tools/reference_gate4.py --baseline out/autopilot/v45-regression.json out/autopilot/v36-ref <four-observation-folders>
```

The frozen launcher is reserved for a single evaluation. Each completed job has its own checkpoint. Budget continuations use the same working copy and retained references. A prior evaluation lock or archive prevents a new launch. The gate aggregates saved results and does not choose new orders. The independent bundle command rebuilds the external controls for verification only. Generate the rank-only reports once with the writer, then use the comparison below. Render the two projections with film_gate4 from the retained exception-media directory into out/film_v45.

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
```
