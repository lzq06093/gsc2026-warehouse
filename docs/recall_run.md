# Automatic recall in a two-table cell

The dispatch policy, search order, workcell layout and handoff rules below are a **project design decision**. The model uses one active pallet, an empty suction tool at step boundaries, two temporary decks and a return table. All dimensions are in millimeters in the pallet frame. Masses are in kilograms and angles in degrees.

The [gate protocol](recall_gate.md) defines independent post-run checks and the fixed sampling rule.

## Entry points

Start with an audited [ledger](recall_model.md) containing the recall requests. Use either the batch call or the step interface.

~~~matlab
s = rap.recallStation();
[finalCell,steps] = rap.runRecall(s,ledger);

c = rap.openCell(s,ledger);
[c,first] = rap.stepRecall(s,c);
% Between steps a caller can use the following operation with a RecallRequest.
% c.ledger = rap.applyEvent(c.ledger,request);
[c,next] = rap.stepRecall(s,c);
~~~

Opening requires an empty buffer, no box in transit and a valid ledger. Only incoming requests may be applied externally during a run. Each step reads all its state from the supplied scalar structure. Invalid station, ledger, geometry or cell inputs raise `rap:CellInput`. If there is no active pallet or the status is `handedToHuman`, the next step is Idle and leaves the state unchanged. The batch loop retains Handover, excludes Idle and stops on either. If 500 steps elapse without stopping, it raises `rap:RecallLimit`.

| Field in order | Meaning |
|---|---|
| ledger | Event history, physical membership and request state |
| qDeg | Current joint row, initially homeDeg |
| stored | Row of boxId and boxMm records in physical placement order, containing exactly the bufferIds membership |
| home | First pallet pose before each initial removal, with boxId, boxMm and rotationDeg |
| banned | Failed boxId and destination boxMm pairs excluded for this pallet |
| agenda | Remaining preview records with kind, boxId, boxMm and rotationDeg |
| failures | Failed agenda executions for the current pallet |
| fillOnly | Initially false. Keep the best direct fill without additional removals when true |
| added | Initially zero. Number of added pallets in the current exchange cycle |
| status | ready or handedToHuman |

A box row is [x y z dx dy h] with the minimum corner and oriented spans. A step records `kind`, `boxId`, `fromMm`, `toMm`, `rotationDeg`, `plan`, `reason`, `palletId` in that order. The pose fields describe the actual motion. Missing IDs, empty rows and NaN stand for absent values. Handover reports the fault. NewPallet records access, arrange or attempts and names the newly created pallet. Other actions name the current pallet, including Close on departure.

## Access and positions

`[ok,hits] = rap.graspCheck(s,boxMm,obstacles)` solves for the empty tool above the center of the top face at yaw zero. It uses a nominal 50 mm threshold with 1e-6 mm tolerance for link-to-obstacle, link-to-held and link-to-link minima. The tool's overlap with a solid is ignored for this preliminary test. The logical column flags each obstacle with link clearance below 50 minus 1e-6 mm. An unsolved pose returns false with no hits. A scalar query uses the reduced gap calculation. Obstacles include all six fixed solids and all other boxes on the active deck and both side tables. The [motion planner](motion_planning.md) adds the fixed solids itself.

`rap.openSpots(placed,sizeMm,rotationsDeg,loadKg,weightKg)` preserves the order of `rap.candidates` and keeps rows accepted by `rap.supportPolygon`. The seventh column is the rotation. Build inherited support polygons in placement order. **Both temporary tables follow the same support rules as the pallet**, including 80% direct contact and the inherited region check.

Project each table separately onto a 1200 by 800 deck by subtracting its origin. Use the original size, allowed rotations and current mass on that table. Exclude the moving box before a Shift. Restore pallet coordinates and sort both lists by increasing top height, table number and position within that table's list. The rear table is first and the left table second. Skip banned pairs and destinations that fail the grasp test.

## Pending requests

Clear any existing rebuild agenda. Consider active requests in arrival order. Check the load margin of all requested boxes and their direct and indirect pallet blockers before any move. A margin below -1e-6 kg causes an immediate `heavy` handoff.

