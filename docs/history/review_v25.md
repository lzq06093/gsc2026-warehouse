# P2-7 review guide

The use of extra pallets was approved by the project owner on 2026-12-25. The selection, screening, motion policy and numerical tests are a project design decision. Read [ledger rules](../recall_model.md), [automatic handling](../recall_run.md), [motion](../motion_planning.md) and [gate protocol](../recall_gate.md) before comparing results.

The first evaluation failed condition 4 at lower case 4, with an arrange handoff. The three p2_recall_first reports preserve the original bytes. The second report uses a different set of orders. Both evaluations require seven automatic lower closures and zero collisions, unstable surfaces and replay mismatches. A successful reconstruction can reproduce a failure.

## Local review

Use Python 3.13 with its standard library and the project MATLAB launcher. The release identifier is v25. See stage_versions.json for the computation versions and docs/genai/log.md for measured evidence. Keep the original code and result ZIP files because appending the log changes the code ZIP digest.

```
python -B tools/transitions.py
python -B tools/verify_t1.py
python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
python -B tools/recall_report.py --compare dist/T2_v25_S7_local_results.zip
```

The offline checks regenerate small synthetic fixtures and check the original motion digest, historical reports and unchanged movement records for A through G and J. The Python generator in reference_audit.py with --examples produces the synthetic fixture and the embedded control block. Slow control calculations are part of the evidence comparison, outside the fast verifier. At most eight workers reconstruct the six controls and twenty selected scenarios. Check the returned joint paths and the separate MATLAB audits. The gate result is preliminary until formal verification.

Use film_recall in the tools folder to render synthetic H locally. The slide is illustrative. No pallet transport duration or vehicle model is inferred.
