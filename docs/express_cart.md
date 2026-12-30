# Express pallet carrier

Use the island model with logical `heavyZone`, `priority` and `expressCart` all enabled. E1 is independent of the seven ordinary vehicles. With the express option omitted or false the earlier dispatcher, evidence and scan durations are retained.

## Collection

An urgent label routes potentially eligible arrivals to IN-2. Release to the vehicle requires order notice, no prior committed ordinary intake lift, and an available carrier. If multiple urgent orders are waiting, use the existing priority order. The input class is known for tentative door selection even if the actionable order notice comes later. An ordinary lift already in progress disqualifies the order for E1. This prevents the two handlers from claiming one parcel. Timed promotions use ordinary lanes.

Both doors scan before moving each item. U2 can place an eligible parcel on E1 even when the ordinary belt is full. Take the earliest available parcel with a legal position, using the first stable candidate and the order deck height and weight limits. If every available candidate fails, close and transport the full deck and continue after the empty return. If no candidate has arrived yet, wait. While the vehicle is away U2 can unload other orders and requested parcels. An order with no collected boxes needs no trip.

A request before a lift routes the box via B2 and an ordinary return. An already committed good lift finishes on the cart. A loaded return waits for handoff and uses the existing station extraction.

## Intake label decisions

U2 checks the label only after selecting the first feasible parcel. A good parcel keeps its single Collect completion after scanS + handleS. Each failed read uses scanS and produces a Scan at IN-2. A retry reports again. After scanTries failed reads, record unreadable or mismatch immediately. This completes that parcel's part of the order. Give it the same queue position as a request received at that instant, without opening a request. Other feasible collections still have priority. Unload to B2 takes the usual scanS + handleS. A vehicle delivers the carton to RET. No issue pallet is occupied. The order can ship its other cartons or close without an empty run.

A request arriving during an attempt is applied at that attempt's completion, with outcome recall. A withdrawal that keeps the parcel in stock finishes the attempt with kept. A request arriving at a completion observes that completion first. After rejection the request stage is problem. The public receipt ends at delivery or at the request time if delivery already occurred. It causes no second trip or order count. An interrupted attempt is restarted in full. Earlier completed attempts survive. The existing [alarm policy](faults.md) still applies when rescue takes over.

The original v39 instruction deferred a bad label to handoff. The v61 correction replaces only control 14's expected outcome in expressCartTest using the [new controls](../tests/fixtures/cart_scan.json). The historical input, original fixture and other expectations are preserved. Convey treats a bad label on E1 as an invariant violation. Ordinary orders retain the outbound scanner.

