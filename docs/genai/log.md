# Generative AI work log

All times use JST (UTC+9). T1 work is local to t1-online-s1. T2 work is local to t2-data-s2.

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-24 01:05 | OpenAI Codex | T1 scope | Read the P1 Online instructions and implement only T1, with an optional Simulink startup probe in S1. | Adopted. Preserve the existing project, inputs and review boundary. | Compared the task sheet and project rules with the user's clarification. | 2e9da8a |
| 2026-12-24 01:07 | OpenAI Codex | S1 | Build a resumable Online entry point with versioned evidence, bilingual messages and result export. | Adopted for review. A failed Simulink check is informational. | Code review and local source checks only. MATLAB execution pending. | 2e9da8a |
| 2026-12-24 01:09 | OpenAI Codex | v1 contracts | Validate box and event records and cover every automatic box and pallet transition. | Adopted for review. Leave human release and event scheduling unspecified. | Independent Python reference and class-based MATLAB tests. MATLAB tests pending. | 2e9da8a |
| 2026-12-24 01:11 | OpenAI Codex | Online limitations | Record what can actually be observed in S1. | Replaced a Windows-only memory call with a small measured array and explicit unknown RAM quota. | MathWorks memory reference, Limitations section. Online measurement pending. | 2e9da8a |
| 2026-12-24 01:12 | OpenAI Codex | T1 handoff | Package the code for Claude review and stop before T2. | Prepared v01 with a 14-file allowlist and no dataset. | Python 3.13 offline checks passed 10/10, including switch-table comparisons and in-memory ZIP verification. All 21 MATLAB tests await Online execution. | 2e9da8a |
| 2026-12-24 01:48 | OpenAI Codex | Freeze T1 | Preserve the review baseline before F1–F13. | Adopted the exact 14-file v01 release. | Compared the ZIP with the worktree and every committed blob. | 2e9da8a |
| 2026-12-24 01:50 | OpenAI Codex | F1, F3, F6, F9–F11 | Persist probe starts and results, charge interrupted time, limit retries and retain existing evidence. | Implemented for S1 only. | Static review plus authored recovery and budget tests in recoveryTest. MATLAB execution pending. | 902806f |
| 2026-12-24 01:51 | OpenAI Codex | F2, F5, F12 | Read memory observations independently, time validation and collect both suites with explicit outputs. | Replaced the v01 array probe. No memory allocation stress test or speed gate. | Parser fixtures and result-status tests authored. Live Online files and measured times remain unknown. | 902806f |
| 2026-12-24 01:54 | OpenAI Codex | F4, F7, F8, F13 | Extend the open definitions, version the archive, check delimiter pairs and document a safe rerun. | Accepted for review without changing the v1 state machine or the original fixtures. | Python 3.13 source checks passed 12/12. A disposable copy with one missing closing parenthesis failed as expected. | 902806f |
| 2026-12-24 01:56 | OpenAI Codex | Review handoff | Keep v01, deliver v02 and stop at T1. | F1–F13 mapped in docs/review_v02.md. | 21 existing and 26 new MATLAB tests are unexecuted. No Online run or gate decision. | 902806f |
| 2026-12-24 02:27 | OpenAI Codex | Online T1 v03, draft 3 | Continue from 7a66d04, apply only G1 and G3–G8, then stop for review. | Kept the Online entry point and original S1Store. G2 was withdrawn. | Verified the branch, baseline, ignore rules and repository-local author email. | b7ea57f |
| 2026-12-24 02:28 | OpenAI Codex | G1, G3, G7 | Handle EOF and empty files, archive unresolved markers and validate a mandatory logical risk flag. | Updated both examples and the diagnostic for invalid timing records. | Added five real-file tests, one marker test and six contract tests. The original 47 test methods are unchanged. | b7ea57f |
| 2026-12-24 02:29 | OpenAI Codex | G4–G8 | Update the release list, timestamps and approved definitions without starting T2. | Recorded order fields and batch handling rules in documentation only. | Source and package checks passed 13/13. Removing the timing flag or the reader manifest entry in separate copies caused the intended failures. | b7ea57f |
| 2026-12-24 02:30 | OpenAI Codex | v03 review handoff | Retain the previous archives and provide an Online release for independent review. | T1 only. | 27 contract tests and 32 recovery tests authored. MATLAB was not executed for v03. | b7ea57f |
| 2026-12-24 03:36 | OpenAI Codex (GPT-6) | T1 v04 phase 1, draft 2 | Implement H1 through H8 from ba26389. Use the supplied Claude Opus 5.6 (claude-opus-5-6) review and plan as reference. | Kept the original S1 rules and separated Windows development evidence from official results. | Compared the scope and changes with the task sheet using Git and PowerShell. No branch merge or MATLAB execution. | c1f3141 |
| 2026-12-24 03:36 | OpenAI Codex (GPT-6) | H1 through H5 | Support both memory paths, name the platform and report incomplete S1 after ZIP export. Add two recovery tests. | Kept the checkpoint and CSV formats. | Python 3.13 source comparison found all 59 prior tests unchanged. The 27 contract and 34 recovery tests await MATLAB execution. | c1f3141 |
| 2026-12-24 03:36 | OpenAI Codex (GPT-6) | H6 through H8 | Write the fresh-run launcher and update packaging, offline checks and review guidance. | Count tests from source and keep the statistics exception confined to development checks. | Python 3.13 checked 100 box pairs and 32 pallet/context pairs. All 20 offline tests passed, including the 11 synthetic decisions. The launcher entry point was not run. No release ZIP was written. | c1f3141 |
| 2026-12-24 12:44 | OpenAI Codex (GPT-6) | T2 v05 phase 1, K1 to K4 | Follow the supplied Claude brief and v04 review. Separate stage selection, computation identity, recovery and reporting. | Register only S1. Keep the stage criteria and all unapproved definitions unchanged. | Compared the 61 prior methods with 7cbb38f after reversing six renames and the authorized codeMismatch field change. Added 12 MATLAB methods. | 3628ac0 |
| 2026-12-24 12:44 | OpenAI Codex (GPT-6) | K5 and K6 | Bound the local Windows run to a private job and cover the review gaps. | Keep launch and cleanup separate from the stage verdict. | Python 3.13 checked job priority and timeout with disposable processes. A separate witness completed normally. Launcher tests used stand-ins. Ten injected changes in a temporary copy were detected. | 3628ac0 |
| 2026-12-24 12:44 | OpenAI Codex (GPT-6) | K7 and review | Update instructions, stage dependency manifest, formats and review mapping. | Keep v04 artifacts and the earlier guide. Preserve the distinction between local and official evidence. | The transition reference and 26 offline tests passed. MATLAB run evidence belongs in the separate local results bundle. Formal validation remains pending. | 3628ac0 |
| 2026-12-24 13:25 | OpenAI Codex | TASK-456C1E, L1-L3 | Separate public definitions, S1 settings and stage registration; bind stages to computation closures and revision; check platform during recovery. | Register S1 only. Preserve public definitions and the original 73 tests; only the authorized newFolder settings-source replacement and 4 additions. | 77 MATLAB tests written, not executed in MATLAB. | 54259e1 |
| 2026-12-24 13:25 | OpenAI Codex | L4-L6 | Set KILL_ON_JOB_CLOSE before launch; update v06, release list and rerun documentation. | Reuse repository checkers and the official Python standard library; MathWorks official dependency analysis requires starting MATLAB and is not used; pywin32 and psutil add dependencies and are not used. | Process-group script written, not run; offline checks use stand-ins and structure layouts. No MATLAB, network or installation. | 54259e1 |
| 2026-12-24 13:25 | OpenAI Codex | Initial offline checks and corrections | Each of the nine Chapter 4 rows has an independent temporary-copy check with exact changed-label sets. | The first run misclassified stageRegistry.m as unregistered; reran after excluding label files. The temporary comparison script initially counted setup; corrected to count only methods (Test). | Initial transitions.py checked 100 box pairs and 32 pallet pairs; verify_t1.py passed 43 offline checks. Later static review found damaged Chinese documentation, which those checks had missed. | 54259e1 |
| 2026-12-24 13:29 | OpenAI Codex | Documentation rework | Rewrite damaged content in README, data model, v06 guide and this AI record, preserving older entries. | Use direct patches or Unicode escapes; reread raw bytes to check UTF-8, LF and content. Add question-mark-run and README heading-link checks. | Before repair, the new check actually failed and named docs/review_v06.md. Full results are in the delivery record. MATLAB not executed; check_windows_job.py written, not run; S1 and framework versions unchanged. | 54259e1 |

