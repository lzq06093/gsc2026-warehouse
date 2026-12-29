# Recall-aware palletizing

How can a warehouse pack boxes so that a later recall requires fewer extra moves? This project compares pallet layouts in MATLAB. It models expected restacking cost (ERC) as the expected number of extra moves needed to reach recalled boxes. Python checks the calculations and reproduces the reports.

P1 covers order selection, static 3D packing, stability checks, recall-risk scoring and paired comparisons. The first local decision and data review are complete. **All results remain provisional.** Formal GitHub Actions validation and a warehouse evaluation on real orders remain pending.

## P3 warehouse flow

The [warehouse ledger](docs/warehouse_flow.md) tracks synthetic boxes through intake, storage, sorting, palletizing, loading and departure. The original S1 suite checks four complete examples, including all 1,039 events and 315 transport jobs. The optional [robot traffic model](docs/robot_traffic.md) adds assignment, collision avoidance, temporary stops and jam resolution. Its S1 suite checks five warehouses and twenty jams. Travel defaults to independent shortest distances. The arm uses a fixed duration per placement. With traffic enabled, [pre-load recall](docs/warehouse_recall.md) handles requests from order notice through loading. S1 exercises cases with synthetic inputs and the existing arm planner. The v29 S7 and S8 regressions retain the second evaluation's scenario selection. See the [current review guide](docs/review_v51.md) for inputs and read-only checks.

Set `options.traffic=true` and `options.twoArms=true` to enable [scanning before placement](docs/two_arms.md). Each lane has a packing arm and a separate problem pallet. Either arm can retrieve stacked boxes. Only one may handle a pallet recall at a time. The original behavior remains the default. Run `python -B tools/reference_two_arms.py` to reproduce the synthetic controls. The [overhead view](docs/warehouse_view.md) covers the default rows layout.

The v32 [rack islands](docs/rack_islands.md) layout adds two intake arms, eight rack arms, three outbound arms, short FIFO belts and directed traffic for up to seven robots. Select `rap.warehouseMap("islands")` with both traffic and twoArms enabled. Run `python -B tools/reference_islands.py` to check the 20 synthetic histories. The [v33 side-grip model](docs/rack_arm.md) covers UR20 rack arms on islands 1 through 7. Each rack operation takes 42 model seconds. Flat, narrow or heavy loads that fail the grip or payload screen require island 8. Run `python -B tools/reference_rack.py` to check the synthetic station controls. The [island overview](docs/warehouse_view.md) reconstructs doors, rack operations and belt order directly from the logs. Gate 3 follows the view work.

To render the synthetic island films, use MATLAB `addpath('tools')`, then `film_islands()` and `film_rack()`. The videos, PNG stills and read-back summaries stay under `out/film_v34`. The rack cutaway replays two transfers using the geometric model at double speed. Pass a fresh output folder to each function to retain previous renders.

For the original rows overview, from the project root in MATLAB, run `addpath('tools')` and `folder = film_warehouse();` to render the synthetic overview. The tool writes a 1920 x 1080 MP4 and a still at model second 1338, then decodes every video frame. Use `python -B tools/reference_scene.py` for the independent check of 574 samples. The optional external comparison is documented in the [review guide](docs/review_v51.md).

## P2 recall station

The [recall station](docs/recall_model.md) starts from an audited pallet plan. It orders incoming events, tracks boxes, pallets and requests, offers the next tasks and records safety rejections or human handoffs. After loading, shipment proceeds even if a recall arrives. S1 uses synthetic orders. The separate S7 stage uses only the gate partition.

The [safety gate](docs/safety_gate.md) checks current and proposed pallet layouts, lift obstructions and pre-load refusals. An independent static force model tests how conservative the gate is. The caller must check a proposed action before recording completion. The original P1 results below are unchanged.

The station uses the [UR20 arm model](docs/arm_model.md). It computes forward poses, enumerates downward flange solutions and measures separations between approximate links, held objects and obstacles. UR10e is a cross-check only.

The [single-box planner](docs/motion_planning.md) tests six legs between a supplied source and destination. It checks an approximate payload curve, selects a fixed posture and searches a small ordered set of routes with adaptive clearance checks. It does not choose the box, choose a destination, update the ledger or replace the pallet stability gate. The workcell is synthetic. See the motion notes for the distinction between sampled and continuous margins.

