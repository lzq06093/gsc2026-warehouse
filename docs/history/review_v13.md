# P1 T5 v13 review guide

This release implements loading order, the fixed catalog of five methods and a single-order runner. See [the exact settings and result schema](../data_model.md#loading-and-method-settings). Every example uses synthetic recall probabilities. No optimization, tuning or dataset comparison is performed.

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `cdd2b889b1755cca5` |
| S2 | `c9c8fe0401de9e053` |

## Worked example

The eight-box example starts with indices 3, 4, 6, 2, 8, 1, 5, 7. Its first three high-risk boxes are 4, 2 and 5. A share of one half postpones two of them, preserving the relative order of both groups. The resulting indices are 3, 6, 8, 1, 5, 7, 4, 2.

The example deliberately distinguishes equal summary values from equal plans. B0 and B2-1 both give one pallet, ERC 0.2239 and a top of 550 mm. Their placements differ. The tests therefore compare every field of the placement and pallet records. The two catalog pairs with identical numeric settings must reproduce identical plans despite their distinct labels.

## Diagnostic order

The independent checker still reports record, boxes, pallets, sequence, rotation, outside, height, weight, overlap, support, balance, order and totals in that order. The runner counts every message. A nonempty list leaves the cost at NaN and returns the plan for inspection. A clean audit permits cost evaluation. The existing checker, geometry, cost functions, prior suites and their fixtures remain unchanged.

## Reproduce the reference checks

Run both [offline commands](../../README.md#offline-checks). The MATLAB ordering function sorts numeric keys with a lexical ID rank and uses a cumulative flag count. The independent Python reference groups boxes by area and height, resolves IDs within each group and uses integer quotient and remainder for rounding. Nine separate incorrect rules must each change at least one answer.

- The 32 sequence examples have 1 to 90 boxes and nine shares apiece. Each row stores an ID suffix, three dimensions in mm and a high-risk flag. Expected indices refer to the shuffled input rows. A second shuffle checks that the ID order is invariant.
- Ten complete synthetic orders have 5 to 40 boxes. Eight have at most 12. Each runs all 33 settings against the previous exact packing and ERC references. All ten have at least four distinct plans and seven vary in pallet count. These are correctness witnesses only.
- The 330 links reference 82 plans stored once per order. Each link carries the configuration ID and a one-based plan index. Each position row stores the box ID suffix, pallet index, local sequence, x, y, z and angle. The decoder reconstructs the box ID with the SYN prefix and three digits and looks up the pallet ID in the full pallet records. MATLAB compares the decoded structures exactly, checks the audit and allows an absolute ERC error of at most 1e-9.

## Timing

Look for the two `V13_RUN_CONFIG` lines in the S1 tests transcript. The v12 input seeds are 20261230 for 43 boxes and 20261231 for 90 boxes. Both keep the v12 synthetic recall probabilities at mean 0.03 with seed 100001. Each configuration supplies its own loading order.

Measure each complete `rap.runConfig` call once in catalog order. Exclude input and catalog construction. Record all 33 durations in seconds, their median, maximum and the ID of the longest call. There is no speed threshold. These samples do not support a comparison of method quality. The development verdict remains separate from the raw S1 status.
