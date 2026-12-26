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
