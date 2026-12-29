# Warehouse capacity | v57 pilot

The [pilot design](capacity_pilot.md) specifies the panel, endpoint contrasts, service assumptions, hand checks and local replay. The first 50 tuning ranks are the only non-synthetic input. Only the existing, authenticated numeric pilot manifest is staged in the private MATLAB copies. No new stage, gate, equipment allocation or dispatch policy is introduced.

## Checks

- Run the [MATLAB suite](../tests/capacityTest.m) on the four [examples](../tests/fixtures/capacity.json). The second stock trace also exercises the independent [failure tests](../tools/verify_capacity.py). The earlier timing controls remain registered.
- Use 1000 synthetic five-order warehouses. Case i has seed 2027570000 + i. The first three values of a seeded permutation of 512 select fleet size, width and rack time by residues modulo 5, 5 and 6, respectively. Even indices have stock before notice. With seed plus 30 take another permutation. Consume one entry per order for 1 plus residue modulo 3 cartons. Each carton consumes four entries. Take residues modulo 101, 61, 121 and 6, then add 500, 340, 100 and 2 for length, width and height in mm and mass in kg.
- Compare every keyed run. Reconstruct usable addresses, service and custody clocks, per-island counts, robot assignment intervals, loads, departure clocks, signed differences and paired eligibility from the inputs and trace. Compare all events, jobs, tracks, decks, arrivals, workload, requests and lane assignments with the Python engine. The observer reads no route or placement choices from the independent engine. Compare both original v33 warehouse collections as a separate regression.
- Run local S1, then the fixed tuning panel using compare_capacity and reference_capacity. The independent Python implementation supplies a rack service duration in its explicit fixed-supply input. The default clock remains unchanged. In MATLAB only the local duration changes and all normal audits remain in force.
- Keep every accepted plan and matched arrival order fixed within a group. Compare the ten ordinary reference histories to S16. Inspect the [report builder](../tools/capacity_report.py) and read the saved drawing at full size before completion. All numerical findings remain pilot.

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
```

## Execution evidence (JST, UTC+9)

Source commit `fefdfac5a4ec87cbf2988d814c9c49d7e2c9916d`. Resolve the final evidence commit with `git log -1 --format=%H p5-capacity-pilot -- docs/review_v57.md`. The full final hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. All 632 S1 tests passed in 977.7267377 s. The full S1 run took 1012.25 s. Computation `c049d1e39bfe1459c`. The local development check passed. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left S1 at ERROR with s1_complete false. MATLAB exited 1 and the launcher exited 0. Formal verification was not run. The 68 command exit codes were all zero. The Python suite passed 406 checks in 552.81 s wall time.

Code `dist/p1_code_v57.zip` SHA-256 `174f2ac76ffe38de2b45091498a1e7d6a06a66fee2646f7d35f1e4ca765f3419`. Result `dist/T2_v57_S1_local_results.zip` SHA-256 `3049706e7a3c2e01943cf0e9b71be8356a7e88d2924d2fa64cf8f9141c7107b6`.

### Findings

All 1500 MATLAB and Python tuning runs agreed over 3596263 events and 705009 vehicle jobs. There were 699611 rack operations. The 2357 cartons in the ten input groups account for 353550 carton instances across the panel. All 10 nominal histories matched the retained S16 no-withdrawal runs including event order, routes, placements and reports. There were no stalls, missed orders, manual transfers or late orders in the tuning panel. See the [analysis](capacity_pilot.md#observed-pilot), [drawing](../results/capacity_pilot.svg) and [table](../results/capacity_pilot.csv). The local panel57.py re-read all 150 cells, all numeric columns and all cell labels independently. MATLAB rendered the drawing at 1800 by 1230 for inspection. Times in the table are seconds and the chart uses minutes.

The fixed contrast favors more vehicles over these tested ranges. The end-time gains were 2538 s over 300 fleet pairs, 1344 s over 300 width pairs and 583.2 s over 250 rack pairs. There were 13, 96 and 169 tied end times. Five rack pairs sealed later when service was faster. Single steps also have adverse cases. Four six-to-seven vehicle comparisons, four five-to-six feed comparisons and three 36-to-30 second comparisons finished later. The group-seven case below shows the truck opening crossed by a two-pallet order. Shared inputs preclude treating the 1500 outcomes as independent. All findings are pilot. No case was added, substituted, dropped or used to change an operating rule.

The 1000 separate synthetic cases agreed across 115806 events, 18434 vehicle jobs and 14478 rack services. The first preflight passed a character row to the string-only control and was rejected before any trial. The entry point now converts character rows before validation. The next 25 cases, the eight new MATLAB tests and all 31 focused source checks passed. The hand checks and design precede the tuning run. The local diagram mock used artificial values for a layout check only and is excluded from all findings.

Fourteen local Python mutations tested rack timing and counters, input restrictions, ordering, seed, notice, design assignment, sign and incomplete pairing. Fifteen private MATLAB mutations changed the group boundary, row index, available capacities, rack times, permutations, notice, service assignment, input identity and metrics. All were detected. Separate recorded-history mutations exercise intake, dispatch, lost cartons, service clocks, eligibility, digest and metric checks. The normal 42-second oracle and private maps remain independent. No warehouse stage was added.

### First acceptance and registration

The first full acceptance at 2820072b6db3a03df0807dfd60b8845798bc5022 ran the transition comparison successfully. Command two ran 406 tests. The workflow contract and rehearsal inventory checks both rejected a missing entry in the inactive Python template. The first S1 result was a local pass on all 632 tests in 655.531 seconds overall with ERROR for missing normcdf. Both ZIPs and the failed receipt were retained under out/autopilot. A check before the registration edit verified the exact two-line addition. The generator now includes reference_capacity.py in its original alphabetical position. All sixteen focused template checks passed. No check was removed, skipped or weakened.

The registered source differs only in the dormant template, pilot documentation, decisions and the two new results. The exact bytes of all MATLAB functions, tests, Python tools, archived simulation sources, stage versions and input files are unchanged. A direct ZIP member comparison found only the updated two documents and template inside the second package. Retain all 1500 fixed physical trials and earlier controls. Repeating those measurements would contribute no independent trial. The complete S1 run and acceptance list were repeated on the registered package.

The additional clean local rehearsal at fefdfac5a4ec87cbf2988d814c9c49d7e2c9916d passed all 51 steps. Its input tree initially contained no order data, previous output, private project settings or active workflow. The complete updated ZIP was byte-identical to the main run. Its separate 632 tests passed with the same local Statistics probe limitation. All eight archived source rosters and all five historical decisions were checked. This includes the failed first Gate 4 and the repeat on previously observed inputs. The isolated Python suite took 894.89 s within its existing 900 s limit while normal S1 was also running. Subsequent acceptance ran separately. No external runner was used.

The fixed v33 regression matched 1040 earlier warehouse histories, 391753 events, 68647 vehicle jobs and 43 last-resort recoveries. No event, route or placement difference or replay finding was reported. The timing of these checks does not contribute to the simulation clock. The operating stage definitions, frozen inputs, earlier fixtures and all earlier results are intact.

### Changed files (58)

```text
README.md
ci/python-checks.yml
docs/api/cd.md
docs/api/index.md
docs/capacity_pilot.md
docs/decisions.md
docs/genai/log.md
docs/genai/log_2.md
docs/index.md
docs/quality.md
docs/review_v57.md
results/capacity_pilot.csv
results/capacity_pilot.svg
src/+rap/capacityDesign.m
src/+rap/capacityTrial.m
src/+rap/codeVersion.m
src/+rap/probeS1.m
stage_versions.json
tests/capacityTest.m
tests/fixtures/capacity.json
tests/fixtures/capacity_trace.json
tools/capacity_audit.py
tools/capacity_plot.py
tools/capacity_report.py
tools/compare_capacity.m
tools/package_t1.py
tools/reference_capacity.py
tools/reference_islands.py
tools/run_local.py
tools/verify_arm.py
tools/verify_battery.py
tools/verify_capacity.py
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
tools/verify_run.py
tools/verify_safety.py
tools/verify_scene.py
tools/verify_stall.py
tools/verify_stress.py
tools/verify_supply.py
tools/verify_t1.py
tools/verify_traffic.py
tools/verify_two_arms.py
tools/verify_warehouse.py
```

### Local output

```text
Only CI template change ['+       - name: "Check reference_capacity.py"', '+         run: "python -B tools/reference_capacity.py"']
New S1 members ['src/+rap/capacityDesign.m', 'src/+rap/capacityTrial.m', 'tests/capacityTest.m', 'tests/fixtures/capacity.json', 'tests/fixtures/capacity_trace.json']
All operating stages and framework match prior release
v57-capSyn1 2026-12-30T02:11:46.835451+09:00 2026-12-30T02:15:20.602233+09:00 213.767
v57-capSyn2 2026-12-30T02:11:46.836928+09:00 2026-12-30T02:15:04.928484+09:00 198.092
v57-old571 2026-12-30T02:15:35.363304+09:00 2026-12-30T02:22:47.392443+09:00 432.029
v57-old572 2026-12-30T02:15:35.390835+09:00 2026-12-30T02:23:17.600863+09:00 462.21
v57-damaged1 2026-12-30T02:34:32.091094+09:00 2026-12-30T02:34:49.415494+09:00 17.324
v57-capPilot1 2026-12-30T02:35:06.282283+09:00 2026-12-30T04:23:52.105700+09:00 6525.823
v57-capPilot2 2026-12-30T02:35:06.283600+09:00 2026-12-30T04:24:00.814539+09:00 6534.531
v57-pilot571 2026-12-30T04:24:42.787912+09:00 2026-12-30T04:24:53.283923+09:00 10.496
Artifact results/capacity_pilot.csv 19797 586685297d53e96c01e6a9b2872b40024fccdbff9b818b1619feef5bf0e95436
Artifact results/capacity_pilot.svg 68360 bbc3e39ba3e18acc640c6f516c600848e686e6cce7207c301d57d26f22889651
Artifact out/autopilot/pilot57.png 282868 581cf6cac4ffb4f36f76357f28d4a0805dfb9a4dbcca2fa41b2439bb67ad828c
Artifact out/autopilot/v57-commands/02.json 38453 f268847242005f9f99ae7e5b04e8a2607b149806b7e57bf654d35355c2ed62a1
Artifact out/autopilot/v57-before-registration/p1_code_v57.zip 2733903 7277cb13c1b7c8e6aecea60c9954b42e5aa35fade2c93e90cbbed622f5375959
Artifact out/autopilot/v57-before-registration/T2_v57_S1_local_results.zip 74997 c519a858091e76b38242f000455f1193909cbefcce1801aa26f4f705c7bfccb1

