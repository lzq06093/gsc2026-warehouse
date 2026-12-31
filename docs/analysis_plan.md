# How to read the paired comparisons

**Pilot evidence.** The paired experiments use tuning cases. Gate 1 reanalysis is reported separately as exploratory. They cannot estimate performance on unseen orders. Version 62 amends the [analysis contract](../config/analysis_plan.json) after seeing the ten pilot warehouses and the original repair handoffs. The 500 final orders were not opened, measured or summarized. The earlier contract was saved at a2ae176f976ff0f56943ccc5e476a37c87dd87fc. Its digest remains in the amendment. The choice of interval method remains undecided.

Version 63 adds two nine-candidate E2 choices after inspecting the 200 Gate 1 orders and 50 pilot orders. The reserved 500 were not examined. The v62 plan has SHA-256 `634e1f28095677142233a1b5b278f58978dd34b9cee9c21942a36f405c19467f`. The new contract retains the earlier amendment and identifies a separate E2 family.

**Amendment 3, v64.** The v62 ample-storage pilot on 50 tuning orders had 168 handoffs among 297 requests. Its stop patterns, the observed local move counts and an independent flexible-order pilot informed this change. No final order was decoded, measured or summarized for it. The contract keeps both earlier amendments and the former E4 time comparison as a reference. The v63 contract has SHA-256 `f92cf13078f7e92fc7a799e5d75a36bbb05477812a023109ae054cef7b36db1b`. No interval method or final analysis was selected.

**Amendment 4, v65.** The owner approved adding the frozen B2 plans to M1RB on 2026-12-31 JST. The 200 Gate 1 orders and 50 tuning orders had already been examined. The tight-limit loss above the simple combination motivated this change. The 500 final orders were unseen. The prior v64 plan has SHA-256 `ba9dc2016294f21a2f31731569c160bf487fa4ba83ef6baf8bafa37b10cf272c`. The new `allRulesAmendment` leaves both primary E2 estimands, every other experiment and the unresolved interval choice intact.

## Primary and supporting comparisons

Use the first method minus the second. Negative values mean lower cost or shorter time. Give each paired unit equal weight. Preserve the original six-slot E3 result first, even where it looks less favorable. All four amendments followed the initial pilot design.

| Experiment | Roles and condition | Unit | Seed | Nominal interval |
|---|---|---|---:|---:|
| E2 primary | M1R minus B1, planned ERC at 3 percent under the loose budget | Order | 20275002 | 97.5% |
| E2 primary, matched candidate counts | M1RB minus B1B2, same condition | Order | 20275002 | 97.5% |
| E2 descriptive | M1RB minus B1, same condition | Order | 20275002 | 95% |
| E2 exploratory | The same three contrasts in each other rate and budget combination | Order | 20275002 | 95% |
| E2 descriptive | M1RB2 minus each of B1B2, M1RB and B1, all conditions | Order | 20275002 | 95% |
| E2 exploratory | M1RB2 minus B1B2M1, 13 candidates on each side, all conditions | Order | 20275002 | 95% |
| E3 primary, design 5 | Two-way minus fixed, 6 slots | Warehouse mean | 20275003 | 97.5% |
| E3 primary, design 10 | Two-way minus fixed, 3 slots | Warehouse mean | 20275003 | 97.5% |
| E3 secondary, designs 5 and 10 | Two-way minus one-way, each reported separately | Warehouse mean | 20275003 | 95% |
| E4 primary 1 | Local minus rebuildFree, seconds for one lower-tier carton | Completed order pair | 20275004 | 97.5% |
| E4 primary 2 | Charged local moves minus the full rebuild bound, same class | Every available request | 20275004 | 97.5% |
| E4 reference | Local minus rebuildAmple, seconds for the same class | Completed order pair | 20275004 | 95% |
| E4 reference | Local minus rebuild, same request class | Completed order pair | 20275004 | 95% |

