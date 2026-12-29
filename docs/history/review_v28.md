# P3-3 review guide

This release adds [traffic](../robot_traffic.md) to the warehouse simulation and keeps the previous behaviour by default. S1 is the only stage to run. Preserve the source archive before adding the run log. The package uses synthetic inputs and the existing frozen planner settings.

## MATLAB

Use `python -B tools/run_local.py --stage S1 --exe "<installed MATLAB executable>"` in a fresh local run. Check the complete test list, including the 342 inherited tests and 15 traffic tests. Record the local development result separately from stage completion. Inspect V28_TRAFFIC for each timed warehouse call and V28_PLAN_ROUTE for a single two-stop call. The time limits are 480 seconds for S1 and 400 seconds for the Python suite.

| Case | Events | Jobs | Extra seconds | Invalidations |
|---|---:|---:|---:|---:|
| small-traffic | 34 | 8 | 0 | 0 |
| rejected-traffic | 66 | 16 | 25 | 0 |
| shelves-traffic | 204 | 56 | 180 | 0 |
| busy-traffic | 729 | 232 | 882 | 0 |
| stops | 237 | 66 | 701 | 10 |

The first four cases use the v27 synthetic inputs. The fifth includes five temporary stops. All use B0. Compare each event, job, pallet, report and decoded track. Check all twenty standalone jams, including ring, head-on and doors, in one settlement call per jam. The assignment test checks 100 seeded matrices against MATLAB matchpairs. Further tests exercise interruption, ties, damaged evidence and twenty synthetic schedules with stops.

## Python

The default reference command recomputes the fixture and compares it without writing. Only `--write` regenerates the fixture. For other synthetic inputs use `python -B tools/reference_traffic.py --input A.json --output B.json`. Provide a document with cases and jams arrays. Each case includes name, robots, slotCount, stops and orders in [warehouse format](../warehouse_flow.md). Supplied pallets replace the packing calculation. Each jam needs name, start and goal. Track strings count east, west, north, south and stationary steps with E, W, N, S and dot respectively.

## Acceptance

```
python -B tools/transitions.py
python -B tools/verify_t1.py
python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
python -B tools/recall_report.py --compare dist/T2_v25_S7_local_results.zip
python -B tools/cell_report.py --compare dist/T2_v26_S8_local_results.zip
python -B tools/reference_warehouse.py
python -B tools/reference_traffic.py
```

The S6 and S7 comparisons may read the original inputs for archived evidence only. Retain the previous source and result archives. No real orders enter the new simulation, tests or fixture. The Python suite checks its own reconstruction and the synthetic tracks. Inspect MATLAB evidence separately.
