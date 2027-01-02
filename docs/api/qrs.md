# Q to S

[All functions](index.md)

## rap.rackClip

`clip = rackClip()`

Replay two complete, reversible synthetic transfers at island one.

- **Inputs**  No arguments.
- **Outputs**  Two synthetic transfers with paths, durations and scene geometry.
- **Units**  degrees for joint angles, seconds for time and mm for geometry.
- **Errors**  Local identifiers include film:Continuity.

## rap.rackFrame

`frame = rackFrame(clip,t)`

Sample normalized trapezoidal progress over equal-length chords.

- **Inputs**  Transfer clip and time within the clip.
- **Outputs**  Interpolated joint state, load and transfer phase.
- **Units**  degrees for joint angles, seconds for time and mm for geometry.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.rackGap

`[gap,points,held,boxMm] = rackGap(qDeg,heightMm,obstacles,support,change)`

Link/world, link/tool, self and tool/world lower clearances.

- **Inputs**  Joint row, item height, obstacles, support and change flag.
- **Outputs**  Lower gaps, link points, held shape and carton geometry.
- **Units**  mm and degrees.
- **Errors**  Local identifiers include rap:RackInput.

## rap.rackInverse

`q = rackInverse(wristMm,flangeZMm,headingDeg,mode,side)`

Unwrapped side pick for one specified shoulder and wrist branch.

- **Inputs**  Wrist position, flange height, heading, branch and side.
- **Outputs**  Unwrapped six-angle side-grip solution.
- **Units**  mm and degrees.
- **Errors**  Local identifiers include rap:RackInput.

## rap.rackLeg

`result = rackLeg(q,heightMm,obstacles,support,change,linkMm)`

Sweep one or more consecutive unwrapped joint chords.

- **Inputs**  Joint path, item height, obstacles, support, transition and link limits.
- **Outputs**  Chord sweep results and limiting gap.
- **Units**  mm and degrees.
- **Errors**  Local identifiers include rap:RackInput.

## rap.rackLoad

`result = rackLoad(box)`

Side-grip margins in N, Nm and kg, after the intake screen.

- **Inputs**  Screened carton record.
- **Outputs**  Force, torque and payload margins.
- **Units**  N, N m and kg.
- **Errors**  Local identifiers include rap:RackInput.

## rap.rackPath

`path = rackPath(kind,key,heightMm,loaded)`

Build a rest-to-target route, or a chain of empty posture changes.

- **Inputs**  Transfer kind, target index, height and loaded flag.
- **Outputs**  Ordered joint chords or empty posture transition.
- **Units**  mm and degrees.
- **Errors**  Local identifiers include rap:RackInput.

## rap.rackScene

`[boxes,support] = rackScene(column,level,lane)`

Sorted lower corner and extent rows, plus the active support index.

- **Inputs**  Rack column, level and target lane.
- **Outputs**  Obstacle rows and index of the active support.
- **Units**  indices and mm.
- **Errors**  Local identifiers include rap:RackInput.

## rap.rackStation

`s = rackStation()`

Side-pick geometry in local millimetres, degrees, seconds and kg.

- **Inputs**  No arguments.
- **Outputs**  Local frame, load and trajectory assumptions.
- **Units**  mm, degrees, seconds and kg.
- **Errors**  No named project error is declared here.

## rap.rankCandidates

`[ranked, deltaErc, mixed, score] = rankCandidates(rows, placed, D, risk, own, weights)`

Score each top-down drop, leaving center checks to the caller.

- **Inputs**  Candidate and occupied rows, dependencies, risks and score coefficients.
- **Outputs**  Sorted choices, marginal cost, mixed terms and scores.
- **Units**  mm, probabilities and expected moves.
- **Errors**  Local identifiers include rap:PlacementInput, rap:RiskInput, rap:ScoreWeights.

## rap.readMemory

`info = readMemory(reader)`

Use Windows counters by default on Windows. Injected readers always exercise the same text path, regardless of the host platform.

- **Inputs**  Optional text reader callback.
- **Outputs**  Available memory observations, scope and diagnostics.
- **Units**  bytes.
- **Errors**  No named project error is declared here.

