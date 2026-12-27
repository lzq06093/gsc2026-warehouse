# P4-3d review guide for v42

Read [battery rules and hand checks](battery.md) and the [REVIEW decisions](decisions.md). This version adds no stage. Tests use a one-second independent profile, observed assignments and separate MATLAB and Python schedules. Energy-related holds do not change ordinary gate criteria.

## Synthetic and historical checks

The 21 controls include a faulty robot finishing its job after the alert, a floor tie, a one-unit dispatch boundary, odd floor, constrained slots, outages and pre-pick reservation regression. The seeded corpus uses permutation length 100 and seed 20284200+i for energy and fleet choices. Every fifth case has one robot. Every seventeenth starts at floor, every twenty-seventh at full (full takes precedence). Cases with remainder 1 modulo 4 include an all-low group. The remaining mixed histories build on the v41 generator with the same geometry and disruption seeds.

Eight deliberate evidence errors test dropping the active job, starting before high, omitting wait consumption, overfilling the mandatory quota, moving the low event by one second, ending a hold early, altering the charged seconds and deleting an alert. All require the appropriate diagnosis. Program mutations separately cover waiting, rate, capacity, both thresholds, floor timing and override, quota, task retention, dispatch equality and odd floor, return travel, service time, retirement, level order, ID ties and session counts.

## Reproduction

Run each generator in a fresh local output directory. Python reads only the tuning prefix for the pilot. In MATLAB add the tools directory first. The two seeded and two pilot partitions may run separately. For the pilot merge only the files from the two disjoint output directories into the named local collection and reject any duplicate name. The report writer creates a new file and never replaces one.

```text
py -3.13 -B tools/reference_battery.py --batch out/autopilot/v42-seeded.jsonl
addpath('tools')
first = compare_battery('out/autopilot/v42-seeded.jsonl',1:500)
second = compare_battery('out/autopilot/v42-seeded.jsonl',501:1000)
py -3.13 -B tools/reference_battery.py --compare out/autopilot/v42-seeded.jsonl <first>/observed.jsonl <second>/observed.jsonl
py -3.13 -B tools/battery_report.py --prepare out/autopilot/v42-ref
left = check_battery('out/autopilot/v42-ref',1:2:10)
right = check_battery('out/autopilot/v42-ref',2:2:10)
py -3.13 -B tools/battery_report.py --write out/autopilot/v42-ref out/autopilot/v42-actual
```

The ten v38 groups run in both stock and through modes with priority enabled. Each of the four settings uses identical demand. The full-charge histories are compared with all four v38 hashes per group and mode. The 50 tuning records are reused. The pilot does not measure final performance.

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
```
