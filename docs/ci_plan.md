# Manual verification plan

The six [manual workflows](../.github/workflows/) must match the [reviewed templates](../ci/) byte for byte. The repository was made public on 2027-01-01 JST. Windows development uses MATLAB R2025a and Python 3.13. The supplied GitHub records include data jobs for Gates 1 and 2 without individual cache hit counts. Input and action references come from the supplied 2026-12-31 JST review. There is no final-evaluation entry. The [MIT License](../LICENSE) covers project code and documentation. Rights to redistribute third-party material require separate review.

## GitHub verification on 2027-01-01

These results come from the GitHub run records for public commit `33e4ab0ea9531ee5fbf788a95a5a83e50b1f982f`, as supplied for review.

| Run | Environment | Outcome |
|---|---|---|
| `53086903999` | GLNXA64, MATLAB R2026b Update 4 | S1 passed all 7 probes and all 757 tests. Time before export was 911.2 s. |
| `53086900654` | Linux, Python 3.13 | Failed. Six of 526 tests failed on last-digit differences. The 55 standalone reference commands were skipped. |

The S1 evidence ZIP contained 70,144 bytes. Its SHA-256 was `0b41491a7c5394a6a82d34a4f2a6454b7a15d96a09c8a95293304fe489626276`. The separate Ubuntu 24.04 / Python 3.12 replay by the reviewer was a local diagnostic. It reproduced those six failures and identified five failing standalone references.

The reviewer supplied these later GitHub results for public commit `fa14ad01bac0e0e39dfc10e425adb8fac850966a` on 2027-01-01 JST. The reported contents match local v68 commit `c3ae7db`.

| Workflow and run | Outcome | Evidence and SHA-256 |
|---|---|---|
| Python `53125262049` | Passed all 57 commands and 535 tests. | `python.zip` `5e19610addb3916db53d347da5f213aa9556df03cd6a8e1c4a6c37b7b9dfbc1b` |
| MATLAB `53125265053` | Passed all 7 probes and 757 tests on R2026b Update 4. Time through export was 1,280.3 s. | `s1.zip` `83d0f0823295e622ac81b9091e71a841199e6271ffc3030a472764634cb495c4` |
| Gate 1 `53127790432` | Passed with 200 orders, 17 settings, 0 violations and bootstrap upper bound -0.0232589634. Maximum differences from the local S2, S4, S5 and S6 results were all 0. | `s6.zip` `5372f14678fb0fa37038f3ab30935a778578853b8a896b826139d0a84b43d4b9` |
| Gate 2 `53130139903` | **Failed**. S7 passed all 27 checkpoints. Automatic completions were 7 lower, 7 middle and 6 upper. Maximum difference from local S7 was 0. S8 completed 25 MATLAB checkpoints but Python could not verify its evidence. UR20 did not run. | `s7.zip` `6b7e51eb11639f7ee9296f48bfa46fc7afd3f37b33279074cfd64b285162779e` |

The reviewer reproduced the S8 failure in a clean Ubuntu checkout. The verifier expected local v29 archives under `dist`. Only S8 failed in the 90-job offline rehearsal using archived outputs in place of MATLAB. This was a diagnostic exercise, separate from formal verification.

### Public v69 update on 2027-01-01 JST

The reviewer reported public commit `2a7cbc4` with the same contents as local `942e02a`. In Gate 2 run `53150670316`, the independent **UR20 job failed**. All three numerical comparisons over 1,000 poses passed before export. The reported maximum position difference was 4.025e-7 mm (limit 1e-6 mm) and the largest rotation element difference was about 6e-10 (limit 1e-9). MATLAB rejected printing a visible control on the headless host. The mandatory PNG was not saved.

#### Run status through 2027-01-02 00:34 JST

The following results come from the review records and the supplied evidence. The earlier runs above remain separate.

| Public commit and run | Outcome | Evidence and SHA-256 |
|---|---|---|
| `2a7cbc4` Python `53150613827` | Passed 57 commands, including 546 tests. | `python.zip` `6ae73f77e9b14aed58eaca0e0f17fab384cbb7a0cb27ab840263dfdc2ffac9ad` |
| `2a7cbc4` MATLAB `53150627539` | Passed all 7 probes and 757 tests on R2026b Update 4. | `s1.zip` `473d641ae54ef50d55578aee70d464361770f3fce1a1189c9518cbc8b93de952` |
| `2a7cbc4` Gate 1 `53150640897` | The reviewer confirmed a pass at 2027-01-01 23:57 JST. 200 orders, 17 settings, 0 violations, bootstrap upper bound -0.0232589634. Maximum differences for S2, S4, S5 and S6 were all 0. | `s6.zip` `20294018d4e881456c3de8cacb2563d5065f77da717a518613eba26af65ae8fe` |
| `2a7cbc4` Gate 2 `53150670316` | **Failed** at UR20 export. S7 passed (7 lower, 7 middle, 6 upper, maximum difference 0). S8 passed all 25 checkpoints. | `s7.zip` `85902ab872bac4fb7b0cb566bd60355a189844522b933809ac121c06eea6cc1b` and `s8.zip` `1d035d50680c6639deb8de75e9063bf434d68367e1eeccc1dd27e481705d0fbc` |
| `fa14ad0` Gates 3 and 4 trial `53136201986` | **Failed**. S9 passed 21 checkpoints. S10 finished the 15 parts and MATLAB join for the first series. Python rejected a cross-platform digest. | The second series did not run. |
| `fa14ad0` experiments trial `53136205814` | **Failed**. S11 through S16 passed. Excluding host timings, maximum differences were 0 for S11, S12 and S14 through S16, and 1.1e-13 for S13. S17 failed to print the s01 model diagram. | S18, `s12-current`, `s13-current` and `s18-current` did not run. |

On `2a7cbc4`, Gates 3 and 4 (`53150700649`) and experiments (`53150730638`) were still in progress in that report. That snapshot preceded the following update. The 500 reserved orders remain locked.

### Public v70 results on 2027-01-02 JST

The reviewer accepted local `c122d40` and reported the following GitHub results for public `aca0c05`. Both earlier outcomes remain in the record. The S19 work in v71 is local only. No hosted v71 job was run here.

