# Recall-aware palletizing • P1 T1 • v03

**v03 is ready for review. MATLAB has not been run.** Targets MATLAB Online, R2025a or later. This build contains the v1 record contracts and the S1 environment checks only. All examples use **synthetic recall probabilities**. There are no measured recall rates, packing results or Gate 1 conclusions here.

[Review changes and test mapping](docs/review_v03.md) · [Data contracts](docs/data_model.md)

## Run after review

In MATLAB Online, place `p1_code_v03.zip` in a working folder. Start with a new `p1` folder name or a previous extraction of this exact version. Before extracting again, return to the folder containing the ZIP. If currently in `p1`, run `cd ..` first. Never unzip into `p1/p1`. Do not add the dataset for T1. Run one line from the folder containing the ZIP.

~~~matlab
unzip('p1_code_v03.zip','p1'); cd p1; START_HERE
~~~

- **COMPLETE / 完了** means the required S1 probes passed. Review the optional probe statuses as well. Download the newest `results_v03_*_JST.zip` from the current `p1` directory and stop. T1 does not start S2.
- **CONTINUE / つづきがあります** means the session time check deferred work. Run `START_HERE` again from the same extracted folder. Do not unzip a second time. After reopening Online, use `cd p1; START_HERE` from its parent.
- **ERROR / エラー** means a required check failed or the stage needs review. Return the latest results ZIP, including diagnostics. If the environment cannot write files or build a ZIP, preserve the partial output and console error. A startup, storage or syntax failure can precede error capture.

This delivery does not authorize uploading anything. The operator controls Online execution and result transfer. Do not run this package on the local Windows MATLAB installation. The Windows and macOS guard prevents accidental desktop use. It does not authenticate an Online session.

## What S1 records

1. MATLAB release and product inventory via `ver`. An installed product entry alone does not demonstrate a usable license. The environment record also times 1,000 calls to `rap.validateBox` on synthetic records. This timing does not affect acceptance.
2. Read-only Linux memory observations. `/proc/meminfo` may describe the whole server. It is not an account quota. `/proc/self/status` describes this process. A finite cgroup v2 `memory.max` or legacy v1 limit is recorded as a session limit that may be shared. Raw text, numerical values in bytes and individual read diagnostics are saved in `memory.mat`. Both MemTotal and MemAvailable must be readable for this probe to pass. Otherwise it is optional and unavailable. Do not publish raw diagnostics without review.
3. A one-variable integer problem whose relaxed optimum is 0.5 and integer optimum is 1, with a 30-second solver limit. A separate normal CDF check exercises Statistics and Machine Learning Toolbox.
4. Off-screen PNG export and readback, then both T1 class-based test suites. The report includes test names, counts and a transcript. Empty, failed or incomplete suites cannot pass.
5. A nonblocking Simulink library startup probe in S1 only. No model is built or simulated. An existing library is left open. If startup fails, the report records `unavailable` and the diagnostic.

The box contract requires a scalar logical `isHighRisk`. A nonzero invalid count in the timing sample is reported without changing the S1 decision. The five file-reading tests exercise real temporary files, including an empty file and text with and without a final newline.

The required probes use MATLAB, Optimization Toolbox and Statistics and Machine Learning Toolbox. S1 includes no dataset import, random draws, tuning or evaluation. The optional Simulink probe is the only exception.

## Checkpoints and results

S1 has no orders. It uses one probe ID per file under `out/S1/v03/<probe>.mat`. A temporary file in the same directory is renamed after a completed write. Completed records are reused only for the same code and MATLAB versions. Failed records remain available for review and can be retried. A new code version uses a separate directory. To retry just the optional Simulink check, preserve the prior results ZIP, remove only `out/S1/v03/simulink.mat` while idle, then run `START_HERE`. Do not remove the marker or either time log.

Use one session per working folder. S1 writes `active.mat` before each probe and removes it after committing that probe. After an interrupted call, rerun `START_HERE`. A matching completed record wins. Otherwise the next session charges at most 900 seconds in both logs. Optional probes become unavailable after an interruption. A required probe can retry once if time permits. A second interruption creates a persistent failed result and stops this version for review. A normal returned error remains retryable. Only reserved temporary files matching `rapS1tmp_<token>` with a known extension are cleaned up. Use a new working folder for a clean rerun.

Each invocation records a JST row in `out/session_log.csv` and the version-local log. The latter is exported with `summary.json`, the MAT records, a successful PNG, separate errors and notes, and historical error reports. If an unresolved `active.mat` remains, the result ZIP also includes it. A corrupt CSV row is reported in the notes and excluded from the sum, so total usage may be understated. Session timings cover computation before ZIP export. The entry point checks time between probes, reserves two minutes of the ten-minute window for finishing work and export, and checks the 30-minute cumulative S1 budget from completed sessions. A blocked MATLAB operation, browser disconnect or storage failure cannot be interrupted reliably by this cooperative limit. No timer or background job is installed.

Read [the data contract](docs/data_model.md) and [the AI log](docs/genai/log.md). For later stages the original BED-BPP dataset must be obtained separately from [its distributor](https://floriankagerer.github.io/dataset/). Preserve the distributor's citation requirements. Raw data is excluded from both ZIPs.

## Offline review

From this project's root, Python 3.13 and its standard library suffice. The first command verifies the independent reference or creates it if absent. The second checks both box samples, the source tables, the coverage of MATLAB source files in the release list and a ZIP in memory. The last writes the allowlisted release and reads it back, refusing to replace a different archive.

~~~powershell
py -3.13 -B tools/transitions.py
py -3.13 -B tools/verify_t1.py
py -3.13 -B tools/package_t1.py
~~~

These checks do not parse or run MATLAB. In particular, no successful Online session, toolbox checkout or Simulink launch is claimed. ZIP member timestamps are fixed per release for deterministic builds. A new release must change the code version, archive name and corresponding documentation together.