### Lessons from this revision

[ERR-20261224-REGISTRY] Checking stage<name>.m must exclude both fixed framework files and label files, or stageRegistry.m is incorrectly rejected. Initial-validity assertions in temporary projects and real-repository checks cover this. Status: fixed.

[ERR-20261224-ENCODING] PowerShell pipe defaults once replaced Chinese text in a Python input script with question marks. Declaring write_text(encoding="utf-8") alone cannot recover characters lost before Python receives them. Use direct Unicode patches or ASCII Unicode escapes and reread content from disk; valid UTF-8 does not prove content is complete. Added question-mark-run checks for all packaged Markdown, heading-link checks and corresponding damage injections. Status: fixed, awaiting independent review.

.learnings and the local tool inventory are outside the writable allowlist, so lessons are kept in this AI record. The host-restricted user-level .codex skill path was not accessed. Older AI entries remain unchanged; related commit: 54259e1.

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-24 15:51 | OpenAI Codex | TASK-1F2750 v07 | Add C1-C3 checker rules, order validation and English documentation using the frozen execution packet. | Register only S1. Append 16 contract tests; preserve the original 77 methods. Reuse repository tools and Python standard library, with no new dependencies. | MATLAB code and 93 tests written, not executed in MATLAB. Offline command results are recorded in the Hub delivery. | 1cb1552 |

