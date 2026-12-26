# Order changes before loading

Supply an optional row of structures in `opts.changes` for the island warehouse. Omit it or supply an empty row for the original behavior. Each entry contains `timeS`, `orderId`, `kind` and `value`. Seconds are nonnegative integers at or after the order notice. Due values are nonnegative integer seconds. A class is urgent, timed, official or normal and requires enabled service priority. A drop lists one or more box IDs from that order in a row of strings. Cancellation uses an empty double array. The event stream uses the existing OrderChange envelope, after same-time requests and before order notices. Ties follow input order. Earlier completions including loading take effect first.

## Queue effects

A due or class edit takes effect at the next decision at the current second. Keep previous lane and vehicle commitments. A due change clears the timed promotion and reevaluates the forecast if a timed deck is waiting. Leaving the timed class also clears the old promotion. A cancelled order reports already for a subsequent edit. For a boarding or departed order metadata edits report tooLate. A parcel can still be withdrawn after its loading slot is booked but before Load completes. A request has precedence over a withdrawal at the same second.

Nonempty scripts use a complete waiting list, including when all effective classes are normal. Without priority, the effective classes remain normal and due changes sort that list. A newly urgent order can use E1 only if ordinary intake has not started and no accepted parcel needs moving from IN-1. An active E1 assignment remains committed. A removal during an intake lift keeps the box at IN-2 through CartStay. It then follows the ordinary storage path. A removal on a completed vehicle deck uses the outbound extraction path.

## Physical outcomes and hand checks

All seconds below use the stored synthetic controls. The ordinary example has three parcels arriving at 10, 20 and 30. Both intake arms take 20 s with the carrier switch on.

| State at the change | Small calculation | Outcome |
|---|---|---|
| Not arrived | At 1 the first parcel is nine seconds from arrival. Intake still begins at 10 | kept |
| Input, belt or inbound robot | First parcel reaches B1 at 10 + 20 = 30. At 15 it is still on input, at 34 on B1, at 42 on the storage vehicle after pickup at 40 | kept |
| Rack input or stationary shelf | Arrival at K1-IN is 53. At 60 the planned bypass is converted to storage, finishing at 53 + 42 = 95. With notice at 350 and a drop at 350 the parcel remains in its slot | kept |
| Retrieval underway or rack output | In the stock example retrieval starts at 350 and finishes at 392. At 355 it is moving, at 400 on the output belt | returned |
| Outbound robot or feed | Pickup at 408 and placement on the feed at 428 put the parcel on a supply vehicle at 415. At 429 its scan finishes one second later and sends it to the issue pallet | returned |
| Ordinary pallet | The first placement finishes at 448. At 460 a removal requires extraction, completed at 506 | returned |
| E1 pallet | The first lift finishes at 30. A change at 65 removes the box only after handoff at 190, with extraction completed at 268 | returned |
| Loading boundary | The slot is booked at 1200 for 1260. At 1259 the system can withdraw it. At 1260 Load wins the tie | returned then tooLate in separate controls |
| Recall, label failure, rejection or repeat | A request at 25 precedes the change at 25. A 700 mm parcel is rejected at 10 before the drop at 12. The label control finishes sorting before 550. Two identical changes at 22 withdraw a parcel once | already for the redundant action |

A one-parcel order illustrates the distinction between a reservation and a physical pickup. At 34 the box remains on B1. Cancel the unpicked supply reservation, preserve the travelled path and assign storage. At 40 the same parcel is already riding the vehicle and goes to returns. The retained-stock recall example stores at 95, accepts a request at 400, retrieves by 442 and returns by 479.

## Evidence and conservation

A script records a receipt for each value or box. The observed event outcome joins those receipts in order. Kept inventory remains in an occupied physical slot unless a later actual recall removes it. Retention never allocates the parcel to a different order. Stock at completion is a separate inventory term. No accepted removal can ship.

Real requests and dropped returns share the physical return planner. Only real requests appear in the public request list and its accepted, completed and manual counts. Each dropped return records its cause on the final handling event. A problem-pallet deposit also carries that cause. Arm utilization includes all physical work. Terminal orders are Shipped or Cancelled. Cancelled orders do not create extra departures. Ordinary work already scheduled, including intake and storage of retained inventory, still drains.

The independent replay uses the original script, the event sequence, handling intervals, job destinations and pallet changes. It verifies service levels, loading boundaries, unique slot ownership, return causes and terminal records. An in-progress rack pass changed to storage carries the explicit redirected receipt. This preserves evidence of which work the arm originally selected.
