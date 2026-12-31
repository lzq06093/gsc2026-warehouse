# C to D

[All functions](index.md)

## rap.candidates

`list = candidates(placed, sizeMm, rotationsDeg, loadKg, weightKg)`

Enumerate top-down, area-feasible placements. No stability test here.

- **Inputs**  Occupied prisms, new dimensions, rotations and two mass terms.
- **Outputs**  Candidate corners, oriented sizes and rotations before the support test.
- **Units**  mm, degrees and kg.
- **Errors**  Local identifiers include rap:PlacementInput.

## rap.capacityDesign

`spec = capacityDesign(group,index)`

Select one setting without reading any order data.

- **Inputs**  String scalar synthetic or tuning, then a one-based trial number.
- **Outputs**  Pilot label, group, index, flow control vector and rack duration.
- **Units**  Counts and seconds.
- **Errors**  rap:Capacity rejects unknown panels and out-of-range indices.

## rap.capacityTrial

`row = capacityTrial(group,index)`

Simulate one isolated fixed-supply setting. Tuning requires the authenticated pilot input.

- **Inputs**  Same arguments as capacityDesign.
- **Outputs**  Control, digest, status, trace and metrics where available. See [the pilot](../capacity_pilot.md).
- **Units**  Durations and warehouse times in seconds, counts and plan positions in mm.
- **Errors**  rap:Capacity for inconsistent completion. rap:WarehouseStalled is captured as stalled. rap:PilotInput can propagate when no authenticated export exists.

## rap.cartBook

`W = cartBook(W)`

Book an outbound or empty return trip. Retry on the next second.

- **Inputs**  Current express-cart warehouse.
- **Outputs**  A route reservation or a scheduled retry.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.cartComplete

`[W,e] = cartComplete(W,e)`

Finish a vehicle operation before this timestamp's new decisions.

- **Inputs**  Warehouse and a due cart event.
- **Outputs**  Updated warehouse and the final event fields.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.cartReport

`info = cartReport(W)`

Keep evidence sparse by recording only the start of each step.

- **Inputs**  Completed express-cart simulation.
- **Outputs**  Order claims, cycles, timed steps, retries and scan totals.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.cartReserve

`[free,tail] = cartReserve(a,free,t,tail)`

Subtract swept cells and the terminal footprint from a robot plan.

- **Inputs**  Cart configuration, robot availability mask, time and terminal availability.
- **Outputs**  Free cells and terminal mask after removing the cart footprint.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.cartReset

`W = cartReset(W,forced)`

Retain a move in progress and drop unstarted suffixes on disruption.

- **Inputs**  Cart state and a forced-interruption flag.
- **Outputs**  Remaining safe movement prefix and invalidated suffix.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.cartRoute

`path = cartRoute(map,paths,now,goal)`

Minimize arrival time, then moves, then trace from the destination.

- **Inputs**  Map with carrier geometry, fleet paths, current time and goal.
- **Outputs**  An ordered sequence of legal carrier moves.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.cartScene

`s = cartScene(a,tr,t)`

Interpolate a single two-second step for the overhead view.

- **Inputs**  Carrier layout, recorded moves and display time.
- **Outputs**  Cart identity, interpolated anchor and moving flag.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.cartStep

`W = cartStep(W)`

Assign one order, collect one fitting box or send a complete/full deck.

- **Inputs**  Warehouse at a decision point.
- **Outputs**  Changed reservation, collection or departure state.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.cartSynthetic

`[d,W,in,opts] = cartSynthetic(row)`

Construct only from parcel geometry and the external schedule.

- **Inputs**  One synthetic cart scenario.
- **Outputs**  Observed history, final warehouse, decoded input and options.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include test:Cart.

## rap.cellBoxes

`v = cellBoxes(s,c)`

Validate a step boundary. All indices refer to the ledger box array.

- **Inputs**  Station definition and live cell.
- **Outputs**  Indexed deck, buffer, request and geometry views.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Local identifiers include rap:CellInput.

## rap.cellControl

`[updated,target,valve,signal,halt] = cellControl(data,state,q,v,sensor,stop)`

