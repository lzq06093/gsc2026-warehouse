# T to Z

[All functions](index.md)

## rap.tInterval

`[low, high] = tInterval(d)`

Two-sided 95 percent interval for each paired mean difference.

- **Inputs**  Matrix of paired differences.
- **Outputs**  Lower and upper confidence limits by column.
- **Units**  same units as the differences.
- **Errors**  Local identifiers include rap:DifferenceTable.

## rap.topDownArm

`[reply,moves] = topDownArm(deck,wanted,map)`

Unload the necessary columns, then return buffered boxes in reverse.

- **Inputs**  Carton stack, requested identifiers and optional warehouse map.
- **Outputs**  Heavy recovery response and ordered transfer evidence.
- **Units**  mm for lengths, degrees for joints or yaw and kg for masses.
- **Errors**  Local identifiers include rap:HeavyBalance, rap:HeavyInput.

## rap.tuneSettings

`tuned = tuneSettings(runs)`

Evaluate every group of four with the common baseline and budget.

- **Inputs**  Complete tuning observations.
- **Outputs**  Winning settings from the frozen budget comparison.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Local identifiers include rap:RunTable.

## rap.tuningOrders

`orders = tuningOrders(count)`

Materialize only the requested tuning prefix in memory.

- **Inputs**  Requested count within the tuning partition.
- **Outputs**  Materialized order prefix.
- **Units**  count, mm and kg.
- **Errors**  Local identifiers include rap:ReadTimeout.

## rap.validateBox

`issues = validateBox(box)`

Return all field errors for one v1 record, without coercion.

- **Inputs**  One carton structure.
- **Outputs**  Collected schema and range errors.
- **Units**  mm, kg and probability.
- **Errors**  Inspect the returned issues. No named project error is declared here.

## rap.validateEvent

`issues = validateEvent(event)`

Check the v1 event envelope. Payload semantics are not specified.

- **Inputs**  One event structure.
- **Outputs**  Envelope issues independent of payload interpretation.
- **Units**  seconds and identifiers.
- **Errors**  Inspect the returned issues. No named project error is declared here.

## rap.validateLedger

`issues = validateLedger(ledger)`

Audit the snapshot and its event history without running tasks.

- **Inputs**  Recovery ledger and its history.
- **Outputs**  Snapshot and history discrepancies.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  Inspect the returned issues. Local identifiers include rap:LedgerInvariant.

## rap.validateOrder

`issues = validateOrder(order)`

Return all errors for one v1 order record, without coercion.

- **Inputs**  One order structure.
- **Outputs**  Order and carton field errors.
- **Units**  mm, kg and probability.
- **Errors**  Inspect the returned issues. No named project error is declared here.

## rap.validateScenario

`x = validateScenario(x)`

Validate every reference before constructing the simulation.

- **Inputs**  One explicit scenario record.
- **Outputs**  Checked scenario ready for conversion.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:ScenarioFormat.

## rap.validateWarehouse

`issues = validateWarehouse(W)`

Check one snapshot, including reservations made before pickup.

- **Inputs**  One warehouse snapshot.
- **Outputs**  Custody, reservation and resource inconsistencies.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Inspect the returned issues. Local identifiers include rap:WarehouseState.

## rap.vehicleClearance

`[best,close] = vehicleClearance(p,pose)`

Exact planar oriented rectangle distance at every sample.

- **Inputs**  Vehicle geometry and sampled planar poses.
- **Outputs**  Minimum and close-approach rows with identities and poses.
- **Units**  metres, radians and gaps in mm.
- **Errors**  Local identifiers include rap:ExecutionGeometry.

## rap.vehicleProfile

`[ticks,area] = vehicleProfile(distance,vmax,delta,cap,limited,hz)`

Shortest integer sample horizon for a bounded rest-to-rest leg.

- **Inputs**  Distance, speed, per-tick change, cap, limiting flag and frequency.
- **Outputs**  Travel horizon and integrated speed-knot total.
- **Units**  metres, mm per second, Hz and ticks.
- **Errors**  No named project error is declared here.

## rap.vehicleStep

`v = vehicleStep(c)`

One sampled vehicle. Column 8 is unwrapped yaw in quarter turns.

- **Inputs**  Current controller and motion commands.
- **Outputs**  Advanced position, turn and handling channels.
- **Units**  metres, quarter turns and ticks.
- **Errors**  No named project error is declared here.

## rap.vehicleTiming

`p = vehicleTiming()`

Fixed E7 assumptions. Distances in metres and clocks in seconds.

- **Inputs**  No arguments.
- **Outputs**  Discrete execution periods, dimensions and limits.
- **Units**  metres, seconds and motion limits.
- **Errors**  No named project error is declared here.

## rap.warehouseArm

`[reply,proof] = warehouseArm(deck,wanted)`

Execute a single-deck station in isolation and count actions.

- **Inputs**  Single pallet and requested carton keys.
- **Outputs**  Recovery reply and audit evidence.
- **Units**  mm for lengths, kg for masses and seconds for elapsed time.
- **Errors**  No named project error is declared here.

## rap.warehouseEvent

`W = warehouseEvent(W,timeS,kind,boxId,palletId,robotId)`

Allocate IDs on insertion, independently of completion time.

- **Inputs**  Warehouse, time, action kind and carton, pallet and robot keys.
- **Outputs**  Warehouse with a newly numbered queued event.
- **Units**  model seconds and identifiers.
- **Errors**  No named project error is declared here.

## rap.warehouseInput

`[W,code] = warehouseInput(job,folder)`

Four artificial warehouses and three archived log-only sources.

- **Inputs**  Matched job name and isolated history directory.
- **Outputs**  Synthetic warehouse or verified replay input with source index.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:ExecutionInput.