- E2 retains B0 plus one pallet for B1. The finite limit on M1R, M1RB, B1B2, M1RB2 and B1B2M1 is the number B1 actually used. Reject an effective-limit violation. The sorted display retains all pairs. Resampling uses rank order. The tradeoff table counts effective overruns.
- E2 compares a common baseline and four B1 candidates supplemented by four M1R or four B2 configurations. Both nine-candidate policies use the original ordering within each family. Keep all three contrasts for the four risks and four budgets. Only the two specified loose comparisons at 3 percent belong to the E2 primary family. B1 is itself available to M1RB. Report only effect size, number improved and intervals for this nested comparison. Its non-increase up to tie tolerance follows from construction. The same clock and inclusion rules apply at the tight budget, where the mixed simple baseline can have the lower mean.
- E2 adds the M1RB2 selection from B0, B1, B2 and M1R in that order. Its 13 candidates include both nine-candidate portfolios and the B1 options. For each nested difference give only the mean difference, number of orders with a lower ERC and interval estimates. A non-increase up to 1e-9 follows from set inclusion. The equal-size B1B2M1 comparator adds the earlier project method M1 in place of M1R. Neither thirteen-candidate selection enters a primary comparison.
- Keep Gate 1 separate. At its recorded 3 percent, pair the same 200 orders across four caps. At each of 1, 3, 5 and 10 percent in the pilot, pair the 50 tuning ranks across the same caps. Use the same ordered pairs and 10,000 draws for each interval method. The point interval for a constant difference carries no information about unseen orders. Candidate clocks cover separate computations of five, nine and thirteen plans after assigning risks.
- E3 measures seconds from warehouse time zero to the last pallet seal. Both designs use seven robots, four seconds of maximum delay and through notice. Match all three arrival draws within a warehouse and average each method before taking differences. Resample the ten warehouse means as paired observations. The arrival seed for draw d in warehouse g is 2027470000 + 100 times (3 times (g - 1) + d). Keep the same paired resample indices for the four contrasts.
- E2, E3 and E4 use separate Bonferroni families. Within each family keep the two primary contrasts. Split 0.05 into two error budgets of 0.025. Each two-sided interval uses tails 0.0125 and 0.9875. This targets 95% simultaneous coverage when both marginal procedures achieve their nominal coverage. The ten-warehouse pilot and the earlier choice of an additional condition do not establish that assumption. The secondary and reference intervals are descriptive.
- E4 time uses seconds on the same request, conditional on both methods completing automatically. Form the local pair separately with rebuildFree, archived rebuildAmple and rebuild. No manual duration is imputed. Report each denominator with handoff counts, phases and causes. The Figure 07 bars use the intersection completed by rebuild, rebuildFree, restore and local in each tier. This intersection does not determine the primary time pairs.
- E4 moves uses all available requests. A full rebuild must unload n cartons and replace the n - r survivors. Compare local moves with 2n - r regardless of whether any rebuild works. If local hands off, add that same bound to the moves already made. The signed excess then equals the sunk moves. This is a penalty convention. It gives no time bound. The remaining five classes and pooled requests are exploratory. Pool by request, without treating multiple requests from one order as independent observations for inference.

## Calculation

Call `rap.pairedSummary(a,b,seed,confidence)` (default 0.95) on two finite numeric vectors with the same length of at least two. The seed is a positive integer no greater than 4294944442. Count better, worse and tied by the sign of each exact difference. The worst increase is the largest positive difference, or zero when none is positive. Report the median and mean separately. All three intervals target the mean.

Use the project word stream after 1000 warm-up steps. The 10000 paired resamples each have the original sample size. For two distinct values, the count of the larger value is binomial with probability equal to its empirical share. MATLAB centers the mass recurrence at the mode. Python compares raw integer words against exact cumulative probability thresholds. This uses one draw per replicate. Otherwise draw paired indices with replacement. A block holds at most ten million words. Continue at the next allowed seed if another block is needed. For a constant vector all replicates have the same value. Store its point and the constant flag. A constant observed sample can arise from a nonconstant population.

Use linear interpolation between adjacent order statistics at zero-based position (m - 1) p for m ordered values.

1. Percentile uses the two target quantiles of the resampled means. They are 0.025 and 0.975 for a 95% interval or 0.0125 and 0.9875 for a 97.5% interval. Apply the same target tails in the next two methods.
2. BCa uses the fraction below the observed mean plus half the equal fraction. On the two-point path compare integer counts. For general vectors use a tie allowance of 32 n times the floating spacing at the maximum of one and the largest absolute difference. Clip the fraction to [0.5 / 10000, 1 - 0.5 / 10000] and take its normal quantile z0. For deviations d from the mean, acceleration is the sum of cubes divided by six times the sum of squares to the power 1.5. This is the jackknife acceleration for a mean. For each normal tail quantile z, use the normal CDF at z0 + (z0 + z) / (1 - acceleration times (z0 + z)). Reject a singular adjustment.
3. Studentized uses the usual sample standard deviation divided by the square root of the sample size. Form each resampled mean minus the original mean, divided by the resampled standard error. Retain all replicates for the other two methods. Exclude zero-spread pivots only, record the usable count and refuse a nonconstant sample without any usable pivot. Subtract the upper and lower pivot quantiles times the original standard error from the original mean, in that order.

The [synthetic coverage study](../results/p5_interval_study.md) reports lower and upper misses separately. Each of the four artificial shapes runs at 50, 200 and 500 observations with 2000 samples per cell. The mean of the skew85 distribution is 0.85 times -0.52 plus 0.15 times 1.83, or -0.1675. The two costs come from the rounded figures in [limitations](limitations.md). They do not reproduce an order distribution. No empirical gate difference is a study input. No method wins by construction or by a rule in the software.

## Hand controls

1. Differences -2, 0 and 2 sum to zero. The middle value is zero. One observation improves, one worsens and one ties. The largest increase is two.
2. Pair 4 and 1 against 2 and 3. The differences are 2 and -2. Enumerating the four equally likely ordered pairs gives means 2, 0, 0 and -2. Only mixed pairs have positive spread. Both mixed pivots equal zero. Three copies of 4 against three copies of 7 instead give a constant -3 with no increase.
3. Stack A, B, C from the bottom up with independent request probabilities 0.10, 0.20 and 0.05. With one request, move 2, 1 or 0 other cartons respectively. B contributes 0.80 times 0.10. C contributes 0.95 times (1 - 0.90 times 0.80). The total is 0.346. Adding all three lower-to-upper pairs yields 0.10 + 0.10 + 0.20, or 0.400. The shared blocker accounts for part of the difference.