### v07 implementation notes

The checker now rejects unsupported source locations, direct concatenation of unknown-capable logical fields and Chinese or Japanese characters in packaged Markdown. Damage injections use disposable projects or patched reads. The historical v06 guide is translated separately because it is no longer packaged. No dataset was read, no MATLAB was started and no installation or network operation was performed.

[ERR-20261224-PATCH] A combined delete-and-add patch targeting the same file was rejected before writing. Replaced it with a direct ASCII-only Python write and reread the file. No additional file was modified. Lessons remain here because .learnings is outside the task allowlist.

[ERR-20261224-INVENTORY] The first auxiliary preservation script counted setup methods as tests (28 and 52) and failed its 77-test assertion. The method-byte comparison itself succeeded. Corrected the count to use check_methods(), restricted to methods (Test), then repeated the preservation checks. The actual inventory is 27 original contract tests plus 50 original recovery tests, with 16 contract tests added.

### v08 order reading and grouping

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-24 20:59 | OpenAI Codex (GPT-6) | P1 T2 v08 | Implement compact BED-BPP columns, deterministic selection and a standalone MATLAB data suite from the supplied brief. | Keep only S1 registered. Preserve the 93 existing tests byte for byte. Include 18 standalone data tests in the dependency digest, outside the S1 count. | Windows, Python 3.13.15. The independent transition check and all 56 offline tests passed. The 93 S1 and 18 standalone MATLAB tests were not executed for v08. | 795c5ea |
| 2026-12-24 20:59 | OpenAI Codex (GPT-6) | Independent reference and mutation checks | Exercise synthetic orders only. | Use test groups of 2, 3 and 4 with the production defaults unchanged. Hash sorted IDs as ASCII joined by LF without a trailing LF. | Reference bytes matched. All 22 wrong rules changed the answer. Six forbidden generator names were rejected individually. The counts-only CLI was checked on synthetic input. No real data was read. | 795c5ea |

Implementation note: the first file creation helper expected a specific child exit code for an absent file. PowerShell returned a different nonzero status. No source file was written by that attempt. New files were added directly and the final manifest was checked against the allowlist.

### v08 execution follow-up and v09 implementation

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-25 00:14 and 00:16 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v08 local unit tests | Run the standalone data suite, then the original two suites. | Use the same v08 sources in both batches. | At 00:14 all 18 dataTest methods passed. At 00:16 all 93 contractsTest and recoveryTest methods passed. All 111 passed with no failures or incomplete tests. | 3eea7e8 |
| 2026-12-25 01:42 | OpenAI Codex (GPT-6) | P1 T2 v09 | Implement synthetic recall probabilities, single-order records, S2 and independent checks. | Use only tuning and gate1 for order materialization. Keep final IDs separate. Integrate the three suites in S1. | The collector preservation check uses the next function declaration as its boundary so an inner end cannot truncate the comparison. Report execution evidence separately. | 0a45e46 |

