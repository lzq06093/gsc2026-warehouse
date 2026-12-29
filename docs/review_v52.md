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

## Execution evidence (JST, UTC+9)

Source commit `8dc750ecaf55a5a930bc4d98b27261ed0f1c41b0`. Resolve the final evidence commit with `git log -1 --format=%H p6-release-prep -- docs/review_v52.md`. The full final hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. All 614 S1 tests passed in 746.9251033 s. The full S1 run took 781.841 s. Computation `c8e94010f9d972f7d`. The local development check passed. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left S1 at ERROR with s1_complete false. MATLAB exited 1 and the launcher exited 0. Formal verification was not run. The 63 command exit codes were all zero. The Python suite passed 370 checks in 582.621 s wall time.

Code `dist/p1_code_v52.zip` SHA-256 `970601cf8e8b8116bf0e0bcc228ec5fc3be4d55cb03a4c094bc67ef6a97b1a2f`. Result `dist/T2_v52_S1_local_results.zip` SHA-256 `a68568c967067137a122895c39de511904558419779ed7759d3339034e8c35d6`.

### Scope of the evidence

The local release adds four source-only examples, a relative-path project, 13 MATLAB tests and 14 Python checks. Inspect [the source notes](quality.md), [the examples](walkthrough.md) and [the external material inventory](third_party.md). All 401 package members have readable companion entries. The 67 eligible members have expanded native contracts. The direct headers on locked sources retain their prior text. API help does not execute an entry. The analyzer covered 501 files. The message count fell from 388 to 362. Five eligible long functions were split. All 18 remaining long bodies belong to protected calculations. The historical replay checks still authenticate the new bodies and the two original byte sequences.

The 614 registered checks exercised 19811 of 22317 executable MATLAB lines in the package (88.7709 percent). Adding the six separate exercises covered 20895 lines (93.6282 percent), leaving 1422 lines unreached. This is line coverage. The figures do not measure branches or real-world suitability. The local inventory at out/quality/v52/README.md lists the remaining lines and analyzer messages with their disposition.

The project trial confirmed both path activation and removal. The four noninteractive commands ran from source copies without data or results. The model window on an interactive desktop was not tested. The two preview sources are 56726 and 43517 bytes after SVG wrapping. The working tree retains 48 previous reviews and an explicit pointer for the frozen v49 link. The reduced source archive intentionally omits the old reports. Run the full Python suite on the checkout. Use the four examples, the independent release reference and the MATLAB suite for the code ZIP alone. The full source scan and command outputs below include the counts requiring owner review. The original historical non-noreply identity issue is unresolved.

### Comparisons and adverse observations

The baseline used ranks 1:5:996 across both v33 collections. Each 200-case pass recovered 77320 events, 13474 jobs and 13 last-resort recoveries. No traffic or audit discrepancy was found. The paired control inputs use seeds 202749500+i with i from 1 through 1000. Each pair covers both the base and challenge histories. All 2000 histories agreed with the independent calculation on 79074 events and 11309 transport jobs. No level above zero was observed in this auxiliary set. This is a regression check on generated inputs.

The first display check failed on five samples. The revised check passed all 9000 samples using seeds 202752000+i and the original inputs. The two earlier partitions and the two corrected partitions have identical deterministic outcome records, including the simulated shipment times. Separating the display fields alone exposed differences in 2000 real execution times and 4995 of 4998 real negotiation timings. These host timers come from tic and toc. They were checked for finite nonnegative values and matched cardinality separately. No operational event, planned position, negotiation result, selected policy, outcome grade or simulated duration was exempted.

The initial MATLAB corruption set caught 49 of 50. The first overlapping trajectory also broke spatial continuity, so both the original and changed version refused it. A second case joins the same physical position while overlapping in time. The unchanged function raises demo:Track and the changed version accepts it. This distinguishes the last mutation. All 16 subsequent clock variants were detected. The Python controls rejected 77 of 78 changes. The one surviving expression changes the comparison from the held carton matching the requested number to matching 2, while retaining the condition that the requested number must be 2. Those predicates are equivalent. Dropping that condition too was detected. A separate 1000-frame case catches a one-tick shift of the first presentation timestamp.

### Material and limits

The six MPEG-4 sources under out/video total 53466244 bytes. MATLAB decoded all 7555 frames. The additional inspection sampled 97 frames, of which 85 have lossless source stills. The timing clip reuses an archived E7 file. Extra inspected frames at the two critical handoffs confirm that both displays follow completed transfers. See out/video/shot_list.md for the private shot list and the local study note under out/autopilot. The shots were never assembled or submitted. All four simulations and the five newly rendered shots use synthetic inputs. The recorded G17 timing comparison retains its own history and distribution restrictions. These are models, with no physical hardware test.

The data and derivative grant, manufacturer table and manual terms, cited papers, local font and codec rights, generated Simulink model redistribution, tool entitlements, action licenses and later public verification all need owner review. No online or Linux execution, installation, registration, final experiment, public license choice or publication was performed. The original data, prior result files, sampling definitions and frozen computations remain unchanged.

### Archive identity

A separate read-only check mapped the 10710 source file entries from v33 through v52 to the Git blobs of exactly one source commit within each release, including the two v45 snapshots. It checked the 21 code ZIP digests against 32 retained launcher records, all outer checksum lists and each recorded stage version against its own source manifest. These are 21 S1 receipts and 11 follow-on receipts from S9 through S18 including both S10 assessments. The local index is under out/autopilot. This confirms artifact identity only. It does not resolve the historical license or statistical questions.

### Offline clone and historical evidence

The clean local clone ran 49 steps in 1516.677 seconds. The Python suite took 544.843 seconds. Its 370 checks passed. A second local S1 took 877.226 s, with 837.3017351 s for the same 614 test names in order. The same Statistics toolbox exception remained. The code ZIP is identical. All five archived verdicts match the preceding rehearsal, including the unfavorable first S10 and the separate repeat. The smoke image is only an environment check. Read the dated folder out/ci-r/20261229-170708-716852-JST and receipt.json with SHA-256 `ba71443a891e325674396cf84f8291b30ac60cd9f095f679cce5fa3a4cc18a9c`. Its private result ZIP has SHA-256 `dc47da266ab8ce35face297f9e7e2fe7f8ad9470ada7853d174ba0def769da07`. The main acceptance commands took 1152.788 seconds in aggregate. None of these results is independent hosted verification.

### Changed files (294)

