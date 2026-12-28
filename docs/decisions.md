# Local implementation decisions

- v34. Use the user's 02:30 JST cutoff on December 30, matching the final handoff section. The earlier table gives 03:00.
- v34. Select sample positions by integer floor including both endpoints and use the global concatenated order for the 200 external controls. This keeps the selection deterministic.
- v34. Preserve complete scene JSON lines inside two gzip and base64 envelopes to meet the per-file size limit without dropping fields.
- v34. Use the existing layout switch and replace the superseded island rejection assertion with a positive island case and a negative unknown-layout case. Rows retain their original tests.
- v34. Use two consecutive full takes with a near-face cutaway. This exposes the actual end effector without moving the station.
- v34. Refer to the final evidence commit by its branch and unique commit subject in the tracked review. Resolve the full hash in the independent progress ledger after committing to avoid a self-reference.

- v35. Use O01 through O05 and local box ordinals to keep physical inputs and original identifiers out of the reports.
- v35. Treat the first scan start as the end of feed waiting and merge adjacent intervals in the same category. This preserves uninterrupted inbound and sealed residence.
- v35. Prefer unused orders for the actual place after fallback. Keep the chronological interval order within an input box.
- v35. Count inventory at every event and at every distinct event second after the simultaneous batch. Use a second station replay immediately after the decision to preserve its exact input.
- v35. Keep check 1 strict when a whole order disappears into defective labels. Only a request for every box permits an Empty order.
- v35. Hash ordered ASCII records with a trailing LF per record. Store raw busy seconds beside fractions to make rounding reversible.
- v35. Reserve one launcher attempt per series and keep any unfinished checkpoints. Rehearsal and synthetic outputs are separate.
- v35. REVIEW. The mandatory legacy S6 and S7 comparisons materialize all 200 gate ranks. Honor the explicit v35 embargo on ranks 121 through 200. Check untouched evidence and report bytes and defer the two full legacy comparisons until the restriction permits them.

- v36. Keep heavy order identity with the original order even after splitting. Decide sealed fetch eligibility from the remaining contents.
- v36. When no queued deck can use a free lane, release the next eligible order until there is a match or none remain. This avoids blocking ordinary work behind a heavy-only queue.
- v36. Pilot neighbors come from the same partition with rank distance then lower rank as tie breaker. Sort the group by rank and use the through schedule for case 2 to avoid granting the target priority.
- v36. Measure wait to the first completed placement from the later of notice and last arrival. Attribute exchanges and recalls to the initiating order.
- v36. REVIEW. Keep the two old 200-order comparisons pending because this release also excludes ranks 121 through 200. Retain every earlier checksum.

- v37. REVIEW. O-OUT at 16500 mm is a service mark. Stop the vehicle center at 16000 mm so a 2000 mm load stays within 17000 mm. Assume a 500 mm dock reach. Preserve conservative marker travel times.
- v37. REVIEW. Treat the x = 27500 storage stands and outside queues as off-aisle endpoints. Apply the continuous corridor bound to the cart and its carried cargo.
- v37. Use completion, request, arrival and dispatch order for the separate aisle. Use stable input order for equal request and arrival times. Cancel reserved loads on an earlier recall.
- v37. Count a return to the entrance as a bounded empty trip. Keep it in cart busy time. Exclude ordinary intake holds transferred to the dedicated aisle from ordinary totals.
- v37. The optional view adds a 300 pixel panel to the right without changing existing dimensions or coordinates.
- v37. The two legacy comparisons deferred in v35 and v36 ran on isolated clean snapshots after the v37 phase began. All four invocations returned zero. The historical review files retain their original time-specific status.

- v38. REVIEW. With mixed active classes the last lane takes the highest ranked eligible order even if a lower ranked heavy order waits. Heavy orders still require that lane. Retain heavy-first for all-normal and disabled schedules.
- v38. Release all eligible mixed-class orders before forecasting at each decision second. Reorder after each promotion. This gives the prefix rule the complete waiting queue.
- v38. Use the arrival seed 20270800 + 10g + j for group g and order j in all four matched runs. Use the v35 stock and through schedules without stops or calls and keep other options at defaults.
- v38. Compare last shipment time for accepted goods and list held boxes separately. Count a later departure once per order and show the number of missed trucks as a signed delta.
- v38. Mark input class by shape and print the current level separately in a 278 pixel panel so timed promotions stay visible.

