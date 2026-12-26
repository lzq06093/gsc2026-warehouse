# v39 express carrier review

See [carrier assumptions and clocks](express_cart.md) and [decisions](decisions.md). The new feature defaults to off. The synthetic workflows include direct and diverted requests, a full deck with another trip, overlapping urgent orders, a blocked corridor and a stop during the final step. The separate outbound label failure control is expected to remain manual. It is excluded from the ordinary successful controls.

## Reproduction

Generate `python -B tools/reference_cart.py --batch INPUT` into a fresh external file. In MATLAB add the tools directory, then compare disjoint halves with `compare_cart(INPUT,1:500)` and `compare_cart(INPUT,501:1000)`. Pass both observed files to `python -B tools/reference_cart.py --compare INPUT FIRST SECOND`. For paired local pilots run `python -B tools/cart_report.py --prepare REFS`, then `check_cart(REFS,1:2:10)` and `check_cart(REFS,2:2:10)`. Each folder contains all three variants of its five groups. Use `python -B tools/cart_report.py --compare REFS ODD EVEN`. These controls use only the tuning prefix. Preserve all earlier archives and prior report paths.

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
```