```text
README.md
ci/python-checks.yml
docs/api/ab.md
docs/api/cd.md
docs/api/efgh.md
docs/api/ijklmnop.md
docs/api/index.md
docs/api/qrs.md
docs/api/tuvwxyz.md
docs/ci_plan.md
docs/computation_versions.md
docs/data_model.md
docs/decisions.md
docs/exception_gate.md
docs/experiments_cell.md
docs/experiments_flow.md
docs/flow_gate.md
docs/genai/log.md
docs/handoff_v34_onward.md
docs/heavy_zone.md
docs/history/index.md
docs/history/review_v04.md
docs/history/review_v05.md
docs/history/review_v06.md
docs/history/review_v07.md
docs/history/review_v08.md
docs/history/review_v09.md
docs/history/review_v10.md
docs/history/review_v11.md
docs/history/review_v12.md
docs/history/review_v13.md
docs/history/review_v14.md
docs/history/review_v15.md
docs/history/review_v16.md
docs/history/review_v17.md
docs/history/review_v18.md
docs/history/review_v19.md
docs/history/review_v20.md
docs/history/review_v21.md
docs/history/review_v22.md
docs/history/review_v23.md
docs/history/review_v24.md
docs/history/review_v25.md
docs/history/review_v26.md
docs/history/review_v27.md
docs/history/review_v28.md
docs/history/review_v29.md
docs/history/review_v30.md
docs/history/review_v31.md
docs/history/review_v32.md
docs/history/review_v33.md
docs/history/review_v34.md
docs/history/review_v35.md
docs/history/review_v36.md
docs/history/review_v37.md
docs/history/review_v38.md
docs/history/review_v39.md
docs/history/review_v40.md
docs/history/review_v41.md
docs/history/review_v42.md
docs/history/review_v43.md
docs/history/review_v44.md
docs/history/review_v45.md
docs/history/review_v46.md
docs/history/review_v47.md
docs/history/review_v48.md
docs/history/review_v49.md
docs/history/review_v50.md
docs/history/review_v51.md
docs/index.md
docs/media/cell.svg
docs/media/warehouse.svg
docs/oversize_zone.md
docs/pilot_checks.md
docs/quality.md
docs/rack_arm.md
docs/rack_islands.md
docs/review_v04.md
docs/review_v05.md
docs/review_v06.md
docs/review_v07.md
docs/review_v08.md
docs/review_v09.md
docs/review_v10.md
docs/review_v11.md
docs/review_v12.md
docs/review_v13.md
docs/review_v14.md
docs/review_v15.md
docs/review_v16.md
docs/review_v17.md
docs/review_v18.md
docs/review_v19.md
docs/review_v20.md
docs/review_v21.md
docs/review_v22.md
docs/review_v23.md
docs/review_v24.md
docs/review_v25.md
docs/review_v26.md
docs/review_v27.md
docs/review_v28.md
docs/review_v29.md
docs/review_v30.md
docs/review_v31.md
docs/review_v32.md
docs/review_v33.md
docs/review_v34.md
docs/review_v35.md
docs/review_v36.md
docs/review_v37.md
docs/review_v38.md
docs/review_v39.md
docs/review_v40.md
docs/review_v41.md
docs/review_v42.md
docs/review_v43.md
docs/review_v44.md
docs/review_v45.md
docs/review_v46.md
docs/review_v47.md
docs/review_v48.md
docs/review_v49.md
docs/review_v50.md
docs/review_v51.md
docs/review_v52.md
docs/robot_traffic.md
docs/third_party.md
docs/two_arms.md
docs/walkthrough.md
docs/warehouse_flow.md
docs/warehouse_model.md
docs/warehouse_recall.md
docs/warehouse_view.md
docs/weak_spots.md
examples/demo_bargain.m
examples/demo_cell.m
examples/demo_pallet.m
examples/demo_warehouse.m
examples/rap_help.m
gsc2026.prj
resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/7PxaIehtEVHzJryONiMOcK8UbVsd.xml
resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/7PxaIehtEVHzJryONiMOcK8UbVsp.xml
resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/mafrskTU6u1ue_SBFGUgJZJRyKsd.xml
resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/mafrskTU6u1ue_SBFGUgJZJRyKsp.xml
resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/zIy6NPp8sLUMxb5rr1fpU8ixoDkd.xml
resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/zIy6NPp8sLUMxb5rr1fpU8ixoDkp.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/2kj09UetkV_lru3gvSPXnY6-nM4d.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/2kj09UetkV_lru3gvSPXnY6-nM4p.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/KKyDJtbdIBOlaeHmIZd5VX6vqx8d.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/KKyDJtbdIBOlaeHmIZd5VX6vqx8p.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/QWNDYJD5mGW1bWYvPx9DtKnxzw4d.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/QWNDYJD5mGW1bWYvPx9DtKnxzw4p.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/R1RggVhA72agIvELiuhWPRS8F0Id.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/R1RggVhA72agIvELiuhWPRS8F0Ip.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/aEHSZBIY-yve10yGis12Zr5DLZod.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/aEHSZBIY-yve10yGis12Zr5DLZop.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/j4xwF_j8iFTVayUMfxLgMnTbencd.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/j4xwF_j8iFTVayUMfxLgMnTbencp.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/r8LR4nLmg9ai3oHrW1r_-KocQzkd.xml
resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/r8LR4nLmg9ai3oHrW1r_-KocQzkp.xml
resources/project/OfxnnyUcu5GSELEDRUyOXcMZW0c/0svTqDZyxKsHr8tr9l_5tqIMcqwd.xml
resources/project/OfxnnyUcu5GSELEDRUyOXcMZW0c/0svTqDZyxKsHr8tr9l_5tqIMcqwp.xml
resources/project/Project.xml
resources/project/R6m7AxFfSX7StHtVJ9WG44h96GM/vH6_y7kgT4t7f1SDCWtzaJXb8W4d.xml
resources/project/R6m7AxFfSX7StHtVJ9WG44h96GM/vH6_y7kgT4t7f1SDCWtzaJXb8W4p.xml
resources/project/Wn5Z3vbmXlwGCAQi9rziwRAwzRg/Ux8E6Q5CWbw0nH74Ie586OweJ4kd.xml
resources/project/Wn5Z3vbmXlwGCAQi9rziwRAwzRg/Ux8E6Q5CWbw0nH74Ie586OweJ4kp.xml
resources/project/fjRQtWiSIy7hIlj-Kmk87M7s21k/NjSPEMsIuLUyIpr2u1Js5bVPsOsd.xml
resources/project/fjRQtWiSIy7hIlj-Kmk87M7s21k/NjSPEMsIuLUyIpr2u1Js5bVPsOsp.xml
resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/OfxnnyUcu5GSELEDRUyOXcMZW0cd.xml
resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/OfxnnyUcu5GSELEDRUyOXcMZW0cp.xml
resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/R6m7AxFfSX7StHtVJ9WG44h96GMd.xml
resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/R6m7AxFfSX7StHtVJ9WG44h96GMp.xml
resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/Wn5Z3vbmXlwGCAQi9rziwRAwzRgd.xml
resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/Wn5Z3vbmXlwGCAQi9rziwRAwzRgp.xml
resources/project/root/EEtUlUb-dLAdf0KpMVivaUlztwAp.xml
resources/project/root/GiiBklLgTxteCEmomM8RCvWT0nQd.xml
resources/project/root/GiiBklLgTxteCEmomM8RCvWT0nQp.xml
resources/project/root/fjRQtWiSIy7hIlj-Kmk87M7s21kp.xml
resources/project/root/qaw0eS1zuuY1ar9TdPn1GMfrjbQp.xml
resources/project/rootp.xml
src/+rap/FigurePage.m
src/+rap/analysisPlan.m
src/+rap/auditIslandScene.m
src/+rap/auditRack.m
src/+rap/auditRecallFlow.m
src/+rap/auditTwoArms.m
src/+rap/auditWarehouse.m
src/+rap/cartSynthetic.m
src/+rap/changeSynthetic.m
src/+rap/checkSceneSamples.m
src/+rap/ciPartition.m
src/+rap/ciRoster.m
src/+rap/ciSelection.m
src/+rap/claimAnalysisOutput.m
src/+rap/codeVersion.m
src/+rap/demoAisle.m
src/+rap/demoAudit.m
src/+rap/demoClock.m
src/+rap/demoFolder.m
src/+rap/demoTravel.m
src/+rap/demoWarehouse.m
src/+rap/drawBattery.m
src/+rap/drawCart.m
src/+rap/drawCell.m
src/+rap/drawFaults.m
src/+rap/drawFigure.m
src/+rap/drawIslands.m
src/+rap/drawOversize.m
src/+rap/drawPriority.m
src/+rap/drawRack.m
src/+rap/drawWalkthrough.m
src/+rap/drawWarehouse.m
src/+rap/figureControls.m
src/+rap/figureRaster.m
src/+rap/figureSamples.m
src/+rap/figureSources.m
src/+rap/gate4Synthetic.m
src/+rap/heavySynthetic.m
src/+rap/inboundSchedule.m
src/+rap/intervalCase.m
src/+rap/opposingRoutes.m
src/+rap/oversizeCase.m
src/+rap/pairedSummary.m
src/+rap/palletExample.m
src/+rap/parseMemory.m
src/+rap/prioritySynthetic.m
src/+rap/probeS1.m
src/+rap/rackClip.m
src/+rap/rackFrame.m
src/+rap/rackGap.m
src/+rap/rackInverse.m
src/+rap/rackLeg.m
src/+rap/rackPath.m
src/+rap/rackScene.m
src/+rap/readMemory.m
src/+rap/readTextFile.m
src/+rap/recallCounts.m
src/+rap/repairExample.m
src/+rap/sceneLayout.m
src/+rap/sceneLine.m
src/+rap/solverResult.m
src/+rap/stageS1.m
src/+rap/stallCase.m
src/+rap/supplySmall.m
src/+rap/syntheticInputs.m
src/+rap/weakChildren.m
src/+rap/weakFreeze.m
src/+rap/weakReduce.m
src/+rap/writeFigureData.m
stage_versions.json
tests/fixtures/walkthrough.json
tests/fixtures/walkthrough_b20.json
tests/releaseTest.m
tools/compare_release.m
tools/figure_report.py
tools/film_demo_cell.m
tools/film_demo_floor.m
tools/film_walkthrough.m
tools/make_tables.py
tools/package_t1.py
tools/reference_release.py
tools/release_report.py
tools/release_sources.py
tools/run_local.py
tools/verify_arm.py
tools/verify_battery.py
tools/verify_cart.py
tools/verify_cell.py
tools/verify_changes.py
tools/verify_faults.py
tools/verify_flow_gate.py
tools/verify_flow_pilots.py
tools/verify_gate4.py
tools/verify_heavy.py
tools/verify_islands.py
tools/verify_move.py
tools/verify_oversize.py
tools/verify_pilots.py
tools/verify_priority.py
tools/verify_rack.py
tools/verify_recall.py
tools/verify_recall_flow.py
tools/verify_release.py
tools/verify_run.py
tools/verify_safety.py
tools/verify_scene.py
tools/verify_stall.py
tools/verify_supply.py
tools/verify_t1.py
tools/verify_traffic.py
tools/verify_two_arms.py
tools/verify_warehouse.py
```

### Local output

