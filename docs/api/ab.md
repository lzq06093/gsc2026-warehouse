# A to B

[All functions](index.md)

## rap.allRules

`result = allRules(count,cost,free)`

Choose M1RB2 and B1B2M1 from the same recorded candidate table.

- **Inputs**  Row vectors of 17 counts and costs plus a nonbinding integer pallet limit.
- **Outputs**  Two ordered column lists and eight selections across four requested limits.
- **Units**  Pallets and expected moves per order.
- **Errors**  Local identifiers include rap:AllInputs.

## rap.analysisPlan

`p = analysisPlan(mode)`

Validate the prespecified comparisons before opening any result file.

- **Inputs**  Pilot mode by default. Formal mode is reserved and cannot authorize a read.
- **Outputs**  Locked contrasts, resampling settings and the approved BCa selection in pilot mode.
- **Units**  indices, rates and unit-specific contrasts.
- **Errors**  rap:AnalysisMode or rap:AnalysisPlan rejects malformed or altered inputs. rap:UndecidedInterval catches an unset formal choice. rap:PrimaryInterval enforces the BCa decision. rap:FinalLocked blocks formal access even with valid settings.

## rap.applyChange

`[W,e] = applyChange(W,e,ix)`

Decide from the physical owner at the exact dispatch second.

- **Inputs**  Warehouse, edit event and script index.
- **Outputs**  Updated custody and the recorded edit outcome.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.applyEvent

`ledger = applyEvent(ledger, event)`

Commit a single request, completion or safety decision by value.

- **Inputs**  Opening ledger and one time-stamped event.
- **Outputs**  New ledger with the event committed once.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Local identifiers include rap:EventInput, rap:EventOrder, rap:IllegalTask, rap:UnknownBox, rap:UnknownPallet, rap:UnsupportedEvent.

## rap.applyWarehouse

`W = applyWarehouse(W,e)`

Apply one scheduled event and append one observation.

- **Inputs**  Current warehouse and the next scheduled event.
- **Outputs**  Updated physical locations, resource state and event log.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:LoadRefused, rap:WarehouseInput.

## rap.armClearance

`result = armClearance(arm,qDeg,cell)`

Signed geometric quantities only. No clearance policy.

- **Inputs**  Arm, six joint angles and local cell geometry.
- **Outputs**  Signed distances and overlaps for links, held objects and obstacles.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:ArmInput.

## rap.armForward

`frames = armForward(arm,qDeg)`

Standard DH transforms in millimeters, including the base page.

- **Inputs**  Nominal model and a six-angle row.
- **Outputs**  Seven 4 by 4 transformations, beginning with the base.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:ArmInput.

## rap.armInverse

`angles = armInverse(arm,positionMm,yawDeg)`

All principal solutions for a vertical, downward-facing flange.

- **Inputs**  Arm model, target flange point and yaw.
- **Outputs**  Principal joint rows, empty when no solution exists.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:ArmInput.

## rap.armModel

`arm = armModel(name)`

Nominal UR standard DH chains and the project capsule approximation.

- **Inputs**  UR20 or UR10e identifier.
- **Outputs**  Link table, planning limits, payload and approximate capsules.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:ArmInput.

## rap.armPosture

`q = armPosture(station,positionMm,yawDeg)`

Positive radial branch, elbow up, with the unwrapped wrist angle.

- **Inputs**  Station, desired flange position and yaw.
- **Outputs**  One joint configuration or an empty infeasible branch.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:MoveInput.

## rap.armShapes

`scene = armShapes(arm,qDeg,cell)`

Build the pallet-frame capsules, tool, load and obstacles.

- **Inputs**  Arm, joints and held-object specification.
- **Outputs**  World-frame capsules, oriented held solids and obstacle rows.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:ArmInput.

## rap.arrangeBack

`[agenda,fillOnly] = arrangeBack(station,c,blocked)`

Prefer complete rebuilds, then the longest unsplit fill. No motion or ledger mutation here.

- **Inputs**  Station, live recovery cell and blocked choices.
- **Outputs**  Restoration agenda and a flag for a partial fill.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Local identifiers include rap:CellInput.

## rap.assertFinalPermit

`assertFinalPermit(doc,count,experiment,head,todayJst)`

Validate an approval in memory, without accessing any orders.

