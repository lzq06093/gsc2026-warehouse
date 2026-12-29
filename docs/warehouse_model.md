# Warehouse timing replay (E7)

A warehouse can preserve every assignment and still miss its planned time. E7 measures this difference without re-optimizing, changing a gate, or reading the underlying orders for a new experiment. This is an open-loop schedule with closed-loop movement and completion acknowledgements. It is an equipment model, not a hardware test.

![E7 signal flow exported from Simulink](warehouse_flow.svg)

The figure embeds the actual Simulink print as a lossless PNG. The source is text so the existing UTF-8 distribution rules still apply. To open the one-carton example, use a fresh folder in a local MATLAB R2025a session with Simulink.

```matlab
addpath('src','tools')
file = rap.buildWarehouseModel(tempname);
open_system(file)
```

The saved model has a fixed discrete step of 0.05 s. Use the S17 launcher in the [review guide](history/review_v48.md) to run all examples without a desktop. The model uses MATLAB Function blocks, a delay, source blocks, a history sink and termination logic. It requires no additional physical or discrete-event library.

## What enters the model

The synthetic inputs contain 1, 5, 12 and 24 cartons. Cases use the first, through, stocked and label-fault examples respectively. Consecutive sets of orders share arrival permutations drawn at 20274840 plus the case number. Their ordering comes from the original island simulator. Gate-three scenes 2, 5 and 17 come exclusively from the authenticated S9 result. Their rank selection, assignments and positions are frozen. No new simulation of the selection or packing rule is used for those histories.

`rap.executionOrder(W)` accepts either a completed island state or the archived record form. The scope is the seven scenarios above and compatible island histories. It rejects unknown operation codes. In particular, a new multistep extraction, battery or express-cart event would need its own execution semantics and tests. The compiler emits cell moves, stopped quarter turns, idle intervals, pick and drop service, recorded stops, thirteen independently clocked handling resources, parallel transfers and a truck queue. Every station operation retains its light event index. A carton is identified throughout. Final destinations, contents in stacking order, pallet dispatch and the event stream for each arm are replayed against the light ledger.

### Seven precedence rules

1. One resource completes its work in source order. The only merged actions are adjacent cells of one granted straight run. Crossing the cells still happens in geometric order.
2. A robot may enter a previously occupied cell only after the other robot has left. The graph uses the completed exit move, and the supervisor retains the claim through the end of that grant and its settling interval.
3. The physical producer must finish before the next operation on a carton. This includes belt handoff, pick, drop, shelving, retrieval, scanning, placement and return.
4. Producers and consumers at an address retain FIFO order.
5. The next write beyond capacity waits for removal. Door and rack belts have two places. A feed address or storage slot has one. A scan leaves a box in its feed until removal.
6. Pallet placement, conveyance and loading preserve their causal chain. A load also observes prior same-order conveyors completed by the scheduled start.
7. A released order inherits its intake dependencies. Jobs cannot begin ahead of their original launch opportunity. Arrival and notice are exogenous clocks. A preplanned withdrawal remains attached to its original item and action. The replay does not introduce a new withdrawal on a moving vehicle.

Every graph runs two cycle checks, MATLAB graph traversal and an explicit in-degree elimination. The structural audit recovers cell visits from consecutive path observations and the transfer edges from the light receipts. It fails on a missing edge even if a specific run would have waited anyway. It rejects cycles before simulation. The supervisor observes previous completions at a single discrete boundary. No inactive agent can hold an unissued reservation. Once a move starts its finite grant contains no unresolved external predecessor. Two adjacent turns cannot overlap. The lower vehicle ID wins simultaneous requests, with an already active turn retaining its resource.

The conceptual reference named in the task is Hoenig et al., *Persistent and Robust Execution of MAPF Schedules in Warehouses* (2019), DOI 10.1109/LRA.2019.2894217. The shared idea is to preserve per-robot order and inter-robot dependencies when motion timing changes. This implementation is original. Its explicit FIFO, equipment, conveyor, manifest, membership, orientation interlock and sampled geometry checks are specific to this warehouse. The comparison is limited to the concept in the offline brief. The article was not retrieved and no theorem from it is claimed.