- v39. REVIEW. Use the urgent input label for prospective IN-2 routing. Eligibility ends when ordinary unloading starts, preserving in-flight handling even if notice arrives during the lift. Only an actionable order notice permits assignment.
- v39. Complete a committed collect lift before acting on a request received during the lift. The existing extraction handles it at OUT. An earlier request still uses the belt.
- v39. REVIEW. At the outbound transfer, hold a cart pallet containing a configured label fault for human inspection. E1 bypasses ordinary outbound scans. Do not permit a known fault to load.
- v39. A loaded or empty trip records its completion in the event stream. The cycle log, motion starts and one-second CartRetry events identify earlier reservations. Keep the final step on disruption and search again after any other interrupted step.
- v39. Minimize safe arrival time, then step count. Resolve ties backwards by waiting first, then predecessor column and row. Retain the terminal footprint.
- v39. REVIEW. Preserve the two-by-two footprint and the parking exclusions whenever E1 is enabled. Keep the zero-scan identity check on an ordinary route clear of the dock. Other routes can change at the occupied cells.
- v39. REVIEW. Preserve the v38 ranks, levels and permutations with common heavy hardware. Use the largest uniform integer gap up to the normal cadence that fits orders 1, 2, 4 and 5 before second 900. Order 3 starts at 900 exactly. Choose this schedule before running the pilot.

- v40. A nonempty script activates the complete waiting list on the current island model. Priority off treats all classes as normal. Empty scripts retain the legacy behavior.
- v40. Use one OrderChange event per input row with ordered per-box receipts. Preserve the script in the configured map for independent replay. Keep a separate internal work list for shared extraction mechanics.
- v40. A supply reservation at the incoming belt still leaves the parcel on the belt. Retire that unpicked job and replan the robots without changing any travelled step.
- v40. Convert an active rack input bypass to storage at its original completion time and mark the completion redirected. Preserve the earlier retrieval selection in replay.
- v40. REVIEW. During an E1 intake lift a dropped parcel still belongs to IN-2. Finish the occupied interval as CartStay and unload it for storage. Committed E1 pallets keep their route after a class change.
- v40. REVIEW. A newly urgent order with an accepted parcel already at IN-1 uses ordinary service to avoid moving freight between doors without a transfer. Keep the cart for eligible orders at IN-2.
- v40. Stop counting a cancelled order toward later trucks. Drain accepted arrivals and all physical requests even when no further order can ship.

- v41. Count one call per uninterrupted incident reaching its alarm and log each staff movement separately. Adjacent intervals have separate clocks because their repairs are explicit events.
- v41. REVIEW. Reject an input withdrawing the entire fleet even when all individual failures have finite repair dates. A vehicle removed at the alarm never returns.
- v41. REVIEW. Abort a failed carrier step at the last complete anchor. A closure alone permits completion of a committed step. This avoids giving partial grid coordinates to subsequent reservations.
- v41. REVIEW. Keep an already selected urgent U2 batch together through a short outage. Rescue sends partial cargo to HOLD and moves remaining transferable receipts to the healthy door. This prevents undocumented transfers between doors.
- v41. REVIEW. A blocked full rack input or retained head can require a logged 60 s manual move to its reserved slot before useful work can resume. No output can exceed two boxes.
- v41. REVIEW. If a sort is in progress at the alarm, send its box to HOLD and close the provisional issue deck. Cancelled reservations must never count as completed placements.
- v41. A restart is the next observed service start for the affected box or pallet, including transfer to another machine. A value of -1 means that no restart was observed. A direct staff handover is a terminal outcome.

