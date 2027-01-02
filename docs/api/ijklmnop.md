# I to P

[All functions](index.md)

## rap.inboundSchedule

`inbound = inboundSchedule(orders,seed)`

Assign deadlines and box arrivals without changing input order.

- **Inputs**  Orders in input sequence and integer seed.
- **Outputs**  Arrivals and deadlines in that same sequence.
- **Units**  model seconds.
- **Errors**  No named project error is declared here.

## rap.inspectBox

`[reason,heavyLoad] = inspectBox(map,box)`

First failing intake check in the specified order.

- **Inputs**  Map with intake rules and one carton.
- **Outputs**  First rejection reason and heavy-load indicator.
- **Units**  mm and kg.
- **Errors**  No named project error is declared here.

## rap.intervalCase

`row = intervalCase(h,j,i)`

One outer data set and 10000 inner paired bootstrap replicates.

- **Inputs**  Distribution, sample-size index and trial number.
- **Outputs**  Resampled intervals and coverage evidence.
- **Units**  indices and normalized contrasts.
- **Errors**  Local identifiers include rap:IntervalIndex.

## rap.islandBatch

`[W,tasks] = islandBatch(W,skip,limit)`

Reserve slots immediately, including earlier jobs in this batch.

- **Inputs**  Live warehouse, skip selection and batch limit.
- **Outputs**  Reserved warehouse state and ordered transport tasks.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.islandCheck

`islandCheck(W,physical,feeds)`

Reconcile queues, stored boxes and outstanding reservations.

- **Inputs**  Warehouse and independently counted physical and feed stock.
- **Outputs**  No value. Rejects mismatched reservations or custody.
- **Units**  counts and resource indices.
- **Errors**  Local identifiers include rap:WarehouseState.

## rap.islandDispatch

`W = islandDispatch(W,active)`

Cancel speculative reservations before admitting decks.

- **Inputs**  Warehouse and active-work selection.
- **Outputs**  Warehouse with reconciled admissions and reservations.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.islandHandling

`[W,entry] = islandHandling(W,entry,i)`

Complete service before releasing the source place.

- **Inputs**  Warehouse, service event and resource index.
- **Outputs**  Post-service inventory and recorded event.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.islandMap

`map = islandMap(map)`

Directed floor, transfer addresses and nominal arm-relative slots.

- **Inputs**  Base warehouse parameters.
- **Outputs**  Directed layout with slot addresses and transfer geometry.
- **Units**  cells and local mm.
- **Errors**  No named project error is declared here.

## rap.jitterStep

`[W,wait] = jitterStep(W,i,action)`

Observe a service overrun only at the nominal completion event.

- **Inputs**  Warehouse, service index and action type.
- **Outputs**  Recorded overrun and additional wait.
- **Units**  model seconds.
- **Errors**  No named project error is declared here.

## rap.jointLeg

`leg = jointLeg(station,qFrom,qTo,loadMm,obstacles)`

Certify an unwrapped joint segment with a downward flange.

- **Inputs**  Station, initial and final joints, held size and obstacles.
- **Outputs**  Checked joint segment with feasibility evidence.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:MoveInput.

## rap.lineLeg

`leg = lineLeg(station,xyMm,zFrom,zTo,yawDeg,loadMm,obstacles)`

Check the swept prisms first, then certify the links in height.

- **Inputs**  Station, planar point, height pair, yaw, load and obstacles.
- **Outputs**  Checked vertical segment with clearance evidence.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:MoveInput.

## rap.loadBedBpp

`orders = loadBedBpp(file, expectedBytes)`

Read BED-BPP into preallocated order and box columns.

- **Inputs**  Dataset path and expected byte count.
- **Outputs**  Column-oriented order and carton records.
- **Units**  bytes, mm and kg.
- **Errors**  Local identifiers include rap:DataFile, rap:DataFormat.

## rap.loadMargin

`margin = loadMargin(station,weightKg,heightMm)`

Approximate payload headroom using the combined center of mass.

- **Inputs**  Station, carton mass and height.
- **Outputs**  Estimated remaining payload at the combined load center.
- **Units**  kg and mm.
- **Errors**  Local identifiers include rap:MoveInput.