## The sampled plant

The supervisor computes permissions from the static precedence table and the previous tick. The fleet subsystem distributes seven different packets to seven instances of one drive. The handling bank keeps two inbound, eight rack and three packing clocks. The shipment bank handles parallel transfers and the fixed loading manifest. A committed transfer completes before its vehicle may leave. A vehicle begins service only after settling. Individual pick and drop times are both 8 s. Idle time to a scheduled date may absorb delay. Explicit immobilizations last their full recorded duration.

The grant is the longest immediately authorized straight prefix, assessed at launch. The robot does not stop at intermediate cells. Reservations that arrive later wait for a new grant. A reversal uses two positive quarter turns. Each quarter takes 2 s at rest. Initial heading is east. The trajectory follows centre lines with a maximum reference speed of 1.5 m/s, rise and fall bounded by 0.8 m/s squared. The profile has a 40 mm/s velocity increment per tick. Select the shortest integer horizon whose trapezoidal area covers the distance. Scale the whole envelope down to hit the endpoint exactly. A bounded first-order response uses the exponential coefficient for 0.1 s lag. After braking allow ten lag constants to settle and verify residual below 0.01 mm. A fixed per-robot offset has radius at most 10 mm and seeded direction. Its seed is 20274800 plus the job ordinal. The offset is separate from dynamic tracking lag.

The second variant combines two changes without modifying the graph. Limit R1 to 0.75 m/s for the first 60 s after its first movement is released, including any stopped time. At expiry respect the acceleration envelope. Increase U1 service duration by 30 percent. The ledger retains delayed loads, with departure no earlier than the original departure and no earlier than the final actual load. The old truck manifest is held. No departure is backdated or assigned to an earlier trip.

## Validation

The Unit Delay is initialized from the mapped homes. At Simulink time zero the recorder writes the state after the first transition. The host prepends the common initial state. Thus row k + 1 is at physical time k times 0.05 s. Compare all 219 fields per row, including full completion counters, active grants, clocks, parameters of active profiles, commanded endpoints and headings. Only x and y admit an absolute discrepancy up to 1e-9 m. The separate Python oracle dispatches by the next event, derives a sampled speed envelope by an incremental search and independently generates poses. It compares all poses in both variants of all seven examples, including yaw.

Each vehicle is an 800 by 580 mm oriented rectangle. Broad-phase rejection uses a bound from the two circumscribed circles. A separating-axis test detects contact. The minimum among vertex-to-rectangle distances supplies the exact positive planar gap for separated rectangles. The independent verifier uses vertex projections onto edges. The near list contains every pair and tick strictly below 100 mm. This is a sampled clearance, without continuous-time or loaded-freight certification.

### Short calculations

1. A single unblocked 90 degree turn consumes 2 / 0.05 = 40 samples. Two adjacent turn requests at tick zero produce grants [0,40) and [40,80). Two perpendicular rectangles with the same y and x separation of 0.78 m leave 0.78 - 0.40 - 0.29 = 0.09 m.
2. At 2 m, 63 flight ticks give 40 times 31 times 32 = 39680 velocity units, short of the required 40000. At 64 they give 40960, so the scale factor is 40000 / 40960. At tick 20 the integrated fraction is 8000 / 40960 = 0.1953125. The total grant lasts 84 ticks including settling. There is no stop after one metre.
3. The first door action beginning at 10 s normally ends at 28 s. Under the disturbance it needs 18 times 1.3 = 23.4 s, so it releases at 33.4 s or tick 668. A robot already waiting for that carton cannot finish its eight-second pickup before 41.4 s.

## Measured E7 results on the prescribed schedules

All seven paired schedules finished in both variants. Each resource respected the original action order, every carton reached the same final location, and each pallet had the same members in the same stacking order. Neither cycle check found a cycle. No sampled vehicle overlap or deadlock occurred in these trials. The results apply to the tested inputs and equipment assumptions only.