## rap.warehouseLoop

`[history,seconds] = warehouseLoop(z)`

Independent clock host for the exact same sampled transitions.

- **Inputs**  Compiled discrete warehouse instructions.
- **Outputs**  Controller sample matrix and wall duration.
- **Units**  ticks, metres and seconds.
- **Errors**  Local identifiers include rap:ExecutionTimeout.

## rap.warehouseMap

`map = warehouseMap(layout)`

One-based [column row] pairs, masks indexed by (row,column).

- **Inputs**  Optional layout name.
- **Outputs**  Resource positions, route masks and service times.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WarehouseInput.

## rap.warehousePermit

`packet = warehousePermit(book,S,P)`

Issue disjoint grants from dated completion counters only.

- **Inputs**  Operation table, dated actor states and actor parameters.
- **Outputs**  Disjoint grants with target information.
- **Units**  ticks and operation indices.
- **Errors**  No named project error is declared here.

## rap.warehousePlan

`plan = warehousePlan(order)`

Apply the two frozen five-way comparisons to the accepted boxes.

- **Inputs**  Order containing accepted cartons.
- **Outputs**  Selected packing after the two frozen comparisons.
- **Units**  carton or pallet counts and expected moves for cost.
- **Errors**  Local identifiers include rap:ScenarioPlan.

## rap.warehouseReport

`r = warehouseReport(W)`

Return completion times and resource use without input geometry.

- **Inputs**  Terminal warehouse.
- **Outputs**  Service milestones, utilization and outcomes.
- **Units**  counts, fractions and seconds.
- **Errors**  No named project error is declared here.

## rap.warehouseSample

`row = warehouseSample(state,n)`

Keep every live field except the common clock, logged separately.

- **Inputs**  Controller state and actor count.
- **Outputs**  Flattened observation without the common clock.
- **Units**  ticks, metres and encoded angles.
- **Errors**  No named project error is declared here.

## rap.warehouseScene

`S = warehouseScene(W,times)`

Sample completed two-arm histories after all same-second decisions. The [island inventory optimization](../scene_profile.md) is local to a single call. Time-dependent fields are recomputed at every requested second.

- **Inputs**  Completed history and desired display times.
- **Outputs**  Post-decision scene snapshots in request order.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:SceneInput.

## rap.weakCase

`result = weakCase(s,i)`

Execute the exception-free reference and its one scheduled challenge.

- **Inputs**  Validated challenge and attempt index.
- **Outputs**  Reference, challenge and severity evidence.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.weakChildren

`list = weakChildren(s)`

Same candidate order as v44 reduce_stall.candidates on explicit rows.

- **Inputs**  Explicit scenario.
- **Outputs**  Ordered candidates for deletion or simplification.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  Local identifiers include rap:WeakReduction.

## rap.weakFamilies

`names = weakFamilies(s,t)`

Incident families introduced by the observed checkpoint.

- **Inputs**  Scenario and observation time.
- **Outputs**  Joined labels for incidents introduced by then.
- **Units**  model seconds and text.
- **Errors**  No named project error is declared here.

## rap.weakFreeze

`s = weakFreeze(s,index)`

Hold arrival times, dimensions and risk ordinals during deletion.

- **Inputs**  Scenario and rank index.
- **Outputs**  Scenario with timing and risk ordinals fixed.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.weakGrade

`g = weakGrade(a,b,s)`

Evidence only. Within each severity the first check has priority.

- **Inputs**  Challenge metrics, reference metrics and input scenario.
- **Outputs**  Severity, triggering check and paired timing evidence.
- **Units**  ordinal severity and seconds.
- **Errors**  No named project error is declared here.

## rap.weakInput

`[in,opts,plan,choices,extra] = weakInput(s,i,reference)`

Convert only physical fields to an island warehouse and incident script.

- **Inputs**  Scenario, attempt and reference flag.
- **Outputs**  Island inputs, options, requests and side-channel script.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  MATLAB validation or assertion failures can occur.

## rap.weakMetrics

`q = weakMetrics(d,problem)`

Classify audit reports and logged transfers without dispatch.

- **Inputs**  Recorded run and possible failure identifier.
- **Outputs**  Observed severity, timing and physical location.
- **Units**  counts, severity ranks and seconds.
- **Errors**  Local identifiers include rap:WarehouseStalled.

## rap.weakReduce

`[s,path,last,attempts] = weakReduce(s,test)`

First matching deletion to a fixed point, including the last full pass.

- **Inputs**  Initial scenario and failure predicate.
- **Outputs**  Reduced scenario, accepted path, last pass and attempt count.
- **Units**  indices and counts.
- **Errors**  Local identifiers include rap:WeakReduction.

## rap.weakRoster

`names = weakRoster()`

One slot per source in each of sixty rounds. Invalid slots remain.

- **Inputs**  No arguments.
- **Outputs**  Frozen job identifiers including rejected slots.
- **Units**  text labels.
- **Errors**  No named project error is declared here.

## rap.weakRun

`run = weakRun(s,i,reference)`

The controller sees only the exogenous warehouse and script.

- **Inputs**  Scenario, attempt and reference selection.
- **Outputs**  Recorded outcome of the indicated treatment.
- **Units**  grid cells for positions and model seconds for times.
- **Errors**  No named project error is declared here.

## rap.writeFigureData

`writeFigureData(D,folder)`

Emit only plotted values and the three prespecified paired estimates.

- **Inputs**  Plot source data and fresh output directory.
- **Outputs**  No value. Writes displayed observations and paired estimates.
- **Units**  per-series units.
- **Errors**  Local identifiers include rap:FigureOutput.