- v42. Require a full stationary second at the home charger to earn charge. Movement into home still consumes energy. A failed vehicle at home draws energy until recovery or removal.
- v42. Count home top-ups separately from mandatory sessions. Keep the clock running to the end of mandatory charging and report the last shipment separately.
- v42. REVIEW. An already-low start warns on the first away second if still low. An emergency floor or failed dispatch feasibility check overrides the ordinary quota. A running job continues to completion.
- v42. REVIEW. Keep the original rack or feed reservation across a pre-pick outage, even when the only robot is unavailable through a lane release. This resolves a stale shelf claim and a changed feed exposed by the one-robot corpus. A return or invalidated deck can free the claim.
- v42. Use all ten paired v38 tuning groups in both arrival modes with priority on. The mixed percentages are 10, 15, 20, 30, 50, 80 and 100 permuted by group.

- v43. Check all vertical predecessors, then reuse the inherited support certificate across linear extensions. Its contacts cannot vary when overlapping lower members must precede every insertion. Independently check every realized prefix.
- v43. Snapshot other-lane claims before tentative cleanup. Preserve prior pickups, rack retrievals and in-flight scans. If the scanned member is removed, do not lock the next box.
- v43. REVIEW. Use the first feed as the representative unbooked destination and the actual reserved completion for booked deliveries. A carried storage task first finishes its reserved storage transfer in M3. Existing physical FIFO heads and active retrievals precede uncommitted work.
- v43. REVIEW. Future repair durations are hidden. Apply a one-horizon charge to unavailable service and estimate charging from current energy. The predictor excludes future congestion and new interruptions.
- v43. Use lexicographic order for equal costs across all rounds. Query each candidate at most once. A round with no new question does not increment the count.
- v43. REVIEW. The requested enumeration measures the earliest fixed sequence, not the best adaptive policy. Report negative gaps as faster than the static reference, with equality counted separately.
- v43. Count arm waiting only while a pallet occupies a lane, excluding busy service and exchange time. Count all moving empty intervals including returns. Preserve per-decision computation times in integer microseconds.

- v44. REVIEW before implementing recovery, 2026-12-27 16:18 JST. The first opposed sample hit the horizon in 50/200 runs. In opposed 3 both engines reached 86400 with all 12 feed positions occupied by the other lane's work. Removing any of the 12 boxes, either order or any one of the three arm interruptions breaks the cycle. When both receiving arms are healthy and idle, both pallets are unstarted, both feeds are physically full of the other pallet's next complete window, and no such piece is assigned, returning or incompatible with the new lane, exchange the two empty pallet assignments before starting either scan. No box, reservation or trajectory changes location. Both heads become immediately accessible, and the inverse exchange cannot satisfy the foreign-window condition. Log both admissions. Leave every other case unchanged.
- v44. A light synthetic carton in tight sample 92 needed island eight due to its geometry. Enforce legal side pickup for the ordinary members of this exact-capacity family and rerun the entire family. Keep the failed input record separate from stalls.

- v44. REVIEW. Count pending physical work, excluding retained stock and completed decks awaiting a scheduled truck. Use earliest longest half-open gaps. End a motion run on a pick or drop even if there is no intervening stationary second.
- v44. Use an additional stratified 2000 controls beside the 200 longest distinct trials. Pilot groups use only the tuning ranks. Keep reciprocal vehicle cells as a separate physical probe. Count any transient failure of the immediate head-space premise and its duration even when progress resumes.
- v44. REVIEW. Directed opposed 3 step 2 disproves unconditional immediate space. Preserve the case, the failed checks and the conditional claim. Do not exchange any deck whose feed contains a pending return.
- v44. REVIEW. The directed pilot exposed two false return-time errors for already sorted label failures. For fixed request scripts only, require a mismatch or unreadable scan and a matching problem-pallet sort. Completion is the later of the physical sort and the request. The original gate selection and replay branch are unchanged.
- v44. REVIEW. Mixed 9297 and 7153 exposed an incorrect interrupted item in the Python restart ledger. A proposed E1 pallet has no physical contents until the first Collect succeeds. Use the actual carton under lift until a deck exists, retaining the existing pallet rule afterward. The staffed fallback in 9297 resumes the carton after 600 seconds. Repair in 7153 resumes it after 599 seconds. No scheduler decision changes.

