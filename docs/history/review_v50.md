# Paired statistics and chart review | v50

Read [the analysis notes](../analysis_plan.md), [prespecified comparisons](../../config/analysis_plan.json), [decisions](../decisions.md), [coverage](../../results/p5_interval_study.md) and the [JST work log](../genai/log.md). Pilot displays use the released anonymized measurements. There is no new stage. The interval setting remains undecided. Retain both attempts of Gates 2 and 4.

## Reproduction

1. Start from the source commit after the earlier analysis-plan commit. Do not regenerate any experiment or gate data. For the fixed v33 subset compare indices 1 through 996 with stride 5 on the concatenated files. For additional synthetic trials use `python -B tools/reference_statistics.py --small out/autopilot/v50-small` with a new destination. The control uses seed 202749500+i, i from 1 through 1000, and paired seed 2027509000+i. Run `addpath('tools','src')` in MATLAB. Call `compare_statistics('out/autopilot/v50-small',1:2:999)` and `compare_statistics('out/autopilot/v50-small',2:2:1000)` in separate sessions. Pass both paired.jsonl files to `python -B tools/reference_statistics.py --compare out/autopilot/v50-small --logs <odd> <even>`. Compare both original histories plus the seconds from each synthetic arrival to the last event naming that carton. This comparison is an auxiliary numerical test.
2. In a fresh output tree create out/autopilot/v50-controls and out/autopilot/v50-matlab. Run `python -B tools/reference_statistics.py --study out/autopilot/v50-controls/coverage.csv`. In MATLAB use `addpath('tools'); folder = compare_statistics();` and copy coverage.csv from that folder into the empty v50-matlab folder. Use `python -B tools/interval_report.py --write` only for initial creation. Use the comparison below when a report exists. Both generators work on artificial numbers only.
3. Run `addpath('tools'); folder = make_figures();` for the complete gallery. Read back every PNG. Check headings, signs, markers, limits, captions, eligible denominators, warnings, small labels and the gate chronology. Run `python -B tools/make_tables.py` with the first complete figure set present. The figure audit independently constructs the numbers, examines CSVs, parses SVG text and geometry, decodes PNGs and compares README assertions with recorded evidence.
4. Build a clean code ZIP and use `python -B tools/run_local.py --stage S1 --timeout-seconds 3600 --exe <installed-matlab>`. Preserve the original code and result archives before changing the log. The following acceptance commands depend on earlier local evidence. Read-only comparisons are distinct from fresh evaluations.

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
```

## Execution evidence (JST, UTC+9)

Source commit `7e84e6b79c83668e29d09f5b149997df2e737392`. Resolve the final evidence commit with `git log -1 --format=%H p5-figures -- docs/review_v50.md`. The full final hash is also recorded in the local progress ledger.

Local MATLAB 25.1.0.2943329 (R2025a), JST. All 593 S1 tests passed in 707.8632701 s. The full S1 run took 745.274 s. Computation `c7972c95842cb87b7`. The local development check passed. Statistics and Machine Learning Toolbox was unavailable. The normcdf probe left S1 at ERROR with s1_complete false. MATLAB exited 1 and the launcher exited 0. Formal verification was not run. The 55 command exit codes were all zero. The Python suite passed 341 checks in 443.807 s wall time.

Code `dist/p1_code_v50.zip` SHA-256 `4ada0c4f283b22920f24b79e2eeef929837d2aab7fdaade27febecba2d338106`. Result `dist/T2_v50_S1_local_results.zip` SHA-256 `0b44fdc8ef2424465ea7a7f2d31baafaf0a81eb0391d5e9b7af541974e079126`.

### Scope and qualifications

The interval field in config/analysis_plan.json is still undecided. The prespecification commit was a2ae176f976ff0f56943ccc5e476a37c87dd87fc. The earlier pilot outcomes were already available. No interval selection, formal export, held-out order, S2 or later stage entered the new calculations. The historical evidence readers below verify older runs. The nine framework files, all manifest entries for S2 through S18, the earlier results, earlier fixtures and the frozen P1 selection are unchanged.

REVIEW the [conventions](../analysis_plan.md) before deciding on a method. E2 uses the loose plus-one B1 budget and the actual B1 count as the per-order M1R limit. E3 treats each warehouse as one cluster. E4 excludes unobserved staff completion times from the primary mean and displays handoffs separately. No comparison on completed cases can estimate missing manual time.

| Pilot contrast | Pairs | Better / tied / worse | Mean | Median | Largest increase |
|---|---:|---:|---:|---:|---:|
| M1R minus B1 ERC, moves | 50 | 44 / 0 / 6 | -0.1346 | -0.4544 | 4.6780 |
| Two-way minus fixed seal, s | 10 | 6 / 1 / 3 | -9.0333 | -20.8333 | 83 |
| Local minus rebuild, s | 22 | 22 / 0 / 0 | -389.2013 | -431.1294 | 0 |

There were 50 lower-tier slots, 49 available requests and 27 rebuild handoffs. The E4 time row uses only the 22 completed pairs. The E3 row averages the same three arrival draws per design in each warehouse. All three E2 intervals and all three E3 intervals include zero. No superiority decision follows from any of these rows.

### Independent experiments

In the [coverage study](../../results/p5_interval_study.md), all endpoints, statistics, counts, seeds and tail labels were checked across 24000 samples, giving 72000 intervals and 36 aggregates. Maximum absolute numerical discrepancy was 8.555e-14 or less. The MATLAB and Python exports each reproduced their own first complete export byte for byte. Zero variance was retained. At n=50 the skew97 example had 460 constant samples. The three coverage counts were 1529, 1501 and 868 in the order shown in the report. Those are simulated frequencies for the specified artificial population only. No interval was chosen.

The v33 subset ran once at f26513b71c067491f74566f050810e8308bb4fd3 and again after the output fix. Indices 1:5:996 reproduced 200/200 histories on each pass with 77320 events, 13474 jobs and 13 final recovery markers. Traffic errors, mismatches, exceptions and audit issues were all zero. Initial worker times were 139.152 and 125.606 s. Both fresh warehouse exports and the original pilot of the generators gave the same 3000 auxiliary files, including 1000 inputs, 1000 reference pairs and 1000 statistical controls. Their ordered file-name and SHA-256 digest was f3c8d3bb6ab3ce3445fc7edd3b0418fda97be5e446120dd632f6f8e9778951c6. No scenario was discarded by the comparison procedure.

### Rejected output and repair

REVIEW the following local incident. At 11:29:51.485 JST, two concurrent auxiliary workers both saw an absent output folder with the same millisecond timestamp. They each processed 500 jobs and returned zero. Both opened the same file. The independent check failed at the first line, column 10957. The invalid shared log remains at out/statistics-20261229-112951-485-JST/paired.jsonl with SHA-256 5686b48965ed790402722fffad4463ecb89039dbb9cb6076a2a505fcd0f9c6c9. It contributed no accepted evidence.

The corrected workers use the first and last index in the output name. Both analysis exporters require exclusive directory creation before opening a file. The independent reader rejects repeated paths even through aliases. Two actual MATLAB processes contested 64 folders at barriers. Each won 32 claims and was denied the other 32. Each folder contained a single owner marker. S1 includes a separate existing-file and directory check with sentinel preservation. Both index partitions were then run again in full. No model or statistic changed. Two confirmed hidden window helpers left by separate image runs were closed after their launchers exited. Unrelated processes were untouched.

The accepted odd and even files each had 500 rows in the prescribed order. Their union was exactly 1 through 1000. The independently checked 2000 histories included 79074 events, 11309 jobs and 3914 pairs of carton exposures. There were 546 constant, 230 two-valued and 224 other difference vectors. For the nonconstant vectors 820347 zero-spread pivots were omitted from bootstrap-t only. Maximum numerical discrepancy 1.0167866548727034e-11 at case 443, below 1e-9. A separate 30-case preflight had the same deterministic fields, including the paired summaries, sample counts and full logs. Only the measured host seconds and negotiation durations varied.

### Negative tests and corrections

- All 13 earlier statistics tests passed before the directory test was added. The expanded suite has 14. The first 336-check Python preflight had one failure. The unchanged boundary check matched a command token in the FigurePage header comment. Rewording the comment removed that failure. A partial three-chart preview correctly lacked the other captions. The gallery now requires all files up front. A handoff projection originally expected 27.0 where the page showed 27. Each verified binary flag now contributes an integer to the count.
- The first 124 independent negative tests detected 122. One mutant still rejected a nonfinite operand through the subtraction overflow check. Another test used the unchanged package import for the formal guard. Distinguish these diagnostics and call the guard directly. The second pass detected all 124. The list below identifies the affected test or the first mismatching field. The Python projection checks operate on isolated variants or damaged records in memory.
- In 23 separate MATLAB summary variants, shortening the rank multiplier survived five fixtures with tied adjacent statistics. The added eleven-value example exposed a difference of 0.013 in the upper percentile endpoint. It pins all six endpoints in both languages. The new pass detected all 23 variants. Omitting singleton upper counts eliminated all usable pivots in the two-pair example, producing the expected degeneracy error. All 15 separately damaged MATLAB datasets also differed from the independent projection. The original source files and archived inputs were never edited by the damage harness.

### Visual inspection and output inventory

Every final PNG was individually opened at 11:42 JST. Panels 1 and 2 distinguish the vehicle stops, lane arrows and the shared blocker. Panels 3 and 4 retain overlapping observations at their true coordinates. The corresponding CSVs preserve each displayed choice. The truncated horizontal range is explicit. Panels 5 and 6 preserve both directions of change and the full gap from zero. Panels 7 to 9 distinguish staff transfers, blocked service, latency and extra moves. Panel 10 retains invalid slots and the three discovery curves. Panel 11 flags sampled gaps below 100 mm. Panel 12 retains the failures on both first attempts. No clipped text, visible glyph loss or conflicting text labels were observed. The layout check logged no overlap or bounds warnings. This review covers this export and renderer only.

The 49 files in out/figures comprise 12 each of PNG, SVG, CSV and caption, plus paired.csv. Total 1448828 bytes. Largest 118282 bytes. All matched the last complete draft byte for byte. Each raster decoded at 3000 by 1900 and 300 dpi. The audit checked 577 SVG text objects, 270 displayed items or caption references, all 923 projected data rows, three primary estimates and 19 README evidence assertions. It also verified projected lines for all four E2 panels and the ordered stems. Five Markdown pages in out/tables contain 40 local links. A further direct replay parsed published decimal differences as rational numbers before resampling. The three maximum errors appear below. Combined directory digests use each file name in lexicographic order, one zero byte and the binary SHA-256 of its contents.

### Changed files (61)

```text
README.md
config/analysis_plan.json
docs/analysis_plan.md
docs/decisions.md
docs/genai/log.md
docs/review_v50.md
results/p5_interval_study.md
src/+rap/FigurePage.m
src/+rap/analysisPlan.m
src/+rap/claimAnalysisOutput.m
src/+rap/codeVersion.m
src/+rap/drawFigure.m
src/+rap/figureControls.m
src/+rap/figureRaster.m
src/+rap/figureSamples.m
src/+rap/figureSources.m
src/+rap/intervalCase.m
src/+rap/pairedSummary.m
src/+rap/probeS1.m
src/+rap/writeFigureData.m
stage_versions.json
tests/fixtures/figure_numbers.json
tests/fixtures/statistics.json
tests/statisticsTest.m
tools/compare_statistics.m
tools/figure_report.py
tools/interval_report.py
tools/make_figures.m
tools/make_tables.py
tools/package_t1.py
tools/reference_figures.py
tools/reference_statistics.py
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
tools/verify_run.py
tools/verify_safety.py
tools/verify_scene.py
tools/verify_stall.py
tools/verify_statistics.py
tools/verify_supply.py
tools/verify_t1.py
tools/verify_traffic.py
tools/verify_two_arms.py
tools/verify_warehouse.py
```

### Local output

```text
oldfix501 11:38:45 11:41:13 147.893 s out/islands-512-1-20261229-113851-569-JST
oldfix502 11:38:45 11:40:58 133.585 s out/islands-528-4-20261229-113851-475-JST
paired50fix1 11:42:43 11:49:51 427.217 s out/statistics-paired-0001-0999-20261229-114250-047-JST
paired.jsonl 4b05ee3b4a2dea081f10c621e1796fa8de5dd40dc836bf0db373ffc8af02a443
paired50fix2 11:42:43 11:49:48 424.315 s out/statistics-paired-0002-1000-20261229-114250-057-JST
paired.jsonl 6789aa0c1213ef3a71053f50c7266f2db851fb269f4856a16717bc8ee6201373
study501 11:41:16 11:42:27 71.12 s out/statistics-coverage-20261229-114122-127-JST
Study symmetric n=50 samples=2000 elapsed 6.736
Study symmetric n=200 samples=2000 elapsed 13.862
Study symmetric n=500 samples=2000 elapsed 21.451
Study skew85 n=50 samples=2000 elapsed 27.746
Study skew85 n=200 samples=2000 elapsed 34.218
Study skew85 n=500 samples=2000 elapsed 41.118
Study skew97 n=50 samples=2000 elapsed 45.678
Study skew97 n=200 samples=2000 elapsed 52.145
Study skew97 n=500 samples=2000 elapsed 59.003
Study zero n=50 samples=2000 elapsed 59.402
Study zero n=200 samples=2000 elapsed 59.921
Study zero n=500 samples=2000 elapsed 60.461
study502 11:41:16 11:42:05 49.809 s
out/autopilot/v50-matlab/coverage.csv f32aed9f68093c25bfcc38fd891389238541b4fdd87330dd629aa0da2139b2d5
out/autopilot/v50-controls/coverage.csv baf4b13e19d64b4903a41d4322bf12a756b3a8b8610f4a2e8fbb17b28be4863f
results/p5_interval_study.md 7932d4d91fea1fdcc1033c40360596256d2b9a46ae5223fd43bfeca70a288c4e
Synthetic and pilot negative controls
python-rule order test_hand_pairs
python-rule sign test_hand_pairs
python-rule loss test_hand_pairs
python-rule worst test_hand_pairs
python-rule tie test_hand_pairs
python-rule mean test_hand_pairs
python-rule median test_hand_pairs
python-rule point test_hand_pairs
python-rule count test_hand_pairs
python-rule warmup test_hand_pairs
python-rule rank test_distribution
python-rule bin-rank test_distribution
python-rule cdf test_distribution
python-rule binary_bias test_hand_pairs
python-rule jackknife test_hand_pairs
python-rule BCa test_hand_pairs
python-rule t_sign test_hand_pairs
python-rule sample_SE test_hand_pairs
python-rule omit test_hand_pairs
python-rule general_bias test_hand_pairs
python-rule key test_hand_pairs
python-rule nonfinite test_input_errors
python-rule word_length test_distribution
python-rule tail_p test_hand_pairs
python-rule probability test_coverage
python-rule shape_seed test_coverage
python-rule inner_seed test_coverage
python-rule lock test_locked_contrasts
python-rule digest test_locked_contrasts
study-rule left test_coverage
study-rule right test_coverage
study-rule below test_coverage
study-rule roster test_coverage
study-rule expected test_coverage
study-rule impossible test_coverage
figure-rule home test_floor_and_stack
figure-rule direction test_floor_and_stack
figure-rule blocker test_floor_and_stack
figure-rule weight test_weighted_sampling
figure-rule joint test_two_repair_populations
figure-rule common test_two_repair_populations
figure-rule manual test_two_repair_populations
figure-rule signature test_proposal_duplicates
figure-rule pass test_proposal_duplicates
plot-projection sampling Number 03_e1_sampling.csv sample_moves row 1 difference 0.003939999999999999
plot-projection risk Number 05_e2_differences.csv m1r_erc row 1 difference 0.585558889296
plot-projection b1 Number 05_e2_differences.csv order row 1 difference 18.0
plot-projection ranking Number 05_e2_differences.csv order row 1 difference 18.0
plot-projection seal Number paired.csv mean row 2 difference 6.100000000000046
plot-projection group Number paired.csv mean row 2 difference 2.73333333333344
plot-projection transfer Number 07_e4_repair.csv total_recorded_moves row 1 difference 218.0
plot-projection stress Number 08_e5_stress.csv mean_change_s row 2 difference 6.600000000000364
plot-projection latency Number 09_e8_recall.csv mean_latency_s row 1 difference 1065.1
plot-projection gap Gap ledger
plot-projection threshold Number 12_gates.csv qualified row 1 difference 1.0
plot-projection failed Number 12_gates.csv passed row 4 difference 1.0
receipt label Mixed analysis labels
receipt rank Order ranks
receipt sum Formula total
receipt loose B1 cap
receipt effective B1 cap
receipt fields Budget record
receipt absent Unpaired E3 roster
receipt roster Design labels
receipt seed Supply seed
receipt status Missing E3 pair
receipt repair Single request only
receipt stress Stress level
receipt stressSeed Stress seed
receipt stall Missing stall result
receipt window Withdrawal window
receipt identity E8 carton or slot
receipt denominator Withdrawal window
receipt rejection Proposal validity
receipt curve Cumulative discoveries
receipt duration Timing source
receipt clearance Gap ledger
receipt tier Recall evaluation counts
receipt gate3 S9 checks
receipt gate4 S10 checks
csv 01_floor Number 01_floor.csv dy row 1 difference 1.0
csv 02_erc Number 02_erc.csv pair_contribution row 1 difference 1.0
csv 03_e1_sampling Number 03_e1_sampling.csv orders row 1 difference 1.0
csv 04_e2_tradeoff Number 04_e2_tradeoff.csv over_effective row 1 difference 1.0
csv 05_e2_differences Number 05_e2_differences.csv b1_pallets row 1 difference 1.0
csv 06_e3_supply Number 06_e3_supply.csv vs_fixed_s row 1 difference 1.0
csv 07_e4_repair Number 07_e4_repair.csv total_recorded_seconds row 1 difference 0.999999999998181
csv 08_e5_stress Number 08_e5_stress.csv collisions row 1 difference 1.0
csv 09_e8_recall Number 09_e8_recall.csv mean_pallet_delta row 1 difference 1.0
csv 10_e6_discovery Number 10_e6_discovery.csv distinct row 1 difference 1.0
csv 11_e7_timing Number 11_e7_timing.csv seed row 1 difference 1.0
csv 12_gates Number 12_gates.csv qualified row 1 difference 1.0
paired E2percentile Number paired.csv percentileHi row 1 difference 0.010000000000000009
paired E2bca Number paired.csv bcaHi row 1 difference 0.009999999999998788
paired E2studentized Number paired.csv studentizedHi row 1 difference 0.010000000000000453
paired E3percentile Number paired.csv percentileHi row 2 difference 0.010000000000001563
paired E3bca Number paired.csv bcaHi row 2 difference 0.010000000000001563
paired E3studentized Number paired.csv studentizedHi row 2 difference 0.00999999999999801
paired E4percentile Number paired.csv percentileHi row 3 difference 0.009999999999934062
paired E4bca Number paired.csv bcaHi row 3 difference 0.009999999999990905
paired E4studentized Number paired.csv studentizedHi row 3 difference 0.009999999999877218
readme 12.5% README differs from CSV: 12.5% lower mean planned ERC
readme 1.5488 README differs from CSV: | Loose | M1R | 1.5488 | 1.3548 | -12.52% | 28 |
readme 481 pallets README differs from CSV: Loose M1R used 481 pallets overall, B1 used 500 and B0 used 404
readme 0.344 README differs from CSV: [-0.344, -0.023]
readme 215 cartons README differs from CSV: B06 sent all 215 cartons, including the two verified aisle transfers
readme case 4 Gate 2 cases
readme 44 lower README differs from CSV: Pilot E2 had 44 lower, 6 higher and 0 tied costs on 50 orders. The mean M1R minus B1 difference was -0.135 moves. Pilot E3 averaged -9.03 s for two-way minus fixed across 10 warehouse means. Pilot E4 had 22 lower-tier pairs that completed both policies. Local minus rebuild averaged -389.20 s in this subset. Manual completion time is unknown.
readme -9.03 README differs from CSV: Pilot E2 had 44 lower, 6 higher and 0 tied costs on 50 orders. The mean M1R minus B1 difference was -0.135 moves. Pilot E3 averaged -9.03 s for two-way minus fixed across 10 warehouse means. Pilot E4 had 22 lower-tier pairs that completed both policies. Local minus rebuild averaged -389.20 s in this subset. Manual completion time is unknown.
readme -389.20 README differs from CSV: Pilot E2 had 44 lower, 6 higher and 0 tied costs on 50 orders. The mean M1R minus B1 difference was -0.135 moves. Pilot E3 averaged -9.03 s for two-way minus fixed across 10 warehouse means. Pilot E4 had 22 lower-tier pairs that completed both policies. Local minus rebuild averaged -389.20 s in this subset. Manual completion time is unknown.
readme 22 lower-tier README differs from CSV: Pilot E2 had 44 lower, 6 higher and 0 tied costs on 50 orders. The mean M1R minus B1 difference was -0.135 moves. Pilot E3 averaged -9.03 s for two-way minus fixed across 10 warehouse means. Pilot E4 had 22 lower-tier pairs that completed both policies. Local minus rebuild averaged -389.20 s in this subset. Manual completion time is unknown.
svg 95% Missing mean interval
svg size Clipped or small label
svg dpi SVG page
svg script Unexpected SVG element
svg mode Figure identity
svg method Missing mean interval
svg caption Caption values 5
svg value Displayed numbers 5: Counter({'44': 1})
svg point Projected difference
png crc PNG block
png dpi PNG density
png width PNG dimensions
README claims matched 19
table incomplete Incomplete figure set at 01_floor.md
DETECTED {'python-rule': 29, 'study-rule': 6, 'figure-rule': 9, 'plot-projection': 12, 'receipt': 24, 'csv': 12, 'paired': 9, 'readme': 10, 'svg': 9, 'png': 3, 'table': 1} 124 NOT DETECTED []
MATLAB summary variants, second pass
FOUND swap case 1 bias
FOUND loss case 1 worse
FOUND tie case 1 tied
FOUND win case 1 better
FOUND worst case 2 worst
FOUND center case 4 mean
FOUND median case 4 median
FOUND zero case 1 mean
FOUND draws case 1 draws
FOUND jack case 4 acceleration
FOUND cdf case 3 usable
FOUND two_seed case 3 usable
FOUND two_bias case 3 bias
ERROR omit case 3 rap:PairDegenerate
FOUND t_sign case 1 studentized
FOUND t_level case 1 percentile
FOUND adjust case 4 bca
FOUND bias case 1 bias
FOUND q case 6 percentile 0.013
FOUND sampler case 1 usable
FOUND indices case 1 usable
FOUND se case 1 studentized
FOUND draw_scale case 1 studentized
Changed MATLAB data projections checked against independent controls
FOUND sampling Number 03_e1_sampling.csv sample_moves row 1 difference 0.003939999999999999
FOUND trade Number 04_e2_tradeoff.csv mean_pallets row 1 difference 0.4264195877534003
FOUND sign Number 05_e2_differences.csv order row 1 difference 18.0
FOUND rank Number 05_e2_differences.csv order row 1 difference 18.0
FOUND supply Number paired.csv mean row 2 difference 6.100000000000046
FOUND clusters Number paired.csv mean row 2 difference 51.2
FOUND repair Number 07_e4_repair.csv manual row 1 difference 27.0
FOUND staff Number 07_e4_repair.csv matched row 1 difference 27.0
FOUND conditional Number paired.csv n row 3 difference 27.0
FOUND severity Number 08_e5_stress.csv mean_change_s row 2 difference 6.600000000000364
FOUND window Number 09_e8_recall.csv mean_latency_s row 1 difference 338.0999999999999
FOUND alerts Number 10_e6_discovery.csv distinct row 1 difference 1.0
FOUND gap Number 11_e7_timing.csv min_gap_mm row 1 difference 1.0
FOUND gate2 Number 12_gates.csv qualified row 1 difference 1.0
FOUND gate4 Number 12_gates.csv passed row 4 difference 1.0
Found 15 damaged figure projections
E4 absent 1 handoff counts {(0, 0): 22, (0, 1): 27}
Decimal input and direct resampling E2 50 1.27675647831893e-15
Decimal input and direct resampling E3 10 2.2737367544323206e-13
Decimal input and direct resampling E4 22 1.1368683772161603e-13
Gallery files 49 bytes 1448828
Gallery digest 23480db60b36959c2d218bdb3fa8d33dc86ba3a84a002f3c7620cb395558c52d
Local gallery and table links 40
Table digest c56a5286f9a089354bb8e3f8cbad39e50ccfba524a78a538128fcf5f584c76c3
```

```text
$ python -B tools/transitions.py
Verified 100 box pairs and 32 pallet/context pairs.
wall_s=0.047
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
Ran 341 tests in 443.323s

