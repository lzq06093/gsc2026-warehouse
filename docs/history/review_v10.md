# P1 T3 v10 review guide

This release implements two numeric geometry functions from sections 4.1, 4.4 and 4.5 of the P1 instructions. It adds a fourth suite to S1. The stage registry, the framework and the S2 computation are unchanged. See the [numeric interface](../data_model.md#numeric-packing-geometry) and [version manifest](../../stage_versions.json).

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `c1f8143d99d7eb7e1` |
| S2 | `c9c8fe0401de9e053` |

## Two decisions

1. `rap.candidates` constructs each axis from both deck alignments and both ends of every placed box, with and without subtracting the new span. It removes duplicates and out-of-bounds coordinates. For each orientation it tabulates overlap lengths on each axis. A first pass over the boxes raises each overlapping grid cell to the highest top. A second pass sums contact areas at that height. Uncovered cells sit on the deck. Apply the weight, height and minimum area limits inclusively and sort by the five specified keys. A fixed input order makes the sums reproducible.
2. `rap.supportPolygon` measures actual contact area separately from inherited support. For each touching box, clip its support polygon to the new footprint using four Sutherland-Hodgman passes. Merge vertices within the configured Euclidean tolerance in lexicographic order. Build the convex hull with Andrew's monotone chain. The cross product divided by edge length gives the signed inward distance of the center. Every distance must meet the clearance threshold. A center failure can coexist with full physical contact.

The candidate list intentionally defers the second decision. No placement or pallet records, packing policy, plan checker or new stage are defined. The functions assume that the supplied stack is consistent.

## Independent comparisons

The v10 brief replaces the 1 mm grid check in section 9 with exact rational arithmetic. `tools/reference_packing.py` uses Python's `Fraction` for the geometric decisions. It collects enclosed vertices and pairwise segment intersections, wraps the hull by gift wrapping and checks the signed side and squared distance to each edge. It evaluates each drop separately by scanning the placed boxes. It uses the existing seeded shuffle for synthetic integer dimensions.

- The 90 support cases span at least three layers. Of these, 38 pass, 12 fail area alone, 28 fail center alone and 12 fail both. Thirty have diagonal edges. The generator excludes center distances below 0.01 mm. Separate MATLAB examples exercise the tolerance boundaries.
- The 26 candidate cases cover each stack size from zero through twelve, including height and load rejections. Compare every row in order, including the angle.
- `python -B tools/verify_t1.py` checks reproducible fixture bytes. It changes seven support rules and nineteen candidate rules individually. Each must change a verdict or an ordered list, respectively.
- `tests/packingTest.m` checks the four worked examples, each fixture, repeatability, row reordering, invalid inputs and degenerate geometry. It compares the vertex count, coordinates within 1e-6 mm, ratios within 1e-12 and exact logical decisions. The diagonal example puts each of D and E on the same initial stack separately.

## Run evidence

Follow the [S1 instructions](../../README.md#windows-development-run) in a fresh run. S1 needs no external dataset. Compare the reported test count against the four source suites. Inspect the raw stage status separately from the launcher's development verdict.

Look for `V10_CANDIDATES_90` in the test transcript in the S1 summary. The synthetic scene has 90 floor boxes in ten columns and nine rows with varying dimensions and offsets. The incoming box measures 80 by 55 by 100 mm, weighs 5 kg and may turn through 90 degrees. The existing load is 450 kg. After one warm-up, the test times seven individual calls and checks each output against the warm-up result. The transcript records row count, median and all seven durations in seconds. There is no timing threshold.