## rap.readScenario

`value = readScenario(file,index)`

Validate an individual E6 JSON object or a numbered frozen panel row.

- **Inputs**  JSON path and optional panel index.
- **Outputs**  Validated weak-spot scenario.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:ScenarioFormat, rap:WeakRoster.

## rap.readTextFile

`text = readTextFile(file)`

Read UTF-8 bytes without adding or removing line endings.

- **Inputs**  Path to a text file.
- **Outputs**  Decoded contents with original line endings.
- **Units**  UTF-8 text.
- **Errors**  Local identifiers include rap:MemoryRead.

## rap.rebuildFree

`p = rebuildFree(ledger)`

Take the first feasible exposed carton, then fill ready targets on each B0 pallet.

- **Inputs**  Fresh active ledger with at least one request.
- **Outputs**  Audited actions, clock, trials, refill targets, handoff phase and reason.
- **Units**  mm, degrees, kg, moves and seconds.
- **Errors**  rap:FreeInput, rap:FreeLayout. The replay can also reject inconsistent records.

## rap.recallCounts

`counts = recallCounts(ledger)`

Count unique requests, outcomes and completed actions.

- **Inputs**  Recovery ledger and event history.
- **Outputs**  Unique request, outcome and completed-action totals.
- **Units**  counts.
- **Errors**  No named project error is declared here.

## rap.recallScenario

`[scenario,ledger] = recallScenario(orders,s)`

Choose a box from the loose M1R layout in gate order.

- **Inputs**  Supplied orders and scene number.
- **Outputs**  Chosen target and initial recovery ledger.
- **Units**  indices, mm and kg.
- **Errors**  Local identifiers include rap:EmptyTier, rap:ScenarioPlan.

## rap.recallStation

`s = recallStation()`

Synthetic pallet-frame geometry, masses and nominal margins.

- **Inputs**  No arguments.
- **Outputs**  Workcell layout, arm model and tool parameters.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  No named project error is declared here.

## rap.recallTargets

`targets = recallTargets(state, actor)`

Allowed next recall states for the specified actor.

- **Inputs**  Current recall state and acting role.
- **Outputs**  Permitted next states for that role.
- **Units**  text labels.
- **Errors**  Local identifiers include rap:EventInput.

## rap.recallTasks

`[tasks, clearIds, extra] = recallTasks(ledger)`

Offer every eligible action in the highest nonempty class.

- **Inputs**  Current ledger with requests.
- **Outputs**  Highest-priority tasks, clearable identifiers and extra work.
- **Units**  indices and identifiers.
- **Errors**  No named project error is declared here.

## rap.recallVerdict

`v = recallVerdict(rows)`

Keep evidence validity separate from the four gate conditions.

- **Inputs**  Completed controls and scene rows.
- **Outputs**  Evidence validity and the four recovery conditions.
- **Units**  counts and logical flags.
- **Errors**  Local identifiers include rap:RecallRows.

## rap.rectangleOverlap

`depth = rectangleOverlap(p,q)`

Signed interval intersection for [cx cy length width yawDeg].

- **Inputs**  Two planar center, extent and heading rows.
- **Outputs**  Signed overlap depth on the limiting axis.
- **Units**  mm and degrees.
- **Errors**  Local identifiers include rap:ArmInput.

## rap.refitPallet

`[order,ok] = refitPallet(boxes,placed,rest)`

Keep feasible poses in sequence, then retry displaced boxes.

- **Inputs**  Cartons, existing placements and remaining indices.
- **Outputs**  Revised placement sequence and feasibility flag.
- **Units**  indices, mm and kg.
- **Errors**  Local identifiers include rap:Refit.

## rap.removalSurvey

`rows = removalSurvey(order,decks)`

Delete one carton in a copy. Keep lift obstructions separate.

- **Inputs**  Order and indexed decks.
- **Outputs**  Per-removal obstruction and stability evidence.
- **Units**  counts and mm.
- **Errors**  No named project error is declared here.

## rap.removePlanned

`W = removePlanned(W,p,i)`

Keep physical and in-flight poses, then split overflow in order.

- **Inputs**  Warehouse, pallet number and removed carton index.
- **Outputs**  Warehouse with updated plans and split overflow.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.repairBound