- **Inputs**  Approval record, requested size, experiment, commit and JST date.
- **Outputs**  No value. Raises on any missing or mismatched condition.
- **Units**  count and calendar date.
- **Errors**  Local identifiers include rap:FinalLocked.

## rap.assignRecall

`[probability, isHighRisk] = assignRecall(n, meanRate, seed)`

Allocate synthetic recall probabilities in box sequence order.

- **Inputs**  Carton count, desired mean and integer seed.
- **Outputs**  Column of probabilities and corresponding high-risk flags.
- **Units**  probability from 0 to 1.
- **Errors**  Local identifiers include rap:RecallRate.

## rap.assignRobots

`rows = assignRobots(distance)`

Minimize total travel, then the row tuple in task order.

- **Inputs**  Finite cost matrix with robot rows and task columns.
- **Outputs**  One distinct robot row per task, in task order.
- **Units**  common distance scale, one-based indices.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.auditAllRules

`auditAllRules(count,cost,free,prior,extra)`

Independently reconstruct both thirteen-plan choices and their shared limit.

- **Inputs**  Seventeen counts and costs, nonbinding limit, prior nine-plan choices and new choices.
- **Outputs**  No return value. A valid record satisfies the minimum over the two original portfolios.
- **Units**  Pallets and expected moves per order.
- **Errors**  Local identifiers include rap:AllCandidates, rap:AllOrder, rap:AllChoice, rap:AllLimit, rap:AllTie and rap:AllMinimum. Earlier audit errors also propagate.

## rap.auditBattery

`issues = auditBattery(m,paths,jobs,log,tr)`

Recompute energy, alerts, job feasibility and access to charging.

- **Inputs**  Map, recorded paths, transport jobs, events and energy journal.
- **Outputs**  Diagnostics for inconsistent consumption, lockout or home access.
- **Units**  integer energy units and model seconds.
- **Errors**  Local identifiers include rap:BatteryAudit.

## rap.auditBudget

`auditBudget(b)`

Reconstruct choices, volume and the frontier from the 68 observations.

- **Inputs**  One complete budget experiment record.
- **Outputs**  No value. Rejects inconsistent costs, capacities or frontier.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Local identifiers include rap:PilotBudget.

## rap.auditCart

`proof = auditCart(map,in,log,edits,tr,labels,problems,receipts)`

Replay ownership, eligibility, admission, collection and transfers.

- **Inputs**  Warehouse map, input manifest, events, deck edits, cart trace, original label faults, problem ledger and optional public request receipts. The five-argument form assumes no faults on the labels.
- **Outputs**  Evidence of eligibility and transfer ownership plus a per-carton mask of intake problems. In outages the separate disruption audit owns the movement replay and this function returns the mask.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:FlowAudit.

## rap.auditCartTraffic

`auditCartTraffic(map,tr,robots,last)`

Reconstruct all four or six occupied cells at every interval.

- **Inputs**  Map, cart trace, robot paths and last clock.
- **Outputs**  No value. Rejects an invalid occupation or reservation.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:TrafficAudit.

## rap.auditChange

`[updates,result] = auditChange(row,rows,env)`

Derive outcomes from the input, deliveries and handler intervals.

- **Inputs**  Current edit, edit history and execution context.
- **Outputs**  Reconciled edit updates and expected disposition.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:FlowAudit.

## rap.auditDeckGeometry

`auditDeckGeometry(poses,boxes,ids,key)`

Rebuild physical contact from the bottom up, independently of pose choice.

- **Inputs**  Placement rows, cartons, identity order and order key.
- **Outputs**  No value. Rejects invalid deck geometry or support.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Local identifiers include rap:FlowAudit.

## rap.auditExecutionOrder

`checks = auditExecutionOrder(G)`

Verify required boundaries directly from the original tracks.

- **Inputs**  Graph of actions derived from recorded tracks.
- **Outputs**  Checks of boundaries, ordering and required dependencies.
- **Units**  sample indices and model seconds.
- **Errors**  Local identifiers include rap:ExecutionCycle, rap:ExecutionOrder.

## rap.auditFaults

`auditFaults(map,in,recalls,labels,log,jobs,changes,trace,admit)`

Independent physical ownership replay for disrupted warehouses.

