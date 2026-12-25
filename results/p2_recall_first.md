# Automatic recall on the gate partition

**Gate 2 is not qualified** in this preliminary local run. Repeat the formal decision in GitHub Actions.

Condition 4 failed. All seven lower cases must close automatically. Lower handoffs include Case 4 (arrange).

A fixed pseudorandom permutation selects the requested box within each eligible tier. Order numbers are ranks within the 200 gate orders. Each run requests one box.

| Case | Tier | Order | Config | Pallet | Box | Above | Moves | Outcome | Poses | Collisions | Unstable | Mismatches |
|---:|---|---:|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | lower | 10 | M1R-6 | 1 | 32 | 6 | 57 | Close | 37500 | 0 | 0 | 0 |
| 2 | middle | 20 | M1R-6 | 1 | 19 | 4 | 11 | Handover (arrange) | 8759 | 0 | 0 | 0 |
| 3 | upper | 30 | B0 | 1 | 44 | 0 | 1 | Close | 616 | 0 | 0 | 0 |
| 4 | lower | 40 | M1R-6 | 1 | 9 | 9 | 16 | Handover (arrange) | 10922 | 0 | 0 | 0 |
| 5 | middle | 50 | M1R-3 | 2 | 5 | 1 | 3 | Close | 1860 | 0 | 0 | 0 |
| 6 | upper | 60 | M1R-8 | 1 | 44 | 0 | 1 | Close | 689 | 0 | 0 | 0 |
| 7 | lower | 70 | M1R-3 | 2 | 48 | 2 | 7 | Close | 4608 | 0 | 0 | 0 |
| 8 | middle | 80 | M1R-6 | 1 | 50 | 2 | 5 | Close | 3603 | 0 | 0 | 0 |
| 9 | upper | 90 | M1R-6 | 1 | 27 | 0 | 1 | Close | 596 | 0 | 0 | 0 |
| 10 | lower | 100 | M1R-6 | 1 | 56 | 10 | 25 | Close | 21834 | 0 | 0 | 0 |
| 11 | middle | 110 | M1R-6 | 2 | 37 | 1 | 5 | Close | 2737 | 0 | 0 | 0 |
| 12 | upper | 120 | B0 | 1 | 47 | 0 | 1 | Close | 351 | 0 | 0 | 0 |
| 13 | lower | 130 | M1R-8 | 1 | 2 | 5 | 19 | Close | 15530 | 0 | 0 | 0 |
| 14 | middle | 140 | M1R-6 | 1 | 33 | 5 | 15 | Close | 12727 | 0 | 0 | 0 |
| 15 | upper | 150 | M1R-6 | 1 | 25 | 0 | 1 | Close | 309 | 0 | 0 | 0 |
| 16 | lower | 160 | M1R-3 | 2 | 6 | 1 | 5 | Close | 2382 | 0 | 0 | 0 |
| 17 | middle | 170 | M1R-3 | 1 | 29 | 3 | 13 | Close | 9840 | 0 | 0 | 0 |
| 18 | upper | 180 | M1R-6 | 2 | 24 | 0 | 1 | Close | 603 | 0 | 0 | 0 |
| 19 | lower | 190 | M1R-8 | 2 | 29 | 1 | 3 | Close | 1594 | 0 | 0 | 0 |
| 20 | middle | 200 | M1R-3 | 1 | 37 | 4 | 13 | Close | 6431 | 0 | 0 | 0 |

## Automatic completion

Lower 6/7, middle 6/7, upper 6/6.

## Prespecified conditions

- Collision count 0 (required 0) - pass
- Unstable surface count 0 (required 0) - pass
- Replay mismatch count 0 (required 0) - pass
- Automatic lower completions 6/7 (required 7/7) - fail

## Handoffs

- Case 2 (arrange) - the greedy rebuild search found no full sequence.
- Case 4 (arrange) - the greedy rebuild search found no full sequence.

The audit uses nominal geometry. These results describe the selected scenarios only.
