# P1 T2 v09 review guide

Base commit `3eea7e8`. This release covers synthetic recall probabilities, single-order records, S1 test integration and the S2 data and recall checks. The stage framework, earlier contract and recovery suites and all v08 data test methods are preserved. Formal acceptance and later stages are outside this change.

## Review map

| Area | What to verify |
|---|---|
| Allocation | `assignRecall.m` uses the existing permutation, a minimum of one high-risk box, 15 percent rounded half up, a 20-to-1 ratio and the requested mean. Invalid probabilities trigger `rap:RecallRate`. |
| Order | `makeOrder.m` resolves one ID and derives the seed from its shuffled rank. It builds a row of boxes without inventing seller, material, deadline, load or position values. See [record conventions](../data_model.md#synthetic-recall-probabilities). |
| S1 | Only the test collector in `probeS1.m` changes. All three suites run from source. S1 remains independent of any external data file. |
| S2 | `stageS2.m` registers two required probes with the S1 time limits. Each `probeS2.m` invocation reads the file independently. Data checks count original dimension triples. Recall checks validate and regenerate only ranks 1 to 250. |
| Privacy | Only `finalIds` references the held-out group. The recall helper accepts the two development vectors. No customer box records, individual dimensions, weights, articles or raw file are exported. The source checks are conservative text checks. The launcher also checks the returned detail fields and values. |
| Independent reference | `reference_orders.py` uses decimal rounding and exact rational weights for the allocation. The fixture retains its earlier sections and adds 48 cases. Nine deliberate rule changes must each change the answer. |
| Launcher | `run_local.py` checks the source, independent counts and ID digest before launch. It tries a hard link first, verifies the staged file and rechecks the original after launch. The local verdict compares every count, ordered list and vector, allowing only the stated mean error bound. Read times are measured independently. |
| Offline coverage | `verify_t1.py` uses synthetic results, disposable files and a stand-in process. It checks missing, extra and changed values, altered ID order, reuse, timeout, preflight failure, both placement paths and a modified input. It never opens the real dataset. |

## Expected reference criteria

The fixed input contains 10,003 orders, 428,718 boxes, 2,621 articles and 974 dimension triples. Box counts span 14 to 123. The required destination counts are 5,471 rollcontainers and 4,532 euro pallets. There must be 4,437 eligible orders and 2,467 distinct representatives. The required ID digest is `4c8da4547189266fe0af28756c579862f81576c0141efac68a79cdd21feac961`, computed over ascending ASCII IDs joined with LF and no final LF.

The local S2 command and the input citation are in the [README](../../README.md#dataset-and-citation). Explicit selection records prior-stage completion without changing either stage's criteria. For all v09 results, inspect the separate handoff and original evidence bundles. The fixed archive timestamp is independent of execution times.
