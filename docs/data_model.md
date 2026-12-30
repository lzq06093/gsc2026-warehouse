# P1 data model v1

## Stage evidence

The record schema stays at v1. S1 checks the environment and runs the contracts, recovery, data, packing, ERC, methods, small-grid, comparison, stage-run, gate-run and recall suites. S2 reads orders from a separately supplied source. S4 and S5 use the tuning prefix with synthetic recall probabilities.

| Location | Contents |
|---|---|
| `out/<stage>/<computeVersion>/<probe>.mat` | A checkpoint with stage, codeVersion, computeVersion, matlabVersion, platform, frameworkVersion, attemptId, name, status, diagnostic, details, checkedJST, seconds, interruptions and halted. A reused checkpoint retains its original codeVersion, frameworkVersion and attemptId. |
| `active.mat` in the same folder | The running attempt, its stage and versions, platform, frameworkVersion, start time and interruption count. Recovery freezes the charge before updating either log. |
| `summary.json` | Current codeVersion, computeVersion, stage, selectionMode (`automatic` or `explicit`), previousStagesComplete, platform, frameworkVersion, matlabVersion, resultZip, status, timing, counts, warnings and per-probe records. An empty probe slot means no result. The first stage has no unfinished predecessor. |
| `session_log.csv` | JST start and end, stage, attempted, reused, remaining, matlab_version, code_version, compute_version, status and seconds. A blank end time denotes interruption. The stage-local log supplies cumulative time across release labels. The global log is under `out/`. |

The computation identifier is bound to the stage revision and dependency digest in [the manifest](../stage_versions.json). The framework has a separate digest used only for provenance. S1 covers the frozen selection and all `.m` and `tests/` files except `codeVersion.m` and `stageRegistry.m`; other stages cover their computation closure and explicitly listed inputs. A different MATLAB version or platform (`computer`) invalidates cached probe results without resetting cumulative time for that computation. An interrupted attempt from another version or platform is charged and its marker removed without reusing its result. Framework version differences alone do not prevent reuse. A summary with a different platform cannot advance automatic stage selection. The Windows launcher stores private run evidence separately. Its development verdict never changes a recorded stage status.

Units are mm, kg and elapsed simulation seconds. Recall values in P1 are **synthetic recall probabilities**. No state transition is executed by this package.

## Constants

`rap.config()` provides a 1200 × 800 mm footprint, maximum height 1500 mm, maximum mass 1000 kg, minimum contact ratio 0.80, 1e-6 mm contact tolerance, and horizontal rotations of 0 or 90 degrees with the top kept up. The origin is a pallet corner. The x axis is the long edge, y the short edge, z points up. Placement feasibility is outside T1.

## Box

`rap.validateBox(box)` accepts one scalar struct and returns a column string array of issues. An empty result indicates a valid representation. All fields below must exist. Missing information is distinct from an absent field. T1 does not impute unknown material properties.

| Field | Representation and validation |
|---|---|
| boxId, orderId, sellerId, productId, lotId | Scalar string. A known ID cannot be blank. Use `string(missing)` for unavailable information. |
| lengthMm, widthMm, heightMm, weightKg | Real finite positive scalar doubles. |
| allowedRotationsDeg | Nonempty double row of distinct allowed horizontal angles, drawn from [0 90]. |
| destination, storageConditions, robotId, palletId | Nonblank scalar string or `string(missing)`. |
| deadlineS, maxLoadKg | Nonnegative finite scalar doubles, or double NaN for unknown. Zero load capacity is a known value. |
| fragile, uprightOnly, valuable | Known values are scalar logicals. For an unknown value use an empty 0-by-0 logical and set the paired marker to true. |
| fragileUnknown, uprightOnlyUnknown, valuableUnknown | Required scalar logicals. Unknown and known false are distinct. |
| recallProbability, isSyntheticRecall | Real finite double in [0,1) and logical true for P1 synthetic recall probabilities. |
| isHighRisk | Required scalar logical. Both true and false are valid. P1 generates this flag together with the synthetic recall probabilities. T1 checks presence and type only. |
| recallState | One of None, Requested, InProgress, Completed, HandedToHuman. |
| state | One box state listed below. |
| positionMm | Real 1-by-3 double [x y z], either all finite or all NaN for unknown. |

The exact field spelling, unknown numeric and logical encodings and string labels are transport conventions for review. They do not establish additional warehouse policy. See `exampleBox` in the test file for a complete record.

## Automatic destinations

`rap.nextStates(state)` returns a string row of allowed automatic destinations. Unknown states raise `rap:InvalidState`. The independent JSON fixture uses source rows and destination columns. It covers every pair, including the diagonal.

| Source | Automatic destinations |
|---|---|
| Received | Stored, InTransit |
| Stored | InTransit |
| InTransit | Staged, Returned |
| Staged | OnPallet, InTransit |
| OnPallet | Buffered, InTransit, Loaded |
| Buffered | OnPallet, InTransit |
| Loaded | Shipped only, including during recall. |
| Held | Unused label retained in the shared catalog. No incoming or outgoing transition. |
| Shipped, Returned | None. Terminal. |

A pallet is identified by its palletId and uses its own state list. `rap.nextStates(state,"pallet",duringRecall)` covers Open → Closed → Loaded → Shipped. Only a true logical recall flag permits the additional Closed → Open transition. The default flag is false. An invalid entity or recall flag raises `rap:InvalidEntity` or `rap:InvalidRecallFlag` respectively.

## Event envelope

`rap.validateEvent(event)` requires a scalar struct with a nonblank string eventId, a real finite nonnegative scalar double timeS, a scalar string type and a payload field. Supported type labels are OrderArrival, BoxArrival, RecallRequest, OrderChange, RobotFailure, RobotRecovery, AisleClosure, AisleReopening, LowBattery, TaskCompletion and SafetyGateRejection.

## Approved definitions and warehouse origin

The following rules were approved on 2026-12-25 JST for P2. P1 implements the post-loading destination change. P2-1 now implements [recall state changes and task selection](recall_model.md), including event sorting, system and human recall transitions, dispatch, pallet updates, safety outcomes and counts. The original P1 record schema, event validator and recall labels remain unchanged. P2-2 adds a [static pallet safety gate](safety_gate.md) and handling of rejected loads. Later P2 work adds arm motion and placement search. P3 adds synthetic warehouse scheduling.

