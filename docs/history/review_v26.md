# P2-6 review guide

Read [the cell model](../cell_model.md) and [limitations](../limitations.md). The timing policy and numerical screens are a project design decision. S8 checks timing independently of the Gate 2 decision.

S1 runs the new suite using ordinary MATLAB. The optional Simulink startup probe remains separate. S8 requires Simulink and uses the v25 selection without changing S7. Its manifest binds the synthetic input geometry and Python-generated timing fixture. Use `python -B tools/reference_cell.py` to compare the fixture without writing. The --write option regenerates it from the independent reference planner and discrete recurrence.

## Run order

Start with the versioned code archive. The local launcher creates a fresh working copy. Keep the reviewed v25 code and S7 evidence in dist. Run S1 and verify all tests. Launch S8 once with `python -B tools/run_local.py --stage S8 --timeout-seconds 3600 --exe "<installed MATLAB executable>"`. Five synthetic controls precede the twenty second-evaluation cases. The ordinary MATLAB loop must match Simulink every tick. No new gate or parameter adjustment follows the measurements.

Sessions have 1200 seconds with 120 reserved for evidence. The cumulative budget is 3600 seconds. On a normal budget break the launcher preserves the intermediate result, checks the successful prefix and continues in the same working copy. After an interruption use the existing working copy and stage checkpoints according to the project recovery rules. Never substitute a new run for failed evidence.

To write the local summaries once, use `python -B tools/cell_report.py --bundle dist/T2_v26_S8_local_results.zip --write`. The Python check reads the verified v25 routes and S8 evidence. It reconstructs every segment and plant update with at most eight processes. A control discrepancy stops real evaluation. A real trajectory outside a model limit is reported for review.

## Read-only acceptance

```
python -B tools/transitions.py
python -B tools/verify_t1.py
python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
python -B tools/recall_report.py --compare dist/T2_v25_S7_local_results.zip
python -B tools/cell_report.py --compare dist/T2_v26_S8_local_results.zip
```

Call `show_cell()` for the local diagrams and `film_recall()` for the illustrative H clip after adding src and tools to the MATLAB path. Generated models, simulation caches and media are excluded from the source release.