| Public commit and run | Outcome |
|---|---|
| `2a7cbc4` Gates 3 and 4 `53150700649` | **Failed**. S9 and the first S10 series completed verification. The second series stopped at the Windows digest comparison. |
| `2a7cbc4` experiments `53150730638` | **Failed**. S11 through S16 passed. S17 failed at diagram export. The remaining jobs did not run. |
| `aca0c05` MATLAB `53188057243` | Passed seven probes and 757 tests on R2026b Update 4. The independent display job saved a 679 x 383 diagram. |
| `aca0c05` Python `53188064867` | Passed 57 commands and 563 tests. |
| Gate 1 `53150640897` | Passed on `2a7cbc4`. The reviewer retained that run because the workflow and calculation were unchanged. |
| `aca0c05` Gate 2 `53188072904` | Passed. S7 and S8 differed from Windows by zero outside host timings. The UR20 check exported the required image. Largest position difference 4.025e-7 mm and rotation element difference 6.2e-10. |
| `aca0c05` Gates 3 and 4 `53188080700` | Verification passed. S9 qualified. S10 reproduced the first-series **b06 failure** and the separate qualifying repeat. Maximum difference from Windows 2.3e-13. |
| `aca0c05` experiments `53188416324` | S11 through S16, S18 and all three current jobs passed. **S17 in progress** at the supplied update. |

The two S10 series are different historical assessments. A successful verification of the first decision retains the failed condition. It does not turn b06 into a success.

## Python checks and failure evidence

After checkout and Python setup, 57 checks run in order. They cover transitions, the test suite and 55 independent references. Each has a stable ID and runs if the job has not been cancelled. No check uses `continue-on-error`. A failure leaves the job failed even when later checks succeed. This policy is confined to Python. Dependent calculations still require their predecessors to succeed. UR20 has no data dependency.

Local S19 adds a standalone reference outside the 55 hosted entries. The six YAML pairs are byte-identical to v70. The existing suite exercises small synthetic cases without any pilot input. No hosted job can select S19.

The reporting step receives the actual outcome of each check and the job status through environment variables. A successful job and 57 explicit successes are required for `python.zip` with the command list and receipt. Any failure, skipped step, missing or invalid outcome blocks that package. The reporter lists the affected commands in `unverified.zip` under `failure.json`, sets `passed` to false and exits unsuccessfully. A failure outside the checks also blocks success. The upload selects one file according to the job status. Cancellation can interrupt reporting.

### Synthetic fixture comparison

The [comparison helper](../tools/fixture_check.py) applies to the six files below and to individual S7 control projections from the last file. The differences in the table are the reviewer's approximate maxima on Ubuntu, in the fields' original units. The public Python run stopped before the standalone reference commands. The local Ubuntu replay also stopped at control L in the historical recall report.

| Fixture | Test | Ubuntu maximum absolute difference |
|---|---|---:|
| audit_expected.json | test_audit_values | 4.6e-13 |
| cell_expected.json | test_synthetic_timing | 8.9e-13 |
| rebuild_free.json | test_complete_references | 1.5e-14 |
| repair_pilots.json | test_risk_stream | 1.8e-15 |
| run_expected.json | test_run_reproduction | 2.9e-14 |
| new_pallet_expected.json | test_synthetic_projection | 4.6e-13 |

