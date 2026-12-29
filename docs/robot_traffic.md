# Robot traffic in the synthetic warehouse

The baseline below uses rows. Both layouts use parking cells from the map in row-major tie order. With [rack islands](rack_islands.md), the four side aisles have directed edges. Use the distance from the robot to the source and from the source to the destination. The route search propagates arrivals from legal predecessors, propagates return feasibility from legal successors and backtracks only through legal predecessors. The traffic audit checks wrong-way steps independently. At most seven robots compete for a task batch. Reuse ordered permutations with the same fleet and batch sizes.

The [warehouse model](warehouse_flow.md) defaults to independent travel. Enable traffic to reserve a route for each robot, including the return after dropping a box. Existing calls without the switch keep the v27 fields. Without requests the v28 rules are unchanged. With [recall](warehouse_recall.md), return jobs take priority. A diversion frees its destination and triggers the same batch invalidation as a stop. An ongoing drop finishes first. A return carries its box to RET.

```matlab
addpath('src')
map = rap.warehouseMap();
opts = struct('traffic',true,'robots',4,'stops',[1 60 90;2 75 40]);
W = rap.runWarehouse(map,inbound,opts);
tracks = rap.robotTracks(W);
report = rap.warehouseReport(W);
assert(isempty(rap.validateWarehouse(W)))
assert(isempty(rap.auditWarehouse(map,inbound,W,true)))
assert(isempty(rap.auditTraffic(map,W)))
```

Here `inbound` is a synthetic schedule. A stop row gives robot number, start second and positive duration. Start times are nonnegative integers. Sort by start then robot and require a positive gap after recovery for another stop of the same robot. Invalid settings raise `rap:WarehouseInput`.

## Occupancy

`tracks{r}(t+1,:)` contains [column row] at second t. The final row is the last event second. A step waits or moves one orthogonal cell. Both endpoints belong to the robot throughout that interval. This excludes head-on swaps and moving straight into a cell another robot is leaving. Both cells must be walkable. R1 through R5 have private homes in columns 18 through 22 of row 1. Even an unused home remains reserved. Pickup and drop each require eight complete stationary intervals.

## Choosing a route

`[path,done] = rap.planRoute(map,t,r,paths,goals)` takes absolute tracks starting at zero. Each track persists at its last cell. The start cell of r comes from its track at t. Goals are two rows for a new job, one for a carried box and none for a return. A successful path includes the unchanged past and the new suffix. The vector done contains absolute service completion seconds. An empty path means no route was found.

The search covers offsets 0 through 600 with service starts no later than 591. It first seeks the robot's own home. Only if that fails does it try columns 1 through 17 of rows 2, 3, 12 and 13. Any chosen endpoint must remain safe through offset 600.

1. Mask out both ends of every other robot's step. Propagate the cells that can still reach a parking destination backward through these masks. The stationary tail can reuse identical layers.
2. Propagate reachable cells forward. When a full pickup dwell fits, insert a carrying state with its pickup start as the label. For the same cell and second an earlier pickup can follow any future available to a later one. Keep only the earliest label. Take the first feasible last service start whose completion can still lead to parking.
3. For the final leg choose the earliest safe arrival, then the lowest row and column. For each leg, reconstruct backward through the reachable cells for the fixed times. Try predecessor offsets in order (+1,0), (-1,0), (0,+1), (0,-1), (0,0). Require both endpoints to be free in that step.

The independent Python reference uses integer bit sets and intersecting forward and backward waves to fix the pickup time. Both implementations apply the same priorities. A temporary space lets another robot use a blocked approach even when the first robot cannot get home.

## Jobs and jams

After a timestamp batch, first handle invalidation and resolve missing routes, then admit pallets, start the arm and assign new work. A healthy unassigned robot can take a task on its way home. Reserve destinations provisionally in Supply, Reject and Store order, up to the number of free robots. Use the original map distance from each current cell to each pickup. `rap.assignRobots` enumerates row tuples to minimize total distance and breaks ties by the lexicographically smallest tuple in task order.

