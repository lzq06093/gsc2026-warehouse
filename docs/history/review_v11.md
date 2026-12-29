# P1 T3 v11 review guide

This release implements whole-order loading and an independent audit of the [approved section 6.5 records](../data_model.md#placement-and-pallet-records). The caller supplies the input permutation. The score uses only top elevation. Recall costs, loading-order selection and shipping decisions remain outside this release.

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `c3ed87d88081d4b8a` |
| S2 | `c9c8fe0401de9e053` |

## Reconstruct the decision

1. Validate the order and the full permutation. Check every box against an empty pallet, including its allowed angles and mass.
2. For a single pallet, ask the frozen geometry functions for top-down candidates and try each in order. The keys are top elevation, z, x+y, x and angle. The first candidate meeting the inherited center clearance and contact requirements wins. Store its support polygon for subsequent boxes.
3. Carry each miss to the next pass while continuing to try all later boxes. The next pass starts with a fresh deck and the deferred list in arrival order. The recorded mass and the limit check both add weights sequentially. Keep the original order and box ledger unchanged.

The fourth hand example illustrates the center test. The fourth box can rest at (700, 0, 300) by contact area alone. Its center lies beyond the inherited support. The next row at (0, 0, 500) is stable and gives a top of 600 mm.

## Independent audit

`rap.checkPlan` takes the original order and the reported plan. It reconstructs spans from each reported angle and maps IDs to the original dimensions and masses. It computes pairwise overlap tables for all three axes. Only earlier boxes on the same pallet can contribute support. A box inserted under one already loaded violates the top-down rule.

For inherited support the audit enumerates contained corners, polygon vertices and boundary crossings. It uses MATLAB's convex hull and point-in-polygon routines and projects the center onto each finite edge segment. Physical contact is measured independently of the inherited region. Low contact and a failed center check are mutually exclusive diagnostics for a given box.

The offline checker walks the MATLAB package calls from the auditor, including local function bodies and literal handles. It rejects calls to the four placement functions and indirect dispatch. The external package dependencies are the order validator, box validator and shared configuration.

## Diagnostic order

Each message starts with its code and identifies the affected record. A valid plan returns `strings(0,1)`. Messages follow the table order, then pallet and box order. Repeated issues for a box are collapsed within a code. Each intersecting pair gets its own message. Malformed records do not prevent the inspection of independent records.

| Code | Check |
|---|---|
| record | Required fields, types, shapes, finite values and Closed state |
| boxes | Missing, duplicate or foreign box IDs |
| pallets | Consecutive pallet IDs, order ownership, references and nonempty pallets |
| sequence | One occurrence per local rank and agreement with the ordered box list |
| rotation | Allowed box angles |
| outside | Horizontal bounds and deck level |
| height | Actual top elevation |
| weight | Accumulated box mass |
| overlap | More than the configured tolerance on all three axes |
| support | Actual contact fraction below the minimum, including floating boxes |
| balance | Sufficient contact but insufficient inherited center clearance |
| order | Insertion below an earlier box with overlapping footprint |
| totals | Recorded mass or top differs beyond its comparison tolerance |

## Synthetic evidence

Run both [offline checks](../../README.md#offline-checks). The Python reference uses exact rational geometry and fixed shuffles. It generates 15 orders ranging from 1 to 40 boxes. Nine use multiple pallets and six bypass a candidate for insufficient center clearance. A separate Python checker audits the finished records by clipping inherited regions and building monotone hulls. It checks all good plans and all 35 damaged plans. The fixture includes the expected secondary diagnostics of each change.

The checker tests five incorrect loading decisions individually. It also removes each of the thirteen diagnostics in isolation. Each removal must leave at least one damaged plan with no reported fault. The v10 geometric functions, geometry fixture and original tests are checked against frozen digests. S1 runs the original four suites with additional packing methods.

For timing, find `V11_PACK_ORDER` in the tests transcript of the S1 summary. The 43-box and 90-box inputs use `rap.seededOrder` with seeds 20261230 and 20261231. The arrival permutations use those seeds plus 100. Each measurement includes the complete call to `rap.packOrder`, including validation. Generation, warm-up and independent audit are outside the timed interval. Each of five calls must reproduce the warm-up plan. Report the median and sample range without a speed threshold. S1 stage completion and the launcher's local development decision remain separate.
