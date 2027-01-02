# Pallet experiments | pilot only

## Scope and inputs

S11, S12 and S13 each use exactly 50 tuning checkpoints. All numeric results, files and timing extrapolations are pilot observations. These experiments do not supply a final estimate or a claim of superiority. No plot is generated here. The [original record](history/review_v46.md) covers the three-policy pilot. The [v62 review](review_v62.md) covers the four-policy rerun. The [v63 review](review_v63.md) covers the E2 extension. Its separate Gate 1 calculations are exploratory. The [v64 review](review_v64.md) covers the current S13 pilot and the all-request comparison.

Use the frozen settings from v16 without adjusting the methods. The launcher authenticates the v16 S5 archive and its ordered tuning keys with the frozen digests. It checks the original file checksum, decodes the objects under those 50 keys only and passes the MATLAB pilots an independently pinned numeric manifest. Carton sequence, dimensions, mass and equality of product labels are preserved. The actual identifiers are not included. No experiment stage receives the source file or a gate or final-group reader.

A future authorized checkout can access the reserved group only through `rap.finalOrders(count,permit)`. The expected experiment is a scalar string. The separate local approval would contain approvedJst as an ISO date, commit as the full current lower-case Git ID, experiment and orderCount. Require 500, an approval date no later than the run, and a February 2027 JST run. The three current stage constructors accept only the string tuning. No approval is included or created. Missing, malformed, mismatched or unverifiable approval fails before opening the source. Verify a clean checkout for any future authorization. The reader checks the checked-out revision, not uncommitted differences. A packaged copy without repository metadata cannot establish approval. The positive final data path was not run.

## E1. Does the expected relocation formula charge shared blockers once?

Use the v24 loose M1R selection at three percent, including B0 in each five-way choice. Retain the layout at all four synthetic mean rates (1, 3, 5 and 10 percent). Assign high-risk members by the original rank and the approved P1 allocator. The indicator for carton j is one when j is not requested and at least one of the boxes under it in the transitive blocking graph is requested. The formula sums the corresponding independent event probabilities. For pairs, add the lower carton's request probability once per ordered graph edge. This counts coincident requests and multiple lower causes separately.

Exhaust all joint subsets for each pallet with at most 12 cartons, plus 500 synthetic stacks distributed ten per checkpoint. Count non-requested blockers in the union. Require absolute error at most 1e-12. The control number cycles sizes 1 through 12, lane counts 1 through 4 and the four rates. High-risk ordinal is 5000 plus control number. Slight horizontal offsets exercise support through several layers.

For every pallet, use 100000 draws from the same underlying stream as seededOrder. Discard 1000 words. Divide each difference modulo 4294967087 by 4294967088. Use seed 202746000 + 100 times the order rank + the pallet number. Draw a column of replicates per carton. Compare draw strictly below probability. Reuse the matrix between rates. Report mean plus or minus 1.959963984540054 sample standard errors. A miss is recorded, never rejected or hidden. The interval is a normal approximation for a sample mean. Shared draws make the four estimates dependent.

In the product scenario, all members of the same product on one pallet use the first member's uniform column and the group's mean probability. This preserves expected recalled count. Report differences against both the original and matched-marginal independent formulas. The extra matched-marginal control separates the changed probability assignment from within-product dependence.

Related background is restricted to the project bibliography's confirmed entries. [25] Galle et al. (2018), The Stochastic Container Relocation Problem, Transportation Science 52(5), DOI 10.1287/trsc.2018.0828. [26] Wang, Tang and Zhang (2023), Inventory stacking with partial information, IJPR 62(1-2), DOI 10.1080/00207543.2023.2219768. [30] Bonet Filella, Trivella and Corman (2023), Modeling soft unloading constraints in the multi-drop container loading problem, EJOR 308(1), 336-352, DOI 10.1016/j.ejor.2022.10.033. The paired charge and joint sampling here are project comparisons. No paper is claimed to use these exact definitions.

## E2. Can fewer unrelated cartons be moved within the same pallet budget?

Recompute all 17 frozen choices at each of the four rates. Reuse geometry only when the score cannot depend on the probabilities. Repeat the cost calculation at the new rate. The external cap is B0, B0 plus one, B0 minus one or unlimited. The finite comparisons use the gate-one B1 actual count for M1 and M1R. B0, B1 and B2 use the requested cap. An unlimited budget is represented by one pallet per carton. If no candidate fits, select among those using the fewest pallets and report the miss. Compare against both the requested and effective limits.

Within a family include B0 first, then the four frozen IDs in their approved order. Prefer minimum ERC, then fewest pallets among options within 1e-9 of the minimum, then earliest configuration. The frontier contains the minimum observed ERC at each distinct count, including B0. It is not an optimum over untested placements. Measure per-pallet fill against the full volume from the project configuration. Stratify by mean B0 fill, with the 17th and 34th sorted tuning entries 0.42781458333333333 and 0.4507847222222222, inclusive on the lower side. Report changes relative to B1 by stratum and cap. These thresholds are fixed before the pilot comparison.

## E4. How should non-recalled cartons be replaced?

Use the same three-percent loose M1R plan as E1. Apply the v24 payload eligibility rule before choosing. Draw at most one case per order for each of the three v24 tiers, two distinct cartons, three distinct cartons and a complete product group with at least two members on one pallet. Floor cartons without blockers do not count as upper. Iterate pallets and placement sequence in order. Select the first permuted candidate using 202746500 + 100 times rank + class (1 through 6 in the stated order). For pairs and triples select the deck first, then the permutation prefix with seed incremented by 20. Preserve unavailable classes.

Every method starts independently from the same pallet and request set. Count one move per transported carton including shifts and extractions. Record swaps and one terminal handoff separately. A partial trajectory ending in handoff is not a completed automated repair. Use the checked motion planner. Apply cellTiming rest-to-rest triangular or trapezoidal profiles to nonzero joint and line segments plus grip and release. Include empty returns to home. Exclude unavailable manual time, trailer exchanges, sensor lag and fault delays. The minimum stability margin is the smallest signed center clearance to an inherited support polygon edge in mm, over initial and deposited boxes on all working surfaces. A top-only lift cannot reduce a remaining carton's support.