- **Recall after loading.** A vehicle departs on schedule without stopping or unloading. A request for a loaded box moves from Requested to HandedToHuman. After dispatch a person contacts the recipient, and simulated tracking ends. Count these shipments separately from successful recalls. A robot can still retrieve a requested box waiting on a pallet before loading.
- **Simultaneous events.** In descending priority use TaskCompletion, SafetyGateRejection, RobotFailure, AisleClosure, RobotRecovery, AisleReopening, LowBattery, BoxArrival, RecallRequest, OrderChange and OrderArrival. Break ties within a type by ID with a zero-padded six-digit suffix such as `ev-000010`.
- **Recall progress.** None leads to Requested. Requested leads to InProgress or HandedToHuman. InProgress leads to Completed or HandedToHuman. Only a human can complete a handoff. Completion requires Returned, and Completed is terminal. Shipped requests remain HandedToHuman in the simulation. Requests cannot be withdrawn.
- **Position frame.** The P2 ledger adds `positionFrame` for `positionMm`. Unknown uses a NaN position. Pallet uses the same corner and axes as `xyzMm` in section 6.5. On 2026-12-25 JST the user fixed the Warehouse origin at the left floor corner as seen from inbound facing into the building. Positive x runs right along the inbound wall, y into the building and z upward. Warehouse positions use the centre of the bottom face. P2 does not use that frame. See the [warehouse ledger](warehouse_flow.md) for the grid, stops and box positions.

## Order

`rap.validateOrder(order)` is implemented in v07. It returns a column string array of all errors, empty for a valid record, without changing the input or throwing for invalid record representations. The input must be one scalar struct with these required fields.

| Field | Representation and validation |
|---|---|
| `orderId` | Nonblank scalar string; `string(missing)` is rejected. |
| `destination` | Nonblank scalar string or `string(missing)`. |
| `schemaVersion` | Scalar string equal to `rap.config().schemaVersion`, currently `v1`. |
| `boxes` | Nonempty struct row or column. A matrix is rejected. |

Each box must pass `rap.validateBox`. Its errors are prefixed with its linear position, for example `boxes(2).lengthMm: expected positive finite double`. Each box's `orderId` must match the order. Box IDs must be unique; `string(missing)` is an error because uniqueness cannot be checked. Duplicate reports identify the first occurrence, starting with the second occurrence. IDs are compared exactly without trimming or coercion.

If the order's own ID is invalid, report that error without cascading per-box mismatch errors. Absent, blank or incorrectly typed box IDs and order IDs are reported by `validateBox` without duplicate diagnostics. A missing-string box order ID is a mismatch. Extra fields are accepted. No rule requires box and order destinations to match. The reader and grouping functions use a compact representation. S2 materializes only one development order at a time for validation and comparison.

## Mandatory handling of unknown logicals, approved on 2026-12-24

Before any batch calculation, check the matching `fragileUnknown`, `uprightOnlyUnknown` or `valuableUnknown` flag and preserve the original box indices. Direct concatenation with `[boxes.fragile]`, `[boxes.uprightOnly]` or `[boxes.valuable]` is prohibited. Empty logical arrays would disappear and shift the remaining values to the wrong boxes.

## List ordering

The order of `boxStates`, `palletStates`, `recallStates` and `eventTypes` is frozen from v1. Future approved entries may only be appended. The list order does not define event priority.

## Rerun rules

