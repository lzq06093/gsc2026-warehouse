# P4-2 review guide for v41

This version adds optional [equipment interruptions and closures](faults.md) without a new stage. Read the [decision record](decisions.md) for REVIEW items, including retirement, incomplete carrier motion, the shared lift, manual clearing of rack inputs and cancellation of provisional sorting. The three hand checks in the equipment guide have fixed expectations in both languages.

## Reproducible synthetic evidence

The 29 controls include interrupted pickups, simultaneous interruptions, late recovery after withdrawal, heavy-only routing, edits, closures, extraction, staff transfer, sub-threshold repair and the exact boundary. In particular, control 29 distinguishes retiring E1 from simply hiding it. The original S9 conditions are never replaced with disruption-specific outcomes.

In a clean local copy generate the following two new files. Run the MATLAB commands from the repository root. The generator refuses to overwrite files. Compare all emitted observations, including the control choices and corresponding reference traces.

```text
py -3.13 -B tools/reference_faults.py --batch out/autopilot/v41-seeded.jsonl
py -3.13 -B tools/reference_faults.py --sweep --batch out/autopilot/v41-seeded-sweep.jsonl
addpath('tools')
first = compare_faults('out/autopilot/v41-seeded.jsonl',1:750)
last = compare_faults('out/autopilot/v41-seeded.jsonl',751:1500)
cells = compare_faults('out/autopilot/v41-seeded-sweep.jsonl',1:176)
py -3.13 -B tools/reference_faults.py --compare out/autopilot/v41-seeded.jsonl <first>/observed.jsonl <last>/observed.jsonl
py -3.13 -B tools/reference_faults.py --sweep --compare out/autopilot/v41-seeded-sweep.jsonl <cells>/observed.jsonl
```

Case i uses a seeded permutation of 400 with seed 20284100+i. Plan labels use 20283900+i. Equipment types rotate through twelve modes. Durations include 599, 600, 601 and infinity. Every fourth case adds a simultaneous R5 failure. Two out of three include a closure, every fifth has a withdrawal, every eleventh a due-date change, every seventh a label fault and every eighth a legacy stop. Cases with remainder 1 modulo 3 add a recall. The separate sweep approaches each of 176 walkable cells from a real home by directed steps. The test robot then stops for 90 s and two orders arrive. The check requires shipment and zero staff holds on every sweep.

## Negative tests

The MATLAB suite damages a receipt or a track at a time. Individually expected diagnoses in order are unpicked task retained, entry into closure, rescue clock or cause at 599, split prefix, manual transfer duration, restart delay, retirement time, terminal locations, failed lane admission, rescue clock or cause for the wrong reason, completion during outage and lost reserved destination.

In isolated Python module copies, 23 source mutations were detected. Fixture mismatches caught failure to retire, restart time, manual count, reason, closure mask, abandoned carrier, downtime, pre-pick assignment, pickup already in progress, repair tie, intake diversion, transfer duration, sealed prefix, suffix order, paused work, lift interruption, accepting work while down and missing replan. Invalid runs caught an early call, omitted hold, lost inbound queue entry, omitted rack service, omitted manual recall and omitted carrier release. The first controls did not catch a missing permanent E1 retirement flag. Control 29 adds a later urgent arrival, which detects it.

## Acceptance commands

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
```
