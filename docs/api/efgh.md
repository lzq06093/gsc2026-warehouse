# E to H

[All functions](index.md)

## rap.enumerateErc

`total = enumerateErc(D,p)`

Enumerate the actual set of displaced non-recalled cartons.

- **Inputs**  Blocking relation and per-carton probabilities.
- **Outputs**  Expected number displaced across all recall subsets.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.erc

`[total, each] = erc(D, p)`

Expected unit moves on one pallet under synthetic recall probabilities.

- **Inputs**  Blocking relation and per-carton probabilities.
- **Outputs**  Total expected moves and the contribution from each carton.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Local identifiers include rap:RiskInput.

## rap.ercControl

`row = ercControl(k)`

Deterministic small stacks with slight offsets and up to four columns.

- **Inputs**  Small case number.
- **Outputs**  Reproducible geometry and risk control case.
- **Units**  mm and probabilities.
- **Errors**  Local identifiers include rap:PilotErc.

## rap.ercExperiment

`result = ercExperiment(order,rank)`

Use the same physical decks and uniform draws for all four rates.

- **Inputs**  Order and anonymous rank.
- **Outputs**  Matched deck results across rates and couplings.
- **Units**  probabilities and expected moves.
- **Errors**  No named project error is declared here.

## rap.ercSample

`observations = ercSample(order,rank,deck,number,n)`

Carton draws are columns. Group coupling uses the first column in each class.

- **Inputs**  Order, rank, placement rows, deck index and sample size.
- **Outputs**  Analytic and sampled displacement measurements.
- **Units**  rates, counts and expected moves.
- **Errors**  Local identifiers include rap:PilotErc.

## rap.exchangeFullFeeds

`W = exchangeFullFeeds(W)`

Resolve only an exact cycle between saturated foreign lanes.

- **Inputs**  Live floor with occupied feeds.
- **Outputs**  Warehouse after any permitted cycle exchange.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.executionCycles

`passed = executionCycles(count,links)`

Compare graph traversal with independent in-degree elimination.

- **Inputs**  Node count and directed edges.
- **Outputs**  Agreement and acyclicity check for dependency chains.
- **Units**  one-based node indices.
- **Errors**  Local identifiers include rap:ExecutionInput.

## rap.executionGrants

`grants = executionGrants(G,H)`

Recover actual grants from completion transitions, including line runs.

- **Inputs**  Operation graph and sampled controller trace.
- **Outputs**  Observed grants reconstructed from the trace.
- **Units**  controller ticks and node indices.
- **Errors**  Local identifiers include rap:ExecutionOrder.

## rap.executionHash

`h = executionHash(matrix)`

Canonical integer rows for language-independent comparisons.

- **Inputs**  Integer observation matrix.
- **Outputs**  Digest of the canonical rows.
- **Units**  hexadecimal text.
- **Errors**  Local identifiers include rap:ExecutionInput.

## rap.executionOrder

`G = executionOrder(W)`

Time-independent cell and handling dependencies from a completed light run.

- **Inputs**  Finished floor with recorded movements.
- **Outputs**  Precedence graph for cells, line segments and handling.
- **Units**  cells and node indices.
- **Errors**  Local identifiers include rap:ExecutionInput.

## rap.executionPoses

`pose = executionPoses(H,p)`

World coordinates in metres and heading in radians.

- **Inputs**  Sample matrix and controller parameters.
- **Outputs**  One x, y, heading triplet per moving robot.
- **Units**  metres and radians.
- **Errors**  No named project error is declared here.

## rap.executionProgram

`z = executionProgram(G,scenario,slow)`

Numeric controller table shared by the two execution hosts.

- **Inputs**  Graph, experiment name and slowdown selection.
- **Outputs**  Controller constants, instructions and lookup tables.
- **Units**  ticks, metres and angle increments.
- **Errors**  Local identifiers include rap:ExecutionInput.

## rap.executionSource

`d = executionSource(W)`

Reduce a live island result or normalize a saved v35 history.

- **Inputs**  Completed warehouse or serialized flow history.
- **Outputs**  Normalized movements and service records.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:ExecutionInput.

## rap.expressMap

`map = expressMap(map)`

Build the directed configuration space of the right-hand corridor.

