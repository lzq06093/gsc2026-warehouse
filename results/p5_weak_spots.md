# E6 | Offline scenario discovery

All three sources had 60 attempts. Rejections consumed their assigned slots. These counts describe one synthetic discovery experiment on a local machine. No AI system selected actions inside the warehouse. No fourth panel was supplied.

| Pass | Source | Admitted | Invalid | First hit | Attempts L0/1/2/3/4 | Groups L1/2/3/4 | Groups | At least 3x |
|---|---|---:|---:|---:|---|---|---:|---:|
| before | random | 51 | 9 | 1 | 29/22/0/0/0 | 21/0/0/0 | 21 | 2 |
| before | rule | 60 | 0 | 5 | 49/11/0/0/0 | 10/0/0/0 | 10 | 0 |
| before | ai | 60 | 0 | 13 | 44/16/0/0/0 | 16/0/0/0 | 16 | 6 |
| after | random | 51 | 9 | 1 | 29/22/0/0/0 | 21/0/0/0 | 21 | 2 |
| after | rule | 60 | 0 | 5 | 49/11/0/0/0 | 10/0/0/0 | 10 | 0 |
| after | ai | 60 | 0 | 13 | 44/16/0/0/0 | 16/0/0/0 | 16 | 6 |

First hit is one-based. A dash denotes no hit. Counts use the highest level per proposal. The threefold sensitivity counts duration ratios even if another check outranks the delay. The [row file](p5_weak_spots.csv) contains every attempt, reason for rejection and cumulative count.

## Discovery curves

| Pass | Source | 10 | 20 | 30 | 40 | 50 | 60 |
|---|---|---:|---:|---:|---:|---:|---:|
| before | random | 5 | 8 | 14 | 18 | 20 | 21 |
| before | rule | 1 | 2 | 4 | 5 | 10 | 10 |
| before | ai | 0 | 4 | 5 | 8 | 9 | 16 |
| after | random | 5 | 8 | 14 | 18 | 20 | 21 |
| after | rule | 1 | 2 | 4 | 5 | 10 | 10 |
| after | ai | 0 | 4 | 5 | 8 | 9 | 16 |

## Reading the duration alerts

The highest count of distinct signatures in this run came from random proposals. Codex found fewer groups than random inputs and more than the fixed rules. All alerts concern full model duration. A signature describes an observed combination of settings. Many related combinations can expose the same timing mechanism. They should not be counted as independently established programming errors.

The model clock continues through a scheduled recovery or reopening even when ordinary shipping has ended. The following diagnostic was added after discovery. It compares the last shipment of an ordinary order with that in the corresponding reference. It leaves all prespecified scores intact.

| Source | Later | Same | Earlier | No ordinary shipment in one history |
|---|---:|---:|---:|---:|
| random | 5 | 13 | 0 | 4 |
| rule | 11 | 0 | 0 | 0 |
| ai | 16 | 0 | 0 | 0 |

The last ordinary event in flagged runs was 2 times AisleReopening, 31 times Depart, 16 times RobotRecovery. The full completion clock includes side freight. The shipment diagnostic only measures ordinary freight. A cancellation or full withdrawal can leave no such shipment.

## Findings, reproductions and replay

The 49 alerted proposals formed 46 groups across the three sources. The same group counts once in each source where it appears. Every signature starts with double and the ordinary warehouse as the location. The table gives all remaining components. The first attempt in round order was minimized under the original v44 single-deletion rules. Each minimized case still failed the twofold duration screen. The automated regression verifies this classification and the duration pair. Level 1 permits recording the observation. No controller, deadline, battery, loading rule or score was changed to clear an alert. Replay refers to the complete input roster.

