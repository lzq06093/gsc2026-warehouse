# P1 T6 v15 review guide

This release implements the tuning and paired comparison calculations using synthetic recall probabilities. It reads no external orders during S1. It registers no additional stage, freezes no settings and makes no gate decision. The [data model](../data_model.md#tuning-and-paired-comparisons) enumerates the seven conventions established by the v15 brief separately from instruction 06.

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `cf80837522abadcdb` |
| S2 | `c9c8fe0401de9e053` |

## Trace the calculation

For each family, compare every four-setting combination with B0 included. Record all 70 means and the number tied for the minimum. The synthetic formula example selects B2 as the simple rule. M1 has five tied groups. The selected group is the earliest of those five.

In the comparison, choose the simple plan first and use its actual pallet count for both proposals. In the four-order example the simple plan for B uses two pallets. All five M1R options need at least three, so the comparison must retain B and flag the excess under both budgets. The loose and tight M1R differences average -0.075 and -0.025 respectively.

## Reproduce the evidence

Follow the [offline checks](../../README.md#offline-checks). The Python reference uses fractions for plan costs and group means, and common integer units for exact bootstrap sums. It integrates the Student density numerically using Simpson's rule after a tangent substitution. Bisection locates the two-sided critical value independently of MATLAB's inverse beta calculation.

- For tuning, the seed is 20271000 plus the number of orders. Sizes are 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 17, 19, 21, 23, 25, 28, 31, 36, 43 and 50.
- For comparisons, the seed is 20272000 plus the size. Sizes are 2, 3, 5, 7, 11, 19, 32 and 200. Each comparison uses the corresponding tuning seed from the first eight tuning cases.
- Generate a permutation of 66n with the existing seeded shuffle. Consume consecutive pairs in order-major, then configuration-major order. Subtract one from each value. The first residue modulo three plus one yields pallets. The second residue modulo six divided by eight yields ERC. This small set of values exercises ties.
- The fixture stores answers and seeds. Divide stored group totals by the recorded units to recover the 70 means per family. A comparison stores the two one-based selected columns and overrun indicator per order for each of the four results. The tests recover each ID, count, cost and difference from those columns in the regenerated inputs.
- For the ten earlier synthetic orders, MATLAB executes all 330 settings and gives each order a distinct synthetic ID. Python uses the existing reference plan links independently. Both tuning and comparison results must match.
- The checker substitutes twelve incorrect choices one at a time. The tests also replay the shuffle from the bootstrap words and check that joint and separate columns agree exactly.

## Diagnostic order

The underlying plan checker still reports record, boxes, pallets, sequence, rotation, outside, height, weight, overlap, support, balance, order and totals. A NaN cost from an invalid plan rejects the run table before tuning. The comparison checks all 16 selected IDs, even for the simple family that was not chosen.

## Timing and interpretation

Find the single `V15_COMPARE` line in the S1 tests transcript. It measures one call to `rap.comparePlans` for the 200-order table and all four comparisons, including 10,000 paired resamples. Input construction, tuning and packing are outside this interval. The synthetic values demonstrate calculation correctness only. Report the raw S1 status and local development decision separately.