- **Inputs**  Island floor map.
- **Outputs**  Map with legal tug positions, headings and transitions.
- **Units**  grid cells and direction codes.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.faultActions

`batch = faultActions(batch)`

Apply the threshold tie using only events arriving this second.

- **Inputs**  Events arriving at one model time.
- **Outputs**  Ordered batch after resolving the assistance tie.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.faultApproach

`[robot,path] = faultApproach(m,point)`

Diagnostic empty run from a real home to a chosen failure site.

- **Inputs**  Map and destination failure point.
- **Outputs**  Selected home robot and unladen diagnostic path.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.faultCondition

`pass = faultCondition(d,matched)`

Count reported manual outcomes explicitly in recovery tests.

- **Inputs**  Incident evidence and reference agreement.
- **Outputs**  Recovery checks including any manual handling.
- **Units**  logical flags.
- **Errors**  No named project error is declared here.

## rap.faultEvent

`[W,e] = faultEvent(W,e,a)`

Act on observed outages, repairs, closures and alarm events.

- **Inputs**  Warehouse, current event and action parameters.
- **Outputs**  Revised floor and incident event.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.faultInputs

`opts = faultInputs(opts,row)`

Decode synthetic incident scripts, with -1 representing infinity.

- **Inputs**  Initial options and numeric scripted disturbances.
- **Outputs**  Options carrying the decoded incident plan.
- **Units**  seconds, with -1 for no expiry.
- **Errors**  No named project error is declared here.

## rap.faultObserve

`W = faultObserve(W,kind,unit,bid,pid,finish)`

Append the observed start of an action, including later aborts.

- **Inputs**  Warehouse, action, resource, box, pallet and finish.
- **Outputs**  Warehouse including the start in its incident journal.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.faultPrune

`W = faultPrune(W)`

Remove manual goods while preserving already placed boxes.

- **Inputs**  Warehouse containing manual holds.
- **Outputs**  Reconciled plans and physical prefixes.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.faultReport

`a = faultReport(W)`

Count calls, movements, current staff holds and restart waits.

- **Inputs**  Current warehouse.
- **Outputs**  Assistance, outage and resumption measures.
- **Units**  counts and seconds.
- **Errors**  No named project error is declared here.

## rap.faultSplit

`W = faultSplit(W,j)`

Preserve the exact built prefix. Queue only the unfinished suffix.

- **Inputs**  Warehouse and affected station index.
- **Outputs**  Preserved stack and requeued outstanding work.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.figureControls

`[v,units,labels,m,example] = figureControls()`

Floor service points and an exact three-carton example.

- **Inputs**  No arguments.
- **Outputs**  Service coordinates, units, keys, layout and control deck.
- **Units**  cells, mm and expected moves.
- **Errors**  Local identifiers include rap:FigureInput.

## rap.FigurePage

`p = FigurePage(mode,interval)`

Use the same page coordinates for MATLAB print and editable SVG.

- **Inputs**  Analysis mode, interval choice and drawing coordinates.
- **Outputs**  Handle holding parallel printed and editable drawings.
- **Units**  page points and pixels.
- **Errors**  Local identifiers include rap:FigureOutput, rap:FigureType.

## rap.figureRaster

`count = figureRaster(rgb,output)`

Keep the printed resolution and encode the chart as a palette PNG.

- **Inputs**  RGB pixel matrix and destination path.
- **Outputs**  Palette size and a lossless indexed file for the reduced palette.
- **Units**  pixels and colour counts.
- **Errors**  Local identifiers include rap:FigureOutput.

## rap.figureSamples

`groups = figureSamples(values)`

Keep individual pallets on small panels. Bound the SVG and CSV for larger panels.

- **Inputs**  Series of plot values.
- **Outputs**  Display groups for exact points or bounded aggregation.
- **Units**  same scale as the series.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.figureSources

`D = figureSources(folder,mode)`

Process published measurements only, after locking the analysis mode.

- **Inputs**  Result folder and locked analysis mode.
- **Outputs**  Named tables and source metadata for plotting.
- **Units**  per-series units.
- **Errors**  Local identifiers include rap:FigureInput.

## rap.finalOrders

`orders = finalOrders(count,permit)`

The only reader of the reserved group. No pilot calls this function.

