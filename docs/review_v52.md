# Source walkthrough and release review | v52

This is a local preparation pass. The source is unpublished, the workflows remain dormant and a project license has not been chosen. Start with the [examples](walkthrough.md), [quality notes](quality.md), [API index](api/index.md), [external sources](third_party.md) and [release history](handoff_v34_onward.md).

## Reproduce the local checks

1. Try the four examples on a source-only copy. Open the optional project for automatic paths or add examples manually. The example folders are exclusive. Use a desktop session only when opening the saved workcell interactively. The noninteractive version is included in S1.
2. Recheck the v33 cases at indices 1:5:996. For the separate paired checks, generate synthetic inputs with `python -B tools/reference_weak_spots.py --small out/autopilot/v52-small`. In MATLAB use `addpath('src','tools')` then `compare_release('out/autopilot/v52-small',1:2:999)` and `compare_release('out/autopilot/v52-small',2:2:1000)` in independent sessions. Use `python -B tools/reference_release.py --compare out/autopilot/v52-small --logs <odd> <even>` with the two observed.jsonl paths. The synthetic input seeds use 202749500+i and the review sample seed uses 202752000+i. Each output folder has the same aisle.json projection for comparison.
3. At the source revision run `python -B tools/package_t1.py` and `python -B tools/run_local.py --stage S1 --timeout-seconds 3600 --exe <installed-matlab>`. Keep the generated ZIPs under dist. No new evaluation stage is part of this work. Use the original result bundles and local comparison directories for the historical checks.
4. Source shots under out/video are silent, separate materials. The private manifest lists the exact MP4s. The workcell, rack, aisle, cart and full warehouse have synthetic inputs. The timing comparison reuses the authenticated local E7 movie with the archived G17 motion samples. Compare the six stream tables, physical scripts, timelines, checksums and decoder records with the last command below. The default aisle projection is out/autopilot/aisle52.json. Use --projection with an equivalent file from step 2 if needed.

## Small checks by hand

- A retained upper box moves only if the lower one is recalled. Its expected unit cost is (2/35)(349/350) = 698/12250. A deliberate request for the bottom box causes three transfers. The upper box finishes at height zero.
- The common shipment window opens at 1200 seconds. Both last seals at 978 and 976 precede it. Two 60 s loading slots finish by 1320. The shared departure remains 1800. The two seconds saved in packing are invisible to the truck.
- A load moving four seconds with one second of acceleration and one second of braking traverses 12 mm at a peak of 4 mm/s. At seconds 1, 2 and 3 its center has moved 2, 6 and 10 mm. Braking immediately after second 2 to rest one second later instead gives 7.5 mm at 2.5 and 8 mm at 3. In the real presentation clock of the synthetic aisle shot, frame 225 is halfway between model seconds 99 and 118. The item is on the vehicle at 108.5.

## Boundaries for review

The historical oversize display uses a future destination during pickup. The presentation reads physical custody separately, from completed transfers. At t=99 it is on the carrier. The committed drop spans 118 to 148. A request at 129 stays pending through the next pickup at 178 and ends at the return transfer at 213. The historical overlay differs at 265 of the 3601 integer samples. This is a display issue. The recorded decisions, stored results and shared code have not been rewritten. Both this interpretation and the frozen-source help policy are marked REVIEW in [decisions](decisions.md).

## Source preparation and disclosure

A first full Python trial in a preliminary source ZIP reported one failing model-scope test and four historical test errors. The new desktop example had called a direct viewer. The correction uses the documented MATLAB local-file opener on the exact newly built model path and retains the scope test. The remaining four require the tracked historical results, which are excluded from the source ZIP by design. All five passed on the corrected checkout. The complete checkout preflight passed all 370 Python checks in 779.322 s. Use the Git checkout for full historical Python verification. Use the source ZIP for the standalone walkthroughs and the MATLAB suite.

A separate MATLAB project trial used no data, output, results or distribution folder on entry. The four examples ran in 39.473 s in total in the first clean project trial. A fresh project with the corrected code ran them in 31.094 s within the session. Opening and closing the project added and removed the paths. Every distributed file matched after the run. The optional interactive model window was not exercised. The [quality report](quality.md) separates the 614 instrumented tests from the six extra local checks. No stage evaluation or hosted workflow was part of those checks.

The two local images are compressed synthetic renders reviewed before embedding. The 48 prior reviews were compared byte for byte after adjusting relative link targets. The guide audit checked every local link and heading fragment. Two raw-looking declarations in verify_t1 are inherited formula-generated examples. Their exact byte windows match the prior revision. Separate review of historical author metadata and permission to reuse external materials is still required.

## Display correction before S1

The first 200 historical cases and both sets of 1000 synthetic histories matched at source commit `bd5a09223eff2e2f741177604dfcba8e99a44131`. All 79074 synthetic events and 11309 transfers agreed. The subsequent display comparison failed at "Sampled physical owner". The comparison found five wrong samples out of 9000 in cases 75, 705, 805, 925 and 975. All referred to the same zero-based frame 1085 in the overview. At this frame IT001 has just been dropped at the return bay. No control was changed or replaced.

Frame 1080 represents second 212. The next interval maps 150 video frames to 30 model seconds. Five frames later, the exact clock is 212 + 5 times 30 divided by 150, or 213. Ordinary interpolation produced 212.99999999999997 and therefore showed second 212. Across all 5040 frames, 132 overview and six aisle samples selected the preceding second. Another 139 values were just above the intended integer and already selected the correct tick. In the aisle detail, frame 582 should show a new arrival at 187.

The correction selects an interval using integer frame offsets and divides its integer numerator once. Whole-second timestamps must be exact, and the event second must agree on every frame. The original continuous tolerance and custody tests remain in force. The overview now evaluates the side vehicle's acceleration and braking profile directly between ticks. The full 5040-sample check matched all chapters, ownership fields and continuous vehicle positions within 5.46e-12 mm. The three prior timelines are rejected by the stronger clock test. The original comparison and video files are retained locally. No S1 or gate assessment was started between the initial source commit and this correction. The corrected MP4s were fully decoded. Additional decoded pairs show the right-hand O-RET count changing from 0 to 1 at 213 seconds, and the aisle intake count changing from 1 to 2 at 187 seconds. The earlier files are preserved under out/autopilot/beforeClock52.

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
```
