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

## Observed pilot on 50 tuning orders

All observations below are local development runs. [Independent replay](history/review_v47.md) covers all 1580 trajectories in the three panels. The [machine-readable pilot](../results/p5_flow_pilot.json) retains every scheduled group. There were no missing, stalled or invalid rows in these runs. An ok status allows documented assistance.

### E3 pilot

At the common design the last pallet sealed 9.03 seconds earlier on average with twoway versus fixed. It was earlier in 18 of the 30 comparisons and later in 12. The average difference favored twoway in ten designs. With maximum service delays of eight and sixteen seconds, it finished 0.87 and 35.57 s later on average. Oneway finished 6.10 s earlier than twoway at the common reference. The signs describe this pilot, with related draws and shared inputs. They do not establish which method will win on other orders. Every mean below includes all 30 observations.

| ID | Robots | Max s | Feed | Mode | Fixed s | Oneway s | Twoway s | Twoway - fixed s | Earlier/equal/later | Twoway - oneway s |
|---:|---:|---:|---:|---|---:|---:|---:|---:|---|---:|
| 1 | 3 | 4 | 6 | through | 7318.90 | 7302.80 | 7287.17 | -31.73 | 21/1/8 | -15.63 |
| 2 | 4 | 4 | 6 | through | 5484.83 | 5441.27 | 5451.97 | -32.87 | 19/0/11 | 10.70 |
| 3 | 5 | 4 | 6 | through | 4775.80 | 4758.53 | 4747.97 | -27.83 | 16/0/14 | -10.57 |
| 4 | 6 | 4 | 6 | through | 4262.57 | 4237.13 | 4241.17 | -21.40 | 19/0/11 | 4.03 |
| 5 | 7 | 4 | 6 | through | 3863.73 | 3848.60 | 3854.70 | -9.03 | 18/0/12 | 6.10 |
| 6 | 7 | 0 | 6 | through | 3679.87 | 3630.67 | 3643.67 | -36.20 | 22/0/8 | 13.00 |
| 7 | 7 | 8 | 6 | through | 4117.53 | 4089.67 | 4118.40 | 0.87 | 16/0/14 | 28.73 |
| 8 | 7 | 16 | 6 | through | 4674.67 | 4676.40 | 4710.23 | 35.57 | 8/0/22 | 33.83 |
| 9 | 7 | 4 | 2 | through | 5754.03 | 5765.57 | 5603.97 | -150.07 | 28/0/2 | -161.60 |
| 10 | 7 | 4 | 3 | through | 4506.37 | 4440.80 | 4382.60 | -123.77 | 26/0/4 | -58.20 |
| 11 | 7 | 4 | 4 | through | 4066.27 | 3991.50 | 3997.73 | -68.53 | 24/0/6 | 6.23 |
| 12 | 7 | 4 | 6 | stock | 7877.13 | 7736.87 | 7765.37 | -111.77 | 30/0/0 | 28.50 |

Secondary mean differences at design 5, in the same direction, were 0.00 s of total lateness, -281.40 s of waiting, 19.80 s of empty motion, 0.8037 s of negotiation computation and 1.8395 s of total simulation computation. These diagnostics do not change the primary endpoint. [All 360 matched triplets](../results/p5_e3_pilot.csv) include individual measurements.

### E5 pilot

The 280 cases cover ten warehouses at every factor and level. The recorded losses, duplicates, collisions, stalls and late seconds were all zero. The 40 calls comprised ten for robots and thirty for rack arms. The intake, outbound, cart and failed extraction categories were zero. There were 148 manual movements and four operator-held cartons. Three followed an interrupted delivery and one followed a pre-pick interruption. The call count, operator-held count and manual movement count describe different events. The ledger retained 400 of 400 completed burst withdrawals. A reduction in pallet count can reflect removed freight.

| Factor | Mean pallet change, none | Light | Medium | Heavy | Calls by level, none/light/medium/heavy |
|---|---:|---:|---:|---:|---|
| risk | 0.0 | -0.3 | 0.1 | 0.0 | 0/0/0/0 |
| robot | 0.0 | 0.0 | 0.0 | 0.0 | 0/0/0/10 |
| rack | 0.0 | 0.0 | 0.0 | 0.0 | 0/0/20/10 |
| urgent | 0.0 | 0.0 | 0.0 | 0.0 | 0/0/0/0 |
| closure | 0.0 | 0.0 | 0.0 | 0.0 | 0/0/0/0 |
| energy | 0.0 | 0.0 | 0.0 | 0.0 | 0/0/0/0 |
| burst | 0.0 | -0.2 | -0.3 | -0.4 | 0/0/0/0 |

The risk panel preserves the same physical carton probabilities for evaluation. The label swaps can change the selected arrangement. The two columns below are the mean initial ERC per warehouse using the scoring labels shown.

| Level | True labels | Planning labels |
|---:|---:|---:|
| 0 | 6.459 | 6.459 |
| 1 | 8.367 | 6.225 |
| 2 | 10.898 | 5.841 |
| 3 | 15.945 | 6.393 |