### v09 execution follow-up and v10 implementation (JST)

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-25 01:43:17 to 01:44:11 (S1), 01:44:23 to 01:45:29 (S2) | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v09 local runs | Check S1 and S2 in separate runs. | S1 passed the development check with 121 tests passed, 0 failed and 0 incomplete. Missing Statistics and Machine Learning Toolbox left S1 at ERROR (normcdf). S2 completed both data and recall, with reads of 25.6 s and 28.2 s. | Claude checked the result bundles without rerunning MATLAB. SHA-256 for `dist/T2_v09_S1_local_results.zip` was `41173f120b9cdc795aa2f85d8229eea88c3913dad77197348844031c5ae6d19c`. SHA-256 for `dist/T2_v09_S2_local_results.zip` was `aaa03108df2d06ff406b387a54e579a34d1c62acbbcaa1713d946b1a72832c01`. Codex measured peak MATLAB main-process working sets of about 2.23 GiB for S1 and 2.24 GiB for S2. Claude did not independently check these peaks. | d92d950 |
| 2026-12-25 02:02 | OpenAI Codex (GPT-6) | P1 T3 v10 | Generate candidate positions and assess inherited support on synthetic inputs. | Use numeric matrices, separate contact from stability and check four suites in S1. Keep S2 unchanged. | Both offline checks passed. The exact reference covers 90 support and 26 candidate cases. All 26 individual rule changes affected expected outputs. Record the final S1 execution separately. | 0bab3bb |

### v10 execution follow-up and v11 implementation (JST)

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-25 02:03:24 to 02:04:10 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v10 local S1 | Run the four suites and time a drop with 90 existing boxes. | The local development check passed. S1 remained at ERROR because Statistics and Machine Learning Toolbox was absent and normcdf failed. | 137 passed, 0 failed, 0 incomplete. The median candidates call took 6.1 ms for 30,807 positions. Claude verified the result bundle without rerunning MATLAB. SHA-256 for `dist/T2_v10_S1_local_results.zip` was `028b08f2106341ba1913edfcd961688a777e49e08a4cd29a18e5d750afdf00ba`. | 6272c8e |
| 2026-12-25 02:19 | OpenAI Codex (GPT-6) | P1 T3 v11 | Load entire orders in the supplied sequence and audit the approved section 6.5 records. | Reuse the frozen geometry for loading and use an independent audit. Leave the box ledger unchanged. | Both offline checks and 31 standalone MATLAB packing tests passed. Synthetic comparisons cover 15 orders, 35 damaged plans, five incorrect loading rules and thirteen diagnostic omissions. Record the final S1 run separately. | dff8d8f |

### v11 execution follow-up and v12 implementation (JST)

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-25 02:19:57 to 02:20:38 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v11 local S1 | Run the four suites and time whole synthetic orders. | The development check passed. Missing Statistics and Machine Learning Toolbox caused normcdf to fail and left S1 at ERROR. | 152 passed, 0 failed, 0 incomplete. Median packOrder time was 36.9 ms for 43 boxes on 2 pallets and 130.9 ms for 90 boxes on 3 pallets. Claude verified the result bundle without rerunning MATLAB. SHA-256 for `dist/T2_v11_S1_local_results.zip` was `5f8f7956e2d1ec5efa91a8df04076c9287780dc171aed2ad0319042ee5471b66`. | e24bd66 |
| 2026-12-25 02:39 | OpenAI Codex (GPT-6) | P1 T4 v12 | Evaluate ERC and rank candidate positions with synthetic recall probabilities. | Use transitive lift relations and sorted survival factors. Preserve the caller's sequence, existing records and zero-weight results. | Both offline checks and 16 standalone MATLAB ERC tests passed. Independent exact fixtures cover 50 lift scenes, 18 rankings and 23 orders. All ten incorrect rules change answers. Record final S1 evidence separately. | 3f288a7 |