| First attempt | All hits | Incident families | Cartons left | Attempts / final pass | Reduced clean / challenge s | Replay |
|---|---|---|---:|---:|---:|---|
| random01 | random01 | recall+stop+closure+battery+change+oversize | 2 | 86 / 7 | 1800 / 3692 | L1 persists |
| random02 | random02 | recall+unreadable+stop+failure+closure+battery+change+heavy+supply | 3 | 106 / 9 | 1800 / 4048 | L1 persists |
| rule05 | rule05, ai46, rule60 | recall+battery | 1 | 19 / 1 | 1800 / 3600 | L1 persists |
| random06 | random06 | recall+unreadable+stop+battery+heavy+supply | 3 | 65 / 7 | 1800 / 3957 | L1 persists |
| random09 | random09 | recall+failure+closure+battery+urgent+change+heavy+oversize | 2 | 44 / 7 | 1800 / 3825 | L1 persists |
| random10 | random10 | stop+failure+closure+battery+change+heavy+supply | 2 | 61 / 6 | 1800 / 5021 | L1 persists |
| random11 | random11 | recall+stop+failure+battery+change+heavy+oversize+supply | 2 | 46 / 7 | 1800 / 4239 | L1 persists |
| random13 | random13 | recall+unreadable+failure+battery+urgent+heavy+oversize+supply | 1 | 4 / 4 | 1800 / 3800 | L1 persists |
| ai13 | ai13 | unreadable+stop+failure+supply | 5 | 14 / 9 | 1800 / 3600 | L1 persists |
| rule14 | rule14 | unreadable+battery | 1 | 18 / 1 | 1800 / 3600 | L1 persists |
| ai14 | ai14 | recall+stop+failure+battery+supply | 1 | 35 / 3 | 1800 / 3600 | L1 persists |
| ai15 | ai15 | stop+battery+change+supply | 7 | 12 / 12 | 1800 / 3600 | L1 persists |
| random18 | random18 | recall+unreadable+failure+battery+urgent+change+heavy+supply | 5 | 146 / 10 | 1800 / 3600 | L1 persists |
| ai18 | ai18 | unreadable+stop+battery+supply | 2 | 24 / 4 | 1800 / 3600 | L1 persists |
| rule22 | rule22 | stop+battery | 1 | 11 / 1 | 1800 / 3600 | L1 persists |
| random23 | random23 | unreadable+stop+failure+closure+battery+urgent+oversize+supply | 1 | 66 / 5 | 1800 / 3677 | L1 persists |
| ai23 | ai23 | recall+failure+supply | 13 | 26 / 19 | 1800 / 3600 | L1 persists |
| random25 | random25 | recall+unreadable+stop+failure+battery+change+heavy+supply | 3 | 63 / 9 | 1800 / 4379 | L1 persists |
| random26 | random26 | recall+unreadable+stop+battery+change | 2 | 21 / 6 | 1800 / 3701 | L1 persists |
| random28 | random28 | recall+unreadable+stop+failure+battery+urgent+change+heavy+oversize | 3 | 115 / 10 | 1800 / 4000 | L1 persists |
| random29 | random29, random60 | recall+stop+failure+closure+battery+urgent+change+heavy+supply | 3 | 67 / 9 | 1800 / 3600 | L1 persists |
| rule29 | rule29 | failure+battery | 1 | 11 / 1 | 1800 / 3600 | L1 persists |
| random30 | random30 | stop+failure+closure+battery+oversize | 1 | 40 / 4 | 1800 / 3976 | L1 persists |
| random32 | random32 | recall+failure+battery+urgent+change+heavy+oversize | 2 | 90 / 6 | 1800 / 4206 | L1 persists |
| ai32 | ai32 | failure+heavy | 3 | 18 / 5 | 1800 / 3600 | L1 persists |
| ai33 | ai33 | failure+change+heavy+supply | 2 | 18 / 4 | 1800 / 3600 | L1 persists |
| random35 | random35 | recall+unreadable+stop+failure+battery+change+heavy+oversize+supply | 3 | 143 / 10 | 1800 / 3881 | L1 persists |
| rule35 | rule35 | closure+battery | 1 | 11 / 1 | 1800 / 3600 | L1 persists |
| random36 | random36 | recall+unreadable+failure+closure+battery+urgent+change+heavy+oversize | 3 | 151 / 9 | 1800 / 4181 | L1 persists |
| ai37 | ai37 | failure+closure+battery+supply | 1 | 11 / 2 | 1800 / 3600 | L1 persists |
| random39 | random39 | recall+unreadable+stop+failure+closure+battery+heavy+oversize+supply | 3 | 189 / 9 | 1800 / 4551 | L1 persists |
| rule41 | rule41 | battery+urgent | 2 | 19 / 2 | 1800 / 3600 | L1 persists |
| rule42 | rule42 | battery+change | 2 | 28 / 3 | 1800 / 3600 | L1 persists |
| rule43 | rule43 | battery+heavy | 1 | 12 / 0 | 1800 / 3600 | L1 persists |
| random44 | random44 | unreadable+stop+failure+closure+battery+change+oversize+supply | 2 | 86 / 8 | 1800 / 4131 | L1 persists |
| rule44 | rule44 | battery+oversize | 1 | 11 / 1 | 1800 / 3600 | L1 persists |
| rule45 | rule45 | battery+supply | 1 | 5 / 0 | 1800 / 3600 | L1 persists |
| random48 | random48 | recall+unreadable+stop+failure+battery+urgent+supply | 2 | 117 / 6 | 1800 / 4106 | L1 persists |
| random51 | random51 | stop+failure+closure+battery+urgent+change+heavy+oversize | 1 | 46 / 5 | 1800 / 4020 | L1 persists |
| ai51 | ai51 | recall+battery+oversize+supply | 1 | 12 / 2 | 1800 / 3600 | L1 persists |
| ai53 | ai53 | stop+oversize | 1 | 11 / 2 | 1800 / 5400 | L1 persists |
| ai55 | ai55 | unreadable+stop+closure+battery+supply | 6 | 40 / 11 | 1800 / 3600 | L1 persists |
| ai56 | ai56 | recall+stop+supply | 1 | 29 / 2 | 1800 / 3860 | L1 persists |
| ai57 | ai57 | stop+failure+battery | 2 | 10 / 4 | 1800 / 3809 | L1 persists |
| ai58 | ai58 | recall+failure+battery+heavy+supply | 19 | 56 / 24 | 1800 / 3600 | L1 persists |
| ai59 | ai59 | stop+failure+closure+battery+change+supply | 1 | 38 / 4 | 1800 / 3960 | L1 persists |

## Independent replay correction

The original reader raised a return timing error in random20 and random60. In both, the carton had already returned by the time the public request arrived. The two programs had identical event histories and completion dates. A hand-built test reproduced the reader failure. The E6-only check requires proof of the withdrawal, its completed physical move, continuous custody and the later acknowledgement. Nine damaged examples were rejected. All 342 complete histories in each pass passed verification with the corrected reader. The original observations remain intact. No level 2, 3 or 4 outcome was observed.

The sample is small and the cases are related. Random sampling may produce invalid combinations. A larger observed count is not evidence of a statistically significant advantage. The replay uses the same observed inputs and is a regression check. Only the initial pass measures discovery. The observations cannot establish safety on unseen inputs.

See [methods and limitations](../docs/weak_spots.md) for definitions and [the review guide](../docs/review_v49.md) for replay checks. Repeat the complete panel after major changes.
