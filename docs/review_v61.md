# Express intake verification | v61

The [carrier rules and hand calculations](express_cart.md) implement the requested correction on the existing express option. The [controls](../tests/fixtures/cart_scan.json) exercise the ordinary path, precedence, multiple decks, independently timed requests, changes and interruptions. The [decision record](decisions.md) covers the rescue boundary. Only S1 is scheduled. Gate history checks read the archived evaluation records.

Use `python -B tools/reference_cart_scan.py --batch <fresh-file>`, `compare_cart_scan(file,indices)` for disjoint sets covering 1 through 1000 and `python -B tools/reference_cart_scan.py --compare <fresh-file> <observations...>`. Seed 2027610000 plus index determines the hardware inputs, labels and incidents. The plan seed field remains the common fixed-choice rehearsal identifier.

## Acceptance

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
python -B tools/reference_gate4.py
python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
python -B tools/reference_pallet.py
python -B tools/reference_repair.py
python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
python -B tools/reference_jitter.py
python -B tools/reference_flow_experiments.py
python -B tools/flow_pilot_report.py --compare out/autopilot/v47-controls
python -B tools/reference_execution.py
python -B tools/warehouse_model_report.py --compare
python -B tools/reference_scenarios.py
python -B tools/reference_weak_spots.py
python -B tools/weak_spot_report.py --compare
python -B tools/reference_statistics.py
python -B tools/reference_figures.py
python -B tools/interval_report.py --compare
python -B tools/figure_report.py --compare
python -B tools/make_tables.py --compare
python -B tools/reference_ci.py
python -B tools/ci_workflows.py --compare
python -B tools/ci_inputs.py --compare
python -B tools/compare_platforms.py --compare
python -B tools/rehearse_ci.py --compare
python -B tools/scan_release.py --compare
python -B tools/reference_release.py
python -B tools/release_report.py --compare
python -B tools/reference_stress.py
python -B tools/stress_witness.py --compare out/autopilot/v53-timing.jsonl out/autopilot/v53-witness.jsonl
python -B tools/stress_report.py --compare
python -B tools/reference_capacity.py
python -B tools/capacity_report.py --compare
python -B tools/reference_orbit.py
python -B tools/orbit_report.py --compare
python -B tools/reference_speed.py
python -B tools/reference_properties.py
python -B tools/reference_cart_scan.py
```

## Findings

The correction holds in the tested histories. The first unreadable carton is marked at 16 s, reaches B2 at 36 and RET at 83. Its two peers are collected at 56 and 76. The truck departs at 1800 with both. No public request or manual hold was generated by the label failure.

| Check | Observed result |
|---|---|
| Shared controls | 25 matched, including separate 600 s and 601 s stops |
| New seed bank | 1000 matched, 55363 events, 6523 moves, 3834 U2 reads |
| Label coverage | 900 runs had at least one bad cart label. 800 reached rejection, with 619 unreadable and 629 mismatched cartons. |
| Terminal positions | 700 first, 258 last, 100 all bad, 100 with a second pallet. Categories overlap. |
| Interactions | Among affected runs, 500 included requests, 400 had edits and 400 had outages. All three occurred in 250. |
| Boundary sweep | 144 additional time and intervention pairs matched |
| v39 replay | Both MATLAB versions matched all 1000, 81521 events and 10746 trips |
| Archived controls | 20 Gate 3 and 50 + 50 Gate 4 histories matched v60 byte for byte |
| Earlier synthetic controls | All 1040 v33 histories matched, including the fixed 200 |
| S1 | c88d06ed167fa9331, all 676 tests passed in 870.7837891 s, total 913.856 s |
| Offline acceptance | 73 of 73 exited zero, 439 Python tests, 1784.136 s |

For v39 the only excluded field was measured wall time. Event IDs, jobs, tracks, decks, requests, reports, checks and all remaining serialized bytes matched. The gate comparison covered the entire prior and current independent reconstruction files from the bundle checks. None of the 18 Gate 4 label faults belonged to a claimed order. Neither formal stage was relaunched.

The nine altered records produced the expected reasons. A bad collection gave `bad label collected`. One failed read and a missing pre-repair read each gave `express scan count`. A fabricated recall and a wrong late stage both gave `express problem recorded as recall`. Wrong return, reason, decision clock and mid-read recall gave `express problem return`, `express scan reason`, `express problem record` and `express recall timing`. All 24 MATLAB and four Python program changes were detected, including invalid indexing, invariant errors and a stalled variant. The local receipt maps each change to its witness.

The first S1 package also passed 676 tests. In the first Python suite, one of 439 checks failed. An ordinary problem wrongly sent to RET was rejected with a label error. The fix binds RET to a complete U2 chain and restores the ordinary destination diagnostic. The original assertion remains. The new histories passed replay again. A fresh archive repeated S1 with the same computation ID. The first ZIPs are under `out/autopilot/v61-first/`. The first suite transcript is `out/autopilot/v61-commands/02.json`, SHA-256 `26d298038571ca87b121f658dd61be99f8be4c43978bf68911b56930f17d970a`.

Use the original eligibility and fitting order. Retain completed reads through repair. A later actual request keeps stage problem and the earlier return position. REVIEW the 600 s custody boundary in [decisions](decisions.md). A rescue can transfer light cartons to the other inlet. The original v39 whole-deck hold was superseded only for control 14. During development a missing public ticket and an empty collection vector exposed two invalid assumptions. Both were corrected before the registered run.

Local MATLAB R2025a returned 1 with S1 ERROR. The Statistics and Machine Learning Toolbox probe lacked normcdf. The launcher returned 0, local_dev_check was true and s1_complete was false. Official validation, deployment and final evaluation were not run.

## Local receipts

Tested source `53c12f797f91ac0ee68ae374c95a4672b1237342`. Resolve the final commit with `git log -1 --format=%H p6-cart-scan -- docs/review_v61.md`. The local progress ledger also records it. The changes cover the scheduler, intake audit, exceptions, scene replay, Python reference, comparison tool, fixtures, tests, guides and release registration. Source archives predate the final evidence update.

- `dist/p1_code_v61.zip` SHA-256 `eabc364c646beed33b0009233a3d89f406c9915f808b5af8b346ba7706aeae4b`
- `dist/T2_v61_S1_local_results.zip` SHA-256 `0284ba9234362b897e5dbab82ba9e92a9659840b0a1c29f97174fca596337457`
- `out/autopilot/v61-acceptance-final.txt` SHA-256 `a7743b625061aad523665ea50d55a9d1e5460c48145c531903edea3e779566b1`
- `out/autopilot/v61-changed.txt` SHA-256 `4b0967c79645fd35e27550b35d89e2a149e170a5bb344d8d70b07798668497b0`
- `out/autopilot/v61-observations.json` SHA-256 `fc2253790271d2d17ba55c8b2ec13bc8d8f04e3b2b573c69f878021c66e1413c`