The express scan counter credits completed attempts, collections, retained lifts and ordinary unloads. Busy time retains the time booked for an interrupted service. An intake problem row has an empty pallet ID and zero pose placeholders. Read its location from the event history. The [audit](api/ab.md#rapauditcart) checks the label, scan chain, return, and optional request receipts separately from the transfer replay.

## Movement and handoff

E1 occupies the four cells at its lower-left anchor. A two-second step reserves the union of source and destination, six cells for both intervals. Both the vehicle and ordinary path solvers respect prior route reservations, including stationary tails. Remove only the eight parking points in the two rightmost end areas when enabled. The time search covers the directed right corridor, including waiting. Choose earliest safe arrival, then fewest moves. Trace back preferring a wait and then the first predecessor by column and row. The carrier uses columns 17 and 18 for northbound travel and columns 16 and 17 southbound.

A failed search schedules a one-second retry. After 120 consecutive blocked seconds, clear ordinary unstarted routes as for a failure, keep active services, give E1 first search and replan the others. A stationary failed robot remains a hard obstacle. On disruption retain a two-second vehicle step already in progress. If it is the last step, keep its original arrival. All other unstarted steps can be replaced.

The cycle log marks dispatch. CartGo records arrival at E-OUT, CartSwap completes the exchange, CartBack completes the empty return and Convey records the outbound receipt. Both the empty return and convey start at the exchange completion. The truck cannot take an early full pallet while collection continues or before all initial transfers arrive. Existing capacity and return rules apply after handoff.

## Checks by hand

For one known urgent order with three 300 by 200 by 150 mm parcels, at 3 kg each, no other jobs and no failures, the clock is as follows.

| Second | Event | Effect |
|---:|---|---|
| 0 | OrderArrival | Claim E1 |
| 10 | BoxArrival | Start the first 2 + 18 second lift |
| 20 | BoxArrival | Wait on IN-2 |
| 30 | Collect, BoxArrival | Finish box 1 before arrival 3. Start box 2 |
| 50 | Collect | Start box 3 |
| 70 | Collect | Close the deck and leave |
| 100 | CartGo | 15 steps, start the exchange |
| 130 | CartSwap | Start the conveyor and the return |
| 164 | CartBack | 17 steps |
| 190 | Convey | Pallet at OUT |
| 1200 | TruckReady | The order is available |
| 1260 | Load | One deck aboard |
| 1800 | Depart | All three boxes shipped |

A second example uses eight 655 by 475 by 420 mm parcels. The 1200 by 800 deck admits two per layer with one turned. Three layers reach 1260 mm, a fourth would reach 1680 mm. Six lifts after second 10 fill the first deck at 130. With a 94 second cycle and two more lifts, the last two leave at 264. Both pallets share the same truck. If a lone box is requested at 10 before arrival at 40, there is no loaded trip. The parcel follows the ordinary return path instead.

## Three intake checks by hand

1. In control 1 use the same three arrivals at 10, 20 and 30. The first label is unreadable. Three reads of two seconds end at 12, 14 and 16. At 16 no other box is ready, so the unload finishes at 16 + 2 + 18 = 36. R7 travels three cells and picks for eight seconds to finish at 47. The 28-cell trip and eight-second drop end at RET at 83. In parallel two 20-second collections end at 56 and 76. The loaded trip ends at 106, exchange at 136, empty return at 170 and conveyance at 196. The truck opens at 1200, loads at 1260 and departs at 1800 with two cartons. One problem, zero recalls and zero manual holds remain.
2. In control 3 only the first carton arrives. A request at 13 is inside read two. That attempt ends at 14, the unload at 34, pickup at 45 and return at 81. There is one actual recall, zero problems and no pallet.
3. In control 4 the same single carton has no request. U2 stops at 13 for 17 seconds. The first read is retained. Attempts two and three end at 32 and 34. The unload ends at 54. Pickup at 65 and delivery at 101 complete the only move. E1 makes no trip.

Control 24 instead has arrivals at 10, 11 and 12. Two waiting good cartons go first after the failed decision at 16. Their collections end at 36 and 56. The task to return the first carton becomes available at 76.

## Geometry and limits

With the vehicle docked at each endpoint, each of the seven homes has paths to and from all ordinary service points. The farthest planar corner from the second door base is sqrt(1100^2 + 1350^2) = 1741.4075 mm. This is below the nominal 2050 mm reach. Neither full pose coverage of every pallet position nor tool, arm or payload swept volumes were verified. The grid drawing shows the vehicle footprint and count. The specified physical pallet center is used for the reach screen.

## Local pilot

The [three-way pilot](../results/p4_cart.md) pairs the same ten five-order tuning groups as the priority pilot. All variants use heavy hardware. The baseline uses neither service priority nor E1, the second enables priority alone, the third adds E1. Use identical ranks, order notices at zero, v38 deadlines and classes, and seed 20270800 + 10g + j for each arrival permutation.

The third order starts arriving last at second 900. To preserve the order of the other four groups, use the largest integer gap up to the normal map gap that places every earlier arrival strictly before 900. The urgent stream uses the normal map gap. This compressed arrival assumption is marked for review. Compare both departure gains and losses. Additional arm busy seconds are counted across both doors, separately from the last intake timestamp. These observations apply only to the paired local schedules.

## Replanning from a destination visit

If a disruption cancels an unstarted detour while the vehicle is visiting its own terminal, the remaining route can have zero steps. The service still requires a physical arrival step. With a clear terminal throughout the planning window, reserve the first legal outward step and matching return with no conflicting swept cells, or retry. This applies only to a previously moving vehicle at its goal. A future terminal conflict still requires the ordinary timed route search. The [progress argument](progress_argument.md#a-disrupted-visit-to-the-carriers-destination) gives the assumption and the adverse example. The owner should review this convention before using the model for physical plans.
