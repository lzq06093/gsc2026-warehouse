# Expanded warehouse progress search

This is a local stress test. The large family is a pilot on five-order groups drawn only from the fixed 50 tuning orders. All other inputs are synthetic. No final evaluation orders were used.

## Before the two corrections

The search found four horizon failures (mixed 9070, 16246, 22777, 99652) and one empty return route (mixed 24559). The first four interrupted an outbound placement with a pending request. The fifth stopped Python at second 140. MATLAB retried 131 times through 270, including the escalation. This was an observed prefix. No MATLAB horizon result is claimed for the fifth case.

The five reductions took 132 deletion attempts. None of the 64 remaining single deletions retained the associated failure. The full and reduced histories now complete in both programs. See the [interruption and terminal-approach analysis](../docs/progress_argument.md).

## After the corrections

All 202000 base input hashes matched the first census. The complete receipts for the 201995 previously clean trials matched byte for byte.

The seven base counts are ten times the original counts. The first 200 cases per family are timing samples within those totals. Changes start from each family's twenty longest active gaps. Only a strict increase replaces the parent. An attempted change may reproduce an earlier case. The 230000 attempts included 227228 distinct input records when seed and case index are retained.

Gaps, motion and waits are in model seconds. The percentiles use nearest ranks. A delayed run had at least one head lacking simultaneous access to its own slot or a vacancy. This can occur without a stall.

| Family | Offset | Set | Attempts | Stalls | Median | P95 | Longest gap | Longest motion | Delayed | Longest wait |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| mixed | 253000000 | base | 100000 | 0 | 0 | 18 | 76 | 75 | 0 | 0 |
| mixed | 253000000 | directed | 4000 | 0 | 60 | 72 | 95 | 43 | 0 | 0 |
| tight | 253200000 | base | 30000 | 0 | 60 | 60 | 60 | 44 | 0 | 0 |
| tight | 253200000 | directed | 4000 | 0 | 60 | 78 | 96 | 47 | 0 | 0 |
| blocked | 253400000 | base | 30000 | 0 | 0 | 60 | 60 | 62 | 0 | 0 |
| blocked | 253400000 | directed | 4000 | 0 | 60 | 60 | 60 | 50 | 0 | 0 |
| recall | 253600000 | base | 20000 | 0 | 36 | 60 | 60 | 67 | 0 | 0 |
| recall | 253600000 | directed | 4000 | 0 | 60 | 60 | 60 | 58 | 0 | 0 |
| low | 253800000 | base | 10000 | 0 | 0 | 8 | 15 | 54 | 0 | 0 |
| low | 253800000 | directed | 4000 | 0 | 9 | 18 | 20 | 54 | 0 | 0 |
| opposed | 254000000 | base | 10000 | 0 | 46 | 60 | 60 | 45 | 0 | 0 |
| opposed | 254000000 | directed | 4000 | 0 | 60 | 60 | 60 | 63 | 1340 | 54 |
| large | 254200000 | base | 2000 | 0 | 10 | 14 | 60 | 63 | 0 | 0 |
| large | 254200000 | directed | 4000 | 0 | 17 | 60 | 60 | 63 | 0 | 0 |

The longest active gap lasted 96 s from 1672 through the boundary at 1768 in tight 11, step 77. Step zero denotes a base case.

MATLAB matched all 2200 selected histories including the 200 highest distinct inputs. The independent replay checked 212816 events and 35754 jobs. The [data](p4_stall_extended.json) retain all histograms, accepted changes and the peak snapshot.

No further stall was detected within the repaired search. There is no general progress proof. The original [counterexample and correction](p4_stall.md) remain on record. Read the [progress argument](../docs/progress_argument.md) before interpreting the gaps.