See [computation versions and recovery](computation_versions.md#when-a-rerun-is-required). The session_log.csv columns remain unchanged.

## Compact BED-BPP input

`rap.loadBedBpp(file, expectedBytes)` reads UTF-8 JSON. A missing input or a size mismatch raises `rap:DataFile`. Missing required fields, invalid measurements and inconsistent sequences raise `rap:DataFormat`. Diagnostics identify the order and box key when available. The optional size argument is a byte count. The loader neither prints data nor writes output.

The top-level eight-digit key is the order ID. It stays text, including leading zeros. Identifiers inside properties are never used for order identity. The destination comes from `properties.target`. Each `item_sequence` key must match its positive integer sequence in 1 through the order's box count. Article and target must be nonblank text. Each dimension and weight must be a positive finite real number.

| Field | Shape | Meaning |
|---|---|---|
| orderId, destination | N by 1 string | N orders, ascending by ID |
| boxCount, firstBox | N by 1 double | Number of boxes and one-based starting row |
| articles | K by 1 string | K distinct article names, sorted |
| articleIndex | M by 1 double | One-based article index for each of M boxes |
| dimensionsMm | M by 3 double | Length, width, height in millimetres, retaining original orientation |
| weightKg | M by 1 double | Box mass in kilograms |

The loader sizes the columns before filling them. The row for a box is `firstBox(i) + sequence - 1`. The compact output has no per-box structures.

## Order selection

`counts.destination` counts exact destination matches. `counts.eligible` also requires 10 through 90 boxes and a valid individual fit for every box. Horizontal rotation is allowed. The longer side, shorter side, height and weight limits come from `rap.config()` and are inclusive. No additional tolerance is applied.

Within each box count, compare each order's sorted multiset of (longer side, shorter side, height) triples at full numeric precision. Retain the lowest ID per multiset. A weight or article change cannot distinguish otherwise identical eligible orders. `counts.unique` is the length of the ascending column `uniqueIds`.

The permutation uses seed 20261230 with 1,000 discarded outputs. Allocate shuffled ranks 1 through 50 to `tuning`, 51 through 250 to `gate1` and 251 through 750 to `final` by default. Each group has only `orderId` and `shuffledIndex` columns. Indices are one-based positions after shuffling. A shortfall raises `rap:TooFewOrders` with the required and available counts. No final group contents are returned or summarized.

## Synthetic recall probabilities

All P1 rates are **synthetic recall probabilities**. Use that label on subsequent charts. For an order of n boxes, choose the first k positions of the seeded permutation, where k is the larger of 1 and floor((15n + 50)/100). The low rate is the target mean times n divided by (n + 19k). The high rate is 20 times the low rate. Both outputs follow box sequence order. Each assigned value must be strictly between zero and one and the absolute mean error must be at most 1e-12.

`rap.makeOrder` requires exactly one matching order ID. The seed is 100000 plus the one-based shuffled rank. Each box ID appends a hyphen and the zero-padded three-digit sequence to the original ID. Boxes form a row in sequence order. Article names become product IDs. Dimensions and mass retain input order and units. Rotations come from the shared configuration. Each box starts in Received with recall state None and unknown position. Missing identifiers and storage conditions use missing strings. Deadline and maximum load use NaN. All three material flags use empty logicals with true unknown markers.

## S2 evidence

Before launching any data-dependent stage, Python checks all 10,003 order lengths. Their mean must round to 43 boxes and their sample standard deviation (denominator n minus one) to 14. Positive halves round upward. These checks run in the launcher before MATLAB starts. The MATLAB S2 records below are unchanged.

Each probe records `readSeconds` for its independent load. Neither checkpoint stores compact columns, materialized boxes or individual synthetic recall probabilities.

| Probe | Fields |
|---|---|
| data | `orderCount`, `boxCount`, `articleCount`, `dimensionCount` (original dimension order), `minBoxCount`, `maxBoxCount`, `rollcontainerCount`, `euroPalletCount`, `eligibleCount`, `uniqueCount` |
| data | `uniqueIds` in ascending order and `tuningIds`, `gate1Ids`, `finalIds` in shuffled order |
| recall | `checkedOrders`, `checkedBoxes`, `maxMeanError` for tuning and gate1 only |
| recall | `highRiskCounts` and `highRiskSequenceSums`, each a 250-by-1 vector indexed by shuffled rank |

For each of the first 250 orders, validate the entire record, check its mean against 0.03 and compare a second generation with `isequaln`. The final group is restricted to its ID list. The external JSON is excluded from the code digest and from both archives. The local launcher checks its SHA-256 before and after a run.

## Numeric packing geometry

The v10 functions share a temporary geometric representation. The planner writes its results into the separate section 6.5 records. These calls leave the order and box records unchanged.

- `placed` contains m rows of `[x y z dx dy h]` in mm. The first three coordinates give the bottom corner nearest the pallet origin. The last three give the horizontal spans after rotation and the height. Start with `zeros(0,6)`.
- All numeric inputs are finite real doubles. Dimensions and the incoming weight must be positive. The existing load must be nonnegative. Invalid inputs raise `rap:PlacementInput`. The caller supplies a consistent existing stack. Neither function checks for conflicts between previously placed boxes.
- `rap.candidates(placed,sizeMm,rotationsDeg,loadKg,weightKg)` takes a row of original length, width and height, a nonempty row of distinct allowed horizontal angles, and two scalar masses in kg. It returns K rows of `[x y z dx dy h rotationDeg]` ordered by ascending top height, z, x+y, x and angle. The empty result is `zeros(0,7)`. A square with both angles allowed uses zero degrees.
- `[polygon,ratio,ok] = rap.supportPolygon(placed,polygons,box)` takes a matching m-by-1 cell column of inherited support polygons and one 1-by-6 proposed box. Keep each polygon paired with its row when reordering. Start with `cell(0,1)`.
- Each polygon is a k-by-2 matrix of x,y coordinates in the same frame. Vertices run counterclockwise from the lexicographically smallest pair, with no closing duplicate or collinear intermediate point. A degenerate hull gives `zeros(0,2)` and a false verdict. The ratio is a scalar fraction of actual contact area. Preserve the polygon and ratio even when the center fails.

The deck supports the entire base. Above it, both horizontal overlaps must exceed the configured tolerance and the absolute vertical gap must be at most that tolerance. For a lower box already classified as contacting the candidate, intersect its inherited support polygon with the new footprint including the boundary. Retain even a single edge or a single point in the convex hull input. Compare the contact fraction directly with the configured minimum. The center must be inside the inherited hull with at least the configured clearance from every edge. See the [review guide](history/review_v20.md) for the independent audit.

Instruction 06 section 9 originally requested a 1 mm grid check for support. Since v10 the independent reference has used exact rational arithmetic. A subsequent 1 mm grid review agreed on all 90 cases.

## Placement and pallet records

Section 6.5 was approved on 2026-12-25 JST. P1 keeps the box ledger unchanged. Its `positionMm` and `palletId` remain unknown. Planned coordinates use the pallet frame only. They describe a proposed loading operation.

`rap.packOrder(order,sequence)` returns a scalar structure with fields `placements` and `pallets` in that order. The input sequence is a permutation of all one-based indices in `order.boxes`. The planner validates the order first. Invalid orders raise `rap:InvalidOrder`, invalid permutations raise `rap:LoadingOrder` and an individual box that cannot fit an empty pallet raises `rap:BoxTooLarge` with its ID.

### One placement per box

`placements` is a 1-by-n struct row grouped by pallet, then by loading sequence within that pallet.

| Field | Meaning |
|---|---|
| `boxId` | Scalar string identifying a box in this order. |
| `palletId` | Scalar string identifying its assigned pallet. |
| `sequence` | One-based position on this pallet, stored as a scalar double. Each pallet starts at 1. |
| `xyzMm` | Double row [x y z] at the nearest bottom corner. The origin is a deck corner, x runs along the 1200 mm edge, y along the 800 mm edge and z upward from deck level zero. |
| `rotationDeg` | Scalar double. At 0 degrees length runs along x. At 90 degrees length runs along y. Use only an angle allowed for this box. |

Derive each rotated span from the angle and the original dimensions. There is no second copy of the rotated dimensions.

### One record per pallet

`pallets` is a 1-by-k struct row in pallet order.

| Field | Meaning |
|---|---|
| `palletId` | Scalar string formed from the order ID and a consecutive suffix starting at `-P01`, for example `90000001-P01`. |
| `orderId` | Scalar string. Every box on the pallet belongs to this order. |
| `state` | The four states are Open, Closed, Loaded and Shipped. Completed plans use the scalar string `"Closed"`. |
| `boxIds` | 1-by-m string row in actual loading order. |
| `totalWeightKg` | Scalar double, the sum of box masses in loading order, excluding pallet tare. |
| `topMm` | Scalar double, the maximum box top elevation above the deck in mm. |

The checker independently accumulates the mass and recomputes the maximum elevation. It compares saved totals within 1e-9 kg and 1e-6 mm, respectively. The actual weight and height limits remain inclusive without extra slack. See the [diagnostic order](history/review_v20.md#diagnostic-order).

## Expected restacking cost

All values of p in this model are **synthetic recall probabilities**. Each restacking move costs one unit. A box recalled itself does not incur a restacking charge.

### Direction of the blocker matrix

`D = rap.blockers(placed)` returns an m-by-m logical matrix, including the 0-by-0 empty case. Row i is the box being lifted. Column j is a box that must first be moved. Thus `D(i,j)` means i belongs to the lower set D(j). This direction is independent of input row order.

For a direct edge, the bottom of j is at or above the top of i within the configured vertical tolerance, and the overlap on each horizontal axis exceeds that tolerance. An intervening gap still obstructs vertical removal. Transitive closure adds indirect edges. Each lower box occurs at most once in a column, including when several paths lead to it.

### Cost on a pallet and across a plan

`[total,each] = rap.erc(D,p)` takes a column of m finite values in [0,1). A malformed matrix or incompatible risk input raises `rap:RiskInput`. For each column j, use

~~~text
each(j) = (1 - p(j)) * (1 - product over i with D(i,j) of (1 - p(i)))
total   = sum over j of each(j)
~~~

Start each product at 1 and multiply one factor at a time in ascending order of p(i). An empty lower set costs zero. `each` is an m-by-1 column. `[total,perPallet] = rap.planErc(order,plan)` calls `rap.checkPlan` before any cost calculation. Any issue raises `rap:InvalidPlan`. On success it rebuilds rotated dimensions by box ID, evaluates each pallet independently, and returns a 1-by-k row in pallet order and its sum.

### Candidate scores

`[ranked,deltaErc,mixed,score] = rap.rankCandidates(rows,placed,D,risk,own,weights)` takes the candidate rows, the existing stack and its blocker matrix. Each of the m rows of `risk` and the single row of `own` contains a synthetic recall value and a 0 or 1 high-risk flag. The two columns correspond to `recallProbability` and `isHighRisk`.

The lower set of the incoming box is the union of all directly obstructed lower boxes and their ancestors. A top-down addition leaves previous charges unchanged. The increment is the new box's own charge. Count one mixed pair for each member of this set whose flag differs from the incoming flag.

~~~text
weights = [lambda mu]
score   = ((z + h) + lambda * deltaErc) + mu * mixed
~~~

Both weights are finite nonnegative values in mm, supplied as a 1-by-2 row. Invalid weights raise `rap:ScoreWeights`. Sort ascending by score, z, x+y, x, then rotation angle. The three numeric output columns follow the reordered rows. Use the first candidate that passes the inherited support test. An omitted weight argument to either packing function is equivalent to `[0 0]`. The records in section 6.5 retain their existing fields.

## Loading and method settings

### Loading order

`sequence = rap.boxOrder(order,theta)` returns a 1-by-n double row of one-based indices into `order.boxes`. Validate the order first. An invalid order raises `rap:InvalidOrder`. A share outside [0,1] or a nonfinite, nonreal or nonscalar share raises `rap:PostponeShare`.

Sort by decreasing footprint area (`lengthMm * widthMm`), decreasing height, then ascending `boxId`. Treat IDs as strings. Let k be the number of boxes whose `isHighRisk` flag is true. Use the flag directly, without deriving a threshold from the synthetic recall probabilities.

When theta or k is zero, move no boxes. Otherwise move the first `max(1,floor(theta*k + 0.5))` high-risk boxes in the sorted list to its end. Halfway values round upward. Preserve the relative order of both the retained group and the postponed group. B1 and M1R use this same rule.

### Catalog

`rap.methodConfigs()` returns a 1-by-33 struct row. Its fields in order are `configId`, `method` (scalar strings), `theta`, `lambdaMm` and `muMm` (scalar doubles). Read each list left to right in suffix order. A single value applies to every row of its group.

| configId | method | theta | lambdaMm | muMm |
|---|---|---|---|---|
| B0 | B0 | 0 | 0 | 0 |
| B1-1 through B1-8 | B1 | 1/8, 2/8, 3/8, 4/8, 5/8, 6/8, 7/8, 8/8 | 0 | 0 |
| B2-1 through B2-8 | B2 | 0 | 0 | 10, 25, 50, 75, 100, 150, 200, 400 |
| M1-1 through M1-8 | M1 | 0 | 100, 200, 350, 500, 750, 1000, 1500, 2000 | 0 |
| M1R-1 through M1R-8 | M1R | 0, 0, 0.5, 0.5, 0.5, 1, 1, 1 | 500, 2000, 500, 1000, 2000, 500, 1000, 2000 | 0 |

M1R-1 shares numeric values with M1-4. M1R-2 shares them with M1-8. Keep all four IDs. A caller can supply other legal numeric combinations. The two labels must be nonblank strings, theta must be in [0,1], and both weights must be nonnegative. All three numbers must be real finite scalar doubles. Missing fields, invalid types and invalid values raise `rap:MethodConfig`.

### One run

`[plan,result] = rap.runConfig(order,config)` derives the loading order with `rap.boxOrder`, calls `rap.packOrder` with [lambdaMm muMm] and audits the plan with `rap.checkPlan`. The separate plan keeps the section 6.5 fields. The scalar result contains the following fields in order.

| Field | Meaning |
|---|---|
| `orderId` | Original order ID, scalar string |
| `configId` | Supplied setting ID, scalar string |
| `boxCount` | Number of boxes in the input order |
| `palletCount` | Number of pallet records in the plan |
| `erc` | Total from `rap.planErc` for a clean audit, otherwise NaN |
| `issueCount` | Number of diagnostic messages returned by `rap.checkPlan` |

A nonzero issue count preserves the plan and skips cost evaluation. Invalid inputs and individually unplaceable boxes still raise their specified errors. Timings are kept outside the result.

## Small-grid lower bound

The single-pallet grid has three by two horizontal cells of 400 mm per side and five 300 mm layers. The model requires the configured 80% contact fraction and omits the inherited support polygon. Its minimum is a **lower bound** on stable single-pallet cost on this grid. A minimizing placement may fail the center test. Equality with the bound is not a requirement for M1R.

### Binary model

The input contains one to six boxes. Enumerate all in-bounds poses using only allowed angles, merging identical orientations of a square. Use three families of binary variables.

| Variable | Meaning and conditions |
|---|---|
| x(j,q) | Select pose q of box j. Each box selects exactly one pose. Each of the 30 volume cells can belong to at most one selected pose. |
| y(i,j) | Box i must lift through j, directly or indirectly. For a shared column and a horizontal cut separating i below j, force y(i,j) to one. A gap does not remove the edge. Enforce y(i,k) >= y(i,j) + y(j,k) - 1 for distinct indices. |
| w(j,S) | Select lower set S from all subsets of the other boxes. Select exactly one S per box j. For every i distinct from j, y(i,j) equals the sum of w(j,S) over S containing i. |

Deck poses have full contact. Otherwise require at least `ceil(0.80 * areaInCells)` footprint cells to be covered by tops at the same elevation. On this grid areas 1, 2, 3 and 4 require every cell. A six-cell footprint requires five. A single-pallet mass above 1000 kg is infeasible.

For each j and S precompute the coefficient from the synthetic recall probabilities. Minimize

~~~text
sum over j,S of w(j,S) * (1 - p(j)) * (1 - product over i in S of (1 - p(i)))
~~~

All logic uses the grid defined above. The model also enforces vertical precedence of related boxes, opposite-direction exclusion, a direction for each shared column and the equivalence of deck placement and an empty lower set. Reflecting both horizontal axes independently permits the first box center to lie in the lower-left quadrant without changing any attainable cost. Each additional condition preserves the minimum.

### Solver result

`exact = rap.smallExact(order,maxSeconds)` uses a finite positive solver limit of 30 seconds by default. Invalid orders, counts, dimensions or limits raise `rap:SmallExactInput`. The result is a scalar struct in the following field order.

| Field | Meaning |
|---|---|
| status | `"optimal"` for exit flag 1, `"infeasible"` for -2 or a failed capacity precheck, `"timeout"` for 0 or 2 |
| erc | ERC recomputed from recovered placements, or NaN without an optimum |
| placed | n-by-6 double rows [x y z dx dy h] in mm, indexed by input box, or 0-by-6 |
| rotationsDeg | n-by-1 double angles in input order, or 0-by-1 |
| seconds | Elapsed time of the solver call, excluding model construction and comparison |
| variableCount | Number of binary variables |
| constraintCount | Number of inequality and equality rows, excluding simple variable bounds |

The two counts and seconds are zero when an overweight order or lack of an individual pose proves infeasibility before model construction. The solver uses zero relative gap, 1e-9 absolute gap and 1e-9 constraint tolerance. Unexpected exit flags raise `rap:ExactSolver`. Round the selected binary solution and recheck the model, pose count, allowed spans, bounds, collisions and physical contact. Recompute the objective using `rap.blockers` and `rap.erc`. A failed check or disagreement above 1e-6 raises `rap:ExactSolver`. A time-limited incumbent is never reported as an optimum.

### Single-pallet comparison

`row = rap.compareSmall(order,maxSeconds)` considers B0 followed by M1R-1 through M1R-8. Keep only audited single-pallet plans. The smallest ERC wins and the earlier setting wins a tie. The optional second output is the original solver result for the same call.

| Field | Meaning |
|---|---|
| orderId | Input order ID |
| boxCount | Number of input boxes |
| status | Status returned by the grid solver |
| exactErc | Grid lower bound when optimal, otherwise NaN |
| configId | Winning single-pallet configuration ID, or the empty string |
| methodErc | Winning ERC, or NaN without an eligible plan |
| gap | methodErc minus exactErc, or NaN if either value is unavailable |

A gap below -1e-6 raises `rap:ExactBound`. Report absolute gaps within 1e-6 as zero. Keep solver status and method availability separate.

## Tuning and paired comparisons

The v15 calculations consume in-memory tables. They operate on synthetic recall probabilities in this release. Instruction 06 sections 6 and 7 define the tuning and comparison design. The seven numbered conventions below come from the **v15 task brief** and have no separate approval under instruction 06.

### Settings and input tables

`rap.gateSettings()` returns a scalar struct containing `tieTolerance = 1e-9`, `resamples = 10000`, `bootstrapSeed = 20270108` and `maxOverLimitShare = 0.02`. Passing a run table to this function also validates it. The share is available for later review. The comparison does not make a gate decision.

`runs` is a scalar struct with the following fields in this order. Each row represents one order. Each column represents one configuration. IDs are unique, nonblank and present. The first column is always B0.

| Field | Required value |
|---|---|
| `orderId` | n-by-1 string, n positive |
| `configId` | 1-by-m string, m positive |
| `pallets` | n-by-m positive integers |
| `erc` | n-by-m finite nonnegative costs |

Table errors raise `rap:RunTable`. In particular a NaN from an audited plan with issues invalidates the table. Tuning requires the entire catalog in its specified order. Comparison requires B0 and all 16 distinct selected IDs. The comparison locates those columns by ID and ignores additional columns after table validation.

### Selection and tuning

`[column,over] = rap.pickPlan(pallets,erc,limit)` takes matching count and cost matrices and one limit per row. It returns one-based column numbers and a logical column marking budget overruns. Within the limit, first minimize ERC, then pallet count, then column position. If no plan fits, restrict the candidates to the smallest pallet count and flag the order as over budget.

`tuned = rap.tuneSettings(runs)` enumerates all 70 groups in the order of `nchoosek(1:8,4)` for each family. B0 precedes the four members of every group. Average the selected plan costs across all orders. The scalar output contains `simpleRule` (B1 or B2) and `choices`, a 1-by-4 struct row in B1, B2, M1, M1R order.

| Choice field | Meaning |
|---|---|
| `method` | Family label |
| `configIds` | 1-by-4 string row of selected IDs, excluding B0 |
| `meanErc` | Actual mean of the selected group |
| `tiedCount` | Number of tied groups, including the selected group |
| `allMeans` | 70-by-1 double column in combination order |

### Seven conventions specified by the v15 brief

1. Treat ERC values within 1e-9 of the actual minimum as tied. Compare each value to that minimum to avoid chaining approximate equalities.
2. When no plan fits, minimize ERC among the plans with the fewest pallets, then take the first tied column.
3. Tune all four families with the same order-specific limit of B0 pallet count plus one.
4. Count all group means within 1e-9 of the smallest mean as tied. Take the first such group in combination order.
5. Select B1 when the selected B1 and B2 means tie within 1e-9. Otherwise select the lower mean.
6. After the 1000-word warm-up, map each successive word z to the one-based index `floor(n*z/4294967088)+1`. Consume n words for one resample before advancing to the next.
7. In the sorted list of 10,000 resampled means, average ranks 250 and 251 for the lower endpoint and ranks 9750 and 9751 for the upper endpoint. Ranks are one-based.

### Paired comparison

`result = rap.comparePlans(runs,tuned)` returns a 1-by-4 struct row ordered loose-M1R, loose-M1, tight-M1R, tight-M1. For each order, let N0 be its B0 pallet count. Choose the simple plan under N0+1 for loose and N0 for tight. Give each proposal the actual simple count Ns as its limit. Apply the same five-plan selection rule at both steps. Keep over-limit orders in the means and intervals and count them separately.

Each result contains these fields in order.

| Fields | Meaning |
|---|---|
| `budget`, `proposal`, `simpleRule`, `orderCount` | Budget name, proposal, tuned simple family and sample size |
| `simpleMeanErc`, `proposalMeanErc`, `meanDifference` | Two average costs and the mean of proposal minus simple ERC |
| `bootstrapLow`, `bootstrapHigh`, `tLow`, `tHigh` | Lower and upper 95% endpoints for the paired differences |
| `overLimitCount`, `orders` | Count of proposal overruns and a scalar struct containing the individual decisions |

The n-by-1 columns of `orders` in order are `orderId`, `simpleConfigId`, `simplePallets`, `simpleErc`, `proposalConfigId`, `proposalPallets`, `proposalErc`, `difference` and logical `overLimit`. A negative difference favors the proposal. M1 remains a reference comparison.

### Intervals

`[low,high] = rap.bootstrapMean(d)` and `[low,high] = rap.tInterval(d)` take a finite real n-by-k numeric matrix with n at least two and k positive. Return two 1-by-k rows. Invalid differences raise `rap:DifferenceTable`.

The paired bootstrap uses a local MRG32k3a stream with seed 20270108 and a 1000-word warm-up. Resample whole orders with replacement. The four columns share one index matrix. The optional third output exposes the generated words and indices for reproducibility checks. The reference t interval uses the sample standard deviation with denominator n-1. With `x = betaincinv(0.05,(n-1)/2,0.5)`, use `sqrt((n-1)*(1-x)/x)` times the sample standard deviation divided by the square root of n as the half-width. Constant columns have zero width.

## Timing, tuning and frozen settings

The v16 registry is S1, S2, S4, S5 in that order. S1 includes the full suite assigned to S3 in instruction 06. The existing B1 and M1R postponement rule `max(1, floor(theta*k+0.5))` for positive theta and positive high-risk count k was approved by the user on 2026-12-25 JST before real tuning. The reviewed v16 selection is frozen.

### Order-level functions

- `rap.tuningOrders(count)` returns a 1-by-count row for integer counts 1 through 50. Read the same size-checked input as S2, split with `rap.splitOrders` and use the requested prefix of `groups.tuning`. Construct each order with `rap.makeOrder`, its shuffled index and mean 0.03. Retain the compact input and requested orders in memory for the MATLAB session. Never serialize an order cache.
- `row = rap.runSettings(order,configs)` preserves configuration order. Its scalar fields in order are `orderId`, `boxCount`, `highRiskCount` and `highRiskSequenceSum` (sum of one-based positions of flagged boxes). The next five fields are 1-by-m rows in order, `configId`, `pallets`, `erc`, `issueCounts` and `seconds`. Each setting is evaluated once.
- `runs = rap.collectRuns(rows)` preserves order and assembles the [v15 run table](#tuning-and-paired-comparisons). It checks row consistency and calls `rap.gateSettings`. Duplicate orders, different settings, nonfinite measurements and nonzero issue counts raise `rap:RunTable`.

### Stages and evidence

`rap.stageS4()` and `rap.stageS5()` each specify a 600-second session and 120-second reserve. Their cumulative limits are 1,800 and 7,200 seconds respectively. The probes `rap.probeS4(name,folder,source)` and `rap.probeS5(name,folder,source)` default to `@rap.tuningOrders`. Tests supply synthetic orders instead. Any setting with issues fails its order. In S5 the issue diagnostic gives only the affected count.

S4 names the first ten tuning orders `o01` through `o10`. The source timer includes initial reading, grouping and materialization as well as subsequent cache access. Sum `readSeconds` over the ten checks. For mean measured seconds t, `judge_s4` reports t, the maximum, estimated S5 seconds `1650*t + sum(readSeconds)` and estimated S5 plus S6 hours `5050*t/3600`. The decision is `proceed` if t is at most 3, `review_speed_once` if t exceeds 3 but is at most 6, and `stop` above 6. This is a report only.

S5 checkpoints `o01` through `o50` hold the full rows for all 33 settings. Recovery in the same folder reuses compatible completed orders. The final `tune` probe reads all 50 named records from that folder. Each must have passed for S5 with the current computation version, MATLAB version and platform. Missing or incompatible records fail the probe. It passes the collected table to `rap.tuneSettings` and returns `simpleRule` and `choices` as defined above.

For both stages the launcher applies S2 input checks before staging and verifies the input again afterwards. Independent Python checks require fresh results in order, exact field sets and configuration IDs, matching identities and risk summaries, positive measured times and zero issues. S5 requires positive integer pallet counts and finite nonnegative ERC. `judge_s5` recomputes the choices with `reference_compare.tune`, including the first tied group, every tie count, all group means and the simple rule. Mean tolerance is 1e-9.

### Seven conventions specified by the v16 task brief

The following seven decisions come from the **v16 task brief**. Instruction 06 leaves them open.

1. Time only the call to `rap.runConfig`, including sequencing, packing, checks and ERC.
2. Measure all 33 settings per order in S4 and average all 330 calls.
3. Run one additional untimed B0 warm-up before measuring each S4 order.
4. Exclude `pallets` and `erc` from S4 results and logs. S4 details keep the other seven row fields and append `readSeconds`.
5. Flag possible continuation if the estimated S5 duration exceeds 400 seconds.
6. Use exactly the ordered `config/frozen_p1.json` schema in the table below.
7. Refuse to overwrite different settings, even with `--write`. Identical input yields identical bytes.

| Fields in file order | Value or source |
|---|---|
| `schema` | `"frozen_p1/1"` |
| `codeVersion`, `codeZipSha256`, `computeVersion`, `matlabVersion`, `platform` | Verified S5 run record |
| `resultBundleSha256`, `dataSha256` | SHA-256 of the entire result bundle and original input |
| `orderCount`, `orderIdsSha256` | 50 and the `reference_orders.ids_digest` of the ordered IDs, without the IDs themselves |
| `meanRecallRate`, `recallLabel` | 0.03 and `"synthetic recall probabilities"` |
| `palletLimit` | `"B0 pallets + 1"` |
| `simpleRule` | `"B1"` or `"B2"` |
| `methods` | B1, B2, M1, M1R in order. Each entry contains `method`, `configIds`, `meanErc` and `tiedCount` in order. |

`tools/freeze_p1.py` verifies the bundle checksums and run record, requires a successful local development verdict and rechecks the S5 evidence against the independent input reference. Its default mode compares any existing file without writing.

## Gate evidence and reports

The registry contains S1, S2, S4, S5 and S6 in that order. The provisional gate results use the frozen v16 selection. Preserve these outcomes and do not change methods and reassess them on these same orders.

### S6 computation

- `[tuned,configs] = rap.frozenSettings(file)` defaults to `config/frozen_p1.json`. The scalar `tuned` holds `simpleRule` and a 1-by-4 `choices` row with only `method` and `configIds`. The 1-by-17 catalog row starts with B0 and then contains four settings each for B1, B2, M1 and M1R in that order.
- `rap.gateOrders(count)` uses the same compact in-memory read and split as the tuning reader. It materializes a 1-by-count prefix from `groups.gate1` for integer counts 1 through 200. Use shuffled ranks 51 through 250, inclusive, and mean 0.03. The recall probabilities are synthetic.
- `rap.checkpointRows(folder,stage,jobs)` reads the named MAT records in the requested order. Check the job name, stage, passed status, current computation version, MATLAB version, platform and scalar details. Missing or incompatible records prevent comparison.
- `rap.probeS6(name,folder,source,settings)` defaults to the gate reader and frozen selection. Tests inject synthetic orders and may supply a different settings function. Jobs `o001` through `o200` retain the nine fields from `rap.runSettings` with 17 entries per measurement vector. Nonzero issue counts fail the job. The last job, `compare`, checks all 200 rows, uses `rap.collectRuns` and checks the frozen column order. Its only details field is `comparisons`, the full result of `rap.comparePlans`. There is no further tuning.

### Evidence before decision

The launcher independently reproduces the selected IDs and risk summaries for ranks 51 through 250. It requires 201 fresh, ordered, passed checks and the exact field sets. All 3,400 times must be positive, counts positive integers, ERC finite and nonnegative, and issue counts zero. Recalculate all four comparisons with the Python reference in loose M1R, loose M1, tight M1R, tight M1 order. Require the same per-order selections, pallet counts, over-limit flags and totals, with absolute tolerance 1e-9 on costs, signed differences and the seven aggregate measures.

Only valid evidence receives `gate`. Report `violations`, the loose M1R `looseBootstrapHigh` and `differenceBelowZero` (strictly negative), `looseOverLimitCount` and `overLimitWithinFour` (at most four), and `conditions2to4` (zero violations and both tests true). Use full precision before presentation. Leave condition 1 to S1.

### Six conventions specified by the v17 task brief

Instruction 06 leaves the following six decisions to the **v17 task brief**.

1. Reject malformed settings with `rap:FrozenSettings`. Enforce the exact ordered v16 fields above, including nested method fields, schema, count 50, recall rate and label, pallet limit and simple rule. Require all four families in order, each with four distinct matching catalog IDs in strictly increasing suffix order.
2. S6 uses a 1,200-second session, a 120-second reserve and a 14,400-second cumulative limit. The explicit Windows launch uses a 1,500-second timeout.
3. An unfavorable result remains a passed comparison when the evidence is valid. The launcher keeps `local_dev_check` true and returns 0 even if `conditions2to4` is false.
4. Under `results/`, `p1_gate_runs.csv` contains `gateIndex,configId,pallets,erc` and 3,400 rows in gate and configuration order. Use indices 1 through 200 and retain the source ERC digits. Omit order IDs from all three files. `p1_gate.json` records source versions and checksums, the frozen simple rule, baseline, comparisons, reference statistics and conditions. `p1_gate.md` presents both budgets and both proposals in English. Compute the summaries from the CSV. JSON uses ten fractional digits and Markdown four. Keep existing files unchanged if contents differ.
5. The reference statistics are B0 mean ERC and total pallets, plus each comparison's two pallet totals, mean difference as a percentage of the simple mean, and counts of negative, equal and positive differences. Count absolute differences at most 1e-9 as equal. A zero denominator gives an undefined percentage (JSON null). These statistics have no effect on the decision.
6. Only check mode accepts earlier S5 or S6 evidence. Require the archived code ZIP with the recorded checksum and matching framework, computation version and dependency bytes. Keep the full evidence and independent reference checks. Writes require the current release.

In rebuild mode read the CSV and the JSON source block, regenerate the summaries and compare both files byte for byte. No MATLAB, evidence bundle or raw orders are needed. The source block is supplied provenance during rebuild. Use bundle mode to verify that provenance independently. The formal GitHub Actions run will reuse the same 200 orders, so it can establish reproducibility only.

## Closeout checks

### Two conventions specified by the v18 task brief

The **v18 task brief** fixes both of the following conventions. They preserve the original decision and all three published gate files.

1. **Post hoc sensitivity.** `tools/gate_reference.py` uses only the reviewed `results/p1_gate_runs.csv` as its data input. Check its fixed SHA-256, retain B1 and reconstruct each set of 200 paired differences using the frozen 17-column order. Restart Python's `random.Random(20261225)` for each comparison. Draw 20,000 samples with replacement via `choices(d, k=200)`. Compute the mean and sample standard deviation in each. At probability p interpolate linearly at zero-based sorted position 19,999p. Use the 2.5% and 97.5% means for the percentile interval. For BCa, use the inverse normal CDF of the proportion of sample means strictly below the observed mean m for z0. With u equal to the mean jackknife estimate minus each leave-one-out estimate, use acceleration `sum(u^3)/(6*sum(u^2)^(3/2))`. Map each tail probability to `Phi(z0 + w/(1-a*w))`, where `w = z0 + inversePhi(p)` and a is the acceleration. For studentization form `t = (sampleMean-m)/(sampleSD/sqrt(200))` and subtract the upper and lower t quantiles respectively times the observed standard error from m. Zero standard deviation makes studentization undefined. The reference JSON records this analysis outside the decision.
2. **Read-only reproduction.** `tools/gate_report.py --compare` first verifies the candidate bundle in full and reconstructs both sets of measurements. Match configuration names and order, pallet counts, both selected IDs and over-limit flags for each order, counts of better, tied and worse outcomes, and decision flags exactly. Allow absolute differences of at most 1e-9 for ERC, means, paired differences and endpoints of both original intervals. Evaluate decisions before rounding. List versions, platform and hashes for both sources without requiring equal provenance across runs. Each source must still satisfy its own integrity checks. A successful comparison reports `Reproduced` and returns 0. A discrepancy returns 1 with the affected field and order index for per-order mismatches.

## Warehouse recall records (v29)

The optional [pre-load flow](warehouse_recall.md) uses existing event types and box and pallet states. Each distinct request has boxId, timeS, stage, state, endedS and deferred. The first stage is immutable. Duplicate events remain visible in the event log. An arm call records timeS, palletId, wanted and reply. A plan change records timeS, palletId, why, stacked and boxes. Each box pose is a struct with boxId, xyzMm and rotationDeg in placement order. The stored stacked count excludes a placement in progress. RET is the return bay in Warehouse coordinates. On a manually held deck, HOLD is the physical destination while the retained pose stays pallet-relative. Cancelled deck numbers stay reserved.

## Scan and problem records (v30)

The [two-arm policy](two_arms.md) uses the same box state table. A label input has boxId and problem. The problems row records boxId, reason, timeS, palletId, xyzMm and rotationDeg at completion. A problem box is Returned with a Pallet frame. The pallet identifier appears in both place and palletId. RET remains a warehouse location for robot returns. Problem pallets have their own numbering per arm and stay outside the order deck list.

Outbound Scan, Sort, Place, Return, Recall, Fetch and NewPallet use robotId A followed by the station number. The express intake Scan uses U2. Scan retains its original target or the empty string for a loose box. Each arm call adds arm to the original unshifted reply record. A request received during or after a label diversion has stage problem. Requests never defer. A split creates a deck log row with zero stacked boxes. Only a closure caused by removing the remaining suffix gets a separate closed row.

Order counts partition boxes into held, returned, problems, withHuman and shipped. A later recall of a label failure leaves that box in problems. The report counts recall, unreadable and mismatch separately and counts distinct problem pallets. Each arm reports placed, scans, setAside and busyS. The recall summary adds splitPallets and boarded. earlyRuns is zero. armS sums unmodified extraction reply durations.

## Warehouse snapshots (v31)

A [scene](warehouse_view.md) describes a completed model second. The timeS scalar and ten counts are numeric. The robots cell matrix holds x, y, carried box ID and stop flag. The arms string matrix holds action, box ID and pallet ID. The pallets cell matrix holds ID, location and count in lexical ID order. The problem cell matrix holds the most recently used pallet ID and its quantity at each station. The truck flag is one while the truck is open. Pending IDs follow request order. The boxes string matrix contains ID and place for each arrived, unshipped box in input order. HOLD freezes the handoff quantity for the pallet while its boxes count only in the human queue. Shipped boxes leave the visible list at departure.

## Island transfers (v32)

In the [island layout](rack_islands.md) map.slotCount supplies the enabled prefix to the replay. Storage addresses use K followed by the island, a two-digit column and the level, for example K3-07-2. B1 and B2 are the two door belts. K1-IN and K1-OUT denote the input and output belts of island 1. Each holds up to two boxes.

Unload, Shelve and Retrieve are TaskCompletion records with a box ID and destination place. Unload uses a U actor and rack handlers use K actors. Order and pallet fields are empty. A pass-through Retrieve records passed, otherwise handling records done. A box stays Received through the door, the first transport to storage and the island input belt. Shelve marks it Stored. Retrieve changes it to InTransit, including a direct pass. At a feed it becomes Staged. Rejects go to HOLD immediately and require no robot job.

The report adds doorArms with unloaded and busyS and rackArms with shelved, retrieved, passed and busyS. Outbound arms has three entries. The inbound peak counts incoming pallet occupancy. Direct supply counts transfers from B1 or B2 to feeds. Directional travel enters extraS. The handling and motion checks consume the original time-stamped records.

## Side handling (v33)

The islands map separates time.handleS (18 seconds per Unload) and time.rackS (42 seconds per Shelve or Retrieve, including passed). The same durations accrue to the corresponding busyS counters. Each pair of short island belts retains one two-entry FIFO address. W.heavy denotes every accepted box restricted to island 8 by the [grip margin or height](rack_arm.md). W.lightLimit equals its enabled slots minus all restricted arrivals. Rejected boxes consume neither capacity nor reservation. The replay derives its own restricted flags from the original dimensions and masses. The rows map and event schema remain unchanged.

## S9 flow evidence

A flow checkpoint stores one ordinal scenario, its input plan and the terminal run. Names use local O01 through O05 aliases. Choice columns are requested category, actual category, 1-based input box index, start, end, midpoint, candidate count and selected position. See [categories](flow_gate.md). Events preserve the numeric event ID, time, kind, actor, box, pallet, order, place and result. Transport rows preserve the kind, robot, box, endpoints, assignment, pickup and drop times and place labels. Digests cover the ordered ASCII rows with a single LF after each row, including the last. Reports use gate ranks and scene box indices and omit physical dimensions and masses.

Station evidence uses local pallet indices, three-coordinate endpoints, route codes and joint angles. Queue exhaustion, per-event identities, per-tick inventory totals, scene reconstruction, terminal states, checks and the independent match flag remain separate. Busy fractions divide the reported seconds for each unit by scenario end time. A zero delay differs from an unavailable shipment time. A failed gate verdict cannot be inferred from the process exit code alone.

## Heavy records

A logical heavyZone switch adds armModels to the configured island map. Box-level big flags distinguish large-arm loads from heavy flags that reserve island 8. Order-level heavyOrders persist through plan changes. The independent admission record has time, lane, pallet index and the number of recorded deck revisions. Top-down moves store kind, opening deck index, pallet number, lower corner, rotation and elapsed time. Reports omit the opening geometry and individual input weights. The ordinaryS counter includes all third-station service for ordinary orders.

## Dedicated aisle

An oversize manifest is a struct row with itemId, orderId, lengthMm, widthMm, heightMm, weightKg, arrivalS, dueS, knownS and recallS. Presence enables diversion. Omission keeps the original W schema. The [aisle](oversize_zone.md) log stores time, event code from oversizeMap.events, 1-based item number and two location codes. Zero marks an absent endpoint or empty vehicle. Codes 1 through 9 cover the entrance, six stands, return and exit. Codes 10 through 13 denote truck, shipment, manual intake and cart.

Each item summary records its final location, entrance second, outside wait, loading second, exit second and manual exception flag. Unavailable times use -1. Motion legs store start, end, two start coordinates (service mark and physical center), the two intended end coordinates, cargo, profile type, ramp length and planned duration. Position rows store time, x, service mark and physical y. The item IDs transferred from ordinary intake appear exactly once in sentAsItem. combinedEndS is the later clock. Ordinary order departure times remain independent.

## Island service levels

The optional logical scalar `priority` defaults to false. Each input order has an optional class from urgent, timed, official and normal. Absence means normal. Mixed enabled runs add `W.levels`, a stable waiting order, and `W.promotions` with timeS, orderId, estimatedS and latestS. The priorityTrace log records input classes and admissions as time, lane, deck ordinal and revision number. Each history row records model time, levels in input order, deck ordinals per lane and the first five waiting ordinals with zero padding. Active deck order, feed reservations and offered transfers are aligned with these rows. A transfer is a box ordinal and destination with negative for return, zero for storage and positive for a feed. The report uses pipe-separated promotion and admission entries. See [service levels](priority.md).

## Express pallet carrier

The optional island flag `expressCart` requires service priority and heavy hardware. `W.cartTrace.claims` records assignment second and order index. The cycle rows are dispatch time, permanent deck ordinal and a full-before-completion flag. Move rows contain start time, destination anchor and six swept grid node numbers. The log also retains retry counts and priority intervention times. The independent audits consume these observations with the original arrivals, parcel geometry, events, deck edits and robot paths. The report carries sparse move records and incremental intake scan seconds. The [vehicle description](express_cart.md) defines the completion events and eligibility. An express problem is recorded at the last failed read with an empty pallet identifier, zero pose fields and the observed reason. It travels to RET with a Return job. There is no automatic public request. Count this box once in problems and exclude it from order returns and distinct issue pallet counts.

## Order changes

The optional changes input is a row of orderId, timeS, kind and value entries. See [order changes](order_change.md). The configured map retains the input. W.changeLog stores one receipt per metadata change or affected parcel. The event outcome preserves receipt order with commas. The final changeTrace stores order states, due times and classes. The priority history carries effective classes at decision seconds. The report includes the ordered change records, kept and dropped IDs and counts, current classes and cancelled order IDs. Returned withdrawals use the separate dropped reason. Only actual requests appear in the recall ledger. Stored, Shipped, Returned, rejected and problem-pallet boxes occupy separate final locations.

## Outage observations

Optional [equipment and closure inputs](faults.md) enable a separate report.faults structure. Calls are counted by robot, intake, rack, outbound and cart. The report records manualMoves and handling (second|unit|box|destination), held IDs, downtime (unit|seconds), restart (failure|unit|item|delay), reassignments (failure|robot|box|kind|destination) and retired IDs. No restart is encoded as -1. Downtime ends at repair, retirement or observation end. The physical replay takes the initial schedule, completion log, jobs, layout revisions, admissions and the append-only fault receipts with terminal positions. Rescue is a TaskCompletion with its reason in outcome. A disabled run omits these fields.

## Optional battery records

The [battery](battery.md) option enables the R fleet only. The report stores last and minimum charge, positive charging seconds and session counts by robot. Holds and ready records use second|robot|reason. Denials record the proposed pickup and drop cells. Replay receives event-time energy snapshots, assignments, original destinations, cancelled job lifetimes and the reported summary. It reconstructs all intermediate energy levels from tracks and input intervals.

## Supply decision receipts

The optional [supply policy](supply_order.md) adds a six-member rolling window. Each W.bargains row records model second, lane, pallet ID, original window IDs, rounds, number asked, original and chosen costs, chosen index sequence, the queried orders and replies and elapsed computation seconds. Replies list round, order code, cost, drive and arrivals in the original window order. The numeric order code concatenates one-based positions. Replay uses the separate reservation and trigger journal and the placement revisions tagged supply. Clocks remain separate from deterministic comparison strings.

The S10 tables use the same local O-order aliases as S9. Rank zero is the additional synthetic order. The script stores incident receipts in scheduled construction order. A pair of equal digests records repeated execution of an A policy. The report distinguishes early requests, held parcels, confirmed scanner reductions and ordinary shipment. See the [exception protocol](exception_gate.md).