1. Give requested stored boxes priority. Try Extract on each clear, accessible one. For a covered one, consider its clear accessible blockers in reverse storage order. Try Shift to another storage pose that leaves the requested box outside the new box's direct and indirect coverage. Exhausting this class gives `buffer`.
2. Otherwise try the ordinary Extract or Buffer offers in their ledger order, skipping inaccessible sources. Extract keeps the orientation, with the base at zero and the box centered on the return table.
3. If none work, search for access. Begin with the ordinary sources as the first frontier and mark them seen. For each layer take deck boxes struck by those grasps and everything above those boxes. Remove seen boxes and mark the new frontier seen. Try its eligible MakeRoom offers by descending top height, breaking ties by later deck order. After the last layer, try remaining eligible offers in the same order. Exhaustion gives `access`.

All attempts use `rap.planMove` and take the first successful plan. Buffer, MakeRoom during access and Shift try at most eight qualified storage destinations per source. A Shift position that covers the target does not consume a trial. Stop trying alternative destinations for the same source on heavy, pick or approach.

## Rebuild preview

After the final request, `[agenda,fillOnly] = rap.arrangeBack(s,c,blocked)` works on copies. Preview a complete sequence before moving the first box. Test the following orders in turn, each with ordinary positions first and then with original poses preferred.

1. Most recently stored first.
2. Greater base area, greater height, then later storage.
3. Greater height, greater base area, then later storage.

At each iteration scan clear stored boxes in that order. The source must pass the grasp test. Use the first stable, unbanned and accessible pallet pose in openSpots order, with the deck in current boxIds order. In the original-pose variant first consider the saved pose, even off the candidate grid. The highest top under the footprint must coincide with its bottom, using zero above bare deck. Bounds, load, support and access still apply. After placing one box restart the scan. Before any additional removals, keep the longest partial sequence, preferring the first tie. A full sequence always wins. If fillOnly is set, return the best direct sequence immediately after those trials.

When all six variants stall, preview one extra MakeRoom. Scan clear deck boxes by descending top height and later deck order. Choose the first accessible box with a qualified storage destination and take its first such destination. Remember its original pose if absent. Restart the six variants. A successful agenda contains those extra removals followed by all replacements. When no removal is possible, return the original best partial fill and set fillOnly. An empty result gives `arrange`. This greedy result only describes the search performed. Other sequences may fit.

## Execution, recovery and closure

Use the existing agenda or build one if empty. Try its first action. On a motion failure, discard the agenda and increment failures. For heavy, pick or approach exclude the box from the first action only, throughout the remaining retries in this call. For other failures ban that box and pose for this pallet. Preview again unless the count reaches 40, which causes `attempts`.

After a successful plan, ask the [gate](safety_gate.md) about Buffer, MakeRoom, Extract or PlaceBack before committing any change. A refusal gives `gate`. Log completions at the ledger's current time with the next ID above the maximum. Each Extract immediately adds Return and clears the return table. A Shift changes the stored pose and moves the box to the end of physical storage order without changing the ledger. Use the accepted endDeg as the next qDeg. When all requests and storage are clear, Close records a completion without a motion and resets home, banned, agenda and failures.

### Home and exchange policy (project design decision)

An access or buffer failure away from home first causes one Home action and a new search. At home, only access permits an exchange with unfinished requests. Both the deck and the tables must contain stock, no pallet may be parked, and added must be below two. A heavy request still stops immediately. Only requests on the active pallet guide the search.

After all current requests finish, arrange or attempts leads to a handoff if the pallet is empty. Otherwise close it if another pallet is parked, or request a new pallet if added is below two. If neither is possible, hand off. With no requests and no stock in storage, close normally.

Before either departure, use a separate Home step if necessary. Reevaluate from the start on the next call, retaining fillOnly, failures and banned across Home. A blocked return produces a home handoff. Home has a plan and no box poses. Home and NewPallet bypass the box gate. Both Close and NewPallet clear home, agenda, banned and failures. NewPallet increments added and sets fillOnly. Close clears fillOnly and resets added only when no other pallet is parked.

For any handoff, send a final SafetyGateRejection for the first ordinary offer with reason `motion: ` followed by the code. Preserve the arm and physical positions. The status becomes handedToHuman. After manual handling and clearing storage, reopen with openCell.
