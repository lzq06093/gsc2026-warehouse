# P1 T6 v16 review guide

Step one covers programs for timing, tuning and freezing, synthetic verification, a fresh S1 run and an explicit S4 timing run. The rounding convention for postponing a positive share of high-risk boxes still awaits user approval. A real S5 run and creation of frozen settings require a separate step. The implementation registers S1, S2, S4 and S5 only. S1 already executes the complete test suite.

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `cf7bb1de9571a54b7` |
| S2 | `c9c8fe0401de9e053` |
| S4 | `c5e9d1b5c89c3b5f4` |
| S5 | `ce242df384a857d65` |

## Data boundary

The read-only source must pass the same size, digest, population and sorted-ID checks as S2. Both implementations apply the existing deduplication and seeded shuffle before selecting the tuning prefix. Python validates only the required prefix for S4 or S5. MATLAB keeps the compact input and requested orders in memory. No separate order files are written. The package checker restricts the input path and reader calls, pins the reviewed tuning reader and rejects other groups and mean rates.

For S4 inspect the ten detail records. Expect ordered identities, risk checks, setting IDs, issue counts and times only. There must be 330 positive measured times. Read and warm-up costs are excluded. The S5 estimate adds source access time once. The longer estimate uses 5,050 calls. A timing decision is advisory and never starts another stage.

## Synthetic coverage

The ninth MATLAB suite injects synthetic orders into the same stage probes. Compare the first three previous method cases against their 33 linked answers. Exercise S5 with the 50-row formula table, including its tied groups, missing and failed orders and incompatible computation, MATLAB and platform labels.

The recovery test stops after three completed orders using a supplied elapsed-time function. Resume in the same directory and compare against a separate uninterrupted run of all 50 synthetic orders and the final tuning task. Compare the first three checkpoints exactly and count actual calls. Ignore elapsed times only when comparing independently executed rows.

Python checks malformed evidence and the threshold boundaries, repeats the tuning calculation with exact fractions, and rejects a later member of a tied group. Synthetic input and freeze tests run in temporary directories. Verify that an absent settings file stays absent in check-only mode, repeated writes agree byte for byte, and differing existing contents are preserved. See [the stage and freeze contracts](../data_model.md#timing-tuning-and-frozen-settings).

## Diagnostic order

The underlying independent plan checker still reports record, boxes, pallets, sequence, rotation, outside, height, weight, overlap, support, balance, order and totals. The timing stage never exports the measured costs or pallet counts. The tuning stage reports only the number of affected settings in an issue diagnostic. S1 and the timing stage have separate development verdicts. A local S1 statistics exception leaves the raw status unchanged.

The earlier synthetic comparisons continue to cover all 70 groups per family, shared bootstrap draws and t intervals. They give no evidence for choosing settings on real orders. All recall values in this project are synthetic recall probabilities.