Total time increased by 21.76% to 61.60% across the three archived schedules in normal operation, relative to the original duration. All four small synthetic cases finished by their original truck departure. For individual orders the change in last seal time ranged from 9.96% to 138.53% over all seven normal schedules. A truck departure can conceal an earlier difference at the packing stations.

| Job | Segments | Relations | Cartons | Pallets | Arm actions | Light s | Normal s | Increase | Both disturbances s | Increase |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| s01 | 63 | 60 | 1 | 1 | 4 | 1800 | 1800.00 | 0.00% | 1800.00 | 0.00% |
| s02 | 378 | 514 | 5 | 2 | 21 | 1800 | 1800.00 | 0.00% | 1800.00 | 0.00% |
| s03 | 1130 | 1739 | 12 | 3 | 63 | 1800 | 1800.00 | 0.00% | 1800.00 | 0.00% |
| s04 | 2148 | 3617 | 24 | 4 | 117 | 1800 | 1800.00 | 0.00% | 1800.00 | 0.00% |
| g02 | 21036 | 38504 | 245 | 13 | 1234 | 5400 | 8726.65 | 61.60% | 8730.50 | 61.68% |
| g05 | 26509 | 46148 | 290 | 14 | 1462 | 10800 | 13150.60 | 21.76% | 13154.45 | 21.80% |
| g17 | 19188 | 35296 | 225 | 12 | 1129 | 5400 | 8000.05 | 48.15% | 8003.90 | 48.22% |

### End of packing for each order

The denominator in each change is the corresponding light-model seal clock. See [timing records](../results/p5_e7_timing.csv) for the full values.

| Job | Order | Light s | Normal s | Increase | Both disturbances s | Increase |
|---|---|---:|---:|---:|---:|---:|
| s01 | O01 | 82 | 92.65 | 12.99% | 101.90 | 24.27% |
| s02 | O01 | 168 | 239.15 | 42.35% | 243.00 | 44.64% |
| s02 | O02 | 229 | 251.80 | 9.96% | 251.80 | 9.96% |
| s03 | O01 | 398 | 518.75 | 30.34% | 520.85 | 30.87% |
| s03 | O02 | 437 | 638.65 | 46.14% | 640.75 | 46.62% |
| s03 | O03 | 437 | 648.10 | 48.31% | 650.20 | 48.79% |
| s04 | O01 | 455 | 793.95 | 74.49% | 797.80 | 75.34% |
| s04 | O02 | 592 | 998.05 | 68.59% | 1001.90 | 69.24% |
| s04 | O03 | 379 | 622.65 | 64.29% | 626.50 | 65.30% |
| s04 | O04 | 478 | 849.80 | 77.78% | 853.65 | 78.59% |
| g02 | O01 | 1062 | 2333.75 | 119.75% | 2337.60 | 120.11% |
| g02 | O02 | 2078 | 4890.75 | 135.36% | 4894.60 | 135.54% |
| g02 | O03 | 2593 | 6065.90 | 133.93% | 6069.75 | 134.08% |
| g02 | O04 | 3008 | 7174.90 | 138.53% | 7178.75 | 138.66% |
| g02 | O05 | 3714 | 8486.60 | 128.50% | 8490.45 | 128.61% |
| g05 | O01 | 6207 | 8308.10 | 33.85% | 8311.95 | 33.91% |
| g05 | O02 | 6608 | 9165.35 | 38.70% | 9169.20 | 38.76% |
| g05 | O03 | 7473 | 11197.25 | 49.84% | 11201.10 | 49.89% |
| g05 | O04 | 7824 | 11964.75 | 52.92% | 11968.60 | 52.97% |
| g05 | O05 | 8300 | 12910.55 | 55.55% | 12914.40 | 55.60% |
| g17 | O01 | 1761 | 3802.20 | 115.91% | 3806.05 | 116.13% |
| g17 | O02 | 2639 | 5781.45 | 119.08% | 5785.30 | 119.22% |
| g17 | O03 | 2723 | 5977.15 | 119.51% | 5981.00 | 119.65% |
| g17 | O04 | 3268 | 7146.20 | 118.67% | 7150.05 | 118.79% |
| g17 | O05 | 3637 | 7820.00 | 115.01% | 7823.85 | 115.12% |