```text
out/v52-newProject521-20261229-163947-973625-JST 2026-12-29T16:39:47.974577+09:00 2026-12-29T16:41:30.845040+09:00 102.87 s
out/v52-projectFinal521-20261229-155037-937765-JST 2026-12-29T15:50:37.938643+09:00 2026-12-29T15:52:58.201792+09:00 140.263 s
PASS demo_pallet 8.009 s
PASS demo_warehouse 3.800 s
PASS demo_bargain 2.679 s
PASS demo_cell 16.606 s
Companion 401 Native 401 Enriched 67
Project paths active for all examples, closed and removed. Source files unchanged.
Original v51 render reference and final output matched on 32 sampled scenes plus 3 UR20 views.
row.txt 15644dc67601b74437922c121fe3c5b4c73823f0fb325c0022714fc4b0b1162b
fixed.txt 05036d03e82567295ba4f7559c63e441f36a6e1544041fdc61f51b1c8a738076
twoway.txt bc0b4323aecc410e9450f219c909c29b0312d8faa3074839685944ba4eb3aff7
b20.txt 685b2b28cef9a9b40dbd2edc60055447fc22388a98a1e1db881f6e0816fa3e6e
events.json 0ca361d6eb3c50036f2c979e54d3663972775f421d1e21c05c6d489ed91f0848
out/v52-clockClips521-20261229-161705-764252-JST 2026-12-29T16:17:05.765120+09:00 2026-12-29T16:23:18.799297+09:00 373.034 s
Supplement total=6 passed=6 seconds=52.8982
Fixed memory buffers selected from the map, fixture size and input file lengths.
Repeated chart gallery matched 49/49 on disk, all 13 cart preview RGB arrays matched.
out/v52-newCoverage521-20261229-162326-914585-JST 2026-12-29T16:23:26.915584+09:00 2026-12-29T16:39:20.409762+09:00 953.494 s
COVER tests 614 passed 614 incomplete 0 files 401 wall 922.5493 s
CLOCK DAMAGE old-interpolation clock:Exact
CLOCK DAMAGE scene demo:Clock
CLOCK DAMAGE cap clock:Bound
CLOCK DAMAGE negative clock:Bound
CLOCK DAMAGE fractional clock:Bound
CLOCK DAMAGE wrong-fps clock:Cuts
CLOCK DAMAGE unclamped clock:Exact
CLOCK DAMAGE chapter-tie MATLAB:badsubscript
CLOCK DAMAGE end-index MATLAB:badsubscript
CLOCK DAMAGE shift-width clock:Exact
CLOCK DAMAGE left-mark clock:Exact
CLOCK DAMAGE right-mark clock:Exact
CLOCK DAMAGE frame-origin clock:Exact
CLOCK DAMAGE unit-delay clock:Exact
CLOCK DAMAGE early-round clock:Exact
CLOCK DAMAGE array-shape clock:Cuts
Clock controls detected 16 of 16.
Code analyzer 484 to 501 files, 388 to 362 messages. Details under out/quality/v52.
Source clips checked by decode52 and decode52c combined
cell 18 frames examined. Peak frame mean absolute RGB error on 0 to 255 scale 1.3046468
rack 13 frames examined. Peak frame mean absolute RGB error on 0 to 255 scale 1.6479281
timing 12 frames examined. Peak frame mean absolute RGB error on 0 to 255 scale no PNG master
aisle 12 frames examined. Peak frame mean absolute RGB error on 0 to 255 scale 2.1223614
cart 13 frames examined. Peak frame mean absolute RGB error on 0 to 255 scale 1.9801965
overview 29 frames examined. Peak frame mean absolute RGB error on 0 to 255 scale 2.1228774
overview started 20261229-161533-958 ended 20261229-163919-929 elapsed 1425.9566 s
cell started 20261229-145043-827 ended 20261229-145347-111 elapsed 183.2622 s
rack started 20261229-145347-541 ended 20261229-145754-821 elapsed 247.2766 s
timing started 20261229-144601-851 ended 20261229-144608-680 elapsed 6.8873 s
aisle started 20261229-161712-318 ended 20261229-161946-732 elapsed 154.3979 s
cart started 20261229-161946-984 ended 20261229-162203-393 elapsed 136.4059 s
Timing records for the archived G17 clip are for the new decoding check only.
MATLAB changes. Accepted means the altered copy accepted a case rejected by the control.
out/v52-mut521-20261229-152908-849204-JST 2026-12-29T15:29:08.850084+09:00 2026-12-29T15:31:37.407060+09:00 148.557 s
DAMAGE 1 clock-limit caught=1 reason=accepted
DAMAGE 2 negative-frame caught=1 reason=accepted
DAMAGE 3 cut caught=1 reason=wrong output
DAMAGE 4 linear caught=1 reason=wrong output
DAMAGE 5 fps caught=1 reason=wrong output
DAMAGE 6 final-hold caught=1 reason=wrong output
DAMAGE 7 chapter caught=1 reason=wrong output
DAMAGE 8 pickup-time caught=1 reason=wrong output
DAMAGE 9 pickup-holder caught=1 reason=demo:Custody
DAMAGE 10 arrival caught=1 reason=demo:Custody
DAMAGE 11 request caught=1 reason=wrong output
DAMAGE 12 return caught=1 reason=wrong output
DAMAGE 13 dock-count caught=1 reason=wrong output
DAMAGE 14 concurrent caught=1 reason=accepted
DAMAGE 15 drop-source caught=1 reason=accepted
DAMAGE 16 admission caught=1 reason=accepted
DAMAGE 17 same-sample caught=1 reason=accepted
DAMAGE 18 nan caught=1 reason=accepted
DAMAGE 19 speed caught=1 reason=wrong output
DAMAGE 20 brake caught=1 reason=wrong output
DAMAGE 21 past-leg caught=1 reason=wrong output
DAMAGE 22 half caught=1 reason=wrong output
DAMAGE 23 clamp caught=1 reason=wrong output
DAMAGE 24 overlap caught=0 reason=demo:Track
DAMAGE 25 discontinuity caught=1 reason=accepted
DAMAGE 26 finite-legs caught=1 reason=accepted
DAMAGE 27 ramp caught=1 reason=accepted
DAMAGE 28 profile caught=1 reason=accepted
DAMAGE 29 duration caught=1 reason=accepted
DAMAGE 30 negative-time caught=1 reason=accepted
DAMAGE 31 finite-home caught=1 reason=accepted
DAMAGE 32 continuity-valid caught=1 reason=demo:Track
DAMAGE 33 recorded-event caught=1 reason=accepted
DAMAGE 34 fault-start caught=1 reason=demo:Audit
DAMAGE 35 fault-end caught=1 reason=accepted
DAMAGE 36 dispatch-count caught=1 reason=demo:Audit
DAMAGE 37 cost-clock caught=1 reason=wrong output
DAMAGE 38 return-clock caught=1 reason=wrong output
DAMAGE 39 status caught=1 reason=demo:Audit
DAMAGE 40 ownership caught=1 reason=demo:Audit
DAMAGE 41 folder-key caught=1 reason=accepted
DAMAGE 42 schema caught=1 reason=demo:Fixture
DAMAGE 43 stack-order caught=1 reason=demo:Trace
DAMAGE 44 erc caught=1 reason=demo:Erc
DAMAGE 45 outage-image caught=1 reason=demo:Clock
DAMAGE 46 same-policy caught=1 reason=demo:Audit
DAMAGE 47 preview-clock caught=1 reason=demo:Servo
DAMAGE 48 wrong-shot caught=1 reason=demo:Replay
DAMAGE 49 job-order caught=1 reason=demo:Replay
DAMAGE 50 clock-integer caught=1 reason=demo:Replay
out/v52-finalCoverage521-20261229-153352-034857-JST 2026-12-29T15:33:52.035729+09:00 2026-12-29T15:50:26.097105+09:00 994.061 s
DAMAGE 24 temporal overlap with matching endpoints. Original demo:Track. Mutant accepted 0.000 6.000 8.000 12.000 16.000 18.000
Python source changes and damaged records. Control names identify the rejecting tests.
ref cost test_pallet_evidence
ref order test_pallet_evidence
ref blocked test_pallet_evidence
MISSED ref restore
ref restore-both test_pallet_evidence
ref home test_pallet_evidence
ref labels test_paired_clock_evidence
ref fault-end test_paired_clock_evidence
ref ending test_paired_clock_evidence
ref chronology test_paired_clock_evidence
ref shipment test_paired_clock_evidence
ref seal test_walkthrough_rebuilt
ref b20 test_walkthrough_rebuilt
ref cart-swap test_walkthrough_rebuilt
ref event-drop test_walkthrough_rebuilt
ref lower test_film_schedules
ref upper test_film_schedules
ref boolean test_film_schedules
ref cut test_film_schedules
ref rate test_film_schedules
ref hold test_film_schedules
ref pickup test_aisle_replay
ref on-time test_aisle_replay
ref returned test_aisle_replay
ref ownership test_aisle_replay
ref brake test_aisle_replay
ref contiguous test_aisle_replay
ref spin test_real_transfer_reference
ref grip test_real_transfer_reference
ref rack test_real_transfer_reference
media missing test_writer_profile
media duplicates test_writer_profile
media type test_writer_profile
media size test_writer_profile
media scale test_writer_profile
media pts test_writer_profile
media payload test_writer_profile
media coded test_writer_profile
media rate test_decoder_receipt
media frames test_decoder_receipt
media elapsed test_decoder_receipt
media jst test_decoder_receipt
timeline overview-sample Presentation time
timeline cell-sample Controller playback
timeline rack-sample Storage playback
timeline aisle-sample Presentation time
timeline cart-sample Presentation time
timeline cart-mainEvents Source evidence for cart
timeline aisle-boxCount Source evidence for aisle
timeline overview-script Source evidence for overview
timeline rack-kg Storage load
timeline rack-pickupS Storage grip clock
timeline rack-placementS Storage release clock
timeline cell-ticks Controller horizon
timeline cell-turnDeg Handling directions
timeline cell-gripS Controller grip times
timeline cell-releaseS Controller release times
timeline cell-endpointErrorMm Pose error
timeline cell-jointDeltaDeg Pose error
replay seconds Tick grid
replay reported Aisle custody at 99
replay asks Aisle custody at 99
replay load Aisle custody at 99
replay outside Aisle custody at 99
replay shipped Aisle custody at 99
replay different Old projection differences
actual-track overview-trim Truncated box
actual-track overview-codec Expected H.264
actual-track cell-trim Truncated box
actual-track cell-codec Expected H.264
actual-track rack-trim Truncated box
actual-track rack-codec Expected H.264
actual-track timing-trim Truncated box
actual-track timing-codec Expected H.264
actual-track aisle-trim Truncated box
actual-track aisle-codec Expected H.264
actual-track cart-trim Truncated box
actual-track cart-codec Expected H.264
caught {'ref': 29, 'media': 12, 'timeline': 17, 'replay': 7, 'actual-track': 12} 77 missed [('ref', 'restore')]
The first replacement held == [2] is identical when box == 2 is also required.
Dropping that condition too is the restore-both control above.
overview 3600 physical samples verified max abs mm 5.4569682106375694e-12
aisle 720 physical samples verified max abs mm 3.637978807091713e-12
cart 720 physical samples verified max abs mm 3.637978807091713e-12
Corrected sampled ticks 5040
diagnostics {'src/+rap/demoClock.m': [], 'tests/releaseTest.m': []}
First legacy controls {"events":77320,"jobs":13474,"recoveriesLast":13,"matched":200,"seconds":[135.4546054,121.7838572]}
Repeat legacy controls {"events":77320,"jobs":13474,"recoveriesLast":13,"matched":200,"seconds":[121.1005676,107.1749631]}
walkthrough.json 16971 bec57be3fab7a424e3ee09b87aa529965cccc81c0d8251975d21d599f3070cf1
walkthrough_b20.json 27647 af7a072cb1667086ff27dabe3c2f8586c2841850f99adbd451d4bd478e70061e
fixed 82 14 221 978
twoway 82 14 219 976
Workcell ticks 16966 turns [-180, -180, 180] grip [3.376, 17.024, 24.928] release [11.338000000000001, 21.074, 30.8]
Rack duration, pick and place (59.624090965769774, [5.671287739784599, 39.07238701523697], [23.66578997724966, 53.94099754227159])
Synthetic walkthroughs matched, including all B20 events.
Auxiliary {'events': 79074, 'jobs': 11309, 'compared': 2000, 'valid': 1000, 'level0': 1000} differences or serious issues 0 []
Independent visual replay 9000 samples, maximum displacement difference 5.4569682106375694e-12 mm
Elapsed 3.7849793
release-0001-0999-20261229-160252-131-JST release-0001-0999-20261229-164531-375-JST matched all 500 histories and all integer snapshots b835c9b50a71a51f4f1c9615d7e174cb176b9ba67467acff7605525f7ab7536b
release-0002-1000-20261229-160251-779-JST release-0002-1000-20261229-164531-315-JST matched all 500 histories and all integer snapshots b835c9b50a71a51f4f1c9615d7e174cb176b9ba67467acff7605525f7ab7536b
All deterministic fields identical after separating view samples and measured host timers {'wallTime': 2000, 'bargainWallTime': 4995, 'bargainValues': 4998, 'warehouseRecords': 2000, 'samples': 9000, 'clockValue': 2687, 'correctedTick': 138, 'correctedOwner': 5}
Seconds confirmed 3601 265 historical overlay differences
Independent receipt statistics {"start":"2026-12-29T17:07:08.717489+09:00","end":"2026-12-29T17:32:25.394330+09:00","wall":1516.677,"count":49,"verifier":370,"verifierElapsed":544.843,"smoke":{"complete":false,"hosted":false,"image":"probe.png","missing":["Statistics and Machine Learning Toolbox"],"package":"T2_v52_S1_local_results.zip","passed":614,"sha256":"dc47da266ab8ce35face297f9e7e2fe7f8ad9470ada7853d174ba0def769da07","stageStatus":"ERROR"},"compute":"c8e94010f9d972f7d","elapsed":877.226,"testsTime":837.3017351,"size":[1168,774],"counts":{"s10-first":293,"s10-repeat":294,"s17":367,"s18":387,"s9":187},"receipt":"ba71443a891e325674396cf84f8291b30ac60cd9f095f679cce5fa3a4cc18a9c"}
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.067
exit 0
```