`value = repairBound(n,r,moves,manual)`

Compare local work to one complete unload and one placement per survivor.

- **Inputs**  Original carton count, requested count, local moves before completion or handoff and handoff flag.
- **Outputs**  Counts, minimum full rebuild moves, charged local moves and signed difference.
- **Units**  Cartons and moves.
- **Errors**  rap:RepairBound.

## rap.repairExample

`[result,L,survey] = repairExample(rows,requests,includeAmple)`

A complete synthetic one-deck comparison.

- **Inputs**  Eight-column synthetic placement rows, requested indices and an optional ample-storage flag.
- **Outputs**  Repair comparisons, starting ledger and optional removal survey.
- **Units**  mm, kg, degrees and seconds.
- **Errors**  No named project error is declared here.

## rap.repairExperiment

`result = repairExperiment(order,rank,includeAmple,includeFree)`

One common layout per pilot order, and one draw per available class.

- **Inputs**  Tuning order and anonymous rank. Choose at most one optional flag. Both default to false. S13 enables only includeFree.
- **Outputs**  Matched repair outcomes for available removal classes. The free option adds the movement comparison and local stop reason.
- **Units**  Counts and seconds.
- **Errors**  rap:RepairInput.

## rap.repairLedger

`L = repairLedger(order,deck,wanted)`

Isolate one physical pallet. All later indices follow placement sequence.

- **Inputs**  Order, one indexed deck and target indices.
- **Outputs**  Single-deck ledger numbered in placement order.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  No named project error is declared here.

## rap.repairMargin

`value = repairMargin(rows)`

Signed center clearance to an inherited support boundary in mm.

- **Inputs**  Placement geometry rows.
- **Outputs**  Signed stability margin to inherited support boundary.
- **Units**  mm.
- **Errors**  No named project error is declared here.

## rap.repairPanel

`E = repairPanel(t,plan)`

Summarize four active policies, the archived ample reference and the transport lower bound.

- **Inputs**  Order-level E4 table and analysis contract.
- **Outputs**  Chart data, paired samples, stop counts and differences for each class and the pooled requests.
- **Units**  Moves or seconds, by contrast.
- **Errors**  rap:FigureInput.

## rap.repairPlans

`result = repairPlans(ledger,includeAmple)`

Compare policies from the same admitted pallet and request set.

- **Inputs**  Admitted ledger and its requests. A logical true adds the ample-storage control.
- **Outputs**  Three comparable histories plus rebuildAmple when requested.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Local identifiers include rap:RepairInput, rap:RepairMotion.

## rap.repairRequests

`[cases,skipped] = repairRequests(order,decks,rank)`

Exposure classes in deck and placement order, before any motion.

- **Inputs**  Order, deck rows and trial rank.
- **Outputs**  Frozen removal cases and reasons for omitted strata.
- **Units**  counts and indices.
- **Errors**  No named project error is declared here.

## rap.reserveProblem

`[W,delay] = reserveProblem(W,j,i,why)`

Commit the first stable pose at decision time, even mid-recall.

- **Inputs**  Warehouse, station, carton index and reason.
- **Outputs**  Reservation for the problem item and service delay.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.returnContext

`W = returnContext(W,enter)`

Share physical extraction work while keeping recalls separate.

- **Inputs**  Warehouse and scope entry flag.
- **Outputs**  Updated physical extraction context for a return.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.robotTracks

`tracks = robotTracks(W)`

Return one (timeS+1)-by-2 array per robot, starting at zero.

- **Inputs**  Warehouse and committed paths.
- **Outputs**  One position matrix per robot from zero to the last sample.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.routeLeg

`result = routeLeg(s,a,b,loadMm,solids)`

First feasible direct or radial connection.

- **Inputs**  Station, two joint rows, load size and obstacles.
- **Outputs**  First feasible connection or an empty result.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  No named project error is declared here.

## rap.runConfig

`[plan, result] = runConfig(order, config)`

Apply one setting to a single order and retain the audit verdict.

- **Inputs**  Order and one method setting.
- **Outputs**  Packing plan and audited performance row.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Local identifiers include rap:MethodConfig.