### Closest sampled approaches

The smallest observed clearance was 88.197209 mm in g17 at 6046.35 s. At that sample R1 was at (15.508277, 8.501400) m with heading 342.433599 radians and R5 at (16.490539, 8.497623) m with heading 251.955731 radians. Headings are unwrapped. The two-dimensional coordinates use the southwest corner of the floor as origin.

The [complete near list](../results/p5_e7_clearance.csv) contains 2400 vehicle-pair samples below 100 mm. Consecutive close samples remain separate. Multiply tick by 0.05 for seconds. The S17 summary also records both poses for each of these observations.

| Job | Variant | Samples | Min mm | Below 100 | At s | Pair | First centre m | Second centre m |
|---|---|---:|---:|---:|---:|---|---|---|
| s01 | normal | 36001 | 113.82536 | 0 | 28.80 | R1 / R2 | (7.494, 0.502) | (8.502, 0.499) |
| s01 | both | 36001 | 113.82536 | 0 | 28.80 | R1 / R2 | (7.494, 0.502) | (8.502, 0.499) |
| s02 | normal | 36001 | 101.62514 | 0 | 101.05 | R1 / R2 | (6.494, 0.498) | (5.498, 0.510) |
| s02 | both | 36001 | 101.62514 | 0 | 104.90 | R1 / R2 | (6.494, 0.498) | (5.498, 0.510) |
| s03 | normal | 36001 | 93.29803 | 18 | 376.05 | R3 / R4 | (6.497, 7.503) | (6.500, 8.490) |
| s03 | both | 36001 | 93.29803 | 18 | 378.15 | R3 / R4 | (6.497, 7.503) | (6.500, 8.490) |
| s04 | normal | 36001 | 94.47492 | 45 | 58.80 | R5 / R6 | (11.503, 0.502) | (12.491, 0.502) |
| s04 | both | 36001 | 94.47492 | 45 | 58.80 | R5 / R6 | (11.503, 0.502) | (12.491, 0.502) |
| g02 | normal | 174534 | 90.77079 | 560 | 7091.00 | R6 / R7 | (16.498, 3.493) | (16.501, 2.508) |
| g02 | both | 174611 | 90.77079 | 560 | 7094.85 | R6 / R7 | (16.498, 3.493) | (16.501, 2.508) |
| g05 | normal | 263013 | 97.97276 | 148 | 3360.15 | R1 / R5 | (15.507, 4.497) | (16.499, 4.501) |
| g05 | both | 263090 | 97.97276 | 148 | 3364.00 | R1 / R5 | (15.507, 4.497) | (16.499, 4.501) |
| g17 | normal | 160002 | 88.19721 | 429 | 6046.35 | R1 / R5 | (15.508, 8.501) | (16.491, 8.498) |
| g17 | both | 160079 | 88.19721 | 429 | 6050.20 | R1 / R5 | (15.508, 8.501) | (16.491, 8.498) |

The [execution summary](../results/p5_e7.json) covers 1483337 time rows across the fourteen comparisons. All discrete fields matched exactly. The maximum Simulink versus MATLAB coordinate difference was 0 m. Across the independent Python motion checks the largest absolute component error was 2.2737e-13 in metres or radians. Every near record and the minimum were recomputed by the independent rectangle-distance code.

The synchronized film uses g17, baseline. It spans model seconds 480 to 749.7, sampling six physical steps per video frame at 30 fps. The left vehicle follows the light cell interpolation. The right traces come from recorded Simulink outputs. The yellow robot is R1. Pickup and arm counts are cumulative. The interval was selected to show simultaneous travel and transfers.