### v12 execution follow-up and v13 implementation (JST)

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-25 02:40:06 to 02:41:17 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v12 local S1 | Run five suites and time packOrder on two orders with synthetic recall probabilities. | The local development check passed. The missing Statistics and Machine Learning Toolbox left normcdf unavailable and S1 at ERROR. | 168 passed, 0 failed, 0 incomplete. Claude checked the result bundle without rerunning MATLAB. SHA-256 for `dist/T2_v12_S1_local_results.zip` was `a1bc66528def4a56b42900e0eb665fe67b8ac7ca5d5b0677c4cd3c2c16e4f82d`. For [0 0], [2000 0], [0 100] respectively, medians for 43 boxes were 37.8, 49.9, 46.7 ms with 2, 2, 2 pallets. For 90 boxes they were 142.8, 176.3, 167.6 ms with 3, 2, 3 pallets. These two synthetic orders cannot establish relative method quality. | 07f652f |
| 2026-12-25 02:54 | OpenAI Codex (GPT-6) | P1 T5 v13 | Generate loading sequences, list all 33 settings and run a single setting on one order. | Preserve both equivalent pairs of settings and use the approved postponement rule. Leave tuning and exact optimization out of scope. | Both offline checks and 15 standalone MATLAB methods tests passed. The reference covers 288 loading sequences and 330 complete runs with synthetic recall probabilities. Nine incorrect ordering rules changed answers. Record the final S1 run separately. | 84b20fb |

### v13 execution follow-up and v14 implementation (JST)

Clarification of the v13 phrase "approved postponement rule": the v13 brief specified rounding half up with a minimum of one for a positive share and a nonempty high-risk group. Instruction 06 did not specify that rounding convention. The user has not separately approved it.

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-25 02:55:28 to 02:56:57 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v13 local S1 | Run six suites and time all 33 settings once on each of two orders with synthetic recall probabilities. | The local development check passed. Statistics and Machine Learning Toolbox was absent, normcdf failed and S1 remained at ERROR. | 183 passed, 0 failed, 0 incomplete. Claude verified the bundle without rerunning MATLAB. SHA-256 for `dist/T2_v13_S1_local_results.zip` was `5c904be210e912c0ad2a2e5dc58ccbb8403f99d9ae522cb35c02e28b80210214`. The 43-box median was 84.6 ms and maximum was 106.5 ms (B2-4). The 90-box median was 235.7 ms and maximum was 269.6 ms (B1-7). Times included packing, audit and ERC. Both synthetic tests were below the 3 s planning estimate. Timing on real orders remains for T6. | b51c7d8 |
| 2026-12-25 03:14 | OpenAI Codex (GPT-6) | P1 T5 v14 | Compute the one-pallet grid lower bound and compare B0 and the eight M1R settings. | Preserve the 80% contact requirement and omit inherited polygon checks from the lower bound. Compare only stable single-pallet plans. | Both offline checks and 10 standalone MATLAB tests passed. Exhaustive enumeration covered 30 fixed examples with synthetic recall probabilities. Each of seven incorrect rules changed an answer. Record the final S1 run separately. | 19d67f4 |

### v14 execution follow-up and v15 implementation (JST)

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-25 03:14:37 to 03:16:11 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v14 local S1 | Run seven suites including 30 small-grid cases with synthetic recall probabilities. | The development check passed. The statistics probe failed because Statistics and Machine Learning Toolbox was absent and normcdf was unavailable. S1 remained at ERROR. | 193 passed, 0 failed, 0 incomplete. Claude verified the bundle without rerunning MATLAB. SHA-256 for `dist/T2_v14_S1_local_results.zip` was `5f97daa5adcac970acddddc319cd1ec5cdb7bc373f74eb10b7d3a7a13952aed7`. All 30 cases finished within 30 s each, with a 2.40 s maximum and 12.71 s total solver time. | ccee2ec |
| 2026-12-25 03:35 | OpenAI Codex (GPT-6) | P1 T6 v15 | Implement tuning and paired comparisons with synthetic inputs only. | Use the seven v15 conventions and keep settings unfrozen. | Both offline checks and 14 standalone MATLAB tests passed after correcting the test reader for nested ID arrays. Reference values and tolerances stayed unchanged. All twelve incorrect rules changed answers. Record final S1 separately. | 16aa903 |

For the v14 examples, B0 or M1R matched the minimum within 1e-6 in 18 cases. Four had a positive gap. In four more, the minimum was available but all nine settings used multiple pallets. Four were infeasible on one pallet. No case timed out.

