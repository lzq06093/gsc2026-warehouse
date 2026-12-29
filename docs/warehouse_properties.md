# What changes when the same warehouse input is transformed?

These are paired synthetic tests of the island scheduler. Each pair changes one aspect of its input. The test compares the resulting events, deliveries, routes, deck changes, recalls, problem cartons and order reports. The warehouse rules, data selection, layout and earlier evidence stay fixed. This is a test of the implementation on these cases. It gives no performance estimate for customer orders.

## The five questions

| Change | What is compared | Number of original warehouses |
|---|---|---:|
| Rename cartons | The same physical order and plan, with every carton reference changed consistently | 200 |
| Delay the inputs by whole truck periods | First the literal translation, then the separate absolute-calendar prediction below | 200 |
| Enable one more unused slot | Identical operational history, with neither an extra reservation nor storage in the added address | 200 |
| Move both due dates later by the same amount | Identical operations and new due dates, with lateness recomputed from shipment | 200 |
| Reverse two scanner entries | Identical histories including the two distinct problem assignments | 200 |

The [comparison table](review_v60.md) records the five outcomes. Keep the two time claims separate. The first fails even in a one-carton warehouse. The second predicts why.

### Identity and order

Cycle the numeric suffixes separately inside each order. For an order with three cartons, 001 becomes 002, 002 becomes 003 and 003 becomes 001. MATLAB changes the labels on the original objects. It retains dimensions, mass, arrival, risk metadata and placement for each physical carton. The independent Python scheduler numbers physical rows sequentially, so the last physical row moves to the front and the pallet references are rotated. The distinct arrival times prevent a change in input row order from deciding an arrival tie. The plan is prescribed in each pair. Nothing here proves invariance under a different packing plan or an order-ID change that breaks a due-date tie.

### Two interpretations of a time shift

Translate every external arrival, order release notice, due date, scripted stop start and request by one, two or three truck periods. Durations are unchanged. All first external events are strictly after zero. On the existing map the first truck opens at second 1200 and leaves at 1800, even if no external input has arrived. Consequently the complete history fails the literal shift. In the 200 tests the shifts cover 67 single, 67 double and 66 triple periods. This adds 399 empty cycles or 798 events.

The second check predicts the entire history with the original calendar. The Python reader creates the additional opening and departure records, moves each later time, extends each stationary prefix and calculates the new event identifiers. MATLAB checks the format and contents of the extra records, verifies that vehicles stay at home, then removes those prefixes and reverses the time and serial mapping. Every original event must remain in order. Neither comparison ignores the extra events.

The first truck identifier is the count of orders plus the count of cartons plus one. The last initial identifier also includes two events per stop and one per recall. Every extra cycle allocates an empty departure and a new truck opening. The first opening corresponding to the original run therefore uses the last initial identifier plus twice the number of inserted cycles. Later dynamically allocated identifiers move forward by that same increment. External events retain their initial identifiers.

### Slot, date and scanner boundaries

The spare-slot test enables the next address in the existing one-based prefix of 440 slots. Both warehouses accept all test cartons. Each original has 8 to 439 slots and at most eight cartons. The test observer checks the new address after each event and scheduling batch, and the independent record check looks for the address in storage completions. Separately, an intentionally useful third slot changes the destination and timing in the two-carton example below. The spare-slot claim does not cover it.

For a common increase in both due dates, the ordinary priority order stays the same. The expected lateness is the positive part of shipment time minus the new due date. A zero floor matters. In the last test the label table contains a mismatch on carton 001 and an unreadable label on 003. The two complete records exchange order, without swapping the failures between cartons.

## Hand calculations

All clocks below are model seconds. The [small records](../tests/fixtures/properties.json) also preserve the event identifiers, coordinates, paths and final reports.

1. **Direct supply.** The order becomes known at 1 and one carton arrives at 10. The unload ends at 10 + 18 = 28. R1 covers two cells and picks for eight seconds, so pickup ends at 38. Sixteen cells and an eight-second drop give 62. Scan and placement finish at 64 and 82. Conveyance finishes at 142. The truck opens at 1200, loads at 1260 and departs at 1800. A due date of 1600 gives 200 s late. Changing it to 1950 gives zero. A full-period shift instead puts the first original input at 1801. The shifted warehouse already has the empty truck records at 1200 and 1800. The carton leaves at 3600.
2. **Delayed order notice.** With the same arrival and notice at 400, pickup still ends at 38. A five-cell trip and eight-second drop yield 51. Shelving at K1 ends at 93. Retrieval ends at 442, pickup at 458 and feed drop at 478. Scan, placement and conveyance give 480, 498 and 558. The ninth available slot has no part in this path.
3. **Two cartons and a useful third address.** Arrivals at 10 and 11 feed the two belts at 28 and 29. Pickups end at 38 and 47. With two addresses, the second carton takes 14 travel seconds and eight drop seconds to K2, then 42 for shelving, finishing at 111. K3 takes five travel seconds, finishing at 102. The extra address is used, so the guard rejects this pair. With only the names rotated, the first pickup is recorded as C1-002 at 38 and still weighs 4 kg.
4. **Already missed a truck.** The single stored carton receives its order notice at 1250. The first opening at 1200 has passed. Retrieval, pickup and feed drop finish at 1292, 1308 and 1328. Placement ends at 1348 and conveyance at 1408. The next opening is at 3000, with shipment at 3600. Three periods later the shipment is at 9000. The due date also moves by 5400 so both runs are 2000 s late. This boundary control is separate from the random panel.

## Reproduce the checks locally

The index runs from 1 through 1000, cycling through the five rows of the table. The shared seeded permutation has length 512 and seed 2027600000 plus the index. Each base has one or two orders, two to eight cartons, one to seven vehicles and a prescribed single-layer plan. Some include a scripted stop, a scanner problem or an early recall. No extraction reply is needed. The full random panel ships on the first available loaded departure. Use the fourth hand control for a missed opening. Active priority overrides, cart transfer, recovery during extraction and custom dispatch algorithms are outside this comparison.

1. Run `python -B tools/reference_properties.py` to regenerate the hand examples and the [reference counts](../tests/fixtures/property_totals.json). This uses the Python simulator only.
2. With an existing local out directory, run `python -B tools/reference_properties.py --write-bank out/property-pairs.jsonl`. Choose an unused file. The tool refuses to overwrite it.
3. In MATLAB, add `tools` to the path and call `compare_properties('out/property-pairs.jsonl',1:500)` and `compare_properties('out/property-pairs.jsonl',501:1000)`. Keep both returned directories. Every pair runs the original model twice. The spare-slot variant also has a separate observer run. The observer must reproduce the same events, jobs and paths.
4. Run `python -B tools/reference_properties.py --replay BANK FIRST SECOND`. Supply the same input bank and the two results.jsonl files in order. This pass checks both MATLAB observations against the stored records and reconstructs ownership at every event clock plus the initial and final samples. It calls no scheduler. Use `--audit` with the same arguments to repeat the check with freshly generated Python simulations as well.

A result line includes the actual MATLAB event log, job records and compressed vehicle paths for both sides, a digest of the source pair and 13 numeric facts. In order they are the literal and predicted comparison results, two event totals, two job totals, two end times, two sums of late seconds, then the original request, problem and shelving counts. All deviations remain visible. A failed literal clock comparison is never reported as a success of that claim.