## rap.runOversize

`out = runOversize(items,map)`

One vehicle, integer clock and independent truck loading.

- **Inputs**  Wide items and dedicated lane geometry.
- **Outputs**  Completed separate carrier, handling and departure log.
- **Units**  mm, kg and model seconds.
- **Errors**  Local identifiers include rap:OversizeInput, rap:OversizeStalled.

## rap.runRecall

`[c,steps] = runRecall(station,ledger)`

Run the same step function until idle or a final rejection.

- **Inputs**  Station and admitted recovery ledger.
- **Outputs**  Terminal cell and executed steps.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:CellInput, rap:RecallLimit.

## rap.runSettings

`row = runSettings(order, configs)`

Keep one ordered vector per measurement and discard the plans.

- **Inputs**  Order and ordered method catalog.
- **Outputs**  Per-setting cost, count, issue and timing measurements.
- **Units**  pallet counts, expected moves and seconds.
- **Errors**  No named project error is declared here.

## rap.runStage

`[summary, archive] = runStage(root, probe, stage, mode, prior, elapsed, code)`

Execute at most one stage. Tests supply a local stand-in for each probe.

- **Inputs**  Root, probe callback, stage, mode, previous work, timer and code identity.
- **Outputs**  One execution summary and archive path.
- **Units**  seconds and counters.
- **Errors**  Local identifiers include rap:StageBudget.

## rap.runWarehouse

`W = runWarehouse(map,inbound,options)`

Complete the entire earliest batch before dispatching once.

- **Inputs**  Map, inbound schedule and operating options.
- **Outputs**  Completed event, motion and custody state.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseStalled.

## rap.safetyGate

`decision = safetyGate(ledger,task)`

Check deck geometry on a private copy, independently of dispatch.

- **Inputs**  Current recovery ledger and proposed task.
- **Outputs**  Permit decision with before and after geometry evidence.
- **Units**  mm and logical flags.
- **Errors**  Local identifiers include rap:GateInput, rap:IllegalTask, rap:UnknownBox, rap:UnknownPallet.

## rap.sampling

`settings = sampling()`

Fixed eligibility, allocation and permutation settings.

- **Inputs**  No arguments.
- **Outputs**  Eligibility, split sizes and shuffling constants.
- **Units**  counts and integer seeds.
- **Errors**  No named project error is declared here.

## rap.scenarioControl

`x = scenarioControl(source,i)`

Reconstruct one prespecified non-AI proposal without simulation.

- **Inputs**  Proposal source and ordinal.
- **Outputs**  Fixed synthetic scenario design for that slot.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.scenarioPanel

`[s,diagnostic,source,number] = scenarioPanel(job)`

Authentication is distinct from individual proposal rejection.

- **Inputs**  Frozen proposal job key.
- **Outputs**  Checked proposal, diagnostic, source and slot number.
- **Units**  indices and model seconds.
- **Errors**  Local identifiers include rap:ScenarioFormat, rap:WeakRoster.

## rap.sceneLayout

`L = sceneLayout(map)`

Map positions in cell units. Arm and dock offsets are schematic.

- **Inputs**  Warehouse map.
- **Outputs**  Display coordinates for lanes, arms and loading points.
- **Units**  grid cells.
- **Errors**  No named project error is declared here.

## rap.sceneLine

`line = sceneLine(scene)`

Keep singleton rows and variable-length FIFO entries as JSON arrays.

- **Inputs**  One display snapshot.
- **Outputs**  One serialized row preserving array shapes.
- **Units**  JSON text.
- **Errors**  No named project error is declared here.

## rap.searchExperiment

`runs = searchExperiment(order,rank,steps)`

Alternate method order by rank within each requested cap.

- **Inputs**  One prepared order, its shuffled rank and a trial count.
- **Outputs**  Four timed walks, ordered by cap and execution order.
- **Units**  One-based ranks, seconds, millimetres, expected moves and pallets.
- **Errors**  rap:SearchDominance if a returned plan exceeds a reference or cap.

## rap.searchGroups

`result = searchGroups(uniqueIds,request)`

Reserve two disjoint shuffled ranges by identifier digest only.

