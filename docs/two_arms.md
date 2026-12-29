# Scan before packing

Use a synthetic inbound schedule with the [warehouse map](warehouse_flow.md). Each box has a unique order and box identifier. The map supplies station count, feed addresses, geometry and timing. The rows layout has two outbound arms. The [islands layout](rack_islands.md) has three. Each outbound arm serves one lane with six staging positions. The twoArms option enables scanning before stacking. The actual number of packing stations is map.armCount. Intake and rack arms move boxes without scanning.

```matlab
addpath('src')
map = rap.warehouseMap();
opts = struct('traffic',true,'twoArms',true);
opts.recalls = struct('boxId',{},'timeS',{});
opts.labels = struct('boxId',{},'problem',{});
W = rap.runWarehouse(map,inbound,opts);
report = rap.warehouseReport(W);
issues = rap.auditTwoArms(map,inbound,opts.recalls,opts.labels,W);
trafficIssues = rap.auditTraffic(map,W);
```

Both new options require traffic. Omit twoArms or set it to logical false to keep the [single-arm policy](warehouse_recall.md). Supply labels only in two-arm mode, as a row of unique existing box IDs with problem unreadable or mismatch. Omitted requests and labels default to empty rows. The two-arm ledger always includes requests, deckLog, armCalls and problems.

## Decisions and scans

Complete all events at the current second before dispatch. A completion precedes a new request at the same second. Process newly detected label failures in arm order and then requests in arrival order. Protect a placement already underway. Remove unplaced boxes from the plan. Keep the stacked prefix and any other box being scanned or placed. Preserve feasible poses in sequence, then try each displaced box at the first stable position. Overflow gets fresh order pallets in repeated passes. Insert these at the queue head in number order. Retire empty decks without reusing their IDs.

Robots take diverted boxes from intake and storage to RET. Redirect active jobs unless drop service is underway. A staged box stays for its arm unless a robot already has the job. For a cross-lane transfer, check the physical feed as well as the reservation.

Fill lanes before visiting arms in numerical order. A free arm takes the first applicable action.

1. Retrieve all pending boxes from the pallet on its stand in request order.
2. Release a fully stacked pallet after plan changes. Repeat lane allocation and arm selection after this pass.
3. Scan the first diverted box standing free on its lane by position number.
4. If its lane has no stacked boxes and the recall resource is free, fetch the first requested outbound pallet without a load booking.
5. Scan the next planned box when it is physically present on the correct lane and has no robot assigned.

A scan takes two seconds. A pending request wins. Otherwise a faulty label gets three attempts before diversion. A good label leads directly to placement. Both placement and sorting take 18 seconds. The feed remains occupied through the end of that operation. A request during placement waits for extraction. A request during or after a label diversion completes without a second move and preserves the label reason. Duplicate requests retain the original record.

## Recall and problem pallets

Only one arm can be fetching, holding or extracting a recall pallet. On lane release, keep a pallet with pending requests on its arm's stand if the recall resource is free. Otherwise seal it, start the 30-second exchange and deliver it to OUT after 60 seconds. The other arm can keep packing. Fetch also takes 60 seconds. Wait for a complete deck before extraction. New requests during extraction can require another call on the same stand. A failed reply sends the remaining stock to a human.

Each station has one problem pallet, starting at Q1-P01 or Q2-P01. Reserve the first pose from `rap.openSpots` at the decision, using the box rotations and the same support, balance, height and mass checks. If no pose fits, retire that pallet permanently and add a 30-second exchange. During extraction reserve positions in reply.back order. Each exchange delays that return, subsequent returns and the final completion. Keep the original reply intact. A problem box is Returned, with its recorded pallet-relative pose. A label failure reduces its order's shipped quantity.

## Departure and review

At TruckReady consider released orders by due time and ID. Load only outbound pallets without pending requests. Ignore a sealed pallet with pending requests and a recall pallet still being processed, including an extra deck. Wait for all other pallets. At least one must be eligible. The first order may fill the truck. Stop before a later group that would exceed capacity.

A reworked pallet arriving at OUT can join an open departure if it is eligible and its order is loading or has only that pallet left. Count booked and loaded pallets toward the ten-slot limit. The new slot is one load duration after the later of now and the last booking. It must be strictly before departure. Cancel pending bookings when a recall intervenes. Recheck outstanding requests at Load.

The [evidence replay](history/review_v44.md) uses only the inbound schedule, request and label inputs, map, event log, jobs, deck changes, arm calls and completed problem rows. It checks timing and ownership, scan decisions, station exclusivity, pallet geometry, exchanges and shipment. Run the trajectory audit alongside it and use the snapshot validator for live state. See [record fields](data_model.md) and [limitations](limitations.md). The [overhead view](warehouse_view.md) uses the recorded history in v31. The island view in v34 includes the third outbound arm. Gate 3 follows completion of that layout. Six additional cases and a film case extend the two-arm controls to 34 warehouses. The damaged-history checks now verify the specific diagnostic from each of the nine mutations.

## Heavy orders

With the [heavy area](heavy_zone.md) enabled, lanes 1 and 2 take only ordinary orders. The last lane handles heavy orders first and helps with ordinary work whenever eligible. The last station retrieves by vertical removal and reverse restoration. A UR20 cannot fetch any pallet that still contains a heavy box. No change to scan or exchange time is assumed.
