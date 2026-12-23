# Recall-aware palletizing • P1 T1 • v04

**v04 code is complete. MATLAB has not been executed.** This build targets MATLAB R2025a or later. It contains the v1 record contracts and the S1 environment checks. All examples use synthetic recall probabilities. There are no measured recall rates, packing results or Gate 1 conclusions. Local runs provide development evidence only. Official results will be produced later in a separate environment.

[Review guide](docs/review_v04.md) · [Data contracts](docs/data_model.md) · [AI work log](docs/genai/log.md)

## Offline review

Run these two commands from the project root with Python 3.13 and its standard library.

~~~powershell
python -B tools/transitions.py
python -B tools/verify_t1.py
~~~

The first command compares the independent transition reference or creates it if absent. The second checks source text, test counts, the release manifest and a deterministic code archive in memory. It uses synthetic inputs for the development decision and evidence handling. Neither command launches MATLAB. Keep source files in UTF-8 with LF endings. Packaging rejects any carriage return and identifies the affected file.

## Run after review

T1 needs no dataset. Use one session per working folder. Choose the Windows launcher for a fresh development check or the MATLAB entry point for direct execution and recovery.

### Windows development check

From the project root, run the first command if MATLAB is on the search path. Otherwise use the second command with the executable path filled in.

~~~powershell
python -B tools/run_local.py
python -B tools/run_local.py --exe "<path to matlab.exe>"
~~~

Each invocation verifies a code ZIP in memory, extracts a fresh copy under `out/local/<JST run ID>/p1` and requests a hidden batch process with separate temporary and preference folders. The launcher always starts from scratch. It has no process timeout. A blocked operation can keep it waiting. Console output uses UTF-8 with replacement for encoding errors.

The run record reports two independent outcomes.

- **`s1_complete`** records whether the v04 S1 summary says `COMPLETE`. S1 requires the statistics check. Missing Statistics and Machine Learning Toolbox leaves S1 at `ERROR` and this flag false.
- **`local_dev_check`** requires all seven v04 S1 results with zero reuse. The environment, integer solver, image and test checks must pass. The test total and pass count must match the number of source test methods, with zero failures and zero incomplete tests. All 1,000 timing boxes must be valid. Statistics must pass unless the probe failed, a readable product inventory excludes Statistics and Machine Learning Toolbox and the diagnostic contains `normcdf`. The record lists the missing toolbox. Memory and Simulink may be unavailable.

The launcher records the MATLAB exit code separately. It exits with 0 for a successful development check and 1 for a failed check or failure to save evidence. Invalid arguments, a missing executable or a non-Windows host give exit code 2 before a run begins, with no bundle.

After a run, including a failed check, keep `dist/T1_v04_local_results.zip`. Later bundles get suffixes such as `_2` to preserve older files. Each contains the S1 ZIP or a missing-result notice, the batch log, the JSON record and `SHA256SUMS.txt`. The record includes the platform, MATLAB version, code ZIP SHA-256, optional probe statuses, failure reasons, `"evidence": "local development check"` and `"official": false`. Inspect logs and diagnostics for private paths before sharing. Keep run outputs out of Git.

### Direct execution in MATLAB R2025a or later on any platform

Run `START_HERE` from the project root. If starting from a reviewed code ZIP, use a new folder named `p1` and run the following from the folder containing the ZIP.

~~~matlab
unzip('p1_code_v04.zip','p1')
cd p1
START_HERE
~~~

The result file is `results_v04_<platform>_<timestamp>_JST.zip` in the project root. Its `summary.json` includes the platform reported by `computer` and the MATLAB version in `matlabVersion`. For any status other than `COMPLETE`, the entry point raises `rap:IncompleteS1` after writing the ZIP, so batch execution returns a nonzero code.

| S1 status | What to do |
|---|---|
| `COMPLETE` | Review optional probe statuses and retain the ZIP. T1 stops here. |
| `CONTINUE` | Work remains after the time check. Run `START_HERE` again in the same extracted folder without unzipping again. |
| `ERROR` | Preserve the ZIP and diagnostics for review. If startup or export failed before a ZIP was written, retain the console error and partial output. |

## What S1 records

1. MATLAB release and product inventory via `ver`. A product entry alone cannot demonstrate a usable license. The environment check times 1,000 calls to `rap.validateBox` on synthetic records. Invalid records are reported. S1 has no speed threshold.
2. Optional memory observations in bytes. Windows uses `memory()` for a snapshot of the host and process. Other platforms try fixed Linux files via `rap.readTextFile`. Injected readers always use that text path. Host totals do not establish an account quota. A finite cgroup limit may be shared. Missing host figures leave the probe unavailable with diagnostics.
3. An integer problem with relaxed optimum 0.5, integer optimum 1 and a 30-second solver limit. A separate statistics check evaluates `normcdf(0)`. These require Optimization Toolbox and Statistics and Machine Learning Toolbox respectively.
4. Off-screen PNG export and readback, then both T1 test suites. The report includes names, counts and a transcript. The source contains 27 contract tests and 34 recovery tests. All 61 await MATLAB execution.
5. An optional Simulink library startup check runs last. It leaves an existing library open. No model is built or simulated. Startup failure is reported as `unavailable`.

## Checkpoints and results

Direct execution uses one probe ID per file under `out/S1/v04/<probe>.mat`. A temporary file in the same directory is renamed after a completed write. Completed records are reused only for the same code and MATLAB versions. Failed records remain available for review and can be retried. A new code version uses a separate directory. To retry just the optional Simulink check, preserve the prior results ZIP, remove only `out/S1/v04/simulink.mat` while idle, then run `START_HERE`. Do not remove the marker or either time log.

S1 writes `active.mat` before each probe and removes it after committing that probe. After an interrupted call, rerun `START_HERE`. A matching completed record wins. Otherwise the next session charges at most 900 seconds in both logs. Optional probes become unavailable after an interruption. A required probe can retry once if time permits. A second interruption creates a persistent failed result and stops this version for review. A normal returned error remains retryable. Only reserved temporary files matching `rapS1tmp_<token>` with a known extension are cleaned up. Use a new working folder for a clean rerun.

Each invocation records a JST row in `out/session_log.csv` and the version-local log. The latter is exported with `summary.json`, the MAT records, a successful PNG, separate errors and notes, and historical error reports. If an unresolved `active.mat` remains, the result ZIP also includes it. A corrupt CSV row is reported in the notes and excluded from the sum, so total usage may be understated. Session timings cover computation before ZIP export. The entry point checks time between probes, reserves two minutes of the ten-minute window for finishing work and export, and checks the 30-minute cumulative S1 budget from completed sessions. A blocked MATLAB operation, browser disconnect or storage failure cannot be interrupted reliably by this cooperative limit. No timer or background job is installed.

See [the data contract](docs/data_model.md) for later stages. Obtain the original BED-BPP dataset separately from [its distributor](https://floriankagerer.github.io/dataset/) and preserve the citation requirements. T1 excludes raw data from the code and results archives.