One synchronous transition. No persistent or implicit state.

- **Inputs**  Motion table, controller state, joint readings, vacuum and stop signals.
- **Outputs**  Next state, target pair, valve, log sample and halt flag.
- **Units**  degrees for joint angles, seconds for time and mm for geometry.
- **Errors**  No named project error is declared here.

## rap.cellLoop

`log = cellLoop(T,options)`

Standalone discrete plant, including the first terminal observation.

- **Inputs**  Motion table and optional stop or grip fault.
- **Outputs**  Synchronous sample log through the terminal observation.
- **Units**  degrees for joint angles, seconds for time and mm for geometry.
- **Errors**  Local identifiers include rap:CellTimeout.

## rap.cellReference

`q = cellReference(row,t)`

Evaluate one padded-table row without a variable-size IK output.

- **Inputs**  A single motion row and elapsed segment time.
- **Outputs**  Six joint setpoints.
- **Units**  degrees for joint angles, seconds for time and mm for geometry.
- **Errors**  No named project error is declared here.

## rap.cellReport

`r = cellReport(T,log,expected)`

Measure position errors on sampled states before the terminal tick.

- **Inputs**  Motion table, sampled signal channels and optional expected record.
- **Outputs**  Phase counts, tracking errors, duration, grips and terminal angles.
- **Units**  degrees for joint angles, seconds for time and mm for geometry.
- **Errors**  Local identifiers include rap:CellCount, rap:CellEnd, rap:CellEnds, rap:CellGap, rap:CellTable, rap:CellTime, rap:CellTimeout, rap:CellTrace.

## rap.cellTable

`T = cellTable(station,steps)`

Convert checked waypoints into rest-to-rest segments.

- **Inputs**  Station and checked steps or a synthetic case name.
- **Outputs**  Nonzero motion segments, source step numbers, leg names and exchange count.
- **Units**  degrees for joint angles, seconds for time and mm for geometry.
- **Errors**  Local identifiers include rap:CellCapacity, rap:CellCase, rap:EmptyMotion.

## rap.cellTiming

`p = cellTiming()`

Project design decisions in degrees, millimeters and seconds.

- **Inputs**  No arguments.
- **Outputs**  Controller gains, timing, joint limits and line-motion limits.
- **Units**  degrees for joint angles, seconds for time and mm for geometry.
- **Errors**  No named project error is declared here.

## rap.cellVacuum

`sensor = cellVacuum(valve,previous,failRow)`

Delay the new command by consecutive grip or release samples.

- **Inputs**  Valve command, preceding sensor state and fault row.
- **Outputs**  Updated state after applying grip or release delay.
- **Units**  sample counts and logical signals.
- **Errors**  No named project error is declared here.

## rap.changeReport

`out = changeReport(W)`

Separate inventory, physical dropped returns and actual requests.

- **Inputs**  Warehouse with an edit history.
- **Outputs**  Disposition records and separate retention and removal counts.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.changeSynthetic

`[d,W,in,opts] = changeSynthetic(row)`

Read a fixed edit script and compare all physical histories.

- **Inputs**  Synthetic schedule with edit, disruption and optional energy fields.
- **Outputs**  Verified evidence, warehouse, decoded manifest and settings.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include test:Battery, test:Changes, test:FaultReport, test:Supply.

## rap.checkPlan

`issues = checkPlan(order, plan)`

Audit section 6.5 records independently of placement generation.

- **Inputs**  One order and proposed placements and pallets.
- **Outputs**  Ordered diagnostic list, empty when the plan meets the contract.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Inspect the returned issues. No named project error is declared here.

## rap.checkpointRows

`rows = checkpointRows(folder, stage, jobs)`

Load only passed results for this stage, release of MATLAB and platform.

- **Inputs**  Checkpoint folder, stage metadata and ordered job names.
- **Outputs**  Validated passed records in the requested order.
- **Units**  job identifiers and seconds.
- **Errors**  Local identifiers include rap:InvalidCheckpoint, rap:MissingCheckpoint.

## rap.checkSceneSamples

`n = checkSceneSamples(W,name,lines)`