## rap.makeLedger

`ledger = makeLedger(order, plan)`

Start with the audited plan, preserving the order's box sequence.

- **Inputs**  One order and an audited plan.
- **Outputs**  Initial recovery ledger retaining carton identities.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Local identifiers include rap:InvalidPlan.

## rap.makeOrder

`order = makeOrder(orders, orderId, shuffledIndex, meanRate)`

Materialize exactly one compact order with synthetic recall probabilities.

- **Inputs**  Column store, order key, shuffled rank and mean risk.
- **Outputs**  One full order with assigned carton risks.
- **Units**  mm, kg and probability.
- **Errors**  Local identifiers include rap:UnknownOrder.

## rap.methodConfigs

`configs = methodConfigs()`

Fixed section 6 catalog. Retain both named pairs of equal settings.

- **Inputs**  No arguments.
- **Outputs**  All named setting rows including the equivalent pairs.
- **Units**  weights and fractions.
- **Errors**  No named project error is declared here.

## rap.nextStates

`targets = nextStates(state, entity, duringRecall)`

Enumerate allowed automatic destinations in the v1 state table.

- **Inputs**  Origin state, entity kind and recall indicator.
- **Outputs**  Vector of permitted new states.
- **Units**  text labels.
- **Errors**  Local identifiers include rap:InvalidEntity, rap:InvalidRecallFlag, rap:InvalidState.

## rap.offline

`down = offline(W,unit)`

Only the current state is visible to dispatch.

- **Inputs**  Warehouse and resource name.
- **Outputs**  Current fault status with no lookahead.
- **Units**  logical.
- **Errors**  No named project error is declared here.

## rap.openBattery

`W = openBattery(W,o)`

Optional integer energy accounting for the ordinary fleet.

- **Inputs**  Initial warehouse and charging settings.
- **Outputs**  Warehouse with enabled or inactive energy accounting.
- **Units**  integer energy units and model seconds.
- **Errors**  Local identifiers include rap:BatteryEmpty, rap:WarehouseInput.

## rap.openCart

`W = openCart(W,in,opts)`

Configure E1 without changing any of the seven robot identities.

- **Inputs**  Warehouse, input orders and cart options.
- **Outputs**  Warehouse with the optional dedicated tug.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.openCell

`c = openCell(station,ledger)`

Begin automatic handling at home with no load or side stock.

- **Inputs**  Station definition and recovery ledger.
- **Outputs**  Initial home configuration with an empty buffer.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:CellInput.

## rap.openChanges

`W = openChanges(W,in,opts)`

Bind the input script and allocate IDs in the supplied order.

- **Inputs**  Warehouse, manifest and change settings.
- **Outputs**  Warehouse with unique edit identities and pending events.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.openFaults

`W = openFaults(W,opts)`

Validate the full schedule, then enqueue independent observations.

- **Inputs**  Initial warehouse and outage options.
- **Outputs**  Validated incident schedule in the pending queue.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.openIslands

`W = openIslands(W)`

Check static capacity once, before scheduling any transfers.

- **Inputs**  Initial warehouse and layout capacities.
- **Outputs**  Starting island resources and reservations.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.openSpots

`[list,polygons] = openSpots(placed,sizeMm,rotationsDeg,loadKg,weightKg)`

Keep stable candidates in their original order on any one deck.

- **Inputs**  Existing placements, box size, rotations, deck load and box mass.
- **Outputs**  Stable choices with contact polygons in enumeration order.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:CellInput, rap:PlacementInput.

## rap.openSupply

`W = openSupply(W,in,o)`

The fixed policy has no extra mutable state.

- **Inputs**  Warehouse, input orders and supply policy.
- **Outputs**  Warehouse with the selected feed planning state.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.openWarehouse

`W = openWarehouse(map,inbound,options)`

Initialize the station resources and schedule all external input.

- **Inputs**  Warehouse map, inbound schedule and options.
- **Outputs**  Initial resources, carton ledger and event queue.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.opposingRoutes

`out = opposingRoutes(m,seed)`

A separate two-robot probe at the two active feed strips.

