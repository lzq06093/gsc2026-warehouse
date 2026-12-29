# Warehouse ledger and process rules

The warehouse follows synthetic orders from the first notice to shipment. It runs as a discrete-event simulation in base MATLAB. A single ledger records physical stock, commitments and past events. These are fixed dispatch rules. No comparison of competing warehouse policies has been made.

The following baseline uses `rap.warehouseMap("rows")`, also selected by omitting the argument. [Rack islands](rack_islands.md) instead require both traffic and twoArms. In that layout humans divert rejects at intake, belts connect the handler arms to the fleet, and a valid box normally releases its order only after it leaves the incoming pallet.

## Layout and coordinates

The floor has 22 columns and 20 rows of 1,000 mm squares. The origin, approved on 2026-12-25 JST, is the left floor corner when facing into the building from inbound. Positive x runs to the right, positive y into the building and positive z up. For column c and row r the centre in millimetres is 1000 times (c - 0.5, r - 0.5). Address pairs use [c r]. The walkable mask uses (r,c).

```text
         0000000001111111111222
         1234567890123456789012   x ->
15-20    ======================   packing and outbound, outside robot grid
14       .T..111111..222222..H.
12-13    ......................
04-11    ..##..##..##..##..##..
02-03    ......................
01       .....I.......I...RRRRR
         ^ origin at floor corner below column 1
```

Each row range repeats the indicated pattern. I marks the IN-1 and IN-2 stops. R marks R1 through R5 from left to right. Each numbered lane has spaces 1 through 6, also from left to right. T is the RET returns stop, H is HOLD, # marks a rack and dots mark open floor. There are 228 walkable cells. All distances count orthogonal steps on this grid. The MATLAB map stores all pairs of shortest distances. The Python reference uses a breadth-first search from each requested stop.

