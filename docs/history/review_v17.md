# P1 T7 v17 review guide

Step one stops after S1. Use only the synthetic checks below for S6. Viewing any real gate costs or pallet counts requires the separate step-two instruction. Do not revise the methods after seeing gate outcomes or use the same orders as a new experiment.

| Component | Computation identifier |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `cf0f0f5a17f679582` |
| S2 | `c9c8fe0401de9e053` |
| S4 | `c5e9d1b5c89c3b5f4` |
| S5 | `ce242df384a857d65` |
| S6 | `c16c8e1c655ad2e38` |

## Frozen inputs and order selection

Check the approved settings file against SHA-256 `494d496207966693373e7ee7c3529e8649e1fbfe936e28693431cb4225c78960`. It belongs to both S1 and S6. The v16 S5 evidence remains verifiable in check-only mode. Confirm the old code ZIP matches its run record, then compare its framework, stage manifest and each dependency with this release.

The gate reader must select only the gate group with ranks 51 through 250 and a synthetic mean of 3%. The Python launcher independently checks those ranks. The only approved MATLAB caller is the S6 probe. The S1 suite supplies synthetic orders and does not need a dataset. The release excludes all raw inputs, results, run logs and checkpoints.

## Synthetic checks

- Load the actual frozen setting IDs. Reject damaged headers, schema, counts, recall labels, limits, methods, order and configuration IDs.
- Run 200 one-box examples with injected time. Confirm a pause after three orders, exactly three reuses, one invocation per job and a final result identical to a direct comparison.
- Reconstruct the 200-row comparison fixture using its original seed and tuning table. Reduce the table to the selected 17 columns. Match four summaries, selected IDs, counts, costs, signed differences and over-limit flags.
- Reject missing, failed, incompatible or invalid checkpoints. A worse M1R outcome must still produce a successful comparison.
- Check both sides of the four-order boundary and a bootstrap upper bound of exactly zero. Compare before rounding, including an upper bound that displays as zero.
- Exercise all three report modes in temporary folders. Reject damaged archives, CSV and output files, including switched rows. Retain every comparison even when the main outcome is unfavorable.

## Diagnostic order

The independent plan checker reports record, boxes, pallets, sequence, rotation, outside, height, weight, overlap, support, balance, order and totals. A nonzero issue count invalidates the evidence. A valid result with unmet conditions still has a successful development verdict.

## Interpretation

Read [the S6 evidence contract](../data_model.md#gate-evidence-and-reports) before interpreting results. Use loose M1R for conditions 2 through 4. Evaluate the test condition separately from S1. Both budgets and both proposals must remain visible. The formal GitHub Actions run on the same orders can show reproducibility only. Recall values are synthetic recall probabilities.