### Quantile sensitivity check

The earlier discrete controls contain repeated order statistics. For the 11 pairs in statisticsTest with seed 20275046, the upper percentile rank on a zero-based scale is 9999 times 0.975, or 9749.025. Interpolate between sorted positions 9749 and 9750. The result is 17.4127727273. Losing one rank unit in the multiplier gives 17.3997727273. Both implementations test all six endpoints for this control.

## Figures and tables

From the checkout with the published local reports, run the following in MATLAB.

```matlab
addpath('tools')
folder = make_figures()
```

Each MATLAB export must win an exclusive directory creation before opening a file. The two paired warehouse runs include their first and last indices in the folder name. An existing directory or a simultaneous claim fails closed. Use distinct accepted logs for the comparison.

The first complete v65 set goes to `out/figures-v65`. A repeat creates a fresh dated subfolder there. Each chart has a 3000 by 1900 PNG at 300 dpi, a 720 by 456 point SVG, a data CSV and a one-paragraph caption. The page uses shapes, line patterns, text and a colorblind-oriented palette. Negative and positive values carry explicit signs. Only the tradeoff panel truncates a strictly positive axis, and it shows the omitted range boundary. The palette encoder preserves the printed pixel grid. The archive size limit is checked on each image. Review the output visually after regeneration. See `paired.csv` for the original contrast families, roles, nominal coverage, designs, complete pairs, handoffs and interval endpoints. The additional E2 comparisons appear in `e2_conditions.csv`.

In Python use the first output by default.

```text
python -B tools/figure_report.py --compare
python -B tools/make_tables.py
python -B tools/make_tables.py --compare
```

For another complete run add `--figures <returned-folder>` on all three commands and use a new `--folder <table-folder>` on the last two. The tables and gallery are under `out/tables-v65` by default. Earlier output folders remain unchanged. Existing changed files are never replaced. A partial render, for example `make_figures('pilot','results','out/detail',[5 7])`, is for inspection only. It cannot produce a complete index. Figure generation reads neither the original dataset nor any stage checkpoints.

| Panels | Evidence and display rule |
|---|---|
| 1, 2 | Pull service points from the island, express, heavy and oversize maps. The scale is one metre per cell. Use exact request subsets for the three-carton control. |
| 3 | E1 per-pallet independent formula, sampled mean, pair sum and excess. Within each rate show every pallet up to 160. For a larger panel sort by formula, order and pallet. Take consecutive groups of width ceil(pallet count / 160), including a short final group. Rank zero identifies a bin. Preserve its count and use weighted sums divided by order count for the right panel and tables. |
| 4, 5 | Figure 04 includes eight selections. Figure 05 keeps two primary panels on the same vertical axis, sorted by the first contrast and order rank. Its footer reports two tight-limit differences. The 112 rows in `e2_conditions.csv` retain the original 48 estimates and add 64 supporting comparisons. The tables separate the retrospective Gate 1 results from these pilot rows. |
| 6, 7 | E3 shows 2, 3, 4 and 6 slots first, then fleet, delay and notice. E4 separates the four-policy intersection from each local pair and from the unconditional move difference. The 28 rows of `e4_comparisons.csv` retain coverage, handoff phases and causes, means, medians and signs across six classes and the pooled requests. |
| 8, 9 | E5 compares each level to its own control. E8 retains the same target in all seven locations. An incomplete paired roster stops the display. |
| 10 | E6 counts first-pass signatures once per source. Invalid proposals consume slots. Duration alerts can include waiting for recovery after the last departure. |
| 11 | E7 total durations use the timing CSV. Some schedules have no gap below 100 mm. Get every closest gap from the receipt and check against all rows in the thresholded clearance CSV. The gaps are sampled. |
| 12 | Gate 2 counts automated recalls and separately requires every lower case plus three clean audits. Gate 3 counts all six checks. Gate 4 counts the recorded per-case decisions on each attempt. |

### Locked future input

The formal option checks the undecided interval before opening any result. The user must decide between percentile, bca and studentized before seeing the reserved sample. Changing a different field fails the digest check. The future input contract is an authorized export directory with the same columns as the pilots, a formal label, an orderRank column in place of tuningRank for the 500 pallet observations, and a _formal.csv suffix replacing _pilot.csv. The E2 export would need all seven previous selections, both thirteen-plan selections and the effective limits in the e2_all files. The E4 export must retain the four policies, the fixed ample reference, request counts, charged movements and stop fields in the free file. Keep the historical files for E6, E7 and the gates. The future command is `make_figures('formal',exportFolder)` with `--mode formal --source <export-folder>` on both Python tools. Selecting an interval never authorizes access, launches a simulation or changes any order guard. No final export was accessed or tested. Future review must revisit the format and layout if the export protocol changes.