- **Inputs**  The sorted S2 uniqueIds column and optional "hashes" request.
- **Outputs**  Counts, inclusive ranks and SHA-256 values. No identifiers.
- **Units**  One-based shuffled ranks.
- **Errors**  rap:FinalLocked, rap:SearchIds or rap:SearchOverlap.

## rap.searchMove

`[candidate,lambda] = searchMove(current,high,lambda,method,draw)`

Perturb one permutation using exactly one five-value block.

- **Inputs**  Row permutation, logical high-risk flags by box, weight, method and draws.
- **Outputs**  Proposed permutation and placement weight. No acceptance decision.
- **Units**  One-based box indices, millimetres and unit-interval draws.
- **Errors**  rap:SearchMove for an invalid move request.

## rap.seededOrder

`order = seededOrder(n, seed)`

One-based Fisher-Yates permutation with a 1000-step warm-up.

- **Inputs**  Permutation length and deterministic seed.
- **Outputs**  Permutation of the requested one-based range.
- **Units**  indices.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.seededUniform

`draws = seededUniform(n,seed)`

The word stream used by seededOrder, after the same warm-up.

- **Inputs**  Number of draws and deterministic seed.
- **Outputs**  Column of reproducible uniform draws.
- **Units**  unitless values.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.segmentBox

`distance = segmentBox(a,b,box)`

Exact minimum distance to a closed axis-aligned box.

- **Inputs**  Two segment endpoints and a cuboid.
- **Outputs**  Shortest separation from the closed solid.
- **Units**  mm.
- **Errors**  Local identifiers include rap:ArmInput.

## rap.segmentPair

`distance = segmentPair(a,b,c,d)`

Minimize over the four boundary edges and the interior.

- **Inputs**  Endpoints of two finite segments.
- **Outputs**  Minimum Euclidean separation.
- **Units**  mm.
- **Errors**  Local identifiers include rap:ArmInput.

## rap.settleRoutes

`[paths,done,scheduled] = settleRoutes(map,t,paths,goals,pending)`

Plan jobs first, then idle returns. Keep the order of adoption.

- **Inputs**  Map, clock, existing paths, targets and waiting order.
- **Outputs**  Adopted tracks, finish times and scheduling sequence.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.simCell

`[log,info] = simCell(T,options)`

Run the model with per-experiment model-workspace overrides.

- **Inputs**  Motion table and model options.
- **Outputs**  Simulink samples and execution information.
- **Units**  degrees for joint angles, seconds for time and mm for geometry.
- **Errors**  Local identifiers include rap:CellCapacity, rap:CellExists, rap:CellSignal, rap:CellSize, rap:CellTimeout.

## rap.simWarehouse

`[H,info] = simWarehouse(z,folder,imageFile)`

Simulate this program in an isolated model workspace.

- **Inputs**  Controller program, isolated folder and diagram target.
- **Outputs**  Discrete host samples and model execution metadata.
- **Units**  ticks, seconds, metres and encoded angles.
- **Errors**  Local identifiers include rap:ExecutionTimeout, rap:WarehouseModel, rap:WarehouseSignal.

## rap.smallExact

`exact = smallExact(order, maxSeconds)`

One-pallet ERC lower bound on a 3-by-2-by-5 grid.

- **Inputs**  Small order and time budget.
- **Outputs**  Grid-restricted solution and certification status.
- **Units**  expected moves and seconds.
- **Errors**  Local identifiers include rap:ExactSolver, rap:SmallExactInput.

## rap.solverResult

`info = solverResult(x, fval, exitflag)`

Confirm the integer optimum, including the objective and exit flag.

- **Inputs**  Decision vector, objective and termination code.
- **Outputs**  Checked solver receipt.
- **Units**  objective units and integer code.
- **Errors**  Local identifiers include rap:SolverProbe.

## rap.sortEvents

`events = sortEvents(events)`

Order valid envelopes by time, event priority and six-digit ID.

- **Inputs**  Validated event envelopes.
- **Outputs**  Stable chronological sequence after resolving ties.
- **Units**  seconds and six-digit identifiers.
- **Errors**  Local identifiers include rap:EventInput, rap:EventOrder.

