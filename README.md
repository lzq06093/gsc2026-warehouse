# Recall-aware palletizing • P1 T1 • v01

**Review package. MATLAB has not been run.** Targets MATLAB Online, R2025a or later. This build contains the v1 record contracts and the S1 environment checks only. All examples use **synthetic recall probabilities**. There are no measured recall rates, packing results or Gate 1 conclusions here.

## Run after review

In MATLAB Online, place `p1_code_v01.zip` in a working folder. Start with a new `p1` folder name or a previous extraction of this exact version. Do not add the dataset for T1. Run one line from the folder containing the ZIP.

~~~matlab
unzip('p1_code_v01.zip','p1'); cd p1; START_HERE
~~~

- **COMPLETE / 完了** means the required S1 probes passed. Review the optional probe statuses as well. Download the newest `results_v01_*_JST.zip` from the current `p1` directory and stop. T1 does not start S2.
- **CONTINUE / つづきがあります** means the session time check deferred work. Run `START_HERE` again from the same extracted folder. Do not unzip a second time. After reopening Online, use `cd p1; START_HERE` from its parent.
- **ERROR / エラー** means a required check failed or the stage needs review. Return the latest results ZIP, including diagnostics. If the environment cannot write files or build a ZIP, preserve the partial output and console error. A startup, storage or syntax failure can precede error capture.

This delivery does not authorize uploading anything. The operator controls Online execution and result transfer. Do not run this package on the local Windows MATLAB installation. The Windows and macOS guard prevents accidental desktop use. It does not authenticate an Online session.

## What S1 records

1. MATLAB release and product inventory via `ver`. An installed product entry alone does not demonstrate a usable license.
2. A 1024-by-1024 double allocation measured with `whos`. The [memory function](https://www.mathworks.com/help/matlab/ref/memory.html) is unsupported in MATLAB Online. Available RAM and the account quota are explicitly unavailable. The array's byte count is not a quota estimate.
3. A one-variable integer problem whose relaxed optimum is 0.5 and integer optimum is 1, with a 30-second solver limit. A separate normal CDF check exercises Statistics and Machine Learning Toolbox.
4. Off-screen PNG export and readback, then the T1 class-based tests. The report includes test names, counts and a transcript. Empty, failed or incomplete suites cannot pass.
5. A nonblocking Simulink library startup probe in S1 only. No model is built or simulated. An existing library is left open. If startup fails, the report records `unavailable` and the diagnostic.

The required probes use MATLAB, Optimization Toolbox and Statistics and Machine Learning Toolbox. S1 includes no dataset import, random draws, tuning or evaluation. The optional Simulink probe is the only exception.

## Checkpoints and results

S1 has no orders. It uses one probe ID per file under `out/S1/v01/<probe>.mat`. A temporary file in the same directory is renamed after a completed write. Completed records are reused only for the same code and MATLAB versions. Failed records remain available for review and can be retried. A new code version uses a separate directory. Use a new working folder for a clean rerun.

Each invocation records a JST row in `out/session_log.csv` and the version-local log. The latter is exported with `summary.json`, the MAT records, diagnostics and a successful PNG. Session timings cover computation before ZIP export. The entry point checks time between probes, reserves two minutes of the ten-minute window for finishing work and export, and checks the 30-minute cumulative S1 budget from completed sessions. A blocked MATLAB operation, browser disconnect or storage failure cannot be interrupted reliably by this cooperative limit. No timer or background job is installed.

Read [the data contract](docs/data_model.md) and [the AI log](docs/genai/log.md). For later stages the original BED-BPP dataset must be obtained separately from [its distributor](https://floriankagerer.github.io/dataset/). Preserve the distributor's citation requirements. Raw data is excluded from both ZIPs.

## Offline review

From this project's root, Python 3.13 and its standard library suffice. The first command verifies the independent reference or creates it if absent. The second checks the source tables, structure and a ZIP in memory. The last writes the allowlisted release and reads it back, refusing to replace a different archive.

~~~powershell
py -3.13 -B tools/transitions.py
py -3.13 -B tools/verify_t1.py
py -3.13 -B tools/package_t1.py
~~~

These checks do not parse or run MATLAB. In particular, no successful Online session, toolbox checkout or Simulink launch is claimed. A new release must change the code version, archive name and corresponding documentation together.