The same rule applies on every host. A pair of finite JSON floats may differ by at most `1e-9` in the original unit, with zero relative allowance. Keys, their order, sequence lengths and positions, all types, integers, strings, Booleans and nulls must agree exactly. Duplicate keys, NaN and infinities fail, even with matching bytes. The test log reports the float count, maximum absolute difference and byte equality separately for each fixture. The single-control replay keeps its original transcript. All other fixture and historical checks keep their previous rules. Stage ZIP comparisons have their own rules [below](#cross-machine-comparison).

Three hand checks exercise these boundaries.

1. A one-box record with height `1.0` mm and its next larger binary64 value differ by about 2.22e-16 mm. This passes. Changing the height to `1.000001` mm fails.
2. Comparing `0.0` s with `1e-9` s passes at the limit. The next larger binary64 value fails.
3. A count of `3` must remain an integer. A value of `3.0`, a fourth box or reversing the two move records fails even when every distance is unchanged.

## Offline first

At a clean local Git checkout with Python 3.13, run the following from the project root.

```text
python -B tools/ci_workflows.py --compare
python -B tools/rehearse_ci.py --run --python-only
python -B tools/scan_release.py --compare
```

Use the installed Windows MATLAB for the full rehearsal. Substitute the absolute path to its executable. When the five original evidence ZIPs are in dist, include the last option below. Without them, omit that option. For a read-back of a full rehearsal including both S10 assessments, use the second line.

```text
python -B tools/rehearse_ci.py --run --exe "<installed-matlab>" --evidence dist
python -B tools/rehearse_ci.py --compare
```

The harness parses the checked-in YAML subset. It rejects aliases, duplicate keys, new commands, unknown actions, changed triggers, scope or timeout drift. It runs a fixed argument list without a shell in a fresh local Git clone with no hard links, remote contact or submodule fetch. A complete local history containing the frozen trees is needed for their audit. The initial tree must lack private folders, data, out, dist and AGENTS.md. The active workflow directory must contain exactly the six reviewed files, with identical names and bytes in the source and the clone. The code ZIP includes only the templates. The local harness attempts every Python check in order and derives the report from the actual exit codes. A failed check blocks the success receipt and any MATLAB run in that rehearsal. The child checkout writes only to its own ignored output directory. On success the parent collects just python.json, probe.png and smoke.json into its private run directory and compares the copies during read-back. The smoke command maps to the installed Windows launcher using its existing hidden process and a fresh code ZIP. The rehearsal sets no second timer around that launcher. Its own limit remains 3600 seconds. Python verification has its original 900-second timeout.

The clone, receipts, command transcripts and smoke image stay in a new JST folder under `out/ci-r`. If local evidence was requested, download means an exclusive local copy of the archived ZIP after the Python checks and S1. These copies stay outside the clone. Validate the pinned size and SHA-256, manifest, inner summary and ordered jobs. Recompute the original decision from saved records, check it against the released tables and write a separate local report. The S6 replay checks 3400 costs and four paired comparisons. S7 checks the automatic counts and audit totals. S9 and both S10 records go through independent event replay. No original data file is needed in this clean checkout. These checks cannot establish a Linux outcome.

## Workflow map

| File | Work and evidence |
|---|---|
| [Python](../ci/python-checks.yml) | Transition tables, verify_t1 and every reference module as a standalone command. Python 3.13 and its standard library. See the [failure policy](#python-checks-and-failure-evidence). |
| [Smoke](../ci/matlab-smoke.yml) | MATLAB R2026b, Optimization, Statistics and Simulink. `ci_smoke` runs the full S1 roster once. Keep probe.png in the original result. Require a complete stage, working Simulink and successful checks. The known local exception to normcdf is excluded from hosted success. The independent display job is also mandatory. |
| [Gate 1](../ci/gate1.yml) | Separate S2, S4, S5 and S6 jobs. Reverify the frozen selection. On the hosted runner Python independently packs all 200 gate orders under each of 17 configurations. Check the paired outcomes and archived anonymous costs. No retuning on any gate sample. |
| [Gate 2](../ci/gate2.yml) | S7, Simulink S8 and a separate Robotics System Toolbox job for the UR20. All three pose paths must pass at 1000 angles with the existing tolerances of 1e-6 mm and 1e-9 per rotation element. A skipped toolbox comparison fails this job. |
| [Gates 3 and 4](../ci/gate3-4.yml) | Reproduce v35 and both v45 snapshots in their original order. Compare all 20 and 50 + 50 histories. Retain the unfavorable B06 and the separate repeat on observed ranks. |
| [Experiments](../ci/experiments.yml) | S11 through S16 accept only the authenticated 50 tuning observations. S18 uses synthetic panels. Additional groups repeat current E2, E4 and E6. S17 runs last with four synthetic and three regenerated inputs. There is no input to enable an evaluation sample. |

The [generator](../tools/ci_workflows.py) and [offline harness](../tools/rehearse_ci.py) check full 40-character action commits. The adjacent comments identify checkout v7.0.1, setup-python v7.1.0, upload-artifact v7.0.2, download-artifact v8.0.2, cache v6.1.0, setup-matlab v3.2.1 and run-command v3.4.1. A download digest mismatch retains its default error. Templates require public manual dispatch, read-only contents, no retained checkout credentials and no user secrets. Planning assumes six hours per job, twenty concurrent jobs, 256 entries per matrix, a four-core 16 GB host, 14 GB working storage and 500 MB shared artifact capacity. Check actual eligibility and capacity before dispatching data jobs.

## Gate 2 evidence and failure handling

S7 must succeed before S8. The independent UR20 job can start even if the source cache or S7 fails. A failure of S7, S8 or UR20 fails the workflow.

1. Download the named `s7` artifact from this run using the same pinned action as the partition joins. Before MATLAB setup, require exactly `out/ci/incoming/s7.zip`. Verify the file list, checksums, inner ZIP digest, verified receipt, stage, versions, platform, 27 checkpoints, commit, run, gate decision and detailed route digest. The expected digest is `cb0e957f91934f5c1377c68f7cee8fbcc0da99be2d86a47ae738a4ee93320797`. It excludes only the two runtime fields.
2. Record the entire archive SHA-256 in the prepared request. After MATLAB, repeat the validation and require this same SHA-256. Reconstruct 20 routes from the verified S7 details alongside five independent controls. Keep the session checks, authenticated input and gate partition size checks. A missing artifact always fails, even with local archives present. Local `cell_report.py` still uses the reviewed v29 files.
3. Across stages the reporter prints sanitized reasons and writes them to `failure.json` inside `unverified.zip`. An unexpected system error includes the program basename, line and function, with no directory or exception arguments. For example, a missing file can be traced to a verifier call without disclosing the file path. A bare eight-digit key in row 3 is hidden while row 3 and a residual of 0.123456789 remain legible. The archive includes the unchanged MATLAB export as `result.zip` with its SHA-256 when readable, structurally valid and within the 64 MiB attachment limit and 128 MiB unpacked limit. A missing, corrupt or oversized export leaves only the failure record and checksums. The evidence readers reject diagnostic packages. No retry can turn a failure into a verified report in that workspace.

For a local regression run `python -B tools/replay_cell_ci.py --compare`. The parent checks both v29 archives against their published hashes and relabels the platform and release in memory. A fresh release copy starts without dist, out, data or results. It receives only a newly wrapped S7 and an S8 export. It checks the S7 handoff, S8 session and reconstructed trajectories. It does not fetch input, run MATLAB, validate the raw input again or retain simulated CI evidence. With no archives or on GitHub, the command runs synthetic checks and identifies that mode explicitly.

## UR20 export and graphics audit

Only the UR20 check calls Robotics System Toolbox `show`. For the same hidden figure and pose on Windows MATLAB R2025a (25.1.0.2943329) with Robotics System Toolbox 25.1, the visible-object search used by `validateFindControls` found **one** `matlab.ui.control.UIControl` immediately after `show` and again before printing. It was an empty text control with pixel position [1, 1, 1, 1]. There were zero Table and zero JavaWrapper objects. Hiding the figure leaves this child visible to the print check.

The local comparison printed the same figure once with the former call and once with `-noui`. Both PNG files were 1600 x 1200 RGB, 128867 bytes, SHA-256 `ce2bafe05ce0336fc82974307738c791a5fe07b6003f9cf12447187106b2c57d`. Zero of 1920000 pixels changed. The model, coordinate axes, title, labels and caption were identical. The actual check still calls `print` unconditionally and checks the output dimensions. An export error fails the job. This local comparison does not reproduce a headless Linux runner.

| Hosted path | Output and control risk |
|---|---|
| UR20, `tools/check_arm_model.m` | The toolbox adds a visible control. Use `print -dpng -r100 -noui` and require the original size. |
| S1, `probeS1.m` | `exportgraphics` on ordinary plot axes. No UI controls are constructed. |
| S1, `armTest.m` via `drawCell.m` | PNG of geometry drawn on axes. No toolbox `show` or control constructors. |
| S1, `sceneTest.m` and `islandSceneTest.m` | `print -RGBImage` then `imwrite` on warehouse figures. The local `show` in `drawWarehouse.m` changes object visibility. It creates no controls. |
| S1, `recoveryTest.m` and `ciSmokeTest.m` | Direct `imwrite` of synthetic pixel arrays. No figure. |
| Frozen S17, `probeS17.m` and `simWarehouse.m` | The first checkpoint's first variant prints the Simulink block diagram via `print -s`. The trial failed without a display. Use Xvfb and keep the frozen code. |
| Smoke `display`, `ci_display.m` | Simulink model diagram without UI controls. Use the same Xvfb startup and diagram export as S17. |

The S1 simulation smoke calls `simWarehouse` without an image path. Example, film, figure-production and interactive inspection tools are outside these six workflows. The review included frozen stage sources. No other hosted export was found that invokes a control-producing viewer.

### Simulink display check

Run the manual MATLAB smoke workflow before starting the much longer experiments. Both jobs must succeed. The independent `display` job has a 30-minute limit, sets up only MATLAB R2026b and Simulink, and uses [ci_display](../tools/ci_display.m). It creates three blocks, connects them, runs the same `print -s` command at 115 dpi as frozen S17, reads back the PNG and closes the temporary model. Require 160 to 8192 pixels wide, 80 to 8192 high, and more than one pixel color. The job logs the dimensions. It has no separate upload or access to the data. A failed display check fails the workflow even if S1 passes.

Only `display` and `s17` start the runner's existing Xvfb before MATLAB setup. Use screen :99 at 1920 x 1080 with 24-bit color and TCP disabled. Reject a pre-existing socket, check that the process stays alive and wait up to 100 polls of 0.1 s for its Unix socket. Only then publish `DISPLAY=:99` through `GITHUB_ENV`. Failure stops the job. The other jobs, including the UR20 viewer, need no virtual screen.

On Windows R2025a with Simulink 25.1 the standalone check produced a nonblank 679 x 385 PNG. The three blocks and two connections were visible. The offline rehearsal checks the workflow definitions and runs S1 separately. The reviewer later reported the hosted v70 display pass above. Xvfb was **not run** on Windows. The probe tests the print path separately from the full simulation.

The supplied S17 trial log shows a `-nodisplay` failure in `rap.simWarehouse` line 20 on s01. The other six cases produced 12 rows. Sample counts, minimum clearance, counts below 100 mm and errors matched v48 at the printed precision. All three regenerated input digests agreed. These rows do not establish an S17 pass. Preserve all seven cases and both variants, including the image requirement on s01.

S17 now follows `s18-current`. Both S18 versions generate synthetic panels. Current S12 and S13 use tuning inputs and S13 joins its own parts. Their preparation and verification paths in `ci_inputs.py:303-327`, `ci_stage.m` and `ci_reports.py:302-365` consume no S17 output. S17 still regenerates its own three sealed inputs. A diagram failure can no longer prevent these four experiments from running.

## Input contract

Use the [direct BED-BPP file](https://floriankagerer.github.io/assets/bed-bpp/bed-bpp_v1.json) recorded in [benchmarks](../ci/benchmarks.json). The supplied metadata reports HTTP 200 without redirection and the expected length. The workflow accepts only this HTTPS address and a direct 200 response. Require exactly 78279099 bytes and SHA-256 `6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc` before use. See [dataset attribution and rights](third_party.md).

Four data workflows start with a serialized source job to fill a cold cache before fan-out. They share the repository key `bed-bpp-v1-<full SHA-256>` and one path `out/ci/cache/bed-bpp_v1.json`. Only path and key are supplied. Every dependent worker and join restores the entry and rechecks the exact length and digest. A miss fetches the same file and verifies it before writing. A malformed hit fails. A single initial download suffices while the entry is visible in the same cache scope. Branch visibility, eviction or independent misses can require another download. Avoid concurrent dispatches during the initial fill. The source stays out of Git, ZIPs and artifacts. Only `out/ci/artifacts/*.zip` can be uploaded. Failure receipts carry no inputs.

[Selection metadata](../ci/selection.json) contains byte ranges, ranks and hashes. It contains no carton values or order IDs. Its own pinned digest protects the windows. For experiments, authenticate the full file as bytes and decode only the approved windows. Check each ordered key set before projecting values. Only the exact v46 numeric projection of the tuning 50 reaches pilot MATLAB. No job parameter or local approval can enable final orders.

For E7, reconstruct f02, f05 and f17 in a separate v35 solver tree. Only gate ranks 4-8, 13-17 and 49-53 have cartons. There is no verdict probe. MATLAB calls the original three probes with independent Python controls. A separate Python step projects ordered events, trips, locations, states and report fields. Compare the independent fields, locate the first differing field and byte, then enforce the original size and SHA-256. Admit all three files together or fail the job. S17 starts in a separate MATLAB invocation using the v48 tree. Transient logs stay outside the upload path. No URL or online copy of a projected log is required. The optional local `ci_inputs.py --project-history` command reads a sealed archive only for private review.

| Projection | Bytes | Original SHA-256 |
|---|---:|---|
| g02 | 149773 | `0ae7f2e94cb9daae6a34385fb731163e60511d13efa4d821fdc5fb5db7f84e90` |
| g05 | 179766 | `c0cba9cbb2e249db33990d120220ac4d4a58adbf6fa79d107c73eddb07378198` |
| g17 | 138638 | `d0e6e76037f5dd0e3fc8401ab7c1a75cd12554f76dfd641397822bf5d24ed3bc` |

## Solver coverage

The ten historical entries are S9, both S10 runs, S12 and S13 at v46, S14 to S16 at v47, S17 at v48 and S18 at v49. Full checkout history is required for these jobs. Validate each object with `git cat-file -t` and require type tree before reading any files. The two v46 entries use tree `b6ef5339f2bf145da6d505b9ba0b6aa8200d319a`. Verify manifests, paths, member counts, frozen settings, framework and calculation digests. No historical Python is executed. A missing tree, substituted commit or changed byte fails the check. Keep the original gate outcomes including failed B06.

- Current S12 `cca03a5b96d1e6004` checks all four [pilot tables](../results/) named p5_e2_all_*_pilot.csv. Compare frontier, fills, selected configuration, cap and counters for all nine methods including M1RB and M1RB2. Keep the timing order and exclude measured host durations.
- Current S13 `cb5a8cc67c33ed8bf` uses the existing rebuildFree probe and runs the mutually exclusive rebuildAmple option separately for each assigned rank. Check the common layout, survey, requests and policies, replay the moves and diagnose the stops. Carry only compact verified ample metrics, identifiers and reasons into the join. Check every column in [the flexible pilot](../results/p5_e4_free_pilot.csv), including unavailable requests. The join checks all rows again without rerunning the solver.
- Discrete decisions, counts, stop stages and reasons must match exactly. Use the [platform tolerance function](../tools/compare_platforms.py) for continuous fields. ERC, fill and survey error use 1e-9. Physical recovery seconds and minimum margin in mm use 1e-7. Host durations must be finite and nonnegative but can differ.

The manifests include shared handlers even when a fixed experiment cannot enter them. Comparison against the original trees identified 13 changed dependencies for S14-S16, ten for S17 and 15 for S18. Changes address cancellation of Place during an open recall, cart handling and pre-collection scans. S18 also includes the flow condition and scene renderer. The assessment below applies only to the fixed experiments.

| Stage | Frozen to current | Effect on measured results and scheduling |
|---|---|---|
| S14 E3 | c364e07da016cc8c3 to c22dbd16a3608a333 | None expected. All 360 recipes vary supply and capacity with no cart, outage or recall. The three policies only change supply. Keep v47. |
| S15 E5 | cde753922587372a2 to c35ea6086b1b4ce0d | None expected. The 280 recipes vary one stress at a time. R or K outages and closures never coexist with the factor-7 recall burst. No cart or rejection exists. Keep v47. |
| S16 E8 | cba0358d132f2b6dc to cee46ad332d26453a | None expected. Ten groups use a baseline and targeted recalls without outages or a cart. The cancellation branch needs both a pending request and an interrupted placement. Keep v47. |
| S17 E7 | cd29a919f4e9a27e8 to ce7365f420b43378c | None expected. Four generated cases use ordinary arms without cart or outages. The label fault uses an ordinary issue pallet. The remaining inputs use three sealed projections. The execution model is unchanged. Keep v48. |
| S18 E6 | ced9bba4ef0606cf6 to c275d835464173045 | Changed. Mixed synthetic panels can combine a cart with a bad label. A local replay found 10 changed challenge histories among 171 admitted pairs. Each first difference was a Scan. random04 changed level from 0 to 1. Nine rejected inputs stayed rejected. Run v49 and current separately. |

A Windows reachability check regenerated all 650 pilot control vectors and their input hashes. The v47 receipts cover 1580 histories and 4549264 events. They contain no express collection, no scan by the intake arm and no simultaneous fault panel and recall. The trace check used archived runs. S14-S16 were not rerun. Across the seven E7 inputs, current MATLAB matched v48 on the event, node and link digests, covering 70452 nodes and 125878 links. Both variants in all seven archived E7 jobs were checked against these inputs. The Simulink execution stage was not rerun.

See [recipe generation](../src/+rap/flowPilotSpec.m), [stress options](../src/+rap/flowPilotInput.m), [policy selection](../src/+rap/flowExperiment.m) and [E7 sources](../src/+rap/warehouseInput.m). Pilot data are development checks only.

## Time, partitioning and storage

Each unsplit estimate uses local seconds times six divided by sixty. Above 240 minutes, distribute whole checkpoints cyclically. Reserve a terminal verdict for the join. Scale the larger of an even share and the slowest assignment plus any unallocated stage overhead and one cold minute. Current S13 adds the matching v64 and v62 per-rank durations before partitioning. The latest six Windows trial durations were 1412.58, 1429.413, 1387.331, 1339.797, 1253.59, 1120.292 seconds, each including both policies. Use the higher of the earlier total and the sum of those workers as a conservative serial estimate. The peak also covers the slowest measured worker plus one cold minute. The sum measures work across overlapping processes. It is not wall time for the entire batch. S17 charges 296.695 s for model execution plus the larger of the prior v35 estimate and the observed 658.422 s replay, plus a cold minute. Its row includes that allowance. Clock source identifies the timing observation. Current jobs always use the reviewed checkout and verify the calculation digest. These estimates exclude queue delays, downloads, installations and independent recomputation.

| Plan key | Clock source | Local s | Unsplit min | Workers | Peak worker min | Job cap min | ZIP bytes |
|---|---|---:|---:|---:|---:|---:|---:|
| s1 | v69 | 933.378 | 93.3 | 1 | 93.3 | 160 | 79257 |
| s2 | v09 | 65.713 | 6.6 | 1 | 6.6 | 60 | 24129 |
| s4 | v16 | 68.965 | 6.9 | 1 | 6.9 | 60 | 21812 |
| s5 | v16 | 166.199 | 16.6 | 1 | 16.6 | 75 | 132813 |
| s6 | v17 | 313.507 | 31.4 | 1 | 31.4 | 180 | 476022 |
| s7 | v29 | 1051.088 | 105.1 | 1 | 105.1 | 200 | 426634 |
| s8 | v29 | 219.696 | 22.0 | 1 | 22.0 | 100 | 130895 |
| s9 | v35 | 4030.315 | 403.0 | 8 | 77.7 | 195 | 2114908 |
| s10-first | v45 | 12265.925 | 1226.6 | 15 | 108.1 | 225 | 5747899 |
| s10-repeat | v45 | 12584.200 | 1258.4 | 15 | 111.5 | 225 | 5783823 |
| s11 | v46 | 94.277 | 9.4 | 1 | 9.4 | 75 | 190012 |
| s12 | v46 | 196.060 | 19.6 | 1 | 19.6 | 85 | 314011 |
| s13 | v46 | 2680.782 | 268.1 | 4 | 89.1 | 175 | 2350683 |
| s14 | v47 | 18122.215 | 1812.2 | 12 | 172.0 | 260 | 1239901 |
| s15 | v47 | 5189.996 | 519.0 | 6 | 119.0 | 210 | 653202 |
| s16 | v47 | 3665.125 | 366.5 | 4 | 128.4 | 205 | 135271 |
| s17 | v48 + v35 | 1015.117 | 101.5 | 1 | 101.5 | 185 | 149950 |
| s18 | v49 | 553.806 | 55.4 | 1 | 55.4 | 150 | 3476212 |
| s12-current | v66 | 614.396 | 61.4 | 1 | 61.4 | 95 | 486607 |
| s13-current | v64 + v62 + v66 | 7943.003 | 794.3 | 6 | 148.9 | 220 | 8251095 |
| s18-current | v65 | 633.654 | 63.4 | 1 | 63.4 | 165 | 3492962 |

The v71 release keeps the v70 workflow files and the approved S1 budget. The S1 calculation label follows the new test inventory. Earlier timing data still identify v69 as their source. Each of the six templates matches its active copy byte for byte. In the S1 record `source` binds the release and `measuredIn` identifies the timing observation. Actual v70 timings are in the [v70 review](review_v70.md). The S1 timing reference is v69 `cde87f16f386c9321`. The seven recorded probe durations sum to 897.872 s. Tests used 891.062 s. Scaling the seven probes by six gives 5387.232 s, below the 7080 s cutoff for the next probe. The table scales the larger launcher wall time, including setup and export. The hosted job allows 120 minutes for S1 and 40 additional minutes for runner setup and validation.

The artifact estimate counts one ZIP per stage plus one equivalent ZIP for the workers of each split stage. The total includes both E4 passes even though only a compact ample receipt travels with each partition. That gives 61954880 bytes. Twice this sum plus 524288 bytes for each of 93 uploads reserves 172668544 bytes (172.67 decimal MB) per full set. Two sets would use 345337088 bytes. Three would exceed 500 MB. Retention is 14 days. Verify actual capacity before dispatch. This estimate excludes the source cache and runner installations.

The source job has 20 min, Python 150 min, UR20 90 min and joins 115 min. Each matrix has at most four concurrent workers. Dependent stages are chained. UR20 runs independently. The largest worker estimate is about 172 minutes for S14. The six current S13 workers each have a 220-minute limit. The hosted S1 time is recorded above. The data jobs have no hosted timing measurements.

The hosted S1 wrapper takes the normal seven probes in order and changes only the execution limits on a copy. One fresh session has 7200 seconds including the 120-second reserve. A result must have seven passes, the exact current test names, no interruption or reuse, and an export receipt for this run and commit below the deadline. A late export can leave a ZIP but cannot produce a success receipt. The Windows launcher retains its 1200-second session, 120-second reserve, 3600-second stage and 3600-second process timeout. A local development check with missing statistics never qualifies as a hosted pass.

## Integrity and continuity

MATLAB and Python derive the checkpoint lists separately. Every part must match the run identity, checkout, stage, platform, computation, roster and order. The merger checks hashes and duplicate paths before importing the exact roster. It rejects a missing, extra, foreign or reordered part. MATLAB then requires the expected number of reusable records before proceeding. A join for S9 or S10 runs the one dependent verdict. Other joins run no new probes. The evidence retains the actual attempted and reused counts.

A budget continuation stays in the same fresh job. Each previous exported summary must be a complete prefix of the final records. Session logs grow by exactly one row at a time. Require the same header, checksums, versions and counts, no interruptions, no failures and no preexisting results. The normal local launcher still requires a fresh S5 and S6. For a multi-session CI job the additional independent verifier requires every order to have been attempted exactly once in that job, checks the frozen choices and costs and keeps every session digest. The raw last-session counters are never rewritten. An incomplete or failed job blocks its successors. A faithfully reproduced historical failure is distinct from a failed verification.

These hand checks illustrate the rules.

1. Seven inputs over three workers give 1, 4, 7 to worker one, 2, 5 to worker two and 3, 6 to worker three. Their union is exactly 1 through 7.
2. With an eighth terminal verdict the three workers receive the same seven inputs. The merger must have exactly seven reusable entries and execute only the eighth. A duplicate input cannot fill a missing slot.
3. Two sample records with the same event order and ERC differing by 5e-10 are within the numerical allowance. Swapping the first two events fails even with identical means. A one-box example takes one pallet and has zero additional moves. The independent Python test repeats this for all 3400 positions in a synthetic ledger.

4. For the single-carton example, assign one second to each of six light probes and 767 to tests. The seven total 773 s. At twice the cost they take 1546 s. At six times the cost, tests end at 4632 s. Simulink takes another 6 s, finishing at 4638 s. The [clock fixture](../tests/fixtures/ci_smoke.json) fixes those values.
5. Five one-second probes and 7074 seconds of tests leave the last probe eligible at 7079. A 120-second final probe reaches 7199. One more second of export reaches the deadline and fails. If tests take 7075 seconds, the last probe cannot start.
6. For seven tuning ranks and six workers, worker one returns ranks 1 and 7. The other five return one each. Losing 7 cannot be repaired by duplicating 1. A missing ample receipt also blocks the join.
7. An S7 archive from run 124 fails in run 123 even with the same commit. Changing only one recall time leaves the route digest unchanged but invalidates the prepared archive checksum.
8. Twenty routes plus five controls give 25 S8 checkpoints. A modified segment in route 20 still fails after the 24 preceding checks succeed. A broken result ZIP cannot replace that reason in the diagnostic record.

Run `compare_ready(inputs,1:500)` and `compare_ready(inputs,501:1000)` in MATLAB with tools on the path. Use the private v51 small synthetic pairs as inputs. Run `python -B tools/reference_ready.py --compare <inputs> --logs <first>/observed.jsonl <second>/observed.jsonl`. Each log has a sibling clock.csv. Seed 2027660000 + i selects six timelines for each matched pair, covering slowdown, last safe start, last probe overrun and late export. The paired traces retain their original v51 seeds and partition test.

## Cross-machine comparison

Use `python -B tools/compare_platforms.py <left.zip> <right.zip>`. The reader accepts local result envelopes, a verified CI envelope, a single download wrapper or an original MATLAB stage ZIP. A bare ZIP has no outside identity guarantee. Compare only complete records with the same computation and framework. Different releases can retain the same computation. Validate each release label internally. A numeric representation such as 3.0 can denote integer 3. A Boolean never substitutes for an integer. No matching output alone proves who ran it.

- Require exact discrete identifiers, selected methods, order, count, logged actions, assignments, schedules, event text, paths in the model, input commitments, verdicts and all non-listed numbers. Preserve compact mixed records exactly unless a column is explicitly classified.
- Use absolute error at most 1e-9 for named costs, means, interval endpoints, continuous clock totals and control-signal residuals. Named angle and length measurements allow 1e-7 degrees or mm, below the geometric clearance scale. Use 1e-9 degrees for the six continuous trace columns of S8. The sample, row, phase and grip columns are discrete. Use 1e-7 mm for the gap column of the closest sample or proximity list. The sampled identities remain exact. These are comparison tolerances. No solver threshold, ranking or gate is changed.
- In S13 only, apply absolute tolerance 1e-9 to column 7 of `survey` (force balance residual), column 3 of `segments` (length) and column 8 of `trace` (action duration). Count columns from 1 for a row vector or a matrix. All other columns of those tables remain exact. A residual changing from zero to 1.1e-13 is within tolerance. A change of 1e-6 exceeds the bound by a factor of 1000. A step count changing from 2 to 3 fails regardless of the other fields. The reviewer reported a maximum difference of 1.1e-13 across 561,761 values.
- Separate measured host runtime, attempt labels, installation inventories, memory availability, test transcript text and absolute run dates from modeled results. Preserve tick and order times, battery seconds and physical recovery cost. A changed pose hash remains a difference even if nearby displayed digits round to the same value.

### S10 repeat evidence and clearances

In both S10 series the 30 A scenarios have two executions per host. Require `equal=true` and two matching 64-character lowercase hexadecimal digests for each. The 20 B scenarios run once and have no digest pair. In CI compare every other projected field with the saved report. The decision receipt and report show `repeatMatches` against Windows for information. The two-file comparison also reports the number of equal pairs as `repeatMatches`, regardless of host labels. Different archives from the same platform can have different digests. Disagreement inside a pair always fails. All other comparisons, including the four individual clearance measurements, still apply.

[The clearance reference](../ci/gate4_distances.json) comes from the two original, hash-checked v45 Windows archives. Check the scenario and one-based call index in the original order. Compare `linkMm`, `linkHeldMm`, `linkLinkMm` and `carryMm` to within 1e-7 mm. The first series has six arm calls and two top-down calls. The repeat has nine arm calls and one top-down call. Top-down calls have no such distances. Retain their positions with name and ordinal alone. For example, the first series has a top-down call at b15 position 1 and four distances at position 2. Dropping the first entry must fail.

Offline replay read the 15 supplied first-series partitions of run `53136201986`, verified their checksums, workflow identity and exact roster, and derived the terminal verdict from the 50 records. The original comparison failed at `s10-first[23].repeat[0]`. All 30 within-host pairs agreed. Windows matched 29/30. Only `a08_twoway` differed, with maximum numeric difference 5.6844e-14 degrees. All other saved fields and the clearance checks agreed. The original **b06 failure remains**. Both Windows series matched 30/30 against their own records. There was no hosted second-series result in that trial. The offline replay did not rerun MATLAB or change the failed GitHub outcome.

For S8, segment columns 3 (length) and 4 (duration) have an absolute tolerance of 1e-9. Keep the row, motion type and action exact. The supplied S7, S8 and S13 archives matched the corresponding Windows records with maximum absolute differences 0, 5.6844e-14 and 1.1369e-13. S8 and S13 failed the former exact checks on continuous values. The downloaded archives stay outside the repository.

### Pilot trace fingerprints

In the optional two-file comparison, validate every available `traceSha` on both sides as 64 lowercase hexadecimal characters. Report the matching fraction as `traceMatches` regardless of platform or MATLAB release. A malformed digest still fails. Equal platform and release labels do not identify the same execution. Only an unavailable S16 slot on both sides can have two empty digests. It does not enter the count. Compare every other field as before, including input and layout commitments.

Offline comparison of trial `53136205814` with v47 found 360/1080, 276/280 and 214/220 equal digests in S14, S15 and S16. Maximum numerical differences excluding measured times were zero. In v47, `supplyRound.m:28,42` measures negotiation. The value enters `checks.computeS` via `flowPilotTrace.m:65` and the summary via `flowObservation.m:56,58`. The SHA-256 covers the full JSON history in `flowExperiment.m:41-42`. Replacing only the recorded `computeS` token in each affected Windows history in memory with the trial's `negotiationS` token reproduced all 720 differing S14 digests. The same clock can vary on repeated runs of one host.

All ten differing S15 and S16 histories have joint samples in their Windows call records. Their negotiation clocks were zero on both sides. The hosted summaries contain no full histories, so the precise cause is unconfirmed. The v71 comparison of two Linux exports with the same platform and release found 360/1080 equal traces for S14, 275/280 for S15 and 205/220 for S16. All three had zero differences outside clocks and trace fingerprints. Against Windows the later S15 and S16 exports matched 271/280 and 211/220 respectively.

Across the two Linux Gate 4 runs, first-series pairs matched 29/30. The later first series differed from Windows at a08_fixed. The older second series was a failed diagnostic. Its inner result was examined separately, with its failure status preserved. It agreed with the later second series on 28/30 pairs. For the two verified series in `53188080700`, each matched Windows at 29/30. All same-run pairs were internally equal.

### Audit of other platform-sensitive records

The following line numbers refer to the v71 Python files and to the corresponding frozen MATLAB trees in `ci/benchmarks.json` where specified. CI verification and the optional two-file comparison have different roles. The latter compares strings exactly in `compare_platforms.py:216` except for the S10 repeat and S14 through S16 trace rules above. Identical computations can produce different text when that text encodes floating-point samples. The S17 and S18 verifiers are unchanged.

| Stage and fields | Check and source | Effect of numerical or platform differences |
|---|---|---|
| S9 `eventsSha256`, `jobsSha256`, `decksSha256`, `tracksSha256` | `flow_report.py:169-195`, `ci_reports.py:135-150`, v35 `flowEvidence.m:8-45` | Compared to the saved Windows rows. These cover discrete event text, grid jobs, carton poses in integer mm and degrees, and run-length tracks. A dot in a track is a wait symbol. Arm joint samples are separate. Utilization is numeric. No last-bit joint error enters these digests. |
| S11 E1 | `pallet_report.py:58-65`, `audit_pilots.py:29-60` | Numeric observations and exact rank, group and experiment labels. No computed trajectory hash or decimal string is compared to a Windows output. |
| S12 E2 and current variants | `pallet_report.py:65-75`, `ci_pilots.py:59-89,93-113` | The current comparison parses CSV numbers. Discrete choices and timed method names stay exact. Costs and densities use numeric tolerances. A changed selection would matter, not a difference in decimal formatting. |
| S13 E4 and current variants | `pallet_report.py:76-95`, `ci_pilots.py:116-125,170-209` | No output hash of floating-point actions. Current CSV metrics are numeric. Stage, reason and availability labels reflect decisions. Exact tuning input hashes protect source bytes. See the S13 column rule above. |
| S14, S15 and S16 `runs.inputSha`, `runs.metrics.layoutSha` | v47 `flowPilotInput.m:42`, `gate4Input.m:8-20`, `flowPilotCosts.m:12-21`, `flowPilotSummary.m:7-12`, `flow_pilot_report.py:59-81` | Input hashes include binary weight representations from fixed inputs, and layout hashes cover sorted identifiers and integer poses. No solved joint decimals. S14 checks shared input and layout locally. The hosted verifier does not require a Windows trace digest. |
| S14, S15 and S16 `runs.traceSha` | v47 `flowExperiment.m:41-53`, `flowPilotTrace.m:42-84`, `flow_pilot_report.py:60-68,143-148`, `compare_platforms.py:251-312` | **Observed drift** in direct file comparisons. The full JSON includes measured negotiation in S14 and can include sampled joints in S15 and S16. See the clock comparison above. Hosted checks require a valid receipt label when available. Local receipt loading checks the corresponding bytes. Neither checks that a Linux digest equals a Windows digest. |
| S17 historical inputs `g02`, `g05`, `g17` | `ci_history.py:18-32,55-81`, `reference_execution.py:40-45`, v48 `warehouseInput.m:8-11` | The projection must match sealed Windows field and byte hashes. It includes discrete events, jobs, positions, tracks, IDs, states and order summaries. Raw joints, measured clocks and simulated poses are excluded. Key order and numeric serialization still matter. |
| S17 `nodeSha`, `edgeSha`, `eventSha`, `grantSha`, `whereSha` | v48 `executionHash.m:3-5`, `probeS17.m:10-11`, `auditWarehouseRun.m:79,224`, `reference_execution.py:472-496` | Recomputed independently from integers, event text or terminal custody labels. Platform rounding of simulated poses is outside these digests. |
| S17 `variants.poseSha` | v48 `executionPoses.m:3-5`, `probeS17.m:64-85`, `ci_reports.py:221-233`, `reference_execution.py:547` | **Possible drift** in two-file comparison. Raw position and heading bytes include computed floating-point values. The hosted verifier checks all 14 digest formats and independently verifies discrete behavior and numeric bounds. It does not compare poses to a saved Windows digest. The local binary read-back checks the same run's file. |
| S18 frozen and current `inputSha`, proposal files, `rejection`, `problem`, `trace` | `reference_scenarios.py:217-221`, `weak_spot_report.py:40-95`, `weakRun.m:8-34`, `gate4Input.m:8-20` | Fixed panels and input data are hashed before simulation. No Windows digest of the solved trajectory is required. Admission reasons and grade labels are checked independently. Error identifiers or function and line text can vary between releases if a run fails. Ordinary arm samples remain numeric. |

The trial passed S9 and S11 through S16. S17 failed at diagram export. S18 and the second S10 series did not run in those trials.

| Risk | Local control and remaining review |
|---|---|
| Filename case and separators | Match exact member names, reject case aliases, path segments, backslashes and redirects. Use portable path joins and LF sources. |
| Line endings | Hash canonical source bytes. Normalize packaging text lines for checksums. Do not normalize event histories. |
| Stable ordering | Use explicit rank and partition order, exact chosen IDs and tie membership. Preserve the locked solver tie rules. |
| Floating point | Compare the named measures by unit. Investigate a changed configuration before considering any threshold adjustment. |
| Fonts and rendering | Verify the smoke PNG and its dimensions. Do not demand identical raster bytes across font installations. Inspect the actual hosted render. |
| Version and platform | Windows uses R2025a. Public v68 passed smoke, Python and Gate 1. Its Gate 2 stopped at S8. The v69 UR20 export failed separately after numeric success. See the dated reports above. |

## Release review

`python -B tools/scan_release.py --report out/private-scan.json` writes an optional new local inventory. By default it only prints counts. Scan tracked and eligible untracked release files, reachable Git history, annotated tags and reflog commits. Private working trees, raw directories and ignored build caches are outside the release inventory. Detect address fields, drive and profile paths, local account markers, likely credential patterns, files over 5 MB, possible source fragments, code provenance and large or opaque files. The inventory masks sensitive findings and never reproduces an address in the report. Synthetic fixtures can resemble raw data. Only the exact reviewed contents of LICENSE and THIRD_PARTY_NOTICES.md at the repository root are recognized as known notices. Other paths and altered notices remain subject to the original scan. Inspect each class of finding. The scanner cannot establish authorship, rights, attribution completeness or absence of secrets.

The owner handles publication and workflow dispatch. Review historical identity fields, data distribution rights, product entitlements and account capacity separately. See the [v71 review](review_v71.md), [v70 review](review_v70.md), [v69 review](review_v69.md), [v68 review](review_v68.md), [v67 check](review_v67.md), [readiness evidence](review_v66.md) and [first rehearsal](history/review_v51.md) for separate measurements.