Plan the chosen jobs sequentially in task order. Each accepted path immediately constrains the next one. If a job has no route, release its destination, preserve its source, omit that box for this batch and repeat assignment with remaining robots. Only successful assignments enter W.jobs. A job schedules only its next completion. Pickup uses the planned drop time when it is still available.

For a standalone jam, call `[paths,done,scheduled] = rap.settleRoutes(map,t,paths,goals,pending)`. Goals are a cell array of waypoints, one matrix per robot. The optional pending vector lists robots needing routes. With no pending argument all robots participate. For example, at t = 0 each path can be a single start cell and each goal a single drop cell. Each done entry gives the completion times for that robot. The scheduled vector preserves adoption order for event numbering.

Try robots with jobs first and use increasing robot numbers within each group. Repeat for unresolved robots after a successful pass. If an entire pass fails, the first stationary robot away from home that can move to safety yields. It keeps its job and the group tries again. A moving robot cannot yield again in the same batch. Unresolved jobs wait for the next event. Temporary parking is retried once the idle robot has arrived.

## Stops and recovery

Schedule failure and recovery pairs after the first TruckReady. Both event types record the robot ID and a done outcome. Completion events precede failures and recoveries at equal timestamps. Once per affected timestamp, invalidate all routes and cancel pending pickup and drop events. Never recycle their IDs. A healthy robot already handling a box finishes that service under the original event ID. Discard its later route. An interrupted robot remains stationary with its cargo and reservations. On recovery an interrupted service needs a fresh eight seconds.

## Independent checks and measures

The warehouse replay reads the plans and event log with the traffic flag. It permits gaps in unique event IDs and recognizes failure and recovery rows. A return trip may begin before a box arrives. The earliest pickup therefore follows both box availability and the robot's earliest possible arrival from its previous drop. Drop timing also uses a lower bound. The separate traffic audit reads the final tracks, jobs, stop schedule and end time. It verifies the grid, private homes, simultaneous occupancy, dwell intervals and immobility during stops without consulting route choices.

With [two arms](two_arms.md), splitting a pallet can require Supply from a different lane. The box remains at the source until Pick while a destination is reserved. A diversion releases only the destination. A request can redirect a robot that was already assigned to the feed, but cannot trigger a new pickup there.

The report adds moves per robot, the number of invalidation batches (reroutes), and extraS. For each job subtract the two unconstrained map distances and 16 handling seconds from its elapsed time. The first distance starts at assignment, including when the robot is returning home. Sum these differences across jobs. This measures extra busy time within the model. See [limitations](limitations.md) for the physical assumptions and the [review guide](history/review_v44.md) for the synthetic controls.

## Express vehicle reservations

With the optional [express carrier](express_cart.md), the ordinary route solver excludes the swept cells of every scheduled step and the footprint of every wait. Only the original seven robot homes remain reserved as homes. Remove parking columns 19 through 22 in rows 2 and 12. The independent traffic audit reconstructs step unions and checks both ends of all ordinary movements. It also checks the stationary prefix and final parked footprint.

## Interruptions

With [outages and closures](faults.md) enabled, a failed pre-pick job can be reassigned with its destination while a committed pickup or delivery waits. A retired vehicle ceases to reserve cells. Its constant track tail is retained only for indexing. Entering a closed cell is illegal, including any newly occupied part of E1. Already occupied cells remain available for waiting and exit. Both closure boundaries trigger replanning. Legacy stops still retain the job.

## Home charging

The optional [battery policy](battery.md) uses existing reserved homes. A low alert never discards an active job. A locked vehicle can still finish delivery, return or wait for an obstruction. Rejected proposals return uncommitted stock claims. Interruptions of pre-pick jobs retain valid destination reservations until a replacement is found.