The [automatic recall loop](docs/recall_run.md) pairs this planner with two side tables, the ledger and the gate. Use `[cell,steps] = rap.runRecall(rap.recallStation(),ledger)` for a batch. To add requests between actions, use `rap.openCell` and `rap.stepRecall`. The arm returns home before departure. A blocked station can exchange pallets automatically before resorting to a human handoff. The [cell model](docs/cell_model.md) describes timing and reproduction checks.

### Timed recall in Simulink

An optional [dedicated aisle](docs/oversize_zone.md) models individual large goods and pre-load returns outside the ordinary grid. The [oversize report](results/p3_oversize.md) uses only synthetic items. Omit the oversize field for the original workflow.

Optional [service priority](docs/priority.md) ranks urgent, timed, official and normal orders in the island model. The [paired tuning pilot](results/p4_priority.md) reports earlier and later departures separately. Priority is off by default.

The optional [express pallet carrier](docs/express_cart.md) collects urgent parcels at the second intake arm. Both priority and the heavy zone must be enabled. The [three-way pilot](results/p4_cart.md) compares shipment times and intake scan costs.

Optional [order changes](docs/order_change.md) modify due times and classes, withdraw specific boxes or cancel orders. Retained inventory stays in the warehouse and is reported separately from recalls.

Optional [equipment interruptions and aisle closures](docs/faults.md) add pre-pick reassignment, retirement, partial pallet transfer and staff assistance. The view shows equipment failures, closures and the number of help calls. The ordinary gate verdict remains separate.

Optional [home charging](docs/battery.md) uses the existing robot homes. The [pilot](results/p4_battery.md) compares four starting charge profiles on tuning orders.

[Supply ordering](docs/supply_order.md) compares the fixed schedule with M2 and M3 on unchanged pallet geometry. The [paired pilot](results/p4_supply.md) and [decision timings](results/p4_supply.json) cover the tuning groups.

The optional [heavy area](docs/heavy_zone.md) uses a larger arm at door 2, island 8 and station 3. It can also pack ordinary orders. The model tests static loads only. The pilot is limited by the small number of heavy boxes. Set heavyZone to logical true for the islands workflow to enable it.

The [warehouse gate](docs/flow_gate.md) uses 20 predeclared island scenarios, an independent Python calculation and six checks. S9 is a single authorized evaluation. For routine work use the synthetic flow controls. The gate is local development evidence. Formal GitHub Actions verification is pending. Even a clean set of 20 runs cannot exclude other stalls.

**S8 requires Simulink.** The [cell model](docs/cell_model.md) adds a 500 Hz controller, six joint servos and a vacuum sensor. The planner can run first because the decisions in these cases do not depend on time. See the [timing report](results/p2_cell.md) for simulated durations and path errors on the twenty second-evaluation routes.

In a fresh MATLAB session at the project root, generate and open the model with synthetic A as its default input. Use a new output folder.

```matlab
addpath('src','tools')
file = rap.buildCell(fullfile(pwd,'out','example-cell'));
open_system(file)
```

Close the model before calling `show_cell()` to save diagrams and the synthetic H plot. Use `film_recall()` for the illustrative exchange video. Model files, plots and video stay outside the release archive.

**[The first Gate 2 evaluation](results/p2_recall_first.md) did not qualify.** All seven lower requests must end with automatic closure. Six did. Case 4 required a human handoff (`arrange`) because the greedy rebuild search found no complete sequence. Case 2 also required a handoff, in the middle tier. The audit found zero collisions, unstable surfaces and replay mismatches.

The [second evaluation](docs/recall_gate.md) uses twenty disjoint ranks and screens out whole pallets with an overweight box. The [second local report](results/p2_recall.md) records the decision and the extra pallet cost. The four conditions remain unchanged. Verify the evidence read-only with `python -B tools/recall_report.py --compare dist/T2_v29_S7_local_results.zip`. A successful comparison confirms reproducibility even when the gate fails. Formal verification requires GitHub Actions.

## Provisional P1 results

On 200 distinct BED-BPP orders, the primary comparison found **12.5% lower mean planned ERC for M1R than for B1**. M1R had lower ERC on 172 orders and higher ERC on 28. All methods used synthetic recall probabilities with a 3% mean. The planner knew the same probabilities that the evaluator used.

| B1 pallet allowance | Proposal | B1 mean ERC | Proposal mean ERC | Change from B1 | Orders with higher ERC |
|---|---|---:|---:|---:|---:|
| Loose | M1R | 1.5488 | 1.3548 | −12.52% | 28 |
| Loose | M1 | 1.5488 | 2.7477 | +77.41% | 193 |
| Tight | M1R | 3.0354 | 2.6961 | −11.18% | 27 |
| Tight | M1 | 3.0354 | 2.7598 | −9.08% | 125 |