- **Inputs**  Map, input and request scripts, events, jobs, edits and resource history.
- **Outputs**  No value. Rejects inconsistent physical ownership or assistance.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:FlowAudit.

## rap.auditFaultTime

`auditFaultTime(map,log,tr,admit)`

Reconstruct unavailable intervals directly from the script.

- **Inputs**  Warehouse map, events, fault trace and admissions.
- **Outputs**  No value. Rejects time spent outside allowed service windows.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:FlowAudit.

## rap.auditFree

`summary = auditFree(s,boxes,ids,p)`

Replay exposed unloads, candidate order and the support dependencies of fixed refill targets.

- **Inputs**  Station, cartons in load order, requested indices and the recorded free rebuild.
- **Outputs**  Reconstructed counts and clock after custody and attempt checks.
- **Units**  mm, degrees, seconds and moves.
- **Errors**  rap:FreeCovered, rap:FreeSupport, rap:FreeTrials, rap:FreeLayout, rap:FreeStop, rap:FreeCount.

## rap.auditIslands

`issues = auditIslands(map,inbound,recalls,labels,W)`

Replay physical ownership, independent of the island scheduler.

- **Inputs**  Island map, orders, recalls, label faults and completed warehouse.
- **Outputs**  Issue strings from independent ownership and operation checks.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:FlowAudit.

## rap.auditIslandScene

`issues = auditIslandScene(W,s,marked)`

Replay input records without calling the projection or dispatch.

- **Inputs**  Finished warehouse, scene snapshots and marked observations.
- **Outputs**  Differences in displayed occupancy, services and recall markers.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Inspect the returned issues. No named project error is declared here.

## rap.auditJitter

`auditJitter(m,opts,ids,events,jobs,paths,service,reroutes)`

Check actual dated receipts without invoking routing or dispatch.

- **Inputs**  Map, settings, identities, actual events, jobs, paths, service receipts and reroutes.
- **Outputs**  No value. Rejects capacity, service, custody and timing violations.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.auditOversize

`issues = auditOversize(items,map,observed,transfers)`

Verify the separate aisle using manifests and recorded history.

- **Inputs**  Item script, corridor map, observed run and ordinary transfer identities.
- **Outputs**  Issue strings for aisle motion and shipment accounting.
- **Units**  mm, kg and model seconds.
- **Errors**  Local identifiers include rap:OversizeAudit.

## rap.auditPoolBudget

`auditPoolBudget(b,rank,n,includeAll)`

Check the original and optionally extended choice and timing records.

- **Inputs**  Combined order receipt, order rank, carton count and optional flag for the two thirteen-plan choices. The default is false.
- **Outputs**  No value on successful audit.
- **Units**  Pallets, expected moves and seconds.
- **Errors**  Local identifiers include rap:PoolEvidence and rap:PoolTiming.

## rap.auditPools

`auditPools(count,cost,free,out)`

Independently recover the admissible plans, choice order and minimum at each limit.

- **Inputs**  Seventeen pallet counts and costs, the unbounded sentinel and recorded choices.
- **Outputs**  No value on successful replay.
- **Units**  Pallets and expected moves per order.
- **Errors**  Local identifiers include rap:PoolInputs, rap:PoolCandidates, rap:PoolBasis, rap:PoolLimit, rap:PoolTie, rap:PoolChoice and rap:PoolProperty.

## rap.auditRack

`report = auditRack(heights)`

Exhaust the specified station heights, branches and transfer pairs.

- **Inputs**  Distinct test heights from 100 to 430.
- **Outputs**  Path counts, limiting gaps, slowest transfers and failure names.
- **Units**  mm, seconds and acceleration.
- **Errors**  Local identifiers include rap:RackInput.

## rap.auditRecall

`[a,issues] = auditRecall(s,ledger,steps,finalLedger,extraObstacles)`

Replay finished motions from the opening inventory without planning.

- **Inputs**  Station, initial ledger, ordered moves, final ledger and optional obstacles.
- **Outputs**  Pose and clearance totals, plus per-step issue records.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:AuditInput.

## rap.auditRecallFlow

`issues = auditRecallFlow(map,inbound,recalls,W)`

Reconstruct ownership and shipment from independent evidence.