- **Inputs**  Permitted sample size and signed-off authorization record.
- **Outputs**  Reserved order records only after all checks succeed.
- **Units**  count, mm and kg.
- **Errors**  Local identifiers include rap:FinalLocked.

## rap.flowAttempts

`series = flowAttempts()`

A second evaluation requires a separately frozen revision.

- **Inputs**  No arguments.
- **Outputs**  Authorized scenario series for the third gate.
- **Units**  text label.
- **Errors**  No named project error is declared here.

## rap.flowCancel

`W = flowCancel(W,p)`

Retire a pallet without reusing its number.

- **Inputs**  Warehouse and permanent deck number.
- **Outputs**  Updated retirement state without reusing the identifier.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.flowCase

`[d,W] = flowCase(orders,index,series)`

Replan after each request. Keep the last complete execution only.

- **Inputs**  Supplied orders, case number and series.
- **Outputs**  Selected evidence and last complete simulated state.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseStalled.

## rap.flowCondition

`pass = flowCondition(d,matched)`

Independent evidence is mandatory for the sixth condition.

- **Inputs**  Complete case evidence and independent match flag.
- **Outputs**  Per-condition verdicts for a complete history.
- **Units**  logical flags.
- **Errors**  No named project error is declared here.

## rap.flowCrosscheck

`[ok,field] = flowCrosscheck(d,ref)`

Compare the completed run with the independent control.

- **Inputs**  Observed and independently produced flow records.
- **Outputs**  Agreement flag and first differing field.
- **Units**  logical and field name.
- **Errors**  No named project error is declared here.

## rap.flowDeck

`rows = flowDeck(W,p)`

Current plan in global box indices, in placement order.

- **Inputs**  Warehouse and permanent pallet number.
- **Outputs**  Ordered placement rows using global carton indices.
- **Units**  indices and mm.
- **Errors**  No named project error is declared here.

## rap.flowDwell

`windows = flowDwell(W,knownS)`

Reconstruct continuous intervals from events and deck changes.

- **Inputs**  Warehouse and knowledge times.
- **Outputs**  Half-open intervals by carton and physical location class.
- **Units**  indices and seconds.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.flowEvidence

`d = flowEvidence(W,in,plan,opts,choices,checks,calls)`

Rank-only schedules and complete identity-preserving histories.

- **Inputs**  Terminal state, manifest, schedule, options, targets, audits and calls.
- **Outputs**  Self-contained scene records without source order names.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.flowExperiment

`data = flowExperiment(stage,index,orders,folder)`

The room, release order and treatment are frozen in the recipe.

- **Inputs**  Stage, case number, supplied orders and working directory.
- **Outputs**  Paired trial data with execution status.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:FlowPilot.

## rap.flowObservation

`[out,d,W] = flowObservation(in,opts,meta)`

A failed result remains in the design. Never drop a row.

- **Inputs**  Input manifest, warehouse options and trial metadata.
- **Outputs**  Trial outcome, complete evidence and final state.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:FlowPilotAudit, rap:WarehouseStalled.

## rap.flowPending

`idx = flowPending(W,p)`

Requests on this pallet, in arrival order.

- **Inputs**  Warehouse and pallet index.
- **Outputs**  Indices of pending requests in arrival order.
- **Units**  one-based indices.
- **Errors**  No named project error is declared here.

## rap.flowPilotArm

`reply = flowPilotArm(boxes,wanted)`

Audit the actual UR20 steps once and keep them in the receipt.

- **Inputs**  Deck cartons and target carton.
- **Outputs**  Recovery receipt with audited motion steps.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  No named project error is declared here.

## rap.flowPilotCosts

`a = flowPilotCosts(truth,boxes,decks)`

Score initial plans under both actual and assumed probabilities.

- **Inputs**  True risk, cartons and initial deck plans.
- **Outputs**  Costs scored under true and planning probabilities.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Local identifiers include rap:FlowPilot.

## rap.flowPilotInput

`[in,opts,meta] = flowPilotInput(control,orders)`

Five order values, anonymous only. No reader or simulator.

- **Inputs**  Frozen design and five anonymous orders.
- **Outputs**  Warehouse inputs, options and identifying trial metadata.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:FlowPilot.

## rap.flowPilotPlan

`plan = flowPilotPlan(order)`

Cache only packing-equivalent inputs to the frozen planner.

