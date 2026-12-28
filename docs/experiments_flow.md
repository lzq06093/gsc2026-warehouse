# Tuning-only whole-warehouse experiments | pilot

## What is fixed

This is development evidence on ten consecutive groups of five tuning orders. All trials and exported tables are marked pilot. No final evaluation has been authorized. The same selective reader as v46 authenticates the 50 tuning ranks and supplies a numeric input file to each fresh workspace. The three stage constructors only accept tuning. A future final run must use the common finalOrders reader and a matching approval. The allowed experiment names include E3, E5 and E8. No simulator in these stages calls the final reader.

The production island map, 440 slots, seven home positions, traffic planner, dual infeed, three outbound stations, heavy-zone equipment, real warehouse plans, arm extraction and inspection rules remain active. Priority is available, with normal service unless a treatment specifies urgency. The optional trailer, battery, outages, closures, changes and labels are off unless called for. Treatment controls are in [decisions](decisions.md). These choices came before the matched pilots. No gate order is used for a new treatment.

Use warehouse number g from 1 to 10 and arrival draw d from 1 to 3. The root seed is 2027470000 + 100 times (3 times (g - 1) + d). For order j in input order, permute the box sequence with seededOrder and root plus j. Use the map arrival gap for every carton. For through, notice is at zero. For stock, round the last arrival plus one truck period up to the next multiple of the period. Deadlines use notice plus the first deadline offset and successive truck periods. Neither service rules nor modeled clock values depend on elapsed computer time.

### Vehicle perturbations

The original lane geometry and addressing remain intact. Only the first feedLimit addresses of each lane are usable. Physical capacity is independent of the six-carton negotiation window. Service actions use one-based carton position i, purpose p (store, supply, return, reject) and handling phase h (pickup, drop). Select draw 8(i - 1) + 2(p - 1) + h in seededUniform with delay seed root + 10. Repeated occurrences of the same logical action get the same delay regardless of which vehicle handles them, when or in which order. Use floor((maxS + 1) times the draw), including both endpoints.

Route search reserves the nominal service time, eight seconds on this floor. At a missed completion a ServiceWait observation records unchanged custody. The robot stays at its service cell. Invalidate speculative suffixes for the whole fleet, retain healthy services already in progress, and reschedule as for a temporary stop. The delayed completion owns the physical pickup or drop. Invalidate again on recovery. If a real failure interrupts handling, restart the service. A pending pickup or drop does not disclose its new deadline to the supply model. At an overdue operation, prediction uses the present time for the missed clock. An uncommitted next route keeps the existing unavailable estimate. Zero jitter and the normal full lane width have no effect on the histories.

### E3. Does consultation shorten completion?

The primary outcome is **twoway minus fixed, in seconds from warehouse time zero to the last pallet seal**. A negative number favors twoway on this outcome. This definition includes pre-notice stocking. Do not substitute departure, final delivery, last placement or computation time. The oneway contrast, tardiness, lane idle seconds, empty vehicle movement, negotiation cost and runtime are secondary. For waiting and travel use the previously defined supply pilot conventions. Sum late seconds over the five orders.

Run a matched fixed, oneway and twoway triplet for every combination of group, arrival draw and design. Each method receives the same arrival pattern, delays, deadlines and source cartons. Require equal initial layout digests, pallet counts and true ERC. A method can permute eligible placements under the existing rule. Keep any slower outcome. A missing primary partner makes the contrast unavailable. Do not average the surviving subset.

| Design | Robots | Maximum delay, s | Feed positions | Mode |
|---|---:|---:|---:|---|
| 1 to 5 | 3 to 7 | 4 | 6 | through |
| 6, 7, 8 | 7 | 0, 8, 16 | 6 | through |
| 9, 10, 11 | 7 | 4 | 2, 3, 4 | through |
| 12 | 7 | 4 | 6 | stock |

Design 5 is the single common reference. There are 360 checkpoints and 1080 physical runs. Report 30 paired observations per design. Repeated draws on one warehouse are related.

### E5. What happens under stress?

The first through draw, fixed supply, full lanes, seven robots and no jitter are common. Run the four levels of each stressor on all ten groups. Each stressor retains its own zero-level control, including battery operation starting full for the battery series. There are 280 checkpoints. See stressLevels for the executable table.

| Factor | None | Light | Medium | Heavy |
|---|---|---|---|---|
| High-risk labels swapped | 0% | 20% | 50% | 100% |
| Robot unavailable | none | 120 s | two for 600 s | one permanent |
| Rack arm unavailable | none | 300 s | two for 900 s | one permanent |
| Urgent orders | 0 | 1 | 2 | 3 |
| Aisle closure | none | 300 s | 900 s | two for 900 s |
| Initial charge | 100% | 60% | 40% | 20% |
| Clustered recalls | 0% | 2% | 5% | 10% |