```text
$ python -B tools/verify_t1.py
rack.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
rack.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15

test_fixed_kinematics (verify_arm.ArmChecks.test_fixed_kinematics) ... ok
test_model_and_scope (verify_arm.ArmChecks.test_model_and_scope) ... ok
test_pose_and_interpolation_coverage (verify_arm.ArmChecks.test_pose_and_interpolation_coverage) ... ok
test_reproducible_geometry (verify_arm.ArmChecks.test_reproducible_geometry) ... ok
test_station_clearances (verify_arm.ArmChecks.test_station_clearances) ... ok
test_controls (verify_battery.BatteryChecks.test_controls) ... ok
test_defaults (verify_battery.BatteryChecks.test_defaults) ... ok
test_limits (verify_battery.BatteryChecks.test_limits) ... ok
test_pilot (verify_battery.BatteryChecks.test_pilot) ... ok
test_priority (verify_battery.BatteryChecks.test_priority) ... ok
test_scope (verify_battery.BatteryChecks.test_scope) ... ok
test_clearance (verify_cart.CartChecks.test_clearance) ... ok
test_clock (verify_cart.CartChecks.test_clock) ... ok
test_collection (verify_cart.CartChecks.test_collection) ... ok
test_evidence_scope (verify_cart.CartChecks.test_evidence_scope) ... ok
test_pilot (verify_cart.CartChecks.test_pilot) ... ok
test_sweep_and_priority (verify_cart.CartChecks.test_sweep_and_priority) ... ok
test_archived_release_advances_to_route_check (verify_cell.CellChecks.test_archived_release_advances_to_route_check) ... ok
test_current_launcher_rejects_old_release (verify_cell.CellChecks.test_current_launcher_rejects_old_release) ... ok
test_evidence_damage (verify_cell.CellChecks.test_evidence_damage) ... ok
test_limit_boundaries (verify_cell.CellChecks.test_limit_boundaries) ... ok
test_model_scope (verify_cell.CellChecks.test_model_scope) ... ok
test_report_fields (verify_cell.CellChecks.test_report_fields) ... ok
test_session_continuation (verify_cell.CellChecks.test_session_continuation) ... ok
test_synthetic_timing (verify_cell.CellChecks.test_synthetic_timing) ... ok
test_time_parameters (verify_cell.CellChecks.test_time_parameters) ... ok
test_trajectory_kinematics (verify_cell.CellChecks.test_trajectory_kinematics) ... ok
test_histories (verify_changes.ChangeChecks.test_histories) ... ok
test_invalid (verify_changes.ChangeChecks.test_invalid) ... ok
test_metadata (verify_changes.ChangeChecks.test_metadata) ... ok
test_scope (verify_changes.ChangeChecks.test_scope) ... ok
test_stock_and_returns (verify_changes.ChangeChecks.test_stock_and_returns) ... ok
test_abstract_cross_platform (verify_ci.CiChecks.test_abstract_cross_platform) ... ok
test_arm_limit (verify_ci.CiChecks.test_arm_limit) ... ok
test_automatic_budget_break (verify_ci.CiChecks.test_automatic_budget_break) ... ok
test_fresh_sessions (verify_ci.CiChecks.test_fresh_sessions) ... ok
test_input_integrity (verify_ci.CiChecks.test_input_integrity) ... ok
test_invalid_records (verify_ci.CiChecks.test_invalid_records) ... ok
test_local_receipt_boundary (verify_ci.CiChecks.test_local_receipt_boundary) ... ok
test_registration (verify_ci.CiChecks.test_registration) ... ok
test_rehearsal_is_narrow (verify_ci.CiChecks.test_rehearsal_is_narrow) ... ok
test_rosters (verify_ci.CiChecks.test_rosters) ... ok
test_scanner_preserves_privacy (verify_ci.CiChecks.test_scanner_preserves_privacy) ... ok
test_synthetic_placements (verify_ci.CiChecks.test_synthetic_placements) ... ok
test_worker_barrier (verify_ci.CiChecks.test_worker_barrier) ... ok
test_workflow_contract (verify_ci.CiChecks.test_workflow_contract) ... ok
test_yaml_rejections (verify_ci.CiChecks.test_yaml_rejections) ... ok
test_each_incorrect_rule_changes_an_answer (__main__.ComparisonChecks.test_each_incorrect_rule_changes_an_answer) ... ok
test_eighth_suite_and_dependencies (__main__.ComparisonChecks.test_eighth_suite_and_dependencies) ... ok
test_reference_bytes_and_reconstruction (__main__.ComparisonChecks.test_reference_bytes_and_reconstruction) ... ok
test_worked_comparisons (__main__.ComparisonChecks.test_worked_comparisons) ... ok
test_c1_root_member (verify_dependencies.DependencyChecks.test_c1_root_member) ... ok
test_c1_source_locations (verify_dependencies.DependencyChecks.test_c1_source_locations) ... ok
test_c1_untracked_stage_helper (verify_dependencies.DependencyChecks.test_c1_untracked_stage_helper) ... ok
test_c2_injected_concatenations (verify_dependencies.DependencyChecks.test_c2_injected_concatenations) ... ok
test_c2_lexical_cases (verify_dependencies.DependencyChecks.test_c2_lexical_cases) ... ok
test_c3_document_characters (verify_dependencies.DependencyChecks.test_c3_document_characters) ... ok
test_chapter4_docs_and_python (verify_dependencies.DependencyChecks.test_chapter4_docs_and_python) ... ok
test_chapter4_framework_only (verify_dependencies.DependencyChecks.test_chapter4_framework_only) ... ok
test_chapter4_omitted_dependency (verify_dependencies.DependencyChecks.test_chapter4_omitted_dependency) ... ok
test_chapter4_own_computation (verify_dependencies.DependencyChecks.test_chapter4_own_computation) ... ok
test_chapter4_register_stage (verify_dependencies.DependencyChecks.test_chapter4_register_stage) ... ok
test_chapter4_registry_extra_code (verify_dependencies.DependencyChecks.test_chapter4_registry_extra_code) ... ok
test_chapter4_revision (verify_dependencies.DependencyChecks.test_chapter4_revision) ... ok
test_chapter4_shared_computation (verify_dependencies.DependencyChecks.test_chapter4_shared_computation) ... ok
test_chapter4_unlisted_fixture (verify_dependencies.DependencyChecks.test_chapter4_unlisted_fixture) ... ok
test_forbidden_and_unreachable_dependencies (verify_dependencies.DependencyChecks.test_forbidden_and_unreachable_dependencies) ... ok
test_manifest_types_and_stage_contract (verify_dependencies.DependencyChecks.test_manifest_types_and_stage_contract) ... ok
test_missing_case_and_dynamic_references (verify_dependencies.DependencyChecks.test_missing_case_and_dynamic_references) ... ok
test_windows_layout_and_manual_check_syntax (verify_dependencies.DependencyChecks.test_windows_layout_and_manual_check_syntax) ... ok
test_all_eleven_decisions (__main__.DevelopmentChecks.test_all_eleven_decisions) ... ok
test_collect_synthetic_results (__main__.DevelopmentChecks.test_collect_synthetic_results) ... ok
test_evidence_pack_and_non_overwrite (__main__.DevelopmentChecks.test_evidence_pack_and_non_overwrite) ... ok
test_missing_or_ambiguous_evidence (__main__.DevelopmentChecks.test_missing_or_ambiguous_evidence) ... ok
test_required_environment_and_image (__main__.DevelopmentChecks.test_required_environment_and_image) ... ok
test_statistics_inventory_shapes (__main__.DevelopmentChecks.test_statistics_inventory_shapes) ... ok
test_all_ten_wrong_rules_change_outputs (__main__.ErcChecks.test_all_ten_wrong_rules_change_outputs) ... ok
test_exact_reference_bytes_and_coverage (__main__.ErcChecks.test_exact_reference_bytes_and_coverage) ... ok
test_release_and_fifth_suite (__main__.ErcChecks.test_release_and_fifth_suite) ... ok
test_dag (verify_execution.ExecutionChecks.test_dag) ... ok
test_roster_and_scope (verify_execution.ExecutionChecks.test_roster_and_scope) ... ok
test_rotating_rectangles (verify_execution.ExecutionChecks.test_rotating_rectangles) ... ok
test_source_tree_and_flat_receipts (verify_execution.ExecutionChecks.test_source_tree_and_flat_receipts) ... ok
test_speed_and_turn (verify_execution.ExecutionChecks.test_speed_and_turn) ... ok
test_synthetic (verify_execution.ExecutionChecks.test_synthetic) ... ok
test_ungranted_cell (verify_execution.ExecutionChecks.test_ungranted_cell) ... ok
test_approach (verify_faults.FaultChecks.test_approach) ... ok
test_connectivity (verify_faults.FaultChecks.test_connectivity) ... ok
test_histories (verify_faults.FaultChecks.test_histories) ... ok
test_inputs (verify_faults.FaultChecks.test_inputs) ... ok
test_scope (verify_faults.FaultChecks.test_scope) ... ok
test_staff (verify_faults.FaultChecks.test_staff) ... ok
test_checkpoint_defense (verify_flow_gate.FlowGateChecks.test_checkpoint_defense) ... ok
test_input_control (verify_flow_gate.FlowGateChecks.test_input_control) ... ok
test_intervals_and_choice (verify_flow_gate.FlowGateChecks.test_intervals_and_choice) ... ok
test_pose_and_trace_evidence (verify_flow_gate.FlowGateChecks.test_pose_and_trace_evidence) ... ok
test_scope (verify_flow_gate.FlowGateChecks.test_scope) ... ok
test_six_corruptions (verify_flow_gate.FlowGateChecks.test_six_corruptions) ... ok
test_action_keys (verify_flow_pilots.FlowPilotChecks.test_action_keys) ... ok
test_cancelled_transport (verify_flow_pilots.FlowPilotChecks.test_cancelled_transport) ... ok
test_input_rates_and_clocks (verify_flow_pilots.FlowPilotChecks.test_input_rates_and_clocks) ... ok
test_inventories (verify_flow_pilots.FlowPilotChecks.test_inventories) ... ok
test_location_damage (verify_flow_pilots.FlowPilotChecks.test_location_damage) ... ok
test_no_optimistic_alias (verify_flow_pilots.FlowPilotChecks.test_no_optimistic_alias) ... ok
test_pairs (verify_flow_pilots.FlowPilotChecks.test_pairs) ... ok
test_receipt_mutations (verify_flow_pilots.FlowPilotChecks.test_receipt_mutations) ... ok
test_roster (verify_flow_pilots.FlowPilotChecks.test_roster) ... ok
test_source_snapshot (verify_flow_pilots.FlowPilotChecks.test_source_snapshot) ... ok
test_audit_values (verify_gate2.Gate2Checks.test_audit_values) ... ok
test_gate2_baseline_and_rotation (verify_gate2.Gate2Checks.test_gate2_baseline_and_rotation) ... ok
test_gate2_rebuild_packing (verify_gate2.Gate2Checks.test_gate2_rebuild_packing) ... ok
test_gate2_reject_invalid_evidence (verify_gate2.Gate2Checks.test_gate2_reject_invalid_evidence) ... ok
test_gate2_release (verify_gate2.Gate2Checks.test_gate2_release) ... ok
test_gate2_requires_every_lower_close (verify_gate2.Gate2Checks.test_gate2_requires_every_lower_close) ... ok
test_gate2_tiers (verify_gate2.Gate2Checks.test_gate2_tiers) ... ok
test_gate2_unfavorable_and_read_only (verify_gate2.Gate2Checks.test_gate2_unfavorable_and_read_only) ... ok
test_braking_transfer (verify_gate4.Gate4Checks.test_braking_transfer) ... ok
test_design (verify_gate4.Gate4Checks.test_design) ... ok
test_frozen_attempt (verify_gate4.Gate4Checks.test_frozen_attempt) ... ok
test_guard (verify_gate4.Gate4Checks.test_guard) ... ok
test_occupied_windows (verify_gate4.Gate4Checks.test_occupied_windows) ... ok
test_options (verify_gate4.Gate4Checks.test_options) ... ok
test_pair_damage (verify_gate4.Gate4Checks.test_pair_damage) ... ok
test_recovery_damage (verify_gate4.Gate4Checks.test_recovery_damage) ... ok
test_rotation_and_transfer (verify_gate4.Gate4Checks.test_rotation_and_transfer) ... ok
test_scope (verify_gate4.Gate4Checks.test_scope) ... ok
test_transfer_damage (verify_gate4.Gate4Checks.test_transfer_damage) ... ok
test_unroutable_screen (verify_gate4.Gate4Checks.test_unroutable_screen) ... ok
test_archive_compatibility (verify_gate.synthetic_checks.<locals>.GateChecks.test_archive_compatibility) ... ok
test_box_count_preflight_before_launch (verify_gate.synthetic_checks.<locals>.GateChecks.test_box_count_preflight_before_launch) ... ok
test_comparison_mode (verify_gate.synthetic_checks.<locals>.GateChecks.test_comparison_mode) ... ok
test_decision_boundaries (verify_gate.synthetic_checks.<locals>.GateChecks.test_decision_boundaries) ... ok
test_invalid_evidence (verify_gate.synthetic_checks.<locals>.GateChecks.test_invalid_evidence) ... ok
test_post_hoc_reference (verify_gate.synthetic_checks.<locals>.GateChecks.test_post_hoc_reference) ... ok
test_provisional_report_and_rebuild (verify_gate.synthetic_checks.<locals>.GateChecks.test_provisional_report_and_rebuild) ... ok
test_reader_and_manifest (verify_gate.synthetic_checks.<locals>.GateChecks.test_reader_and_manifest) ... ok
test_reference_statistics (verify_gate.synthetic_checks.<locals>.GateChecks.test_reference_statistics) ... ok
test_column (verify_heavy.HeavyChecks.test_column) ... ok
test_load (verify_heavy.HeavyChecks.test_load) ... ok
test_priority_and_fallback (verify_heavy.HeavyChecks.test_priority_and_fallback) ... ok
test_registrations (verify_heavy.HeavyChecks.test_registrations) ... ok
test_selection (verify_heavy.HeavyChecks.test_selection) ... ok
test_spare (verify_heavy.HeavyChecks.test_spare) ... ok
test_aisles (verify_islands.IslandChecks.test_aisles) ... ok
test_external_mode (verify_islands.IslandChecks.test_external_mode) ... ok
test_full_records (verify_islands.IslandChecks.test_full_records) ... ok
test_handler_intervals (verify_islands.IslandChecks.test_handler_intervals) ... ok
test_handling_totals (verify_islands.IslandChecks.test_handling_totals) ... ok
test_mass_and_dimensions (verify_islands.IslandChecks.test_mass_and_dimensions) ... ok
test_release (verify_islands.IslandChecks.test_release) ... ok
test_row_map_and_legacy (verify_islands.IslandChecks.test_row_map_and_legacy) ... ok
test_trajectories (verify_islands.IslandChecks.test_trajectories) ... ok
test_all_samples (verify_island_scene.IslandSceneChecks.test_all_samples) ... ok
test_camera_timing (verify_island_scene.IslandSceneChecks.test_camera_timing) ... ok
test_film_history (verify_island_scene.IslandSceneChecks.test_film_history) ... ok
test_hand_checks (verify_island_scene.IslandSceneChecks.test_hand_checks) ... ok
test_mutations (verify_island_scene.IslandSceneChecks.test_mutations) ... ok
test_scope (verify_island_scene.IslandSceneChecks.test_scope) ... ok
test_sparse (verify_island_scene.IslandSceneChecks.test_sparse) ... ok
test_attach_interrupt_aborts_suspended_process (__main__.LauncherChecks.test_attach_interrupt_aborts_suspended_process) ... ok
test_clear_failure_retains_exit_and_logs (__main__.LauncherChecks.test_clear_failure_retains_exit_and_logs) ... ok
test_default_stage_and_missing_toolbox_exit_zero (__main__.LauncherChecks.test_default_stage_and_missing_toolbox_exit_zero) ... ok
test_failed_check_overrides_process_success (__main__.LauncherChecks.test_failed_check_overrides_process_success) ... ok
test_setting_failure_prevents_launch (__main__.LauncherChecks.test_setting_failure_prevents_launch) ... ok
test_timeout_terminates_only_the_owned_job_and_retains_evidence (__main__.LauncherChecks.test_timeout_terminates_only_the_owned_job_and_retains_evidence) ... ok
test_wait_interrupt_keeps_kill_on_close (__main__.LauncherChecks.test_wait_interrupt_keeps_kill_on_close) ... ok
test_automatic_box_pairs (__main__.LocalReview.test_automatic_box_pairs) ... ok
test_code_zip_in_memory (__main__.LocalReview.test_code_zip_in_memory) ... ok
test_delimiter_checker_itself (__main__.LocalReview.test_delimiter_checker_itself) ... ok
test_documentation_damage_rejected (__main__.LocalReview.test_documentation_damage_rejected) ... ok
test_documentation_integrity (__main__.LocalReview.test_documentation_integrity) ... ok
test_empty_or_commented_assertions_rejected (__main__.LocalReview.test_empty_or_commented_assertions_rejected) ... ok
test_entry_and_s1 (__main__.LocalReview.test_entry_and_s1) ... ok
test_matlab_block_balance (__main__.LocalReview.test_matlab_block_balance) ... ok
test_matlab_delimiters (__main__.LocalReview.test_matlab_delimiters) ... ok
test_matlab_manifest (__main__.LocalReview.test_matlab_manifest) ... ok
test_numeric_contract (__main__.LocalReview.test_numeric_contract) ... ok
test_pallet_pairs (__main__.LocalReview.test_pallet_pairs) ... ok
test_platform_independent_entry (__main__.LocalReview.test_platform_independent_entry) ... ok
test_reference (__main__.LocalReview.test_reference) ... ok
test_rejects_carriage_returns (__main__.LocalReview.test_rejects_carriage_returns) ... ok
test_schema_coverage (__main__.LocalReview.test_schema_coverage) ... ok
test_t1_boundary (__main__.LocalReview.test_t1_boundary) ... ok
test_test_inventory (__main__.LocalReview.test_test_inventory) ... ok
test_version_binding (__main__.LocalReview.test_version_binding) ... ok
test_all_method_links_and_results (__main__.MethodChecks.test_all_method_links_and_results) ... ok
test_all_nine_wrong_ordering_rules (__main__.MethodChecks.test_all_nine_wrong_ordering_rules) ... ok
test_all_ordering_witnesses (__main__.MethodChecks.test_all_ordering_witnesses) ... ok
test_methods_release_and_frozen_code (__main__.MethodChecks.test_methods_release_and_frozen_code) ... ok
test_fixed_and_dense (verify_move.MoveChecks.test_fixed_and_dense) ... ok
test_independent_pose_sample (verify_move.MoveChecks.test_independent_pose_sample) ... ok
test_posture_and_gap_inventory (verify_move.MoveChecks.test_posture_and_gap_inventory) ... ok
test_random_moves (verify_move.MoveChecks.test_random_moves) ... ok
test_reviewed_geometry_and_arm_suite (verify_move.MoveChecks.test_reviewed_geometry_and_arm_suite) ... ok
test_scope_and_collector (verify_move.MoveChecks.test_scope_and_collector) ... ok
test_actor_literal_only (verify_new_pallet.NewPalletChecks.test_actor_literal_only) ... ok
test_first_reports (verify_new_pallet.NewPalletChecks.test_first_reports) ... ok
test_handoff_and_limit (verify_new_pallet.NewPalletChecks.test_handoff_and_limit) ... ok
test_original_moves (verify_new_pallet.NewPalletChecks.test_original_moves) ... ok
test_stage_isolation (verify_new_pallet.NewPalletChecks.test_stage_isolation) ... ok
test_synthetic_projection (verify_new_pallet.NewPalletChecks.test_synthetic_projection) ... ok
test_data_references_stay_local (__main__.OrderChecks.test_data_references_stay_local) ... ok
test_frozen_suites_and_data_test_integration (__main__.OrderChecks.test_frozen_suites_and_data_test_integration) ... ok
test_recall_grid_and_alternative_rules (__main__.OrderChecks.test_recall_grid_and_alternative_rules) ... ok
test_reference_bytes_and_fixture_scope (__main__.OrderChecks.test_reference_bytes_and_fixture_scope) ... ok
test_reject_each_random_function (__main__.OrderChecks.test_reject_each_random_function) ... ok
test_s2_settings_and_output_boundary (__main__.OrderChecks.test_s2_settings_and_output_boundary) ... ok
test_wrong_rules_change_the_answer (__main__.OrderChecks.test_wrong_rules_change_the_answer) ... ok
test_boundaries (verify_oversize.OversizeChecks.test_boundaries) ... ok
test_capacity_and_priority (verify_oversize.OversizeChecks.test_capacity_and_priority) ... ok
test_controls (verify_oversize.OversizeChecks.test_controls) ... ok
test_integration (verify_oversize.OversizeChecks.test_integration) ... ok
test_isolation (verify_oversize.OversizeChecks.test_isolation) ... ok
test_candidate_coverage_and_examples (__main__.PackingChecks.test_candidate_coverage_and_examples) ... ok
test_each_wrong_candidate_rule_changes_the_list (__main__.PackingChecks.test_each_wrong_candidate_rule_changes_the_list) ... ok
test_each_wrong_support_rule_changes_a_verdict (__main__.PackingChecks.test_each_wrong_support_rule_changes_a_verdict) ... ok
test_geometry_archive_and_frozen_versions (__main__.PackingChecks.test_geometry_archive_and_frozen_versions) ... ok
test_support_coverage_and_output_format (__main__.PackingChecks.test_support_coverage_and_output_format) ... ok
test_exact_samples (verify_pilots.PilotChecks.test_exact_samples) ... ok
test_input_identity (verify_pilots.PilotChecks.test_input_identity) ... ok
test_lock_damage (verify_pilots.PilotChecks.test_lock_damage) ... ok
test_pallet_damage (verify_pilots.PilotChecks.test_pallet_damage) ... ok
test_pilot_scope (verify_pilots.PilotChecks.test_pilot_scope) ... ok
test_replay (verify_pilots.PilotChecks.test_replay) ... ok
test_risk_stream (verify_pilots.PilotChecks.test_risk_stream) ... ok
test_sampler_and_stability (verify_pilots.PilotChecks.test_sampler_and_stability) ... ok
test_checker_independence (__main__.PlanChecks.test_checker_independence) ... ok
test_every_diagnostic_is_necessary (__main__.PlanChecks.test_every_diagnostic_is_necessary) ... ok
test_frozen_geometry_and_test_additions (__main__.PlanChecks.test_frozen_geometry_and_test_additions) ... ok
test_plan_reference_and_release (__main__.PlanChecks.test_plan_reference_and_release) ... ok
test_wrong_loading_decisions (__main__.PlanChecks.test_wrong_loading_decisions) ... ok
test_backlog (verify_priority.PriorityChecks.test_backlog) ... ok
test_fixture (verify_priority.PriorityChecks.test_fixture) ... ok
test_ordering (verify_priority.PriorityChecks.test_ordering) ... ok
test_pair (verify_priority.PriorityChecks.test_pair) ... ok
test_scope (verify_priority.PriorityChecks.test_scope) ... ok
test_seconds (verify_priority.PriorityChecks.test_seconds) ... ok
test_chords_and_timing (verify_rack.RackChecks.test_chords_and_timing) ... ok
test_controls (verify_rack.RackChecks.test_controls) ... ok
test_inverse_and_limits (verify_rack.RackChecks.test_inverse_and_limits) ... ok
test_scope (verify_rack.RackChecks.test_scope) ... ok
test_suction_boundaries (verify_rack.RackChecks.test_suction_boundaries) ... ok
test_surface_contact (verify_rack.RackChecks.test_surface_contact) ... ok
test_write_and_detect (verify_rack.RackChecks.test_write_and_detect) ... ok
test_fractional_erc (verify_recall.RecallChecks.test_fractional_erc) ... ok
test_order_and_traces (verify_recall.RecallChecks.test_order_and_traces) ... ok
test_p2_scope (verify_recall.RecallChecks.test_p2_scope) ... ok
test_reference_and_terminal_reachability (verify_recall.RecallChecks.test_reference_and_terminal_reachability) ... ok
test_recall_flow_arm_key (verify_recall_flow.RecallFlowChecks.test_recall_flow_arm_key) ... ok
test_recall_flow_edits (verify_recall_flow.RecallFlowChecks.test_recall_flow_edits) ... ok
test_recall_flow_examples (verify_recall_flow.RecallFlowChecks.test_recall_flow_examples) ... ok
test_recall_flow_exchange (verify_recall_flow.RecallFlowChecks.test_recall_flow_exchange) ... ok
test_recall_flow_refit (verify_recall_flow.RecallFlowChecks.test_recall_flow_refit) ... ok
test_recall_flow_scope (verify_recall_flow.RecallFlowChecks.test_recall_flow_scope) ... ok
test_recall_regression_route_digest (verify_recall_flow.RecallFlowChecks.test_recall_regression_route_digest) ... ok
test_activation_boundary (verify_release.ReleaseChecks.test_activation_boundary) ... ok
test_aisle_replay (verify_release.ReleaseChecks.test_aisle_replay) ... ok
test_b20_incidents (verify_release.ReleaseChecks.test_b20_incidents) ... ok
test_decoder_receipt (verify_release.ReleaseChecks.test_decoder_receipt) ... ok
test_documentation_and_paths (verify_release.ReleaseChecks.test_documentation_and_paths) ... ok
test_film_schedules (verify_release.ReleaseChecks.test_film_schedules) ... ok
test_help_for_every_source (verify_release.ReleaseChecks.test_help_for_every_source) ... ok
test_paired_clock_evidence (verify_release.ReleaseChecks.test_paired_clock_evidence) ... ok
test_pallet_evidence (verify_release.ReleaseChecks.test_pallet_evidence) ... ok
test_prior_replays_protected (verify_release.ReleaseChecks.test_prior_replays_protected) ... ok
test_real_transfer_reference (verify_release.ReleaseChecks.test_real_transfer_reference) ... ok
test_synthetic_previews (verify_release.ReleaseChecks.test_synthetic_previews) ... ok
test_walkthrough_rebuilt (verify_release.ReleaseChecks.test_walkthrough_rebuilt) ... ok
test_writer_profile (verify_release.ReleaseChecks.test_writer_profile) ... ok
test_run_audit_damage (verify_run.RunChecks.test_run_audit_damage) ... ok
test_run_fixed (verify_run.RunChecks.test_run_fixed) ... ok
test_run_random (verify_run.RunChecks.test_run_random) ... ok
test_run_reproduction (verify_run.RunChecks.test_run_reproduction) ... ok
test_run_scope (verify_run.RunChecks.test_run_scope) ... ok
test_s2_each_scalar_and_each_risk_entry (__main__.S2Checks.test_s2_each_scalar_and_each_risk_entry) ... ok
test_s2_invalid_input_never_launches (__main__.S2Checks.test_s2_invalid_input_never_launches) ... ok
test_s2_launcher_success_timeout_and_changed_source (__main__.S2Checks.test_s2_launcher_success_timeout_and_changed_source) ... ok
test_s2_link_and_copy (__main__.S2Checks.test_s2_link_and_copy) ... ok
test_s2_oracle_and_prior_stage (__main__.S2Checks.test_s2_oracle_and_prior_stage) ... ok
test_s2_reuse_missing_extra_and_malformed (__main__.S2Checks.test_s2_reuse_missing_extra_and_malformed) ... ok
test_exact_linear_program (verify_safety.SafetyChecks.test_exact_linear_program) ... ok
test_gate_boundaries (verify_safety.SafetyChecks.test_gate_boundaries) ... ok
test_load_history_and_legacy_traces (verify_safety.SafetyChecks.test_load_history_and_legacy_traces) ... ok
test_random_decks_and_all_removals (verify_safety.SafetyChecks.test_random_decks_and_all_removals) ... ok
test_twelve_layouts (verify_safety.SafetyChecks.test_twelve_layouts) ... ok
test_additional_warehouses (verify_scene.SceneChecks.test_additional_warehouses) ... ok
test_projections (verify_scene.SceneChecks.test_projections) ... ok
test_queue_fix (verify_scene.SceneChecks.test_queue_fix) ... ok
test_read_only_sampling (verify_scene.SceneChecks.test_read_only_sampling) ... ok
test_scene_evidence (verify_scene.SceneChecks.test_scene_evidence) ... ok
test_scene_inputs (verify_scene.SceneChecks.test_scene_inputs) ... ok
test_scene_scope (verify_scene.SceneChecks.test_scene_scope) ... ok
test_exhaustive_worked_values (__main__.SmallChecks.test_exhaustive_worked_values) ... ok
test_fixed_sample_and_release (__main__.SmallChecks.test_fixed_sample_and_release) ... ok
test_precision_and_solver_use (__main__.SmallChecks.test_precision_and_solver_use) ... ok
test_small_mutation_witnesses (__main__.SmallChecks.test_small_mutation_witnesses) ... ok
test_small_suite (__main__.SmallChecks.test_small_suite) ... ok
test_launch_and_freeze_in_scratch (__main__.StageRunChecks.test_launch_and_freeze_in_scratch) ... ok
test_prefix_oracle (__main__.StageRunChecks.test_prefix_oracle) ... ok
test_registration_and_reader_boundary (__main__.StageRunChecks.test_registration_and_reader_boundary) ... ok
test_reject_mutated_rows (__main__.StageRunChecks.test_reject_mutated_rows) ... ok
test_reject_mutated_tune (__main__.StageRunChecks.test_reject_mutated_tune) ... ok
test_timing_boundaries (__main__.StageRunChecks.test_timing_boundaries) ... ok
test_direction (verify_stall.StallChecks.test_direction) ... ok
test_drive (verify_stall.StallChecks.test_drive) ... ok
test_first_cart_lift (verify_stall.StallChecks.test_first_cart_lift) ... ok
test_generators (verify_stall.StallChecks.test_generators) ... ok
test_late_problem_request (verify_stall.StallChecks.test_late_problem_request) ... ok
test_premises (verify_stall.StallChecks.test_premises) ... ok
test_quiet_and_unfinished (verify_stall.StallChecks.test_quiet_and_unfinished) ... ok
test_receipts (verify_stall.StallChecks.test_receipts) ... ok
test_reduced (verify_stall.StallChecks.test_reduced) ... ok
test_scope (verify_stall.StallChecks.test_scope) ... ok
test_coverage (verify_statistics.StatisticsChecks.test_coverage) ... ok
test_damaged_summary (verify_statistics.StatisticsChecks.test_damaged_summary) ... ok
test_distribution (verify_statistics.StatisticsChecks.test_distribution) ... ok
test_floor_and_stack (verify_statistics.StatisticsChecks.test_floor_and_stack) ... ok
test_gates_retain_failures (verify_statistics.StatisticsChecks.test_gates_retain_failures) ... ok
test_hand_pairs (verify_statistics.StatisticsChecks.test_hand_pairs) ... ok
test_input_errors (verify_statistics.StatisticsChecks.test_input_errors) ... ok
test_locked_contrasts (verify_statistics.StatisticsChecks.test_locked_contrasts) ... ok
test_pallet_costs_and_individual_limit (verify_statistics.StatisticsChecks.test_pallet_costs_and_individual_limit) ... ok
test_proposal_duplicates (verify_statistics.StatisticsChecks.test_proposal_duplicates) ... ok
test_registration (verify_statistics.StatisticsChecks.test_registration) ... ok
test_report_faults (verify_statistics.StatisticsChecks.test_report_faults) ... ok
test_supply_clusters (verify_statistics.StatisticsChecks.test_supply_clusters) ... ok
test_two_repair_populations (verify_statistics.StatisticsChecks.test_two_repair_populations) ... ok
test_unequal_neighbors (verify_statistics.StatisticsChecks.test_unequal_neighbors) ... ok
test_unique_destinations (verify_statistics.StatisticsChecks.test_unique_destinations) ... ok
test_weighted_sampling (verify_statistics.StatisticsChecks.test_weighted_sampling) ... ok
test_controls (verify_supply.SupplyChecks.test_controls) ... ok
test_deadlines (verify_supply.SupplyChecks.test_deadlines) ... ok
test_physics (verify_supply.SupplyChecks.test_physics) ... ok
test_queue (verify_supply.SupplyChecks.test_queue) ... ok
test_scope (verify_supply.SupplyChecks.test_scope) ... ok
test_small (verify_supply.SupplyChecks.test_small) ... ok
test_reference_traffic (verify_traffic.TrafficChecks.test_reference_traffic) ... ok
test_route_priorities (verify_traffic.TrafficChecks.test_route_priorities) ... ok
test_stop_rules (verify_traffic.TrafficChecks.test_stop_rules) ... ok
test_traffic_boundaries (verify_traffic.TrafficChecks.test_traffic_boundaries) ... ok
test_traffic_cli (verify_traffic.TrafficChecks.test_traffic_cli) ... ok
test_traffic_damage (verify_traffic.TrafficChecks.test_traffic_damage) ... ok
test_traffic_tracks (verify_traffic.TrafficChecks.test_traffic_tracks) ... ok
test_external_input (verify_two_arms.TwoArmChecks.test_external_input) ... ok
test_grid_and_inventory (verify_two_arms.TwoArmChecks.test_grid_and_inventory) ... ok
test_reject_wrong_evidence (verify_two_arms.TwoArmChecks.test_reject_wrong_evidence) ... ok
test_reject_wrong_input (verify_two_arms.TwoArmChecks.test_reject_wrong_input) ... ok
test_scan_and_load_boundaries (verify_two_arms.TwoArmChecks.test_scan_and_load_boundaries) ... ok
test_two_arm_fixtures (verify_two_arms.TwoArmChecks.test_two_arm_fixtures) ... ok
test_two_arm_scope (verify_two_arms.TwoArmChecks.test_two_arm_scope) ... ok
test_log_edits (verify_warehouse.WarehouseChecks.test_log_edits) ... ok
test_prescribed_sequence (verify_warehouse.WarehouseChecks.test_prescribed_sequence) ... ok
test_warehouse_boundaries (verify_warehouse.WarehouseChecks.test_warehouse_boundaries) ... ok
test_warehouse_examples (verify_warehouse.WarehouseChecks.test_warehouse_examples) ... ok
test_warehouse_exchange (verify_warehouse.WarehouseChecks.test_warehouse_exchange) ... ok
test_warehouse_grid (verify_warehouse.WarehouseChecks.test_warehouse_grid) ... ok
test_warehouse_scope (verify_warehouse.WarehouseChecks.test_warehouse_scope) ... ok
test_warehouse_truck_capacity (verify_warehouse.WarehouseChecks.test_warehouse_truck_capacity) ... ok
test_curve_and_rejection (verify_weak_spots.WeakSpotChecks.test_curve_and_rejection) ... ok
test_damage (verify_weak_spots.WeakSpotChecks.test_damage) ... ok
test_earlier_physical_return (verify_weak_spots.WeakSpotChecks.test_earlier_physical_return) ... ok
test_frozen_physics_and_reduction (verify_weak_spots.WeakSpotChecks.test_frozen_physics_and_reduction) ... ok
test_justification (verify_weak_spots.WeakSpotChecks.test_justification) ... ok
test_last_shipment_is_supplemental (verify_weak_spots.WeakSpotChecks.test_last_shipment_is_supplemental) ... ok
test_registration (verify_weak_spots.WeakSpotChecks.test_registration) ... ok
test_severity (verify_weak_spots.WeakSpotChecks.test_severity) ... ok
test_three_panels (verify_weak_spots.WeakSpotChecks.test_three_panels) ... ok
test_thresholds (verify_weak_spots.WeakSpotChecks.test_thresholds) ... ok
test_unchanged_timing_alerts (verify_weak_spots.WeakSpotChecks.test_unchanged_timing_alerts) ... ok
test_wrong_grade_and_type (verify_weak_spots.WeakSpotChecks.test_wrong_grade_and_type) ... ok

----------------------------------------------------------------------
Ran 370 tests in 582.050s

OK
Text-level checks only. MATLAB was not executed.
wall_s=582.621
exit 0
```

