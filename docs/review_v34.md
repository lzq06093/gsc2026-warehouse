# v34 island view and rack film review

The [island view](warehouse_view.md) and [rack cutaway](rack_arm.md) use synthetic evidence. The layout switch selects the renderer. There is no change to any warehouse operation. The control cases include all 21 histories and 1610 projections. Keep the original v33 files and the earlier row view unchanged. Compare the two external files in full plus the fixed global 200-case selection of 4000 snapshots.

The S1 suite checks observations at transitions, sparse sampling, inventory conservation, artist reuse, coordinates, colors, identifiers, recall borders, PNG dimensions, grip and release continuity and the three [manual cases](warehouse_view.md). Require independent diagnostics for an early action, an inverted FIFO, a misclassified pass and a missing belt recall marker. Camera timing uses 150 independent samples. Verify both encoded movies at 1920 by 1080 and 30 fps and inspect every still.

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
```

The gate reports compare archived runs only. The [decision list](decisions.md) records the representation, indexing and camera choices. Local S1 development checks and official validation are separate.