- Rebuild unloads in reverse packing order onto the two station buffers, sending requested cartons directly to returns. Use B0 on survivors, retaining original ordinal ties. Try at most the first eight safe storage destinations per move. Shift clear covers in reverse storage order while protecting the source. A new deck requires a return to home.
- RebuildAmple is the deliberately optimistic fourth method added after observing the pilot. It follows the same reverse unload, return targets, B0 refill, first eight feasible buffer poses, planner, limits, timing and homing. After a successful deposit the carton leaves the work surface at zero additional time. Its exact pose and orientation remain attached to its identity. It contributes neither mass nor obstacles to later motions. Present only the next required survivor at its own recorded pose. There are no shifts. An empty table does not guarantee a safe grasp or route and all failed moves still cause a recorded handoff.
- RebuildFree uses that same ideal storage and motion model. It can try another exposed carton on unload or another ready B0 destination on refill. The [flexible rebuild](#flexible-rebuild-and-move-bound) section defines the order and the independent movement comparison.
- Restore attempts a strict blocker-only repair with original poses. Preflight the survivor geometry before dispatch. Preserve the extraction prefix only if it contains exclusively ordinary blocker removals and requested extractions. Reverse the buffer order. If the geometry is unstable or the strict path unavailable, use the local plan from the common initial state. Flag 1 for stability or 2 for access. Do not charge planning previews as physical moves.
- Local is the current runRecall policy, including its access moves, exchanges and handoffs.

The separate removal study deletes only the target on every pallet regardless of lift accessibility. Ask safetyGate to check the remaining deck as a load, and forceBalance to check vertical static equilibrium. An empty remainder is stable and is checked with the gate's empty-deck predicate. Log blocked vertical access separately. List every disagreement with the force residual. A geometric support test and a global static equilibrium test impose different conditions.

The independent reference checks all E1 and E2 tuning outputs. For E4 independently select 100 available paired cases and 100 single removals with seeds 20274681 and 20274682 before motion calculation. Rebuild the former using the independent motion reference and the latter with exact rational contact equilibrium. Replay inventory, stability, timing and completed requests on every trajectory. Reject mismatched discrete records, E1 or E2 errors exceeding 1e-12 or motion differences over 1e-7. These pilots cannot certify the physical station.

## Files and reproduction

All CSVs have a pilot label, anonymized rank and MATLAB computation seconds. Each has 50 rows plus a header. Repeated times across rate files refer to the same order probe. Read the full precision values from the archived local JSON. CSV display uses up to 12 significant digits. The character | separates records and / separates numeric fields.

- `p5_e1_XX_pilot.csv` gives column ID, exhaustive count, order ERC, pair cost and batch mean. Per-pallet fields are pallet, percent, cartons, products, subset count, ERC, full enumeration (-1 if too large), pair cost, excess, independent sum, sum of squares, mean, lower and upper limits, covered, matched-marginal ERC, coupled sum, sum of squares, mean, lower and upper limits, then both differences.
- `p5_e2_XX_pilot.csv` gives baseline fill and group. Each method and cap contains the one-based frozen column, pallet count, ERC, B0 fallback, requested and effective caps, corresponding miss flags and individual fills. The frontier contains method index (B0, B1, B2, M1, M1R), count, lowest ERC and a representative column.
- `p5_e2_pool_XX_pilot.csv` retains those fields and adds M1RB and B1B2 at each cap. The last fields hold M1RSeconds, M1RBSeconds and firstTimed. The overall computeSeconds measures the longer checkpoint. The original frontier remains a description of the five earlier families.
- `p5_e4_pilot.csv` records all three policies for the six recall types. Requests give pallet then one-based member indices. Records contain moves, automated seconds, extra decks, manual handoffs, minimum margin and restore failure code. Discrepancies give the pallet, local index, order index, lift obstruction, safety result, equilibrium result and residual.
- `p5_e2_all_XX_pilot.csv` keeps the seven earlier choices, records new checkpoint and candidate times and adds M1RB2 and B1B2M1 for every cap. The three group labels follow the measured order. Each cell with a choice contains column, pallets, ERC, fallback flag, requested and effective caps, two overrun flags and per-pallet fills.
- `p5_e4_ample_pilot.csv` adds a rebuildAmple record per class, using the same fields. The final columns count available cases, paired completions of local with each rebuild and both rebuilds together, then handoffs of each policy per order. Its computation time belongs to the v62 four-policy S13 run. Reproduce the older fields against the original archive before writing the new file.
- `p5_e4_free_pilot.csv` preserves the old measurement columns and carries the v64 probe time. It adds flexible trials in summary form, all five policies' terminal stages and reasons, the original and requested counts, bound, charge, difference and coverage. See [the current pilot](#v64-tuning-results--pilot).
- `p5_cell_pilot.json` reports timing, projection, sampling coverage, capacity tradeoffs by fill, handoffs and receipt digests. S11 and S12 already evaluate four rates. Multiply measured probe work by ten for a linear 500-order projection. For E4 also show a conservative four-independent-run scenario. No final orders are needed for an estimate.

The extra independent coupling comparison, separate effective overrun, preflight reason codes and lift-obstruction flag are project design decisions. Any changes made after trials are recorded in the review. The three pilot filesets are local development evidence only.

## Hand checks for the pilot

1. E1, two cartons. The probabilities of a lower and an upper request are 0.1 and 0.2. The outcomes neither, upper only, both and lower only have probabilities 0.72, 0.18, 0.02 and 0.08. Only the last outcome requires an unrelated move. Enumeration and the formula both give 0.08. The pair charge is 0.10. If one product draw orders both cartons at once, there is no unrelated relocation.
2. E2, synthetic control 1. The only carton occupies 400 times 420 times 181 cubic mm. Divide by 1200 times 800 times 1500 to get fill 0.0211166666667. It needs one deck and has zero ERC at all rates. B0 minus one asks for zero decks, so every method misses that request. B1 realizes one. The paired M1 and M1R selections meet that effective one-deck limit. The first tied column is B0.
3. E4, repair control 2. Two 300 by 200 by 150 mm boxes are stacked. A lower-only request requires one buffer, one extraction and one placement, three transports. The original elevated pose has no support after extraction. Strict restore fails with code 1. The local replacement is centered 100 mm from the nearest edge of its rectangular support. No extra deck or manual handoff is needed. For the singleton variant, extraction leaves zero contacts, no supported weight requirement and zero residual. Both predicates accept the empty remainder.

Both implementations reproduce these controls. The numerical outcomes are synthetic checks.

## Observations on the 50 tuning orders | pilot

See the [machine-readable summary](../results/p5_cell_pilot.json) and per-order files in results. Counts and estimates below describe development runs. No inference about unseen orders is supported.

### Pilot E1

The 500 synthetic enumerations had maximum absolute error 3.8192e-14. Each rate used all 119 pallets with 36 exhaustive comparisons on pallets of up to 12 cartons. Mean costs and differences are unrelated moves per order. Pair excess and batch change subtract independent ERC. The matched change subtracts ERC with the product-adjusted marginals. Coverage counts pallets whose independent-sampling interval included the exact formula.

| Rate | ERC | Pair excess | Batch change | Matched change | Covered | Max enumeration error |
|---|---:|---:|---:|---:|---:|---:|
| 1% | 0.456233 | 0.013484 | -0.056265 | -0.081632 | 113/119 | 3.053e-16 |
| 3% | 1.291849 | 0.117302 | -0.145386 | -0.214895 | 115/119 | 7.772e-16 |
| 5% | 2.032984 | 0.315600 | -0.212039 | -0.318647 | 110/119 | 7.772e-16 |
| 10% | 3.523168 | 1.174001 | -0.303284 | -0.481890 | 114/119 | 9.992e-16 |

### Pilot E2

The two means use the B0 budget. The three stratum differences use M1R minus B1 in order of increasing B0 fill (17, 17, 16 orders). A negative difference indicates fewer expected unrelated moves. The final column uses the tighter B0 minus one requested budget for M1R. The records retain misses. See the full 80 combinations in the summary for counts, fallback, paired overruns and all other methods. These small groups do not establish a general effect of fill.

| Rate | B1 | M1R | Low difference | Middle difference | High difference | Tighter budget missed |
|---|---:|---:|---:|---:|---:|---:|
| 1% | 0.916576 | 0.968294 | -0.039313 | 0.060553 | 0.139051 | 100% |
| 3% | 2.546902 | 2.601336 | -0.118486 | -0.036972 | 0.335281 | 100% |
| 5% | 3.936681 | 3.890712 | -0.168822 | -0.471595 | 0.536791 | 100% |
| 10% | 6.547767 | 6.348085 | -0.555535 | -0.859822 | 0.879810 | 100% |

### Original three-policy E4 pilot

297 of 300 request slots were available. The counts for lower, middle, upper, pair, triple and product were 49, 49, 49, 50, 50, 50. Strict restore needed local fallback 238 times (232 for stability, 6 for access). Fallback can still finish automatically. Totals below include work before handoff and omit unknown manual effort. Fewer measured moves in an unfinished repair do not imply a better completed repair.

| Policy | Paired with local | Handoffs | Automatic | Moves | Modeled seconds | Extra decks | Minimum margin, mm | Stop phase and reason (v64 replay) |
|---|---:|---:|---:|---:|---:|---:|---:| --- |
| rebuild | 73 | 224 | 73 | 4607 | 69670.79 | 2 | 5.000 | refill/buffer=1 + refill/pick=5 + refill/place=7 + unload/buffer=71 + unload/pick=140 |
| restore | 297 | 0 | 297 | 4212 | 73009.34 | 27 | 5.000 | none |
| local | 297 | 0 | 297 | 4212 | 73009.34 | 27 | 5.000 | none |

Of 2357 individual deletions, 73 gave different geometric and static decisions. The [per-order file](../results/p5_e4_pilot.csv) names each discrepant position using anonymous indices. Initial verification used the two prespecified panels of 100. Supplemental checks after the singleton issue used the remaining 197 paired repairs and 2257 deletions. The original panel and method rules stayed fixed.

### Original machine time for planning | pilot

The first two stages include all four rates in each probe. E4 uses a single fixed geometry at three percent. The last column budgets four runs of that work if a future protocol calls for four independent layouts. All entries are seconds.

| Stage | Probe work, 50 | Wall, 50 | Projection, 500 | Projection, 500 at four rates |
|---|---:|---:|---:|---:|
| S11 | 77.039 | 94.277 | 770.4 | 770.4 |
| S12 | 175.052 | 196.060 | 1750.5 | 1750.5 |
| S13 | 2656.065 | 2680.782 | 26560.6 | 106242.6 |

Linear projection on this machine gives 8.08 hours with E4 at its current single rate and 30.21 hours with four E4 runs. Multiply only summed probe work by ten or forty. Startup, checkpoint overhead, independent recomputation, figures and possible manual time are excluded. Changes in machine load, search complexity and distribution of carton counts can dominate that extrapolation. The reserved sample was never read for this estimate.

### Supplemental checks after the pilot

The two policies restore and local produced identical traces on all 297 tuning trials. The 59 strict successes had no buffer, make-room or shift action. The other 238 used the documented fallback. The identical totals therefore do not demonstrate that the policies are interchangeable. For rebuild, 211 handoffs had no refill or shift, four had a shift without a refill and nine followed at least one refill. Manual work was unmeasured. The geometric test rejected all 73 cases on which the two stability judgments differed, while vertical static equilibrium was feasible.

Nine post-pilot synthetic bridges checked strict restoration away from the tuning cases. Each of three cartons weighs 5 kg and has depth 300 and height 150 mm, with zero rotation. Use a left base of width a in {100,180,250} at x=0 and a right base of width 400 at x=a. A cover 400 wide sits at x=a-d, z=150, with every y=0. Request the left base. For each a try d=80, then d=30. Finally try d=81 for each a. The right base then supports 320, 370 or 319 mm out of 400. The first two meet the inclusive 80 percent area requirement with the center inside. All six returned the cover to the original elevated pose and differed from local. Losing one additional mm from the 320 mm case forced fallback in all three trials. MATLAB and Python agreed on 27 deletions and 99 moves across all three methods. These synthetic checks did not change the pilot selections.

## E4 amendment after the pilot | v62 history

The two-table policy handed 224 of 297 available cases to staff. Only 73 could be compared automatically against local across the six classes. Failures include both obstructed grasps and finite storage. The v62 primary contrast compared local with rebuildAmple on a single lower-tier request and counted handoffs for both methods. The original two-table contrast remains visible as a reference. No final order informed this change.

The v62 S13 launcher staged only 50 authenticated tuning ranks. It enabled rebuildAmple explicitly. The earlier three-policy API is retained when the optional logical argument is omitted. Use `rap.repairExample(rows,ids,true)` for a synthetic comparison. Python independently prepares the same 100 cases with seed 20274681 before reading the new outcomes. It recomputes all four policies for the sample and checks custody and timing across the full panel. Every original method, initial deck, request and removal result is compared against the v46 archive. The former CSV remains unchanged.

For n cartons and r requests, any complete ample run must have n unloads and n - r placements. A complete two-table rebuild needs those same moves plus any shifts. A return home and a pallet exchange count separately. The report enumerates any violation of this ordering.

### Hand controls

1. Three 300 by 200 by 150 mm cartons, 5 kg each, stacked at one corner. Request the bottom carton. Transfer the top and middle cartons to the buffer in turn and send the bottom carton directly to returns. The same table pose is free for both deposits. B0 returns the middle and top cartons to the deck. Three unloads plus two placements give five transports. The home motion adds time and no transport.
2. With two such cartons and the same bottom request, one deposit, one extraction and one placement give three transports. Requesting both instead gives two extractions and no refill.
3. A single 40 kg carton exceeds the existing load check. It still needs one handoff with zero completed moves. Unlimited staging cannot remove that limit.

### Four-policy observations on the 50 tuning orders | pilot

The [four-policy CSV](../results/p5_e4_ample_pilot.csv) retains every available trial and the original [three-policy file](../results/p5_e4_pilot.csv) remains intact. Three of 300 request slots were unavailable. Each staff column counts handoffs on all available requests. A pair requires both named policies to finish automatically. The shared column requires all four policies to finish. The last four columns compare the transport counts of the two rebuilds on their own shared set.

| Request | Available | Local staff | Ample staff | Rebuild staff | Restore staff | Local and ample | Local and rebuild | Shared | Both rebuilds | Ample fewer | Equal | Ample more | Ample stops (v64 replay) | Rebuild stops (v64 replay) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:| --- | --- |
| Lower | 49 | 0 | 25 | 27 | 0 | 24 | 22 | 18 | 18 | 8 | 10 | 0 | refill/approach=4 + refill/place=2 + unload/pick=19 | refill/place=2 + unload/buffer=6 + unload/pick=19 |
| Middle | 49 | 0 | 30 | 43 | 0 | 19 | 6 | 5 | 5 | 3 | 2 | 0 | refill/approach=1 + refill/place=3 + unload/pick=26 | refill/pick=2 + refill/place=1 + unload/buffer=14 + unload/pick=26 |
| Upper | 49 | 0 | 25 | 35 | 0 | 24 | 14 | 10 | 10 | 3 | 7 | 0 | refill/approach=4 + refill/place=3 + unload/pick=18 | refill/buffer=1 + refill/pick=2 + refill/place=2 + unload/buffer=12 + unload/pick=18 |
| Pair | 50 | 0 | 29 | 40 | 0 | 21 | 10 | 8 | 8 | 1 | 7 | 0 | refill/approach=2 + refill/place=1 + unload/pick=26 | refill/place=1 + unload/buffer=13 + unload/pick=26 |
| Triple | 50 | 0 | 30 | 41 | 0 | 20 | 9 | 8 | 8 | 0 | 8 | 0 | refill/approach=1 + refill/place=3 + unload/pick=26 | refill/place=1 + unload/buffer=14 + unload/pick=26 |
| Batch | 50 | 0 | 29 | 38 | 0 | 21 | 12 | 11 | 11 | 1 | 10 | 0 | refill/approach=1 + refill/place=3 + unload/pick=25 | refill/pick=1 + unload/buffer=12 + unload/pick=25 |
| All | 297 | 0 | 168 | 224 | 0 | 129 | 73 | 60 | 60 | 16 | 44 | 0 | refill/approach=13 + refill/place=15 + unload/pick=140 | refill/buffer=1 + refill/pick=5 + refill/place=7 + unload/buffer=71 + unload/pick=140 |

Across the 60 automatically completed rebuild pairs the ample policy never made more transports. The comparison excludes any handoff by either rebuild. Neither the counts nor the time observations include staff completion time. The stored movements before a handoff are preserved. The 16 cases with fewer moves saved 39 transports in total.

The completed sets overlap only partly. Across all request types the ample policy alone completed 69, the two-table policy alone completed 13 and both handed off 155. All 13 losses for the ample policy occurred after unloading and before refill was complete. Its repeated use of a free table position changes the resulting motion. The v64 readback of the original 168 ample interruptions identified 140 unload refusals at pick. Taller neighbors obstructed the grasp of the prescribed next carton. The 28 refill interruptions comprised 15 place and 13 approach refusals. The fixed sequence could not try another carton. The reviewer also reported no reduction in handoffs when trying up to 300 additional poses on a 50 mm grid on the empty tables. That sensitivity check came from the brief and was not repeated here. Among lower requests the two comparisons shared 18 cases and included six and four additional cases respectively.

### Matched lower-tier times | pilot

Local minus the named baseline, in seconds. A negative value favors local. Faster, tied and slower refer to the observed automated times of local. Each interval uses 10,000 paired resamples at nominal 95% coverage. BCa is the primary interval method for future comparisons. The two-table row is a descriptive reference.

| Baseline | Available | Paired | Local staff | Baseline staff | Mean | Median | Faster | Tied | Slower | Percentile | BCa | Studentized | Local stops | Baseline stops (v64 replay) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---|
| rebuildAmple (v62 primary) | 49 | 24 | 0 | 25 | -353.50 | -386.67 | 24 | 0 | 0 | [-392.45, -311.84] | [-390.32, -308.94] | [-392.66, -302.56] | none | refill/approach=4 + refill/place=2 + unload/pick=19 |
| rebuild (reference) | 49 | 22 | 0 | 27 | -389.20 | -431.13 | 22 | 0 | 0 | [-442.32, -329.75] | [-439.02, -325.16] | [-444.67, -318.27] | none | refill/place=2 + unload/buffer=6 + unload/pick=19 |

The [analysis plan](analysis_plan.md) defines the populations separately. The v62 Figure 07 used 18 lower-tier requests for its four-policy bars. Its two lower-tier annotations used 24 and 22 pairs respectively. The additional storage service has no modeled delay or physical cost. Neither completed subset establishes a time advantage across failures or unseen orders.

The amended S13 calculation `cf54d53ee36e4a3eb` took 2620.770 s according to the local run receipt. The sum of the 50 recorded job durations was 2601.716 s. Retain the earlier v46 planning times as historical measurements. The independent 100-pair sample included all four policies. The old three-policy trajectories, selections, discrete stability decisions and reported metrics matched exactly. See the residual check below.

### Force residual replay | pilot

All 2,357 deletion identities and decisions agreed. The first report stopped because the last bits of 19 force residuals differed, on the first deck at tuning rank 28. The maximum absolute difference was 5.70e-17. MATLAB R2025a reproduced the full v46 vector at 16 computation threads and the v62 vector at eight. This isolated calculation calls no repair policy. A separate exact rational force solver agreed on all 59 removals from this deck. The automated comparison requires identical discrete records and original movements. If residual vectors differ, each must match its own separate calculation in binary64, and each differing deletion is checked with the independent support and exact equilibrium tests. The original 1e-7 balance criterion is unchanged. The old CSV reconstructs byte for byte with its original computation times.

### Local reproduction

Use the archived v62 computation source for S1 and S13 and the subsequent v62 reporting revision for readback. Reuse the existing S13 ZIP. The historical job in the manual workflow retains the earlier v46 S13 source and time budget.

1. On fresh output, run `python -B tools/reference_ample.py --export out/autopilot/v62-ample-reference` for the tuning-only controls. Reuse those files when available.
2. To reproduce the two private force receipts, use two isolated v62 copies of the reporting revision. Include the authenticated tuning manifest as `out/pilot_tuning.json` in each copy, from the S13 working directory. Supply the full v62 source and the frozen settings. Run `addpath('tools'), compare_ample('balance')` in each copy with the observed 16 and eight computation threads. The function checks the tuning digest and prints the thread count. Keep each resulting `balance.csv` in the sibling folder `out/autopilot/v62-ample-reference-balance` as `v46.csv` and `v62.csv` respectively. The independent receipts are required for this pair of archives.
3. Use `python -B tools/ample_report.py --compare out/autopilot/v62-ample-reference` to compare the saved CSV. The one-time `--write` option requires an absent destination. It never replaces a measured file.

## E2 extension after the original pilot

The owner approved two more selection rules on 2026-12-30 JST, after observing Gate 1 and the tuning pilot. Only E2 changes. Use `rap.budgetExperiment(order,rank,true)` for a synthetic comparison. The default two-argument form still returns the original record. The v63 S12 probe opted in explicitly. The complete table of 17 measured plans, selections for the original five rules, individual fill values, strata and original frontier remain in their prior fields.

The frozen catalog has B0 in column 1, four B1 entries in 2 through 5, B2 in 6 through 9, M1 in 10 through 13 and M1R in 14 through 17. M1RB uses columns 1 through 5 and 14 through 17, in order. B1B2 uses 1 through 9 in order. The three finite requests are B0, B0 plus one and B0 minus one. Find B1 using that request, then use its actual count as the shared limit. The unlimited pilot uses the carton count as a nonbinding upper limit.

The portfolio union contains both five-column families and shares their B0. At the effective limit, its minimum is the smaller eligible family minimum. Within 1e-9 of that minimum, prefer fewer pallets then the earlier column. A legacy minimum-pallet fallback over the limit is ineligible. Both new menus can always attain the selected B1 count, even if the requested budget itself was infeasible. The independent audit separately records requested and effective misses.

### Hand checks for selection

Use these three fabricated cost rows to isolate precedence and capacity. Their scores are abstract test values.

1. Give every layout two pallets and cost 9 except columns 2, 6 and 14 with costs 1, 0.5 and 2. At the loose request of three pallets, B1 uses two. The new risk portfolio chooses column 2 and the simple portfolio chooses 6. M1R alone chooses 14.
2. The common request permits three pallets. Column 2 fits on one pallet for 4. Columns 6 and 14 each need two at costs 1 and 0.25. All other plans need two at cost 9. The effective limit is one. Both new portfolios use column 2. The old M1R fallback misses this limit. Without a limit columns 14 and 6 win.
3. At a three-pallet request columns 2 and 3 use three with zero cost. Column 14 uses two at exactly 1e-9. All others cost 9. B1 uses column 2. The fewer pallets give column 14 the M1RB tie and B1B2 keeps column 2. Increasing the small cost by 1e-15 breaks the tie. These are cost-table controls, independent of physical layout generation.

### Hand checks from actual synthetic cartons

All cartons weigh 5 kg. At 3 percent and the loose cap, use these three synthetic order ranks. For rank 1 the only carton measures 300 by 240 by 100 mm. One pallet, no blocker and zero ERC make B0 first in both pools. Rank 2 has two 900 by 700 by 800 mm cartons. They cannot fit side by side on 1200 by 800 mm and their stacked height exceeds 1500 mm. Both portfolios use two pallets at zero ERC and select B0.

For rank 3 reduce both heights to 150 mm. The first carton has probability 2/35 and the second 1/350. With the first underneath, B0 incurs (2/35)(349/350) = 0.056979591837. Reverse the stack to pay (1/350)(33/35) = 0.002693877551. Both pools choose column 2 on one pallet. Column 14 has the same cost as column 2 but occurs later in the M1RB list.

### Historical comparison | exploratory

Reconstruct the four budgets directly from the 3400 rows of [Gate 1](../results/p1_gate_runs.csv). Its only recorded risk is 3 percent. No placement is recomputed. The largest count on each row group represents a nonbinding limit when comparing without a cap. The following differences are ERC per order on all 200 historical orders.

| Budget | Contrast | Mean | Lower | Tied | Higher |
|---|---|---:|---:|---:|---:|
| Loose | M1R minus B1 | -0.193939314872 | 172 | 0 | 28 |
| Loose | M1RB minus B1 | -0.450270022652 | 172 | 28 | 0 |
| Loose | B1B2 minus B1 | -0.000087219159 | 1 | 199 | 0 |
| Loose | M1RB minus B1B2 | -0.450182803493 | 172 | 28 | 0 |
| Tight | M1R minus B1 | -0.339314226821 | 129 | 44 | 27 |
| Tight | M1RB minus B1 | -0.682929999534 | 129 | 71 | 0 |
| Tight | B1B2 minus B1 | -0.751136203246 | 66 | 134 | 0 |
| Tight | M1RB minus B1B2 | +0.068206203712 | 129 | 26 | 45 |

The loose totals for B1, M1R, M1RB and B1B2 were 500, 481, 486 and 500 pallets. The tight totals were 404, 403, 403 and 404. The pooled simple rules had the lower mean under the tight request. See the [limitations](limitations.md) and [interval plan](analysis_plan.md) before interpreting these observations.

With the tight cap, M1RB saved 96.131 expected moves across 129 orders, or 0.745 per improvement. Its 45 higher costs added 109.772 expected moves, or 2.439 per loss. The 26 ties contributed zero. The larger losses left a net increase of 13.641 across all 200 orders. This explains how a majority of lower costs can coexist with a higher mean.

### Independent clocks and controls

The timer starts after assigning the rate and its unchanged risk classes. Independently run all five M1R candidates and all nine M1RB candidates without reusing geometry between groups. The five include B0. The nine additionally include B1. The group order alternates by rank and rate index. The data retain all 14 timed computations for each rate and check each against the full candidate table. The timers exclude selection and the shared preparation of the order. A standalone deployment of M1R would also need to establish the B1 limit.

Use `python -B tools/reference_pools.py --export out/autopilot/v63-pool-reference` in a fresh private location to reproduce the 50 independent references. The [review](review_v63.md) lists the command to compare both archives, reconstruct the original CSVs with their original clocks, and read back the four new files. Use the existing recorded S12 run. The one-time write option refuses an existing file.

### E2 portfolio estimates | pilot

One local S12 run used all 50 tuning orders and all four rates. The two primary rows are the loose 3 percent contrasts. Each uses matched orders, 10,000 resamples with seed 20275002 and a nominal 97.5% interval. Together they target nominal 95% family coverage. The [interval decision](analysis_plan.md#primary-interval) selects BCa and retains percentile and studentized bounds. The third row gives a descriptive effect by construction. It supplies no independent test of superiority.

| Difference in ERC per order | Role | Orders | Mean | Lower | Level | Percentile | BCa | Studentized |
|---|---|---:|---:|---:|---:|---|---|---|
| M1R minus B1 | primary | 50 | -0.134605610 | 44 | 97.5% | [-0.46295, +0.29353] | [-0.41508, +0.43009] | [-0.44522, +0.67701] |
| M1RB minus B1B2 | primary | 50 | -0.456982021 | 44 | 97.5% | [-0.56178, -0.36081] | [-0.57102, -0.36895] | [-0.57776, -0.36596] |
| M1RB minus B1 | descriptive | 50 | -0.456982021 | 44 | 95% | [-0.54843, -0.37245] | [-0.55763, -0.37841] | [-0.56234, -0.37676] |

For the first primary comparison the counts of lower, tied and higher ERC were 44, 0 and 6. For the matched nine-candidate comparison they were 44, 6 and 0. B1B2 selected the same plan as B1 on all 50 loose 3 percent orders. M1RB took the old M1R plan on 44 and the B1 plan on six. This explains why its two mean differences coincide in this condition. Their interval levels and interpretations still differ. At the tight limit the matched-count mean difference was +0.128430. B1B2 had the lower mean in this tight pilot as well. These samples informed the extension, so these estimates cannot validate it on unseen orders.

| Risk | Requested budget | Role | M1R minus B1 | M1RB minus B1B2 | M1RB minus B1 | Lower than B1 with M1RB |
|---|---|---|---:|---:|---:|---:|
| 1% | Tight | Exploratory | +0.051717 | +0.075742 | -0.130532 | 29 |
| 1% | Loose | Exploratory | -0.041059 | -0.158457 | -0.158457 | 44 |
| 1% | B0 minus one | Exploratory | +0.051717 | +0.075742 | -0.130532 | 29 |
| 1% | Unlimited | Exploratory | -0.202476 | -0.203318 | -0.203318 | 49 |
| 3% | Tight | Exploratory | +0.054434 | +0.128430 | -0.456482 | 31 |
| 3% | Loose | Two primary, one descriptive | -0.134606 | -0.456982 | -0.456982 | 44 |
| 3% | B0 minus one | Exploratory | +0.054434 | +0.128430 | -0.456482 | 31 |
| 3% | Unlimited | Exploratory | -0.567845 | -0.569596 | -0.569596 | 49 |
| 5% | Tight | Exploratory | -0.045969 | +0.204590 | -0.716428 | 31 |
| 5% | Loose | Exploratory | -0.361754 | -0.729399 | -0.729399 | 44 |
| 5% | B0 minus one | Exploratory | -0.045969 | +0.204590 | -0.716428 | 31 |
| 5% | Unlimited | Exploratory | -0.895941 | -0.897603 | -0.897603 | 49 |
| 10% | Tight | Exploratory | -0.199682 | +0.346704 | -1.266957 | 32 |
| 10% | Loose | Exploratory | -0.692826 | -1.204956 | -1.216506 | 46 |
| 10% | B0 minus one | Exploratory | -0.199682 | +0.346704 | -1.266957 | 32 |
| 10% | Unlimited | Exploratory | -1.456348 | -1.444798 | -1.456348 | 50 |

The averages use the original unrounded checkpoint costs. The figure inputs use the published precision. Their variation is below 1e-9. The v63 `e2_conditions.csv` lists all 48 earlier estimates and interval endpoints. The complete record of order-level fills and timings is in the [1 percent](../results/p5_e2_pool_01_pilot.csv), [3 percent](../results/p5_e2_pool_03_pilot.csv), [5 percent](../results/p5_e2_pool_05_pilot.csv) and [10 percent](../results/p5_e2_pool_10_pilot.csv) files.

### Candidate computation times | v63 pilot

Seconds per order at each rate. Five refers to M1R, nine to M1RB. Each rank contributes to both clocks. The last column subtracts five from nine.

| Risk | Orders | Five first | Mean five | Mean nine | Median five | Median nine | Mean extra |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1% | 50 | 25 | 0.255556 | 0.454693 | 0.246488 | 0.447609 | +0.199136 |
| 3% | 50 | 25 | 0.257680 | 0.448918 | 0.254326 | 0.437751 | +0.191239 |
| 5% | 50 | 25 | 0.258110 | 0.452545 | 0.250894 | 0.457883 | +0.194435 |
| 10% | 50 | 25 | 0.254890 | 0.452174 | 0.240287 | 0.431602 | +0.197284 |

Across 200 paired timings, five candidates averaged 0.256559 s and nine averaged 0.452082 s. The measured difference averaged +0.195523 s. The ratio of means was 1.762. Summed across the four rates for each order, the corresponding averages were 1.026236 and 1.808330 s. These clocks exclude the shared preparation and final plan selection. Do not use these clocks as a warehouse throughput estimate.

The nine-plan run took longer in each of the 200 pairs. The median extra time was 0.192367 s. The 190th of 200 sorted differences was 0.295169 s and the maximum was 0.439424 s. The mean increase was 0.193639 s when five ran first and 0.197408 s when nine ran first. These are descriptive timings on one computer. Each of the 50 orders contributes four observations.

The source for this run is `c5482428975b3965f665040647fe6c2071712dc9`. Its S12 version `c2d4430e25a0e26f3` used 282.487 s overall and 265.657 s in 50 probes. It retains the original 17 plans plus separate evaluations for both clocks. All 3,400 original candidate observations, 4,000 selections by the five earlier methods, fill measurements and frontier rows matched the original records. Reusing the original checkpoint times reconstructed all four historical CSVs byte for byte.

## Flexible rebuild and move bound

Version 64 makes the third amendment to the [analysis plan](analysis_plan.md). We had seen the v62 pilot, its fixed-order failures and the independent pilot checks before changing this comparison. The final population was outside the analysis. Use the same deck, requests, withdrawal and replacement poses, arm checks and clock rules. S13 now calls `rap.repairExperiment(order,rank,false,true)` for rebuild, restore, local and rebuildFree. Both optional flags default to false. The ample control remains available separately. Its pilot results come from v62.

On unload, scan the exposed cartons in reverse packing order. An exposed carton has no higher overlapping footprint. For ordinary cartons try up to eight feasible poses, leaving a successful deposit in the ideal store. A heavy, pick or approach refusal ends this carton's search. A recalled carton has one destination on the return table. Try the next eligible carton after a refusal. After each success restart the scan of the remaining cartons.

Keep the B0 layout for the survivors. Complete one pallet at a time, in pallet order. Scan its pending goals in B0 order. A goal must wait for every lower goal with positive planar overlap, including across a vertical gap. Edge contact is insufficient. Take the first feasible ready goal and restart. Hold for staff only after an exhausted scan or a failed required home move. A refusal in planning consumes no simulated motion time. A completed rebuildFree has no shifts.

### Two distinct quantities

1. Compare local seconds with rebuildFree seconds only if both automatic methods finish the same request. Form separate pairs for the v62 ample and the original two-table references. Show each denominator, both handoff counts, stages and reasons. The common four-policy set in the bars is separate.
2. Every complete rebuild unloads n cartons and replaces the n - r survivors. Its lower bound is n + (n - r) = 2n - r moves. Charge local the moves made, plus that bound if local handed off. Subtract the bound, even if no alternative actually finished. This counts work, without imputing any human duration. It says nothing about a minimum time.

Both primary comparisons use one lower-tier recall. Each has a nominal 97.5% interval with paired seed 20275004. The other classes and the pooled request results are exploratory. A missing class on a pallet is distinct from a handoff on an available request.

### Hand examples

- Three 300 by 200 by 150 mm cartons share a footprint, at heights 0, 150 and 300 mm. Recall carton 1 at the bottom. The floor is 2 times 3 minus 1, or 5 moves. Local parks cartons 3 and 2, extracts 1, then returns 2 and 3. The actual count is 2 + 1 + 2 = 5, a tie. Homing adds no carton move. With the same count, local and rebuildFree take 62.246908 and 64.078498 modeled seconds.
- Place a 300 by 200 by 600 mm carton at the origin and a 200 by 200 by 100 mm carton immediately to its right at x = 300 mm. Both weigh 5 kg. Recall the second carton. Both tops are exposed. The high neighbor prevents the first pick. The fixed ample sequence hands off before any transport. The flexible sequence parks carton 1, extracts 2 and refills 1. Three moves equal 2 times 2 minus 1. It closes in 40.889170 modeled seconds.
- For an interrupted local repair with n = 3, r = 2 and one move before handoff, charge 1 + 4 = 5. Retain a difference of +1 against the bound of 4. Fixture 1001 supplies this control.

### Evidence and readback

Each free trial row records the next action index, phase (1 unload or 2 refill), pallet, carton, candidate pose index, pose count and reason. Codes 0 through 8 mean success, heavy, pick, approach, reach, covered, place, carry and no buffer. A zero pose count has index zero. Every accepted action retains the original segment clock. Target rows give pallet, carton, lower corner, extents and turn. Replays reconstruct eligible sets from the input and goals, then check attempt order, readiness, custody, counts and time. The separate Python planner recomputes B0 goals and the motion decisions for every available request.

For a failed pass the stop field names the last rejection, without discarding earlier attempts. For the old fixed-order methods reconstruct the active wrist and occupants from the accepted actions and test the terminal refusal only. No archived ample experiment is run again. The new `p5_e4_free_pilot.csv` keeps the older fields with the current probe time. It adds the free metrics, n, r, bound, charged local work, signed difference and each policy's stage and reason. A completed policy uses none in both fields. Missing requests keep an unavailable marker. The summary columns count local/free pairs and free handoffs. See `e4_comparisons.csv` for all denominators and stops.

Generate independent tuning-only witnesses once with `python -B tools/reference_free.py --export out/autopilot/v64-free-reference`. Use the existing v62 and v64 S13 receipts and run `python -B tools/free_report.py --compare out/autopilot/v64-free-reference`. The one-time write option requires an absent output. A clean pilot uses eight computation threads as in v62 to preserve the residual vector. The comparator requires exact equality for the old three plans and the full removal study.

### v64 tuning results | pilot

The [new E4 file](../results/p5_e4_free_pilot.csv) contains 50 tuning orders and 297 requests. Three single-carton classes were unavailable. The local count was 4,212 moves against 15,484 for the full-rebuild lower bound. There were 296 lower counts, one tie and no higher count. The tie was the triple request on order 38. With 30 original cartons and three requested, 2 times 30 minus 3 gives 57. Local also used 57. The total difference was 11,272 moves across all requests. This comparison gives no time guarantee.

The flexible method completed 165 requests. It retained every success of either fixed-order rebuild and added 23 completions outside their union. All 165 completed exactly at the movement bound. All 132 handoffs were placement refusals during refill. There were no handoffs during unloading. B0 selects poses without testing arm access. These failures reflect the target layout in addition to the repair policy. See the [limitations](limitations.md#post-pilot-controls-for-e3-and-e4).

Each difference below subtracts the named comparator from local. Seconds use each comparator's automatic pairs. Moves use all available requests, with zero staff attributed to the mathematical bound. Staff counts and causes use the entire available set, including the cases omitted from a time pair. Stop codes give phase, reason and count. The first two rows for the lower tier are primary. The next two are references. The other classes and pooled totals are exploratory.

| Request | Against | Unit | Available | Paired | Local staff | Other staff | Local stops | Other stops | Mean | Median | Lower | Tied | Higher |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lower | rebuildFree | seconds | 49 | 32 | 0 | 17 | none | refill/place=17 | -325.902334 | -338.643980 | 32 | 0 | 0 |
| lower | fullRebuildBound | moves | 49 | 49 | 0 | 0 | none | none | -29.306122 | -30.000000 | 49 | 0 | 0 |
| lower | rebuildAmple | seconds | 49 | 24 | 0 | 25 | none | refill/approach=4 + refill/place=2 + unload/pick=19 | -353.503175 | -386.669712 | 24 | 0 | 0 |
| lower | rebuild | seconds | 49 | 22 | 0 | 27 | none | refill/place=2 + unload/buffer=6 + unload/pick=19 | -389.201281 | -431.129440 | 22 | 0 | 0 |
| middle | rebuildFree | seconds | 49 | 24 | 0 | 25 | none | refill/place=25 | -567.910707 | -539.227277 | 24 | 0 | 0 |
| middle | fullRebuildBound | moves | 49 | 49 | 0 | 0 | none | none | -48.571429 | -48.000000 | 49 | 0 | 0 |
| middle | rebuildAmple | seconds | 49 | 19 | 0 | 30 | none | refill/approach=1 + refill/place=3 + unload/pick=26 | -553.830125 | -528.783803 | 19 | 0 | 0 |
| middle | rebuild | seconds | 49 | 6 | 0 | 43 | none | refill/pick=2 + refill/place=1 + unload/buffer=14 + unload/pick=26 | -548.519402 | -578.627608 | 6 | 0 | 0 |
| upper | rebuildFree | seconds | 49 | 32 | 0 | 17 | none | refill/place=17 | -590.005313 | -608.290921 | 32 | 0 | 0 |
| upper | fullRebuildBound | moves | 49 | 49 | 0 | 0 | none | none | -46.448980 | -46.000000 | 49 | 0 | 0 |
| upper | rebuildAmple | seconds | 49 | 24 | 0 | 25 | none | refill/approach=4 + refill/place=3 + unload/pick=18 | -592.477928 | -615.247854 | 24 | 0 | 0 |
| upper | rebuild | seconds | 49 | 14 | 0 | 35 | none | refill/buffer=1 + refill/pick=2 + refill/place=2 + unload/buffer=12 + unload/pick=18 | -494.712996 | -502.022228 | 14 | 0 | 0 |
| pair | rebuildFree | seconds | 50 | 26 | 0 | 24 | none | refill/place=24 | -386.874311 | -387.750870 | 26 | 0 | 0 |
| pair | fullRebuildBound | moves | 50 | 50 | 0 | 0 | none | none | -37.240000 | -38.000000 | 50 | 0 | 0 |
| pair | rebuildAmple | seconds | 50 | 21 | 0 | 29 | none | refill/approach=2 + refill/place=1 + unload/pick=26 | -369.714149 | -374.241262 | 21 | 0 | 0 |
| pair | rebuild | seconds | 50 | 10 | 0 | 40 | none | refill/place=1 + unload/buffer=13 + unload/pick=26 | -407.334854 | -415.914311 | 10 | 0 | 0 |
| triple | rebuildFree | seconds | 50 | 24 | 0 | 26 | none | refill/place=26 | -336.381628 | -353.261517 | 24 | 0 | 0 |
| triple | fullRebuildBound | moves | 50 | 50 | 0 | 0 | none | none | -29.000000 | -29.000000 | 49 | 1 | 0 |
| triple | rebuildAmple | seconds | 50 | 20 | 0 | 30 | none | refill/approach=1 + refill/place=3 + unload/pick=26 | -323.026831 | -337.192701 | 20 | 0 | 0 |
| triple | rebuild | seconds | 50 | 9 | 0 | 41 | none | refill/place=1 + unload/buffer=14 + unload/pick=26 | -380.689975 | -404.524332 | 9 | 0 | 0 |
| batch | rebuildFree | seconds | 50 | 27 | 0 | 23 | none | refill/place=23 | -424.380488 | -439.814733 | 27 | 0 | 0 |
| batch | fullRebuildBound | moves | 50 | 50 | 0 | 0 | none | none | -37.360000 | -34.000000 | 50 | 0 | 0 |
| batch | rebuildAmple | seconds | 50 | 21 | 0 | 29 | none | refill/approach=1 + refill/place=3 + unload/pick=25 | -398.022138 | -399.598494 | 21 | 0 | 0 |
| batch | rebuild | seconds | 50 | 12 | 0 | 38 | none | refill/pick=1 + unload/buffer=12 + unload/pick=25 | -420.202457 | -470.806359 | 12 | 0 | 0 |
| all | rebuildFree | seconds | 297 | 165 | 0 | 132 | none | refill/place=132 | -439.570097 | -424.852226 | 165 | 0 | 0 |
| all | fullRebuildBound | moves | 297 | 297 | 0 | 0 | none | none | -37.952862 | -36.000000 | 296 | 1 | 0 |
| all | rebuildAmple | seconds | 297 | 129 | 0 | 168 | none | refill/approach=13 + refill/place=15 + unload/pick=140 | -432.630368 | -419.892066 | 129 | 0 | 0 |
| all | rebuild | seconds | 297 | 73 | 0 | 224 | none | refill/buffer=1 + refill/pick=5 + refill/place=7 + unload/buffer=71 + unload/pick=140 | -429.061840 | -459.835446 | 73 | 0 | 0 |

The paired intervals below use the lower-tier requests, with seed 20275004 and 10,000 replicates. In order, the comparators are rebuildFree, the full rebuild bound, rebuildAmple and rebuild. The two primary estimates target nominal 95% family coverage. Use BCa for inference even if the sensitivity intervals disagree.

| ID | Unit | Role | Nominal | Available | Paired | Local staff | Other staff | Local stops | Other stops | Percentile | BCa | Studentized |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E4 | seconds | primary | 97.5% | 49 | 32 | 0 | 17 | none | refill/place=17 | [-368.5778, -281.5833] | [-366.8960, -278.6820] | [-368.7359, -273.0426] |
| E4Moves | moves | primary | 97.5% | 49 | 49 | 0 | 0 | none | none | [-32.8163, -25.9184] | [-33.0204, -26.1224] | [-33.0801, -25.9991] |
| E4Ample | seconds | reference | 95% | 49 | 24 | 0 | 25 | none | refill/approach=4 + refill/place=2 + unload/pick=19 | [-392.4483, -311.8351] | [-390.3225, -308.9396] | [-392.6593, -302.5618] |
| E4TwoTables | seconds | reference | 95% | 49 | 22 | 0 | 27 | none | refill/place=2 + unload/buffer=6 + unload/pick=19 | [-442.3157, -329.7507] | [-439.0227, -325.1598] | [-444.6683, -318.2661] |

Figure 07 uses 22 lower, 6 middle and 14 upper requests completed by all four active methods for its bars. The primary time and movement contrasts have different denominators. Keep the refusal counts in view when reading these estimates.

The single v64 S13 run took 3674.081 s including startup and export. Its 50 probes used 3651.812 s. The independent motion reference checked 18,608 trial records, including 4,133 refusals. The 891 earlier plan records and all 2,357 survey entries match v62 exactly. The archived ample pilot was not repeated.

## E2 all simple rules

The owner approved both thirteen-plan selections on 2026-12-31 JST after seeing 200 Gate 1 orders and 50 tuning orders. No final order entered the design or the checks. The [statistical plan](analysis_plan.md) keeps the two E2 primary comparisons at 97.5%. See [limitations](limitations.md#what-the-thirteen-candidate-comparison-can-show) for the adverse tight-budget result and the scope of this comparison.

### Ordered columns and limits

| Selection | Columns in tie order | Purpose |
|---|---|---|
| M1RB | 1 to 5, 14 to 17 | Original nine-plan portfolio with M1R |
| B1B2 | 1 to 9 | All nine simple choices |
| M1RB2 | 1 to 9, 14 to 17 | All simple choices plus four M1R plans |
| B1B2M1 | 1 to 13 | Equal-size exploratory control using the earlier project method M1 |

All columns already exist in the frozen catalog. No configuration changed and none was tuned again. For a finite request, first choose B1 under the requested cap. Use its actual pallet count as the common effective limit even when B1 misses the request. Under the unlimited setting every plan remains eligible. The nonbinding sentinel is the carton count for an order or the largest recorded count for the historical CSV. Each menu uses `rap.pickPlan`. Within 1e-9 of the smallest eligible ERC, prefer fewer pallets and then the earlier candidate. The choice record distinguishes a requested-cap overrun from an effective-limit miss.

M1RB2 is the union of M1RB and B1B2. Their shared five choices are B0 and all four B1 plans. Each menu always contains the eligible B1 winner. The minimum over the union is the lower of the two minima. A selected cost is at most 1e-9 above its menu's minimum. The smaller of the two selected costs and the selected union cost therefore both lie within the same 1e-9 band. Check this relation per order at each risk and cap. Report only the magnitude, number improved and intervals for the nested contrasts. Comparing M1RB2 with B1B2M1 is exploratory.

### Three synthetic orders by hand

Use a loose request and 3 percent recall. All cartons have mass 4 kg except the single carton, which weighs 3 kg.

1. Rank 1 contains one 275 by 225 by 175 mm carton. No carton blocks it. Every plan uses one pallet at zero ERC. The first column B0 wins both menus.
2. Rank 2 has two 850 by 650 by 780 mm cartons. Two base areas total 1,105,000 square mm, exceeding 960,000. Two heights total 1,560 mm, exceeding 1,500. Each carton therefore needs its own pallet. Both costs are zero and B0 wins both menus.
3. Rank 3 uses two 1,000 by 610 by 180 mm cartons. The pair cannot fit side by side, but can stack. The lower carton needs the other moved when only the lower one is recalled. B0 gives (2/35)(349/350) = 0.056979591837. Reversing the stack gives (1/350)(33/35) = 0.002693877551. B1 uses one pallet. Both menus pick column 2 at that limit.

The cost-table examples in `tests/fixtures/all_rules.json` also separate the main failure modes. With two pallets each, costs 4, 0.25 and 1 on columns 2, 6 and 14 make B2 essential. When those three costs are 1, column 2 must win. If column 2 needs only one pallet at cost 4 and the competing cheaper plans need two, the loose request of three still permits only one after B1. The unrestricted menu can then change the choice. Both implementations check the winner, caps and flags independently of the clocks.

### Three candidate clocks

`rap.budgetExperiment(order,rank)` keeps the original five choices. A true third argument adds the v63 nine-plan choices and two clocks. A true fourth argument requires the third and enables both thirteen-plan choices. S12 enables both flags. Use the same fourth flag in `rap.auditPoolBudget` to check its record.

Each group recomputes its plans after assigning risk. The three widths are five for M1R, nine for M1RB and thirteen for M1RB2. Start with that order and rotate left by (rank + rate index - 2) modulo 3. The rate indices 1 through 4 denote 1, 3, 5 and 10 percent. Each group retains its exact column order. Its clock includes the plan computations and recording of those results. It excludes selection, common preparation and any separate operational calculation of B1's limit. Check all 27 timed records against the original 17 observations at the same risk. B1B2M1 shares the observation table and has no fourth clock.

### Reproduction and historical checks

1. Generate a private synthetic file once with `python -B tools/reference_all_rules.py --batch out/autopilot/v65-synthetic.jsonl`. Index i from 1 through 1,000 has an independent cost table with seed 2027650000 + i and an order of one through five cartons with seed 2027652000 + i. Both use the project permutation generator.
2. In MATLAB add `tools` to the path. Run `compare_all_rules(file,1:500,fullfile(pwd,'results','p1_gate_runs.csv'))` and `compare_all_rules(file,501:1000)` with the same input file. Pass its name and both returned observed.jsonl paths to `python -B tools/reference_all_rules.py --compare` in that order. The first folder also holds the Gate 1 interval comparison. No gate or warehouse experiment is launched.
3. Generate the 50 private tuning controls once with `python -B tools/reference_all_rules.py --export out/autopilot/v65-selection`. Keep the authenticated v63 S12 bundle and all prior CSVs. The S12 development probe is restricted to the tuning manifest. Use the saved v65 results for review.
4. `python -B tools/all_rules_report.py --compare out/autopilot/v65-selection` verifies both receipts, every historical observation, capacities, all common selections, timed plans and independent predictions. It checks the four separate CSVs byte for byte. The original `--write` operation requires all four destinations to be absent. Clocks are measured afresh and can differ. See the [review record](review_v65.md) for the full command list.

### E2 readback at 3 percent

Each row subtracts the named selection from M1RB2, in expected moves per order. The Lower column counts orders for which M1RB2 had a smaller ERC. The first three rows at each cap describe how much the larger candidate set changes the cost. Only the fourth compares equally sized lists. All intervals here use 95% coverage, seed 20275002 and 10,000 paired draws. The primary E2 intervals remain at 97.5%.

#### Historical Gate 1 candidates

This retrospective calculation uses only the recorded 3 percent candidates for the same 200 orders. It leaves every original gate decision in place.

| Cap | Role | Subtract | Mean ERC difference | Lower | Percentile | BCa | Studentized |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Loose | Descriptive | B1B2 | -0.450182803493 | 172 | [-0.496297, -0.403516] | [-0.497372, -0.404816] | [-0.500448, -0.405756] |
| Loose | Descriptive | M1RB | 0.000000000000 | 0 | [0.000000, 0.000000] | [0.000000, 0.000000] | [0.000000, 0.000000] |
| Loose | Descriptive | B1 | -0.450270022652 | 172 | [-0.496378, -0.403614] | [-0.497252, -0.404859] | [-0.500563, -0.405821] |
| Loose | Exploratory | B1B2M1 | -0.439624699658 | 170 | [-0.486679, -0.392255] | [-0.487533, -0.393014] | [-0.489566, -0.394438] |
| Tight | Descriptive | B1B2 | -0.480653281115 | 129 | [-0.572952, -0.391610] | [-0.586308, -0.401453] | [-0.591437, -0.400867] |
| Tight | Descriptive | M1RB | -0.548859484827 | 45 | [-0.717927, -0.386474] | [-0.733379, -0.400920] | [-0.747648, -0.400186] |
| Tight | Descriptive | B1 | -1.231789484361 | 174 | [-1.446242, -1.024061] | [-1.473208, -1.043374] | [-1.479523, -1.039663] |
| Tight | Exploratory | B1B2M1 | -0.331073922047 | 127 | [-0.422943, -0.241294] | [-0.427550, -0.244458] | [-0.428782, -0.243522] |

In the equal-size comparison with B1B2M1, the loose cap produced 170 lower, 27 tied and 3 higher costs. The tight cap produced 127 lower, 28 tied and 45 higher costs. M1RB without B2 still had a higher tight-cap mean than B1B2 by 0.068206 moves per order.

#### Tuning pilot

Each cap uses all 50 tuning ranks. The zero difference against M1RB at the loose cap yields point intervals on these observations.

| Cap | Role | Subtract | Mean ERC difference | Lower | Percentile | BCa | Studentized |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Loose | Descriptive | B1B2 | -0.456982021201 | 44 | [-0.548428, -0.372451] | [-0.557630, -0.378413] | [-0.562336, -0.376763] |
| Loose | Descriptive | M1RB | 0.000000000000 | 0 | [0.000000, 0.000000] | [0.000000, 0.000000] | [0.000000, 0.000000] |
| Loose | Descriptive | B1 | -0.456982021201 | 44 | [-0.548428, -0.372451] | [-0.557630, -0.378413] | [-0.562336, -0.376763] |
| Loose | Exploratory | B1B2M1 | -0.443498051103 | 44 | [-0.534685, -0.359632] | [-0.544776, -0.367855] | [-0.549978, -0.364585] |
| Tight | Descriptive | B1B2 | -0.336869459130 | 31 | [-0.434937, -0.242552] | [-0.446892, -0.250473] | [-0.454447, -0.247120] |
| Tight | Descriptive | M1RB | -0.465299365372 | 11 | [-0.805646, -0.193568] | [-0.875822, -0.227176] | [-0.985009, -0.209113] |
| Tight | Descriptive | B1 | -0.921781856195 | 42 | [-1.261461, -0.627416] | [-1.317639, -0.657722] | [-1.366397, -0.645816] |
| Tight | Exploratory | B1B2M1 | -0.244467277695 | 31 | [-0.370746, -0.099452] | [-0.358470, -0.079117] | [-0.365831, -0.079800] |

Against B1B2M1 the loose pilot had 44 lower, six tied and zero higher costs. The tight pilot had 31 lower, 12 tied and seven higher costs. These exploratory results compare two project methods after observing this sample.

#### M1RB2 selected sources

The last four columns count orders by the selected candidate's family. Pallets are totals. B2 accounted for 45 historical and 11 pilot choices at the tight limit. The additional B2 plans left the loose-limit ERC unchanged relative to M1RB in both groups.

| Records | Cap | Orders | Pallets | B0 | B1 | B2 | M1R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gate 1 | Loose | 200 | 486 | 0 | 28 | 0 | 172 |
| Gate 1 | Tight | 200 | 403 | 0 | 26 | 45 | 129 |
| Tuning pilot | Loose | 50 | 119 | 0 | 6 | 0 | 44 |
| Tuning pilot | Tight | 50 | 101 | 0 | 8 | 11 | 31 |

#### Three clocks in the v65 pilot

Times are seconds for one order at one rate. The same 50 orders contribute at each rate. The overall row pools 200 paired measurements. Five, nine and thirteen denote the independent M1R, M1RB and M1RB2 computations.

| Risk | Order-rate pairs | First at 5 / 9 / 13 | Mean 5 | Mean 9 | Mean 13 | Median 5 | Median 9 | Median 13 | Mean 13 minus 9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1% | 50 | 17 / 17 / 16 | 0.244715 | 0.431300 | 0.634932 | 0.233162 | 0.425481 | 0.616064 | +0.203632 |
| 3% | 50 | 16 / 17 / 17 | 0.244105 | 0.429123 | 0.629318 | 0.240252 | 0.418310 | 0.643936 | +0.200195 |
| 5% | 50 | 17 / 16 / 17 | 0.242194 | 0.422789 | 0.620919 | 0.239295 | 0.401379 | 0.610395 | +0.198130 |
| 10% | 50 | 17 / 17 / 16 | 0.239743 | 0.427033 | 0.619831 | 0.228392 | 0.416336 | 0.596875 | +0.192798 |
| Overall | 200 | 67 / 67 / 66 | 0.242689 | 0.427561 | 0.626250 | 0.236459 | 0.416336 | 0.616064 | +0.198689 |

The median additional time for thirteen versus nine candidates was +0.200174 s. Thirteen took longer in 200 of 200 pairs. The ratio of mean times was 1.465. The full S12 run took 393.694 s, including 377.113 s across the 50 probes. These observations concern candidate computation on one computer and do not measure warehouse throughput.

All 3,400 candidates, 5,600 earlier selections, fills, density groups, frontier rows and 2,800 previously timed plan inputs matched v63. The three clocks retained 5,400 plan observations. Both new selections agreed with independent controls on every rate and cap. The independent check also verified the union cost on all 800 pilot and 800 recorded Gate 1 order-cap combinations.

Read the [1 percent](../results/p5_e2_all_01_pilot.csv), [3 percent](../results/p5_e2_all_03_pilot.csv), [5 percent](../results/p5_e2_all_05_pilot.csv) and [10 percent](../results/p5_e2_all_10_pilot.csv) pilot tables. The generated `pool_comparisons.md` table gives all 112 condition estimates including the original 48. The `gate_portfolios.md` table reports 16 historical contrasts separately.

Means in the two 3 percent tables use full checkpoint precision. Pilot interval estimates and the generated tables use the published CSV precision. Across all 64 new pilot comparisons this changed no lower count. The largest absolute difference in means was below 4.45e-12 moves per order. The two comparisons labelled primary still use 97.5% intervals. BCa is primary. Percentile and studentized intervals remain visible for sensitivity.

## S19 pallet sequence search

**Pilot only.** We use the original 50 tuning ranks at a 3 percent mean synthetic recall probability. The new methods are isolated from E1 through E8, all four gates, the frozen candidate table and the warehouse. Nothing in the analysis plan changes.

### Two unopened groups

Take the 2467 sorted identifiers from `uniqueIds` in the original S2 summary. Use the existing shuffle with seed 20261230. Reserve the next two ranges after rank 750. Both implementations check uniqueness and disjointness against the earlier ranks and each other. Hash the ASCII identifiers in shuffled order, separated by a single LF, with no final LF. No carton data, individual keys or new order files are required.

| Group | Inclusive ranks | Count | SHA-256 of identifiers |
|---|---|---:|---|
| tuning2 | 751 to 850 | 100 | `f03f350529f6006540074f137a441c31ea8a1e35e7d075ecd71f7c7271dc2dfa` |
| check2 | 851 to 1050 | 200 | `6cd5b17fdb7a66fd4ee99921d05ae4c5ddd7d9b55f5c235de1f0bfbd27098b6a` |

The checks read the original v09 S2 archive and decode only that array. The MATLAB and Python interfaces return counts, rank ranges and digests. Requests for contents are rejected. This release does not use either group or the 500 reserved evaluation orders.

### Search and comparison

For each order and each requested limit (B0 or B0 plus one), run both methods. Use the number of pallets actually selected by B1, including B0 as its fallback, as the common cap. The first method is M1RS on odd ranks and B1B2S on even ranks. Repeat that order within both caps. Each timed run starts before loading settings and recomputes its full candidate menu without borrowing measurements from another run.

| Method | Start columns | Fallback columns | Weights while proposing |
|---|---|---|---|
| B1B2S | 1 to 5 | 1 to 9 | Both zero |
| M1RS | 1 to 5 and 14 to 17 | 1 to 9 and 14 to 17 | Variable lambda and zero mu |

Use `pickPlan` for the start and fallback. Keep the prescribed input permutation, which can differ from the final placement sequence if a carton is deferred to the next pallet. B2 can win the fallback and retain its original nonzero mu. The search never uses B2 as a starting plan. All candidates and proposals use the existing geometry and cost functions.

For rank r, take 500 consecutive draws from `seededUniform` with seed 2027690000 + r. All four walks use the same 100 blocks of five draws (a, b, c, d, l), including unused values. Indices below start at zero.

1. If a is below 0.5, move one carton to gap floor(c n) after removal. If b is below 0.5, select position floor(2 b H) among the H high-risk cartons in current sequence order. Otherwise select position floor((2 b - 1) n) among all cartons.
2. For a from 0.5 up to 0.8 exclusive, swap positions floor(b n) and floor(c n). Equal positions still consume a trial.
3. Otherwise remove up to 2 + floor(4 d) cartons from floor(b n), stopping at the end. Insert the intact block into gap floor(c (m + 1)) with m cartons left.
4. Only M1RS changes the current placement weight when l is below 0.3. Use index floor(20 l) in [0, 100, 200, 500, 1500, 2000] mm. Carry the previous weight in all other cases.

Pack the proposal from scratch and compute its ERC even if it exceeds the cap. Accept only feasible plans within 1e-9 moves above current cost. Rejection preserves both the input sequence and lambda. Replace the best search record only on an improvement greater than 1e-9. At attempts 30 and 100 choose the search result only if it beats the fallback by more than 1e-9. A tie retains the candidate, including its original plan. This readout never resets the walk.

Each checkpoint contains four walks. Trace rows store acceptance (0 or 1), pallets, ERC, lambda and the complete proposed permutation, including rejected moves. Each readout includes elapsed wall seconds since candidate generation began, accepted and over-cap counts, the search minimum and its discovery trial. `selected` contains the full placement and pallet records, input sequence, weights, count, cost and origin. A frozen candidate has a positive column and trial 0. A search winner has column 0 and the one-based trial. Compare starts, caps, proposals, readouts and full layouts. Only ERC admits an absolute difference up to 1e-9. Clocks must increase but need not agree across runs.

The separate Python audit reconstructs the inventory and pallet loading order, horizontal extents, load, height, overlap, 80 percent contact and inherited support polygons. It computes lift ancestry in placement order and sums disjoint first-recall probabilities to reprice each selected plan. It checks the common cap, both dominance relations and the later result against the earlier one. A separate Python search replays every proposal from the input alone.

### Search hand checks

- A single 600 x 450 x 240 mm carton uses one pallet. No other carton blocks it, so ERC is zero. A request for two pallets still gives a one-pallet B1 cap. All five equal-cost trials are accepted and the fallback wins.
- Two 850 x 650 x 780 mm cartons fit neither side by side nor stacked (1560 mm exceeds 1500 mm). Two pallets give ERC zero. For two 1000 x 610 x 180 mm cartons stacked with the high-risk carton above, the cost is (1/350)(33/35). Only recall of the lower carton without recall of the upper carton forces an additional move.
- For two stacked cartons at rank 5, hold the flags constant and set probabilities to 0.03 minus and plus half a chosen gap. The first move reverses the two cartons. The cost change is exactly that gap because the product term cancels. A rise of 5e-10 is accepted and a rise of 2e-9 refused. A fall of 5e-10 leaves the best unchanged and a fall of 2e-9 replaces it.
- With cartons 1 to 10 and high-risk cartons 3 and 7, draw block 2 of seed 2027690001 takes the final two cartons and inserts them after carton 5. Block 5 moves carton 7 to the end. Block 20 gives floor(20 x 0.0450648867) = 0, hence zero lambda. The fixture checks blocks 1 to 5, 9 and 20 from the same initial sequence.
- Synthetic case 630 has four cartons. At the B0 limit both searches need column 8 after 30 trials (0.108994 versus 0.207607 moves). In case 146 the control's second attempt ties column 6. The returned plan must keep the fallback's origin.

### Local S19 reproduction

Use the same authenticated `pilot_tuning.json` produced for earlier pilots. Place a copy under `out/` in the project root. The launcher requires 52471 bytes and SHA-256 `0db69266a5478cefa91c632895a8700d3cbc92e8f69671f8ae22e1560f2a99f9`. It copies only this projection into a fresh job, with no raw-data fallback. Keep outputs local. Before running, use `python -B tools/package_t1.py` on the tested source identified in the [review](review_v71.md). No changes to the six workflows are needed.

```text
python -B tools/reference_pack_search.py --s2
python -B tools/reference_pack_search.py
python -B tools/run_local.py --stage S19 --timeout-seconds 21600 --exe <matlab.exe>
python -B tools/search_report.py --compare dist/T2_v71_S19_local_results.zip
```

In MATLAB, add the tools directory and use `compare_pack_search("hashes")` to check the same identifiers. For synthetic cross-checks generate the bank with `python -B tools/reference_pack_search.py --generate out/cases.jsonl`, then call `compare_pack_search("out/cases.jsonl",1:1000)`. Supply the resulting `observed.jsonl` to `python -B tools/search_report.py --synthetic`. Disjoint files can be passed in case order. Each of the 1000 cases runs 20 proposals for each method and cap. Synthetic index i uses rank 60000 + i, giving seed 2027750000 + i.

### S19 pilot results on the original tuning orders

Windows MATLAB R2025a, 2027-01-02 JST. All 50 checkpoints used the same original tuning ranks and a mean synthetic recall rate of 3 percent. No holdout observations enter these pilot tables. ERC is the mean expected number of additional moves per order. Pallet counts are totals over the 50 orders. The frozen row uses B1B2 for the control and M1RB2 for the recall-aware placement menu. The other rows use B1B2S and M1RS respectively.

| Request | Attempts | Control ERC | Pallets | Recall-aware ERC | Pallets |
|---|---:|---:|---:|---:|---:|
| B0 | Frozen | 1.961989276453 | 101 | 1.625119817323 | 101 |
| B0 | 30 | 1.707096663196 | 101 | 1.224773556029 | 101 |
| B0 | 100 | 1.494991164800 | 101 | 1.015255263011 | 101 |
| B0+1 | Frozen | 1.426454446480 | 124 | 0.969472425279 | 119 |
| B0+1 | 30 | 1.186151567234 | 124 | 0.800774728777 | 121 |
| B0+1 | 100 | 1.035941889463 | 124 | 0.709816227678 | 124 |

B1 used the full B0 allowance on all 50 orders. When one extra pallet was allowed, B1 tightened the cap on 27 orders. At B0+1, M1RS used 121 pallets after 30 attempts and 124 after 100. The extra attempts therefore changed both cost and pallet use. Every selected plan met its cap and matched or improved its own fallback. None of the 100-attempt answers was worse in ERC than its 30-attempt reading.

#### Paired pilot differences

Subtract B1B2S from M1RS for each rank at the same request and attempt count. Negative values favor M1RS. Differences within 1e-9 count as ties.

| Request | Attempts | Mean difference | Better | Tied | Worse |
|---|---:|---:|---:|---:|---:|
| B0 | 30 | -0.482323107167 | 44 | 3 | 3 |
| B0 | 100 | -0.479735901789 | 47 | 0 | 3 |
| B0+1 | 30 | -0.385376838457 | 46 | 1 | 3 |
| B0+1 | 100 | -0.326125661785 | 49 | 0 | 1 |

#### Search cost and choice of plan

Mean seconds per order include building the candidate menu. Both readings come from the same 100-attempt walk. Do not add their clocks or counts. Accepted and over-limit counts cover 1500 proposals per row at 30 and 5000 at 100. Other rejections exceed the current cost tolerance. The last three columns split the 50 answers by whether the best proposal improved on the fallback, tied it, or lost to it. The fallback wins ties.

| Request | Method | Attempts | Mean s | Accepted | Over limit | Search wins | Ties | Fallback strictly better |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| B0 | B1B2S | 30 | 1.308162 | 311 | 339 | 36 | 2 | 12 |
| B0 | M1RS | 30 | 1.577984 | 354 | 361 | 46 | 3 | 1 |
| B0 | B1B2S | 100 | 3.379633 | 898 | 1379 | 45 | 0 | 5 |
| B0 | M1RS | 100 | 3.869844 | 1013 | 1314 | 49 | 1 | 0 |
| B0+1 | B1B2S | 30 | 1.297646 | 304 | 159 | 46 | 4 | 0 |
| B0+1 | M1RS | 30 | 1.570068 | 329 | 137 | 43 | 7 | 0 |
| B0+1 | B1B2S | 100 | 3.366487 | 918 | 624 | 50 | 0 | 0 |
| B0+1 | M1RS | 100 | 3.858177 | 997 | 523 | 49 | 1 | 0 |

At B0 after 30 attempts the fallback was strictly better on rank 15 for M1RS and ranks 9, 13, 15, 19, 25, 28, 30, 31, 36, 40, 41 and 42 for B1B2S. The independent check covered all 400 selected layouts and 200 fallback plans. See the [local evidence](review_v71.md) for numerical differences, seeds and paths.

The improvement over M1RB2 can partly reflect the extra search attempts. Only the paired comparison addresses the role of recall in placement. B1B2S uses recall information to propose and select sequences, while its trial placement weights stay zero. The starting and fallback menus differ. Sequence search is a standard technique. These repeatedly inspected pilot ranks cannot decide adoption. The trial count remains open for tuning2. Set the adoption test before opening check2. Neither group has been opened.