## rap.splitOrders

`result = splitOrders(orders, settings)`

Filter compact order columns and return only counts, IDs and ranks.

- **Inputs**  Compact dataset and frozen sampling settings.
- **Outputs**  Eligible group sizes, order keys and rank vectors.
- **Units**  counts and indices.
- **Errors**  Local identifiers include rap:TooFewOrders.

## rap.splitPallet

`[order,more] = splitPallet(boxes,placed,rest)`

Preserve the fixed prefix and put displaced boxes on successive decks.

- **Inputs**  Cartons, fixed placements and remaining indices.
- **Outputs**  Reconciled deck and subsequent overflow decks.
- **Units**  indices, mm and kg.
- **Errors**  Local identifiers include rap:Refit.

## rap.stageBudget

`[allowed, exhausted] = stageBudget(spent, elapsed, stage)`

Both limits include the reserve for writing the result bundle.

- **Inputs**  Prior use, current elapsed time and stage settings.
- **Outputs**  Permission to proceed and limit status.
- **Units**  seconds.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.stageFailure

`status = stageFailure(name, stage)`

Centralize the meaning of optional checks.

- **Inputs**  Probe key and stage settings.
- **Outputs**  Failure status reflecting optional probes.
- **Units**  status text.
- **Errors**  No named project error is declared here.

## rap.stageRegistry

`c = stageRegistry()`

Registered stages in execution order; labels only.

- **Inputs**  No arguments.
- **Outputs**  Registered stage labels in order.
- **Units**  identifiers.
- **Errors**  No named project error is declared here.

## rap.stageS1

`stage = stageS1()`

Settings for the implemented environment and contract checks.

- **Inputs**  No arguments.
- **Outputs**  Environment and contract-check job descriptor.
- **Units**  job counts and seconds.
- **Errors**  No named project error is declared here.

## rap.stageS10

`stage = stageS10()`

Independent checkpoint per method and exception, plus one verdict.

- **Inputs**  No arguments.
- **Outputs**  Fourth gate job names and verdict limits.
- **Units**  job counts and seconds.
- **Errors**  No named project error is declared here.

## rap.stageS11

`stage = stageS11(group)`

E1 pilot, one checkpoint per tuning order.

- **Inputs**  Optional tuning group label.
- **Outputs**  Expected-cost experiment jobs and limits.
- **Units**  job counts and seconds.
- **Errors**  Local identifiers include rap:FinalLocked.

## rap.stageS12

`stage = stageS12(group)`

E2 pilot, one checkpoint per tuning order.

- **Inputs**  Optional tuning group label.
- **Outputs**  Pallet budget jobs and limits.
- **Units**  job counts and seconds.
- **Errors**  Local identifiers include rap:FinalLocked.

## rap.stageS13

`stage = stageS13(group)`

E4 pilot, one checkpoint per tuning order.

- **Inputs**  Optional tuning group label.
- **Outputs**  Repair experiment jobs and limits.
- **Units**  job counts and seconds.
- **Errors**  Local identifiers include rap:FinalLocked.

## rap.stageS14

`stage = stageS14(group)`

One matched tuning warehouse treatment per checkpoint.

- **Inputs**  Optional tuning group label.
- **Outputs**  Matched supply treatment jobs and limits.
- **Units**  job counts and seconds.
- **Errors**  Local identifiers include rap:FinalLocked.

## rap.stageS15

`stage = stageS15(group)`

One matched tuning warehouse treatment per checkpoint.

- **Inputs**  Optional tuning group label.
- **Outputs**  Second matched warehouse trial schedule.
- **Units**  job counts and seconds.
- **Errors**  Local identifiers include rap:FinalLocked.

## rap.stageS16

`stage = stageS16(group)`

One matched tuning warehouse treatment per checkpoint.

- **Inputs**  Optional tuning group label.
- **Outputs**  Third matched warehouse trial schedule.
- **Units**  job counts and seconds.
- **Errors**  Local identifiers include rap:FinalLocked.

## rap.stageS17

`stage = stageS17()`

One matched E7 example per checkpoint, each with both timing variants.

