# Exception and pairing gate

S10 has 30 policy checkpoints, 20 exception checkpoints and one verdict. The two [prior gate](flow_gate.md) regressions are separate entry conditions. Only the v45 frozen code archive may open the evaluation. Never run a new selection to improve a result.

## Fixed demand

The first attempt uses gate ranks 121 through 200. For a scenario index i, the five one-based ranks are 121 + mod(stride times (i - 1) + j - 1,80). The stride is eight for A and four for B. The rehearsal uses 1 + mod(5 times (i - 1) + j - 1,50) over tuning orders. Follow the v35 input cap of 400 by omitting trailing orders and recording their ranks. Retain original risk ordinals and the frozen planner. A rank zero denotes the additional three-box synthetic order using ordinal 9000 + i.

The seed is the six-digit family prefix times 10000 plus 100 times i. The prefixes are 202710 for A and 202711 for B. A separately authorized second assessment would use 202720 and 202721 and must disclose reuse. Every draw uses the one-based seeded permutation.

- Draw j schedules the j-th order's members in the next consecutive ten-second arrival slots. The first box comes at 10. Known time is zero in through mode. Stock notice is the first truck boundary at least a truck period beyond the last receipt. Due times are notice plus 5400 plus 1800 times (j - 1).
- Draw 11 selects parcels, 12 vehicles, 15 incident clocks, 16 rack units, 17 eligible interval witnesses, 18 order roles, 19 the quantity edit, 20 the synthetic heavy recall, 21 the oversize return and 22 positions within a corridor. Each offset is added to the seed.
- All scenarios use the actual island model, seven ordinary vehicles and the default geometry and arm planners. Enable heavy handling and priority. Unless stated otherwise, service starts normal and options retain their [defaults](options.md). No reference trace can determine routing or service.
- For A, odd scenarios start in stock mode and even scenarios in through mode. Each uses fixed, oneway and twoway supply. For indices six through ten, stop two distinct vehicles at notice plus 600 and 1200, for 120 and 180 seconds. Request the first two shuffled parcel IDs at notice plus exactly 900 and 1800 seconds.

SHA-256 covers a canonical UTF-8 line format with LF after every line. Include the seed, fleet and capacity, each rank, original risk ordinal, local order name, notice, deadline, class and count, then the members in source order with dimensions, weight in binary64 hexadecimal, high-risk membership and arrival. The frozen mean and risk allocation determine the probabilities from this identity. Append the full exogenous receipt script. Only digests and anonymized metadata go into the report.

## B scripts

The time offset T is 60 plus the first permuted second modulo 300. All 20 use through arrivals. B12 delays the chosen urgent notice to the stock boundary to represent inventory already on hand.

| Trial | Additional input |
|---|---|
| 01 | Three distinct robot interruptions at T, T + 600 and T + 1200 for 120 seconds each |
| 02 | Stop a loaded robot for 900 seconds at the midpoint of a witnessed trip |
| 03 | Two distinct robots fail permanently within the minute starting at T |
| 04 | A1 loses 300 seconds at T |
| 05 | A2 stops for 1800 seconds in a placement on a partly built deck |
| 06 | K3 loses 300 seconds at T |
| 07 | K5 loses 1800 seconds at T |
| 08 | U1 loses 1800 seconds at T |
| 09 | Close one segment of the right aisle for 900 seconds |
| 10 | Two overlapping aisle closures for 600 and 900 seconds and a robot interruption for 300 |
| 11 | All ordinary robots start at 30 percent charge |
| 12 | One urgent order with earlier receipts |
| 13 | Select an urgent order before arrival and use E1 |
| 14 | Change due date and class, drop a carton and cancel an order, on four distinct orders |
| 15 | Ten simultaneous requests interleaving old, recent and future arrivals |
| 16 | Five unreadable labels and two separate requests |
| 17 | Append three heavy cartons, one requested |
| 18 | Four extra side-route items with one return |
| 19 | Two scan failures, one robot outage, one rack outage and three requests within 600 seconds |
| 20 | Two-way negotiation, charge, express, heavy and side handling, all four edits, unreadable labels, recalls, a stop, four types of outages and a closure |

B02 ranks uninterrupted pick-to-drop intervals by box ID, breaking ties by start time. B05 ranks A2 placements with an earlier placed member on that deck. Select the first seeded index and use the lower integer midpoint. The receipt records the physical actor, member, interval, draw and population. For B19 the first successful baseline scan anchors a 180-second candidate cluster. Select two labels and add interruptions and requests in the fifth minute after the anchor. The actual failed scans, outage starts and requests must fit the same 600-second window. The initial schedules use no knowledge of the resulting success or cost.

## Qualification and evidence