Compare the full canonical projection, including singleton rows.

- **Inputs**  Finished warehouse, case identifier and serialized sample lines.
- **Outputs**  Number of matching frames after comparison.
- **Units**  count and model seconds.
- **Errors**  Local identifiers include test:Scene.

## rap.chooseSlot

`slot = chooseSlot(W,boxIndex)`

Prefer a sibling's block, then protect space for earlier orders.

- **Inputs**  Warehouse and one carton index.
- **Outputs**  Selected storage slot index.
- **Units**  one-based indices and mm.
- **Errors**  No named project error is declared here.

## rap.ciPartition

`[indices,terminal] = ciPartition(count,parts,part,hasVerdict)`

Allocate checkpoints without distributing a dependent verdict.

- **Inputs**  Workload size, worker count, worker index and dependent-verdict flag.
- **Outputs**  Ordered checkpoint indices and any deferred final index.
- **Units**  positive counts and one-based indices.
- **Errors**  Local identifiers include rap:CiPartition.

## rap.ciRoster

`jobs = ciRoster(expected,names,counts,parts,hasVerdict)`

Verify every input block before reordering or using a checkpoint.

- **Inputs**  Full ordered names, worker name lists, counts, worker count and terminal flag.
- **Outputs**  Reassembled job names after checking order and membership.
- **Units**  identifiers and counts.
- **Errors**  Local identifiers include rap:CiRoster.

## rap.ciSelection

`chosen = ciSelection(req)`

Verify the external roster and derive the local worker independently.

- **Inputs**  Verification request with expected names, worker position and preload count.
- **Outputs**  Ordered jobs for the worker or join.
- **Units**  one-based workers, zero denotes a join.
- **Errors**  Local identifiers include rap:CiSelection.

## rap.ciSmoke

`[summary,archive] = ciSmoke(root,probe,elapsed)`

Run the original seven S1 probes under the hosted limits. Reject reuse and incomplete output.

- **Inputs**  Fresh root. Optional test probes and clock callbacks must be supplied together.
- **Outputs**  Stage summary and result ZIP name on success.
- **Units**  Elapsed seconds including a separate post-export check.
- **Errors**  rap:CiSmokeBudget covers a late probe or export. rap:CiSmokeIncomplete covers missing, reused or failed checks.

## rap.ciSmokeStage

`[stage,within] = ciSmokeStage()`

Select the hosted S1 schedule explicitly. The ordinary launcher still uses stageS1.

- **Inputs**  None.
- **Outputs**  Stage descriptor and predicate for the pre-export time, final clock and number outstanding.
- **Units**  Seconds and probe counts.
- **Errors**  rap:CiSmokeRoster rejects a change in the seven probes or their order.

## rap.claimAnalysisOutput

`claimAnalysisOutput(folder)`

Only the process creating the final directory may open its files.

- **Inputs**  Path of a new directory.
- **Outputs**  No value. Creates a single-writer folder or rejects the claim.
- **Units**  filesystem path.
- **Errors**  Local identifiers include rap:AnalysisOutput.

## rap.codeVersion

`[value,versions,framework] = codeVersion()`

Release and computation labels only. Keep all logic in hashed files.

- **Inputs**  No arguments.
- **Outputs**  Current release, per-stage labels and framework label.
- **Units**  version strings.
- **Errors**  No named project error is declared here.

## rap.collectRuns

`runs = collectRuns(rows)`

Assemble one checked row per order without sorting the inputs.

- **Inputs**  Checked observations in order.
- **Outputs**  Aligned data for tuning or paired comparisons.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Local identifiers include rap:RunTable.

## rap.comparePlans

`result = comparePlans(runs, tuned)`

Compare paired costs using the simple plan's actual pallet count.

- **Inputs**  Complete run matrix and tuned settings.
- **Outputs**  Paired cost differences, pallet checks and summaries.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Local identifiers include rap:RunTable.

## rap.compareSmall

`[row, exact] = compareSmall(order, maxSeconds)`

Compare one-pallet plans to the grid lower bound.

