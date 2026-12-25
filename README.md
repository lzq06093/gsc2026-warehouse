# Recall-aware palletizing • P1 T7 • v17

S1 checks the environment and runs ten MATLAB suites on synthetic examples. S2 checks the independently supplied BED-BPP dataset, order grouping and **synthetic recall probabilities**. S4 times the settings. S5 evaluates and tunes them. S6 compares the frozen settings on the gate group. The registry contains only S1, S2, S4, S5 and S6. Local runs provide development evidence. Formal validation is separate.

[Review guide](docs/review_v17.md) · [Computation versions](docs/computation_versions.md) · [Record and checkpoint formats](docs/data_model.md) · [Stage dependencies](stage_versions.json) · [AI work log](docs/genai/log.md)

## Offline checks

From the project root with Python 3.13 and the standard library, run

~~~powershell
py -3.13 -B tools/transitions.py
py -3.13 -B tools/verify_t1.py
~~~

The first command checks the independent transition table. The second checks the source, assertions, computation versions, framework version and deterministic code ZIP in memory. Synthetic inputs exercise both the decision rules and the launcher's main function. No MATLAB process starts during these checks. Scratch files stay under `out/`. Keep UTF-8 source with LF endings.

## T7 scope and verification

The user approved the B1 and M1R rounding rule before the v16 tuning run. The reviewed selection in `config/frozen_p1.json` is a fixed input to S1 and S6. S4 timed the first ten tuning orders and S5 tuned all 50. Keep that selection unchanged.

**Step one stops after the explicit S1 run.** Use synthetic gate examples only. No real S6 run, gate calculations or project report files are authorized in this step. The tenth suite tests the frozen selection, 200 synthetic orders, recovery, comparison and refusal of incompatible checkpoints. Offline Python tests use temporary folders.

When the existing v16 archives and original input are available, also run the following read-only check on the reviewed tuning evidence.

~~~powershell
python -B tools/freeze_p1.py --bundle dist/T2_v16_S5_local_results.zip
~~~

### Separate second step only

After explicit authorization, run the gate once from the reviewed commit. If a job fails, preserve the evidence and stop. Do not change the methods and retry. Use the actual result bundle name in the commands below.

~~~powershell
py -3.13 -B tools/run_local.py --stage S6 --timeout-seconds 1500 --exe "<path to matlab.exe>"
py -3.13 -B tools/gate_report.py --bundle "<S6 bundle>" --write
py -3.13 -B tools/gate_report.py --rebuild
~~~