- **Inputs**  One planning order.
- **Outputs**  Frozen plan reused only for equivalent packing inputs.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  No named project error is declared here.

## rap.flowPilotProbe

`record = flowPilotProbe(stage,name,folder)`

A recorded failed trial differs from a broken checkpoint.

- **Inputs**  Stage, probe name and checkpoint folder.
- **Outputs**  Probe status identifying failed runs and checkpoint errors.
- **Units**  counts and status labels.
- **Errors**  Local identifiers include rap:FlowPilot.

## rap.flowPilotSpec

`control = flowPilotSpec(stage,index)`

[group draw variant robots maxS feeds stock stress level seed].

- **Inputs**  Experiment stage and trial number.
- **Outputs**  Frozen draw and warehouse control parameters.
- **Units**  indices, counts and seconds.
- **Errors**  Local identifiers include rap:FlowPilot.

## rap.flowPilotSummary

`result = flowPilotSummary(stage,runs,targets,ids)`

Preserve missing pairs and signed differences.

- **Inputs**  Stage, run rows, target rows and box identities.
- **Outputs**  Signed paired comparisons including unavailable entries.
- **Units**  seconds and case counts.
- **Errors**  Local identifiers include rap:PilotPair.

## rap.flowPilotTargets

`targets = flowPilotTargets(rows,owner,seed)`

Never substitute a different box between the seven locations.

- **Inputs**  Location rows, ownership lookup and seed.
- **Outputs**  Consistent targets across the location contrasts.
- **Units**  indices and seconds.
- **Errors**  No named project error is declared here.

## rap.flowPilotTrace

`[d,counts] = flowPilotTrace(W,in,opts,meta)`

Replay the warehouse and keep the full history outside summaries.

- **Inputs**  Warehouse, original input, options and trial metadata.
- **Outputs**  Replay evidence and retained history sizes.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.flowRecord

`W = flowRecord(W,p,why,rows,n)`

Replace a plan and reconcile its physically stacked prefix.

- **Inputs**  Warehouse, deck, reason, revised placements and prefix count.
- **Outputs**  Reconciled plan, prefix and revision history.
- **Units**  mm and carton counts.
- **Errors**  No named project error is declared here.

## rap.flowRecordArm

`rows = flowRecordArm(ledger,steps)`

Retain local indices, origins, directions and all motion angles.

- **Inputs**  Recovery ledger and executed steps.
- **Outputs**  Local motion records with routes and directions.
- **Units**  mm and degrees.
- **Errors**  No named project error is declared here.

## rap.flowRemaining

`group = flowRemaining(W,m)`

Decks that can still ship, in permanent number order.

- **Inputs**  Warehouse and order selector.
- **Outputs**  Still shippable deck numbers in permanent order.
- **Units**  one-based indices.
- **Errors**  No named project error is declared here.

## rap.flowRun

`[d,W] = flowRun(in,opts,plan,choices,timer)`

Validate a single final history for a supplied request schedule.

- **Inputs**  Order manifest, options, scenario, selected requests and time budget.
- **Outputs**  Validated evidence and terminal warehouse.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:FlowGateInput, rap:WarehouseStalled.

## rap.flowScenario

`[in,opts,plan] = flowScenario(orders,index,series)`

Select only from the supplied prefix and assign local aliases.

- **Inputs**  Supplied order prefix, trial index and series.
- **Outputs**  Local manifest, controls and frozen scenario.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:FlowGateInput.

## rap.flowSeal

`[W,outcome] = flowSeal(W,p,j)`

Leave a pending deck at the arm, or close it and start exchange.

- **Inputs**  Warehouse, permanent deck number and station.
- **Outputs**  Revised status and outcome for waiting or exchange.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.flowSelect

`choice = flowSelect(windows,owner,desired,prior,seed)`

Try cyclic fallback, preferring unused orders for repeated places.

- **Inputs**  Dwell windows, owners, requested class, prior picks and seed.
- **Outputs**  Eligible target and its request schedule.
- **Units**  indices and seconds.
- **Errors**  Local identifiers include rap:FlowGateInput.

## rap.flowState

`W = flowState(W,i,state)`

Keep request timestamps and box recall labels synchronized.

