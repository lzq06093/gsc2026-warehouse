# Warehouse simulation handoff

## Verification supplements | local checkpoint through v71

The owner reported publication on 2027-01-01 JST and independent acceptance through v70 on 2027-01-02 JST. Gates 1 through 4 passed on GitHub. The first failed Gate 4 series and its separate repeat both remain documented. The table records Windows development checks. See [the GitHub runs](ci_plan.md#github-verification-on-2027-01-01) for the separate hosted results. Dates and times use JST (UTC+9).

| Release and branch | What changed | Verified locally | S1 tests and total time |
|---|---|---|---|
| [v61](review_v61.md) on `p6-cart-scan` | Scan at U2 before express collection. Send rejected cartons to returns and keep the rest of the shipment moving. | 1000 new, 1000 historical and 144 boundary trials. 1040 legacy cases and 120 archived histories matched. All 73 commands returned zero. | 676 in 913.856 s |
| [v62](review_v62.md) on `p5-fair-baselines` | Add the second E3 primary contrast and an optimistic full rebuild in E4. Both amendments followed pilot observations. | 1000 synthetic repair inputs, 1000 warehouse means, 1040 prior cases and 100 independently recomputed pilot comparisons. All 75 commands and 56 clean steps returned zero. | 688 in 929.806 s |
| [v63](review_v63.md) on `p5-rule-backed` | Keep the original E2 primary and add two nine-candidate selections and separate clocks. | 1000 synthetic orders, 1000 cost tables, 200 archived gate orders at each limit, 50 tuning orders and 1040 earlier histories. All 77 commands and 57 clean steps exited zero. | 705 in 801.338 s, repeat 825.344 s |
| [v64](review_v64.md) on `p5-rebuild-bound` | E4 time on automatic free pairs and moves on every available request. | All 1128 synthetic decks and 1040 earlier cases matched. Single S13 run, 297 requests. All 79 commands and 58 clean steps exited zero. | 725 in 839.921 s |
| [v65](review_v65.md) on `p5-all-rules` | Add frozen B2 to the E2 selection and a 13-against-13 exploratory control. | 1000 synthetic orders, 1000 tables, 1872 boundary cases, 200 prior histories and all 1600 historical and pilot order-cap combinations agreed. One S12 run. All 81 commands and 59 clean steps exited zero. | 745 in 803.036 s |
| [v66](review_v66.md) on `v0-ready` | Correct the historical trees, hosted S1 clock, direct input, cache and E7 reconstruction. Pin seven actions. Retain historical and current pilots. | 1000 synthetic pairs, 6000 timelines, 200 prior cases, 50 tuning ranks, 297 recovery requests and 180 synthetic E6 attempts. All 82 commands and 60 offline steps passed locally. | 757 in 888.918 s |
| [v67](review_v67.md) on `p6-license` | Record MIT and the BSD notices. Lock the primary method to BCa and retain the separate access check. | 1000 synthetic pairs, 200 prior cases and 15 pilot CSVs matched. All 82 commands and 60 offline steps exited zero. | 757 in 811.433 s |
| [v68](review_v68.md) on `p6-linux` | Compare six synthetic JSON files with typed numeric checks. Report each failed Python step. Verify both workflow directories. | 3453 Windows floats matched exactly. 1000 pairs, 6000 simulated timing decisions, 200 previous cases, 535 Python tests and 82 commands passed. | 757 in 882.898 s |
| [v69](review_v69.md) on `p6-gate2` | Use the verified S7 archive from this run for S8. Keep failed exports separate and run UR20 independently. | 25 S8 checkpoints and 1231 segments replayed. 39 expected refusals, 1000 pairs, 6000 simulated clocks, 200 prior cases, 546 Python tests and 83 commands checked. | 757 in 933.378 s |
| [v70](review_v70.md) on `p6-arm-image` | Export the UR20 image without UI controls. Add an independent display check, run S17 last and separate platform effects from S10 and pilot outcomes. | All 1000 poses passed. Zero changed pixels. Replayed 15 trial parts, 1000 paired cases and 200 earlier cases. 563 Python tests and 83 commands passed. | 757 in 851.6 s |
| [v71](review_v71.md) on `p7-pack-search` | Compare two sequence searches and record two reserved ID ranges. Separate exported digests from repeat decisions. | 80000 synthetic and 20000 pilot proposals, 200 v33 cases and 120 historical traces matched. All 581 Python tests, 86 commands and 60 clean steps passed. | 779 in 814.493 s |

Use v61 evidence commit `6704f9c91d73f87d99827c85597140950d39df8b`. For v62 the computation package comes from `4159db49b84d7d864a7ae738d29349afe9956124` and the checked reporting revision from `0aa7f9d12f8395842a5988a978fbd0d73888f199`. The private progress ledger records the final evidence commits. Both versions passed local checks and retained S1 ERROR because normcdf was missing. The first v62 attempt did not reach the Simulink probe. The repeat did, with the same ZIP and limits.

Read the [trial results](pilot_checks.md) with the [analysis plan](analysis_plan.md). The six and three slot contrasts against fixed were -9.03 and -123.77 s. The secondary contrasts against one-way were +6.10 and -58.20 s. In the 49 lower-tier requests, local had zero handoffs. Ample had 25, giving 24 automatic pairs at -353.50 s. The two-table policy had 27, giving 22 pairs at -389.20 s. Staff time is unknown. Those v62 CSVs and figures are pilot evidence. No S14 or final evaluation was run.

### Review these decisions

- REVIEW v61. The original 600 s emergency rule remains active. Recovery on the boundary resumes completed reads. A longer outage can route a light rejected carton via the other inlet, with the same custody rule as an existing withdrawal. A terminal manual hold fails the intake audit.
- REVIEW v62. The two thread counts produced 19 binary differences among 2357 force residuals. Separate replays matched both archives exactly. The removal decisions, movements and original CSV agreed. Retain the [force receipts](experiments_cell.md) with the private sample. Version 67 records the subsequent BCa decision.
- REVIEW v63. At the effective limit an infeasible old M1R fallback cannot compete against B1. Of 4000 deliberately constructed cells, 369 had no eligible M1R plan and 111 would otherwise favor an infeasible option. All tuning, historical gate and synthetic carton cases had an eligible M1R candidate.
- REVIEW v63. During the v61 and v62 read-only checks, the original report tools parsed the shared order file for population checks before taking the gate prefix. They never selected or evaluated the final group. Use the restricted mode in the [v63 guide](review_v63.md) for all five historical replays. The pinned v09 and v29 checks, unchanged validation code and matching input digest are required. All 120 warehouse records reproduced byte for byte, and the S6 and S7 reports matched both earlier trials.

### E2 extension

The v62 handback is `13757085a3b653b2a4d96bfdf64da63a8d402de5`. The v63 source is `c5482428975b3965f665040647fe6c2071712dc9` and its pilot tables are at `c2c5affb7648fa10e291fe31840350eb461519a3`. See [the v63 evidence](review_v63.md) and the local progress ledger for the final revision. A static check initially failed because a figure label list was named methods. Commit `6494e01cbcab77e86391c496c6fa669787e9aa9b` changed this name and the S1 label only. The first corrected rehearsal took 832.182 s for S1. The additional reporting guard is at `1d3077fbaa2e00ad5844d3b81c28609b4c81be95`. Its clean copy passed all 705 tests on S1 `cf455ee0ef2baf377` in 825.344 s overall. It reproduced the corrected build and verified every S12 source dependency against the original archive. The original pilot build remains at its own digest. All tests and the Simulink probe passed locally. The missing statistics toolbox left S1 in ERROR with local_dev_check true and s1_complete false. S12 ran once and completed all 50 tuning checkpoints.

The exploratory 200-order replay favored M1RB against B1B2 with the loose cap (-0.450183 expected moves per order). Under the tight cap B1B2 was better on average (+0.068206 for M1RB minus B1B2). The two portfolios were defined after inspecting the earlier results. For the separate 3 percent loose pilot the matched-count mean was -0.456982. Evaluating the nine candidates took 0.452082 s on average against 0.256559 for five over all measured rates. This is candidate computation time only.

### E4 movement bound and stopping point

Version 64 starts from `fb2728b74c690f0a56d83e8ef77a2b97979afa87`. Computation source `5e92c4f58644d07a2f9f3166a7270af14ebaf32a` produced S1 `c91de520ff3a3fad1` and S13 `cb5a8cc67c33ed8bf`. Commit `2885404721b81dd8a35360b5e336d083cf891266` adds the [new pilot table](../results/p5_e4_free_pilot.csv). The [review](review_v64.md) identifies the package and readback evidence. Revision `d7a499eabc720c8a682f09bbfdbe45742ad9f5f8` corrected two Python registrations after the initial clean rehearsal. Revision `6ef0b81976dda4f66e22485aa3f46b1719a92332` distinguishes request counts from total moves. Both clean checks passed all 725 tests and have the original MATLAB dependencies. Keep the measured archives bound to the original source.

On the 49 lower-tier requests, local minus rebuildFree averaged -325.902334 s over 32 automatic pairs, with zero local handoffs and 17 placement failures during refill. Local minus the full rebuild lower bound averaged -29.306122 moves over all 49. The bound gives no time guarantee. All 132 free handoffs in the full pilot occurred on refill. B0 does not check arm access, so the target layout contributes to the observed failures. The prior three S13 plans, archived ample measurements and all gate decisions remain unchanged.

This third amendment followed the pilot. Both lower-tier primary intervals are 97.5%. The later BCa decision leaves both confidence levels intact. S1 returned ERROR because normcdf was unavailable. All tests and Simulink passed locally in the main run and both clean copies. No formal verification was performed.

### Version 65 | All simple rules in E2

Work started at `2d40cd262135e69dd26f1ff049f93eba4bd55b39` while v64 awaited review. The first commit `63ad33a873eea4e33656f465ecdf4c39af5ed4eb` implements the two selections. Computation source `bd91bfa9a9635004c50d0b17a666fa7f74ec59d5` includes the independent title and footer check. S1 `c68a1a9b257467daf` retained all 725 earlier tests and added 20. Simulink and all 745 tests passed in both local copies. The environment lacks normcdf so S1 remains ERROR with a successful local development check. The S12 pilot `cca03a5b96d1e6004` used only the 50 tuning ranks and took 393.694 s. Commit `e503fee44417421e5af14b0d0aac89a0dc040c18` adds only the four pilot CSVs. Keep both result ZIPs tied to the computation source. The [v65 evidence](review_v65.md) gives the SHA-256 digests and the command list.

M1RB2 includes both nine-candidate menus. At 3 percent, adding B2 to M1RB reduced mean ERC by 0.548859 moves in the tight historical comparison and 0.465299 in the tight tuning pilot. B2 supplied 45 and 11 choices respectively. The loose costs were unchanged. The [order-level evidence](experiments_cell.md#e2-readback-at-3-percent) gives the paired intervals. The 13-plan clock took 0.626250 s on average, compared with 0.427561 s for nine plans.

Amendment 4 came after the Gate 1 and tuning observations. Keep the nested effects descriptive and B1B2M1 exploratory. M1 is an earlier project method. The higher tight-limit mean for M1RB against B1B2 remains part of the evidence. The two primary E2 intervals are still 97.5%. No new REVIEW decision was needed. Version 67 selects BCa for the future analysis.

### Version 66 | Offline verification preparation

The owner reported v64 and v65 accepted. The local v66 computation source is `79a20b9e0a4807a63e07378b8141e9804295e9a5`. Calibration `89de08e21ab66d98acead73b746d031edf2800de` records the observed S1 timing and checks its identity. Both packages have the same MATLAB sources and calculation labels. S1 `c7cc8dbd8e6333a0d` kept 745 tests and added 12. All 757 passed in both Windows R2025a copies. The Statistics and Machine Learning Toolbox is absent. The statistics probe failed on normcdf, leaving S1 ERROR with a successful local development check. Memory and Simulink passed.

The [current verification plan](ci_plan.md) supersedes the historical v51 notes about missing links, action tags and capacity. Use the reviewed direct address with a checked one-file cache. Regenerate the three E7 projections inside the job. The original sizes and SHA-256 values matched locally. Keep the data and derived histories private. The v46 S12 and S13 tree is available in local history. The working checkout has separate E2, E4 and E6 groups. The 50 tuning orders and artificial panels are pilot evidence only. Full S13 reassembly reused 50 verified checkpoints with zero additional attempts.

At v66 the six templates under ci were awaiting activation. The budget was 172.67 MB per set of 93 uploads. That revision was rehearsed only on Windows. The owner subsequently selected MIT and published the project. No final cohort was opened.

### Version 67 | License and interval decision

On 2027-01-01 JST the owner selected [MIT](../LICENSE) for project code and documentation, excluding the BED-BPP source data. See the [third-party notices](../THIRD_PARTY_NOTICES.md) for the robot parameters. The [analysis plan](analysis_plan.md#primary-interval) selects BCa for future formal conclusions. Keep percentile beside it and studentized in the tables. Report disagreements without switching methods. The historical Gate 1 decision remains percentile. The 500 reserved orders remain locked.

The v66 handoff is `2522be8463a2a204009b9d7fcbac0f3b30b99204`. The v67 source is `798c5de7b0115a30c35c27692196418a268a69e3`. The measured budget at `824ddfcde533064e4db0a10e26ac7b37a6dec325` changes only the S1 timing record, its estimate comment and the verification plan. Rehearsal in a clean local copy repeated all 757 tests in 819.213 s overall. Both S1 runs retained ERROR because normcdf was unavailable. The local development checks passed. No hosted run took place.

Use `out/figures-v67` and `out/tables-v67/index.md` for the new pilot displays. The three-slot secondary comparison with one-way supply still has a studentized interval spanning zero. The earlier assets remain intact. No final orders were read or evaluated. The owner subsequently confirmed joint acceptance of versions 66 and 67.

### Version 68 | Portable comparisons and manual workflows

The owner supplied the [GitHub run records](ci_plan.md#github-verification-on-2027-01-01) from before the fix. S1 passed on MATLAB R2026b Update 4. The Python job failed six of 526 tests. The reviewer reproduced them in a separate Ubuntu diagnostic. The active workflows now have matching templates in the local branch. Only six JSON fixtures and the S7 projection use the new comparison. The 500 final orders stay locked.

The initial local copy commit `38ebe590bf5de5f7b0a498375e65b3624440ebbe` added the six active workflows without edits. Source `ba86fb9249afbfe8418f9f9358b7f2593c743083` and measured budget `96e157c855720c5433240ffc7795c1656ea562c4` share all computation versions with v67. The clean Windows rehearsal completed 60 steps. S1 passed 757 tests in both copies but returned ERROR because the statistics toolbox function normcdf was missing. The local development checks passed. The reviewed templates and active files are identical. See the [v68 checks](review_v68.md) for the local evidence.

The reviewer accepted v68 at `c3ae7db8bd8e21f9fc87a54650f212ac415084e3`. Python, S1 and Gate 1 passed on GitHub. Gate 2 failed on S8 evidence after S7 passed. Its UR20 job did not run. The [run history](ci_plan.md#github-verification-on-2027-01-01) includes the earlier Python failure.

### Version 69 | Gate 2 evidence

The [v69 review](review_v69.md) records the local checks. The [new handoff](ci_plan.md#gate-2-evidence-and-failure-handling) requires the exact S7 archive from the current workflow before MATLAB and again at verification. UR20 has no upstream job. The reviewer accepted v69 and reported a separate UR20 export failure on the public checkout. See the [dated update](ci_plan.md#public-v69-update-on-2027-01-01-jst).

Source `c0eadf13ee5177efdf80e20272c403b848945a88` and calibration `93ad63e852d262649de77b0b7412b50339bb451f` preserved all 17 computation digests. The two Windows runs took 933.378 and 960.162 s. Both kept the same 757 MATLAB tests and passed them all. Both S1 stages ended in ERROR because normcdf was unavailable. All 60 clean rehearsal steps exited zero. The extra S8 check reconstructed all 20 trajectories using relabelled v29 evidence without a local archive directory in the child. No fresh S7 or S8 computation took place. Both the earlier S8 verification failure and the subsequent UR20 printing failure remain visible.

### Version 70 | Image export and evidence checks

The [graphics audit](ci_plan.md#ur20-export-and-graphics-audit) records the visible controls, image comparison and other export paths. The [v70 review](review_v70.md) separates local results from the earlier hosted runs.

The final source `5d86298c25139d1db112a93f7462f1d7517950fc` retains the mandatory UR20 PNG and the limits on all three pose checks. The separate [display probe](ci_plan.md#simulink-display-check) wrote a 679 x 385 Simulink diagram on Windows. The frozen S17 solver and its s01 image requirement are unchanged. Only the MATLAB smoke and experiments workflows changed. Run smoke first. Require both S1 and the display job to pass before relying on the environment.

The supplied records show a Gate 2 UR20 print failure after numerical success, a first-series S10 trial digest failure and a separate S17 trial print failure. The [offline S10 replay](ci_plan.md#s10-repeat-evidence-and-clearances) reproduced all 50 decisions with b06 still failing. The [pilot comparison](ci_plan.md#pilot-trace-fingerprints) isolated 720 S14 differences to negotiation timing. Ten S15 and S16 trace differences remain unexplained at the byte level.

Use the [v70 review](review_v70.md) for the final clean package path. The primary dist retains the first run. Windows R2025a passed 757 tests in all three runs. The final clean S1 took 851.6 s and returned ERROR because normcdf was unavailable. The local development check passed. All 60 offline steps returned zero. Headless Linux, Xvfb and hosted v70 were not run. The reviewer controls dispatch.

### Version 71 | Pallet sequence pilot

Use the [tested revision](review_v71.md) `20549e7edc6e95f6da956830f57eda9e00d74933` for local replay. S19 completed 50 checkpoints with both methods and both effective B1 limits. Python verified all 20000 proposals and 400 selected plans. The [GitHub results](ci_plan.md#public-v70-results-on-2027-01-02-jst) predate v71. The first S10 series still includes the b06 failure. Within each reported pair equality is mandatory. Across two complete exports, report matching S10 and S14 to S16 fingerprints and compare the other observations as before.

The [paired pilot](experiments_cell.md#s19-pilot-results-on-the-original-tuning-orders) gave M1RS minus B1B2S of -0.482323 and -0.479736 expected moves at B0 and -0.385377 and -0.326126 at B0 plus one, in 30 and 100 attempts respectively. The control uses ERC in its search. The two readouts come from one walk per method and cap. These observations on reused tuning orders do not select a budget or authorize adoption.

Windows R2025a passed all 779 tests in the primary and clean checkouts. The clean S1 lasted 638.435 s. Both development checks passed with S1 ERROR because normcdf was unavailable. Only S1 and the new local S19 have changed calculation labels. The six hosted workflows, all prior gates and E1 through E8 are unaffected. The two new groups were checked by ID hash only. Choose a budget later with tuning2, specify the adoption criteria before opening check2 and keep the final 500 orders locked. No new REVIEW issue. Stop here for independent review.

Earlier entries below describe the v60 checkpoint.

## Previous checkpoint through v60

Local checkpoint on 2026-12-30 before the 11:00 JST cutoff. All times use JST (UTC+9). The v33 starting point, all 19 planned releases v34 through v52, and seven of eight candidate studies were completed locally. **v56 was skipped** because the specified dimensions were unavailable. No remote run, release, registration or final cohort analysis took place.

| Priority | Where to start |
|---|---|
| Reproduce v60 | Use branch `p6-properties` and the [v60 evidence](review_v60.md). The tested source is `c59d1c1eead96fceec58fad536eefc34b8fa037d`. The code ZIP is `dist/p1_code_v60.zip`. |
| Inspect the two verification layers | The primary and clean-copy runs each passed 661 MATLAB tests and 431 Python tests. The separate environment probe left S1 at ERROR. The 72 acceptance commands and 54 clean rehearsal commands all exited zero. |
| Check adverse outcomes | Read the [first Gate 4 assessment](../results/p4_exceptions.md), [repeat](../results/p4_exceptions_repeat.md), [expanded stall search](../results/p4_stall_extended.md) and [time-shift counterexample](warehouse_properties.md). |
| Keep the holdout intact | The reserved 500 orders were left untouched. Keep the selected BCa convention and review accounting and physical assumptions before any separately authorized evaluation. |
| Resolve the remaining hardware study | Supply the specified M-710iC dimension record before analyzing the 55 paths on Island 8. No other arm was used as a substitute. |

The tables below link each implementation to its evidence. The [decision record](decisions.md) supplies the reasoning behind the review flags. The historical handoff covered local tests only. At that checkpoint independent review and official verification were pending.

## Start with the evidence

- Run the [four synthetic examples](walkthrough.md) first. The [reading guide](index.md) leads to each decision, including adverse results. All examples run without private orders.
- All counted MATLAB tests passed in the listed runs on R2025a. The separate statistics probe could not find normcdf. Each S1 stage ended in ERROR with local_dev_check true and s1_complete false. The count column gives completed tests. A complete environment check and formal verification are outstanding.
- [Gate 3](../results/p3_flow.md) qualified locally. The first Gate 4 assessment failed B06. Its repeat used the same 80 observed orders and a changed handling rule. It qualified locally under the stated accounting convention. It is a repeat on seen data. Gate 2 also has separate [failed](../results/p2_recall_first.md) and [qualified](../results/p2_recall.md) assessments. Keep both versions of each.
- E1 to E5 and E8 on tuning orders are pilot studies. E6 is offline weakness discovery. E7 replays four artificial and three historical schedules. No final evaluation orders were used for this work. No change to the approved floor, frozen P1 settings, nine-file framework or S2 to S8 computations was needed.
- The archived results, code and MATLAB receipts are distinct artifacts. Use each review for commands and archive digests. In the working checkout, out/autopilot/progress.md has dated steps and out/autopilot/review_queue.md lists the independent review requests.

## Results by release

| Release | Scope | Local evidence | S1 tests | S1 wall time in seconds |
|---|---|---|---:|---:|
| [v33](history/review_v33.md) | Rack-arm geometry | All 1,704 arm paths, three changes, 299 station checks and 1,040 island histories matched. | 417 | 304.145 |
| [v34](history/review_v34.md) | Island and rack films | 1,040 histories, 4,000 sampled scene checks and two decoded 1080p movies. The movies contain 1,801 and 1,790 frames. | 424 | 368.702 |
| [v35](history/review_v35.md) | Gate 3 | Local S9 qualified on the prescribed 20 warehouses. The formal observations remain frozen. All 1,040 histories and 1,000 synthetic trials agreed. | 431 | 383.167 |
| [v36](history/review_v36.md) | Heavy zone | 1,008 generated warehouses agreed. In the enriched pilot intake refusals fell from three to zero. Three orders shipped a slot later. | 441 | 425.126 |
| [v37](history/review_v37.md) | Oversize aisle | 2,010 synthetic groups matched. The original 20 disabled histories preserved all 80 fingerprints. Four deferred comparisons across v35 and v36 were resolved. | 450 | 337.245 |
| [v38](history/review_v38.md) | Priority | 1,000 mixed histories and 40 pilot trials agreed. Stock mode advanced nine urgent shipments and delayed 17 normal ones. Through mode showed no urgent gain. | 458 | 352.818 |
| [v39](history/review_v39.md) | Express carrier | 1,000 controls and 30 pilot schedules agreed with no failed pilot runs. The three treatments share heavy hardware. | 469 | 359.904 |
| [v40](history/review_v40.md) | Order edits | 1,000 synthetic histories included 1,081 retained cartons, 807 physical withdrawals and 447 cancelled orders. | 479 | 377.449 |
| [v41](history/review_v41.md) | Faults and closures | 1,500 mixed histories and 176 individual blockages matched. All 80 prior path and ledger fingerprints survived. | 491 | 385.655 |
| [v42](history/review_v42.md) | Charging | 1,000 generated histories and 80 tuning trials agreed. The end clock includes mandatory recharge. | 501 | 392.165 |
| [v43](history/review_v43.md) | Supply order | 1,000 policy triplets, 13,500 fixed schedules and 60 tuning pilot trials matched. | 510 | 560.68 |
| [v44](history/review_v44.md) | Progress and stalls | 50 opposed horizons reproduced before the correction. No further stall was observed in 20,200 base and 28,000 directed cases. All 2,200 selected MATLAB histories matched. | 518 | 694.191 |
| [v45](history/review_v45.md) | Gate 4 | The first S10 failed on B06. The repeat qualified locally with the same observed 80 ranks, new prefixes and the v37 transfer policy. Retain both assessments. | 527 / 530 | 632.764 / 805.407 |
| [v46](history/review_v46.md) | Pallet pilots | S11 to S13 completed 50 cases each after a scalar-index correction. 297 paired cases and 2,357 removal checks agreed. Geometric and static checks differed 73 times. | 542 | 800.468 |
| [v47](history/review_v47.md) | Warehouse pilots | S14 to S16 yielded 1,580 histories and 4,549,264 events. In design 5 two-way supply improved on fixed by 9.033 s and trailed one-way by 6.10 s. At maximum delay 16 s it trailed fixed by 35.567 s. | 556 | 736.404 |
| [v48](history/review_v48.md) | Discrete warehouse model | S17 covered four synthetic and three archived cases twice. All 1,483,337 samples matched. The closest sampled gap was 88.197209 mm. Timing rose by 21.76% to 61.60% in the archived cases. | 566 | 728.007 |
| [v49](history/review_v49.md) | Weakness search | Each pass used 180 slots and rejected nine, with 49 low-severity duration alerts among the 171 valid proposals. All 342 histories per pass matched. Of 46 distinct signatures, random found 21, fixed rules 10 and Codex 16. Counts overlap. | 579 | 878.1 |
| [v50](history/review_v50.md) | Paired statistics and figures | All 72000 intervals from 24000 artificial samples agreed. The 12 plots, 5 Markdown pages, 19 README claims and 1000 auxiliary comparisons were verified. The original shared-path attempt was rejected and retained. | 593 | 745.274 |
| [v51](history/review_v51.md) | Manual verification preparation | The clean clone ran 48 commands, including 356 Python and 601 MATLAB checks. Five archived decisions were recovered. All 81 worker and join rosters agreed. Six templates awaited activation at v51. | 601 | 804.74 |
| [v52](review_v52.md) | Local release walkthrough | All four synthetic examples ran in 31.094 s on a clean project. After fixing the presentation clock, 200 legacy cases, 1000 synthetic pairs, 9000 sampled observations and the 5040-frame floor grid agreed. Six silent source clips contain 7555 frames. All 614 registered tests passed locally. | 614 | 781.841 |
| [v53](review_v53.md) | Expanded stall search | Four interrupted placements reached the horizon and one disrupted return lost its final approach. After repair, 202,000 bases and 28,000 directed trials showed no further stall. All 2,200 MATLAB comparisons agreed. The offline rehearsal recovered eight solver snapshots and five historical decisions. | 624 | 1025.056 |
| [v54](review_v54.md) | Outbound station study | The six centres span 5 m. Proposal B adds an estimated 5.03 s per carton on average and 7.2 s at worst under the stated assumptions. Neither transfers nor rates have been adopted. | 624 | 894.228 |
| [v55](review_v55.md) | Inbound station study | All 31,452 endpoint checks agreed. Both ordinary belt stops satisfy the modeled reach check in B. The far IN corner needs at least 449 mm at integer heights. A hypothetical UR20 at E1 has a narrower height window. | 624 | 744.715 |
| [v57](review_v57.md) | Capacity sensitivity, pilot | All 1500 tuning and 1000 synthetic runs matched. Fleet, feed and rack endpoint changes saved 42.3, 22.4 and 9.72 minutes on average over the chosen ranges. | 632 | 1012.25 |
| [v58](review_v58.md) | 3D warehouse film | The 36-second synthetic H.264 source passed two complete decodes and all 23595 independent vehicle samples. Correcting the display timing removed 29 observed overlaps. | 641 | 852.706 |
| [v59](review_v59.md) | Replay performance | Across eight pairs the dense replay median fell from 1.344 s to 0.153 s. The simulation, audit and dense projection together took 1.509 s vs 2.723 s. All 29863 synthetic snapshots and 39252 archived clocks matched. | 649 | 798.129 |
| [v60](review_v60.md) | Paired warehouse properties | In 1000 synthetic pairs, four properties held 200 times each. Literal time translation failed 200 times. The calendar prediction accounted for 399 empty truck cycles and all 798 extra events. Both engines agreed on 109424 events. | 661 | 809.371 |

The two entries for v45 follow the first and repeat assessments. Trial outcomes include failures. Some optional features have separate manual-intervention accounting. None of the pilot effect sizes are claims about an independent population.

## Source history

The named commit includes the local evidence log. The review identifies the earlier source commit used to create the code ZIP. Code and result hashes were checked against retained archives. A later handoff update may advance a branch without changing that evidence.

| Release | Local branch | Evidence commit | S1 computation |
|---|---|---|---|
| v33 | `p3-rack-arms` | `8b54e94e51a348b5345207e41896200f7c7ea460` | `cfa28985e4fcbab81` |
| v34 | `p3-islands-view` | `ea4b0034155ef279f8d0808177528289b4fffe4c` | `c88a3a1fbae98a906` |
| v35 | `p3-gate3` | `69af04025b092a2e151b7599eed6b19be333020c` | `c565a04d813e4c9c8` |
| v36 | `p3-heavy` | `9d2a4c08a9a57fcd448d11dfe9dd3f0e4521ddbd` | `cade10f6ceea1478a` |
| v37 | `p3-oversize` | `acce82fc20ed4a526394a9cc68d052a22c64f077` | `c9c2a3a112ac0bbdf` |
| v38 | `p4-priority` | `2df22571fb8ab9e7698bf383a555d6249dbfe53a` | `cc522a9c54b400efe` |
| v39 | `p4-express-cart` | `953dbc8742e8d9c2e58ab281b08b502abf932bc4` | `ca4e23f21a634c13b` |
| v40 | `p4-order-change` | `6da443a43da19c4e7c95846a94c74cbbf6901c07` | `c12e6e7490d559b38` |
| v41 | `p4-faults` | `e4399f72f385e0364370b85521fe9841990ebe72` | `c2eb2c274e11313bc` |
| v42 | `p4-charging` | `9df5e09c69ebaf5de1c241e7613b011e9e414f3e` | `c3e733fb0ba5aa46c` |
| v43 | `p4-supply-order` | `6ba8b83e799cb52d0bcaba623b3867a8503f93f4` | `cfa7bc7058f5fb694` |
| v44 | `p4-stall-search` | `23529809857eb62624a561aaf616cb9c3a7b3086` | `caade1c165cdf0b11` |
| v45 | `p4-gate4` | `3dab8348f6173253e69d66b0a936c5054b3a4c1f` | `c0ff69431c3a75c6e` / `c359e84a4e17ff2c8` |
| v46 | `p5-cell-experiments` | `32124e1c09ad635f9ac138d1af35b1e2d2dba58e` | `c989b16108d83b9f6` |
| v47 | `p5-flow-experiments` | `4a202f77e35d0cb21a04417b72d765ce34cd4867` | `c5b8e1d84291b1f75` |
| v48 | `p5-simulink-flow` | `9dd83fa31f2f167f8d1d90b7ebd599c9123fed9f` | `c23c0c1f7294d0d05` |
| v49 | `p5-weak-spots` | `bc305e84853e7f133ad20bab0c36ab74079938e5` | `c5abe9886226db574` |
| v50 | `p5-figures` | `ab54860dd636b664d3d7d0857e22256d7b4d7a41` | `c7972c95842cb87b7` |
| v51 | `v0-actions` | `aef4f9eaad1110099e52557e9e1364933f2bbeb8` | `c10b7f7399616d795` |
| v52 | `p6-release-prep` | `7d5948de4a5654f0c3de86b1e06de887cf8db547` | `c8e94010f9d972f7d` |
| v53 | `p4-stall-expanded` | `3a52ab7dbb8441dbe601e60528717a0b0f9b5c14` | `caa2bb04c90027501` |
| v54 | `p3-outbound-study` | `438615c594dc05a0e0ef077172c9f8e8195e2ac8` | `c4b277ab70d6426a6` |
| v55 | `p3-inbound-study` | `14cb9e7ac4744c849daf0a1891cc461c62aa298d` | `ce523272e2ed181b6` |
| v57 | `p5-capacity-pilot` | `31b57988820035188ae09603264a1ff5a7085180` | `c049d1e39bfe1459c` |
| v58 | `p6-warehouse-3d` | `a7fe11ecc9e6e9a49d02049faac09dca936c464a` | `c732e11c466fabf17` |
| v59 | `p6-profile` | `8b404a1a6d3a6fd6d312cf061cf49775714a487a` | `c932f7ada1e09e4e7` |
| v60 | `p6-properties` | `8af5e9a5f20290f422fc22dbf8a1fa233e0eba8f` | `c098112ea3e645c30` |

## Supplemental archive receipts

| Release | Code SHA-256 | S1 result SHA-256 | Commands with exit zero |
|---|---|---|---:|
| v53 | `d8394ca926ad33915bcd70d9964fe80493c9a6c7debc48d0129af513a036a022` | `57bdf9ad6b914a0c78a7720071efc4c3df2f4a06981954919403815da7d36b43` | 66 |
| v54 | `b6693fd57ad4bbe1820e958e91deaf730f54f53d4fe83a0e17ba14c00d03c445` | `8652fa9b65e2f1c60ad578aea1dc0d144c759a82f92ead1bf9eff537579d3a9d` | 66 |
| v55 | `588352ba9192cd8b967369437b978446d0145b8b7902d9b9055c2a250856f9c8` | `02be460d73a606aba161b49c48d4526e197e2a1d05d83433d586351cd3319382` | 66 |
| v57 | `174f2ac76ffe38de2b45091498a1e7d6a06a66fee2646f7d35f1e4ca765f3419` | `3049706e7a3c2e01943cf0e9b71be8356a7e88d2924d2fa64cf8f9141c7107b6` | 68 |
| v58 | `805496c155f103dc3f974103b0926d57cde2e5c467a65b29ee582ee0161aef0a` | `b84f96b54cfd5dff4f3a85dcfbf93ff901986998bb1a952406d8af58349db672` | 70 |
| v59 | `dc9c4a752bd14f0c62ed0ddd7bdc99cc58186365cf69a0347e451142cea75856` | `3a025538d183af9560f1dfc0d00687840bdc3c3f77e1b78efb5be3d02b70b8be` | 71 |
| v60 | `2b3b73c8c815b390436df366d50304baa7197afb33786f4bbd7b22b6f2753a53` | `2fc45d5d135726dbb9b25cfb9d1795e5c0676732016cc661b914967d112fc676` | 72 |

## Items for independent review

The middle column gives all lines marked REVIEW in [the decision record](decisions.md) at this handoff, or marks context when there was no such flag. Read the full decisions there. Relative links in earlier reviews were adjusted when they were [archived](history/index.md). The pointer for the locked v49 report is retained.

| Release | Decision lines | Check before accepting |
|---|---|---|
| v33 | Context | Use simulated side-grip limits only. Preserve the prescribed 42 s service time, nominal payload and clearance assumptions. |
| v34 | Context | The overhead film reconstructs the ledger. The rack cutaway uses twice the model speed. These are separate views. |
| v35 | REVIEW, 17 | The exclusion of ranks 121 through 200 deferred two historical comparisons. Both were completed at v37. Keep the original gate archive. |
| v36 | REVIEW, 23 | The payload and support checks do not certify reach, link collisions or dynamic safety. The same two historical comparisons were deferred and completed at v37. |
| v37 | REVIEW, 25, 26 | Review the 500 mm dock reach, the permitted vehicle center and the off-aisle stands separately from the corridor clearance. |
| v38 | REVIEW, 32 | Confirm the mixed-class order on the last heavy-capable lane and the unchanged all-normal behavior. |
| v39 | REVIEW, 38, 40, 43, 44 | Check intake eligibility, the point of commitment, bypassed label checks, parking reservations and the compressed arrival schedule. |
| v40 | REVIEW, 50, 51 | Inspect committed lifts, the IN-1 restriction, priority edits and the separation of internal withdrawal from an actual recall. |
| v41 | REVIEW, 55, 56, 57, 58, 59 | Confirm when a vehicle is permanently removed, the last carrier anchor, U2 custody and the manual rack and interrupted sort records. |
| v42 | REVIEW, 64, 65 | Check emergency charging precedence, an already-low vehicle leaving home and pre-pick reservation persistence. |
| v43 | REVIEW, 70, 71, 73 | The predictor cannot see future outages. A signed gap against a fixed permutation does not establish global optimality of an adaptive policy. |
| v44 | REVIEW, 76, 79, 81, 82, 83 | Inspect reciprocal reassignment, active waiting, the counterexample to immediate feed space, label closure and E1 ownership. Finite search gives no universal guarantee. |
| v45 | REVIEW, 85, 87, 94, 97, 99 | Review screening and shipment accounting, the alternate scan interpretation, the sealed manifests and rounding at the stop position. The repeat cannot serve as an unseen test. |
| v46 | REVIEW, 106 | Keep the initial S13 result with 47 of 50 cases. Rebuild needed 224 handoffs. Strict restoration used its fallback 238 times. Do not compare partial motion as if it were finished work. |
| v47 | REVIEW, 114, 120, 122, 127 | Review K1 through K7, matched recall windows, the hidden service deadline, all four staff transfers and partial-run receipt reuse. Separate pre-arrival waiting from retrieval motion. |
| v48 | REVIEW, 129, 130 | Inspect full straight reservations, turns, delayed departures and the static seeded offset. There were 2,400 repeated pair samples under 100 mm. This does not certify real equipment. |
| v49 | REVIEW, 138, 139, 140, 147, 148 | Only 32 alerts delayed an ordinary shipment. Thirteen had identical last departures and four had none. Review the earlier physical withdrawals, the duration clock and deletion controls. AI has no runtime role. |
| v50 | REVIEW, 151, 152, 159 | The owner selected BCa in v67 while the reserved orders remained unseen. E2 uses the loose realized B1 limit, E3 ten warehouse means, E4 only 22 lower-tier pairs with automated completion. Twenty-seven partial rebuilds do not measure staff time. |
| v51 | REVIEW, 161, 162, 164, 165 | Version 66 supersedes the two URL gaps and the original artifact estimate. Review personal metadata, third-party rights, public eligibility, pinned actions and resource limits before deployment. No Linux run. |
| v52 | REVIEW, 170, 171, 183 | Use companion help for locked headers. Review the original vehicle custody display and the exact handoff seconds 187 and 213. The earlier takes and all diagnostic records are retained. Check the historical input and image rights before distribution. |
| v53 | REVIEW, 186, 190, 191, 194, 200, 202 | Review the placement cancellation, four-second E1 return convention, dependent change seeds and optional geometric tables. Do not treat the 230,000 attempts as independent trials. |
| v54 | REVIEW, 206, 207 | Choose a mechanism only after checking the rear strip, centring, pallet exchange, reach at low height and the heavier third lane. Preserve the feed claim during any future transfer. |
| v55 | REVIEW, 210, 211 | Confirm mount and deck heights, pitch, permissible carton centres, handling at the low corners and actual large-arm data. No hardware or rate is authorized. |
| v56 | Context | Obtain the specified dimension file before any Island 8 clearance or duration test. No UR20 substitution. |
| v57 | REVIEW, 213 | Check fixed supply, one draw per group, the 300, 300 and 250 paired comparisons, and the missed truck in group seven. These pilot findings do not prescribe a layout. |
| v58 | REVIEW, 221 | Check the schematic terminal transfers and the pending recall at the end. The 1080 frame samples do not establish continuous clearance. |
| v59 | Context | Review the three cursors and time-dependent fields. The reported speedup concerns the projection workload. The gate archives still use their earlier source identifiers. |
| v60 | Context | Keep the literal failures visible. Distinguish changing labels from changing the packing or input tie order. A used third address changed the shelving time by nine seconds in the negative control. |

## Limitations and owner decisions

1. Preserve the approved BCa convention. Inspect the [analysis plan](analysis_plan.md), the sensitivity to skew and the incomplete repair comparisons. The final run remains disabled and needs its own scope and authorization.
2. Have an independent reviewer inspect the exception accounting, stop positions, cancellation rules and physical assumptions. In particular, the interpretation that deducts only order edits fails B16, B19 and B20 in both assessments. Do not overwrite the original evaluation.
3. Check the Statistics and Machine Learning Toolbox and the intended execution environment. The missing function blocked the full environment test. The Linux comparison, hosted job limits, runtime licenses and any course or contest eligibility are unverified.
4. Review [external sources](third_party.md), product terms, generated media, derived data and documentation rights. The project uses MIT. Version 66 supplies the data address and rebuilds E7 histories in the job. Version 68 pairs the templates with the active manual workflows.
5. Decide how to handle the six historical commits with private mail metadata and the separate non-domain alias. A clean current tree cannot resolve history. Keep any future replacement or publication decision separate from local verification.
6. The local movies are unedited source material. The timing movie is based on previously recorded movements, unlike the synthetic rehearsal. Confirm the right to distribute those projections. Review the older side-aisle overlay before reusing it. No automatic claim of real-world safety, performance or absence of deadlock follows from a simulated test.
7. The original planning documents, real order file, private evidence bundles and decoded-frame sheets remain outside the source archive. The available [quick start](walkthrough.md) requires none of them. Replaying the complete historical acceptance list requires the corresponding private inputs.

## How to interpret the supplemental work

- **Progress search.** The v53 census contains 202,000 base inputs and 28,000 directed attempts. The directed search can return to a previously observed input. There were 227,228 distinct records when counting seed and case index. Four interrupted placements reached the horizon. On the fifth case Python found an empty return route and MATLAB was observed through second 270 only. The corrected implementations completed the original and reduced cases. The [search report](../results/p4_stall_extended.md) retains both the failures and the limits of this finite test.
- **Station choice.** Compare the [outbound transfer options](outbound_station_study.md) and [inbound mount and belt alternatives](inbound_station_study.md). Select a transfer mechanism and settle the mount and deck heights, clearances, centre tolerances and interruption logic before changing any operating time. These are geometric calculations under stated assumptions. Neither a layout change nor an equipment safety determination has been made.
- **Capacity pilot.** The [chart](../results/capacity_pilot.svg) and [table](../results/capacity_pilot.csv) show paired changes on tuning orders only. Check the fleet and feed restrictions and the missed departure in the seventh group. Departure time changes in steps. A faster arm need not advance a truck.
- **Film.** The [3D source guide](warehouse_orbit.md) describes the retained 36 s silent clip under `out/video_v58/warehouse_orbit.mp4` and its synthetic input. The local contact sheet is `out/video_v58/decoded.png`. The terminal handoffs are illustrations. No model result was revised to improve the picture.
- **Replay.** The [timing protocol](scene_profile.md) measures projection separately from simulation. The addition of a local occupancy cache changes the current S9, S10 and S18 source labels. All original archives keep their own labels. Preserve the two Gate 4 outcomes.
- **Properties.** Recheck the [paired transformations](warehouse_properties.md) under the exact stated preconditions. The time-shift claim failed literally on all 200 cases. A prediction that accounts for 399 empty truck cycles recovered every additional event and serial. The spare address must stay unused. The active-address counterexample changes shelving by nine seconds.

## Remaining candidate work

| Release | Topic | Status | Remaining work |
|---|---|---|---|
| v56 | Island 8 heavy arm | skipped | The required m710ic_dimensions.json was absent. The 55 path clearances and the comparison with 42 s remain unverified. |

## Local audit trail

The local audit reconciled 27 implemented releases from v33 through v60. The separately retained v45 repeat brings the count to 28 primary S1 receipts. In all, 16,619 source file entries across 28 code ZIPs were matched to Git objects and 39 stage receipts were linked to those snapshots. The earlier failed attempts and extra checks remain in the local review queue. The main receipt ledger excludes the additional rehearsals. The recorded digest is `7ec3d1a445b124b81c5edf8b24f7d185633c8c85036f6e24442ed0bed0159628`. The ledger is available locally under `out/autopilot/complete-warehouse-receipts.json`.

The v60 test package was built at `c59d1c1eead96fceec58fad536eefc34b8fa037d`. The [review](review_v60.md) and this handoff describe checks performed after that build. For the latest evidence read the current checkout. The immutable code ZIP contains the documentation as it stood at testing time. Rebuilding from this later checkout should not replace that ZIP.

The final offline rehearsal ran from 09:28 to 09:53 JST in a clean local checkout of that exact source. Its archive was byte-identical. It recovered eight historical source snapshots and five recorded outcomes. Both MATLAB runs passed 661 registered tests while the environment probe remained incomplete. An additional source-only extraction checked the four synthetic examples, including Simulink, and all 409 API entries. The checks required no remote service.

Two early v53 unit checks created auto-cleaned temporary directories in the operating system temporary area. Their test setup was corrected to require the project output directory. No historical evidence or application configuration was removed. The latest machine-specific notes and retained counterexamples are listed in `out/autopilot/review_queue.md`.