| Case | Boxes | Minimum ERC | Configuration | Method ERC | Gap |
|---|---|---|---|---|---|
| 18 | 5 | 0.592496 | B0 | 0.836400 | 0.243904 |
| 22 | 6 | 0.078709 | M1R-1 | 1.021601 | 0.942892 |
| 28 | 6 | 0.027800 | M1R-1 | 0.035800 | 0.008000 |
| 29 | 6 | 0.426779 | M1R-1 | 0.996337 | 0.569557 |

Claude separately confirmed that a minimizing placement in each of these four cases passed the complete stability audit, including the support polygon. The methods missed a better stable placement in these cases. The grid model remains a lower bound in general. These synthetic results do not establish performance on real orders.

### v15 execution follow-up and v16 implementation (JST)

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-25 03:36:22 to 03:38:02 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v15 local S1 | Run eight suites and time four comparisons on 200 synthetic orders. | The local development check passed. Statistics and Machine Learning Toolbox was absent, normcdf failed and S1 remained at ERROR. | 207 passed, 0 failed, 0 incomplete. Claude verified the bundle without rerunning MATLAB. SHA-256 for `dist/T2_v15_S1_local_results.zip` was `b8828edae6095dfee1b478a7ddca27c08d4f03ff15d584bba4558b3f4175328f`. One call to `rap.comparePlans` took 0.65 s including 10,000 resamples. | 705966b |
| 2026-12-25 04:02 | OpenAI Codex (GPT-6) | P1 T6 v16 step one | Implement timing, per-order tuning, recovery and verification of frozen settings. | Leave the rounding convention pending user approval. Use synthetic inputs for S5 and temporary freeze tests only. | Both offline commands and nine standalone MATLAB tests passed. The interrupted synthetic S5 run reused three orders and matched an uninterrupted run. Python accepted fresh synthetic S4 and S5 exports from MATLAB. Record the subsequent S1 and external timing runs separately. | 0cc1021 |

During v15 development the first trial left three tests incomplete because the test reader misinterpreted the reference format. Only the reader changed. The expected answers and tolerances stayed fixed.

Claude independently rebuilt the v15 tables without using the Codex reference program. On one formula table and 20 seeded tuning tables of 2 to 50 orders, selected settings, mean ERC, tie counts and the simple rule all matched. On one formula table and eight seeded comparison tables of 2 to 200 orders, per-order selections, over-limit flags, means and both intervals agreed within 1e-9. Recomputing all 330 packing runs on ten synthetic orders and then tuning and comparing also reproduced the results.

### v16 local execution and settings freeze (JST)

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-25 04:03:36 to 04:05:29 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v16 S1 | Run all nine suites and check the environment. | Local development check passed. Statistics and Machine Learning Toolbox was absent. The normcdf probe failed and the stage remained at ERROR. | 216 passed, 0 failed, 0 incomplete. Six of seven probes passed. Claude checked the bundle without rerunning MATLAB. SHA-256 for `dist/T2_v16_S1_local_results.zip` was `f5b6f52eae3aaf7ff0a147d31e339e675890c07290816e7ff22c5f85f418feb7`. | 7611dff |
| 2026-12-25 04:05:39 to 04:06:48 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v16 S4 | Time 33 settings on each of the first ten tuning orders after one untimed B0 warm-up per order. | COMPLETE, proceed. Mean 0.067375 s, maximum 0.130997 s, source access 36.748478 s. Estimated S5 duration 147.918 s. | 330 measured calls, zero issues, no plan outcomes exported. Claude recomputed the timing from the bundle. SHA-256 for `dist/T2_v16_S4_local_results.zip` was `f2196ec39e89efd5f8b4afa8fc10bb84d545cac52cc5d1fb4849b957ea904b64`. | 7611dff |
| 2026-12-25 09:44:59 to 09:47:46 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v16 S5 | Tune on all 50 tuning orders with synthetic recall probabilities at mean 0.03. | The user approved the existing B1 and M1R rounding rule before the run. For positive theta and k, postpone `max(1, floor(theta*k+0.5))` high-risk boxes. | COMPLETE in one session. All 50 orders and the tuning probe passed with zero reuse and zero issues in 1,650 runs. Python checked the input identities, risk summaries and tuning decisions. SHA-256 for `dist/T2_v16_S5_local_results.zip` was `349a8d6e21c1c3cd65089e47f6a64e11e36ab592c417687af96a0b160bf33a28`. | 7611dff |
| 2026-12-25 09:47:59 | OpenAI Codex and Python 3.13 | v16 step two | Freeze the verified S5 selection. | Created `config/frozen_p1.json` after successful verification. Leave S6 pending independent review. | The input checksum was unchanged. All 280 group means, the first selected groups, tie counts and simple rule were checked against the saved run table. Frozen file SHA-256 was `494d496207966693373e7ee7c3529e8649e1fbfe936e28693431cb4225c78960`. | 7611dff |