OK
Text-level checks only. MATLAB was not executed.
wall_s=443.807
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
wall_s=3.737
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
wall_s=180.408
exit 0
```

```text
$ python -B tools/cell_report.py --compare dist/T2_v29_S8_local_results.zip
Reproduced five controls and twenty v29 trajectories, including every segment end sample.
Within limits: 20/20.
{"lower": {"shortest": 70.324, "median": 115.61800000000001, "longest": 594.12}, "middle": {"shortest": 51.474000000000004, "median": 75.346, "longest": 585.6560000000001}, "upper": {"shortest": 11.922, "median": 20.042, "longest": 25.906}}
wall_s=3.945
exit 0
```

```text
$ python -B tools/reference_warehouse.py
small events 34 jobs 8 endS 1800
rejected events 68 jobs 17 endS 1800
shelves events 204 jobs 56 endS 3600
busy events 733 jobs 234 endS 3600
Reproduced four synthetic warehouse cases.
wall_s=1.643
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
wall_s=1.903
exit 0
```

```text
$ python -B tools/reference_recall_flow.py
Reproduced 21 warehouses, 1433 events and 10 refits. Arm controls retained for MATLAB.
wall_s=0.244
exit 0
```

```text
$ python -B tools/reference_two_arms.py
two_arm_expected.json 23 warehouses, 1131 events, 7 splits
two_arm_more.json 4 warehouses, 507 events, 0 splits
recall_flow_more.json 5 warehouses, 1140 events, 0 splits
two_arm_gaps.json 6 warehouses, 1192 events, 0 splits
scene_film.json 1 warehouses, 674 events, 0 splits
wall_s=0.49
exit 0
```

```text
$ python -B tools/reference_scene.py
scene_expected.json 4 warehouses, 287 scenes
scene_more.json 4 warehouses, 287 scenes
island_scenes_1.json 10 warehouses, 747 scenes
island_scenes_2.json 11 warehouses, 863 scenes
wall_s=0.192
exit 0
```

```text
$ python -B tools/reference_islands.py
islands_expected.json 10 warehouses, 1392 events, 235 jobs
islands_more.json 10 warehouses, 1320 events, 217 jobs
wall_s=0.377
exit 0
```

```text
$ python -B tools/reference_rack.py
rack_expected.json rest=4, inverse=36, slots=110, lanes=32, changes=16, moves=20, passes=4, scenes=5, gaps=57, loads=15
wall_s=0.131
exit 0
```

```text
$ python -B tools/make_film_case.py
film-34021 events 648 jobs 125 end 1800
wall_s=0.182
exit 0
```

```text
$ python -B tools/reference_rack_film.py
rack_clip.json samples 150 frames 1790 seconds 59.62409096576979
wall_s=0.075
exit 0
```

```text
$ python -B tools/reference_flow_gate.py
Gate 3 synthetic controls match (5 scenarios).
wall_s=0.574
exit 0
```

```text
$ python -B tools/reference_flow_gate.py --bundle dist/T2_v35_S9_local_results.zip
gate 01 events=2697 jobs=528 seconds=3.005
gate 02 events=2494 jobs=489 seconds=2.133
gate 03 events=2613 jobs=513 seconds=3.935
gate 04 events=2900 jobs=570 seconds=7.938
gate 05 events=2958 jobs=580 seconds=6.311
gate 06 events=2537 jobs=498 seconds=3.839
gate 07 events=2318 jobs=455 seconds=4.689
gate 08 events=2417 jobs=472 seconds=5.362
gate 09 events=3240 jobs=636 seconds=10.073
gate 10 events=3178 jobs=626 seconds=14.842
gate 11 events=2722 jobs=536 seconds=11.178
gate 12 events=2440 jobs=478 seconds=7.099
gate 13 events=2526 jobs=494 seconds=5.770
gate 14 events=2797 jobs=549 seconds=7.671
gate 15 events=2770 jobs=542 seconds=42.860
gate 16 events=2758 jobs=539 seconds=19.481
gate 17 events=2296 jobs=449 seconds=7.009
gate 18 events=1832 jobs=356 seconds=2.712
gate 19 events=2301 jobs=448 seconds=14.473
gate 20 events=2733 jobs=532 seconds=6.465
Independent S9 reconstruction checked. Qualified=True failed=[]
wall_s=58.27
exit 0
```

```text
$ python -B tools/flow_report.py --compare dist/T2_v35_S9_local_results.zip
S9 v35 c3b1eaf4a9f9d47c8 reports=identical qualified=True failed=[]
wall_s=0.321
exit 0
```

```text
$ python -B tools/reference_heavy.py
Seven heavy-zone controls reproduced.
wall_s=0.605
exit 0
```

```text
$ python -B tools/heavy_report.py --compare out/autopilot/v36-ref out/autopilot/v36-off out/autopilot/v36-on
Gate records identical with option off: 20. Enabled checks and intake: 20/20.
fixed off 20 {'rejected': 2, 'manual': 0, 'armBusyS': 32488, 'ordinaryS': 31354, 'topDown': 0, 'steps': 0, 'returned': 38, 'events': 52527, 'trips': 10290}
fixed on 20 {'rejected': 0, 'manual': 0, 'armBusyS': 32666, 'ordinaryS': 31050, 'topDown': 4, 'steps': 28, 'returned': 38, 'events': 52548, 'trips': 10294}
pilot off 3 {'rejected': 3, 'manual': 0, 'armBusyS': 3700, 'ordinaryS': 3510, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7577, 'trips': 1488}
pilot on 3 {'rejected': 0, 'manual': 0, 'armBusyS': 5410, 'ordinaryS': 2050, 'topDown': 0, 'steps': 0, 'returned': 0, 'events': 7612, 'trips': 1496}
wall_s=0.36
exit 0
```

```text
$ python -B tools/reference_oversize.py
15 synthetic oversize examples reproduced.
wall_s=0.119
exit 0
```

```text
$ python -B tools/oversize_report.py --compare out/autopilot/v37-actual.jsonl
Matched 2000 synthetic histories and 10 synthetic report groups. {'items': 19960, 'events': 221069, 'legs': 57567, 'diverted': 622, 'braking': 210, 'returned': 11314, 'sent': 5805, 'rejected': 2841, 'late': 3382}
Synthetic report identical
wall_s=4.332
exit 0
```

```text
$ python -B tools/reference_priority.py
Six service-class controls matched.
wall_s=0.462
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
wall_s=0.308
exit 0
```

```text
$ python -B tools/reference_cart.py
Express controls matched. Loaded and empty minima and corner radius (15, 17, 1741.4074767267998)
wall_s=0.708
exit 0
```

```text
$ python -B tools/cart_report.py --compare out/autopilot/v39-ref out/autopilot/v39-base out/autopilot/v39-cart
Local groups 10 failed runs 0 extra busy 4714
priorityVsBase {'urgentSavedS': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 0, 'otherDelayS': 0}
cartVsPriority {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
cartVsBase {'urgentSavedS': [1800, 1800, 1800, 1800, 1800, 3600, 0, 1800, 1800, 1800], 'otherEarlier': 0, 'otherSavedS': 0, 'otherLater': 15, 'otherDelayS': 27000}
wall_s=0.301
exit 0
```

```text
$ python -B tools/reference_changes.py
Order-change controls match.
wall_s=0.615
exit 0
```

```text
$ python -B tools/reference_faults.py
Fault controls matched.
wall_s=0.534
exit 0
```

```text
$ python -B tools/reference_battery.py
Battery controls matched.
wall_s=0.34
exit 0
```

```text
$ python -B tools/battery_report.py --compare out/autopilot/v42-ref out/autopilot/v42-actual
Battery pilot runs 80 failed 0
| full | 20 | 144000 | 144000 | 3409 | 0 | 27323 | 43700 | 20 |
| half | 20 | 144000 | 144000 | 3549 | 0 | 226506 | 21265 | 20 |
| thirty | 20 | 144000 | 144000 | 3549 | 0 | 295777 | 11905 | 20 |
| mixed | 20 | 149400 | 149400 | 3417 | 44 | 253115 | 4680 | 20 |
wall_s=0.416
exit 0
```

```text
$ python -B tools/reference_supply.py
Supply controls matched.
wall_s=0.482
exit 0
```

```text
$ python -B tools/reference_supply_small.py
Small enumeration controls matched.
wall_s=1.037
exit 0
```

```text
$ python -B tools/supply_report.py --compare out/autopilot/v43-ref out/autopilot/v43-actual out/autopilot/v43-small.jsonl out/autopilot/v43-enumerated.jsonl
Supply pilot 60 failed 0
[{'method': 'fixed', 'earlier': 0, 'equal': 20, 'later': 0, 'lastPlaceS': 115454, 'waitS': 41115, 'emptyS': 160018, 'negotiations': 0, 'medianUs': 0, 'maxUs': 0}, {'method': 'oneway', 'earlier': 14, 'equal': 0, 'later': 6, 'lastPlaceS': 113923, 'waitS': 33764, 'emptyS': 160287, 'negotiations': 4712, 'medianUs': 3239.5, 'maxUs': 70322}, {'method': 'twoway', 'earlier': 16, 'equal': 0, 'later': 4, 'lastPlaceS': 113344, 'waitS': 31711, 'emptyS': 158354, 'negotiations': 4712, 'medianUs': 3805.0, 'maxUs': 21086}]
wall_s=0.639
exit 0
```

```text
$ python -B tools/reference_stall.py
Matched 11 stress controls and 50 reduced opposed examples.
wall_s=2.563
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
wall_s=15.413
exit 0
```

```text
$ python -B tools/reference_gate4.py
Gate-four synthetic reference matched.
wall_s=1.577
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results.zip
gate a03_fixed 2448 480 0 3.569
gate a02_fixed 2448 481 0 3.734
gate a03_oneway 2448 480 0 4.587
gate a02_twoway 2454 483 0 4.706
gate a01_fixed 2601 510 0 4.893
gate a03_twoway 2448 480 0 1.305
gate a02_oneway 2456 483 0 5.101
gate a01_twoway 2601 510 0 6.473
gate a01_oneway 2601 510 0 6.558
gate a04_fixed 2166 425 0 3.954
gate a04_oneway 2166 425 0 4.806
gate a04_twoway 2170 426 0 4.895
gate a06_fixed 2332 459 0 5.068
gate a05_fixed 2891 568 0 7.635
gate a06_oneway 2328 458 0 6.256
gate a05_oneway 2891 568 0 8.471
gate a06_twoway 2327 457 0 5.971
gate a05_twoway 2891 568 0 8.755
gate a07_fixed 2790 546 0 7.011
gate a07_oneway 2788 546 0 8.068
gate a09_fixed 2683 524 1 4.697
gate a07_twoway 2788 546 0 7.733
gate a08_fixed 2225 434 1 8.012
gate b01 2595 509 0 0.329
gate a08_oneway 2227 435 1 8.547
gate a08_twoway 2227 435 1 8.838
gate a10_fixed 2575 505 0 5.734
gate a10_oneway 2577 505 0 6.324
gate b02 2602 510 0 4.783
gate a10_twoway 2570 503 0 6.479
gate a09_oneway 2683 524 1 11.916
gate b03 2456 481 0 4.784
gate b09 2873 565 0 0.368
gate b04 2699 530 0 4.352
gate b05 2461 486 0 4.827
gate a09_twoway 2683 524 1 12.061
gate b06 2165 424 0 4.61
gate b07 2160 425 0 3.66
gate b08 2641 518 0 4.786
gate b11 2335 460 0 5.074
gate b10 2379 466 0 5.648
gate b16 2232 437 0 2.612
gate b12 2563 503 0 5.893
gate b14 2257 442 0 4.345
gate b15 2197 429 2 3.704
gate b20 1302 231 0 2.812
gate b13 2378 444 0 6.551
gate b17 2695 529 0 4.501
gate b18 2447 480 0 3.886
gate b19 2573 503 0 7.173
Rebuilt all 50 S10 controls, qualified False failed ['b06']
wall_s=50.232
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results.zip
S10 v45 cb80caf56a5ecc870 reports=identical qualified=False failed=['b06']
wall_s=3.304
exit 0
```

```text
$ python -B tools/reference_gate4.py --bundle dist/T2_v45_S10_local_results_2.zip
repeat a03_fixed 2448 480 0 3.173
repeat a02_fixed 2460 484 0 3.759
repeat a03_oneway 2448 480 0 4.233
repeat a02_twoway 2460 484 0 4.54
repeat a02_oneway 2460 484 0 4.689
repeat a03_twoway 2448 480 0 1.532
repeat a01_fixed 2601 510 0 5.168
repeat a01_twoway 2601 510 0 5.952
repeat a01_oneway 2601 510 0 6.165
repeat a04_fixed 2170 426 0 3.67
repeat a04_oneway 2162 424 0 4.676
repeat a04_twoway 2162 424 0 4.765
repeat a06_fixed 2343 459 1 5.458
repeat a05_fixed 2891 568 0 7.444
repeat a06_oneway 2332 458 0 6.042
repeat a05_oneway 2891 568 0 8.674
repeat a05_twoway 2891 568 0 8.315
repeat a06_twoway 2344 459 1 6.504
repeat a07_fixed 2786 546 0 7.339
repeat a08_fixed 2227 435 1 4.589
repeat a08_oneway 2230 436 1 5.573
repeat a07_oneway 2786 546 0 8.553
repeat a08_twoway 2226 436 1 5.447
repeat a07_twoway 2786 546 0 8.574
repeat a10_fixed 2588 507 1 5.621
repeat b03 2465 483 0 0.311
repeat a10_twoway 2584 507 0 6.222
repeat a10_oneway 2584 507 0 6.67
repeat b02 2602 510 0 4.571
repeat b01 2597 509 0 6.69
repeat b04 2698 530 0 5.203
repeat b07 2166 425 0 3.578
repeat b09 2881 567 0 0.373
repeat b06 2169 425 0 4.853
repeat b05 2461 486 0 5.333
repeat b08 2638 517 0 4.144
repeat a09_fixed 2685 524 1 16.808
repeat a09_oneway 2683 524 1 17.652
repeat b12 2571 505 0 3.474
repeat b14 2261 443 0 3.523
repeat b11 2330 458 0 4.996
repeat a09_twoway 2683 524 1 17.267
repeat b16 2241 437 0 2.412
repeat b10 2375 465 0 6.008
repeat b19 2574 504 0 2.164
repeat b13 2334 433 0 6.226
repeat b20 1330 236 0 2.336
repeat b17 2697 529 0 4.607
repeat b18 2458 482 0 4.272
repeat b15 2192 428 1 10.802
Rebuilt all 50 S10 controls, qualified True failed []
wall_s=51.85
exit 0
```

```text
$ python -B tools/exception_report.py --compare dist/T2_v45_S10_local_results_2.zip
S10 v45 cfcff680e49e8b682 reports=identical qualified=True failed=[]
wall_s=3.398
exit 0
```

```text
$ python -B tools/reference_pallet.py
pilot E1/E2 uniform, enumeration, sampling and capacity controls matched.
wall_s=0.307
exit 0
```

```text
$ python -B tools/reference_repair.py
pilot repair motion and stability examples matched.
wall_s=1.953
exit 0
```

```text
$ python -B tools/pallet_report.py --compare out/autopilot/v46-ind out/autopilot/v46-repairs-pilot
pilot 10 files, E1/E2 50 orders each with four rates, E4 {'scenarios': 297, 'missing': 3, 'independent': 100, 'singleRemovals': 2357, 'independentRemovals': 100, 'disagreements': 73, 'kinds': {'4': 50, '5': 50, '6': 50, '1': 49, '2': 49, '3': 49}, 'restoreFailures': {'0': 59, '1': 232, '2': 6}, 'rebuild': {'automatic': 73, 'moves': 4607, 'seconds': 69670.79058783219, 'added': 2, 'minMargin': 5}, 'restore': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}, 'local': {'automatic': 297, 'moves': 4212, 'seconds': 73009.33512706138, 'added': 27, 'minMargin': 5}}
wall_s=23.993
exit 0
```

```text
$ python -B tools/reference_jitter.py
Physical feed prefix, timed pickup and drop and common-carton controls matched.
wall_s=0.414
exit 0
```

```text
$ python -B tools/reference_flow_experiments.py
pilot E3 settings, E5 levels, E8 windows and synthetic controls matched.
wall_s=0.307
exit 0
```

```text
$ python -B tools/flow_pilot_report.py --compare out/autopilot/v47-controls
pilot S14 {'ok': 1080, 'reproduced': 1080, 'events': 3353528, 'jobs': 507439, 'delays': 930354}
pilot S15 {'ok': 280, 'reproduced': 94, 'events': 669455, 'jobs': 131298, 'delays': 0}
pilot S16 {'ok': 220, 'reproduced': 80, 'events': 526281, 'jobs': 103242, 'delays': 0}
pilot checked 360 E3 triplets, 280 E5 observations and 210 E8 slots
wall_s=59.212
exit 0
```

```text
$ python -B tools/reference_execution.py
Four synthetic floor schedules and eight grant tables matched.
wall_s=0.316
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
wall_s=19.303
exit 0
```

```text
$ python -B tools/reference_scenarios.py
random 60 invalid [(5, 'overlap'), (12, 'overlap'), (16, 'overlap'), (19, 'overlap'), (21, 'overlap'), (37, 'overlap'), (46, 'fleet'), (52, 'overlap'), (57, 'overlap')]
rule 60 invalid []
ai 60 invalid []
wall_s=0.304
exit 0
```

```text
$ python -B tools/reference_weak_spots.py
Weak-spot schema, hand projection and 46 reduced duration controls matched.
wall_s=2.491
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
wall_s=2.045
exit 0
```

```text
$ python -B tools/reference_statistics.py
Five synthetic paired controls, three interval methods and 10000 replicates matched.
wall_s=0.273
exit 0
```

```text
$ python -B tools/reference_figures.py
Recomputed 12 figure datasets with 923 rows
E2 n 50 mean difference -0.13460560988244 interval selection undecided
E3 n 10 mean difference -9.03333333333344 interval selection undecided
E4 n 22 mean difference -389.20128075872725 interval selection undecided
wall_s=0.767
exit 0
```

```text
$ python -B tools/interval_report.py --compare
Matched 24000 samples, 72000 intervals and all 36 tail tallies. Max absolute discrepancy 8.554268404736831e-14
wall_s=1.937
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
Read back 12 PNGs and SVGs, 577 labels. README matches 19 CSV claims. Max numeric error 1.8189894035458565e-12
wall_s=2.309
exit 0
```

```text
$ python -B tools/make_tables.py --compare
README claims matched 19
Matched all figure data, maximum absolute difference 1.8189894035458565e-12
Verified 5 Markdown files in pilot mode.
wall_s=1.885
exit 0
```