- **Inputs**  No arguments.
- **Outputs**  Discrete execution comparison jobs and limits.
- **Units**  job counts and seconds.
- **Errors**  No named project error is declared here.

## rap.stageS18

`stage = stageS18()`

Offline problem discovery, one paired case or rejection per attempt.

- **Inputs**  No arguments.
- **Outputs**  Frozen weak-spot panel jobs and limits.
- **Units**  job counts and seconds.
- **Errors**  No named project error is declared here.

## rap.stageS19

`stage = stageS19(group)`

%STAGES19 Register the local 50-order search pilot.

- **Inputs**  Optional group. Only "tuning" is accepted.
- **Outputs**  Local stage with one checkpoint per original tuning order.
- **Units**  Orders and seconds.
- **Errors**  rap:FinalLocked for any other input group.

## rap.stageS2

`stage = stageS2()`

Required dataset and synthetic recall checks.

- **Inputs**  No arguments.
- **Outputs**  Dataset validation and recall check jobs.
- **Units**  job counts and seconds.
- **Errors**  No named project error is declared here.

## rap.stageS4

`stage = stageS4()`

Timing only, one checkpoint per tuning order.

- **Inputs**  No arguments.
- **Outputs**  Timing-only job schedule and limits.
- **Units**  job counts and seconds.
- **Errors**  No named project error is declared here.

## rap.stageS5

`stage = stageS5()`

Tuning rows followed by one aggregate checkpoint.

- **Inputs**  No arguments.
- **Outputs**  Tuning and aggregate checkpoint jobs.
- **Units**  job counts and seconds.
- **Errors**  No named project error is declared here.

## rap.stageS6

`stage = stageS6()`

One gate order per checkpoint, followed by four paired comparisons.

- **Inputs**  No arguments.
- **Outputs**  Paired gate comparison jobs and limits.
- **Units**  job counts and seconds.
- **Errors**  No named project error is declared here.

## rap.stageS7

`stage = stageS7()`

Six synthetic controls and twenty predetermined recall episodes followed by a checkpoint verdict.

- **Inputs**  No arguments.
- **Outputs**  Synthetic recovery controls and episode jobs.
- **Units**  job counts and seconds.
- **Errors**  No named project error is declared here.

## rap.stageS8

`stage = stageS8()`

Compare the discrete model with a synchronous MATLAB loop.

- **Inputs**  No arguments.
- **Outputs**  Workcell model comparison jobs and limits.
- **Units**  job counts and seconds.
- **Errors**  No named project error is declared here.

## rap.stageS9

`stage = stageS9()`

One checkpoint per flow scenario and one read-only verdict.

- **Inputs**  No arguments.
- **Outputs**  Flow scenarios and final checkpoint check.
- **Units**  job counts and seconds.
- **Errors**  No named project error is declared here.

## rap.StageStore

`obj = StageStore(root, code, release, stage, platform, framework)`

Stage and computation scoped checkpoints for one writer.

- **Inputs**  Root, code identity, release, stage, platform and framework.
- **Outputs**  Checkpoint manager for one writer and one computation.
- **Units**  paths, identifiers and seconds.
- **Errors**  Local identifiers include rap:ActiveProbe, rap:BadMarker, rap:LogSchema, rap:WriteFailed.

## rap.stageSummary

`[status, remaining, errors, notes] = stageSummary(records, stage)`

Keep errors from completed probes, even after an unrelated error.

- **Inputs**  Probe receipts and stage descriptor.
- **Outputs**  Overall status, remaining jobs, errors and notes.
- **Units**  job names and counts.
- **Errors**  No named project error is declared here.

## rap.stageTestReport

`info = stageTestReport(results, suiteSize, transcript)`

Report every result. Empty or incomplete suites cannot pass.

- **Inputs**  Test results, expected size and captured transcript.
- **Outputs**  Completeness, outcomes and individual test evidence.
- **Units**  counts and seconds.
- **Errors**  No named project error is declared here.

## rap.stallCase

`[d,w] = stallCase(row,source)`

Run only from the supplied input and optional tuning prefix.

- **Inputs**  Scenario control and optional approved prefix.
- **Outputs**  Observed stall-search evidence and warehouse state.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include test:Stall.

