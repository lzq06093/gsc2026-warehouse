# Static safety checks at the recall station

The gate checks boxes on one pallet. Calling the gate before committing a move is a project design decision. The station can record a failed physical placement for recovery tests, so a successful state transition alone gives no evidence of stability.

The [automatic recall loop](recall_run.md) checks Buffer, MakeRoom, Extract and PlaceBack after planning and before logging completion. A refusal hands off the first ordinary offer. Shift changes only physical storage. Return immediately follows Extract and has no separate gate query.

## Calling the gate

Start with a consistent [station ledger](recall_model.md). Choose an enabled automatic operation, provide a pose for PlaceBack and submit the completion payload to `rap.safetyGate(ledger,task)`. Use a scalar struct with exactly these six fields.

| Field | Required value |
|---|---|
| `kind` | Buffer, MakeRoom, Extract, PlaceBack or Load as a scalar string |
| `actor` | `"system"` |
| `palletId` | Nonblank pallet ID |
| `boxId` | Nonblank box ID, or `string(missing)` for Load |
| `xyzMm` | Finite real double row of length three for PlaceBack, otherwise `NaN(1,3)` |
| `rotationDeg` | Finite real double scalar for PlaceBack, otherwise NaN |

For example, this query checks a closed nonempty pallet and leaves the ledger unchanged.

~~~matlab
task = struct('kind',"Load",'actor',"system",'palletId',ledger.pallets(1).palletId, ...
    'boxId',string(missing),'xyzMm',NaN(1,3),'rotationDeg',NaN);
decision = rap.safetyGate(ledger,task);
disp(decision)
~~~

Proceed only after an explicit positive decision and a separate check that the operation is enabled. An exception blocks the operation. The gate neither calls the scheduler nor updates the ledger. The caller supplies the actual outcome to `rap.applyEvent`. Return already has the box in transit, so it goes directly to the event handler.

Input errors take precedence over physical phases.

1. `rap:GateInput` indicates a malformed payload, unsupported task, invalid actor or incorrect pose or placeholders.
2. `rap:UnknownPallet` comes before `rap:UnknownBox`.
3. `rap:IllegalTask` indicates incompatible state or ownership. Buffer or MakeRoom requires an on-deck box on this pallet. Extract also permits a buffered box from this pallet. PlaceBack requires that buffered state. Load requires a nonempty Closed pallet. The event handler additionally checks outstanding recalls and task eligibility.

A finite forbidden rotation is a geometric rotation issue in the after phase.

## One-pallet projection

`rap.palletIssues(ledger,palletId)` uses the current `boxIds` order and builds a temporary single-pallet order and plan. It reads the destination from the boxes and the schema version from `rap.config`. The plan uses the order ID with suffix `-P01`, Closed state and consecutive sequence numbers from one. It copies the recorded mass and height so that incorrect totals remain detectable. The P1 checker `rap.checkPlan` supplies all diagnostics. The projection restores the original pallet ID in the returned messages. An empty deck returns an empty string column, though the Load precondition still forbids loading it.

The checker verifies deck bounds, height, mass, overlap, support, inherited center clearance, insertion order and totals. See the [data model](data_model.md) for the P1 geometry. At least 80% of each elevated footprint must be in contact. Contact exactly at 80% passes the area test. The horizontal center must be inside the inherited support polygon with at least 1e-6 mm clearance. A center on an edge fails.

## Phase order and response

Stop at the first failing phase. Return a scalar with fields `accepted` (logical), `phase`, `issues` (string column) and `reason`, in that order. On success both text scalars are empty strings and the column has zero rows. On refusal the reason is the phase followed by a colon, a space and the issue lines joined with a semicolon and a space.

| Phase | Operations | Check |
|---|---|---|
| before | All four | Audit the original pallet with its saved totals. |
| lift | Buffer, MakeRoom and on-deck Extract | Use rotated horizontal spans and the transitive closure in `rap.blockers`. In deck order report each obstruction as `lift: <upper ID> rests above <target ID>`. |
| after | Buffer, MakeRoom, Extract and PlaceBack | Audit a private copy after removing the lifted box or appending the replacement at its proposed pose. Recompute mass and height. A buffered extraction leaves the deck unchanged. |

Both deck audits return the full issue column of the failing phase. A successful lift cannot deprive another box of support. The implementation still recomputes the after phase to check this invariant.

## Refused loads

Use a SafetyGateRejection payload with `kind="Load"`, the pallet ID, `boxId=string(missing)`, a scalar logical `final` and a nonblank `reason` such as the gate's diagnostic. Load must be available to the system at that instant. A temporary refusal records `rejected`. A final refusal records `handedToHuman`, opens the pallet and sets `needsHuman`. It leaves any other assignment intact. A person can buffer and replace a box, then Release. The system closes the corrected pallet when it regains the station and must query Load again. Discrete replay checks eligibility and the handoff. The ledger stores no earlier replacement coordinates or separate final flag.

## Independent equilibrium calculation

Use `[ok,residual] = rap.forceBalance(placed,weightsKg)` only on non-overlapping layouts. Each real double row is `[x y z dx dy h]` in millimeters after rotation. Dimensions and the matching column of masses in kg must be positive. All numbers must be finite. Malformed inputs raise `rap:PlacementInput`. Empty 0-by-6 and 0-by-1 arrays give true and zero.

The model assumes rigid bodies at rest, a fixed deck and compressive vertical contact with no friction. A bottom face at deck height has its full base as contact. The vertical tolerance is 1e-6 mm. Adjacent boxes require a vertical gap within that tolerance and overlaps strictly larger than it on both horizontal axes. Each contact rectangle contributes four nonnegative corner forces. Any distributed pressure has a resultant within this rectangle, representable as a convex combination of its corners. Internal contact acts equally and oppositely on the two bodies.

Use one vertical force equation and two moment equations per box about its center. Forces are fractions of total weight. Moment arms are offsets in mm divided by 1000. The right side contains normalized masses and zero moments. The base MATLAB solver `lsqnonneg` uses `TolX=1e-13`. A nonpositive exit flag raises `rap:ForceBalance`. The Euclidean norm of the equation error must be at most 1e-7. With no contacts the error is the norm of the normalized load vector.

## Why the rules differ

For a gate-approved layout each center lies in a convex hull of portions of supporting boxes that can transmit load farther down. Split that weight into nonnegative vertical components at the contributing points. Repeat down through the supporting layers to the deck. Superposition of the constructions for all weights satisfies all three equations on every box. Removing a set together with all its direct and indirect blockers leaves every surviving support and its insertion order unchanged.

The converse fails. A counterweight can hold a load in equilibrium until somebody removes it. In example G, removing box 3 produces unstable H. The gate rejects both. Equilibrium alone can also accept a bridge with too little contact or exact balance on an edge.

This is a static simulation. It omits friction, placement impact, vibration in transit, crushing, millimeter-scale pose errors, arm reach and arm collisions. There is no extra margin beyond the stated thresholds. The model does not select new poses or certify equipment for use.
