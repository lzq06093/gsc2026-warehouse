# P1 data model v1

## Stage evidence

The record schema stays at v1. Only S1 is registered. The framework does not consume orders.

| Location | Contents |
|---|---|
| `out/<stage>/<computeVersion>/<probe>.mat` | A checkpoint with stage, codeVersion, computeVersion, matlabVersion, platform, frameworkVersion, attemptId, name, status, diagnostic, details, checkedJST, seconds, interruptions and halted. A reused checkpoint retains its original codeVersion, frameworkVersion and attemptId. |
| `active.mat` in the same folder | The running attempt, its stage and versions, platform, frameworkVersion, start time and interruption count. Recovery freezes the charge before updating either log. |
| `summary.json` | Current codeVersion, computeVersion, stage, selectionMode (`automatic` or `explicit`), previousStagesComplete, platform, frameworkVersion, matlabVersion, resultZip, status, timing, counts, warnings and per-probe records. An empty probe slot means no result. The first stage has no unfinished predecessor. |
| `session_log.csv` | JST start and end, stage, attempted, reused, remaining, matlab_version, code_version, compute_version, status and seconds. A blank end time denotes interruption. The stage-local log supplies cumulative time across release labels. The global log is under `out/`. |

The computation identifier is bound to the stage revision and dependency digest in [the manifest](../stage_versions.json). The framework has a separate digest used only for provenance. S1 covers all `.m` and `tests/` files except `codeVersion.m` and `stageRegistry.m`; other stages cover their computation closure and explicitly listed inputs. A different MATLAB version or platform (`computer`) invalidates cached probe results without resetting cumulative time for that computation. An interrupted attempt from another version or platform is charged and its marker removed without reusing its result. Framework version differences alone do not prevent reuse. A summary with a different platform cannot advance automatic stage selection. The Windows launcher stores private run evidence separately. Its development verdict never changes a recorded stage status.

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
| isHighRisk | Required scalar logical. Both true and false are valid. P1 generates this flag together with the synthetic recall probability. T1 checks presence and type only. |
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
| Loaded | Shipped, Held |
| Held | None automatically. Human handling is required. |
| Shipped, Returned | None. Terminal. |

A pallet is identified by its palletId and uses its own state list. `rap.nextStates(state,"pallet",duringRecall)` covers Open → Closed → Loaded → Shipped. Only a true logical recall flag permits the additional Closed → Open transition. The default flag is false. An invalid entity or recall flag raises `rap:InvalidEntity` or `rap:InvalidRecallFlag` respectively.

## Event envelope

`rap.validateEvent(event)` requires a scalar struct with a nonblank string eventId, a real finite nonnegative scalar double timeS, a scalar string type and a payload field. Supported type labels are OrderArrival, BoxArrival, RecallRequest, OrderChange, RobotFailure, RobotRecovery, AisleClosure, AisleReopening, LowBattery, TaskCompletion and SafetyGateRejection.

## Open definitions for the reviewer

Planning document 03 §5 does not specify which states a human may choose after Held. No automatic or invented manual edge has been added. It lists recall progress labels but no transition matrix. It requires same-time event priority followed by ID but supplies no priority ranking or payload schema. T1 validates labels and envelope only. It does not sort events, implement manual overrides or simulate the warehouse.

The following items are pending approval and have not been implemented.

- Each box's actual placement angle and the reference frame and anchor of `positionMm`.
- Pallet record fields and whether a pallet containing a Held box can ship.
- The event ID comparison rule. Lexical order puts `event-10` before `event-2`.

## Order

`rap.validateOrder(order)` is implemented in v07. It returns a column string array of all errors, empty for a valid record, without changing the input or throwing for invalid record representations. It has been written but not executed in MATLAB. The input must be one scalar struct with these required fields.

| Field | Representation and validation |
|---|---|
| `orderId` | Nonblank scalar string; `string(missing)` is rejected. |
| `destination` | Nonblank scalar string or `string(missing)`. |
| `schemaVersion` | Scalar string equal to `rap.config().schemaVersion`, currently `v1`. |
| `boxes` | Nonempty struct row or column. A matrix is rejected. |

Each box must pass `rap.validateBox`. Its errors are prefixed with its linear position, for example `boxes(2).lengthMm: expected positive finite double`. Each box's `orderId` must match the order. Box IDs must be unique; `string(missing)` is an error because uniqueness cannot be checked. Duplicate reports identify the first occurrence, starting with the second occurrence. IDs are compared exactly without trimming or coercion.

If the order's own ID is invalid, report that error without cascading per-box mismatch errors. Absent, blank or incorrectly typed box IDs and order IDs are reported by `validateBox` without duplicate diagnostics. A missing-string box order ID is a mismatch. Extra fields are accepted. No rule requires box and order destinations to match. Data reading, grouping, recall generation and S2 remain outside this release.

## Mandatory handling of unknown logicals, approved on 2026-12-24

Before any batch calculation, check the matching `fragileUnknown`, `uprightOnlyUnknown` or `valuableUnknown` flag and preserve the original box indices. Direct concatenation with `[boxes.fragile]`, `[boxes.uprightOnly]` or `[boxes.valuable]` is prohibited. Empty logical arrays would disappear and shift the remaining values to the wrong boxes.

## List ordering

The order of `boxStates`, `palletStates`, `recallStates` and `eventTypes` is frozen from v1. Future approved entries may only be appended. The list order does not define event priority.

## Rerun rules

See [computation versions and recovery](computation_versions.md#when-a-rerun-is-required). The session_log.csv columns remain unchanged.