- **Inputs**  Map, inbound manifest, requests and completed warehouse.
- **Outputs**  Replay discrepancies for pre-load withdrawal.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Inspect the returned issues. Local identifiers include rap:FlowAudit.

## rap.auditRepair

`summary = auditRepair(s,boxes,requests,A,segments,role,failed)`

Reconcile the motion record without scheduling or planning moves.

- **Inputs**  Station, boxes, requests, action rows, segments, policy and fallback reason.
- **Outputs**  Reconciled repair duration, motion counts and terminal status.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Local identifiers include rap:RepairTiming, rap:RepairTrace.

## rap.auditSupply

`issues = auditSupply(m,in,events,decks,tracks,journal,log,inputs)`

Replay recorded offers without calling the online planner.

- **Inputs**  Map, orders and physical evidence with proposal inputs and choices.
- **Outputs**  Order, timing and fixed-position violations.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:SupplyAudit.

## rap.auditTopDown

`auditTopDown(deck,wanted,reply,moves,map)`

Replay the move evidence, solving contact forces after each step.

- **Inputs**  Deck, wanted cartons, handling reply, motion evidence and map.
- **Outputs**  No value. Rejects unstable or inconsistent heavy moves.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Local identifiers include rap:FlowAudit.

## rap.auditTraffic

`issues = auditTraffic(map,W)`

Inspect final tracks independently of event dispatch and routing.

- **Inputs**  Map and warehouse with final robot paths.
- **Outputs**  Collision, reservation and direction diagnostics.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:TrafficAudit.

## rap.auditTwoArms

`issues = auditTwoArms(map,inbound,recalls,labels,W)`

Reconstruct ownership and shipment from independent evidence.

- **Inputs**  Row map, orders, requests, label script and completed warehouse.
- **Outputs**  Scan, station, custody and truck replay issues.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Inspect the returned issues. Local identifiers include rap:FlowAudit.

## rap.auditWarehouse

`issues = auditWarehouse(map,inbound,W,traffic)`

Independent replay. Only the planned decks and event log are evidence.

- **Inputs**  Row map, inbound orders, warehouse and optional traffic flag.
- **Outputs**  Mismatches between the planned decks and event history.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Inspect the returned issues. Local identifiers include rap:WarehouseAudit.

## rap.auditWarehouseRun

`[summary,close,grants,pose] = auditWarehouseRun(G,z,H)`

Check permissions, actual sampled service, custody and final dispatch.

- **Inputs**  Schedule graph, compiled execution input and sampled history.
- **Outputs**  Execution summary, close passes, grants and sampled vehicle poses.
- **Units**  ticks, metres for poses, mm for gaps, seconds and radians.
- **Errors**  Local identifiers include rap:ExecutionCollision, rap:ExecutionCustody, rap:ExecutionDuration, rap:ExecutionMotion, rap:ExecutionOrder.

## rap.batteryCancel

`W = batteryCancel(W,j)`

Preserve the lifetime of a revoked, unfinished assignment.

- **Inputs**  Active warehouse and robot index.
- **Outputs**  Warehouse retaining cancellation timing for the old task.
- **Units**  integer energy units and model seconds.
- **Errors**  No named project error is declared here.

## rap.batteryProfile

`[level,home,retire,failed] = batteryProfile(m,paths)`

Independent per-second reconstruction from immutable inputs.

- **Inputs**  Battery-enabled map and one position sequence per carrier.
- **Outputs**  Remaining energy, home status, retirement and failure traces.
- **Units**  integer energy units and model seconds.
- **Errors**  No named project error is declared here.

## rap.batteryQueue

`W = batteryQueue(W)`

Release completed sessions and fill slots after the event batch.

- **Inputs**  Warehouse following a simultaneous event batch.
- **Outputs**  Updated charge queue and released charging slots.
- **Units**  integer energy units and model seconds.
- **Errors**  No named project error is declared here.

## rap.batteryReport

`a = batteryReport(W)`

Separate all recharge episodes from mandatory lockouts.

- **Inputs**  Warehouse with battery history.
- **Outputs**  Per-robot levels, sessions and hold records.
- **Units**  integer energy units and model seconds.
- **Errors**  No named project error is declared here.

## rap.batteryReserve

`[W,retry] = batteryReserve(W,tasks,robots)`