```text
$ python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
codeVersion stored=v17 bundle=v17
computeVersion stored=c16c8e1c655ad2e38 bundle=c16c8e1c655ad2e38
frameworkVersion stored=fb74aeca1d133477c bundle=fb74aeca1d133477c
matlabVersion stored=25.1.0.2943329 (R2025a) bundle=25.1.0.2943329 (R2025a)
platform stored=PCWIN64 bundle=PCWIN64
codeZipSha256 stored=921d6f766581f311ad654eb91a92ce3c378ed71296259c0bec304784642d6ec7 bundle=921d6f766581f311ad654eb91a92ce3c378ed71296259c0bec304784642d6ec7
resultBundleSha256 stored=336c5489b34aeb40fca5cbf5a9590b267748ddd627febf796ae33c37879e4a11 bundle=336c5489b34aeb40fca5cbf5a9590b267748ddd627febf796ae33c37879e4a11
dataSha256 stored=6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc bundle=6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc
frozenSha256 stored=494d496207966693373e7ee7c3529e8649e1fbfe936e28693431cb4225c78960 bundle=494d496207966693373e7ee7c3529e8649e1fbfe936e28693431cb4225c78960
csvSha256 stored=5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a bundle=5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a
Reproduced all four comparisons and gate conditions for 200 orders.
wall_s=3.971
exit 0
```

