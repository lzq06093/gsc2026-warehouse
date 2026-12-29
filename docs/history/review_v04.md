# P1 T1 v04 review guide

**v04 code is complete. MATLAB has not been executed.** The scope ends at T1. All example records use synthetic recall probabilities. Local evidence is for development only. Official results will be produced separately.

## v04 changes from the preparation commit (ba26389)

| Item | Review target |
|---|---|
| H1 | `START_HERE` accepts any platform. After S1 exports its ZIP, `ERROR` and `CONTINUE` raise `rap:IncompleteS1`. For `CONTINUE`, run the entry point again in the same folder. |
| H2 | The optional Simulink library check runs last on any platform. It creates no model. Only the platform guard and platform-specific wording changed in the probe code. |
| H3 | On Windows, the default reader calls `memory()` and preserves the common fields on failure. Other hosts and all injected readers use the previous text path. Host figures and session limits remain distinct. |
| H4 | `summary.json` includes `platform` and `matlabVersion`. Results use `results_v04_<platform>_<timestamp>_JST.zip`. Checkpoint layout and CSV columns are unchanged. |
| H5 | `memoryRecordHasCommonFields` checks seven fields and a scalar logical flag. `summaryNamesPlatform` uses stand-in probes to check the returned and saved summaries and the archive name. The previous 59 tests remain intact. The two suites now contain 27 + 34 = 61 tests, all awaiting MATLAB execution. |
| H6 | The Windows launcher starts fresh with isolated temporary files and preferences. It counts source tests, records separate S1 and development results, and preserves evidence on failure. The development exception requires both a readable inventory excluding the statistics toolbox and a `normcdf` diagnostic. S1 still requires statistics. |
| H7 | The v04 manifest includes the launcher and this guide. The code ZIP uses a fixed JST timestamp and rejects carriage returns. Python checks platform restrictions, test counts, all eleven synthetic decision cases, malformed inputs and evidence handling. |
| H8 | The README describes both execution paths and their evidence limits. The AI log records the tools and models involved. Only the header comment changed in `S1Store`. |

The offline commands in the [README](../../README.md) do not invoke the launcher or run MATLAB. Review the MATLAB exit code, actual memory observations and window behavior separately after authorization. The launcher has no process timeout.

## History — v03 changes from Online v02 (7a66d04)

| Item | Review target |
|---|---|
| G1 | `rap.readTextFile` preserves line endings and empty input. It accepts EOF code -4 and keeps the error path for other read failures. Five temporary-file tests cover this behavior and the meminfo parser. Source and test MATLAB files must all be in the release list. |
| G3 | A residual `active.mat` is included in the results ZIP. `remainingMarkerIsArchived` exercises the error case with an unrecognized marker. |
| G4, G5 | The repository tracks the ignore rules and uses a repository-local commit email. Neither configuration is part of the code ZIP. |
| G6 | Code, checkpoints, archive names and ZIP timestamps refer to v03. The box schema remains v1. |
| G7 | Both sample boxes include `isHighRisk`. Six contract tests cover two valid logical values, absence and four invalid representations. Invalid timing samples produce a diagnostic without a speed or acceptance threshold. |
| G8 | Order fields are documented for T2 only. The rules for unknown logicals are mandatory. The outstanding definitions are listed in [the data contract](../data_model.md). |

G2 was withdrawn. The S1Store log writer was unchanged. The v03 source contained 27 contract tests and 32 recovery tests.

## Preserved v02 behavior

| Request | Implementation |
|---|---|
| F1 | S1Store writes a versioned active marker before each probe. On recovery a matching result wins. An unreturned optional check becomes unavailable. A required check can retry once, then stops with an error ZIP on a second interruption. The interruption charge is frozen before the two log updates. |
| F2 | readMemory reads fixed Linux files separately with fopen and fread. parseMemory takes text only. Host, process and cgroup values are distinct. The previous test array is gone. |
| F3 | S1Store, runS1, s1Budget, s1Failure, s1Summary and s1TestReport isolate the logic used by the entry point. recoveryTest uses temporary folders and stand-in probes. |
| F4 | data_model.md lists missing decisions and explains empty logical values and append-only ordering. No new business rule was adopted. |
| F5 | Both suites run via two outputs of evalc. Zero, failed, missing or incomplete results cannot pass. |
| F6 | Checkpoints load before time accounting. Bad CSV rows produce line-numbered notes. Probe diagnostics survive a later stage error. |
| F7 | v02 uses a fixed ZIP member timestamp later than v01. Existing archives are retained. |
| F8 | Python checks quotes and nested delimiters as well as blocks. The minimum original test count is 21. This checker is not a MATLAB parser. |
| F9 | Optional unavailability goes to notes.txt. Required failures go to errors.txt. Both files travel in the ZIP. |
| F10 | Startup prints the working folder and code version. |
| F11 | Cleanup targets only the application's reserved temporary filename pattern. |
| F12 | The environment record includes validation time and the invalid count over 1,000 synthetic boxes. There is no speed gate. |
| F13 | README explains the parent directory, repeated runs and the optional Simulink retry. |

## F3 test mapping

The following references are methods of `tests/recoveryTest.m`. They describe authored checks, not execution results.

| Case | Condition | Methods |
|---|---|---|
| 1 | Valid matching checkpoint | matchingPass |
| 2 | Ordinary failure retries | ordinaryFailureRetries |
| 3 | Other code version | codeMismatch |
| 4 | Other MATLAB release | releaseMismatch |
| 5 | Truncation and missing fields | truncatedFile, missingFields |
| 6 | Required unavailable result | unavailableRequired |
| 7 | Failure beats pending | failurePrecedesPending |
| 8 | Pending without failures | pendingContinues |
| 9 | Optional unavailability | optionalItemsDoNotBlock |
| 10 | 0, 479 and 480 seconds | sessionBoundary |
| 11 | 1,680 and 1,800 seconds | stageBoundary, preservesErrorsOnBudgetStop |
| 12 | Leftover markers, cap, retry, stop and log replay | completedBeforeMarkerRemoval, interruptedSimulinkCompletes, interruptedMemoryCapped, interruptedRequiredRetriesOnce, secondInterruptionStopsAndExports, replayDoesNotChargeTwice |
| 13 | Invalid row, saved records and ZIP evidence | malformedLogKeepsEvidence |
| 14 | Optional versus required exception | classifiedExceptions |

Additional checks cover suite results, targeted cleanup, memory units, missing files, cgroup v1 fallback and unlimited values. The original 21 contract tests and transition reference are unchanged.

## Limits of the evidence

Python checks source text, the independent state table, synthetic development decisions and packaging. It cannot confirm MATLAB semantics. Actual toolbox access, host read permissions, interruptions and storage behavior require separate verification. The cooperative time check cannot preempt a blocked native operation. Recovery estimates cover only the interval while a probe marker is active.

The result ZIP can contain Linux diagnostic text and stack traces. Keep it private during review. See the [MathWorks evalc reference](https://www.mathworks.com/help/matlab/ref/evalc.html), [temporary folder fixture](https://www.mathworks.com/help/matlab/ref/matlab.unittest.fixtures.temporaryfolderfixture-class.html), [Linux proc documentation](https://www.kernel.org/doc/html/latest/filesystems/proc.html) and [cgroup v2 memory interface](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html).