Reject infeasible assignments before committing any route.

- **Inputs**  Warehouse, planned tasks and proposed vehicle indices.
- **Outputs**  Updated commitments and a retry indicator.
- **Units**  integer energy units and model seconds.
- **Errors**  No named project error is declared here.

## rap.batteryTick

`W = batteryTick(W)`

Advance to the earliest real event or charging threshold.

- **Inputs**  Warehouse immediately before advancing its clock.
- **Outputs**  Updated energy and any intervening charge events.
- **Units**  integer energy units and model seconds.
- **Errors**  Local identifiers include rap:BatteryEmpty, rap:WarehouseStalled.

## rap.beginTake

`W = beginTake(W,p,ids,early,station)`

Book the reply once. Only physical return events include exchanges.

- **Inputs**  Warehouse, pallet index, request identities, early flag and station.
- **Outputs**  Warehouse with a committed arm response and physical return work.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:HeavyInput.

## rap.bigArm

`a = bigArm()`

Published catalog limits and explicit static-screen assumptions.

- **Inputs**  No arguments.
- **Outputs**  Heavy arm limits and the assumed static screening parameters.
- **Units**  kg, mm, N m and degrees per second.
- **Errors**  No named project error is declared here.

## rap.bigArmLoad

`load = bigArmLoad(box)`

Check overhead payload and bottom support torque separately.

- **Inputs**  One carton including its mass and dimensions.
- **Outputs**  Load margins for overhead and supporting grips.
- **Units**  kg, mm and N m.
- **Errors**  Local identifiers include rap:HeavyInput.

## rap.blockers

`D = blockers(placed)`

D(i,j) means that lifting i requires moving j first.

- **Inputs**  Rows of lower corners followed by oriented extents.
- **Outputs**  Logical transitive lift-dependency matrix in input order.
- **Units**  mm and logical flags.
- **Errors**  Local identifiers include rap:PlacementInput.

## rap.bookArm

`W = bookArm(W,j,kind,delay,p,i,swapDeck)`

Reserve a station through completion, including any exchange delay.

- **Inputs**  Warehouse, station, action type, duration, pallet and carton indices, swap choice.
- **Outputs**  Warehouse with the station reserved until its next completion.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.bootstrapMean

`[low, high, trace] = bootstrapMean(d)`

Paired resampling. Each column uses the same sampled orders.

- **Inputs**  Paired difference matrix with an order per row.
- **Outputs**  Two interval endpoints and a resampling trace.
- **Units**  same units as the supplied paired differences.
- **Errors**  Local identifiers include rap:DifferenceTable.

## rap.boxOrder

`sequence = boxOrder(order, theta)`

Stable postponement of the first high-risk boxes in footprint order.

- **Inputs**  Validated order and high-risk share to postpone.
- **Outputs**  Ordered permutation of the original carton indices.
- **Units**  fraction and one-based indices.
- **Errors**  Local identifiers include rap:InvalidOrder, rap:PostponeShare.

## rap.budgetExperiment

`out = budgetExperiment(order,rank,includePools,includeAll)`

Evaluate every frozen candidate and full capacity frontier.

- **Inputs**  One trial order, rank and optional logical flags. Both default to false. The fourth argument requires the third when enabled.
- **Outputs**  Cost, volume, budget and frontier records. The third flag adds the two nine-plan choices and two independent clocks. The fourth adds the two thirteen-plan choices and a third clock.
- **Units**  Cartons, pallets, expected moves and seconds.
- **Errors**  Local identifiers include rap:PilotPlan and rap:PoolOption.

## rap.buildCell

`file = buildCell(folder)`

Create a self-contained example, with all executable logic in source.

- **Inputs**  Target directory with no conflicting workcell model.
- **Outputs**  Path to the newly generated pallet_cell.slx.
- **Units**  model in seconds, degrees and mm.
- **Errors**  Local identifiers include rap:CellExists.

## rap.buildWarehouseModel

`file = buildWarehouseModel(folder)`

Assemble a visible sampled-data warehouse without a saved trace.

- **Inputs**  Target directory for the warehouse model.
- **Outputs**  Path of a fresh discrete warehouse model.
- **Units**  model in ticks, seconds, mm and radians.
- **Errors**  Local identifiers include rap:WarehouseModel.