- **Inputs**  Small order and optional solver time limit.
- **Outputs**  Comparison row and exact-solver diagnostics.
- **Units**  expected moves and seconds.
- **Errors**  Local identifiers include rap:ExactBound.

## rap.compareWarehouseTrace

`err = compareWarehouseTrace(A,B,p)`

Compare every discrete state and every coordinate on the same grid.

- **Inputs**  Two sampled histories and model timing parameters.
- **Outputs**  Maximum differences after the discrete checks.
- **Units**  mm, radians and sample indices.
- **Errors**  Local identifiers include rap:WarehouseDiscrete, rap:WarehousePosition, rap:WarehouseSignal.

## rap.config

`c = config()`

Shared record definitions.

- **Inputs**  No arguments.
- **Outputs**  Shared states, names, limits and field definitions.
- **Units**  mm, kg and degrees.
- **Errors**  No named project error is declared here.

## rap.decideArms

`[W,repeat] = decideArms(W)`

One ordered pass. Refill vacant lanes before another pass.

- **Inputs**  Warehouse after the current batch.
- **Outputs**  Updated arm commitments and whether to repeat the pass.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.decideWarehouse

`W = decideWarehouse(W)`

Assign lanes, the packing arm and finally all free robots.

- **Inputs**  Warehouse after applying all events at one clock.
- **Outputs**  Updated resource commitments, jobs and pending events.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:TruckCapacity, rap:WarehouseInput.

## rap.defaultStage

`stage = defaultStage()`

Default for direct calls to individual framework components.

- **Inputs**  No arguments.
- **Outputs**  The framework's default stage descriptor.
- **Units**  names and seconds.
- **Errors**  No named project error is declared here.

## rap.demoAisle

`frames = demoAisle(side,seconds)`

Reconstruct custody for the walkthrough from finished transfers.

- **Inputs**  Checked oversize history and increasing integer times.
- **Outputs**  Occupancy, current carrier load, center and open requests.
- **Units**  mm and model seconds.
- **Errors**  Local identifiers include demo:Custody.

## rap.demoAudit

`facts = demoAudit(d,input)`

Reconcile a completed synthetic floor trace with its external script.

- **Inputs**  Observed floor history and synthetic case.
- **Outputs**  Recall end, last seal, departure and final carton counts.
- **Units**  counts and model seconds.
- **Errors**  Local identifiers include demo:Audit.

## rap.demoClock

`[seconds,chapter] = demoClock(scene,frame)`

Map a zero-based 30 fps frame to the synthetic B20 event clock.

- **Inputs**  Shot name and zero-based frame vector.
- **Outputs**  Model times and one-based chapter numbers.
- **Units**  30 fps and model seconds.
- **Errors**  Local identifiers include demo:Clock.

## rap.demoFolder

`[folder,cases] = demoFolder(key)`

Reserve an exclusive output folder for a synthetic demonstration.

- **Inputs**  One of the four demonstration names.
- **Outputs**  An exclusive path and the walkthrough fixture.
- **Units**  JST timestamps.
- **Errors**  Local identifiers include demo:Fixture, demo:Name.

## rap.demoTravel

`y = demoTravel(legs,home,t)`

Continuous carrier center between the recorded side-aisle samples.

- **Inputs**  Motion rows, starting center and sample times.
- **Outputs**  Continuous longitudinal position through motion and braking.
- **Units**  mm and model seconds.
- **Errors**  Local identifiers include demo:Track.

## rap.demoWarehouse

`[w,data] = demoWarehouse()`

Recompute synthetic B20 with every exception group active.

- **Inputs**  No arguments.
- **Outputs**  The synthetic B20 warehouse and its matched evidence.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include demo:Replay.

## rap.dispatchStage

`[summary,archive] = dispatchStage(root, requested, c)`

Stop at the first unfinished stage unless explicitly selected.

- **Inputs**  Release root, requested stage and optional registry.
- **Outputs**  Execution summary and archive name for one stage.
- **Units**  seconds and JST timestamps.
- **Errors**  Local identifiers include rap:UnknownStage.

## rap.drawBattery

`h = drawBattery(h,m,b,xy)`