- v45. REVIEW before any rehearsal or evaluation. Keep the v30 rule that an unreadable label reduces the order by one only on a verified three-scan failure, removal from the shipping plan and placement on the problem pallet. Never allow shipment or arbitrary exclusion of such a box. List these automatic reductions separately from edits, and also show the literal edit-only shipment comparison. Check the physical custody of every box, including cancellations and human moves.
- v45. Both parts use seven vehicles, the island plant, heavy service and priority. Normal is the initial class unless an exception explicitly changes it. Each seed is prefix times 10000 plus 100 times the scenario and a two-digit draw. The three methods share the same arrivals, risks and exogenous schedules. Preserve all five real orders subject to the v35 400-box cap. A separate sixth order represents the three synthetic heavy cartons in B17 and B20. Side-route loads are additional independent items.
- v45. REVIEW. Follow v35 for tuning by cycling five adjacent ranks at a time over the tuning 50. In the evaluation the offset is 120 and the steps are eight and four over the last 80 gate ranks. The attempt uses 202710 and 202711. A second attempt must preserve the original record and disclose reuse of the same gate orders.
- v45. Operational equality includes the full deterministic result, including movements, individual actions, reports and audit results. Exclude only measured execution durations and stage administration. A has two full runs per method. Compare the exact canonical placement list and unrounded ERC across methods in A1 through A5. Compute independent SHA-256 input fingerprints from the actual orders, arrival schedules, initial service, stops, requests, label injections and incident scripts.
- v45. B02 uses a seeded midpoint between pick and drop. B05 uses the midpoint of an A2 placement on a partly built pallet. B19 uses the first scan cluster of an ordinary run as a time anchor so the 600-second incident window includes physical scans even when a large order first becomes available after 600. Verify actual times. B12 makes the selected urgent order known only after stocking. B13 knows its urgent order before arrivals. B15 stratifies ten simultaneous requests by arrival band. No case is selected by cost, recovery or eventual success.

- v45. The preflight uncovered an interrupted A1 stand with no active carton in synthetic case 500. The reference now attributes that interruption to the physical pallet. Preserve the original restart rules and verify the case explicitly. A typed empty side manifest avoids assigning an incompatible struct in B18 and B20.
- v45. Store the B19 and B20 sampled observations separately from stage evidence. Films read these projections and restore the unchanged static travel lookup. Use the two independent fixed-history checks as prerequisites. One archived S10 includes the complete paired verdict, even if unfavorable.

- v45. REVIEW after the first unfavorable verdict and before the second trial. Section 4 prescribes a changed recovery rule and the same already observed ranks with 202720 and 202721. Keep every condition and the selector frozen. For the second assessment only, use the v37 automatic diversion for any size, weight or bigArm screen in every policy and incident. An empty typed manifest enables diversion without adding synthetic freight. Ordinary HOLD is the screening receipt, never evidence of shipment. Require the matching item, time and automatic terminal receipt. No bypass for unmatched or human-custody loads. The previous no-diversion computation and reports stay separately reproducible.
- v45. The second rehearsal is called practice. It uses only ranks 1 through 50, the same stride and risk ordinals as the first rehearsal, and the second seed prefixes. In the paired checks include every actual diverted unit, distinguish ordinary shipment and side shipment and forbid double counting. Compare the first and second archived bundles separately. The first unfavorable result is a prerequisite for the new one-use lock.

- v45. REVIEW before the second freeze. A synthetic missing-manifest mutation exposed a shipment-only false positive when all screens had been counted as generic HOLD exclusions. Require proof of automatic custody as well as shipment under the new recovery procedure. Keep the first predicate exactly as executed. Count a transfer in ordinary expected inventory until its actual screen, then once on the side route. Assert both sides of that boundary.

- v45. REVIEW after the synthetic check, before reserving the second S10. Case 545 B15 exposed a one-unit-in-the-last-place disagreement in the stop position. Keep the exact coordinate check. For practice and repeat, integrate the carrier's acceleration over the rising, constant and falling portions and save the interruption coordinate before adding the braking displacement. The legacy v37 reference, first control series, MATLAB motion, events and seeds are unchanged. Require exact coordinate comparison in the Python gate replay as well.
