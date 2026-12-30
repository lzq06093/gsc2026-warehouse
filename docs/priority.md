# Service priority in the island warehouse

Pass `opts.priority = true` with the island layout. Assign an order-level string `in(j).class` before opening the warehouse. Every parcel on that order shares the class. Supply the highest applicable class for mixed labels. With the switch off the class field has no effect. Absent classes and all-normal inputs use the existing dispatcher, including the heavy-zone lane rule and the previous log schema.

## Scheduling

The four initial levels are urgent (1), timed (2), official (3) and normal (4). Sort ascending by level, due second and order ID. After same-second events and recall changes, release every eligible order and keep newly split pallets ahead of the other waiting pallets on that order. Work already assigned to a lane, arm or vehicle continues. Before assigning free lanes, visit timed orders with waiting pallets once per decision second in ID order. For the current order take the sorted prefix through its last waiting pallet. Let Q be that prefix length and N be its box count plus the unplaced remainder on active lanes. Use A outbound arms and the map clocks.

```text
cutoff = truckS * floor(dueS / truckS) - openS
estimate = now + ceil(N * (scanS + placeS) / A) + swapS * ceil(Q / A) + conveyS
```

Promote only if the estimate exceeds the cutoff, retain that level and sort again before testing the next timed order. Release and admission times may diverge. Take the first eligible deck for each free lane in lane order. The heavy zone restricts heavy orders to the last lane. That lane takes the highest ranked eligible order in a mixed service run. See the [review decision](decisions.md).

Visit level-one active decks before the other decks, retaining admission order within each group. Respect occupied and committed positions. Rack arms still respect FIFO access and available output space. They favor eligible level-one retrievals on their own island. Robot work is ordered by level-one supply, return, remaining supply and storage, preserving the existing order inside a class and the minimum-distance assignment. Truck opening uses the current order ranking for ready orders. Keep the existing same-truck eligibility rule, loading capacity and recall safeguards.

## Small manual checks

1. Suppose A, B and C become eligible with one waiting deck each, in that input order, with due times 1800, 3600 and 5400. Their classes are normal, official and urgent. Sorting levels 4, 3 and 1 gives C, B, A. If A was already admitted it keeps its lane.
2. One timed box due at 1800 has a cutoff of 1200. The remaining time is ceil(20/3) + 30 + 60 = 97 seconds. At 1103 the estimate equals 1200 and the order stays at level 2. At 1104 it is 1201 and the level becomes 1.
3. Four waiting one-box pallets through the timed deck need ceil(80/3) + 2 times 30 + 60 = 147 seconds. At 1060 the estimate is 1207, too late for a 1200 cutoff. Omitting the second exchange would give 1177.

## Evidence and display

The independent island replay derives ownership, lane eligibility, remaining work, levels, promotions, the five leading waiting decks and scheduled loads from inputs and logs. It checks active reservation order, offer classes, robot assignment order and the eligible level-one rack head window. The independent Python model builds a full event, job, deck and trajectory prediction. It does not consume MATLAB choices. Historical fixed-request comparisons use the original schedules separately.

A triangle identifies urgent cargo, a diamond timed cargo and a square official cargo. Shape follows the input class through promotion. The right panel lists up to five waiting pallets with class and current level. Multi-item cells show one symbol per class. Dense shelves can require zooming. The markers identify modeled cargo and visible deck positions.

## Paired tuning pilot

Use the first 50 tuning orders in ten consecutive groups of five. Each group runs once with known stock and once with arriving stock under each setting. Only order 3 is urgent, 4 is timed and 5 is official. The other two are normal. Reuse the v35 notice and deadline clocks for the two arrival modes. Permute each order by seed 20270800 + 10 times the group number + its within-group position. This keeps the arrivals identical across states and modes. Other extensions are off. Report the held boxes separately and compare shipment clocks for accepted goods. The JSON includes all release, closure and shipment clocks, the check vector and four history digests per run.

The [pilot report](../results/p4_priority.md) counts both gains and losses. Each rank occurs in both modes. Dividing the signed decrease in shipment time by the truck period gives the number of earlier trucks. A negative value represents a delay. These paired examples are development checks only.

The [optional carrier](express_cart.md) can claim explicitly urgent orders at intake. A timed promotion retains the normal outbound path. A partial trip cannot release its order for truck loading. Eligibility and the first fitting position are decided without reading labels. A terminal U2 label failure counts toward collection completion. The box joins the normal return queue at that instant and keeps its place even if a later request acknowledges it. A ready E1 lift still takes priority over a belt unload. No empty trip is scheduled when the order has no collected boxes.