Reference roster 1500 distinct case digests {'ok': 1500} intact groups 10 S16 anchors 10
Ordered reference digest 72297e1ba89749cefb963a41457085086c8fcf6582d094203dd73d14352ebd1f
pilot replay synthetic 250
pilot replay synthetic 500
pilot replay synthetic 750
pilot replay synthetic 1000
pilot synthetic {'trials': 1000, 'events': 115806, 'jobs': 18434, 'rackOperations': 14478, 'held': 0} paired trace digest 6003725513463acbb9676db568c45eb9180c0ef6bd62730932fa8c09664a6048
Elapsed 10.9709516

pilot replay tuning 250
pilot replay tuning 500
pilot replay tuning 750
pilot replay tuning 1000
pilot replay tuning 1250
pilot replay tuning 1500
pilot tuning {'trials': 1500, 'events': 3596263, 'jobs': 705009, 'rackOperations': 699611, 'held': 0, 'anchors': 10} paired trace digest 17bc04ae417e4b0a2cdf0e7112f71627d1da3dad971989e325b83aa8b4b6143e
pilot fleet {'pairs': 300, 'end': 2538, 'seal': 2580.3166666666666, 'late': 0, 'gain': 287, 'same': 13, 'loss': 0, 'low': 0, 'high': 5400}
pilot feeds {'pairs': 300, 'end': 1344, 'seal': 1360.9833333333333, 'late': 0, 'gain': 204, 'same': 96, 'loss': 0, 'low': 0, 'high': 3600}
pilot rack {'pairs': 250, 'end': 583.2, 'seal': 666.944, 'late': 0, 'gain': 81, 'same': 169, 'loss': 0, 'low': 0, 'high': 1800}
Elapsed 26.8970931

