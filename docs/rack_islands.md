# Rack islands

## Run and audit

Select islands for a synthetic schedule. The default map remains rows. Both switches are required for islands. The twoArms switch activates scan-before-pack operation with three outbound stations.

```matlab
addpath('src')
map = rap.warehouseMap("islands");
opts = struct('traffic',true,'twoArms',true,'robots',7,'slotCount',440);
opts.recalls = struct('boxId',{},'timeS',{});
opts.labels = struct('boxId',{},'problem',{});
W = rap.runWarehouse(map,inbound,opts);
report = rap.warehouseReport(W);
map.slotCount = opts.slotCount;
assert(isempty(rap.auditIslands(map,inbound,opts.recalls,opts.labels,W)))
assert(isempty(rap.auditTraffic(map,W)))
assert(isempty(rap.validateWarehouse(W)))
```

Give the auditor the input slot limit used by the run. The unmodified map defaults to 440. This makes the limit available without consulting final inventory.

## Layout

Coordinates are one-based column and row pairs on a one-meter grid. Aisles occupy 176 cells in columns 1 through 22 and rows 1 through 14. The eight four-by-four islands start at columns 1, 8, 12 and 19 and rows 4 and 8. Odd islands open right and even islands left. Their adjacent input and output cells are one and two rows above the bottom row. Door transfer cells are (6,1) and (17,1). The neighboring arms and incoming pallets block columns 4, 5, 18 and 19 in row 1. Robot homes span columns 8 through 14 in row 1. The outbound lanes span columns 3 through 20 in row 14.

Every island holds eleven columns and five levels. Enumerate columns, then levels, then islands with island number varying fastest. Floors are 200, 700, 1200, 1700 and 2200 mm high. Each rack base is centered at a height of 1100 mm. Local u points toward the opening and v toward increasing rows. The outer rows use u values -900, -300, 300 and 900 at v equal to -1600 and 1600 mm. The rear column uses u equal to -1600 mm and v equal to -600, 0 or 600 mm. Transfer centers use u equal to 1440 and v equal to -450 or 450 mm. These transfer addresses are for records and drawing. In the [station model](rack_arm.md) each island FIFO comprises two one-box lanes. The local belt centers have Y coordinates -840, -320, 320 and 840 mm. Left-facing islands reverse the roles of the two pairs.

Robots cannot move north from columns 5 and 16 in rows 3 through 11, or south from columns 7 and 18 in rows 4 through 12. Use directed shortest paths for assignment and excess time. Try home before parking. Parking includes the outer four columns on each side of rows 2 and 12, plus columns 8 through 15 on row 12. Retain the earlier tie order and jam resolution.

## Intake and capacity

Check validity, size, mass and vertical arm margin in that order. The horizontal limits are 670 mm on the longer edge and 480 on the shorter. Height is at most 430 mm. A human removes a rejected box immediately. Assign accepted arrivals to the shorter incoming pallet queue, favoring the first door on ties.

Apply the [side-grip screen](rack_arm.md) to accepted arrivals. A height below 100 mm or a sliding or tipping margin below -0.000001 requires island 8. For box mass w in kg and long side L in mm, set m = w + 1.7 and z = (w (200 + L/2) + 170) / m. If 0.95 min(20, 24 - z/50) - m is below -0.000001, side handling requires island 8. Check all accepted boxes against the enabled slot count and all restricted boxes against the enabled slots of island 8 before dispatch. Reserve that capacity even for restricted boxes yet to arrive.

## Work at each decision

1. Process new scan failures and requests, then restore interrupted routes. A diversion releases its destination unless drop service has already started.
2. Cancel tentative feed claims. Keep real feed occupancy, a robot delivery destination and the claim of a box on or approaching an outbound belt unless diverted.
3. Fill open lanes and apply the [outbound rules](two_arms.md) in station order. Release a known order once every box has a request, a rejection or an arrival that has left the incoming pallet. At most one outbound station handles a pallet recall.
4. Visit lanes in admission order and consider their next six boxes. Use the first vacant feed after accounting for deliveries already headed to another lane. A box awaiting cross-lane pickup occupies both its source and its destination. A rack-out box changes its claim when assigned to another lane.
5. Start free door arms in order, then free rack arms in island order. Door operations use handleS = 18 seconds. All rack operations use rackS = 42 seconds, including passes. Accumulate those durations separately in busyS. The replay computes the grip decision independently and checks both service intervals. Door arms move the oldest incoming box to their short belt. Rack arms prefer retrieval when output space exists, first for diverted boxes in request order and then for reserved lane demand. A box at the head of the island input can pass directly to output. Otherwise the rack arm shelves the first incoming box. Retrieval frees its reserved slot at completion.
6. Assign free robots first to returns, then supplies from belt fronts or other feeds, then remaining outbound belt fronts, then storage from door belt fronts in arrival order. Keep feed claims on failed routes and free any storage slot just reserved.

Each belt holds two boxes in arrival order. The source remains occupied until handler completion or robot Pick. A storage destination needs an enabled vacancy and fewer than two unfilled reservations. Among eligible islands minimize same-order occupancy, total occupancy, directed door distance and island number in that order. Reserve its first open slot immediately. Robot transfer service takes eight seconds at each end.

## Evidence

The [record format](data_model.md) separates the three handler types. The island replay reads the schedule and configured map plus only the event log, jobs, deck changes, arm replies and problem rows. It reconstructs queues, physical occupancy, source dwell, active lane history, order and recall handling, geometry, swaps and loading. The traffic audit checks directed steps, service times, stops and endpoint conflicts. The snapshot validator reconciles stock and reservations. See [limitations](limitations.md) and the [review procedure](history/review_v44.md).

## Recorded views

The [v34 overview](warehouse_view.md) uses the same event history, including FIFO ownership during service. Its arm strokes and truck and staging positions are illustrative. The [rack cutaway](rack_arm.md) demonstrates two local transfers at double speed. It uses the same geometry and timing without a dynamics simulation. Neither view changes warehouse routing or service times.

## Optional large-arm area

With [heavyZone](heavy_zone.md), load-limited intake stock accepted by both large-arm checks is restricted to door 2, island 8 and lane 3. This reserves island capacity in addition to the original side-load screen. On the last island a fork provides bottom support. The illustration distinguishes large arms by an outlined octagon and shows active heavy stock with a thick edge. All floor coordinates remain unchanged.
