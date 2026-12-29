# Manual verification plan

All six files are inactive templates in [ci](../ci/). The only trigger described is workflow_dispatch. No remote workflow, license transaction, upload, external download or repository setting change took place here. The two URLs still marked `TODO(url)` must remain blocked until reviewed. This is a plan for a later public repository. Nothing in it authorizes release, registration, spending or use of the reserved sample.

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

The harness parses the checked-in YAML subset. It rejects aliases, duplicate keys, new commands, unknown actions, changed triggers, scope or timeout drift. It runs a fixed argument list without a shell in a fresh local Git clone with no hard links, remote contact or submodule fetch. A complete local history containing the frozen trees is needed for their audit. The initial tree must lack private folders, data, out, dist, AGENTS.md and active workflows. Every Python check runs in the listed order. The child checkout writes only to its own ignored output directory. The parent collects just python.json, probe.png and smoke.json into its private run directory and compares the copies during read-back. The smoke command maps to the installed Windows launcher using its existing hidden process and a fresh code ZIP. The rehearsal sets no second timer around that launcher. Its own limit remains 3600 seconds. Python verification has its original 900-second timeout.

The clone, receipts, command transcripts and smoke image stay in a new JST folder under `out/ci-r`. If local evidence was requested, download means an exclusive local copy of the archived ZIP after the Python checks and S1. These copies stay outside the clone. Validate the pinned size and SHA-256, manifest, inner summary and ordered jobs. Recompute the original decision from saved records, check it against the released tables and write a separate local report. The S6 replay checks 3400 costs and four paired comparisons. S7 checks the automatic counts and audit totals. S9 and both S10 records go through independent event replay. No original data file is needed in this clean checkout. These checks cannot establish a Linux outcome.

## Workflow map

| File | Work and evidence |
|---|---|
| [Python](../ci/python-checks.yml) | Transition tables, verify_t1 and every reference module as a standalone command. Python 3.13 and its standard library. |
| [Smoke](../ci/matlab-smoke.yml) | MATLAB R2026b, Optimization, Statistics and Simulink. START_HERE runs S1 including all test suites. Keep probe.png in the original result. Require a complete stage, working Simulink and successful checks. The known local exception to normcdf is excluded from hosted success. |
| [Gate 1](../ci/gate1.yml) | Separate S2, S4, S5 and S6 jobs. Reverify the frozen selection. On the future runner Python independently packs all 200 gate orders under each of 17 configurations. Check the paired outcomes and archived anonymous costs. No retuning on any gate sample. |
| [Gate 2](../ci/gate2.yml) | S7, Simulink S8 and a separate Robotics System Toolbox job for the UR20. All three pose paths must pass at 1000 angles with the existing tolerances of 1e-6 mm and 1e-9 per rotation element. A skipped toolbox comparison fails this job. |
| [Gates 3 and 4](../ci/gate3-4.yml) | Reproduce v35 and both v45 snapshots in their original order. Compare all 20 and 50 + 50 histories. Retain the unfavorable B06 and the separate repeat on observed ranks. |
| [Experiments](../ci/experiments.yml) | S11 through S16 accept only the authenticated 50 tuning observations. S17 uses synthetic and sealed historical schedules. S18 uses frozen synthetic panels. There is no input to enable an evaluation sample. |

The definitions pin action tags and the MATLAB release. Tags, product identifiers, hosted capacity and eligibility are based on the supplied offline notes and were not checked online. Tags can move. Before activation review availability and any full commit pins with the user. The input planning limits were six hours, 20 concurrent jobs, 256 entries per matrix, a four-core 16 GB Linux host, 14 GB working storage and a shared 500 MB artifact allowance. Actual limits, repository visibility and rights need review at activation. The templates allow only public manual runs with contents read, no retained checkout credentials and no user secrets. Python never runs inside MATLAB. A release reviewer must examine all inputs and job outputs before making them accessible.

## Input contract

