# Fixed geometry and adjustable supply order

Set `opts.supply` to the MATLAB string `"fixed"` (the default), `"oneway"` (M2), or `"twoway"` (M3). Only the island warehouse supports reordering. Each order keeps its original frozen packing policy. The methods differ in when a box is requested and placed.

```matlab
addpath('src')
r = jsondecode(fileread('tests/fixtures/supply.json'));
[d,w,in,opts] = rap.changeSynthetic(r.cases(6));
disp(w.bargains(1))
problems = rap.auditSupply(w.map,in,w.log,w.deckLog,w.paths,w.supply,w.bargains,w.supplyTrace);
assert(isempty(problems))
```

## Eligibility and stability

Examine lanes in increasing number before starting a new scan and before new feed reservations. Reconsider an admitted pallet at entry, after each placement with a nonempty tail and after a refit. A current scan or placement locks its own member only if it remains at the head. In particular, an item removed by a recall during scanning cannot lock its successor. Use up to map.window = 6 members after the built and locked prefix. Staged freight, scheduled travel, in-progress rack work and FIFO occupants keep their commitments.

For each pair with positive footprint overlap the lower box must precede the higher box. This includes direct contacts and more distant vertical blockers. The complete current deck, including the prefix and tail, is checked by the existing inherited support polygon test. The rule admits a useful exact reduction. Every legal permutation includes the identical set of lower overlapping boxes at each insertion. Induction from the floor gives the same direct contacts, inherited polygons, support fraction and balance for each member. Neither unrelated footprints nor later higher boxes contribute. The certificate therefore holds at every prefix of every surviving permutation. The independent replay also checks actual full revisions one insertion at a time.

The pallet count, ID set, position and angle of each member and expected restacking cost (ERC) are compared in canonical ID order. With unchanged demand, vertical blockers and box probabilities are identical. A later external withdrawal, rescue or split can change a deck for reasons outside the window decision. The triplets without recalls and all paired pilots must match their frozen layouts exactly. No policy uses ERC as a timing tie breaker.

## Scoring

For each legal permutation, start with the current turn or outstanding arm completion, whichever is later. The next placement ends at max(free, arrival) + scanS + placeS. Minimize ten times the last completion clock plus robot drive seconds. Break ties lexicographically on the window's original positions.

M2 uses only physical locations and map distances. A staged box is ready. A carried piece needs its remaining travel and drop. A belt head needs pickup, travel and drop. A stored or incoming rack piece first needs rack service. A retrieval in progress keeps the first rack slot when in the window. Other requests on that island serialize. The estimate uses each lane's first feed as the representative target. A not-yet-unloaded piece would use the later of arrival or now, plus door service. Normal release requires all admitted freight to have passed intake.

M3 sends at most the eight best estimates plus the original, omitting previously queried candidates. The first ranking uses M2. Subsequent rankings use the best reply's per-ID arrivals and constant drive term. Retain the best over all queries, with the same lexicographic tie rule. Stop on an empty shortlist, no strict cost improvement after a previous round, or three rounds. A cheaper forecast cannot promise a faster real placement.

## Transportation reply

The snapshot uses current positions, remaining committed movements, pickup and drop deadlines, rack completion clocks, output occupants, active retrievals and previously reserved freight in other lanes. Forecasts see no future failure or repair dates. Each booked run contributes its remaining moving seconds once. Assigned supply uses its actual drop clock. A booked storage transfer releases its box at that rack's intake. Other-lane claims are saved before tentative reservation cleanup, filtered by the live remaining plans, then handled in lane and current member order. Existing physical output occupants retain FIFO priority. A recalled piece whose feed was released falls back to the return stop for this estimate.

For new work each island has one arm, two output positions and one line of pickup clocks. Wait for a free output position before service. Wait for the preceding pickup before dispatch. At the head of a belt choose the robot with minimum max(free, head time) + distance to pickup, breaking ties by robot ID. Add empty travel, service, directed loaded travel and drop, then update its free clock and position. A robot under mandatory charging is estimated to return to its own home and reach high. Unavailable service without a committed completion is given a conservative one-horizon forecast. These are timing estimates. The actual movement planner and all custody checks remain active.

## Hand calculations

**Three boxes.** Control 3 starts at 800. The original window is 003, 002, 001. The sources are K2, K3 and K1. The three directed distances to the first feed are 12, 23 and 12. Adding 42 for rack service and 16 for pickup and drop gives M2 arrival clocks 870, 881 and 870. Each placement takes 20. Total travel is 47. For 123 the three completions are 890, 910 and 930. Hence J = 9300 + 47 = 9347.

| Order | M2 finish | M2 J | M3 arrival clocks in original ID order | M3 drive | M3 J |
|---|---:|---:|---|---:|---:|
| 123 | 930 | 9347 | 876, 895, 914 | 77 | 9437 |
| 132 | 930 | 9347 | 876, 936, 879 | 83 | 9643 |
| 213 | 941 | 9457 | 876, 895, 914 | 77 | 9627 |
| 231 | 941 | 9457 | 918, 895, 878 | 81 | 9631 |
| 312 | 930 | 9347 | 877, 937, 878 | 83 | 9653 |
| 321 | 930 | 9347 | 918, 895, 878 | 81 | 9461 |

For M3 order 123 both vehicles start free. All three rack arms finish at 842. The first two pickups use the two robots. The third waits for the first robot to finish. M3 completion clocks are 896, 916 and 936. The six orders exhaust the window.

**Two rounds.** Control 6 starts at 800 with four pieces and distances 23, 12, 23, 12. M2 predicts arrivals 881, 870, 881 and 870. The original score is 9680, and 2134 scores 9570. Round one queries 2134, 2143, 2314, 2341, 2413, 2431, 4123, 4132 and the original 1234. Their replies score 9881, 9871, 9903, 9893, 9909, 9889, 9875, 9905 and 9881. The best reply 2143 supplies arrival clocks 895, 876, 955, 914 and drive 121. Its completion clocks are 896, 916, 936 and 975. Round two adds 1243, 1423, 4213 and 1432 with scores 9871, 9875, 9919 and 9905. No strict improvement remains. The tie favors 1243 over 2143.

**Full output belt.** Three retrievals on K1 with representative distance 12 take 42, 84 and 126 seconds of serial rack work. The M2 arrivals are 70, 112 and 154. Separately, two already queued pieces, three robots free at 100, and empty distances 8, 9 and 10 give pickups at 116 and 133. The third retrieval starts at 116 and reaches the belt at 158. Its pickup ends at 176. The deliveries end at 136, 153 and 196.

## What the experiment measures

The [pilot](../results/p4_supply.md) reports each warehouse separately. The exact small reference replays every feasible **static** order on a single pallet with three to six members and one to three robots. The common inventory prefix is reusable because the order is unknown until all boxes occupy different islands. The adaptive methods run the same physical warehouse and may change the remaining order after a placement. This can produce negative signed gaps against the best static finish. It does not establish an optimum over all adaptive policies. Neither M2 nor M3 is guaranteed best.