B0 is the baseline packing plan. Loose gives B1 at most one pallet above B0 for each order. Tight gives B1 the B0 count. In either case, the proposal receives the number B1 actually used. Loose M1R used 481 pallets overall, B1 used 500 and B0 used 404. Loose M1 performed worse than B1 on both mean cost and the majority of orders. Tight M1 illustrates why both measures matter. Its mean fell even though 125 orders had higher cost.

The prespecified 95% percentile interval for the loose M1R difference (proposal minus B1) was [−0.344, −0.023]. The distribution is skewed. Large losses on a minority of orders matter. Two post hoc intervals that account for skew extend above zero. The original local decision stands, but the direction of the upper endpoint depends on the interval method.

Read the [full provisional comparison](results/p1_gate.md) and [limitations](docs/limitations.md) together. The [gate JSON](results/p1_gate.json), [anonymous CSV](results/p1_gate_runs.csv) and [post hoc reference JSON](results/p1_gate_reference.json) also contain provisional results based on synthetic recall probabilities. The intervals describe a static model for this sample. No physical restacking was measured.

## How the experiment works

1. Select orders destined for `euro-pallet` containing 10 to 90 individually feasible boxes. Keep one representative of each multiset of normalized box dimensions. A fixed shuffle separates 50 tuning orders, 200 gate orders and 500 orders reserved for later evaluation.
2. B0 starts with a footprint-based loading order and low placements. B1 postpones a share of high-risk boxes. B2 penalizes mixed-risk stacks. M1 scores positions by height and additional ERC. M1R combines ERC scoring with changes to the loading order.
3. Tune on 50 orders only. The [frozen settings](config/frozen_p1.json) select B1 as the simple rule and retain four settings per family. Each family also has B0 available as a fallback.
4. Compare the fixed settings on the same 200 orders under each budget. The loose M1R comparison alone determines the primary statistical and pallet criteria. The other three comparisons are references. Repeating this experiment on the same orders can establish reproducibility only.

See the [data model](docs/data_model.md) for geometry, scoring, tie rules, sample selection and interval definitions.

## Verify the results

Use Python 3.13 and the standard library from the repository root. These checks do not launch MATLAB.

~~~powershell
python -B tools/transitions.py
python -B tools/verify_t1.py
python -B tools/gate_report.py --rebuild
python -B tools/gate_reference.py
~~~

The first two commands verify the state tables, test inventory, packaging and synthetic cases, including the independent P2 recall, safety, arm, motion and complete recall calculations. The last two require the files in `results/`, which are kept outside the code ZIP.

- `--rebuild` uses the CSV and the JSON source block to regenerate the JSON and Markdown in memory. A byte match establishes internal consistency among the three files. It cannot prove that they came from the recorded run.
- `gate_reference.py` reads only the anonymous CSV as experimental input, checks its SHA-256 and verifies twelve post hoc 95% intervals. It uses 20,000 resamples per comparison and restarts the same random stream for each. The prespecified gate calculation used a separate 10,000-resample procedure. The reference calculation has no role in the decision.

### Check original evidence

These commands also require the original dataset and local archives. They verify existing evidence without running S5 or S6 again.

~~~powershell
python -B tools/freeze_p1.py --bundle dist/T2_v16_S5_local_results.zip
python -B tools/gate_report.py --bundle dist/T2_v17_S6_local_results.zip
python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
~~~

