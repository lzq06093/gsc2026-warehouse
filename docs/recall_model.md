# P2 recall station state model

This module starts after an order has an audited pallet plan. It models one automatic station, one arm and one active pallet. A human can take responsibility for a pallet and free the automatic station. All examples and state tests use synthetic boxes.

The approved definitions of 2026-12-25 specify the event priority, recall transitions, post-loading policy and position frames. A **project design decision** specifies the event payloads, ledger format, request and dispatch policy, task priority, completion rules and rejection handling documented below. These functions do not plan motions, check collisions or stability after a move, select new poses, create pallets or model buffer capacity.

## Start and operate a station

~~~matlab
addpath('src')
% order and plan are a matching synthetic order and a completed P1 plan.
ledger = rap.makeLedger(order,plan);
event = struct('eventId',"ev-000001",'timeS',0,'type',"RecallRequest", ...
    'payload',struct('boxId',ledger.boxes(1).boxId));
ledger = rap.applyEvent(ledger,event);
issues = rap.validateLedger(ledger);
tasks = rap.recallTasks(ledger);
counts = rap.recallCounts(ledger);
~~~

For a batch of envelopes call `rap.sortEvents(events)` before applying them. The caller chooses a listed task, supplies its completion or safety outcome, and keeps the new ledger only after a successful call. The tests validate every resulting ledger. The event handler does not perform a full ledger audit.

## Events

Order by increasing finite, nonnegative `timeS`, then by the following priority, then by `eventId`. An ID contains `ev-` and exactly six decimal digits. IDs must be unique. Equal-time completions precede failures so that a completed transfer cannot be assigned a second time.

| Priority | Type | Priority | Type |
|---:|---|---:|---|
| 1 | TaskCompletion | 7 | LowBattery |
| 2 | SafetyGateRejection | 8 | BoxArrival |
| 3 | RobotFailure | 9 | RecallRequest |
| 4 | AisleClosure | 10 | OrderChange |
| 5 | RobotRecovery | 11 | OrderArrival |
| 6 | AisleReopening | | |

For example, LowBattery at time 4 with ID suffix 9 goes before the time-5 completions 2 and 10, request 3 and order arrival 1. The sorter checks envelopes and IDs. An invalid envelope raises `rap:EventInput` before duplicate IDs raise `rap:EventOrder`.

**Payloads (project design decision).** An envelope has `eventId`, `timeS`, `type` and `payload`. The station processes only the following types. Each payload must be a scalar struct with exactly the listed fields.

| Type | Fields |
|---|---|
| RecallRequest | `boxId` for one box |
| TaskCompletion | `kind`, `actor`, `palletId`, `boxId`, `xyzMm`, `rotationDeg` |
| SafetyGateRejection | `kind`, `palletId`, `boxId`, scalar logical `final`, nonblank `reason` |

Use scalar strings for IDs and labels, with `string(missing)` for unused box IDs. Use `"system"` or `"human"` for the actor. Only PlaceBack supplies coordinates and an angle. All other completions use `NaN(1,3)` and scalar NaN. Times, coordinates and angles are real doubles.

## Ledger

**Schema (project design decision).** `rap.makeLedger(order,plan)` calls `rap.checkPlan` first. A failed audit raises `rap:InvalidPlan`. The initial scalar record contains the following fields in order.

| Field | Initial value and meaning |
|---|---|
| `timeS` | 0, then the last accepted event time |
| `boxes` | Box records in order input sequence with `positionFrame` and `rotationDeg` appended. All start OnPallet with recall state None and the planned pose. |
| `pallets` | Original section 6.5 records, all Closed, with `needsHuman` initially false |
| `activePalletId` | Current automatic pallet, or `string(missing)` when idle |
| `requestIds` | Initially empty. One box ID per first request in arrival order, including requests already completed or handed off. |
| `bufferIds` | Initially empty. Current buffered box IDs in ledger entry order across all pallets. A physical Shift only changes the cell's stored list. |
| `events` | One record per accepted event. Fields are `eventId`, `timeS`, `type`, `kind`, `actor`, `palletId`, `boxId`, `outcome`. |

For requests, log a missing task kind and the box's current pallet, which can be missing after a return. Requests and safety decisions use the system actor. Completions retain the supplied actor. The log describes actions and outcomes and omits pose data and rejection text.

| Box state | Pallet ID | Frame and pose |
|---|---|---|
| OnPallet, Loaded, Shipped | Current pallet | Pallet, finite three-coordinate row and allowed rotation |
| Buffered, InTransit | Currently assigned pallet | Unknown, all coordinates and angle NaN |
| Returned | Missing | Unknown, all coordinates and angle NaN |