```text
$ python -B tools/recall_report.py --compare dist/T2_v29_S7_local_results.zip
codeVersion stored=v29 bundle=v29
computeVersion stored=c1709230b687edfeb bundle=c1709230b687edfeb
frameworkVersion stored=fb74aeca1d133477c bundle=fb74aeca1d133477c
matlabVersion stored=25.1.0.2943329 (R2025a) bundle=25.1.0.2943329 (R2025a)
platform stored=PCWIN64 bundle=PCWIN64
codeZipSha256 stored=a390e749220ba78650228325088e600d7cadb101d66c6f689e7ad379f69423c3 bundle=a390e749220ba78650228325088e600d7cadb101d66c6f689e7ad379f69423c3
resultBundleSha256 stored=33d01c3f8dfcde211397a597a149021a28f638cb5add99942193426bf218a2d5 bundle=33d01c3f8dfcde211397a597a149021a28f638cb5add99942193426bf218a2d5
dataSha256 stored=6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc bundle=6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc
frozenSha256 stored=494d496207966693373e7ee7c3529e8649e1fbfe936e28693431cb4225c78960 bundle=494d496207966693373e7ee7c3529e8649e1fbfe936e28693431cb4225c78960
gateCsvSha256 stored=5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a bundle=5df07947ec4e8a75e02d1de10403dbf638541637fd1c3894a2ec2f4aff51a82a
Reproduced 6 controls, 20 scenarios, layouts, motion sequences and all four conditions.
Preliminary local gate 2: qualified
{"collisions": 0, "unstable": 0, "mismatches": 0, "done": [7, 7, 6], "conditions": [true, true, true, true], "qualified": true}
wall_s=191.192
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=4.26
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.689
exit 0
```

