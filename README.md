# Recall-aware palletizing • P1 T2 • v08

This release implements the stage framework. **S1 is the only registered stage.** It checks the environment and the v1 record contracts with synthetic examples. It needs no dataset. The standalone BED-BPP reader and grouping functions use synthetic fixtures for this review. No stage reads order data in v08. Local development evidence is kept separate from formal validation, which remains pending.

[Review guide](docs/review_v08.md) · [Computation versions](docs/computation_versions.md) · [Record and checkpoint formats](docs/data_model.md) · [Stage dependencies](stage_versions.json) · [AI work log](docs/genai/log.md)

## Offline checks

From the project root with Python 3.13 and the standard library, run

~~~powershell
py -3.13 -B tools/transitions.py
py -3.13 -B tools/verify_t1.py
~~~

The first command checks the independent transition table. The second checks the source, assertions, computation versions, framework version and deterministic code ZIP in memory. Synthetic inputs exercise both the decision rules and the launcher's main function. No MATLAB process starts during these checks. Scratch files stay under `out/`. Keep UTF-8 source with LF endings.

## Order data and grouping

Use `rap.loadBedBpp(file, expectedBytes)` to read compact order and box columns. Omit the second argument to skip the byte-count check. `rap.splitOrders(orders)` uses the fixed settings in `rap.sampling()`. The three output groups contain just order IDs and consecutive shuffled ranks. See [the compact format](docs/data_model.md#compact-bed-bpp-input) for units and ordering.

The offline checker recomputes the synthetic answers, compares the bytes, tests both shuffle vectors and checks that individual incorrect rules change the result. Run `python -B tools/reference_orders.py` to compare the fixture alone. Use `--write` only when deliberately regenerating its expected answers.

**MATLAB execution status for v08**

The 93 S1 methods and the separate tests in `tests/dataTest.m` have not been executed in MATLAB. No stage runs `dataTest.m` until S2 is registered. It is included in the computation digest and excluded from the S1 test count. The small split fixture uses groups of 2, 3 and 4. The production settings remain 50, 200 and 500.

## Windows development run

Run from the project root. Omit `--exe` if the desired executable is on the search path. The default stage is S1.

~~~powershell
py -3.13 -B tools/run_local.py --stage S1 --exe "<path to matlab.exe>"
~~~

Each run builds and checks the ZIP in memory, extracts a fresh copy under `out/local/<JST run ID>/p1` and creates private temporary and preference folders. The launcher clears MATLABPATH and requests hidden, below-normal execution. An unnamed Windows Job Object owns the new process before it starts running. Failure to set `KILL_ON_JOB_CLOSE` prevents launch. When the launcher process exits, closing the job stops its process tree. After a normal process exit, the launcher clears this setting before closing the job. A timeout (default 1,200 seconds, adjustable via `--timeout-seconds`) stops only its process tree. Python remains outside that job to record failure and preserve evidence. The launcher always starts from scratch.

The JSON record has two independent decisions.

- **`s1_complete`** requires S1 to report `COMPLETE` for the current release. Statistics remains mandatory. Missing Statistics and Machine Learning Toolbox leaves S1 at `ERROR`.
- **`local_dev_check`** requires all seven fresh S1 results, zero reuse, passed environment, integer solver, image and test probes, zero invalid timing boxes and all source tests passed with none failed or incomplete. A failed statistics probe is accepted for development only when a readable product inventory excludes Statistics and Machine Learning Toolbox and the diagnostic contains `normcdf`. Memory and Simulink may be unavailable. A timeout always fails the local check, even if a result already exists.

The launcher records the MATLAB exit code separately. Its own exit code is 0 for development success, 1 for failure (including evidence failure), or 2 for an argument or host error before launch. Each attempted run preserves a result bundle under `dist/T2_v08_S1_local_results.zip`, adding a numeric suffix to avoid overwriting. It contains the stage ZIP or a missing-result notice, a batch log, the JSON record with `official: false` and SHA256SUMS.txt. Inspect private paths before sharing. Never distribute the run folder or preferences.

After development acceptance, `py -3.13 -B tools/package_t1.py` writes `dist/p1_code_v08.zip`. Compare its SHA-256 with `codeZipSha256` in the run record. Retain all earlier bundles.

## Direct use in MATLAB R2025a or later

Extract the code ZIP to a new project folder for the first run. Keep that folder for recovery. Do not mix legacy logs without a computation version into a new workspace. Use one writer at a time.

~~~matlab
unzip('p1_code_v08.zip','p1')
cd p1
START_HERE
~~~

- `START_HERE` inspects stages in registry order. It runs only the first unfinished stage and then returns. If all stages have completed it reports that nothing remains. Completion requires a matching successful summary, its result ZIP, usable checkpoints with matching attempts and no unresolved marker.
- `START_HERE("S1")` explicitly selects a stage for development. It records whether its predecessors have completed. Selection never changes the pass criteria.

The result is `results_v08_<stage>_<platform>_<timestamp>_JST.zip`. After export, any status other than `COMPLETE` raises `rap:IncompleteStage`. For `CONTINUE`, run the same entry point in the same folder to resume. For `ERROR`, preserve the ZIP and diagnostics for review. If startup or export fails, preserve the partial output and error. After `COMPLETE`, inspect optional results.

## What S1 records

1. MATLAB release and product inventory via `ver`. A product entry alone cannot demonstrate a usable license. The environment check times 1,000 calls to `rap.validateBox` on synthetic records. Invalid records are reported. S1 has no speed threshold.
2. Optional memory observations in bytes. Windows uses `memory()` for a snapshot of the host and process. Other platforms try fixed Linux files via `rap.readTextFile`. Injected readers always use that text path. Host totals do not establish an account quota. A finite cgroup limit may be shared. Missing host figures leave the probe unavailable with diagnostics.
3. An integer problem with relaxed optimum 0.5, integer optimum 1 and a 30-second solver limit. A separate statistics check evaluates `normcdf(0)`. These require Optimization Toolbox and Statistics and Machine Learning Toolbox respectively.
4. Off-screen PNG export and readback, then both T1 test suites. The report includes names, counts and a transcript. The source contains 43 contract tests and 50 recovery and framework tests.
5. An optional Simulink library startup check runs last. It leaves an existing library open. No model is built or simulated. Startup failure is reported as `unavailable`.


## Checkpoints and computation versions

Checkpoints and the cumulative budget belong to `out/<stage>/<computeVersion>/`. The global CSV also records all stages. Reuse requires matching stage, computation version, MATLAB version and platform (`computer`), plus a structurally valid result. A code release or framework version change alone leaves completed work reusable. Reused records retain their original `codeVersion`, `frameworkVersion` and `attemptId`. Checkpoints, active markers and `summary.json` record platform and framework version. A summary from another platform cannot advance automatic stage selection. Keep prior checkpoint folders. A fresh local run deliberately uses an empty working copy.

Each stage writes `active.mat` before each probe and removes it after committing that probe. After an interrupted call, rerun `START_HERE`. A matching completed record wins. Otherwise the next session charges at most 900 seconds in both logs. Optional probes become unavailable after an interruption. A required probe can retry once if time permits. A second interruption creates a persistent failed result and stops this version for review. A normal returned error remains retryable. Only reserved temporary files matching `rap<stage>tmp_<token>` with a known extension are cleaned up. Use a new working folder for a clean rerun.


S1 checks time between probes. It reserves two minutes of each ten-minute session and stops before the 30-minute cumulative limit. Corrupt log rows are flagged and excluded, which can understate usage. A blocked native operation can outlast a cooperative check. The Windows launcher has its own independent timeout.

Follow [the version update procedure](docs/computation_versions.md#updating-computation-versions) and [rerun rules](docs/computation_versions.md#when-a-rerun-is-required) when changing MATLAB, tests, fixtures or settings. Shared definitions live in `config.m`, S1 settings in `stageS1.m`, and stage registration in `stageRegistry.m`.

The Windows process-tree check, `tools/check_windows_job.py`, has been written but has not been run; it is separate from offline acceptance. No formal run is claimed.