One numeric readout per robot. Plus marks charging at home.

- **Inputs**  Current plot handles, map, energy state and projected positions.
- **Outputs**  Updated charge and lockout indicators.
- **Units**  energy units, percent and pixels.
- **Errors**  No named project error is declared here.

## rap.drawCart

`h = drawCart(h,s)`

Show the two-by-two carrier, a separate pallet and the live count.

- **Inputs**  Plot handles and a scene with a cart state.
- **Outputs**  Updated vehicle footprint, pallet and load label.
- **Units**  cells and pixels.
- **Errors**  No named project error is declared here.

## rap.drawCell

`drawCell(file,arm,qDeg,cell,limitsMm)`

Render the same capsule and prism geometry used by the distance queries.

- **Inputs**  New PNG path, arm model, joint angles, cell and optional limits.
- **Outputs**  No value. Writes a geometric workcell view.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:ArmInput, rap:FileExists.

## rap.drawFaults

`h = drawFaults(h,s,xy)`

Overlay blocked cells, equipment crosses and help count.

- **Inputs**  Plot handles, current scene and projected robot positions.
- **Outputs**  Updated closures, fault marks and assistance totals.
- **Units**  pixels and counts.
- **Errors**  No named project error is declared here.

## rap.drawFigure

`description = drawFigure(p,k,D)`

Twelve charts with independent coordinates and publication-sized text.

- **Inputs**  FigurePage object, panel index and figure data.
- **Outputs**  Panel description after drawing into the supplied page.
- **Units**  page points and axis-specific units.
- **Errors**  rap:FinalLocked rejects non-pilot figures. rap:PrimaryInterval rejects inconsistent BCa labels.

## rap.drawIslands

`h = drawIslands(map,orderIds,s,h)`

Update the same vector artists for every observed second.

- **Inputs**  Island map, order identifiers, snapshot and optional existing handles.
- **Outputs**  Updated floor and inventory panel handles.
- **Units**  cells, pixels and model seconds.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.drawOrbit

`h = drawOrbit(p,f,h)`

Create or update the 3D warehouse view and measured projection envelope.

- **Inputs**  Orbit plan, frame and optional previous graphics handles.
- **Outputs**  Handles for the invisible figure and a six-value camera check.
- **Units**  Millimetres, degrees and pixels.
- **Errors**  film:OrbitMesh for a degenerate mesh.

## rap.drawOversize

`h = drawOversize(h,s)`

Add an independent panel without moving any ordinary floor artist.

- **Inputs**  Plot handles and one side-aisle snapshot.
- **Outputs**  Updated dedicated-lane panel handles.
- **Units**  mm and pixels.
- **Errors**  No named project error is declared here.

## rap.drawPriority

`h = drawPriority(h,s,stock,queues,staged)`

Mark service classes with distinct symbols on the live floor.

- **Inputs**  Plot handles, current priority state and three displayed inventory lists.
- **Outputs**  Updated service-class symbols.
- **Units**  unitless class ranks and pixels.
- **Errors**  No named project error is declared here.

## rap.drawRack

`h = drawRack(clip,f,viewIndex,h)`

Animate real capsule endpoints and the flange-mounted tool in a cutaway.

- **Inputs**  Transfer clip, kinematic sample, camera index and optional prior handles.
- **Outputs**  Updated cutaway with moving joints and load.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  No named project error is declared here.

## rap.drawWalkthrough

`drawWalkthrough(file,initial,last,erc)`

Render the admission and final placement in one pallet frame.

- **Inputs**  Output path, starting prisms, restored pose and planned cost.
- **Outputs**  No value. Writes the paired three-dimensional illustration.
- **Units**  mm and expected moves.
- **Errors**  Local identifiers include demo:Diagram.

## rap.drawWarehouse

`h = drawWarehouse(map,orderIds,scene,h)`

Build an invisible overview once and update its artists in place.

- **Inputs**  Layout, order identifiers, scene and optional prior handles.
- **Outputs**  Figure and reusable graphics objects for either layout.
- **Units**  cells, pixels and model seconds.
- **Errors**  No named project error is declared here.