```text
$ python -B tools/reference_traffic.py
small-traffic events=34 jobs=8 extraS=0 reroutes=0
rejected-traffic events=66 jobs=16 extraS=25 reroutes=0
shelves-traffic events=204 jobs=56 extraS=180 reroutes=0
busy-traffic events=729 jobs=232 extraS=882 reroutes=0
stops events=237 jobs=66 extraS=701 reroutes=10
Reproduced five warehouses and twenty traffic jams.
wall_s=1.97
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.271
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.499
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.208
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.394
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.135
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.192
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.083
exit 0
```

```text
$ python -B tools/reference_flow_gate.py
Gate 3 synthetic controls match (5 scenarios).
wall_s=0.629
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=3.122
gate 02 events=2494 jobs=489 seconds=2.182
gate 03 events=2613 jobs=513 seconds=4.105
gate 04 events=2900 jobs=570 seconds=8.400
gate 05 events=2958 jobs=580 seconds=6.671
gate 06 events=2537 jobs=498 seconds=4.145
gate 07 events=2318 jobs=455 seconds=5.134
gate 08 events=2417 jobs=472 seconds=5.495
gate 09 events=3240 jobs=636 seconds=10.789
gate 10 events=3178 jobs=626 seconds=15.441
gate 11 events=2722 jobs=536 seconds=11.604
gate 12 events=2440 jobs=478 seconds=7.655
gate 13 events=2526 jobs=494 seconds=6.018
gate 14 events=2797 jobs=549 seconds=7.933
gate 15 events=2770 jobs=542 seconds=44.432
gate 16 events=2758 jobs=539 seconds=21.475
gate 17 events=2296 jobs=449 seconds=6.859
gate 18 events=1832 jobs=356 seconds=2.971
gate 19 events=2301 jobs=448 seconds=14.935
gate 20 events=2733 jobs=532 seconds=6.910
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=60.578
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.351
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.621
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.4
exit 0
```

```text
$ python -B tools/reference_oversize.py
15 synthetic oversize examples reproduced.
wall_s=0.125
exit 0
```

```text
$ python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
Matched 2000 synthetic histories and 10 synthetic report groups. {'items': 19960, 'events': 221069, 'legs': 57567, 'diverted': 622, 'braking': 210, 'returned': 11314, 'sent': 5805, 'rejected': 2841, 'late': 3382}
Synthetic report identical
wall_s=4.497
exit 0
```

```text
$ python -B tools/reference_priority.py
Six service-class controls matched.
wall_s=0.475
exit 0
```

```text
$ python -B tools/priority_report.py --compare out/autopilot/v38-ref out/autopilot/v38-off out/autopilot/v38-on
Local pilot pairs 20 failed runs 0
{'mode': 'stock', 'group': 'urgent', 'count': 10, 'earlier': 9, 'same': 1, 'later': 0, 'missing': 0, 'savedS': 16200, 'delayedS': 0, 'netSavedS': 16200}
{'mode': 'stock', 'group': 'other', 'count': 40, 'earlier': 10, 'same': 13, 'later': 17, 'missing': 0, 'savedS': 18000, 'delayedS': 30600, 'netSavedS': -12600}
{'mode': 'through', 'group': 'urgent', 'count': 10, 'earlier': 0, 'same': 10, 'later': 0, 'missing': 0, 'savedS': 0, 'delayedS': 0, 'netSavedS': 0}
{'mode': 'through', 'group': 'other', 'count': 40, 'earlier': 1, 'same': 39, 'later': 0, 'missing': 0, 'savedS': 1800, 'delayedS': 0, 'netSavedS': 1800}
{'mode': 'both', 'group': 'urgent', 'count': 20, 'earlier': 9, 'same': 11, 'later': 0, 'missing': 0, 'savedS': 16200, 'delayedS': 0, 'netSavedS': 16200}
{'mode': 'both', 'group': 'other', 'count': 80, 'earlier': 11, 'same': 52, 'later': 17, 'missing': 0, 'savedS': 19800, 'delayedS': 30600, 'netSavedS': -10800}
wall_s=0.329
exit 0
```

```text
$ python -B tools/reference_cart.py
Express controls matched. Loaded and empty minima and corner radius (15, 17, 1741.4074767267998)
wall_s=0.736
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.325
exit 0
```

```text
$ python -B tools/reference_changes.py
Order-change controls match.
wall_s=0.65
exit 0
```

```text
$ python -B tools/reference_faults.py
Fault controls matched.
wall_s=0.573
exit 0
```

```text
$ python -B tools/reference_battery.py
Battery controls matched.
wall_s=0.358
exit 0
```

```text
$ python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
Battery pilot runs 80 failed 0
| full | 20 | 144000 | 144000 | 3409 | 0 | 27323 | 43700 | 20 |
| half | 20 | 144000 | 144000 | 3549 | 0 | 226506 | 21265 | 20 |
| thirty | 20 | 144000 | 144000 | 3549 | 0 | 295777 | 11905 | 20 |
| mixed | 20 | 149400 | 149400 | 3417 | 44 | 253115 | 4680 | 20 |
wall_s=0.464
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.526
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.07
exit 0
```

```text
$ python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
Supply pilot 60 failed 0
[{'method': 'fixed', 'earlier': 0, 'equal': 20, 'later': 0, 'lastPlaceS': 115454, 'waitS': 41115, 'emptyS': 160018, 'negotiations': 0, 'medianUs': 0, 'maxUs': 0}, {'method': 'oneway', 'earlier': 14, 'equal': 0, 'later': 6, 'lastPlaceS': 113923, 'waitS': 33764, 'emptyS': 160287, 'negotiations': 4712, 'medianUs': 3239.5, 'maxUs': 70322}, {'method': 'twoway', 'earlier': 16, 'equal': 0, 'later': 4, 'lastPlaceS': 113344, 'waitS': 31711, 'emptyS': 158354, 'negotiations': 4712, 'medianUs': 3805.0, 'maxUs': 21086}]
wall_s=0.708
exit 0
```

```text
$ python -B tools/reference_stall.py
Matched 11 stress controls and 50 reduced opposed examples.
wall_s=2.671
exit 0
```

```text
$ python -B tools/stall_report.py --compare out/autopilot/v44-set2 out/autopilot/v44-directed2 out/autopilot/v44-selected2.jsonl out/autopilot/v44-observed.jsonl
Matched 2200 {'exchanges': 69, 'events': 208939, 'jobs': 34534, 'side': 732, 'reciprocal': 250, 'ticks': 173779, 'calls': 323, 'requests': 2061}
mixed 10000 4000 0 129 152
tight 3000 4000 0 60 78
blocked 3000 4000 0 60 60
recall 2000 4000 0 60 60
low 1000 4000 0 14 21
opposed 1000 4000 1340 60 60
large 200 4000 0 17 20
wall_s=16.57
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=1.641
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 3.818
gate a02_fixed 2448 481 0 3.951
gate a03_oneway 2448 480 0 4.807
gate a02_twoway 2454 483 0 5.106
gate a02_oneway 2456 483 0 5.336
gate a01_fixed 2601 510 0 5.426
gate a03_twoway 2448 480 0 1.582
gate a01_twoway 2601 510 0 6.628
gate a01_oneway 2601 510 0 6.986
gate a04_fixed 2166 425 0 4.023
gate a04_oneway 2166 425 0 4.88
gate a04_twoway 2170 426 0 4.983
gate a06_fixed 2332 459 0 5.38
gate a05_fixed 2891 568 0 7.723
gate a06_oneway 2328 458 0 6.597
gate a05_oneway 2891 568 0 9.011
gate a06_twoway 2327 457 0 6.461
gate a05_twoway 2891 568 0 9.121
gate a07_fixed 2790 546 0 7.546
gate a07_oneway 2788 546 0 8.803
gate a09_fixed 2683 524 1 5.122
gate a07_twoway 2788 546 0 8.523
gate a08_fixed 2225 434 1 8.739
gate a08_oneway 2227 435 1 9.261
gate a08_twoway 2227 435 1 9.141
gate a10_fixed 2575 505 0 5.865
gate a10_oneway 2577 505 0 6.71
gate a09_oneway 2683 524 1 12.343
gate a10_twoway 2570 503 0 6.84
gate b02 2602 510 0 4.785
gate b01 2595 509 0 6.779
gate b03 2456 481 0 5.102
gate b09 2873 565 0 0.373
gate a09_twoway 2683 524 1 12.529
gate b04 2699 530 0 5.533
gate b07 2160 425 0 3.847
gate b06 2165 424 0 4.471
gate b05 2461 486 0 5.465
gate b08 2641 518 0 5.506
gate b10 2379 466 0 4.577
gate b11 2335 460 0 5.041
gate b16 2232 437 0 2.431
gate b12 2563 503 0 5.164
gate b15 2197 429 2 4.014
gate b14 2257 442 0 4.591
gate b13 2378 444 0 6.338
gate b20 1302 231 0 3.569
gate b17 2695 529 0 4.761
gate b18 2447 480 0 4.808
gate b19 2573 503 0 7.424
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=52.897
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=3.501
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
repeat a03_fixed 2448 480 0 3.797
repeat a02_fixed 2460 484 0 3.948
repeat a03_oneway 2448 480 0 4.767
repeat a02_oneway 2460 484 0 5.232
repeat a02_twoway 2460 484 0 5.294
repeat a03_twoway 2448 480 0 1.648
repeat a01_fixed 2601 510 0 5.501
repeat a01_twoway 2601 510 0 6.617
repeat a01_oneway 2601 510 0 6.868
repeat a04_fixed 2170 426 0 4.116
repeat a04_oneway 2162 424 0 4.883
repeat a04_twoway 2162 424 0 4.822
repeat a06_fixed 2343 459 1 5.792
repeat a05_fixed 2891 568 0 7.973
repeat a06_oneway 2332 458 0 6.683
repeat a05_twoway 2891 568 0 8.943
repeat a05_oneway 2891 568 0 9.139
repeat a06_twoway 2344 459 1 6.774
repeat a07_fixed 2786 546 0 7.178
repeat a08_fixed 2227 435 1 5.025
repeat a07_oneway 2786 546 0 9.015
repeat a08_oneway 2230 436 1 5.823
repeat a08_twoway 2226 436 1 5.751
repeat b01 2597 509 0 0.364
repeat a07_twoway 2786 546 0 8.616
repeat a10_fixed 2588 507 1 6.226
repeat b02 2602 510 0 4.794
repeat a10_oneway 2584 507 0 7.135
repeat b03 2465 483 0 5.338
repeat a10_twoway 2584 507 0 7.352
repeat b04 2698 530 0 5.638
repeat b07 2166 425 0 3.843
repeat b09 2881 567 0 0.366
repeat b05 2461 486 0 5.571
repeat b06 2169 425 0 4.865
repeat a09_fixed 2685 524 1 16.931
repeat b08 2638 517 0 5.751
repeat a09_oneway 2683 524 1 18.149
repeat a09_twoway 2683 524 1 18.425
repeat b16 2241 437 0 2.532
repeat b11 2330 458 0 5.275
repeat b17 2697 529 0 1.021
repeat b14 2261 443 0 4.8
repeat b10 2375 465 0 6.171
repeat b12 2571 505 0 6.219
repeat b19 2574 504 0 2.025
repeat b13 2334 433 0 6.918
repeat b20 1330 236 0 2.428
repeat b18 2458 482 0 4.982
repeat b15 2192 428 1 10.852
Rebuilt all 50 S10 controls, qualified True failed []
wall_s=54.839
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
S10 v45 cfcff680e49e8b682 reports=identical qualified=True failed=[]
wall_s=3.421
exit 0
```

```text
$ python -B tools/reference_pallet.py
pilot E1/E2 uniform, enumeration, sampling and capacity controls matched.
wall_s=0.315
exit 0
```

```text
$ python -B tools/reference_repair.py
pilot repair motion and stability examples matched.
wall_s=1.99
exit 0
```