All three stages ran from the same code ZIP, SHA-256 `74c39159df25e6dfe4e73a30cb23936579ced6a5ec8540a46549f2303864b7a8`. The v16 package list remains unchanged. These runs provide local development evidence only.

### v16 step two review and v17 gate implementation (JST)

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-25 | Claude | Independent v16 S5 review | Recompute the tuning orders, placements and selection without using the project's MATLAB or Python packing code. | Accepted the frozen selection. The independent answers were saved before the Codex results were seen. | All 50 IDs, box counts, high-risk counts and position sums matched. All 1,650 pallet counts matched. Maximum absolute differences were 1.5e-14 for ERC and 7.9e-16 for the 280 group means. The choices, tie counts and simple rule matched. The frozen file agreed with the bundle and its checksum and contained no order IDs. Average placement time was 0.073 s and the maximum was 1.28 s. | e23c84e |
| 2026-12-25 10:08 | OpenAI Codex (GPT-6) | P1 T7 v17 step one | Implement S6, independent evidence checks and reproducible provisional reports. | Use synthetic orders only for S6. Keep the approved settings fixed and condition 1 separate. | All three offline commands passed, including read-only verification of the v16 S5 bundle. Six new MATLAB tests passed in isolation. Python accepted a fresh MATLAB export for 200 synthetic orders and matched its four comparisons. The post-commit S1 run is recorded separately. | c5a9200 |

During development the project checker treated a local variable named methods as the start of a MATLAB block. Renaming the variable and preserving the earlier reader diagnostic resolved the static checks. A synthetic CSV test was corrected to check the exact serialized input digits. The original assertions on historical suites, dataset boundaries and numerical tolerances remain in force.

### v17 local execution and provisional report (JST)

| Date and time | Tool | Purpose | Request summary | Decision | Verification | Related commit |
|---|---|---|---|---|---|---|
| 2026-12-25 10:09:16 to 10:11:25 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v17 S1 | Check the environment and ten test suites. | Local development check passed. Statistics and Machine Learning Toolbox was absent and normcdf failed. S1 remained at ERROR. | 222 passed, 0 failed, 0 incomplete. Six of seven probes passed. Claude checked the bundle without rerunning MATLAB. SHA-256 for `dist/T2_v17_S1_local_results.zip` was `642e2209cfc3e873e17f11f252cd69d6f963664b910deaeb85f60ad0b0651015`. | f98286b |
| 2026-12-25 10:17:30 to 10:22:43 | OpenAI Codex and local MATLAB R2025a (25.1.0.2943329) | v17 S6 | Run the 200 held-out gate orders once using 17 frozen settings and synthetic recall probabilities at mean 3%. | Preserve all four comparisons for independent review. The local result is provisional. | All 201 checks completed with zero reuse and zero violations in 3,400 runs. The launcher verified input digests and checked the comparisons against the Python reference. SHA-256 for `dist/T2_v17_S6_local_results.zip` was `336c5489b34aeb40fca5cbf5a9590b267748ddd627febf796ae33c37879e4a11`. | f98286b |
| 2026-12-25 10:23:01 | OpenAI Codex and Python 3.13 | v17 step two | Generate the anonymous CSV, JSON and Markdown summaries. | Preserve both budgets and both proposals. Only loose M1R supplies conditions 2 through 4. Condition 1 remains separate. | Verified the bundle, matched every CSV measurement to the run and rebuilt both summaries byte for byte. See [the provisional report](../../results/p1_gate.md) and [source checksums](../../results/p1_gate.json). | f98286b |

The original code archive had SHA-256 `921d6f766581f311ad654eb91a92ce3c378ed71296259c0bec304784642d6ec7`. The settings, order selection, seeds and decision rules stayed fixed. No method adjustment or second gate run followed. Independent review is pending. The formal GitHub Actions run on the same 200 orders can only check reproducibility.