A pallet's `boxIds` lists only boxes physically on it. Removal deletes the ID. Replacement appends it. Recompute `totalWeightKg` and `topMm` from current members, using zero for both when empty. The only P2 frames used here are Pallet and Unknown.

`rap.validateLedger(ledger)` returns a string column, empty for a consistent ledger. It checks record types, identities, pose conventions, deck and buffer membership, totals, request order and the event history. It reconstructs discrete state and station ownership independently of task execution. The ledger alone cannot recover the original plan coordinates or the coordinates supplied to a past PlaceBack event. Trace tests also compare against the known input poses.

## Recall transitions

`rap.recallTargets(state,actor)` returns the row of permitted destinations.

| Current | System | Human |
|---|---|---|
| None | Requested | None allowed |
| Requested | InProgress, HandedToHuman | None allowed |
| InProgress | Completed, HandedToHuman | None allowed |
| HandedToHuman | None allowed | Completed |
| Completed | None allowed | None allowed |

A successful Return sets both Returned and Completed in the same event. Requests cannot be withdrawn. A box already loaded will ship without stopping or unloading. Its recall is handed to a person and remains there in the simulation. Handling after shipment is outside this model.

## Requests and dispatch

**Policy (project design decision).** The first matching rule determines the response.

| Condition | Effect and outcome |
|---|---|
| Any recall state other than None | Keep the existing request, log `duplicate` |
| Loaded or Shipped, or a pallet with `needsHuman` | Requested then HandedToHuman, log `handedToHuman` |
| On the active pallet | Requested then InProgress, log `started` |
| Other pallet | Set Requested and dispatch. Log `started` if selected, otherwise `waiting`. |

After each event an idle station takes the first Open pallet in pallet order that does not need a human. Otherwise it opens the Closed pallet of the earliest waiting request. Set `activePalletId` and start all its Requested boxes. A manual release while another pallet is active leaves the released pallet open for the next dispatch.

## Enabled tasks

**Priority (project design decision).** `rap.recallTasks(ledger)` returns a 1-by-n struct row with `kind`, `palletId`, `boxId`. It is empty when idle. Choose the first nonempty class below, offering every member of that class. Only consider boxes associated with the active pallet. Use rotated spans and the full transitive relation from `rap.blockers` to determine which boxes are clear.

1. Return the box currently InTransit.
2. Extract requested buffered boxes, in request order.
3. Extract requested clear boxes on the deck, in request order.
4. While requests remain, Buffer clear non-requested blockers, in reverse current deck order.
5. PlaceBack remaining buffered boxes, most recently set down first.
6. Close the pallet with a missing box ID.

The optional second output lists clear deck boxes. Manual eligibility uses it to inspect the assigned pallet without modifying the automatic assignment.

The third output `extra` is a row of MakeRoom tasks with the same fields. With no active pallet, a held box or no work on the active pallet it is 1-by-0. Work here means a pending recall or at least one buffered box from that pallet. Otherwise, list the clear deck boxes in reverse deck order whose recall state is None and which are outside the offered Buffer class. Both earlier outputs retain their original ordering.

## Completions and rejections

**Completion rules (project design decision).** The system may finish any offered Buffer, MakeRoom, Extract, Return, PlaceBack or Close. All completions log `done`. Box and pallet transitions must also be allowed by `rap.nextStates`.

| Kind | State change |
|---|---|
| Buffer | OnPallet to Buffered. Append to the buffer. |
| MakeRoom | Same state change as Buffer, restricted to automatic tasks in `extra`. |
| Extract | OnPallet or Buffered to InTransit. Remove the current deck or buffer entry. |
| Return | InTransit to Returned. Complete the recall and clear the pallet ID. |
| PlaceBack | Buffered to OnPallet. Use the supplied finite coordinates and a permitted angle. |
| NewPallet | System only. Relocate buffered ownership to an appended pallet under the conditions below. |
| Close | Close an offered pallet even if empty. A nonempty replacement may leave buffered stock for the parked pallet. |
| Load | System only. A nonempty Closed pallet without waiting recalls and all its boxes become Loaded. |
| Ship | System only. The Loaded pallet and its boxes become Shipped. |
| Release | Human only. Clear `needsHuman` when no handoff remains on that pallet. |

On a pallet assigned to a human, a held box must be returned before another manual task on that pallet. A human can buffer a clear box with recall state None, extract a HandedToHuman box that is clear or buffered, replace a buffered box with recall state None, or release the pallet. These tasks do not take over the automatic station's active pallet.