The [distributor page](https://floriankagerer.github.io/dataset/) is a landing page. Neither the project nor the named planning notes supplied a verified direct JSON link. The direct field in [benchmarks](../ci/benchmarks.json) therefore remains `TODO(url)`. Data-dependent jobs require a direct HTTPS response without credentials, query parameters or redirects. Require exactly 78279099 bytes and SHA-256 `6ecc91d92b9ce88de113ac66c45a450ac3eec303018f14cd73e4bd0eaf8eb3cc`. Use a fresh worker each time. Never put the source JSON into a result archive. The pilot path also requires the frozen ordered ID digest and the exact v46 projection digest. Only the numeric tuning projection reaches MATLAB there. The final-data guard and the original local launcher stay intact. Absence or presence of a local approval file cannot make this pilot template use final orders.

For E7 only, `python -B tools/ci_inputs.py --project-history out/private-e7-review` prepares g02, g05 and g17 from the sealed S9 archive. Use a new folder each time. These simulation projections have no need for a new warehouse evaluation. Their byte counts and digests are checked against the existing model. They stay outside Git. A second `TODO(url)` names the unapproved base for those three projected files. Assess their release rights first. Do not expose private result bundles or associated logs. Other experiment jobs have no dependency on the private archive at runtime.

For the three gate reproductions and S14 through S18, read the solver files from the exact historical trees recorded in the benchmarks. S14 through S16 use the v47 archive because the later stress search changed the shared routing and recovery handlers. Keep the original pilot identities and timing estimates. The tree hashes do not depend on author metadata. Rewriting tracked file contents or providing a shallow copy can make those trees unavailable. Stop on an absent tree, a digest, member or calculation mismatch. The pinned tree and manifest checks precede MATLAB. No historical Python is executed. The solver copy contains only the original MATLAB source set, declared stage and framework inputs and labels. These separate verification jobs cannot overwrite a local lock, historical verdict, stage script or released report. Never reserve a new gate locally. Keep the original failed assessment visible.

## Time, partitioning and storage

The estimates below use prior Windows wall times and actual per-probe durations in [the benchmark record](../ci/benchmarks.json). The unpartitioned estimate in minutes is seconds times six divided by sixty. If that estimate exceeds 240 minutes, distribute whole checkpoints in fixed cyclic order. Keep the terminal gate job for the join. The slowest worker estimate takes the larger of an even wall-time share and the maximum sum of assigned probe times plus any positive unallocated stage overhead plus one cold-start minute. Multiply that by six. Counts in the checkpoints and the decision thresholds never depend on these estimates. These estimates exclude queue waits, image or toolbox preparation, network transfer and independent recomputation.

| Plan key | Local source | Measured s | Unsplit min | Workers | Peak worker min | Job cap min | Inner ZIP bytes |
|---|---|---:|---:|---:|---:|---:|---:|
| s1 | v50 | 745.274 | 74.5 | 1 | 74.5 | 120 | 73809 |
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
| s17 | v48 | 296.695 | 29.7 | 1 | 29.7 | 120 | 149950 |
| s18 | v49 | 553.806 | 55.4 | 1 | 55.4 | 150 | 3476212 |

The Python cap is 150 min. The v50 verify_t1 run took 443.807 s, about 44.4 min after scaling. The UR20 cap is 90 min. The merge jobs have a 115 min cap. Worker and join times on the target host are unmeasured. The largest worker projection is about 172 min for S14. Four workers at most can run at a time within each matrix. Groups within a template are chained. Parallel launches of other workflows still share the account. Simulink storage on a hosted runner is unverified. Split products between jobs and fail visibly if disk or stage limits bind. S1 retains the original session and cumulative budgets. A slow runner can exhaust its budget before the last probe even when it is within the job timeout. Do not count a partial or missing-toolbox result as a successful hosted environment.

The measured payload estimate counts one full ZIP per stage and a second full equivalent for the combined partitions on each split stage. This gives 41467673 bytes. Reserving two times that total plus 524288 bytes for each of 84 uploads gives 126975538 bytes, about 127.0 decimal MB for one full set. Three such sets would reserve 380926614 bytes and four would exceed 500 MB. All artifact steps have a 14-day retention. No space was reserved. Confirm actual remaining capacity and other projects' use before any run. This estimate excludes MATLAB installation and caches. Validate bundles before release. The upload path is limited to the dedicated result archive. A failed validation can only stage a small failure receipt through that writer.

## Integrity and continuity

MATLAB and Python derive the checkpoint lists separately. Every part must match the run identity, checkout, stage, platform, computation, roster and order. The merger checks hashes and duplicate paths before importing the exact roster. It rejects a missing, extra, foreign or reordered part. MATLAB then requires the expected number of reusable records before proceeding. A join for S9 or S10 runs the one dependent verdict. Other joins run no new probes. The evidence retains the actual attempted and reused counts.

A budget continuation stays in the same fresh job. Each previous exported summary must be a complete prefix of the final records. Session logs grow by exactly one row at a time. Require the same header, checksums, versions and counts, no interruptions, no failures and no preexisting results. The normal local launcher still requires a fresh S5 and S6. For a multi-session CI job the additional independent verifier requires every order to have been attempted exactly once in that job, checks the frozen choices and costs and keeps every session digest. The raw last-session counters are never rewritten. An incomplete or failed job blocks its successors. A faithfully reproduced historical failure is distinct from a failed verification.

Three small controls illustrate the rules.

1. Seven inputs over three workers give 1, 4, 7 to worker one, 2, 5 to worker two and 3, 6 to worker three. Their union is exactly 1 through 7.
2. With an eighth terminal verdict the three workers receive the same seven inputs. The merger must have exactly seven reusable entries and execute only the eighth. A duplicate input cannot fill a missing slot.
3. Two sample records with the same event order and ERC differing by 5e-10 are within the numerical allowance. Swapping the first two events fails even with identical means. A one-box example takes one pallet and has zero additional moves. The independent Python test repeats this for all 3400 positions in a synthetic ledger.

## Cross-machine comparison

Use `python -B tools/compare_platforms.py <left.zip> <right.zip>`. The reader accepts local result envelopes, a verified CI envelope, a single download wrapper or an original MATLAB stage ZIP. A bare ZIP has no outside identity guarantee. Compare only complete records with the same computation and framework. Different releases can retain the same computation. Validate each release label internally. A numeric representation such as 3.0 can denote integer 3. A Boolean never substitutes for an integer. No matching output alone proves who ran it.

- Require exact discrete identifiers, selected methods, order, count, logged actions, assignments, schedules, event text, paths in the model, input commitments, verdicts and all non-listed numbers. Preserve compact mixed records exactly unless a column is explicitly classified.
- Use absolute error at most 1e-9 for named costs, means, interval endpoints, continuous clock totals and control-signal residuals. Named angle and length measurements allow 1e-7 degrees or mm, below the geometric clearance scale. Use 1e-9 degrees for the six continuous trace columns of S8. The sample, row, phase and grip columns are discrete. Use 1e-7 mm for the gap column of the closest sample or proximity list. The sampled identities remain exact. These are comparison tolerances. No solver threshold, ranking or gate is changed.
- Separate measured host runtime, attempt labels, installation inventories, memory availability, test transcript text and absolute run dates from modeled results. Preserve tick and order times, battery seconds and physical recovery cost. A changed pose hash remains a difference even if nearby displayed digits round to the same value.

| Risk | Local control and remaining review |
|---|---|
| Filename case and separators | Match exact member names, reject case aliases, path segments, backslashes and redirects. Use portable path joins and LF sources. |
| Line endings | Hash canonical source bytes. Normalize packaging text lines for checksums. Do not normalize event histories. |
| Stable ordering | Use explicit rank and partition order, exact chosen IDs and tie membership. Preserve the locked solver tie rules. |
| Floating point | Compare the named measures by unit. Investigate a changed configuration before considering any threshold adjustment. |
| Fonts and rendering | Verify the smoke PNG and its dimensions. Do not demand identical raster bytes across font installations. Inspect the actual hosted render. |
| Version and platform | The local rehearsal runs Windows R2025a. Linux R2026b, the action tags, wall times and credential-free public setup remain unverified. |

## Release review

`python -B tools/scan_release.py --report out/private-scan.json` writes an optional new local inventory. By default it only prints counts. Scan tracked and eligible untracked release files, reachable Git history, annotated tags and reflog commits. Private working trees, raw directories and ignored build caches are outside the release inventory. Detect address fields, drive and profile paths, local account markers, likely credential patterns, files over 5 MB, possible source fragments, code provenance and large or opaque files. The inventory masks sensitive findings and never reproduces an address in the report. Synthetic fixtures can resemble raw data. Inspect each class of finding. The scanner cannot establish authorship, rights, attribution completeness or absence of secrets.

Before any public work, the user must decide how to handle prior personal author metadata, review data distribution rights and links, approve a source and output inventory, confirm the public MATLAB plan and account capacity, and authorize moving reviewed templates. No template enters the active workflow folder here. See the [review](history/review_v51.md) for actual measurements and outstanding decisions.