- **Inputs**  Island map and seed.
- **Outputs**  Start positions, routes and times for an opposing pair.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include test:Stall.

## rap.orbitClock

`c = orbitClock(index)`

Set the presentation and observation times on the synthetic movie grid.

- **Inputs**  One zero-based integer from 0 to 1079.
- **Outputs**  Frame, fps, tick, fraction and view angles.
- **Units**  Seconds and degrees.
- **Errors**  film:OrbitFrame for a missing or invalid index.

## rap.orbitFleet

`fleet = orbitFleet(map,from,to,u)`

Interpolate the two-dimensional centres of vehicles on consecutive ticks.

- **Inputs**  Island map, two consecutive ledger scenes and a fraction in [0,1).
- **Outputs**  Centre x and y, loaded flag and stopped flag per robot.
- **Units**  Millimetres and flags.
- **Errors**  film:OrbitStep for invalid ticks, fractions or locations.

## rap.orbitFrame

`f = orbitFrame(plan,index)`

Sample articulated work and vehicle handoffs on the presentation grid.

- **Inputs**  Compiled synthetic history and zero-based frame index.
- **Outputs**  Clock, fleet, boxes, counts, pending items, joint rows and ownership.
- **Units**  Millimetres, seconds, counts and degrees.
- **Errors**  film:OrbitPlan for inconsistent visits, reach or projected custody.

## rap.orbitPlan

`plan = orbitPlan(W)`

Prepare the specific four-order synthetic film for the orbital camera.

- **Inputs**  Completed and audited synthetic island run.
- **Outputs**  Station visits, screen locations, discrete ledger and rack paths.
- **Units**  Millimetres, model seconds and joint angles in degrees.
- **Errors**  film:OrbitPlan for an incompatible input or discontinuous transfer.

## rap.oversizeCase

`[result,items] = oversizeCase(control)`

Decode portable synthetic controls. No external orders.

- **Inputs**  Portable numeric control.
- **Outputs**  Synthetic side-aisle history and scripted items.
- **Units**  mm, kg and model seconds.
- **Errors**  Local identifiers include test:AisleClock, test:AisleItems, test:AisleLegs, test:AisleLog.

## rap.oversizeCollect

`side = oversizeCollect(W,inbound,items)`

Route screened stock once, leaving the ordinary log intact.

- **Inputs**  Completed ordinary floor, inputs and additional wide items.
- **Outputs**  Dedicated-aisle records linked to screened parcels.
- **Units**  mm, kg and model seconds.
- **Errors**  Local identifiers include rap:OversizeAudit, rap:OversizeInput.

## rap.oversizeInput

`items = oversizeInput(items,map)`

Check scalar fields and stable, unique item labels.

- **Inputs**  Wide-item records and corridor layout.
- **Outputs**  Validated item list with preserved labels.
- **Units**  mm, kg and model seconds.
- **Errors**  Local identifiers include rap:OversizeInput.

## rap.oversizeMap

`m = oversizeMap()`

Separate fenced side aisle. All distance fields use mm.

- **Inputs**  No arguments.
- **Outputs**  Fenced lane dimensions and vehicle constants.
- **Units**  mm and seconds.
- **Errors**  No named project error is declared here.

## rap.oversizeScene

`a = oversizeScene(result,times)`

Sample the secondary history without scheduling new actions.

- **Inputs**  Side-aisle result and display times.
- **Outputs**  Recorded carrier and inventory snapshots at those times.
- **Units**  mm and seconds.
- **Errors**  The historical overlay can omit a carried item. Use demoAisle for vehicle custody. No named project error is declared here.

## rap.oversizeSeconds

`seconds = oversizeSeconds(distance,map)`

Minimum stop-to-stop duration rounded up to a clock tick.

- **Inputs**  Travel distance and carrier limits.
- **Outputs**  Whole-second stop-to-stop time.
- **Units**  mm and seconds.
- **Errors**  No named project error is declared here.

## rap.oversizeTravel

`positions = oversizeTravel(legs,endS,map)`

Sample dock coordinate and physical center at each second.

- **Inputs**  Travel legs, end time and aisle map.
- **Outputs**  Sampled dock position and physical center.
- **Units**  mm and seconds.
- **Errors**  No named project error is declared here.