Omit `--write` to check an archive against any existing files. Successful execution and satisfying the statistical conditions are separate outcomes. Read the [gate evidence contract](docs/data_model.md#gate-evidence-and-reports). The three summaries remain outside the code ZIP.

## Tune and compare synthetic run tables

With a full 33-column synthetic tuning table and a separate synthetic comparison table, run

~~~matlab
addpath('src')
tuned = rap.tuneSettings(trainingRuns);
results = rap.comparePlans(comparisonRuns,tuned);
disp(tuned.simpleRule)
disp(results(1).orders)
~~~

The [run table contract](docs/data_model.md#tuning-and-paired-comparisons) defines the input matrices and seven conventions specified by the v15 brief. Each method retains four settings plus B0. Each proposal gets the number of pallets actually used by the selected simple plan for that order. Both budgets and both proposals are reported with paired intervals. Negative differences favor the proposal. No gate decision is generated.

The eighth S1 suite uses synthetic recall probabilities and needs no external orders. It also exercises the 10 synthetic orders from the methods fixture through all 33 settings. Run `python -B tools/reference_compare.py` for the independent reference checks. Its optional `--write` flag regenerates only `tests/fixtures/compare_expected.json`. See [the review guide](docs/review_v17.md) for synthetic coverage.

## Small-grid lower bound

For a valid order of one to six boxes, with horizontal dimensions in multiples of 400 mm and heights in multiples of 300 mm, run the comparison from the extracted project root.

~~~matlab
addpath('src')
[row,exact] = rap.compareSmall(order,30);
disp(row)
disp(exact.seconds)
~~~

For just the integer program, call `exact = rap.smallExact(order)`. The default solver limit is 30 seconds. The optional second comparison output exposes the same solve for inspection.

The minimum is a **lower bound** for stable single-pallet plans on the same grid. The model enforces contact area but omits the inherited support polygon. The method side uses the full stability check. Only B0 and the eight M1R settings that use one pallet are eligible. A missing comparison has a NaN gap. A timed-out run supplies no exact cost.

The seventh S1 suite checks 30 fixed cases with synthetic recall probabilities. Run `python -B tools/reference_small.py` to verify the independent exhaustive answers. The optional `--write` regenerates only `tests/fixtures/small_expected.json` from the fixed stream. See [the model](docs/data_model.md#small-grid-lower-bound) and [the review guide](docs/review_v17.md).

## Run one method setting

Given a validated order with synthetic recall probabilities, choose one of the 33 settings and run it once. The first setting is B0.

~~~matlab
addpath('src')
configs = rap.methodConfigs();
config = configs(1);
sequence = rap.boxOrder(order,config.theta);
[plan,result] = rap.runConfig(order,config);
disp(result)
~~~

`sequence` lets you inspect the order before packing. The runner computes that sequence internally, uses the two position weights, audits the completed plan and evaluates ERC only if the audit succeeds. Inspect `result.issueCount` before using the cost. Each result describes one order and setting.

See [loading and settings](docs/data_model.md#loading-and-method-settings) for the five method families, rounding rule and result fields. Run `python -B tools/reference_methods.py` to compare the synthetic methods fixture byte for byte. The optional `--write` flag regenerates only `tests/fixtures/methods_expected.json`. S1 runs the sixth suite on synthetic inputs. The eighth suite exercises the tuning and comparison calculations on synthetic inputs.

## Pack and audit one order

With a validated order and the caller's chosen permutation of box indices, run

~~~matlab
addpath('src')
sequence = 1:numel(order.boxes);
plan = rap.packOrder(order,sequence);
issues = rap.checkPlan(order,plan);
assert(isempty(issues),strjoin(issues,newline))
~~~

The example uses input order. A real call must supply the complete permutation. The default planner chooses the first stable candidate in height order. It continues after each miss and carries deferred boxes, in order, to another empty pallet. For one pass only, call `[placed,angles,indices,rest] = rap.packPallet(order.boxes,sequence)`.

The [section 6.5 records](docs/data_model.md#placement-and-pallet-records) keep planned coordinates separate from the box ledger. The independent checker returns a column of diagnostic strings. The [review guide](docs/review_v17.md) describes the checks and synthetic fixtures. S1 exercises these functions without an external data file.

## Expected restacking cost (ERC)

Use the same input sequence to evaluate a weighted plan. The following call uses synthetic recall probabilities from the order. The two example weights are in mm.

~~~matlab
weights = [500 75];
weighted = rap.packOrder(order,sequence,weights);
[total,perPallet] = rap.planErc(order,weighted);
~~~

The first weight scales the additional expected moves. The second penalizes differences in high-risk flags down the stack. Both `rap.packOrder` and `rap.packPallet` accept the optional last argument. Omitting it or passing `[0 0]` preserves the previous height-only policy. Direct calls use the supplied loading sequence. The method runner derives it from the order and the chosen share. Neither weights nor ERC are stored in the plan.

See the [cost and scoring definitions](docs/data_model.md#expected-restacking-cost) and [review guide](docs/review_v17.md). Run `python -B tools/reference_erc.py` for the independent exact comparisons. Its `--write` option regenerates only `tests/fixtures/erc_expected.json`. The S1 tests include all previous packing examples.

## Candidate positions and support

Use the [numeric geometry interface](docs/data_model.md#numeric-packing-geometry) on synthetic boxes. This example evaluates one position above a box on the deck.

~~~matlab
addpath('src')
a = [0 0 0 600 400 200];
base = rap.supportPolygon(zeros(0,6),cell(0,1),a);
rows = rap.candidates(a,[600 400 200],[0 90],10,5);
[polygon,ratio,ok] = rap.supportPolygon(a,{base},[0 0 200 600 400 200]);
~~~

The list contains eight candidates. The box directly above the first box has full contact and passes the center check. In general, call `rap.supportPolygon` on a candidate's first six columns before accepting it. The list filters on physical contact area and leaves the inherited support check to the caller.

S1 includes `tests/packingTest.m`. Run `python -B tools/reference_packing.py` to reproduce the synthetic answers in memory and compare every byte. The `--write` option regenerates only `plans_expected.json`. The geometry fixture remains frozen. See the [review guide](docs/review_v17.md) for the independent algorithms and timing method.

## Order data and grouping

Use `rap.loadBedBpp(file, expectedBytes)` to read compact order and box columns. Omit the second argument to skip the byte-count check. `rap.splitOrders(orders)` uses the fixed settings in `rap.sampling()`. The three output groups contain just order IDs and consecutive shuffled ranks. See [the compact format](docs/data_model.md#compact-bed-bpp-input) for units and ordering.

The offline checker recomputes the synthetic answers, compares the bytes, tests both shuffle vectors and checks that individual incorrect rules change the result. Run `python -B tools/reference_orders.py` to compare the fixture alone. Use `--write` only when deliberately regenerating its expected answers.

`tests/dataTest.m` checks data handling in S1. The small split fixture uses groups of 2, 3 and 4. Production group sizes are 50, 200 and 500. The tests use synthetic recall probabilities. Label any later chart that uses these values “synthetic recall probabilities”.

For context, the v08 standalone tests ran on MATLAB R2025a (25.1.0.2943329) on 2026-12-25 JST. At 00:14 the 18 data tests passed. At 00:16 all 93 contract and recovery tests passed. The [work log](docs/genai/log.md) links these runs to the v08 commit. Review the separate run evidence for this release.

## Dataset and citation for S2, S4, S5 and S6

Obtain the original JSON from [the BED-BPP distributor](https://floriankagerer.github.io/dataset/). The repository and ZIPs do not distribute the dataset. Cite [Kagerer et al. (2023), *IJRR* 42(11)](https://doi.org/10.1177/02783649231193048).

- Expected size: 78,279,099 bytes.
- SHA-256: `6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc`.
- For the Windows launcher put the file under `data/raw/bed-bpp_v1.json` in the project. S1 needs no data file.
- For direct MATLAB use place `p1_data/bed-bpp_v1.json` next to the extracted `p1` folder. Verify the file size and digest before direct use.

## Windows development run

Run from the project root. Omit `--exe` if the desired executable is on the search path. The default stage is S1.

~~~powershell
py -3.13 -B tools/run_local.py --stage S1 --exe "<path to matlab.exe>"
~~~

Each run builds and checks the ZIP in memory, extracts a fresh copy under `out/local/<JST run ID>/p1` and creates private temporary and preference folders. The launcher clears MATLABPATH and requests hidden, below-normal execution. An unnamed Windows Job Object owns the new process before it starts running. Failure to set `KILL_ON_JOB_CLOSE` prevents launch. When the launcher process exits, closing the job stops its process tree. After a normal process exit, the launcher clears this setting before closing the job. A timeout (default 1,200 seconds, adjustable via `--timeout-seconds`) stops only its process tree. Python remains outside that job to record failure and preserve evidence. The launcher always starts from scratch.

S1 records two independent decisions.

- **`s1_complete`** requires S1 to report `COMPLETE` for the current release. Statistics remains mandatory. Missing Statistics and Machine Learning Toolbox leaves S1 at `ERROR`.
- **`local_dev_check`** requires all seven fresh S1 results, zero reuse, passed environment, integer solver, image and test probes, zero invalid timing boxes and all source tests passed with none failed or incomplete. A failed statistics probe is accepted for development only when a readable product inventory excludes Statistics and Machine Learning Toolbox and the diagnostic contains `normcdf`. Memory and Simulink may be unavailable. A timeout always fails the local check, even if a result already exists.

S2, S4, S5 and S6 check the input size, SHA-256, ten Python reference counts and the digest of the sorted unique IDs before launching MATLAB. The launcher uses a hard link in the run folder when available, falling back to a copy. The staged file and the original after execution must have the expected digest. Treat both paths as read-only.

S2 records the MATLAB status in `s2_complete`. Its `local_dev_check` requires both fresh checks to pass, with the allowed fields, matching reference counts, ordered ID lists and risk summaries. The maximum absolute mean error must be at most 1e-12. Each read has its own measured duration. Stop and report a read over ten minutes or insufficient memory. A fresh explicit S2 run records `previousStagesComplete` without using it as a pass criterion.

The launcher records the MATLAB exit code separately. Its own exit code is 0 for development success, 1 for failure (including evidence failure), or 2 for an argument or host error before launch. The launcher retains its T2 filename prefix. Each attempted run preserves a result bundle under `dist/T2_v17_<stage>_local_results.zip`, adding a numeric suffix to avoid overwriting. It contains the stage ZIP or a missing-result notice, a batch log, the JSON record with `official: false` and SHA256SUMS.txt. Inspect private paths before sharing. Never distribute the run folder or preferences.

After development acceptance, `py -3.13 -B tools/package_t1.py` writes `dist/p1_code_v17.zip`. Compare its SHA-256 with `codeZipSha256` in the run record. Retain all earlier bundles.

## Direct use in MATLAB R2025a or later

Use the Windows launcher above for step one. Automatic selection can advance to S6 on a later invocation and requires authorization for that stage. For general recovery, extract the code ZIP to a new project folder for the first run. Keep that folder for recovery. Do not mix legacy logs without a computation version into a new workspace. Use one writer at a time.

~~~matlab
unzip('p1_code_v17.zip','p1')
cd p1
START_HERE("S1")
~~~

- `START_HERE` inspects stages in registry order. It runs only the first unfinished stage and then returns. If all stages have completed it reports that nothing remains. Completion requires a matching successful summary, its result ZIP, usable checkpoints with matching attempts and no unresolved marker.
- `START_HERE("S1")` or `START_HERE("S2")` explicitly selects a stage for development. It records whether its predecessors have completed. Selection never changes the pass criteria.

When running S2 directly in MATLAB, if `out/S2/<computeVersion>/resource_stop.txt` remains, investigate and resolve the resource problem, then delete that marker so S2 can read the data again. The Windows launcher uses a fresh run folder each time.

The result is `results_v17_<stage>_<platform>_<timestamp>_JST.zip`. After export, any status other than `COMPLETE` raises `rap:IncompleteStage`. For `CONTINUE`, run the same entry point in the same folder to resume. For `ERROR`, preserve the ZIP and diagnostics for review. If startup or export fails, preserve the partial output and error. After `COMPLETE`, inspect optional results.

## What S1 records

1. MATLAB release and product inventory via `ver`. A product entry alone cannot demonstrate a usable license. The environment check times 1,000 calls to `rap.validateBox` on synthetic records. Invalid records are reported. S1 has no speed threshold.
2. Optional memory observations in bytes. Windows uses `memory()` for a snapshot of the host and process. Other platforms try fixed Linux files via `rap.readTextFile`. Injected readers always use that text path. Host totals do not establish an account quota. A finite cgroup limit may be shared. Missing host figures leave the probe unavailable with diagnostics.
3. An integer problem with relaxed optimum 0.5, integer optimum 1 and a 30-second solver limit. A separate statistics check evaluates `normcdf(0)`. These require Optimization Toolbox and Statistics and Machine Learning Toolbox respectively.
4. Off-screen PNG export and readback, followed by the contracts, recovery, data, packing, ERC, methods, small-grid, comparison, stage-run and gate-run suites. The launcher derives the expected count from all ten source files. The report contains names, counts and a transcript.
5. An optional Simulink library startup check runs last. It leaves an existing library open. No model is built or simulated. Startup failure is reported as `unavailable`.


## What S2 records

The required `data` and `recall` checks each load the JSON independently. The first checks dataset totals and records sorted unique IDs and three shuffled ID lists. The second builds, validates and regenerates orders only for ranks 1 through 250 at a synthetic mean of 0.03. It retains aggregate counts, mean error and two rank-ordered vectors. For the final 500 it retains only the ID list. See [S2 evidence](docs/data_model.md#s2-evidence) for the exact fields.

## Checkpoints and computation versions

Checkpoints and the cumulative budget belong to `out/<stage>/<computeVersion>/`. The global CSV also records all stages. Reuse requires matching stage, computation version, MATLAB version and platform (`computer`), plus a structurally valid result. A code release or framework version change alone leaves completed work reusable. Reused records retain their original `codeVersion`, `frameworkVersion` and `attemptId`. Checkpoints, active markers and `summary.json` record platform and framework version. A summary from another platform cannot advance automatic stage selection. Keep prior checkpoint folders. A fresh local run deliberately uses an empty working copy.

Each stage writes `active.mat` before each probe and removes it after committing that probe. After an interrupted call, rerun `START_HERE`. A matching completed record wins. Otherwise the next session charges at most 900 seconds in both logs. Optional probes become unavailable after an interruption. A required probe can retry once if time permits. A second interruption creates a persistent failed result and stops this version for review. A normal returned error remains retryable. Only reserved temporary files matching `rap<stage>tmp_<token>` with a known extension are cleaned up. Use a new working folder for a clean rerun.


All stages check time between probes and reserve two minutes per session. Sessions last ten minutes for S1 through S5 and twenty for S6. Cumulative limits are 30 minutes for S1, S2 and S4, 120 minutes for S5 and 240 minutes for S6. Corrupt log rows are flagged and excluded, which can understate usage. A blocked native operation can outlast a cooperative check. The Windows launcher has its own independent timeout.

Follow [the version update procedure](docs/computation_versions.md#updating-computation-versions) and [rerun rules](docs/computation_versions.md#when-a-rerun-is-required) when changing MATLAB, tests, fixtures or settings. Shared definitions live in `config.m`, stage settings in `stageS1.m`, `stageS2.m`, `stageS4.m`, `stageS5.m` and `stageS6.m`, and stage registration in `stageRegistry.m`.

The Windows process-tree check, `tools/check_windows_job.py`, has been written but has not been run; it is separate from offline acceptance. No formal run is claimed.