## rap.stationStep

`S = stationStep(c)`

One clock per stationary resource with acknowledged completion.

- **Inputs**  Station controller rows and grant fields.
- **Outputs**  State advanced by one discrete sample.
- **Units**  ticks and operation indices.
- **Errors**  No named project error is declared here.

## rap.stepRecall

`[c,step] = stepRecall(station,c)`

Complete at most one motion, close, or final handoff.

- **Inputs**  Cell geometry and current recovery state.
- **Outputs**  Updated cell and at most one handling step.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:CellInput.

## rap.stressLevels

`levels = stressLevels()`

Severity controls for risk swaps, outages, urgent jobs, closures, charge and arrival bursts.

- **Inputs**  No arguments.
- **Outputs**  Incident severity matrix including permanent losses.
- **Units**  percent, counts and seconds.
- **Errors**  No named project error is declared here.

## rap.supplyChoice

`a = supplyChoice(m,s)`

Rank feasible permutations and submit distinct short lists.

- **Inputs**  Warehouse map and supply snapshot.
- **Outputs**  Ranked feasible sequence proposals and choice.
- **Units**  indices and seconds.
- **Errors**  Local identifiers include rap:Supply.

## rap.supplyFair

`info = supplyFair(W)`

Reconcile order-independent placements and ERC in canonical ID order.

- **Inputs**  Warehouse with recorded placements.
- **Outputs**  Canonical layout and cost evidence for paired checks.
- **Units**  mm and expected moves.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.supplyMetrics

`out = supplyMetrics(W)`

Time a paired pilot with no withdrawals or lane interruptions.

- **Inputs**  Completed uninterrupted warehouse.
- **Outputs**  Paired policy timing and transport measurements.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:SupplyMetric.

## rap.supplyOrders

`[valid,before] = supplyOrders(shapes,first,n)`

Reuse the exact inherited stability certificate across orders.

- **Inputs**  Fixed shapes, prefix boundary and window size.
- **Outputs**  Legal orders and precedence constraints.
- **Units**  indices and mm.
- **Errors**  Local identifiers include rap:Supply.

## rap.supplyRound

`W = supplyRound(W)`

Revisit each lane at admission, refit and placement boundaries.

- **Inputs**  Warehouse at a supply decision boundary.
- **Outputs**  Updated lane sequences and decision receipts.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:Supply.

## rap.supplyShapes

`shapes = supplyShapes(rows,boxes)`

Fixed physical geometry in current placement order.

- **Inputs**  Placement rows and carton records.
- **Outputs**  Ordered physical geometry with orientation.
- **Units**  mm and degrees.
- **Errors**  No named project error is declared here.

## rap.supplySmall

`result = supplySmall(row)`

Rerun real transfers for every legal static order on one pallet.

- **Inputs**  Synthetic single-pallet order and fleet settings.
- **Outputs**  Observed transfers for each legal static sequence.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include test:Single.

## rap.supplySnapshot

`s = supplySnapshot(W,lane,idx)`

Immutable facts visible before reserving new sorting spots.

- **Inputs**  Live warehouse, station lane and work indices.
- **Outputs**  Decision-time state without future observations.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.supplyText

`rows = supplyText(bargains)`

Comparable integer receipts. Keep wall clocks separate.

- **Inputs**  Completed sequence negotiations.
- **Outputs**  Comparable integer rows without runtime noise.
- **Units**  indices and model seconds.
- **Errors**  No named project error is declared here.

## rap.supportPolygon

`[polygon, ratio, ok] = supportPolygon(placed, polygons, box)`

Combine inherited support separately from physical contact area.

- **Inputs**  Placed cuboids, inherited support hulls and candidate box.
- **Outputs**  Transmitted support hull, contact fraction and acceptance.
- **Units**  mm and dimensionless fraction.
- **Errors**  Local identifiers include rap:PlacementInput.

## rap.syntheticInputs

`[in,opts,plan,choices] = syntheticInputs(row)`

Construct only from parcel geometry and the external schedule.

- **Inputs**  Synthetic geometry and external schedule.
- **Outputs**  Manifest, settings, plan and requests.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.
