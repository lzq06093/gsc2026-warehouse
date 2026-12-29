# Warehouse simulation handoff

Dates and clocks use JST (UTC+9). The tables cover the v33 starting point and the continuous work from v34. Everything reported here was run locally. No publication, upload, public CI, registration, license choice, external review of the new commits or final evaluation is implied.

## Start with the evidence

- Run the [four synthetic examples](walkthrough.md) first. The [reading guide](index.md) leads to each decision, including adverse results. All examples run without private orders.
- All counted MATLAB tests passed in the listed runs on R2025a. The separate statistics probe could not find normcdf. Each S1 stage ended in ERROR with local_dev_check true and s1_complete false. The count column gives completed tests, not the status of S1. A complete environment check and formal verification are outstanding.
- Gate 3 qualified locally. The first Gate 4 assessment failed. Its repeat used the same 80 observed orders and a changed handling rule. It qualified locally under the stated accounting convention. It is a repeat on seen data. Gate 2 also has separate failed and qualified assessments. Keep both versions of each.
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
| [v51](history/review_v51.md) | Manual verification preparation | The clean clone ran 48 commands, including 356 Python and 601 MATLAB checks. Five archived decisions were recovered. All 81 worker and join rosters agreed. Six templates remain inactive. | 601 | 804.74 |
| [v52](review_v52.md) | Local release walkthrough | All four synthetic examples ran in 31.094 s on a clean project. After fixing the presentation clock, 200 legacy cases, 1000 synthetic pairs, 9000 sampled observations and the 5040-frame floor grid agreed. Six silent source clips contain 7555 frames. All 614 registered tests passed locally. | 614 | 781.841 |

The two entries for v45 follow the first and repeat assessments. Trial outcomes include failures. Some optional features have separate manual-intervention accounting. None of the pilot effect sizes are claims about an independent population.

## Source history

Each evidence commit includes the local log. The v52 row identifies its tested source until the last handoff update. The review identifies the earlier source commit used to create the code ZIP. Code and result hashes were checked against retained archives. A later handoff update may advance a branch without changing that evidence.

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
| v52 | `p6-release-prep` | Source `8dc750ecaf55a5a930bc4d98b27261ed0f1c41b0`, then see the [v52 review](review_v52.md) | `c8e94010f9d972f7d` |

## Items for independent review

The middle column gives all lines marked REVIEW in [the decision record](decisions.md) at v52, or marks context when there was no such flag. Read the full decisions there. Relative links in earlier reviews were adjusted when they were [archived](history/index.md). The pointer for the locked v49 report is retained.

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
| v50 | REVIEW, 151, 152, 159 | Resolve the prespecified interval before seeing reserved orders. E2 uses the loose realized B1 limit, E3 ten warehouse means, E4 only 22 lower-tier pairs with automated completion. Twenty-seven partial rebuilds do not measure staff time. |
| v51 | REVIEW, 161, 162, 164, 165 | Keep both missing URLs and all deployments blocked. Review six commits with private mail metadata, a separate alias, rights to the E7 projections, action tags, public eligibility, disk and estimated 127 MB of artifacts. No Linux run. |
| v52 | REVIEW, 170, 171, 183 | Use companion help for locked headers. Review the original vehicle custody display and the exact handoff seconds 187 and 213. The earlier takes and all diagnostic records are retained. Check the historical input and image rights before distribution. |

## Limitations and owner decisions

1. Choose the interval convention before any decision to use reserved data. Inspect the [analysis plan](analysis_plan.md), the sensitivity to skew and the incomplete repair comparisons. The final run remains disabled and needs its own scope and authorization.
2. Have an independent reviewer inspect the exception accounting, stop positions, cancellation rules and physical assumptions. In particular, the alternative interpretation that deducts only order edits fails three repeat scenarios. Do not overwrite the original evaluation.
3. Check the Statistics and Machine Learning Toolbox and the intended execution environment. The missing function blocked the full environment test. The Linux comparison, hosted job limits, runtime licenses and any course or contest eligibility are unverified.
4. Review [external sources](third_party.md), product terms, generated media, derived data and documentation rights. Choose a project license separately. Both missing distribution links remain unresolved. The templates under ci remain inactive.
5. Decide how to handle the six historical commits with private mail metadata and the separate non-domain alias. A clean current tree cannot resolve history. Keep any future replacement or publication decision separate from local verification.
6. The local movies are unedited source material. The timing movie is based on previously recorded movements, unlike the synthetic rehearsal. Confirm the right to distribute those projections. Review the older side-aisle overlay before reusing it. No automatic claim of real-world safety, performance or absence of deadlock follows from a simulated test.
7. The original planning documents, real order file, private evidence bundles and decoded-frame sheets remain outside the source archive. The available [quick start](walkthrough.md) requires none of them. Replaying the complete historical acceptance list requires the corresponding private inputs.