The independent history replay requires a MakeRoom completion on the active pallet by the system, with a pending recall or buffered box and an on-deck box in recall state None. Current lift eligibility is checked on admission. The [recall loop](recall_run.md) keeps physical buffer poses and Shift order separately. It pairs Extract and Return at the same time.

**Safety decisions (project design decision).** For box moves the system can reject a listed Buffer, Extract or PlaceBack. With `final=false`, log `rejected` and advance the clock without moving a box. With `final=true`, change all InProgress requests on that pallet to HandedToHuman, set `needsHuman`, free the station for dispatch and log `handedToHuman`. A rejection cannot name MakeRoom. The caller supplies the safety decision. Returning a box to its original position in a state test need not produce a stable layout. Before committing an automatic deck operation the caller checks it with the [pallet safety gate](safety_gate.md).

## Pallet exchange (project design decision)

The use of extra pallets was approved by the project owner on 2026-12-25. The controller can issue NewPallet outside the ordinary offers. The payload identifies the active pallet A and has a missing box ID, NaN coordinates and NaN rotation. Only the system may do this. A must still hold at least one box, have no box in transit and have at least one buffered box. Every buffered box belonging to A must have recall state None. There must be no other Open pallet without a human assignment.

Append an empty Open B with zero weight and height and no human assignment. Its ID uses the order ID and the new count with suffix `-P%02d`. B becomes active. Its newly assigned boxes remain Buffered in place. Close A if all recalls on A are finished, otherwise leave it Open and parked. Requests on parked A wait until dispatch resumes it. If B has stock and no pending recalls, Close may reassign leftover buffered boxes to the parked A. Existing dispatch selects A first.

An offered Close can be rejected with a missing box ID when returning home fails. This rejection requires that Close itself is the ordinary offer. A partial closure with stock still buffered cannot use this rejection. A final rejection hands off through the same dispatch rules as other station refusals.

The history audit infers original ownership from the first mention with a pallet ID, falling back to current ownership. It subtracts completed NewPallet events from the current pallet count and replays creation, transfers and both closures. `newPallets` counts completed exchanges at the end of the count record.

**Load rejection (project design decision).** Use `kind="Load"` and `boxId=string(missing)` only when a system Load is enabled. A Closed pallet must contain at least one box and have no outstanding requests. A pending request on a different pallet has no effect. An ineligible Load rejection raises `rap:IllegalTask`. A temporary rejection only records `rejected` and advances event time. A final rejection logs `handedToHuman`, reopens the pallet and sets `needsHuman`. Another active pallet keeps its assignment. After a human corrects the placement and sends Release, the automatic station resumes when free, closes the pallet and checks it again before loading. The history audit checks the original eligibility, missing box ID, actor, outcome and resulting state. The event log records the outcome instead of a separate final flag.

## Counts and failure order

`rap.recallCounts` returns `requested`, `completedBySystem`, `completedByHuman`, `shippedWithRequest`, `waitingHuman`, `bufferMoves`, `gateRejections`, `duplicates`, `newPallets`, in that order. Count each requested box once. Completion counts use Return events by actor. A handoff on a Loaded or Shipped box counts as shipped with a request. All other handoffs count as waiting for a human. Neither is a successful return. Count completed Buffer moves by either actor and all rejection events. MakeRoom and Shift contribute zero to `bufferMoves`.

`rap.applyEvent` returns no new ledger for an error. Use this priority order.

1. `rap:EventInput` for a malformed envelope, ID or payload.
2. `rap:EventOrder` for time before the ledger clock or a reused event ID.
3. `rap:UnsupportedEvent` for another recognized event type.
4. `rap:UnknownPallet`, then `rap:UnknownBox`, for missing references.
5. `rap:IllegalTask` for an action that is not currently enabled, including a disallowed replacement rotation.

## Connection to ERC

For simultaneous, independent requests, process the first offered task each time without rejections. Each non-requested blocker above at least one requested box is buffered once. A requested blocker is extracted directly. The number of Buffer moves therefore equals the number of additional boxes moved under the P1 definition. For each box multiply its non-recall probability by the probability that at least one box it blocks is requested, then sum these contributions.

For the four-box bridge with probabilities 0.01, 0.2, 0.01 and 0.05, averaging all 16 subsets gives 0.411044 Buffer moves, equal to `rap.erc`. This is a conditional expectation for that policy. It does not predict the effects of staggered arrivals, correlated requests, safety rejections, time or physical trajectories.

## Single-box ledger checks

A logical selection from a scalar string can produce an empty 0-by-0 array. The ledger uses 1-by-0 rows for empty membership lists. In v29 the selected deck, buffer and request IDs are reshaped into rows before the same sorted identity checks. Invalid membership is still rejected, including an omitted deck member, a spurious buffer entry and a missing request.