```text
$ python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
pilot 10 files, E1/E2 50 orders each with four rates, E4 {'scenarios': 297, 'missing': 3, 'independent': 100, 'singleRemovals': 2357, 'independentRemovals': 100, 'disagreements': 73, 'kinds': {'4': 50, '5': 50, '6': 50, '1': 49, '2': 49, '3': 49}, 'restoreFailures': {'0': 59, '1': 232, '2': 6}, 'rebuild': {'automatic': 73, 'moves': 4607, 'seconds': 69670.79058783219, 'added': 2, 'minMargin': 5}, 'restore': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}, 'local': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}}
wall_s=25.096
exit 0
```

```text
$ python -B tools/reference_jitter.py
Physical feed prefix, timed pickup and drop and common-carton controls matched.
wall_s=0.443
exit 0
```

```text
$ python -B tools/reference_flow_experiments.py
pilot E3 settings, E5 levels, E8 windows and synthetic controls matched.
wall_s=0.31
exit 0
```

```text
$ python -B tools/flow_pilot_report.py --compare out/autopilot/v47-controls
pilot S14 {'ok': 1080, 'reproduced': 1080, 'events': 3353528, 'jobs': 507439, 'delays': 930354}
pilot S15 {'ok': 280, 'reproduced': 94, 'events': 669455, 'jobs': 131298, 'delays': 0}
pilot S16 {'ok': 220, 'reproduced': 80, 'events': 526281, 'jobs': 103242, 'delays': 0}
pilot checked 360 E3 triplets, 280 E5 observations and 210 E8 slots
wall_s=67.786
exit 0
```

```text
$ python -B tools/reference_execution.py
Four synthetic floor schedules and eight grant tables matched.
wall_s=0.344
exit 0
```

```text
$ python -B tools/warehouse_model_report.py --compare
E7 s01 63 60 [36001, 36001] clearance mm 113.8253636405585
E7 s02 378 514 [36001, 36001] clearance mm 101.62513674910801
E7 s03 1130 1739 [36001, 36001] clearance mm 93.29803251854929
E7 s04 2148 3617 [36001, 36001] clearance mm 94.47492171490313
E7 g02 21036 38504 [174534, 174611] clearance mm 90.77078773805974
E7 g05 26509 46148 [263013, 263090] clearance mm 97.97276464355565
E7 g17 19188 35296 [160002, 160079] clearance mm 88.19720900851802
All recorded profiles and precedence graphs matched {'samples': 1483337, 'near': 2400, 'trials': 14, 'cartons': 1604, 'decks': 98}
wall_s=21.009
exit 0
```

```text
$ python -B tools/reference_scenarios.py
random 60 invalid [(5, 'overlap'), (12, 'overlap'), (16, 'overlap'), (19, 'overlap'), (21, 'overlap'), (37, 'overlap'), (46, 'fleet'), (52, 'overlap'), (57, 'overlap')]
rule 60 invalid []
ai 60 invalid []
wall_s=0.319
exit 0
```

```text
$ python -B tools/reference_weak_spots.py
Weak-spot schema, hand projection and 46 reduced duration controls matched.
wall_s=2.603
exit 0
```

```text
$ python -B tools/weak_spot_report.py --compare
before ced9bba4ef0606cf6 180 attempts, 46 distinct groups. {'events': 38898, 'jobs': 6409, 'compared': 342, 'valid': 171, 'rejected': 9}
random invalid 9 first 1 L0-L4 [29, 22, 0, 0, 0] unique L1-L4 [21, 0, 0, 0]
rule invalid 0 first 5 L0-L4 [49, 11, 0, 0, 0] unique L1-L4 [10, 0, 0, 0]
ai invalid 0 first 13 L0-L4 [44, 16, 0, 0, 0] unique L1-L4 [16, 0, 0, 0]
after ced9bba4ef0606cf6 180 attempts, 46 distinct groups. {'events': 38898, 'jobs': 6409, 'compared': 342, 'valid': 171, 'rejected': 9}
random invalid 9 first 1 L0-L4 [29, 22, 0, 0, 0] unique L1-L4 [21, 0, 0, 0]
rule invalid 0 first 5 L0-L4 [49, 11, 0, 0, 0] unique L1-L4 [10, 0, 0, 0]
ai invalid 0 first 13 L0-L4 [44, 16, 0, 0, 0] unique L1-L4 [16, 0, 0, 0]
Reductions {'events': 3215, 'jobs': 402, 'compared': 92, 'valid': 46, 'attempts': 2251, 'final': 271, 'deletions': 352, 'searchExceptions': 0}
wall_s=2.137
exit 0
```

```text
$ python -B tools/reference_statistics.py
Five synthetic paired controls, three interval methods and 10000 replicates matched.
wall_s=0.285
exit 0
```

```text
$ python -B tools/reference_figures.py
Recomputed 12 figure datasets with 923 rows
E2 n 50 mean difference -0.13460560988244 interval selection undecided
E3 n 10 mean difference -9.03333333333344 interval selection undecided
E4 n 22 mean difference -389.20128075872725 interval selection undecided
wall_s=0.793
exit 0
```

```text
$ python -B tools/interval_report.py --compare
Matched 24000 samples, 72000 intervals and all 36 tail tallies. Max absolute discrepancy 8.554268404736831e-14
wall_s=1.968
exit 0
```

```text
$ python -B tools/figure_report.py --compare
01_floor 35 rows 256 colors 51 text objects
02_erc 3 rows 256 colors 30 text objects
03_e1_sampling 476 rows 256 colors 31 text objects
04_e2_tradeoff 80 rows 256 colors 61 text objects
05_e2_differences 50 rows 256 colors 45 text objects
06_e3_supply 36 rows 256 colors 66 text objects
07_e4_repair 9 rows 256 colors 56 text objects
08_e5_stress 28 rows 256 colors 76 text objects
09_e8_recall 7 rows 256 colors 36 text objects
10_e6_discovery 180 rows 256 colors 33 text objects
11_e7_timing 14 rows 256 colors 65 text objects
12_gates 5 rows 256 colors 27 text objects
270 visible number and caption checks matched.
Read back 12 PNGs and SVGs, 577 labels. README and linked pilot page match 19 CSV claims. Max numeric error 1.8189894035458565e-12
wall_s=2.345
exit 0
```

```text
$ python -B tools/make_tables.py --compare
README and linked pilot claims matched 19
Matched all figure data, maximum absolute difference 1.8189894035458565e-12
Verified 5 Markdown files in pilot mode.
wall_s=2.006
exit 0
```

```text
$ python -B tools/reference_ci.py
Ten partition examples including the 256-worker boundary matched.
wall_s=0.133
exit 0
```

```text
$ python -B tools/ci_workflows.py --compare
Verified 6 manual templates, 44 independent Python entries, 84 artifact uploads in the plan. Historical payload estimate 41467673 budget 126975538 bytes.
wall_s=0.148
exit 0
```

```text
$ python -B tools/ci_inputs.py --compare
Verified local historical MATLAB source trees and computation digests {'s9': 187, 's10-first': 293, 's10-repeat': 294, 's17': 367, 's18': 387}
wall_s=0.772
exit 0
```

```text
$ python -B tools/compare_platforms.py --compare
s6 {"checkpoints": 201, "compute": "c16c8e1c655ad2e38", "continuous": 5828, "exact": 15820, "hostTimings": 3400, "maxAbsolute": 0, "sameHostLabel": true, "stage": "S6"}
s7 {"checkpoints": 27, "compute": "c1709230b687edfeb", "continuous": 30776, "exact": 23244, "hostTimings": 52, "maxAbsolute": 0, "sameHostLabel": true, "stage": "S7"}
s9 {"checkpoints": 21, "compute": "c3b1eaf4a9f9d47c8", "continuous": 7862, "exact": 97281, "hostTimings": 20, "maxAbsolute": 0, "sameHostLabel": true, "stage": "S9"}
s10-first {"checkpoints": 51, "compute": "cb80caf56a5ecc870", "continuous": 1998, "exact": 242881, "hostTimings": 0, "maxAbsolute": 0, "sameHostLabel": true, "stage": "S10"}
s10-repeat {"checkpoints": 51, "compute": "cfcff680e49e8b682", "continuous": 5417, "exact": 244504, "hostTimings": 0, "maxAbsolute": 0, "sameHostLabel": true, "stage": "S10"}
Same-host packaging checks only. No other platform was run.
wall_s=0.935
exit 0
```

```text
$ python -B tools/rehearse_ci.py --compare
Rehearsal 20261229-170708-716852-JST v52 Python steps 47 S1 tests 614 local status ERROR S1 complete False hosted False
Read back five archived decisions, including the failed B06 and the separate repeat.
wall_s=10.399
exit 0
```

```text
$ python -B tools/scan_release.py --compare
{"checkoutMaximumBytes": 128360, "checkoutPaths": 917, "codeFiles": 634, "head": "8dc750ecaf55a5a930bc4d98b27261ed0f1c41b0", "identities": {"affectedCommits": 8, "authorEmailFields": 6, "bothOther": 6, "commits": 130, "commitsWithEmail": 6, "committerEmailFields": 6, "identityFields": 14, "noreplyOnlyCommits": 122, "otherAuthor": 8, "otherCommitter": 6, "otherNonDomainFields": 2, "reachableAffected": 8, "reachableCommits": 127, "reflogOnlyCommits": 3, "uniqueNonNoreplyEmails": 1, "uniqueOtherIdentities": 2}, "limitPerSection": 120, "limitations": "Paths and matching values are masked where sensitive. The scan cannot determine authorship, rights or absence of secrets.", "maximumBytes": 130896, "scope": "Checkout plus every commit reachable from local refs and reflogs", "totals": {"checkout": {"code_provenance_review": 1, "possible_raw_excerpt": 32, "raw_carton_object": 470}, "historicalBlobs": {"code_provenance_review": 1, "possible_raw_excerpt": 73, "raw_carton_object": 562}}, "trees": 128, "uniqueBlobs": 2657, "unreadObjects": 0}
Read-only inventory. Counts need manual review. No publication decision.
wall_s=11.761
exit 0
```

```text
$ python -B tools/reference_release.py
walkthrough.json 16971 bec57be3fab7a424e3ee09b87aa529965cccc81c0d8251975d21d599f3070cf1
walkthrough_b20.json 27647 af7a072cb1667086ff27dabe3c2f8586c2841850f99adbd451d4bd478e70061e
fixed 82 14 221 978
twoway 82 14 219 976
Workcell ticks 16966 turns [-180, -180, 180] grip [3.376, 17.024, 24.928] release [11.338000000000001, 21.074, 30.8]
Rack duration, pick and place (59.624090965769774, [5.671287739784599, 39.07238701523697], [23.66578997724966, 53.94099754227159])
Synthetic walkthroughs matched, including all B20 events.
wall_s=1.312
exit 0
```

```text
$ python -B tools/release_report.py --compare
Aisle seconds 3601 vehicle occupancy differences vs old overlay 265
overview 3600 frames 119.9998667 s 26390494 bytes 98357d14e9f1ba6b06284bef623bb0cc0d0205f5428f64b3238d845669d7c731
cell 720 frames 23.9999667 s 5616574 bytes e87e11c1f3298d71e595c996cb4929281566b7733b8d7ca2ea98543644769c6a
rack 895 frames 29.8333000 s 9707611 bytes 45d3f28dd1ab9763f420309499d4c75c88e37759496dc7d862f9c736b97be24c
timing 900 frames 29.9999667 s 6192638 bytes d57790875da8d9cc24f9fa69457b739d1c4865e235b453ef9e1a049465a4f6b6
aisle 720 frames 23.9999667 s 2700687 bytes 40308638789ab451f62fcb53a9dc507c29e42e61a452fc0fc6691bfe14a1f453
cart 720 frames 23.9999667 s 2858240 bytes 229c2c70e16fb202a48c8383bcbae75b25d94231667ee7fa2d5eaed20617f96d
H.264 only, 1920 x 1080, 30 fps nominal. 7555 frames 85 source samples 53466244 bytes. Decoder receipts and local inventory match.
wall_s=1.072
exit 0
```
