# Warehouse timing replay (E7)

A warehouse can preserve every assignment and still miss its planned time. E7 measures this difference without re-optimizing, changing a gate, or reading the underlying orders for a new experiment. This is an open-loop schedule with closed-loop movement and completion acknowledgements. It is an equipment model, not a hardware test.

![E7 signal flow exported from Simulink](warehouse_flow.svg)

The figure embeds the actual Simulink print as a lossless PNG. The source is text so the existing UTF-8 distribution rules still apply. To open the one-carton example, use a fresh folder in a local MATLAB R2025a session with Simulink.

```matlab
addpath('src','tools')
file = rap.buildWarehouseModel(tempname);
open_system(file)
```

The saved model has a fixed discrete step of 0.05 s. Use the S17 launcher in the [review guide](review_v48.md) to run all examples without a desktop. The model uses MATLAB Function blocks, a delay, source blocks, a history sink and termination logic. It requires no additional physical or discrete-event library.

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
