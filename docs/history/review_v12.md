# P1 T4 v12 review guide

This release evaluates expected restacking cost (ERC) and ranks positions for the caller's fixed sequence. It uses **synthetic recall probabilities** throughout. The [data model](../data_model.md#expected-restacking-cost) defines the direction of D, arithmetic and tie order. No loading-order search, method comparison, optimizer or new stage is included.

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `c637788118cdbf5cf` |
| S2 | `c9c8fe0401de9e053` |

## Trace a decision

1. For each potential lift, the MATLAB implementation tests vertical clearance and overlap on both horizontal axes. It closes the directed relation through each intermediate box. Air gaps count. A box reached through more than one path contributes once.
2. For each incoming footprint, collect direct lower boxes and their complete lower sets. The number of opposite flags is the mixed count. Multiply survival factors in ascending order of the lower synthetic recall probabilities. Only the incoming charge changes the pallet total.
3. Add the weighted charge to the top elevation and then add the weighted mixed count. Break equal scores by z, x+y, x and angle. Test inherited support in that order. The zero-weight path reuses the original candidate ordering.
4. Reconstruct each completed pallet from its records and original dimensions. Compare its total with the sum of actual insertion increments. Neither the ledger nor the completed plan stores derived costs.

In the four-box example B affects D through C even though the footprints of B and D only meet at an edge. The costs of C and D are 0.20592 and 0.205124. In the three-box switch example, a mixed weight of 100 with zero ERC weight produces two scores of 500. The smaller z wins.

## Diagnostic order

The independent plan checker is unchanged. It reports record, boxes, pallets, sequence, rotation, outside, height, weight, overlap, support, balance, order and totals in that order. An invalid plan cannot be evaluated by `rap.planErc`. The checker derives physical geometry separately from the packing functions. The existing placement and pallet schemas remain unchanged.

## Independent evidence

Run the [offline checks](../../README.md#offline-checks). The Python reference uses rational arithmetic. It simulates recursive vertical removal to find the boxes moved for each target. It sums exact joint outcome masses over all recall subsets, counting a moved, unrecalled box once. Candidate costs use disjoint first-recall events. Every completed synthetic pallet is small enough to cross-check the incremental result by exhaustive enumeration.

- 50 lift scenes span 1 to 12 boxes. Direct edges alone change 41 answers. Contact-only edges also change 41.
- 18 ranking scenes contain at most 48 candidates each. Nine involve indirect predecessors and nine include a mixed count of at least two. Unequal scores must differ by more than 1e-6 in the reference calculations, including during order construction.
- 23 weighted orders span 1 to 40 boxes. Nine use only the ERC weight, six only the mixed weight and eight both. The two single-weight groups differ from the zero-weight plan in five and four cases respectively. Five orders bypass an unstable candidate. Four need multiple pallets.
- The checker tests ten incorrect rules separately. It also checks the exact fixture bytes, frozen geometry, plan checker, earlier suites and stage inputs. MATLAB compares all 15 previous good plans to both forms of zero weighting.

## Timing and interpretation

The fifth suite writes six `V12_PACK_ORDER` lines to the tests transcript of the S1 summary. The v11 dimension and mass seeds are 20261230 for 43 boxes and 20261231 for 90 boxes. The sequence seeds add 100. The synthetic recall probabilities use `rap.assignRecall` at mean 0.03 with seed 100001, matching the original synthetic order builder at shuffled rank 1.

For each size the weights are [0 0], [2000 0] and [0 100]. Each pair receives one warm-up and five timed calls. Input generation and the independent audit are outside the timed interval. Each call must reproduce the warm-up plan. Record the median and samples without imposing a speed threshold. These synthetic timing cases do not establish performance on the dataset. Report the raw stage status and the local development decision separately.