## rap.packOrder

`plan = packOrder(order, sequence, weights)`

Produce section 6.5 records for one complete, prescribed loading order.

- **Inputs**  Complete order, prescribed permutation and score weights.
- **Outputs**  Placement and pallet records in loading order.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:BoxTooLarge, rap:InvalidOrder, rap:LoadingOrder.

## rap.packPallet

`[placed, rotationsDeg, indices, rest] = packPallet(boxes, sequence, weights)`

Load one empty pallet in input order, deferring individual misses.

- **Inputs**  Carton array, placement order and score weights.
- **Outputs**  Cuboids, rotations, accepted indices and deferred indices.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:ScoreWeights.

## rap.packSearch

`result = packSearch(order,rank,extra,method,steps)`

Compare a single permutation walk with its frozen fallback menu.

- **Inputs**  One risk-labelled order, rank, extra pallets (0 or 1), method and trial count.
- **Outputs**  Candidate, trace and selected full plan at trial 30 and at the end.
- **Units**  Millimetres, pallet counts, expected moves and cumulative wall seconds.
- **Errors**  rap:SearchInput, rap:SearchMenu or rap:SearchPlan.

## rap.pairedSummary

`r = pairedSummary(a,b,seed,confidence)`

Compare matched costs. Negative differences favor a.

- **Inputs**  Two aligned cost samples, deterministic seed and optional confidence of 0.95 or 0.975.
- **Outputs**  Paired comparison for the first sample minus the second.
- **Units**  input cost units.
- **Errors**  Local identifiers include rap:PairDegenerate, rap:PairInput, rap:PairSeed.

## rap.palletExample

`result = palletExample(boxes,index)`

A small synthetic sample and a complete frozen policy comparison.

- **Inputs**  Five-field synthetic carton rows and sample index.
- **Outputs**  Selected method, sampling observations and budget comparison.
- **Units**  mm, kg and expected moves.
- **Errors**  No named project error is declared here.

## rap.palletIssues

`issues = palletIssues(ledger,palletId)`

Project the current deck onto the single-pallet P1 contract.

- **Inputs**  Recovery ledger and one deck key.
- **Outputs**  Ordered issues found on the projected single deck.
- **Units**  mm, kg and degrees.
- **Errors**  Local identifiers include rap:UnknownBox, rap:UnknownPallet.

## rap.parseMemory

`info = parseMemory(meminfo, process, maximum, current, legacy)`

Parse Linux text snapshots without reading the filesystem.

- **Inputs**  Host, process and resource-limit text snapshots.
- **Outputs**  Parsed usage and retained raw observations.
- **Units**  bytes.
- **Errors**  No named project error is declared here.

## rap.pickPlan

`[column, over] = pickPlan(pallets, erc, limit)`

Select one plan per order. Ties are relative to the actual minimum.

- **Inputs**  Pallet and cost matrices plus one limit per order.
- **Outputs**  Selected column per order and any excess indicators.
- **Units**  counts and expected moves.
- **Errors**  Local identifiers include rap:RunTable.

## rap.pilotBoxes

`order = pilotBoxes(values,rank)`

Numeric aliases preserve order, dimensions, mass and product equality.

- **Inputs**  Numeric parcel rows and anonymous rank.
- **Outputs**  Order retaining product equality and physical fields.
- **Units**  mm and kg.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.pilotDecks

`decks = pilotDecks(order,plan)`

Rows are order index, corner xyz, oriented spans and rotation.

- **Inputs**  Planning order and packing result.
- **Outputs**  Per-deck indexed geometry in loading sequence.
- **Units**  mm and degrees.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.pilotOrder

`[order,rank] = pilotOrder(name)`

Restrict this release to the original fixed tuning group.

- **Inputs**  Authorized tuning job name.
- **Outputs**  Designated trial order and anonymous rank.
- **Units**  index, mm and kg.
- **Errors**  Local identifiers include rap:FinalLocked, rap:PilotInput.

## rap.pilotPlan

`[choice,decks] = pilotPlan(order)`

Freeze the v24 loose B1 to M1R selection, including B0 in both choices.

