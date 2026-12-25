# Gate 2, second local evaluation

The [first evaluation](p2_recall_first.md) did not qualify. Lower case 4 ended in an arrange handoff (6/7). This evaluation adds home motion and automatic pallet exchange. It uses disjoint order ranks (10s-5 through 10s-1) and seed 20270220+s.

A pallet is excluded if any box has a payload margin below -1e-6 kg. Overweight boxes are assumed to be diverted at intake.

Skipped pallets: 0. Added pallets: 2. Boxes left on added pallets: 5.

**Gate 2 is qualified** in this preliminary local run. Repeat the formal decision in GitHub Actions.

A fixed pseudorandom permutation selects the requested box within each eligible tier. Order numbers are ranks within the 200 gate orders. Each run requests one box.

| Case | Tier | Order | Config | Pallet | Box | Above | Moves | Skipped pallets | Added pallets | Boxes on new | Outcome | Poses | Collisions | Unstable | Mismatches |
|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | lower | 5 | M1R-5 | 2 | 7 | 4 | 27 | 0 | 0 | 0 | Close | 21656 | 0 | 0 | 0 |
| 2 | middle | 15 | M1R-8 | 1 | 26 | 3 | 11 | 0 | 0 | 0 | Close | 7099 | 0 | 0 | 0 |
| 3 | upper | 25 | M1R-6 | 1 | 29 | 0 | 1 | 0 | 0 | 0 | Close | 575 | 0 | 0 | 0 |
| 4 | lower | 35 | M1R-6 | 2 | 9 | 3 | 11 | 0 | 0 | 0 | Close | 6343 | 0 | 0 | 0 |
| 5 | middle | 45 | B0 | 2 | 28 | 1 | 3 | 0 | 0 | 0 | Close | 2070 | 0 | 0 | 0 |
| 6 | upper | 55 | M1R-8 | 1 | 9 | 0 | 1 | 0 | 0 | 0 | Close | 783 | 0 | 0 | 0 |
| 7 | lower | 65 | B0 | 2 | 37 | 3 | 7 | 0 | 0 | 0 | Close | 4671 | 0 | 0 | 0 |
| 8 | middle | 75 | M1R-6 | 1 | 16 | 5 | 35 | 0 | 1 | 4 | Close | 24981 | 0 | 0 | 0 |
| 9 | upper | 85 | M1R-3 | 2 | 44 | 0 | 1 | 0 | 0 | 0 | Close | 678 | 0 | 0 | 0 |
| 10 | lower | 95 | M1R-6 | 2 | 24 | 1 | 5 | 0 | 0 | 0 | Close | 3263 | 0 | 0 | 0 |
| 11 | middle | 105 | M1R-6 | 1 | 13 | 1 | 3 | 0 | 0 | 0 | Close | 2169 | 0 | 0 | 0 |
| 12 | upper | 115 | M1R-3 | 1 | 18 | 0 | 1 | 0 | 0 | 0 | Close | 478 | 0 | 0 | 0 |
| 13 | lower | 125 | M1R-6 | 2 | 2 | 1 | 5 | 0 | 0 | 0 | Close | 4067 | 0 | 0 | 0 |
| 14 | middle | 135 | M1R-6 | 1 | 35 | 1 | 5 | 0 | 0 | 0 | Close | 3181 | 0 | 0 | 0 |
| 15 | upper | 145 | M1R-6 | 1 | 25 | 0 | 1 | 0 | 0 | 0 | Close | 771 | 0 | 0 | 0 |
| 16 | lower | 155 | M1R-6 | 2 | 1 | 1 | 5 | 0 | 0 | 0 | Close | 2701 | 0 | 0 | 0 |
| 17 | middle | 165 | B0 | 1 | 14 | 5 | 17 | 0 | 0 | 0 | Close | 11328 | 0 | 0 | 0 |
| 18 | upper | 175 | M1R-6 | 1 | 35 | 0 | 1 | 0 | 0 | 0 | Close | 749 | 0 | 0 | 0 |
| 19 | lower | 185 | M1R-6 | 1 | 20 | 5 | 13 | 0 | 1 | 1 | Close | 9555 | 0 | 0 | 0 |
| 20 | middle | 195 | M1R-8 | 2 | 45 | 2 | 5 | 0 | 0 | 0 | Close | 2949 | 0 | 0 | 0 |

## Automatic completion

Lower 7/7, middle 7/7, upper 6/6.

## Prespecified conditions

- Collision count 0 (required 0) - pass
- Unstable surface count 0 (required 0) - pass
- Replay mismatch count 0 (required 0) - pass
- Automatic lower completions 7/7 (required 7/7) - pass

## Handoffs

No handoffs.

The audit uses nominal geometry. These results describe the selected scenarios only.