Swap disjoint high and low labels within the original order. Round the exposed high count to the nearest whole carton, half up. Draw the two permutations with root plus 30+j and 40+j. Planning uses the perturbed labels and probabilities. Evaluate the initial placements under the true probabilities as well as the estimates. Do not retune P1.

Draw distinct failed units with root plus 11. Use all active vehicles. The rack series draws from ordinary islands only because the outage model does not support permanent removal of the sole heavy-capable island when required. This is a REVIEW decision. Start incidents at successive multiples of the truck opening interval. Close one cell per segment on the inbound columns at the first dispatch row. Urgency uses a prefix of the permutation with root plus 12, without the optional cart. For a burst draw unique cartons across the full group with root plus 13. Round half up. Use the next seed to place them in one 60 s window beginning at twice the truck opening span.

Record losses, duplicates, collisions, stalls, late time, initial and final pallet counts, splits and extra decks. The signed pallet change uses that factor's own untreated warehouse. Separate robot, intake, rack, outbound and cart rescue calls from failed extraction calls, manual handling operations, held cartons and intake rejections. Some categories can overlap at the carton level. The handoff count is a count of calls.

### E8. When is a single withdrawal most expensive?

Use the same first draw and control options as E5 without an incident. Run each warehouse once without a request. Rebuild residence intervals using the v35 rule, restricted to exposure after notice. Require at least four seconds and a midpoint rounded down. The seven locations are expected, inbound, rack, robot, feed, open deck and sealed deck. A load reservation before the Load event is still sealed. Completed loading is outside the scope.

Intersect eligible carton sets across the seven places. For slots q=1,2,3 prefer an unused order when available, then choose the first item in the permutation of input-sorted candidates using root + 60 + q. Use the first eligible interval of each type on that same carton. The seven runs start independently. REVIEW: substituted places would break the same-carton contrast, so an unavailable slot is marked explicitly. Never expose more than one recall to one run. The ten checkpoints include ten original baselines and 210 requested slots.

Measure completed request latency, incremental machine transports, the signed change in other orders' total late seconds and the signed pallet count change. One unload, rack store, rack retrieval, vehicle delivery, placement, problem sort or executed box transport within the extraction call counts once. Do not count empty travel, scans or the return notice following an extraction twice. The baseline for each difference is the same warehouse with no withdrawal. Retain the direction even when an early request waits longer than a post-pallet request.

## Independent checks and recovery

For each run preserve the dispatch history, transfers, reservations, tracks, request receipts, supply transcript, placement revisions and arm steps locally. The checkpoint contains a SHA-256 link to its history in the session's receipts folder. The original stage workspace is needed for full local replay. Never place a source order file or a permission in that folder. A completed checkpoint can be reused. Session breaks continue in the original directory. A recorded stall, error or missing target stays in the output. A missing checkpoint is a failed run of the framework.

Traffic, custody, feed usage, handling clocks, current positions and elapsed service are checked from input and recorded actions. Check the actual station steps against the geometric replay. Independent Python recomputes every E3 trajectory. E5 uses 94 of the 280 indices from seed 20274751. E8 checks all ten reference histories and seven of the 21 non-baseline slots per building using 20274760 + g. Replay all saved histories even outside this sample. Exported CSVs are organized by checkpoint and include failure information. For a 500-order planning estimate multiply summed pilot checkpoint work by ten. This accounts for repeated arrival seeds in E3 and the complete location panel in E8. Exclude initialization, independent verification and export overhead.

The online simulation uses the existing frozen planner. A small process-local cache stores only exact repeated planning inputs, keyed by order and box identities, all dimensions, quantities, permitted rotations, weights, high-risk flags and recall probabilities. Custody and travel state stay in the warehouse. Elapsed times include actual cache reuse. Total computer time is descriptive.

## Hand checks

1. Synthetic case 3 starts with a direct supply of input carton 1. Pickup is logical draw 3. With seed 2027473013 the uniform is 0.4464912018436403. At maximum 11, floor(12 times that value) is five. The nominal pickup clock 38 becomes 43. The recorded vehicle remains at the origin through this clock. A different vehicle or travel prefix cannot change this draw.
2. With two positions on a lane of six, the three legal address pairs are (1,2), (7,8) and (13,14). Address F1-3 is not usable. The representative supply window still contains up to six cartons. In the separate matched clock example, seals 100, 92 and 95 give primary -5 and secondary +3.
3. A single candidate with seven four-second windows starting at 0,10,...,60 has midpoints 2,12,...,62. There is only one matched slot. Removing one second from the last window invalidates the whole match. A request at 60 resolved at 80 has latency 20. If transports change from 10 to 13 and the other order's late time from 1 to 4, both deltas are +3.