- **Inputs**  Planning order with risk estimates.
- **Outputs**  Winning policy index and placement rows by deck.
- **Units**  indices, mm and degrees.
- **Errors**  Local identifiers include rap:PilotPlan.

## rap.pilotRisk

`[boxes,pairs] = pilotRisk(boxes,pct,seed,order)`

Exchange labels in disjoint high/low pairs, keeping probability mass.

- **Inputs**  Cartons, error percent, seed and ordering.
- **Outputs**  Relabeled probabilities and affected pairs.
- **Units**  percent, indices and probability.
- **Errors**  Local identifiers include rap:FlowPilot.

## rap.pilotStratum

`group = pilotStratum(density)`

Order statistics 17 and 34 of mean tuning B0 fill.

- **Inputs**  Mean fill fraction.
- **Outputs**  One of the three frozen fill classes.
- **Units**  fraction and class index.
- **Errors**  No named project error is declared here.

## rap.planErc

`[total, perPallet] = planErc(order, plan)`

Check the entire plan before evaluating any individual pallet.

- **Inputs**  Validated order and full pallet plan.
- **Outputs**  Aggregate and per-deck expected displacements.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Local identifiers include rap:InvalidPlan.

## rap.planMove

`plan = planMove(station,qDeg,move,boxes)`

Try the prescribed routes between two supplied box poses.

- **Inputs**  Station, starting joints, requested transfer and obstacle rows.
- **Outputs**  Feasible approach and placement legs or rejection evidence.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:MoveInput.

## rap.planRoute

`[path,done] = planRoute(map,t,robot,paths,goals)`

Replace one suffix of absolute [column row] tracks, or return [].

- **Inputs**  Map, current time, robot index, committed paths and destinations.
- **Outputs**  Updated track and completion times, empty if infeasible.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.poolChoices

`result = poolChoices(count,cost,free)`

Select two portfolios from already computed frozen layouts at four capacities.

- **Inputs**  Two rows of 17 counts and costs, then a nonbinding pallet limit.
- **Outputs**  Both nine-column lists, legacy selections and eight new decision rows.
- **Units**  Pallet counts and expected moves per order.
- **Errors**  Local identifier rap:PoolInputs.

## rap.poseGap

`gap = poseGap(station,qDeg,loadMm,obstacles)`

Reduce the four v21 matrices with conservative broad-phase pruning.

- **Inputs**  Station, joint angles, load dimensions and obstacle matrix.
- **Outputs**  Minimum signed clearance.
- **Units**  mm and degrees.
- **Errors**  Local identifiers include rap:ArmInput, rap:MoveInput.

## rap.predictArrivals

`[arrival,drive] = predictArrivals(m,s,order)`

Project committed routes then assign earliest available cars.

- **Inputs**  Map, current supply snapshot and candidate sequence.
- **Outputs**  Projected arrival times and committed travel.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.priorityFill

`W = priorityFill(W)`

Take the highest-ranked eligible deck on each free lane.

- **Inputs**  Warehouse with eligible work.
- **Outputs**  Warehouse after assigning the highest ranks to free lanes.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.priorityForecast

`[estimate,latest] = priorityForecast(map,t,due,n,q)`

Estimate the remaining scan, placement, exchange and convey time.

- **Inputs**  Map, clock, due time, carton count and deck count.
- **Outputs**  Estimated completion and last viable cut-off.
- **Units**  counts and model seconds.
- **Errors**  No named project error is declared here.

## rap.priorityOrder

`W = priorityOrder(W)`

Stable sorting keeps split decks first within their order.

- **Inputs**  Warehouse with competing orders.
- **Outputs**  Warehouse with stable split-deck precedence.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.priorityScene

`row = priorityScene(log,ids,t)`

Only sample decisions already recorded at the frame time.

- **Inputs**  History, identifiers and display instant.
- **Outputs**  Priority annotations known at the requested time.
- **Units**  counts and model seconds.
- **Errors**  No named project error is declared here.

## rap.prioritySetup

`W = prioritySetup(W,inbound,options)`

Activate ranking only for a nontrivial service mix.

- **Inputs**  Warehouse, inbound schedule and priority options.
- **Outputs**  Validated service-class state.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.priorityStep

