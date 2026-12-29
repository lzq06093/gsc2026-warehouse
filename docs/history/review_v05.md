# P1 T2 • v05 framework review

Baseline `7cbb38f`. This phase registers S1 only. No dataset is needed. Formal validation is pending. The v04 review remains in the repository for historical reference.

## Change map

| Item | What to inspect |
|---|---|
| K1 | The ordered registry in `config.m` holds probe functions, names, optional checks and budgets. The runner passes stage data to the checkpoint store, timing policy, error classification, output and logs. The read-only `s1Jobs` alias keeps a v04 assertion intact. |
| K2 | Stage and computation identify the working folder and time ledger. Code and computation labels are recorded separately. Tests cover a changed release label, a changed computation, an earlier marker and a changed MATLAB version. |
| K3 | `dispatchStage` selects at most one stage. Automatic mode stops at the first incomplete stage. Explicit development runs record any incomplete predecessor without changing the selected stage's verdict. Tests use stand-in stages outside the registry. |
| K4 | `solverResult` checks the integer solution, objective and exit flag. A substitute solver also exercises the real probe. Failed test results, required and optional exceptions, and a clock crossing the session reserve are tested through the relevant production paths. |
| K5 | `run_local.py` dispatches by stage. `windows_job.py` creates a hidden process below normal priority, attaches it to a private job while suspended, then resumes it. Failure to attach aborts the suspended process. Timeout terminates that job and fails development validation, preserving evidence. |
| K6 | Python exercises both additional mandatory probes, checks each test method for an assertion and runs the real launcher entry with a substitute for Windows calls. Checks cover isolation, flags, timeout with and without an existing ZIP, exit codes, checksums and the non-official label. |
| K7 | The README documents execution and recovery. The data model describes checkpoint and summary fields. The AI work log records implementation and verification scope. |

## Rename table

Each file is under `src/+rap/`. The class or function takes the new base name, including qualified references and static method calls.

| v04 | v05 |
|---|---|
| S1Store.m | StageStore.m |
| runS1.m | runStage.m |
| s1Budget.m | stageBudget.m |
| s1Summary.m | stageSummary.m |
| s1Failure.m | stageFailure.m |
| s1TestReport.m | stageTestReport.m |

`probeS1` remains the stage implementation. Its private test collector is now `runProjectTests`. The original 27 contract tests are unchanged. In the original 34 recovery tests the only edit beyond the table is the assignment to `r.computeVersion` instead of `r.codeVersion` in `codeMismatch`. Twelve additional methods test the framework. The source total is 73.

## Updating computation versions

1. List every input to a stage's calculation, including shared orchestration, relevant tests and fixtures, in `stage_versions.json`. S1 currently exercises every MATLAB source except the literal-only version labels. New executable inputs or changed dependencies require a new computation version, including comment-only changes in a tracked calculation file. Old folders stay intact.
2. Sort unique project-relative paths in ascending order with forward slashes. Hash each UTF-8 path and then its exact file bytes into one SHA-256 stream. Prefix each of the two byte strings with its own eight-byte unsigned big-endian length. Use UTF-8 with LF endings. The offline checker reports the required digest and label when a file changes.
3. Set `sha256` to the full lowercase digest. Set `computeVersion` and the corresponding `versions.<stage>` literal in `codeVersion.m` to `c` followed by the first 16 hex digits. The checker validates the full digest, dependency list and both labels. Updating just a checksum cannot authorize reuse. The metadata file may contain only the checked declarations, labels and comments.
4. A release-only change updates the release value, package version, fixed ZIP time and related documentation. Edits limited to documentation, the AI log, Python packaging or launcher behavior do not change the stage computation. Keep the same computation label in those cases. Run the two offline commands in the README, including from a clean commit archive.

## Evidence limits

The independent Python reference covers 100 box pairs and 32 pallet/context pairs. The offline tests use synthetic inputs and do not execute MATLAB. Only the separate local result bundle can establish a development run. Missing Statistics and Machine Learning Toolbox with a matching diagnostic can satisfy the local exception. S1 itself remains in error in that case. Never include local logs, preferences or raw data in the code archive.
