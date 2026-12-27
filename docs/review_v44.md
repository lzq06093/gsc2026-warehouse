# P4-4 review guide for v44

No new stage. The [progress argument](progress_argument.md) details definitions, hand checks, proofs and counterexamples. The [decision log](decisions.md) records the recovery rationale written before the rule change. The recovery requires fault processing and two saturated foreign windows. Default histories and the prior gate reports remain locked.

## Search design

- Use offset 202844000 plus 100000 times the zero-based family number in mixed, tight, blocked, recall, low, opposed, large order. Add the one-based case number and use the seeded permutation. Target counts are 10000, 3000, 3000, 2000, 1000, 1000, 200. First time 200 per family. Retain previous failures separately. Never add repeated preflights to search coverage.
- Mixed runs vary express use, priority, heavy handling, stops, faults, closures, supply, labels, charge, edits, requests and oversize transfers. Tight runs use all seven robots, 8 or 16 simultaneous cartons and the same number of slots with exact island-eight demand. Blocked runs alternate crossings, transfer cells and sorting doorways under a concurrent closure. Recall runs request a strict majority or the whole order in one second. Low runs start the entire fleet near reserve. Opposed runs combine cross-lane demand with a separate reciprocal cell probe.
- Each large pilot uses five consecutive tuning ranks in 1 through 50. Groups repeat with different arrivals and conditions. This release makes no final evaluation claim.
- From the top 20 per family by decreasing gap and increasing index, try 200 changes. Step seed equals the case seed plus 4000000 plus step. Cycle through a stop, a recall and an arrival. Retain strict increases only. Every attempt has an individual receipt. An attempted edit can hit an existing bound or reproduce a previous trial.
- Rank the entire search by decreasing quiet time, then family, index and step. Take the first 200 distinct inputs and another 2000 base cases stratified as 600, 300, 300, 300, 245, 250 and 5. Control selection adds 70000 to each family offset. Compare complete histories including physical locations, jobs, poses, negotiations, reports, routes, progress snapshots and oversize movements. Preserve raw clocks locally.
- The pre-repair sample used the previous assignment rule. The reducer iterates through requests, interruptions, edits, auxiliary cargo, orders and boxes, stopping at a deletion fixed point. Reproduction of the historical failure requires the old rule. The reduced fixture retains the historical blocked heads and is rerun with the corrected rule in both languages.

## Reproduction

Use new local output locations. Preserve the historical search inputs and use only a verified tuning prefix for the large pilot. Run the two MATLAB jobs in isolated staged copies with the normal input path and a verified raw file. Merge their observations by unique number, require all 2200, and use the writer once. The comparison reads all step receipts and reconstructs the panel without launching another search.

```text
py -3.13 -B tools/stall_search.py sample out/autopilot/v44-set2
py -3.13 -B tools/stall_search.py remainder out/autopilot/v44-set2
py -3.13 -B tools/stall_hunt.py out/autopilot/v44-set2 out/autopilot/v44-directed2
py -3.13 -B tools/stall_panel.py out/autopilot/v44-set2 out/autopilot/v44-directed2 out/autopilot/v44-selected2.jsonl
addpath('tools')
a = compare_stall('out/autopilot/v44-selected2.jsonl',1:2:2200)
b = compare_stall('out/autopilot/v44-selected2.jsonl',2:2:2200)
python -B tools/stall_report.py --write out/autopilot/v44-set2 out/autopilot/v44-directed2 out/autopilot/v44-selected2.jsonl out/autopilot/v44-observed.jsonl
```

## Acceptance

Run locally with the retained evidence. Only compare earlier stage archives. Do not launch another gate evaluation.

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
```
