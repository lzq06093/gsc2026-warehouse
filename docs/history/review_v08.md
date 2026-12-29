# P1 T2 v08 review guide

Base commit `0664c3d` on `t2-data-s2`. This version adds compact reading, deterministic grouping and an independent Python reference. Only S1 is registered. Neither the real dataset nor any final evaluation order was inspected.

## Implementation map

| File | Review focus |
|---|---|
| `src/+rap/loadBedBpp.m` | Optional size check, UTF-8 decoding, top-level key identity, nonblank text, positive measurements, exact key and sequence agreement. Two passes preallocate the compact columns and write rows by sequence. |
| `src/+rap/sampling.m` | The four approved defaults. |
| `src/+rap/seededOrder.m` | Bounded integer arguments, separate modular products, 1,000 warm-up outputs and descending one-based swaps. |
| `src/+rap/splitOrders.m` | Prefix counts of non-fitting boxes and exact numeric row comparisons within each box count. ID order breaks ties. Group payloads contain only identifiers and ranks. |
| `tools/reference_orders.py` | Python integers and direct JSON keys, two explicit footprint orientations and a dictionary keyed by tuples of box dimensions. Independent of MATLAB and the release tooling. |
| `tools/verify_t1.py`, `tools/package_t1.py` | Byte-for-byte reference comparison, rule mutations, source restrictions, frozen suite hashes, version checks and in-memory packaging. |

## Synthetic evidence

- `orders_small.json` has four out-of-order keys, repeated internal identifiers and reversed item insertion order. The reference gives all eight output columns, including original orientations and repeated article indices.
- `split_cases.json` has 27 orders in descending ID order. Suffixes 01 through 05 vary orientation, sequence, weight and article. 06 adds a box, 07 and 08 differ by half a millimetre and 09 changes only the height. 10 uses a different destination. 11 through 14 exercise counts 9, 10, 90 and 91. 15 through 18 cover exact and exceeded height and weight limits. 19 through 25 cover rotation and horizontal limits. 26 and 27 distinguish multiplicities of otherwise identical boxes.
- The fixture has 26 matching destinations, 19 eligible orders and 15 distinct orders. Small group sizes 2, 3 and 4 permit exact checks of IDs and consecutive ranks without changing the defaults.
- `orders_expected.json` contains the compact columns, both fixed shuffle vectors and the split including all three groups. The reference generator compares the bytes by default. The verifier changes one rule at a time, including both directions of each lower or upper limit. A wrong rule that leaves the answer unchanged fails the check.
- The review-only `--raw FILE` mode reports aggregate order, box, article and dimension counts, filter counts and an ID digest. Hash the ascending ASCII IDs joined by one LF with no trailing LF. This mode was exercised only with the synthetic split fixture. No paths, group membership or box details are printed.

## Execution boundary

`tests/dataTest.m` is standalone. No stage runs it until S2 is registered. It uses temporary folders for malformed inputs. It is in the S1 dependency digest but excluded from the 93 S1 methods. The original two suites are unchanged.

MATLAB status for v08: the 93 S1 methods and the new data tests have not been executed. The offline Python checks cannot establish MATLAB behavior. No real-data run, registered S2 stage or formal evaluation is included.

Use `python -B tools/transitions.py` and `python -B tools/verify_t1.py` from the project root. The package timestamp is fixed at 2026-12-24 18:00 JST for reproducibility. This is separate from the work log times. The [versioning procedure](../computation_versions.md#updating-computation-versions) covers the stage digest. The nine framework inputs and framework version `fb74aeca1d133477c` remain unchanged.