1. A must have identical SHA-256 demand in each triple. A1 through A5 require exact agreement of pallet count, sorted identity, position, rotation and unrounded ERC. The independent implementation reconstructs ERC from the layouts as a separate check. The two computational implementations may differ by at most 1e-10 on that reconstruction.
2. All 30 A jobs must complete without a stall, discrepancy, missing, duplicate, unsafe or wrongly shipped item. For each A policy run the full plant twice and compare the serialized result byte for byte. Exclude only wall timings, including per-decision wall time. Save both hashes and the equality flag. No negotiation exceeds three rounds. No speed threshold is used.
3. B checks, in order, completion and stall flags, inventory and physical audits, all requests before loading, exact service interventions, shipment reconciliation and independent agreement. A request after a documented load cannot undo it. Retain such a late receipt and distinguish it from any pre-load return.
4. Rebuild the alarm list from the incident script with the v41 strict 600-second boundary. A removed robot with an interrupted task and no release causes a hold. Reconstruct transfers at an intake alarm from waiting ordinary arrivals and count recorded manual rack service separately. Require agreement with the manual receipts, final HOLD set and category counts. An unexplained handoff fails.
5. The v30 scan rule reduces the shipping quantity. Require two retry scans, the third failure, removal from the planned deck and a confirmed problem-pallet receipt. No label exclusion is allowed from the input flag alone. Also report a separate edit-only equality that counts no scanner reductions. This interpretation is marked REVIEW in the [decision record](decisions.md).
6. Check both side-route final dispositions and the entire route. Compare the independent chronology, service ledger, poses, arm actions, trajectories, control scripts and progress observations. The arm motion comparison allows 1e-6 degrees for joint and yaw values. Verification preserves both negative results and operational errors.

The result is local development evidence. It does not establish an efficiency ranking, general recovery or real equipment safety. Two overhead films use only saved scene projections for B19 and B20. Their clocks show simulated time. Samples are denser around incidents. See the [review guide](history/review_v45.md) for reproduction and immutable artifacts.

## Hand checks

- One loaded robot R2 picks O01-001 at 18 and finishes delivery at 39. The only candidate interval contains 21 seconds. Its lower integer midpoint is floor((18 + 39)/2) = 28. A 900-second failure triggers the staff boundary at 628 and repair at 928.
- A2 places the first of two cartons at 59. Scanning the second takes two seconds and placing it takes 18. Its eligible interval is [61,79) and the interruption is at 70. The first placement is excluded because the pallet had no built prefix.
- In synthetic B02 the seeded interval is [178,197), so the stopped vehicle carries the actual parcel at 187 and its one HOLD receipt appears at 787. Both issue rules are tested before formal evaluation.

## Post-failure protocol

The [first review](history/review_v45.md) records the failed B06 screen dispositions and keeps the original outcomes. Section 4 of the brief calls for a second assessment. It reuses the same 80 already observed order ranks. These trials cannot serve as a fresh holdout. The script generator and the qualification requirements stay fixed. The specified new prefixes are 202720 and 202721. The tuning-only practice uses those prefixes with the original 50 tuning ranks and original tuning risk ordinals.

The operator change is uniform. Whenever ordinary intake rejects an item for size, weight or bigArm, dispatch it with the [v37 carrier](oversize_zone.md), including when there is no extra manifest. Other checks, limits, interventions and the extra manifest for B18 and B20 stay unchanged. Do not route an invalid record as freight. Retain the ordinary screen receipt even when its physical destination changes.

Join each rejected ID to exactly one automatic side route in arrival order, following any additional synthetic items. The ordinary screen time must equal the aisle arrival. Check the intake reason, waiting interval, pick, receipt, requested return or actual truck load and departure. Count the item once. An unexplained HOLD, duplicate, invalid reason, missing route, manual handling or unsupported item fails. The v37 audit checks the full carrier trajectory before the gate checks terminal receipts. The independent reference compares the full leg list and event records. At a time strictly before its arrival, the diverted box is still expected by ordinary intake. On arrival it moves to the side inventory. The temporary ordinary recall handoff for screened freight never substitutes for an actual O-RET receipt.

The first gate keeps its original interpretation of HOLD in the shipment subset. Under the second rule every screen also needs a valid receipt for shipment reconciliation. A human move requires independent fault evidence. The report gives ordinary and reconciled departures separately and includes a list of side transfers. Aisle-only synthetic items are recorded apart from original carton counts. Neither a changed service rule nor a changed seed permits retroactively revising the first verdict.

### Additional hand checks

1. In the synthetic through-flow B06, one screened item arrives at 10. Pick finishes at 40. The greater port or center displacement is 15500 mm. Driving takes ceil(15.5 + 1000/300) = 19 seconds. After the 30-second drop it is ready at 89. The truck opens at 1200. Loading ends at 1260 and departure is 1800.
2. In synthetic B15 the same physical receipt at 89 is followed by a recall at 159. The carrier is home. The empty approach takes 19 seconds, pick 30, the move from the exit to returns 5 and deposit 30. The completed return is at 243. No truck load is allowed.
3. The stock example at second 30 waits for order notice at 3600. The first eligible loading window starts at 4800. Loading ends at 4860, departure at 5400. A separate 2001 mm load exceeds the 2000 mm limit and must fail automatic recovery.

The original code archive and its failed stage are prerequisites for a new lock. The second archive has its own name and computation. Budget continuations remain in the original case directory for that attempt. Never start either series again once reserved.

### Interrupted carrier receipt

In synthetic case 545 the second transfer starts a 19-second loaded trip at 138. It is recalled at 144, six seconds into motion. For a 10/3-second ramp, the traveled fraction is 13/47 and braking adds 5/47. Record the position on interruption first, then add braking distance to that recorded point. The vehicle stops at 148 and the next trip begins at that precise position. Both items return. The gate compares the two reference coordinates exactly. Updating a single coordinate by one floating-point step fails the comparison. A separate numerical check compares the integrations over every pair of ports and interior second.