- **Inputs**  Warehouse, request index and next state.
- **Outputs**  Synchronized request and carton status.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.flowVerdict

`gate = flowVerdict(rows)`

Only use compatible checkpoint evidence. A negative result is final.

- **Inputs**  Completed trial checkpoints.
- **Outputs**  Combined conditions for the third gate.
- **Units**  counts and logical flags.
- **Errors**  Local identifiers include rap:FlowGateInput.

## rap.forceBalance

`[ok,residual] = forceBalance(placed,weightsKg)`

Independent static equilibrium test for non-overlapping boxes.

- **Inputs**  Rows of placed cuboids and column of positive masses.
- **Outputs**  Feasibility of equilibrium and numerical residual.
- **Units**  mm, kg and normalized residual.
- **Errors**  Local identifiers include rap:ForceBalance, rap:PlacementInput.

## rap.frozenSettings

`[tuned, configs] = frozenSettings(file)`

Read the approved catalog subset in the original file order.

- **Inputs**  Path to approved configuration.
- **Outputs**  Selected settings and ordered catalog rows.
- **Units**  configuration-specific values.
- **Errors**  Local identifiers include rap:FrozenSettings.

## rap.gate4Attempt

`series = gate4Attempt()`

Use the separate post-failure freeze and the same previously seen ranks.

- **Inputs**  No arguments.
- **Outputs**  Frozen attempt identifier for exception scenarios.
- **Units**  text label.
- **Errors**  No named project error is declared here.

## rap.gate4Audit

`[pass,editOnly,why] = gate4Audit(d,matched)`

Use only supplied incident records, completed history and receipts.

- **Inputs**  Trial records and reference agreement.
- **Outputs**  Checks, edit-only status and diagnostic reasons.
- **Units**  counts and logical flags.
- **Errors**  No named project error is declared here.

## rap.gate4Case

`[row,w] = gate4Case(name,source,series,control)`

Each A job executes twice from the identical immutable input.

- **Inputs**  Trial key, supplied source, series and control.
- **Outputs**  Recorded job and terminal warehouse state.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.gate4Diversion

`[ok,out,back] = gate4Diversion(d,e)`

A screen record needs exactly one complete automatic receipt.

- **Inputs**  Recorded job and event matrix.
- **Outputs**  Validity and per-box shipped or returned diversion flags.
- **Units**  logical flags.
- **Errors**  No named project error is declared here.

## rap.gate4Equal

`ok = gate4Equal(a,b,field)`

Compare normalized JSON. Ignore scalar versus singleton wrapping.

- **Inputs**  Two recorded values and field selector.
- **Outputs**  Comparison result after shape normalization.
- **Units**  logical.
- **Errors**  No named project error is declared here.

## rap.gate4Hash

`h = gate4Hash(text)`

SHA-256 of UTF-8 text, using the standard bundled digest provider.

- **Inputs**  Text value.
- **Outputs**  Digest of its UTF-8 representation.
- **Units**  hexadecimal text.
- **Errors**  No named project error is declared here.

## rap.gate4Help

`ok = gate4Help(d,e,diverted)`

Parse the input incidents and independently count manual transfers.

- **Inputs**  Job, observed events and diverted carton mask.
- **Outputs**  Consistency of incident and assistance accounting.
- **Units**  logical.
- **Errors**  No named project error is declared here.

## rap.gate4Input

`h = gate4Input(in,opts,plan,ordinals,script)`

Fingerprint physical orders and exogenous controls, excluding policy.

- **Inputs**  Manifest, controls, schedule, risk ordinals and incident script.
- **Outputs**  Policy-independent input fingerprint.
- **Units**  hexadecimal text.
- **Errors**  No named project error is declared here.

## rap.gate4Jobs

`jobs = gate4Jobs()`

Frozen pairing order, with one checkpoint per setting.

- **Inputs**  No arguments.
- **Outputs**  Ordered checkpoint keys for the paired treatments.
- **Units**  indices and policy names.
- **Errors**  No named project error is declared here.

## rap.gate4Match

`[ok,key] = gate4Match(d,r)`

Reference may only be examined after the warehouse has finished.

- **Inputs**  Finished trial and independent result.
- **Outputs**  Agreement and first differing key.
- **Units**  logical and field name.
- **Errors**  No named project error is declared here.

