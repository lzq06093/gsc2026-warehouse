# P1 T5 v14 review guide

The [small-grid model](../data_model.md#small-grid-lower-bound) is limited to one pallet on a 3 by 2 by 5 grid. It gives a **lower bound** under an 80% contact requirement. The solver omits the support polygon. Stable packing can require a higher cost. The experiment uses synthetic recall probabilities and does not tune any setting.

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `cfbee560d22e76fa4` |
| S2 | `c9c8fe0401de9e053` |

## Fixed sample

Use one `seeded_order(30000, 20270901)` stream, subtracting one from every output. Read four successive values per box. The length is one plus the first residue modulo 3. Width and height are one plus the next two residues modulo 2. The fourth residue modulo 10 gives a high-risk flag for 0, 1 or 2. The stream length is divisible by 3, 2 and 10. Use grid units of 400, 400 and 300 mm. Each box weighs 20 kg and permits 0 and 90 degrees. As in the worked examples, high and ordinary synthetic recall probabilities are 0.20 and 0.01.

Consume whole orders of each size until accepting 5 three-box, 7 four-box, 8 five-box and 10 six-box cases in that order. Reject only a volume outside 12 through 30 grid cells or a single common risk value. Never reset the stream. Cases store the original draw number. All 30 inputs were fixed in 46 draws before computing any answer. The fixture encodes each box as [length, width, height, risk percent]. JSON null represents an unavailable cost or difference.

## Independent reference

The Python search considers every remaining box, distinct allowed orientation and horizontal grid position. A new box descends to the highest covered column. At that level enough columns must support its footprint. The state stores remaining boxes, the six column heights and the lower-set masks carried by those columns. Identical states have the same possible future drops and costs. Union of the masks captures indirect obstruction and counts shared ancestors only once.

All charges are exact fractions. The inner loop uses integer multiples of 1/100^n for n boxes. A volume bound prunes impossible states. Nonnegative future charges permit pruning once the current best cannot improve. The reference reuses the v13 loading rules and v12 exact packing and ERC checks for the method side. Only one-pallet outcomes are compared.

The offline verifier replays every draw, checks the fixture bytes, checks the three solver tolerances and changes seven reference rules independently. Witnesses may come from the four worked examples or the fixed sample. The worked fourth order illustrates why pallet count matters. B0 has ERC 0.646 on one pallet against the grid lower bound of 0.5244. M1R-3 through M1R-8 use two pallets and their ERC of 0.16 is ineligible.

## Diagnostic order

The full plan checker still reports record, boxes, pallets, sequence, rotation, outside, height, weight, overlap, support, balance, order and totals. It audits the method outputs. The grid solver independently verifies only the integer model and its relaxed physical requirements. The earlier suites and plan checker are frozen.

## Read the evidence

Run the [offline commands](../../README.md#offline-checks) and S1. Look for exactly 30 lines starting with `V14_SMALL_GAP` in the tests transcript. Each line includes the case number, box count, solver status, lower bound, chosen configuration and ERC, gap, elapsed solver time and model sizes. The optional second comparison output allows the test to record time from the same solve.

All 20 three- through five-box cases must finish within the 30-second solver limit. Report any six-box timeouts and retain the method result. Use 1e-6 for the grid value and gap and 1e-9 for the method cost. An empty configuration ID means that no eligible single-pallet result was available. Count timeouts separately from other unavailable comparisons. A raw S1 error and local development success can coexist under the documented statistics exception.