Use `--bundle` for an exact match to the original report files. It identifies missing files. For a future rerun, supply the candidate archive to `--compare`. It verifies the bundle, lists both sets of provenance and compares measurements, selections, intervals and decisions without writing files. See the [comparison tolerances](docs/data_model.md#closeout-checks).

| Stage | Original source commit | Required archive in `dist/` |
|---|---|---|
| S5 tuning | `7611dff` | `p1_code_v16.zip` |
| S6 gate | `f98286b` | `p1_code_v17.zip` |

The release ZIP contains the work log. Later commits added log entries, so even a rebuild with identical computation inputs can have a different ZIP checksum. Preserve the exact original archives. See [updating computation versions](docs/computation_versions.md#updating-computation-versions) and the [recovery rules](docs/computation_versions.md#when-a-rerun-is-required).

## Dataset and citation

Obtain the source JSON from the [BED-BPP distributor](https://floriankagerer.github.io/dataset/). Cite Kagerer et al. (2023), [BED-BPP: Benchmarking dataset for robotic bin packing problems](https://doi.org/10.1177/02783649231193048), *IJRR* 42(11). The source data is not distributed with this repository or its code archives. Dataset redistribution terms remain unverified.

For data checks, place `bed-bpp_v1.json` under `data/raw/`. Its expected length is 78,279,099 bytes and its SHA-256 is `6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc`. Python checks counts and identity before MATLAB starts, including a rounded mean of 43 boxes per order and a sample standard deviation rounding to 14. For direct MATLAB use the input belongs in `p1_data/` beside the extracted `p1/` folder.

## Run the local tests

S1 uses synthetic orders and the frozen settings included in the code ZIP. It needs no external dataset. The project targets MATLAB R2025a or later with Optimization Toolbox and Statistics and Machine Learning Toolbox. Simulink startup and memory reporting are optional environment probes.

~~~powershell
py -3.13 -B tools/run_local.py --stage S1 --timeout-seconds 3600 --exe "<path to matlab.exe>"
~~~

The Windows launcher creates a fresh working copy under `out/local/` and runs MATLAB in the background. Local evidence is saved under `dist/`. The default timeout is 1,200 seconds. The separate Windows Job Object test, `tools/check_windows_job.py`, passed on 2026-12-25 JST. The owned process tree ended both on timeout and on abrupt launcher exit. An unrelated control process survived both cases.

The launcher records the development verdict separately from the MATLAB stage status. The local machine lacks Statistics and Machine Learning Toolbox. A missing `normcdf` leaves S1 at `ERROR` even when all tests pass. The development check accepts only the documented missing-toolbox exception, with the required probes and all tests passing without reuse. Keep private run folders and raw identifiers out of public releases.

For direct MATLAB testing, extract the verified code ZIP printed by `tools/package_t1.py` into a new folder, enter that folder and call `START_HERE("S1")`. An incomplete stage preserves its result ZIP before raising `rap:IncompleteStage`. Inspect the diagnostics before considering recovery. Running `START_HERE` without an argument can advance to later stages.

For the separate model comparison, add `tools` to the MATLAB path and call `check_arm_model()` with Robotics System Toolbox installed. This check uses the installed UR10e visuals and does not distribute them. The S1 arm suite needs only base MATLAB. The full S1 environment checks above remain unchanged.

To render the illustrative transfer with base MATLAB, use `addpath('tools')` and `folder = film_move();`. This optional tool writes a 30 fps MP4 and six stills to a new folder under `out/`. Playback speed is illustrative. The film is outside S1.

## Project map

| Component | Contents |
|---|---|
| `src/+rap/` | MATLAB state contracts, recall station, data preparation, geometry, scoring and stage probes |
| `tests/` | MATLAB suites and deterministic synthetic fixtures |
| `tools/` | Python reference calculations, release packaging and local checks |
| `config/` | Frozen selection used by S1, S6, S7, S8, S9 and S10 |
| `results/` | Anonymous gate records and provisional summaries |
| `docs/` | [Current review guide](docs/review_v51.md), [computation versions](docs/computation_versions.md) and [work log](docs/genai/log.md) |

S1 checks the environment and runs the tests. S2 validates the dataset and groups. S4 measures runtime, S5 tunes and S6 compares. S7 runs the fixed recall gate. S8 checks the timing model. S9 runs the warehouse gate. S10 runs the [exception gate](docs/exception_gate.md) with 51 checkpoints. See the [options list](docs/options.md) for defaults and dependencies. S1 already includes the full MATLAB unit test suite, so there is no separate S3. Files `docs/review_v04.md` through `docs/review_v28.md` are historical records of earlier releases.

The [warehouse progress search](docs/progress_argument.md) checks reservation hypotheses, stalled work and continuous travel. Its [local report](results/p4_stall.md) distinguishes the original circular wait from post-repair trials and retains examples of delayed sorting access.

## Exception gate records

The first local S10 did not qualify. Two size screens in B06 remained at HOLD without a verified transfer. Keep the three `results/p4_exceptions` files and the original code and evidence ZIPs unchanged. The [second assessment](docs/exception_gate.md) reuses the same 80 previously seen gate orders with the specified new prefixes. Eligible screens use the existing separate aisle under a common rule for all scenarios. Its outputs use the `p4_exceptions_repeat` prefix. Use the review commands to verify saved results without launching another evaluation.

The [second local evaluation](results/p4_exceptions_repeat.md) qualified. B06 sent all 215 cartons, including the two verified aisle transfers. The [first evaluation](results/p4_exceptions.md) remains unqualified. These results reuse the same orders and do not establish a research conclusion.

## Pallet experiments | pilot

[The pilot protocol](docs/experiments_cell.md) covers exhaustive and sampled ERC (S11), four-rate capacity comparisons (S12) and matched repair policies (S13). Each stage has 50 tuning checkpoints. Use the authenticated launcher for the numeric input projection. The original approval file is absent. No pilot can choose the reserved group. All trial results are labeled pilot. See the [review guide](docs/review_v51.md) for scripts, limitations and evidence.

## Warehouse experiments (v47, pilot)

The [warehouse protocol](docs/experiments_flow.md) covers paired supply methods (S14), seven stressors (S15) and seven matched withdrawal locations (S16). Each stage uses the same 50 tuning orders. The primary E3 difference is measured at the last seal. The new handling-time and feed-width options are off by default. All experiments remain pilot-only. See the [review guide](docs/review_v51.md) for reproduction and remaining limitations.

## Timed warehouse replay

[Warehouse execution (E7)](docs/warehouse_model.md) converts a completed schedule to a dependency graph and runs seven sampled vehicle drives and thirteen arm clocks in Simulink. S17 is opt-in. The four synthetic cases and three archived S9 examples use the same release order with and without a slow vehicle and arm. See the [review guide](docs/review_v51.md) for the comparison and movie. The model covers sampled vehicle clearance and transfer sequencing. It does not establish physical safety or predict actual plant throughput.

### Exploring failure cases offline

[S18](docs/weak_spots.md) compares three fixed sources of synthetic warehouse scenarios. Each source has sixty attempts including rejected inputs. The [Codex hypotheses](docs/genai/weak_spots.md) were committed before trial. S18 is optional. AI has no runtime control. See the [current review guide](docs/review_v51.md) for local evidence checks.

## Paired estimates and figures | pilot

Pilot E2 had 44 lower, 6 higher and 0 tied costs on 50 orders. The mean M1R minus B1 difference was -0.135 moves. Pilot E3 averaged -9.03 s for two-way minus fixed across 10 warehouse means. Pilot E4 had 22 lower-tier pairs that completed both policies. Local minus rebuild averaged -389.20 s in this subset. Manual completion time is unknown.

These observations use tuning orders. The [analysis plan](docs/analysis_plan.md) specifies the paired comparisons, inclusion rules and limits. The [synthetic interval study](results/p5_interval_study.md) records coverage and misses on both sides. The interval choice is still open. Formal analysis is blocked.

From the project root with the archived reports available, run `addpath('tools'); folder = make_figures();` in MATLAB. This produces all twelve figures and their CSVs, SVGs and English captions in `out/figures/` on the first run. Keep the returned folder for a subsequent run. Use `python -B tools/make_tables.py` for the tables and open `out/tables/index.md`. Verify the first set with `python -B tools/figure_report.py --compare` and `python -B tools/make_tables.py --compare`. The checks reconstruct the published numbers from the saved measurements.

## Rehearse the checks offline

The [six manual workflow templates](ci/) are inactive. They perform no automatic publication. The [verification plan](docs/ci_plan.md) describes the split jobs, historical solver snapshots, comparison rules and blocked download links. Linux verification has not been run.

From the root of a clean full-history clone, use Python 3.13. No raw order file, private instruction file or earlier run directory is needed for the Python checks and MATLAB smoke test. The rehearsal creates a separate local checkout and runs the steps in template order.

```text
python -B tools/ci_workflows.py --compare
python -B tools/rehearse_ci.py --run --python-only
```

For the Windows smoke test use `python -B tools/rehearse_ci.py --run --exe "<installed-matlab>"` with the absolute executable path. When the archived S6, S7, S9 and both S10 results already exist in dist, add `--evidence dist` for five read-only decision checks. Inspect the saved PNG and receipts under `out/ci-r`. Use `python -B tools/rehearse_ci.py --compare` to verify that full evidence rehearsal. The application does not acquire licenses or access a remote service during local rehearsal.

Use `python -B tools/scan_release.py --compare` for a local release inventory. The inventory is a review aid. It never edits history. Keep the files and results private pending user review.