## rap.gate4Media

`pathName = gate4Media(w,row,folder)`

Preserve the observed scene, independently of later code changes.

- **Inputs**  Warehouse, recorded case and output directory.
- **Outputs**  Path to the saved animation evidence.
- **Units**  path text.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.gate4Order

`o = gate4Order(values,serial)`

Build a synthetic parcel set with the production risk allocator.

- **Inputs**  Synthetic parcel parameters and ordinal.
- **Outputs**  Anonymous order including deterministic risk.
- **Units**  mm, kg and probability.
- **Errors**  No named project error is declared here.

## rap.gate4Scenario

`[in,opts,plan,choices,meta] = gate4Scenario(name,orders,series)`

Frozen trial schedule. A number alone queries the B design.

- **Inputs**  Trial name, supplied orders and series.
- **Outputs**  Manifest, options, schedule, requests and case metadata.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:Gate4Input, rap:WarehouseStalled.

## rap.gate4Spec

`s = gate4Spec(name,series)`

Rank schedule only. No source orders are read here.

- **Inputs**  Scenario name and attempt.
- **Outputs**  Predeclared rank and event design.
- **Units**  indices and seconds.
- **Errors**  Local identifiers include rap:Gate4Input.

## rap.gate4Synthetic

`source = gate4Synthetic(input)`

Only instantiate the supplied synthetic tuning slots.

- **Inputs**  Synthetic trial definition.
- **Outputs**  Anonymous orders for the specified tuning slots.
- **Units**  mm, kg and probability.
- **Errors**  Local identifiers include test:Gate4.

## rap.gate4Verdict

`v = gate4Verdict(rows)`

Compare all policies and episodes from immutable finished jobs.

- **Inputs**  Completed checkpoint records.
- **Outputs**  Paired comparisons and overall fourth gate decision.
- **Units**  counts, seconds and logical flags.
- **Errors**  Local identifiers include rap:Gate4Input.

## rap.gate4Window

`[at,proof,labels] = gate4Window(W,b,seed)`

Use a plain completed history to identify a physical interval.

- **Inputs**  Completed warehouse, target index and seed.
- **Outputs**  Request time, physical interval evidence and location labels.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:Gate4Input.

## rap.gateOrders

`orders = gateOrders(count)`

Materialize only the requested gate prefix in memory.

- **Inputs**  Requested count in the gate partition.
- **Outputs**  Only the requested prefix as order records.
- **Units**  count, mm and kg.
- **Errors**  Local identifiers include rap:ReadTimeout.

## rap.gateSettings

`settings = gateSettings(runs)`

Shared comparison constants and optional run table validation.

- **Inputs**  Optional comparison table.
- **Outputs**  Locked gate parameters after validating supplied rows.
- **Units**  counts and thresholds.
- **Errors**  Local identifiers include rap:RunTable.

## rap.graspCheck

`[ok,hits] = graspCheck(station,boxMm,obstacles)`

Empty-tool access at the top center. Ignore tool/solid overlap.

- **Inputs**  Station, target cuboid and obstacle matrix.
- **Outputs**  Empty-tool accessibility and one hit flag per obstacle.
- **Units**  mm and logical flags.
- **Errors**  Local identifiers include rap:CellInput.

## rap.heavyFill

`W = heavyFill(W,release)`

Release more work only if a free lane has no eligible waiting deck.

- **Inputs**  Current floor and release instruction.
- **Outputs**  Warehouse with eligible heavy jobs released.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.heavyMap

`map = heavyMap(map)`

Equip only the final member of each island arm bank.

- **Inputs**  Unmodified island map.
- **Outputs**  Map with the designated heavy-capable resources.
- **Units**  cells and load limits.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.heavySynthetic

`[d,W,in,opts] = heavySynthetic(row)`

Reproduce the seeded flow from sizes and a scenario index.

- **Inputs**  Case index and synthetic size parameters.
- **Outputs**  Trial record, final warehouse, inputs and options.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include test:Heavy, test:HeavyHistory.

## rap.homeMove

`plan = homeMove(station,qDeg,boxes)`

Try the five empty-tool connections, then a vertical escape.

- **Inputs**  Station, starting angles and obstacle boxes.
- **Outputs**  Motion back to rest or an infeasible plan.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:MoveInput.
