# P4-1 review guide for v43

The [supply methods](supply_order.md) leave physical packing and the frozen selection criteria untouched. The [decision record](decisions.md) covers timing conventions and the scope of the static comparison. This release adds no stage. No new gate is evaluated.

## Independent trials

- The 20 window controls include three to six members, upper placements, mixed feature runs, interrupted scans and an arm occupied when the plan changes. Four separate enumeration fixtures cover 270 static schedules.
- Synthetic triplet i uses permutation length 200 at 20284300+i. Every fourth triplet uses v41 case 3 times (i/4 - 1) + 1 with a recall and a fresh energy vector. Other cases include early and delayed order notices, one to seven ordinary vehicles and a two-order mix with a heavy lane, due change, rack interruption and closure. All three policies receive the same exogenous inputs. Short-window and full-warehouse checks are different workloads.
- For small warehouse i, use 3 + mod(i-1,4) members and 1 + mod(i-1,3) vehicles. Heights and arrivals use seeds 20286300+i and 20286600+i. The known time is 800. Confirm one pallet, different islands and physical loading through a single lane. Every feasible static permutation runs to departure, followed by both adaptive policies. Python runs from time zero and MATLAB copies the common stored state at the order boundary.
- For the pilot, retain the same priority-on demand as v38, both arrival modes and all ten tuning groups. Report last placement, occupied lane idle time, empty travel and computation per decision. Fixed histories must retain all 80 earlier hashes. No selection or threshold is chosen from pilot performance.

## Reproduction

Run the generators with new output paths. In MATLAB add the tools directory. The small partitions balance both short and long permutations. Merge their observed lines once, reject duplicate case numbers, and merge the two pilot directories by unique filename. All four paths for the report command are local. The writer refuses to replace an existing report.

```text
py -3.13 -B tools/reference_supply.py --batch out/autopilot/v43-seeded.jsonl
py -3.13 -B tools/reference_supply_small.py --batch out/autopilot/v43-small.jsonl
py -3.13 -B tools/supply_report.py --prepare out/autopilot/v43-ref
addpath('tools')
a = compare_supply('out/autopilot/v43-seeded.jsonl',1:500)
b = compare_supply('out/autopilot/v43-seeded.jsonl',501:1000)
c = compare_supply_small('out/autopilot/v43-small.jsonl',1:100)
d = compare_supply_small('out/autopilot/v43-small.jsonl',101:200)
e = check_supply('out/autopilot/v43-ref',1:2:10)
f = check_supply('out/autopilot/v43-ref',2:2:10)
py -3.13 -B tools/reference_supply.py --compare out/autopilot/v43-seeded.jsonl <a>/observed.jsonl <b>/observed.jsonl
py -3.13 -B tools/reference_supply_small.py --compare out/autopilot/v43-small.jsonl <c>/observed.jsonl <d>/observed.jsonl
py -3.13 -B tools/supply_report.py --write out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
```

## Negative tests

The independent replay rejects inverted supports, excess rounds, an altered forecast position, a missing original, unaccounted rack service, a repeated question, an incorrect arrival reply, a false winning cost and a changed pose. The conveyor test also prices three same-island retrievals and forces a third item to wait behind a full two-position output.

Source mutations in isolated Python modules cover inverted precedence, shortened window, score scaling, lexicographic ties, parallel island service, output capacity, FIFO release, simultaneous reuse of a vehicle, empty travel, pickup duration, arm completion, directed distance, shortlist size, original inclusion, repeat questions, round limit, feedback, ID ties, booked movement, known deliveries, other-lane reservations, current scan, repeated decisions and drop duration. Other-lane and residual arm work required targeted cases. The first controls exposed that reservations were being inspected after cleanup. The corrected observation precedes cleanup. No pilot outcomes were used to design rules.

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
python -B tools/reference_battery.py
python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
python -B tools/reference_supply.py
python -B tools/reference_supply_small.py
python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
```
