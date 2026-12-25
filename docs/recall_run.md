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
| status | ready or handedToHuman |

A box row is [x y z dx dy h] with the minimum corner and oriented spans. A step records `kind`, `boxId`, `fromMm`, `toMm`, `rotationDeg`, `plan`, `reason` in that order. The pose fields describe the actual motion. Missing IDs, empty rows and NaN stand for absent values. Only Handover has a nonempty reason.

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

After the final request, `agenda = rap.arrangeBack(s,c)` works on copies. Preview a complete sequence before moving the first box. Test the following orders in turn, each with ordinary positions first and then with original poses preferred.

1. Most recently stored first.
2. Greater base area, greater height, then later storage.
3. Greater height, greater base area, then later storage.

At each iteration scan clear stored boxes in that order. The source must pass the grasp test. Use the first stable, unbanned and accessible pallet pose in openSpots order, with the deck in current boxIds order. In the original-pose variant first consider the saved pose, even off the candidate grid. The highest top under the footprint must coincide with its bottom, using zero above bare deck. Bounds, load, support and access still apply. After placing one box restart the scan. A stalled sequence is discarded.

When all six variants stall, preview one extra MakeRoom. Scan clear deck boxes by descending top height and later deck order. Choose the first accessible box with a qualified storage destination and take its first such destination. Remember its original pose if absent. Restart the six variants. A successful agenda contains those extra removals followed by all replacements. When no removal is possible, hand off with `arrange`. This greedy result only describes the search performed. Other sequences may fit.

## Execution, recovery and closure

Use the existing agenda or build one if empty. Try its first action. On a motion failure, discard the agenda and increment failures. For heavy, pick or approach exclude the box from the first action only, throughout the remaining retries in this call. For other failures ban that box and pose for this pallet. Preview again unless the count reaches 40, which causes `attempts`.

After a successful plan, ask the [gate](safety_gate.md) about Buffer, MakeRoom, Extract or PlaceBack before committing any change. A refusal gives `gate`. Log completions at the ledger's current time with the next ID above the maximum. Each Extract immediately adds Return and clears the return table. A Shift changes the stored pose and moves the box to the end of physical storage order without changing the ledger. Use the accepted endDeg as the next qDeg. When all requests and storage are clear, Close records a completion without a motion and resets home, banned, agenda and failures.

For any handoff, send a final SafetyGateRejection for the first ordinary offer with reason `motion: ` followed by the code. Preserve the arm and physical positions. The status becomes handedToHuman. After manual handling and clearing storage, reopen with openCell.