`W = priorityStep(W,release)`

Release all newly eligible work before evaluating waiting time.

- **Inputs**  Warehouse and release flag.
- **Outputs**  New admissions and waiting-time decisions.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.prioritySynthetic

`[d,W,in,opts] = prioritySynthetic(row)`

Reproduce the seeded flow from sizes and a scenario index.

- **Inputs**  Numeric synthetic trial definition.
- **Outputs**  Completed trial, warehouse, input orders and options.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include test:Priority, test:PriorityHistory.

## rap.probeS1

`record = probeS1(name, folder, solve, runTests)`

Return one independent S1 result.

- **Inputs**  Probe key, folder, solver and test callbacks.
- **Outputs**  Independent environment or test receipt.
- **Units**  status, counts and seconds.
- **Errors**  Inspect the recorded status. Local identifiers include rap:ImageProbe, rap:LibraryProbe, rap:MissingTests, rap:OldRelease, rap:StatisticsProbe, rap:UnknownProbe.

## rap.probeS10

`record = probeS10(name,folder,source,control)`

External schedules cannot influence the two operational runs.

- **Inputs**  Job key, folder, input supplier and independent control.
- **Outputs**  Paired execution evidence or failure receipt.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Inspect the recorded status. Local identifiers include rap:Gate4Reference, rap:WarehouseStalled.

## rap.probeS11

`record = probeS11(name,folder)`

Record the complete E1 pilot observation or preserve its failure.

- **Inputs**  Job key and checkpoint directory.
- **Outputs**  Expected-cost experiment receipt including negative results.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Inspect the recorded status. No named project error is declared here.

## rap.probeS12

`record = probeS12(name,folder)`

Record the complete E2 pilot observation or preserve its failure.

- **Inputs**  Job key and checkpoint directory.
- **Outputs**  Budget comparison with the original five portfolios, two added portfolios and measured group times.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Inspect the recorded status. No named project error is declared here.

## rap.probeS13

`record = probeS13(name,folder)`

Record the complete E4 pilot observation or preserve its failure.

- **Inputs**  Job key and checkpoint directory.
- **Outputs**  Repair comparison receipt including negative results.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Inspect the recorded status. No named project error is declared here.

## rap.probeS14

`record = probeS14(name,folder)`

Restrict each warehouse to five authorized anonymous ranks.

- **Inputs**  Job key and checkpoint directory.
- **Outputs**  Paired supply comparison receipt.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Inspect the recorded status. No named project error is declared here.

## rap.probeS15

`record = probeS15(name,folder)`

Restrict each warehouse to five authorized anonymous ranks.

- **Inputs**  Job key and checkpoint directory.
- **Outputs**  Trial receipt for the second floor experiment.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Inspect the recorded status. No named project error is declared here.

## rap.probeS16

`record = probeS16(name,folder)`

Restrict each warehouse to five authorized anonymous ranks.

- **Inputs**  Job key and checkpoint directory.
- **Outputs**  Trial receipt for the third floor experiment.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Inspect the recorded status. No named project error is declared here.

## rap.probeS17

`record = probeS17(name,folder)`

Run both execution hosts. Preserve sampled clearance evidence in each job.

- **Inputs**  Job key and checkpoint directory.
- **Outputs**  Execution host comparison including clearance checks.
- **Units**  ticks, seconds and mm.
- **Errors**  Inspect the recorded status. Local identifiers include rap:ExecutionCustody, rap:WarehouseSignal.

## rap.probeS18

`record = probeS18(name,~)`

Preserve even an adverse observation. A scheduler failure is distinct.

- **Inputs**  Scenario key and unused folder argument.
- **Outputs**  Validation, rejection or weak-spot observation.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Inspect the recorded status. No named project error is declared here.

## rap.probeS19

`record = probeS19(name,~)`

%PROBES19 Record both readouts from each walk in one tuning checkpoint.

- **Inputs**  Local tuning job name and unused checkpoint folder.
- **Outputs**  Pilot observations with all proposals and full selected plans.
- **Units**  Expected moves, seconds, millimetres and pallet counts.
- **Errors**  A failed input, plan or audit is recorded as a failed job.