The [MiR250 specifications](https://mobile-industrial-robots.com/products/robots/mir250/specifications) provide the design reference for the 800 by 580 mm footprint, 250 kg payload, 2.0 m/s maximum speed and 1,700 mm minimum passing width. Main aisles span two cells. The footprint diagonal is about 988 mm, so centred turns in distinct cells fit geometrically. Default travel ignores other vehicles. With the traffic option enabled, robots reserve both ends of every step. The model assumes a separate rack lift for higher shelves. The reference vehicle itself does not provide that lift.

Each of the 80 racks has four positions. Enumerate by column, row and level in ascending order, starting with S03-04-1. Floor heights are 0, 1400, 1950 and 2500 mm. Available heights are 1300, 450, 450 and 450 mm. Each column pair forms one block. Robots stop one cell outside the pair on the same row. The exit distance runs from that stop to (11,14). Sort positions by distance, level preference 2, 3, 4, 1, column and row. Sort blocks by minimum exit distance and block number to obtain 3, 2, 4, 1, 5. A capacity limit keeps a prefix of the original 320 addresses and retains both full-map rankings.

## Clock and inputs

All times are integer seconds in `rap.warehouseMap().time`. The table describes the model settings.

| Field | Seconds | Basis |
|---|---:|---|
| cellS | 1 | Assumed travel speed of 1 m/s, half the reference maximum |
| pickS, dropS | 8 each | Assumed handling times |
| placeS | 18 | [S8](../results/p2_cell.md) simulated 158 transfers in 2748.728 s across 20 scenarios. Their mean of about 17.4 s is rounded up. |
| swapS | 30 | Assumed empty pallet exchange |
| conveyS, loadS | 60 each | Assumed conveyor travel and loading per pallet |
| truckS, openS | 1800, 600 | Departure interval and loading window |
| limitS | 86400 | Fail with `rap:WarehouseStalled` beyond this time |
| firstDueS, arrivalGapS | 5400, 10 | Synthetic first deadline and inter-box gap |

`rap.inboundSchedule(orders,seed)` keeps P1 order records and adds knownS, dueS and an arrivalS row in original box order. Notices come at zero. Deadline ranks follow seededOrder(M,seed), one departure interval apart. Within input order m, seededOrder(n,seed+m) assigns arrivals at 600(m-1) + 10i for ranks i starting at one.

```matlab
addpath('src')
map = rap.warehouseMap();
inbound = rap.inboundSchedule(orders,20270127);
W = rap.runWarehouse(map,inbound,struct('robots',3,'slotCount',320));
assert(isempty(rap.validateWarehouse(W)))
assert(isempty(rap.auditWarehouse(map,inbound,W)))
report = rap.warehouseReport(W);
```

Here `orders` is a row of synthetic P1 orders. The example shows both resource defaults. The robot count can be 1 through 5. Duplicate identifiers or invalid times raise `rap:WarehouseInput`. The planner option takes one order and returns a section 6.5 plan. The default, `rap.warehousePlan`, compares B0 and four frozen B1 settings under the B0 count plus one. The selected count limits the second comparison of B0 and four frozen M1R settings. The four fixture cases explicitly use B0 alone. The release check passes the accepted boxes and their plan to `rap.makeLedger`. The planned placements stay separate from actual contents.

## Optional pre-load recall

With traffic enabled, [single-arm recall](warehouse_recall.md) applies when requests are present. The [two-arm option](two_arms.md) enables scanning even with empty requests. Use `rap.auditRecallFlow` for the former and `rap.auditTwoArms` for the latter, together with the traffic audit. The default rules below describe the baseline with both features off.

## Traffic option

Set `opts.traffic = true` for [robot routing and temporary stops](robot_traffic.md). The following process rules describe the default mode. In traffic mode, route settlement precedes lane admission and batch assignment replaces the nearest-robot rule. A scheduled stop or recovery invalidates route suffixes once per affected timestamp. W.paths contains the tracks. After the last event, `rap.robotTracks(W)` returns the history through that second. Use the fourth argument true for log replay and run the separate trajectory audit.

## Reading a snapshot

`rap.openWarehouse` builds a value struct. W.boxes follows input order. Its place field identifies the physical location. An unarrived box is Received with an empty place. A robot carries a Received box for storage or rejection and an InTransit box for supply. Both unarrived and carried boxes have Unknown coordinates. A pickup sets robotId and a drop clears it. Warehouse coordinates describe the bottom centre. Inbound uses the stop x and y = 0. Stored boxes use the rack centre and shelf floor. Staged boxes and rejected boxes use the stop x and y = 14500 at floor height. HOLD keeps the Received state and handoff reason. OnPallet, Loaded and Shipped use the planned pallet corner, angle and palletId.

W.orders records the transition from Expected to Released, Loading and Shipped, or to Empty. Release marks admission to planning, closure marks the last placement and shipment marks departure. Unobserved times are NaN. W.plans stores a plan per input order. W.pallets starts each deck empty and accumulates its actual member IDs, mass and top. W.shelf and W.feed include advance reservations. W.jobs records every assignment in dispatch order with robot number, box, stops, addresses and assignment, pickup and drop times.

## One batch at a time

Schedule notices in input order, then box arrivals by time and input indices, then TruckReady at 1200. `rap.warehouseEvent` assigns consecutive IDs at insertion. At the earliest time, remove the whole batch and use `rap.sortEvents` to process TaskCompletion, BoxArrival and OrderArrival in that order, with event ID breaking ties. `rap.applyWarehouse` handles one event. `rap.decideWarehouse` runs once after the batch. Continue until the calendar is empty.

1. **Intake.** Route arrivals to the shorter inbound queue, with ties going to IN-1. A box waiting for pickup still counts. Check the P1 record, footprint and height, weight and arm margin in order. The first failure is invalid, size, weight or armLoad. Limits include both footprint orientations, 1300 mm height and a margin tolerance of 0.000001 kg. Rejections go to HOLD.
2. **Lane admission.** Fill the lowest free lane from the pallet queue. When the queue is empty, release the earliest known order with all boxes present, breaking equal deadlines by order ID. Exclude held boxes while retaining IDs and input order. An entirely rejected order becomes Empty. Queue decks by ID. More than ten in one order raises `rap:TruckCapacity`.
3. **Packing.** The single arm works on the earliest admitted deck and waits for its next box. Place frees the feed space. Final placement closes the deck, frees the lane and schedules NewPallet followed by Convey. The arm waits for the swap and the conveyor delivers the closed pallet to OUT independently.
4. **Transport.** Offer Supply in lane admission order for the next six planned boxes per deck. Follow with Reject and then Store, each in arrival ID order. Skip committed boxes. Supply reserves the lowest free lane position. Store reserves a suitable slot immediately. Choose the nearest free robot to the pickup cell and break ties by number. Pick frees the source and schedules Drop. Each leg adds the relevant handling time to shortest travel.
5. **Storage.** Consider free positions of adequate height. Prefer the first eligible block already serving this order, including reservations. Otherwise prefer empty blocks, falling back to all eligible blocks. If k known unreleased orders have higher priority, use block rank k+1 capped at the number available. Take its first eligible position in slot order. With no slot, leave the box at inbound, continue with the next box and allow direct supply after release.
6. **Shipping.** At TruckReady consider whole Released orders with all decks at OUT in deadline and ID order. Stop at the first order that does not fit. Schedule Load in pallet order and then Depart. Load checks `rap.safetyGate` before moving a pallet and its members to Loaded. Refusal raises `rap:LoadRefused`. At ten pallets the final Load precedes Depart in the same second. Ship all loaded decks and open the next window only if an order remains unfinished.

## Evidence

W.log has one row per event with ID, time, type, kind, robotId, boxId, palletId, orderId, place and outcome. Unused labels are empty. Arrivals record acceptance or the rejection reason, HOLD repeats the reason and a final placement records closed. Other outcomes are done. `rap.warehouseReport` counts boxes, handoffs, pallets, timestamps and positive lateness per order. Empty orders have no closure, shipment or lateness. The overall report includes final time, event and job counts, busy seconds per robot, peak storage and inbound counts sampled after each event, direct supplies and rejection totals by reason.

`rap.validateWarehouse` reconciles a snapshot including assignments, exclusive occupancy, pose, deck membership, mass and height. `rap.auditWarehouse` reconstructs arrivals, positions, travel bounds, lane order, arm timing, pallet delivery and truck contents from input, plans and log alone. The independent Python simulation also checks exact dispatch decisions against the synthetic fixture. See the [review guide](history/review_v44.md) and [limits](limitations.md).
