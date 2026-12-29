# Warehouse recall before loading

This page describes v29 behavior with `twoArms=false` or the option omitted. With traffic enabled, [two scanning arms](two_arms.md) replace the single-arm rules even when no recalls are supplied.

Use the [warehouse ledger](warehouse_flow.md) with [traffic](robot_traffic.md) enabled. For a synthetic schedule named inbound, a request can be entered before the box arrives as long as the order is known.

```matlab
addpath('src')
map = rap.warehouseMap();
first = inbound(1);
request = struct('boxId',first.order.boxes(1).boxId,'timeS',first.knownS);
options = struct('traffic',true,'recalls',request);
W = rap.runWarehouse(map,inbound,options);
assert(isempty(rap.validateWarehouse(W)))
assert(isempty(rap.auditRecallFlow(map,inbound,request,W)))
assert(isempty(rap.auditTraffic(map,W)))
report = rap.warehouseReport(W);
```

The recalls option takes a struct row in nondecreasing integer seconds. Unknown IDs, negative or fractional times, requests before knownS and invalid arm handles raise `rap:WarehouseInput`. The arm and recalls options are available only with traffic. Omitting requests or passing an empty row preserves the previous mode.

## Where the box is when the request arrives

RecallRequest events are issued after the failure and recovery schedule. Tasks that finish at the same second, robot status changes and box arrivals precede the request. The first request creates a row in W.requests. Later requests for that ID log duplicate without changing the row. Its stage is recorded at receipt and stays fixed.

| Stage | Action |
|---|---|
| expected | Count the order member as accounted for at release. Return it on arrival, or hand it over if intake fails. |
| rejected, withHuman | Hand the request to a person. A rejected box still goes to HOLD. |
| loaded, shipped | Record a human handoff. The vehicle follows its schedule. |
| loading | Cancel only that pallet's pending Load. Preserve all other load slots. |
| closed | Wait for the outbound position, fetch the deck to the cell and extract the requested boxes. |
| stacking | Try an early extraction when the arm is free. A request for a box being placed waits for that placement. |
| storing, supplying | Redirect the robot unless its drop dwell has started. In that case finish the drop and collect the box there. |
| inbound, stored, staged | Remove any unbuilt placement if feasible and return the box from its current location. |

A request progresses from Requested through InProgress to Completed, or ends with HandedToHuman. A duplicate never creates a second return. RET uses robot cell (2,14) and bottom-centre coordinates (1500,14500,0) in millimetres.

## Decisions and reservations

At the end of a timestamp batch, process new eligible requests in order. Keep requests for unplaced boxes pending during another extraction on the same pallet. Protect the pose being placed. For an unbuilt target, try to fit the other boxes. If that fails, retain the plan and mark the request deferred until final extraction. Retire an empty pallet without recycling its ID.

Inspect ongoing Store and Supply jobs in robot order on every decision. A diversion preserves the job row, assignment time and any completed pickup. It frees the old destination. All diversions and stop changes at that timestamp cause a single route invalidation. Reconcile released orders, settle routes, admit pallets, choose arm work and then assign robot batches.

Return precedes Supply, Reject and Store. Returning a staged box frees the feed position at pickup. In the next six placement positions, every earlier box lacking a feed reservation consumes one prospective vacancy, even if it is still being stored or currently lacks a route. This prevents later boxes from filling all six places ahead of the next placement. During an early extraction, supply follows the proposed new suffix immediately.

## Refitting one deck

`rap.refitPallet(boxes,placed,rest)` uses rows of box index, x, y, z and angle. Each retained pose must be reachable vertically from above. Its base must equal the highest overlapping top, or zero on an empty footprint. Check the 1500 mm height limit, 1000 kg mass limit and inherited support polygon. Keep all feasible original poses in order. Then append displaced members in original order at the first stable candidate from `rap.openSpots`. Return an empty result and false if any displaced member has no candidate.

## Packing arm

The arm first finishes a deck held at the station. Otherwise it considers the oldest active lane with a stacked prefix. It may extract all eligible, nondeferred requests together, in request order. This early operation requires success on one pallet, a feasible suffix and room for the next feed, unless that box already has a space or the suffix is empty. A rejected proposal remains in W.armCalls and its requests become deferred. Complete any deck that has no pending placements. Before starting an untouched deck, give priority to fetching the oldest eligible outbound request. Otherwise place the next staged member.

The default `rap.warehouseArm(deck,wanted)` builds a private ledger, sends the supplied requests in sequence and calls `rap.runRecall`. Its reply contains ok, takesS, back and decks. Each back entry identifies a box and its extraction offset. Deck cells contain struct rows with boxId, xyzMm and rotationDeg. An emptied original deck retains a typed 1-by-0 row. Extract, Buffer, Shift, MakeRoom and PlaceBack each consume 18 seconds in warehouse time. Each NewPallet costs 30 seconds. Home and Close cost zero. The station motion planner determines the actions. Individual segment durations do not advance the warehouse clock.

Schedule each Return before scheduling the final Recall. After a successful final operation, number extra decks above the largest ID ever issued for the order and convey each separately. Retire an empty original, retain a deck with fresh requests, or close and exchange it. A failed final operation transfers the remaining deck to a person. Its boxes stay OnPallet at HOLD. Successful extractions before the failure remain Returned.

## Dispatch and evidence

An order may release when known and each box has arrived or been requested. Only arrived, accepted members outside the return queue enter the initial plan. At TruckReady, consider the remaining outbound decks of released orders without pending requests. Stop at the first order that cannot fit. If the first eligible order exceeds capacity, load its first ten. A cancelled slot stays vacant. Depart ships only loaded decks and records each participating order's latest departure. An order with remaining decks waits for another departure. Otherwise it is Shipped if it has departed at least once, or Empty. Keep scheduling windows while orders or requests remain unfinished.

The report counts unretired pallets, including manual decks. closedS records the latest closure. extraS uses each transport job's final destination. The recall counts include each distinct request, including immediate handoffs. W.deckLog records the initial plans and subsequent removed, cancelled, early, after, extra and decision-only closed changes. Stacked counts exclude a box still being placed.

The independent recall audit uses only the schedule, request input, events, jobs, deck history and arm replies. It reconstructs occupancy and ownership, rechecks support and vertical insertion on revisions and at loading, accounts for arm intervals and replays truck slots. The independent trajectory audit checks physical travel and dwell. The snapshot validator checks live stock against the current plans. For traffic without recalls, use the existing warehouse replay. See [limits](limitations.md) and the [review procedure](history/review_v32.md).