[All stress observations](../results/p5_e5_pilot.csv) distinguish interventions by reason, extra decks created and the final net change from the matched zero-level control.

### E8 pilot

All 30 cartons have seven distinct residence windows. All 210 withdrawals completed. The largest mean elapsed time occurred before arrival. Its mean of 1061.1 s consists of 723.0 s waiting for physical arrival and 338.1 s afterwards. On the two pallet locations every observation required more machine moves than its matched no-request run. Sealed pallets had the largest mean increase in moves. Open pallets had the larger mean elapsed time of the two. These observations do not support an assertion that all measures peak after stacking.

| Location | Trials | Mean s | Median s | Range s | Mean move change | Increased moves | Other lateness change, s | Mean pallet change |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| expected | 30 | 1061.10 | 1074.5 | 58 to 2017 | -4.00 | 0 | 0.00 | -0.067 |
| inbound | 30 | 183.90 | 171.5 | 39 to 372 | -4.00 | 0 | 0.00 | -0.067 |
| rack | 30 | 100.43 | 98 | 77 to 155 | -1.53 | 4 | 0.00 | -0.033 |
| robot | 30 | 57.63 | 34 | 18 to 132 | -3.10 | 1 | 0.00 | -0.067 |
| feed | 30 | 29.20 | 31 | 20 to 38 | -0.40 | 4 | 0.00 | 0.100 |
| deck | 30 | 255.33 | 254.5 | 28 to 545 | 7.83 | 30 | 0.00 | 0.100 |
| sealed | 30 | 167.93 | 159 | 78 to 338 | 8.57 | 30 | 0.00 | 0.067 |

Of the 30 sealed cases, 27 were closed and three were reserved for loading. All three requests preceded Load. Negative changes include avoided transport or a deck that is no longer needed. [All single requests](../results/p5_e8_pilot.csv) retain the original resolution and request times.

### Computer time for planning

| Pilot | Checkpoints | Wall s | Checkpoint work s | Longest s | Estimate for 500 orders, s | Estimated hours |
|---|---:|---:|---:|---:|---:|---:|
| S14 | 360 | 18122.215 | 18091.688 | 77.531 | 180916.88 | 50.25 |
| S15 | 280 | 5189.996 | 5167.851 | 198.794 | 51678.51 | 14.36 |
| S16 | 10 | 3665.125 | 3642.214 | 523.458 | 36422.14 | 10.12 |

The combined projection is 269017.52 s or 74.73 serial hours. This is ten times the summed pilot work. It assumes similar warehouse sizes, reuse and machine load. S14 overlapped S15 and then S16. Adding stage wall times double-counts that overlap. The estimates exclude the independent control runs. Only tuning orders were read for these experiments. No evaluation order was sampled to form this estimate.

## E3 amendment after the ten-warehouse pilot

The new condition was chosen after inspecting the ten pilot warehouses. The final 500 orders were not examined. Design 5 stays first. Design 10 was already simulated in S14. The amended analysis reads the same final seal times without running that stage again. Both designs use seven vehicles, four seconds of maximum handling delay and through notice. Design 10 has three feed positions per lane. The [outbound study](outbound_station_study.md) found that six centers span 5 m. For the amendment's separate 0.9 m offset, a base opposite the middle of three one-metre-spaced positions is at most sqrt(1^2 + 0.9^2) = 1.345 m away in plan. The same calculation for four positions gives 1.749 m, leaving about 1 mm of the nominal 1.75 m reach. The three-slot motivation therefore assumes a centered bank. The S14 addresses and earlier base study are unchanged. This calculation does not validate a complete trajectory.

Each of the ten units is a paired mean of three matched arrivals. The two primary differences allocate 0.025 error probability each for nominal 95% family coverage. Secondary contrasts against one-way supply use descriptive 95% intervals. The [analysis plan](analysis_plan.md#primary-interval) makes BCa primary and retains percentile and studentized intervals. The results below are seconds on tuning data.

| Role | Design | Positions | Second method | Pairs | Two-way minus second | Marginal level | Percentile | BCa | Studentized |
|---|---:|---:|---|---:|---:|---:|---|---|---|
| Primary | 5 | 6 | Fixed | 10 | -9.03 | 97.5% | [-39.57, 23.50] | [-37.28, 25.75] | [-43.25, 41.55] |
| Primary | 10 | 3 | Fixed | 10 | -123.77 | 97.5% | [-154.13, -88.37] | [-151.08, -83.26] | [-159.09, -36.13] |
| Secondary | 5 | 6 | One-way | 10 | +6.10 | 95% | [-7.00, 21.60] | [-5.39, 24.59] | [-7.08, 33.60] |
| Secondary | 10 | 3 | One-way | 10 | -58.20 | 95% | [-98.60, -15.37] | [-96.73, -13.69] | [-105.62, 1.02] |

The six-position mean against one-way is adverse. Its sign remains visible. At three positions the secondary BCa and percentile intervals exclude zero, while the studentized interval reaches +1.02 s. This difference remains visible under the BCa convention. Neither subgroup choice nor interval sensitivity supports a general claim.
