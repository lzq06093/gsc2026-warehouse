# P3-4 review guide

See [warehouse recall](../warehouse_recall.md) for the decision rules. This update adds the recallFlowTest suite to S1. S7 and S8 repeat the second evaluation as regression checks after correcting the single-box membership test. The method, scenario selection and four decision criteria are unchanged. There is no additional stage or third gate decision.

## Synthetic checks

The 21 cases contain 1433 events and 327 transport jobs. The MATLAB tests check every event, job, track, plan change, request, arm call and report. They include a run with no requests, five unchanged v28 cases, 20 seeded schedules with stops, damage tests including a forbidden Load, snapshot checks, ten refits and three calls to the station planner. Two additional small warehouses exercise the default arm. One performs both early and final extraction. The other fetches a one-box outbound deck and ships a different order. Negative tests distinguish empty selections from missing membership.

`python -B tools/reference_recall_flow.py` recomputes the synthetic warehouse and refit cases. The three station controls are retained for MATLAB. Only --write regenerates the fixture. For other synthetic inputs use --input A.json --output B.json. The case fields are name, robots, slotCount, stops, recalls, orders, pallets and arm. Supply the release poses and the arm replies keyed by second, pallet ID and requested IDs in order. A missing reply is an error. The reference uses no MATLAB output.

## Regression evidence

Preserve the source ZIP for the code commit. Run the local launcher once per stage in the order S1, S7, S8. Use the same code ZIP throughout. Keep earlier evidence. Record S1 development acceptance separately from formal completion and check the 600-second S1 and 500-second Python limits.

Compare all six S7 controls, twenty scenarios and the gate checkpoint with v25 before S8. Preserve exact actions, layouts, clearance checks, counts and paths. The S8 reader pins the complete reviewed S7 details except the two program runtimes. Register the verified v29 S7 archive checksum in dist/T2_v29_S7_local_results.zip.sha256 before S8. The digest becomes part of the recall and cell reports. The reader checks the registered report once published. This keeps all three source archives identical.

Compare all five S8 controls and twenty scenarios with v26, including the discrete samples, traces, segments, model times and errors. Only version and run provenance, timestamps and measured program runtimes may differ. Stop on a substantive difference. Publish the six local report files only after both comparisons pass. The first evaluation and P1 reports stay unchanged. The [run log](../genai/log.md) records the actual results.

## Read-only acceptance

```
python -B tools/transitions.py
python -B tools/verify_t1.py
python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
python -B tools/recall_report.py --compare dist/T2_v29_S7_local_results.zip
python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
python -B tools/reference_warehouse.py
python -B tools/reference_traffic.py
python -B tools/reference_recall_flow.py
```