Detected counter only Reference rack work
Detected duration only Different reference events
Detected one second short Different reference events
Detected input contract accept fractional type
Detected input contract allow odd clock
Detected divmod(index-1 at tuning 147 Pilot controls
Detected recipe("S16",g+1) at tuning 151 Pilot controls
Detected 2027570000+index at synthetic 1 Pilot controls
Detected int(index%2==0) at synthetic 1 Pilot controls
Detected draws[0] at synthetic 2 Pilot controls
Detected draws[1] at synthetic 1 Pilot controls
Detected TIMES[draws[2] at synthetic 1 Pilot controls
Detected reversed savings sign
Detected survivor-only mean
All 14 purposeful reference mutations detected.
Detected MATLAB design mutation 1 with boundary or synthetic fixture
Detected MATLAB design mutation 2 with boundary or synthetic fixture
Detected MATLAB design mutation 3 with boundary or synthetic fixture
Detected MATLAB design mutation 4 with boundary or synthetic fixture
Detected MATLAB design mutation 5 with boundary or synthetic fixture
Detected MATLAB design mutation 6 with boundary or synthetic fixture
Detected MATLAB design mutation 7 with boundary or synthetic fixture
Detected MATLAB design mutation 8 with boundary or synthetic fixture
Detected MATLAB trial mutation 1 by metrics, digest or rack audit
Detected MATLAB trial mutation 2 by metrics, digest or rack audit
Detected MATLAB trial mutation 3 by metrics, digest or rack audit
Detected MATLAB trial mutation 4 by metrics, digest or rack audit
Detected MATLAB trial mutation 5 by metrics, digest or rack audit
Detected MATLAB trial mutation 6 by metrics, digest or rack audit
Detected MATLAB trial mutation 7 by metrics, digest or rack audit
Mutation screen passed for 15 variants and original control.
Panel readback {'ok': 1500} {'events': 3596263, 'jobs': 705009, 'cartons': 353550, 'held': 0, 'stages': 699611} distinct carton count 2357 max end beyond shipment 0
Verified every metric and plot label in 150 cells
results/capacity_pilot.csv 19797 586685297d53e96c01e6a9b2872b40024fccdbff9b818b1619feef5bf0e95436
results/capacity_pilot.svg 68360 bbc3e39ba3e18acc640c6f516c600848e686e6cce7207c301d57d26f22889651
fleet n 300
metric 0 mean 2538 positive/tie/negative 287 13 0 per group [1560, 3000, 3000, 3120, 2820, 3360, 1740, 2220, 2940, 1620]
metric 2 mean 2580.3167 positive/tie/negative 300 0 0 per group [1899.533, 2655.4, 2732.967, 3164.267, 2961.767, 3225.833, 2132.4, 2332.2, 2403.733, 2295.067]
metric 3 mean 0 positive/tie/negative 0 300 0 per group [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
metric 4 mean 800.6867 positive/tie/negative 256 0 44 per group [444.667, 1018.867, 657.533, 823.3, 809.533, 1070.833, 697.167, 665.267, 1343.8, 475.9]
metric 9 mean 12.26 positive/tie/negative 112 126 62 per group [-30.6, 15, -3, 47.4, 56.2, 14.6, 40.2, -29, 32.8, -21]
Endpoint conditional mean range (900, (3, 2, 60)) (3240, (3, 3, 30))
Consecutive pairs, mean seconds saved at end and seal [(3, 4, 1482, 1473.43), (4, 5, 630, 610.91), (5, 6, 264, 326.753), (6, 7, 162, 169.223)]
feed n 300
metric 0 mean 1344 positive/tie/negative 204 96 0 per group [1020, 1440, 1320, 1500, 1500, 1680, 900, 1500, 1440, 1140]
metric 2 mean 1360.9833 positive/tie/negative 300 0 0 per group [1244.367, 1279.933, 1377.433, 1340.267, 1385.167, 1509.833, 1177.733, 1537.3, 1581.9, 1175.9]
metric 3 mean 0 positive/tie/negative 0 300 0 per group [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
metric 4 mean 6743.7567 positive/tie/negative 300 0 0 per group [5511.233, 6929.933, 7078.433, 7933, 7729.733, 8146.4, 5538.5, 6061.233, 6083.6, 6425.5]
metric 9 mean 2.7 positive/tie/negative 100 113 87 per group [6.4, -0.8, 16.6, -30.4, -9.6, 11.2, -3.4, 10.6, -37.4, 63.8]
Endpoint conditional mean range (540, (3, 2, 30)) (2700, (6, 2, 60))
Consecutive pairs, mean seconds saved at end and seal [(2, 3, 834, 862.827), (3, 4, 342, 305.763), (4, 5, 138, 137.173), (5, 6, 30, 55.22)]
rack n 250
metric 0 mean 583.2 positive/tie/negative 81 169 0 per group [360, 648, 576, 648, 792, 720, 288, 504, 720, 576]
metric 2 mean 666.944 positive/tie/negative 244 1 5 per group [667.84, 724.64, 621.24, 624.52, 783.48, 740.88, 545.08, 638.36, 712.64, 610.76]
metric 3 mean 0 positive/tie/negative 0 250 0 per group [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
metric 4 mean 3362.396 positive/tie/negative 250 0 0 per group [2723.44, 3450.2, 3550.8, 3757.04, 3878.28, 4173.68, 2715.48, 3076.28, 3114.04, 3184.72]
metric 9 mean 1843.08 positive/tie/negative 250 0 0 per group [1546.8, 1893.6, 1892.4, 2107.2, 2080.8, 2226, 1504.8, 1696.8, 1800, 1682.4]
Endpoint conditional mean range (0, (3, 6, 60)) (1800, (7, 2, 60))
Consecutive pairs, mean seconds saved at end and seal [(60, 54, 172.8, 191.852), (54, 48, 151.2, 162.1), (48, 42, 129.6, 132.176), (42, 36, 100.8, 101.188), (36, 30, 28.8, 79.628)]
Setting (7, 6, 42) [5400, 5400, 3678.1, 0, 2387.7, 7716.8, 18066.7, 464.2, 19496.4, 2595.6, 469.7, 2393.1, 11.9, 0, 235.7]
Setting (7, 6, 30) [5400, 5400, 3614.2, 0, 1460.5, 7674.3, 18030.1, 463.7, 13911, 1839, 469.4, 2392, 11.9, 0, 235.7]
Setting (7, 6, 60) [5760, 5760, 4215.5, 0, 4435.8, 8680.3, 17574.3, 459.7, 27582, 3666, 469.7, 2389, 11.9, 0, 235.7]
Setting (7, 2, 42) [7200, 7200, 5577.6, 0, 8724.7, 8934.5, 17065.8, 470.5, 19761, 2587.2, 471.1, 2404.2, 11.9, 0, 235.7]
Setting (3, 6, 42) [8280, 8280, 6778.1, 0, 3779.1, 7299.1, 19323.2, 464.6, 19513.2, 2591.4, 469.5, 2396.3, 11.9, 0, 235.7]
Setting (3, 2, 60) [9180, 9180, 7663.4, 0, 12770.9, 7691.6, 19416, 469.4, 28164, 3708, 470.7, 2404.5, 11.9, 0, 235.7]
Setting (3, 2, 30) [8820, 8820, 7236.5, 0, 8266.7, 7344.1, 19539.2, 467.7, 14031, 1851, 470.1, 2401.2, 11.9, 0, 235.7]
No causal or final evaluation claim
Total clock equals departure 1500 zero tardiness 1500
Endpoint 1 effect on end by seal sign 13 earlier seal, unchanged end
Negative seal pairs []
3 4 245 55 0
4 5 105 195 0
5 6 45 254 1
6 7 31 265 4
Endpoint 2 effect on end by seal sign 96 earlier seal, unchanged end
Negative seal pairs []
2 3 139 161 0
3 4 57 243 0
4 5 23 277 0
5 6 9 287 4
Endpoint 3 effect on end by seal sign 163 earlier seal, unchanged end
Negative seal pairs [(-51, (5, 3, 6, 60)), (-50, (6, 3, 6, 60)), (-8, (7, 5, 6, 60)), (-4, (3, 3, 5, 60)), (-3, (1, 3, 6, 60))]
60 54 25 224 1
54 48 21 229 0
48 42 19 230 1
42 36 17 230 3
36 30 7 240 3
7 vehicles 6 feeds 30 [5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400] [2952, 3622, 3624, 4369, 3979, 4302, 2987, 3504, 3484, 3319]
7 vehicles 6 feeds 36 [5400, 5400, 5400, 5400, 5400, 5400, 3600, 5400, 5400, 5400] [2970, 3657, 3632, 4334, 4064, 4354, 2935, 3535, 3477, 3255]
7 vehicles 6 feeds 42 [5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400] [3067, 3626, 3721, 4411, 4162, 4286, 2985, 3571, 3611, 3341]
7 vehicles 6 feeds 48 [5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400] [3208, 3911, 3806, 4461, 4257, 4389, 3027, 3595, 3805, 3335]
7 vehicles 6 feeds 54 [5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400, 5400] [3443, 3885, 4162, 4582, 4240, 4585, 3070, 3703, 4124, 3467]
7 vehicles 6 feeds 60 [5400, 5400, 5400, 7200, 5400, 7200, 5400, 5400, 5400, 5400] [3640, 4345, 4197, 4898, 4728, 4838, 3280, 3969, 4263, 3997]
2 to 6 feeds 3 30 540
2 to 6 feeds 3 42 540
2 to 6 feeds 3 60 900
2 to 6 feeds 7 30 1080
2 to 6 feeds 7 42 1800
2 to 6 feeds 7 60 2520
1045 30 [5400, 5400, 2987, 0]
Convey [632, 822, 960, 1527, 1646, 2080, 2139, 2395, 2667, 2745, 3047]
TruckReady [1200, 3000, 4800]
Load [1260, 1320, 1380, 3060, 3120, 3180, 3240, 3300, 3360, 4860, 4920]
Depart [1800, 3600, 5400]
carton departure times [(900, 1800, 3), (1586, 3600, 2), (2079, 3600, 2), (2685, 3600, 2), (2987, 5400, 2)]
1046 36 [3600, 3600, 2935, 0]
Convey [635, 839, 977, 1567, 1669, 2153, 2160, 2488, 2664, 2786, 2995]
TruckReady [1200, 3000]
Load [1260, 1320, 1380, 3060, 3120, 3180, 3240, 3300, 3360, 3420, 3480]
Depart [1800, 3600]
carton departure times [(917, 1800, 3), (1609, 3600, 2), (2100, 3600, 2), (2726, 3600, 2), (2935, 3600, 2)]
1047 42 [5400, 5400, 2985, 0]
Convey [653, 881, 998, 1621, 1729, 2098, 2186, 2493, 2673, 2792, 3045]
TruckReady [1200, 3000, 4800]
Load [1260, 1320, 1380, 3060, 3120, 3180, 3240, 3300, 3360, 4860, 4920]
Depart [1800, 3600, 5400]
carton departure times [(938, 1800, 3), (1669, 3600, 2), (2126, 3600, 2), (2732, 3600, 2), (2985, 5400, 2)]
First acceptance v57-commands/02.json, 406 checks including two errors
Workflow drift python-checks in test_rehearsal_is_narrow and test_workflow_contract
First successful S1 local-development run {"sha":"c519a858091e76b38242f000455f1193909cbefcce1801aa26f4f705c7bfccb1","code":"7277cb13c1b7c8e6aecea60c9954b42e5aa35fade2c93e90cbbed622f5375959","revision":"c049d1e39bfe1459c","version":"25.1.0.2943329 (R2025a)","start":"2026-12-30T02:23:26.570113+09:00","end":"2026-12-30T02:34:22.101595+09:00","elapsed":655.531,"total":632,"passed":632,"testSeconds":623.0521545,"status":"ERROR","complete":false,"local":true,"matlabExit":1,"missing":["Statistics and Machine Learning Toolbox"]}
Offline rehearsal 20261230-043610-478464-JST fefdfac5a4ec87cbf2988d814c9c49d7e2c9916d 2026-12-30T04:36:10.479103+09:00 2026-12-30T05:06:35.364928+09:00
Matched code 174f2ac76ffe38de2b45091498a1e7d6a06a66fee2646f7d35f1e4ca765f3419 rehearsal record 3aa9265eebaedbd7ac026300c2911cdea963859369d455b0bc3ae94d31f0f5eb
Steps 51 exit zero tests 632 S1 ERROR hosted False prior outcomes 5 snapshots 8
Separate offline S1 receipt 8e2ef1be1d2950e8773017db95641010fb2f667c2c698eba1de0809e20700a48
Rehearsal 20261230-043610-478464-JST v57 Python steps 49 S1 tests 632 local status ERROR S1 complete False hosted False
Read back five archived decisions, including the failed B06 and the separate repeat.
Legacy comparison {"events":391753,"jobs":68647,"recoveriesLast":43,"matched":1040,"seconds":[423.9453608,452.3510831]}
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.056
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
test_defaults_and_changed_rack (verify_capacity.CapacityChecks.test_defaults_and_changed_rack) ... ok
test_design_changes (verify_capacity.CapacityChecks.test_design_changes) ... ok
test_design_coverage (verify_capacity.CapacityChecks.test_design_coverage) ... ok
test_lock (verify_capacity.CapacityChecks.test_lock) ... ok
test_membership_and_history (verify_capacity.CapacityChecks.test_membership_and_history) ... ok
test_paired_sign_and_missing (verify_capacity.CapacityChecks.test_paired_sign_and_missing) ... ok
test_rack_service (verify_capacity.CapacityChecks.test_rack_service) ... ok
test_receipt (verify_capacity.CapacityChecks.test_receipt) ... ok
test_stamp_or_reference (verify_capacity.CapacityChecks.test_stamp_or_reference) ... ok
test_timing_and_metrics (verify_capacity.CapacityChecks.test_timing_and_metrics) ... ok
test_vehicle_limit (verify_capacity.CapacityChecks.test_vehicle_limit) ... ok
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
test_historical_pilot_binding (verify_ci.CiChecks.test_historical_pilot_binding) ... ok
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
test_blocks (verify_stress.StressChecks.test_blocks) ... ok
test_cancelled_place (verify_stress.StressChecks.test_cancelled_place) ... ok
test_design (verify_stress.StressChecks.test_design) ... ok
test_distance_inputs (verify_stress.StressChecks.test_distance_inputs) ... ok
test_distance_rechecks (verify_stress.StressChecks.test_distance_rechecks) ... ok
test_exact_store (verify_stress.StressChecks.test_exact_store) ... ok
test_final_step (verify_stress.StressChecks.test_final_step) ... ok
test_interrupted_chain (verify_stress.StressChecks.test_interrupted_chain) ... ok
test_minimal_controls (verify_stress.StressChecks.test_minimal_controls) ... ok
test_motion_repeated (verify_stress.StressChecks.test_motion_repeated) ... ok
test_new_cases (verify_stress.StressChecks.test_new_cases) ... ok
test_perturbations (verify_stress.StressChecks.test_perturbations) ... ok
test_prefix_guard (verify_stress.StressChecks.test_prefix_guard) ... ok
test_preserved_controls (verify_stress.StressChecks.test_preserved_controls) ... ok
test_projection (verify_stress.StressChecks.test_projection) ... ok
test_projection_guard (verify_stress.StressChecks.test_projection_guard) ... ok
test_proposal_identity (verify_stress.StressChecks.test_proposal_identity) ... ok
test_receipts (verify_stress.StressChecks.test_receipts) ... ok
test_roster (verify_stress.StressChecks.test_roster) ... ok
test_scope (verify_stress.StressChecks.test_scope) ... ok
test_strict_parent (verify_stress.StressChecks.test_strict_parent) ... ok
test_terminal_evidence (verify_stress.StressChecks.test_terminal_evidence) ... ok
test_tie_order (verify_stress.StressChecks.test_tie_order) ... ok
test_trace (verify_stress.StressChecks.test_trace) ... ok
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
Ran 406 tests in 552.241s

OK
Text-level checks only. MATLAB was not executed.
wall_s=552.81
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
wall_s=3.956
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
wall_s=179.968
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=4.096
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.656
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
wall_s=1.946
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.261
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.495
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.196
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.398
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.132
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.184
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.082
exit 0
```

```text
$ python -B tools/reference_flow_gate.py
Gate 3 synthetic controls match (5 scenarios).
wall_s=0.591
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=3.078
gate 02 events=2494 jobs=489 seconds=2.132
gate 03 events=2613 jobs=513 seconds=4.069
gate 04 events=2900 jobs=570 seconds=8.348
gate 05 events=2958 jobs=580 seconds=6.649
gate 06 events=2537 jobs=498 seconds=3.959
gate 07 events=2318 jobs=455 seconds=5.016
gate 08 events=2417 jobs=472 seconds=5.378
gate 09 events=3240 jobs=636 seconds=10.912
gate 10 events=3178 jobs=626 seconds=15.489
gate 11 events=2722 jobs=536 seconds=11.728
gate 12 events=2440 jobs=478 seconds=7.680
gate 13 events=2526 jobs=494 seconds=6.074
gate 14 events=2797 jobs=549 seconds=7.973
gate 15 events=2770 jobs=542 seconds=43.621
gate 16 events=2758 jobs=539 seconds=19.888
gate 17 events=2296 jobs=449 seconds=6.984
gate 18 events=1832 jobs=356 seconds=2.977
gate 19 events=2301 jobs=448 seconds=14.400
gate 20 events=2733 jobs=532 seconds=6.140
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=59.759
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.344
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.607
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.385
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
wall_s=4.322
exit 0
```

```text
$ python -B tools/reference_priority.py
Six service-class controls matched.
wall_s=0.455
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
wall_s=0.312
exit 0
```

```text
$ python -B tools/reference_cart.py
Express controls matched. Loaded and empty minima and corner radius (15, 17, 1741.4074767267998)
wall_s=0.718
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.326
exit 0
```

```text
$ python -B tools/reference_changes.py
Order-change controls match.
wall_s=0.617
exit 0
```

```text
$ python -B tools/reference_faults.py
Fault controls matched.
wall_s=0.541
exit 0
```

```text
$ python -B tools/reference_battery.py
Battery controls matched.
wall_s=0.35
exit 0
```

```text
$ python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
Battery pilot runs 80 failed 0
| full | 20 | 144000 | 144000 | 3409 | 0 | 27323 | 43700 | 20 |
| half | 20 | 144000 | 144000 | 3549 | 0 | 226506 | 21265 | 20 |
| thirty | 20 | 144000 | 144000 | 3549 | 0 | 295777 | 11905 | 20 |
| mixed | 20 | 149400 | 149400 | 3417 | 44 | 253115 | 4680 | 20 |
wall_s=0.441
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.483
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.058
exit 0
```

```text
$ python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
Supply pilot 60 failed 0
[{'method': 'fixed', 'earlier': 0, 'equal': 20, 'later': 0, 'lastPlaceS': 115454, 'waitS': 41115, 'emptyS': 160018, 'negotiations': 0, 'medianUs': 0, 'maxUs': 0}, {'method': 'oneway', 'earlier': 14, 'equal': 0, 'later': 6, 'lastPlaceS': 113923, 'waitS': 33764, 'emptyS': 160287, 'negotiations': 4712, 'medianUs': 3239.5, 'maxUs': 70322}, {'method': 'twoway', 'earlier': 16, 'equal': 0, 'later': 4, 'lastPlaceS': 113344, 'waitS': 31711, 'emptyS': 158354, 'negotiations': 4712, 'medianUs': 3805.0, 'maxUs': 21086}]
wall_s=0.666
exit 0
```

```text
$ python -B tools/reference_stall.py
Matched 11 stress controls and 50 reduced opposed examples.
wall_s=2.549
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
wall_s=15.008
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=1.571
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 3.568
gate a02_fixed 2448 481 0 3.721
gate a03_oneway 2448 480 0 4.718
gate a02_twoway 2454 483 0 4.831
gate a03_twoway 2448 480 0 1.572
gate a02_oneway 2456 483 0 5.246
gate a01_fixed 2601 510 0 5.338
gate a01_twoway 2601 510 0 6.564
gate a01_oneway 2601 510 0 6.734
gate a04_fixed 2166 425 0 4.11
gate a04_oneway 2166 425 0 4.961
gate a04_twoway 2170 426 0 4.945
gate a06_fixed 2332 459 0 5.49
gate a05_fixed 2891 568 0 7.788
gate a06_oneway 2328 458 0 6.588
gate a06_twoway 2327 457 0 6.398
gate a05_oneway 2891 568 0 9.236
gate a05_twoway 2891 568 0 9.263
gate a07_fixed 2790 546 0 7.623
gate a07_oneway 2788 546 0 8.841
gate a09_fixed 2683 524 1 5.309
gate a07_twoway 2788 546 0 8.906
gate a08_fixed 2225 434 1 8.816
gate a08_oneway 2227 435 1 9.374
gate a08_twoway 2227 435 1 9.219
gate b03 2456 481 0 0.978
gate a10_fixed 2575 505 0 6.011
gate a10_oneway 2577 505 0 7.045
gate a09_oneway 2683 524 1 12.54
gate b02 2602 510 0 4.873
gate a10_twoway 2570 503 0 7.044
gate b01 2595 509 0 7.015
gate a09_twoway 2683 524 1 12.561
gate b04 2699 530 0 5.496
gate b05 2461 486 0 5.421
gate b07 2160 425 0 3.897
gate b06 2165 424 0 4.931
gate b08 2641 518 0 5.575
gate b12 2563 503 0 3.469
gate b10 2379 466 0 4.632
gate b11 2335 460 0 5.249
gate b09 2873 565 0 7.451
gate b14 2257 442 0 4.655
gate b15 2197 429 2 3.996
gate b16 2232 437 0 2.925
gate b13 2378 444 0 6.666
gate b17 2695 529 0 4.318
gate b18 2447 480 0 4.792
gate b20 1302 231 0 3.555
gate b19 2573 503 0 7.18
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=52.947
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=3.343
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
repeat a03_fixed 2448 480 0 3.575
repeat a02_fixed 2460 484 0 3.743
repeat a03_oneway 2448 480 0 4.57
repeat a02_twoway 2460 484 0 4.972
repeat a02_oneway 2460 484 0 5.132
repeat a03_twoway 2448 480 0 1.643
repeat a01_fixed 2601 510 0 5.345
repeat a01_twoway 2601 510 0 6.438
repeat a01_oneway 2601 510 0 6.684
repeat a04_fixed 2170 426 0 4.101
repeat a04_oneway 2162 424 0 4.825
repeat a04_twoway 2162 424 0 4.862
repeat a06_fixed 2343 459 1 5.88
repeat a05_fixed 2891 568 0 7.778
repeat a06_oneway 2332 458 0 6.678
repeat a05_oneway 2891 568 0 9.147
repeat a05_twoway 2891 568 0 9.188
repeat a06_twoway 2344 459 1 6.811
repeat a07_fixed 2786 546 0 7.502
repeat a08_fixed 2227 435 1 4.983
repeat a07_oneway 2786 546 0 8.918
repeat a08_oneway 2230 436 1 5.888
repeat a08_twoway 2226 436 1 5.787
repeat a07_twoway 2786 546 0 8.736
repeat a10_fixed 2588 507 1 6.145
repeat b03 2465 483 0 0.305
repeat b02 2602 510 0 4.78
repeat a10_oneway 2584 507 0 7.22
repeat a10_twoway 2584 507 0 7.26
repeat b01 2597 509 0 7.036
repeat b04 2698 530 0 5.502
repeat b09 2881 567 0 0.383
repeat b07 2166 425 0 3.851
repeat b06 2169 425 0 4.85
repeat b05 2461 486 0 5.468
repeat b11 2330 458 0 0.996
repeat b08 2638 517 0 4.449
repeat a09_fixed 2685 524 1 17.383
repeat a09_oneway 2683 524 1 18.557
repeat b17 2697 529 0 1.045
repeat b16 2241 437 0 2.535
repeat b14 2261 443 0 3.684
repeat b10 2375 465 0 4.85
repeat a09_twoway 2683 524 1 18.573
repeat b12 2571 505 0 5.223
repeat b20 1330 236 0 2.601
repeat b13 2334 433 0 6.783
repeat b18 2458 482 0 3.932
repeat b19 2574 504 0 7.314
repeat b15 2192 428 1 11.314
Rebuilt all 50 S10 controls, qualified True failed []
wall_s=53.656
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
S10 v45 cfcff680e49e8b682 reports=identical qualified=True failed=[]
wall_s=3.313
exit 0
```

```text
$ python -B tools/reference_pallet.py
pilot E1/E2 uniform, enumeration, sampling and capacity controls matched.
wall_s=0.301
exit 0
```

```text
$ python -B tools/reference_repair.py
pilot repair motion and stability examples matched.
wall_s=1.954
exit 0
```

```text
$ python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
pilot 10 files, E1/E2 50 orders each with four rates, E4 {'scenarios': 297, 'missing': 3, 'independent': 100, 'singleRemovals': 2357, 'independentRemovals': 100, 'disagreements': 73, 'kinds': {'4': 50, '5': 50, '6': 50, '1': 49, '2': 49, '3': 49}, 'restoreFailures': {'0': 59, '1': 232, '2': 6}, 'rebuild': {'automatic': 73, 'moves': 4607, 'seconds': 69670.79058783219, 'added': 2, 'minMargin': 5}, 'restore': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}, 'local': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}}
wall_s=23.537
exit 0
```

```text
$ python -B tools/reference_jitter.py
Physical feed prefix, timed pickup and drop and common-carton controls matched.
wall_s=0.423
exit 0
```

```text
$ python -B tools/reference_flow_experiments.py
pilot E3 settings, E5 levels, E8 windows and synthetic controls matched.
wall_s=0.3
exit 0
```

```text
$ python -B tools/flow_pilot_report.py --compare out/autopilot/v47-controls
pilot S14 {'ok': 1080, 'reproduced': 1080, 'events': 3353528, 'jobs': 507439, 'delays': 930354}
pilot S15 {'ok': 280, 'reproduced': 94, 'events': 669455, 'jobs': 131298, 'delays': 0}
pilot S16 {'ok': 220, 'reproduced': 80, 'events': 526281, 'jobs': 103242, 'delays': 0}
pilot checked 360 E3 triplets, 280 E5 observations and 210 E8 slots
wall_s=58.638
exit 0
```

```text
$ python -B tools/reference_execution.py
Four synthetic floor schedules and eight grant tables matched.
wall_s=0.336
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
wall_s=19.123
exit 0
```

```text
$ python -B tools/reference_scenarios.py
random 60 invalid [(5, 'overlap'), (12, 'overlap'), (16, 'overlap'), (19, 'overlap'), (21, 'overlap'), (37, 'overlap'), (46, 'fleet'), (52, 'overlap'), (57, 'overlap')]
rule 60 invalid []
ai 60 invalid []
wall_s=0.299
exit 0
```

```text
$ python -B tools/reference_weak_spots.py
Weak-spot schema, hand projection and 46 reduced duration controls matched.
wall_s=2.526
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
wall_s=2.044
exit 0
```

```text
$ python -B tools/reference_statistics.py
Five synthetic paired controls, three interval methods and 10000 replicates matched.
wall_s=0.268
exit 0
```

```text
$ python -B tools/reference_figures.py
Recomputed 12 figure datasets with 923 rows
E2 n 50 mean difference -0.13460560988244 interval selection undecided
E3 n 10 mean difference -9.03333333333344 interval selection undecided
E4 n 22 mean difference -389.20128075872725 interval selection undecided
wall_s=0.795
exit 0
```

```text
$ python -B tools/interval_report.py --compare
Matched 24000 samples, 72000 intervals and all 36 tail tallies. Max absolute discrepancy 8.554268404736831e-14
wall_s=1.938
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
wall_s=2.272
exit 0
```

```text
$ python -B tools/make_tables.py --compare
README and linked pilot claims matched 19
Matched all figure data, maximum absolute difference 1.8189894035458565e-12
Verified 5 Markdown files in pilot mode.
wall_s=1.913
exit 0
```

```text
$ python -B tools/reference_ci.py
Ten partition examples including the 256-worker boundary matched.
wall_s=0.138
exit 0
```

```text
$ python -B tools/ci_workflows.py --compare
Verified 6 manual templates, 46 independent Python entries, 84 artifact uploads in the plan. Historical payload estimate 41467673 budget 126975538 bytes.
wall_s=0.152
exit 0
```

```text
$ python -B tools/ci_inputs.py --compare
Verified local historical MATLAB source trees and computation digests {'s9': 187, 's10-first': 293, 's10-repeat': 294, 's14': 344, 's15': 344, 's16': 344, 's17': 367, 's18': 387}
wall_s=1.257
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
wall_s=0.92
exit 0
```

```text
$ python -B tools/rehearse_ci.py --compare
Rehearsal 20261230-043610-478464-JST v57 Python steps 49 S1 tests 632 local status ERROR S1 complete False hosted False
Read back five archived decisions, including the failed B06 and the separate repeat.
wall_s=9.942
exit 0
```

```text
$ python -B tools/scan_release.py --compare
{"checkoutMaximumBytes": 128360, "checkoutPaths": 955, "codeFiles": 652, "head": "fefdfac5a4ec87cbf2988d814c9c49d7e2c9916d", "identities": {"affectedCommits": 8, "authorEmailFields": 6, "bothOther": 6, "commits": 145, "commitsWithEmail": 6, "committerEmailFields": 6, "identityFields": 14, "noreplyOnlyCommits": 137, "otherAuthor": 8, "otherCommitter": 6, "otherNonDomainFields": 2, "reachableAffected": 8, "reachableCommits": 142, "reflogOnlyCommits": 3, "uniqueNonNoreplyEmails": 1, "uniqueOtherIdentities": 2}, "limitPerSection": 120, "limitations": "Paths and matching values are masked where sensitive. The scan cannot determine authorship, rights or absence of secrets.", "maximumBytes": 130896, "scope": "Checkout plus every commit reachable from local refs and reflogs", "totals": {"checkout": {"code_provenance_review": 1, "possible_raw_excerpt": 32, "raw_carton_object": 470}, "historicalBlobs": {"code_provenance_review": 1, "possible_raw_excerpt": 78, "raw_carton_object": 572}}, "trees": 143, "uniqueBlobs": 2886, "unreadObjects": 0}
Read-only inventory. Counts need manual review. No publication decision.
wall_s=13.407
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
wall_s=1.284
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
wall_s=1.044
exit 0
```

```text
$ python -B tools/reference_stress.py
Verified 5 original and reduced pairs after repair.
Checked 10 synthetic histories and the expanded design.
Base 202000 directed 28000 panel 2200
wall_s=0.665
exit 0
```

```text
$ python -B tools/stress_witness.py --compare out/autopilot/v53-timing.jsonl out/autopilot/v53-witness.jsonl
Targeted 1000 distinct interruption inputs 1000 {'retry': 208, 'Sort': 837, 'route': 792, 'Drop': 163} {'exchanges': 0, 'events': 84497, 'jobs': 12625, 'side': 0, 'reciprocal': 0, 'ticks': 78429, 'calls': 0, 'requests': 1000}
wall_s=4.697
exit 0
```

```text
$ python -B tools/stress_report.py --compare
mixed 100000 4000 verified
tight 30000 4000 verified
blocked 30000 4000 verified
recall 20000 4000 verified
low 10000 4000 verified
opposed 10000 4000 verified
large 2000 4000 verified
Pre-change census {'sha256': 'a4a087f77b9b4b2bcbe4d03e43ae34a89ba12c1f5584f72c4222463639fcc6e3', 'count': 202000, 'unchanged': 201995, 'limits': [9070, 16246, 22777, 99652], 'emptyReturn': [24559], 'deletionAttempts': 132, 'finalNeighbors': 64}
Verified 2200 {'exchanges': 56, 'events': 212816, 'jobs': 35754, 'side': 690, 'reciprocal': 250, 'ticks': 177027, 'calls': 360, 'requests': 2048} distinct inputs 227228
Peak ['tight', 11, 77] 96
mixed base 100000 directed 4000 stalls 0 accepted 1
tight base 30000 directed 4000 stalls 0 accepted 7
blocked base 30000 directed 4000 stalls 0 accepted 0
recall base 20000 directed 4000 stalls 0 accepted 0
low base 10000 directed 4000 stalls 0 accepted 24
opposed base 10000 directed 4000 stalls 0 accepted 0
large base 2000 directed 4000 stalls 0 accepted 25
wall_s=276.289
exit 0
```

```text
$ python -B tools/reference_capacity.py
pilot capacity design 150 settings in ten groups. Synthetic controls agree.
wall_s=0.368
exit 0
```

```text
$ python -B tools/capacity_report.py --compare
pilot replay tuning 250
pilot replay tuning 500
pilot replay tuning 750
pilot replay tuning 1000
pilot replay tuning 1250
pilot replay tuning 1500
pilot tuning {'trials': 1500, 'events': 3596263, 'jobs': 705009, 'rackOperations': 699611, 'held': 0, 'anchors': 10} paired trace digest 17bc04ae417e4b0a2cdf0e7112f71627d1da3dad971989e325b83aa8b4b6143e
pilot capacity_pilot.csv 19797 586685297d53e96c01e6a9b2872b40024fccdbff9b818b1619feef5bf0e95436
pilot capacity_pilot.svg 68360 bbc3e39ba3e18acc640c6f516c600848e686e6cce7207c301d57d26f22889651
pilot fleet {'pairs': 300, 'end': 2538, 'seal': 2580.3166666666666, 'late': 0, 'gain': 287, 'same': 13, 'loss': 0, 'low': 0, 'high': 5400}
pilot feeds {'pairs': 300, 'end': 1344, 'seal': 1360.9833333333333, 'late': 0, 'gain': 204, 'same': 96, 'loss': 0, 'low': 0, 'high': 3600}
pilot rack {'pairs': 250, 'end': 583.2, 'seal': 666.944, 'late': 0, 'gain': 81, 'same': 169, 'loss': 0, 'low': 0, 'high': 1800}
wall_s=26.6
exit 0
```
