# Provisional P1 gate results

The 200 gate orders use synthetic recall probabilities with a mean recall rate of 3%.
The simple rule is B1. Loose allows B0 plus one pallet. Tight allows B0's count. Each proposal receives the simple plan's actual count.
Differences are proposal minus simple. Negative values favor the proposal.
Only loose M1R determines conditions 2 through 4. S1 covers condition 1 separately.

| Budget | Proposal | Simple mean ERC | Proposal mean ERC | Difference | Bootstrap 95% | t 95% | Over limit |
|---|---|---:|---:|---:|---:|---:|---:|
| loose | M1R | 1.5488 | 1.3548 | -0.1939 | [-0.3436, -0.0233] | [-0.3575, -0.0304] | 0 |
| loose | M1 | 1.5488 | 2.7477 | 1.1990 | [1.0918, 1.3093] | [1.0910, 1.3069] | 0 |
| tight | M1R | 3.0354 | 2.6961 | -0.3393 | [-0.5995, -0.0714] | [-0.6001, -0.0786] | 0 |
| tight | M1 | 3.0354 | 2.7598 | -0.2756 | [-0.5435, -0.0111] | [-0.5430, -0.0082] | 0 |

## Reference statistics

B0 mean ERC was 5.1134 across 404 pallets.
The percentage uses the simple mean as denominator and is undefined at zero. Absolute differences up to 1e-9 count as equal. These statistics do not affect the decision.

| Budget | Proposal | Simple pallets | Proposal pallets | Difference (%) | Negative | Equal | Positive |
|---|---|---:|---:|---:|---:|---:|---:|
| loose | M1R | 500 | 481 | -12.5223 | 172 | 0 | 28 |
| loose | M1 | 500 | 408 | 77.4140 | 7 | 0 | 193 |
| tight | M1R | 404 | 403 | -11.1784 | 129 | 44 | 27 |
| tight | M1 | 404 | 402 | -9.0805 | 75 | 0 | 125 |

## Provisional conditions for loose M1R

- Violations across 3,400 runs were 0.
- Bootstrap upper endpoint -0.0233 strictly below zero (True).
- Over-limit orders 0 within four (True).
- Conditions 2 through 4 met (True). Decisions use unrounded values.

The formal check on GitHub Actions will recompute the same 200 orders. It can establish reproducibility only and provides no new evidence.
