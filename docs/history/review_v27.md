# P3-1 and P3-2 review guide

This release adds the [warehouse flow](../warehouse_flow.md) as a synthetic S1 suite. The public entry point is `rap.runWarehouse`. There is no additional stage. All prior stage calculations are retained. No recall request enters this model.

## Reproduce the cases

From the repository root use `python -B tools/reference_warehouse.py` to recompute the fixture without writing. Only `--write` replaces the fixture. For other synthetic orders use `python -B tools/reference_warehouse.py --input A.json --output B.json`. Each case needs name, robots, slotCount and orders. Each order has orderId, knownS, dueS and rows of length, width, height, mass and arrival second in boxes. A supplied pallets array lists palletId and one-based original box indices in placement order. It bypasses packing. The command also accepts an array of cases or a document containing cases.

| Case | Robots | Boxes | Events | Jobs | Final second |
|---|---:|---:|---:|---:|---:|
| small | 1 | 6 | 34 | 8 | 1800 |
| rejected | 2 | 14 | 68 | 17 | 1800 |
| shelves | 3 | 40 | 204 | 56 | 3600 |
| busy | 5 | 120 | 733 | 234 | 3600 |

In small the first arrival is at second 10. Twelve steps and pickup put the box on R1 at second 30. Fourteen more steps and drop deliver it to S11-11-2 at second 52. In rejected five boxes go to HOLD and K2C has no shipment. Shelves limits storage to eight positions and includes 24 direct supplies. Busy overlaps three orders. Schedule seeds are 20270127 and 20270128 for the last two cases.

## MATLAB evidence

Preserve the v27 code ZIP. Use `python -B tools/run_local.py --stage S1 --exe "<installed MATLAB executable>"` and keep the corresponding evidence. The MATLAB tests compare every planned box, event, job and report field. The first two cases also check every timestamp. The suite corrupts snapshots and logs, runs twenty seeded inputs, exercises the full ten-pallet truck and a refused load, and cross-checks the frozen planner separately. The V27_WAREHOUSE lines measure each runWarehouse call excluding fixture preparation and replay. Check all 328 inherited tests and 14 new ones. Report a missing statistics probe separately from the test outcome. See [limitations](../limitations.md).

## Read-only acceptance

```
python -B tools/transitions.py
python -B tools/verify_t1.py
python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
python -B tools/recall_report.py --compare dist/T2_v25_S7_local_results.zip
python -B tools/cell_report.py --compare dist/T2_v26_S8_local_results.zip
python -B tools/reference_warehouse.py
```

The S6 and S7 comparisons may read original source files to authenticate existing evidence. The warehouse examples and new tests use only synthetic inputs. Retain each archived source ZIP with its corresponding result. S8 comparison checks the release in its verified archive while fresh launches require the current release. Computation, framework and segment checks still apply. Earlier evidence cannot be used to write new reports.