## rap.probeS2

`record = probeS2(name, folder)`

Independently read each input. Export only identifiers and aggregates.

- **Inputs**  Input check key and checkpoint folder.
- **Outputs**  Read status, permitted identifiers and aggregate measures.
- **Units**  counts and seconds.
- **Errors**  Inspect the recorded status. Local identifiers include rap:ReadTimeout, rap:RecallRanks, rap:UnknownProbe.

## rap.probeS4

`record = probeS4(name, folder, source)`

Keep timing and input checks only. Never log plan outcomes.

- **Inputs**  Timing job, folder and order source.
- **Outputs**  Timing receipt excluding plan outcomes.
- **Units**  seconds.
- **Errors**  Inspect the recorded status. Local identifiers include rap:UnknownProbe.

## rap.probeS5

`record = probeS5(name, folder, source)`

Evaluate one order or tune exclusively from compatible checkpoints.

- **Inputs**  Tuning job, folder and order source.
- **Outputs**  Individual measurements or selected configuration records.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Inspect the recorded status. Local identifiers include rap:InvalidCheckpoint, rap:MissingCheckpoint, rap:UnknownProbe.

## rap.probeS6

`record = probeS6(name, folder, source, settings)`

Evaluate one order or compare exclusively from compatible checkpoints.

- **Inputs**  Comparison job, folder, source and locked settings.
- **Outputs**  Comparison receipt or aggregate evidence.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Inspect the recorded status. Local identifiers include rap:RunTable, rap:UnknownProbe.

## rap.probeS7

`record = probeS7(name,folder,source,extraObstacles)`

Keep each measured outcome, even if it fails a gate condition.

- **Inputs**  Recovery job, folder, order supplier and extra obstacles.
- **Outputs**  Retrieval evidence with all observed failures retained.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Inspect the recorded status. Local identifiers include rap:Control, rap:ControlGap, rap:PriorAudit, rap:RecallEnd, rap:RecallLimit, rap:UnknownProbe.

## rap.probeS8

`record = probeS8(name,folder)`

No real order is opened until all five controls match.

- **Inputs**  Model test key and checkpoint directory.
- **Outputs**  Controller comparison for a control or recorded transfer.
- **Units**  degrees for joint angles, seconds for time and mm for geometry.
- **Errors**  Inspect the recorded status. Local identifiers include rap:CellPlan, rap:CellPreflight, rap:CellWiring, rap:UnknownProbe.

## rap.probeS9

`record = probeS9(name,folder,source,reference)`

Evaluate an unchanged scenario, independent of its qualification.

- **Inputs**  Flow job, folder, source and independent reference.
- **Outputs**  Scenario receipt including negative outcomes.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Inspect the recorded status. Local identifiers include rap:UnknownProbe, rap:WarehouseStalled.

## rap.progressChecks

`out = progressChecks(w)`

Test the hypotheses independently of lane and route choice.

- **Inputs**  Completed warehouse.
- **Outputs**  Independent counts and progress hypothesis checks.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include test:Stall, test:StallFeed, test:StallInput, test:StallOutput.

## rap.progressReport

`v = progressReport(W)`

Replay transactions and actual tracks. No routing or dispatch.

- **Inputs**  Warehouse with recorded movements and events.
- **Outputs**  Reconstructed progress and waiting evidence.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.propertyPair

`facts = propertyPair(kind,value,A,B,reserved)`

Compare the completed synthetic island histories used in the [paired study](../warehouse_properties.md). This diagnostic does not schedule moves.

- **Inputs**  Property name, positive increment, original and transformed histories and the extra-slot observation.
- **Outputs**  Thirteen counts and clock values, including separate literal and predicted comparison flags.
- **Units**  Model seconds, box and operation counts, one-based indices and unitless indicators.
- **Errors**  rap:PropertyInput, rap:PropertySlot, rap:PropertyClock, rap:PropertyTime, rap:PropertyEvent, rap:PropertyJob, rap:PropertyTrack, rap:PropertyDeck, rap:PropertyRequest, rap:PropertyProblem, rap:PropertyLedger and rap:PropertyReport.
