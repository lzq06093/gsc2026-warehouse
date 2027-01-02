# What the P1 results can support

The experiment estimates how many extra moves a recall might require, given a planned layout and an assumed probability for each box. It covers a single held-out sample. The [four comparisons](../results/p1_gate.md) are provisional local results.

## Assumptions and population

1. **Full knowledge of risk.** The planner and evaluator use the same synthetic recall probabilities. The planner therefore knows the model probabilities in advance. The gate experiment used only a 3% mean recall rate. It cannot estimate the effect of forecast errors, different rates or real recalls.
2. **Planned moves.** Expected restacking cost (ERC) comes from the planned positions. Every modeled move costs one unit. P1 moved no physical boxes and used static plans. ERC gives no measurement of actual moves, time, energy or money.
3. **Physical constraints.** The height ceiling of 1,500 mm and load limit of 1,000 kg are assumptions. The source lacks fragility and load-bearing information, so the model does not enforce those constraints.
4. **Selection.** The sample contains 200 distinct BED-BPP orders bound for `euro-pallet`, each with 10 to 90 boxes that fit individually. Orders with identical multisets of dimensions after horizontal normalization were deduplicated. These results do not establish an effect for other orders, destinations or populations.

## Interpreting the comparisons

5. **Pallet use.** With the loose limit, B1 used 500 pallets, M1R used 481 and B0 used 404. Both B1 and M1R used more pallets than B0. Each M1R plan was limited by the corresponding B1 count. This is not a fixed-total comparison and does not establish general pallet savings.
6. **One primary comparison.** Only loose M1R against B1 entered the prespecified gate decision. The three other comparisons are descriptive. The intervals have no multiplicity adjustment. Loose M1 had higher mean ERC than B1. With the tight limit, M1 had a lower mean but was worse on 125 of 200 orders.
7. **Skew and interval sensitivity.** Loose M1R had lower ERC on 172 orders by about 0.52 moves on average and higher ERC on 28 by about 1.83. These frequent small improvements and infrequent large losses produce a strongly right-skewed distribution of paired differences. The prespecified 95% percentile interval for M1R minus B1 was [−0.344, −0.023]. Its upper endpoint is negative. Both the bias-corrected and accelerated (BCa) interval and the studentized interval extend above zero in the [post hoc analysis](../results/p1_gate_reference.json). The sign of the upper endpoint depends on the interval method. The evidence does not justify a claim of statistical robustness.
8. **Fallback.** On 15 of the 28 orders with higher M1R cost, all four selected M1R configurations exceeded the order's pallet limit. The rule reverted to B0 on those orders. The zero over-limit count describes the chosen plans, including these fallbacks.

## Evidence boundary

The intervals calculated after seeing the results describe sensitivity only. They do not change the original decision. Exploratory alternatives considered during review cannot support a result claim or guide setting selection. Reproducing the calculation on the same 200 orders in GitHub Actions can verify reproducibility only. It provides no additional independent sample.

## P2 static safety checks

The [pallet safety gate](safety_gate.md) models rigid boxes at rest. It omits friction, impact on placement, shaking in transit, crushing and errors of a few millimeters in the commanded pose. Exactly 80% contact satisfies the area rule. The center must be inside the inherited support region with clearance of at least 1e-6 mm. A center on the edge fails. There is no further safety margin. The separate equilibrium check can accept a marginal load or a layout that relies on a counterweight. Neither calculation verifies arm reach, arm collisions or physical equipment safety.

## UR20 geometric approximation

[Arm calculations](arm_model.md) use nominal geometry. Capsule radii are project assumptions. The installed UR10e cross-check found vertices outside the approximations on all seven visual bodies. There is no measured UR20 coverage guarantee. Signed distances are for a single configuration and cover only the listed pairs. The flange must face downward for inverse and workcell queries. The original arm queries alone do not check swept motion or choose a mounting point. A geometric solution does not establish physical feasibility.

## Single-box motion

The [motion planner](motion_planning.md) uses an assumed suction tool and synthetic station dimensions. Its load curve is an approximate reading of a plot with a 0.95 factor. Only one posture family, two neighborhood sizes and five joint routes are searched. Failure can mean that the selected family or routes are insufficient. A successful model check does not certify equipment. The bounds cover the modeled geometric pairs only. They exclude speed and acceleration, torque, suction capability, landing impact, hoses, cables, box deformation, pose errors and unmodeled objects. The film is illustrative and does not specify physical timing.

## Automatic recall

The [recall loop](recall_run.md) uses two finite side tables and greedy rebuilding. An `arrange` handoff means the search exhausted its prescribed orders, positions and extra removals. A different sequence may work. A Shift changes physical storage order without adding a Buffer event. MakeRoom counts separately from P1 blocker removals. Timestamps represent event order at the current ledger time. The simulation assumes immediate clearance of the return table, omits human recovery duration and has no physical cycle-time model. The [twenty-case gate](recall_gate.md) is a prespecified check on selected gate orders. The first local decision is **not qualified** because case 4 ended in an `arrange` handoff and all seven lower requests must close automatically. This sample supplies no general production success rate. The post-run checks reuse the nominal dimensions and armClearance, so errors in that shared geometry may survive both checks. Finite sampling is not continuous collision certification.

Extra pallets were approved by the project owner on 2026-12-25. The exchange policy is a project design decision. Exchanges take zero model time. Transport robots and the supply of empty pallets belong to P3. Each additional pallet incurs a cost. Intake is assumed to divert overweight boxes before this second evaluation. A replacement pallet may still end in a human handoff. The changed eligibility and disjoint orders preclude a paired improvement claim.

## Timed cell

The [S8 cell model](cell_model.md) assumes servo gain and lag. Its speeds are settings. No measured hardware performance is claimed. It omits motor torque, box inertia and the possibility of losing suction under acceleration. A drop after confirmation is deferred to P4. Full stops between segments tend to lengthen modeled arm motion. Pallet exchange, robot transport, computer vision and planning time are excluded. The twenty selected cases do not characterize general demand. Resuming when the stop signal clears is a simulation convention. Real equipment requires safety-controller confirmation before resumption.

## Synthetic warehouse flow

In the default [warehouse simulation](warehouse_flow.md), robots travel independently without collision avoidance, congestion or charging. Travel times can therefore be optimistic. All durations are model settings, including the packing time derived from earlier simulated moves. The packing arm consumes time without planning an individual route, verifying reachability or checking arm collisions for each box. Access to upper shelves assumes an additional lifting device. Each process uses one simple rule. The input data do not support separate zones for valuables or special storage conditions. These examples provide functional checks only. They establish neither performance on real orders nor operational safety.

## Robot traffic

The [traffic model](robot_traffic.md) plans one robot at a time and gives earlier routes priority. It does not guarantee minimum total time. The specified jams and sampled trials cleared, but there is no proof that every jam can be resolved. Robots share an exact clock, move one cell per second and have no acceleration, turn time or localization error. The nominal difference between cell spacing and the footprint diagonal is only about 12 mm. Real vehicles need greater separation. A failure stops a robot at a cell centre and is observed immediately. Charging, aisle closures and failures without recovery are outside the model.

## Pre-load recall

The [warehouse recall policy](warehouse_recall.md) preserves feasible old poses and takes the first stable alternative for each displaced box. This greedy rule has no optimality guarantee. The station plans its physical actions, but the warehouse uses 18 seconds per transfer and 30 seconds per exchange. Fetch and convey durations are assumptions. Empty pallets are assumed always available. A failed final extraction hands the remaining pallet to a person without another strategy. Requests are observed instantly. The controls and sampled schedules provide no general proof of freedom from stalls.

## Two scanning arms

Each [scan](two_arms.md) takes two simulated seconds by assumption. Inputs specify label faults. There is no image recognition or measured scanner latency. Both arms use the same durations and retrieval calculation until a higher-payload arm is modeled separately. The ledger already gives each stacked pose, so extraction adds no scan delay. The model excludes removal of full problem pallets and the source of empty replacements. A failed label check reduces the number shipped by one box and appears in the order report. Freedom from stalls remains unproved. Large-scale validation must follow layout selection.

## Warehouse overview and the empty queue

The [view](warehouse_view.md) projects recorded decisions without changing the simulation. Arm bases, adjacent pallets, outbound buffers and the truck are display positions. Counts include boxes on moving pallets throughout the 60-second transfer. There is no drawn conveyor trajectory.

In v28 through v30, a robot recovery as the final event could stop MATLAB. Processing the last event left the future queue empty. A numeric empty array from the field concatenation could not be compared with the task type string. The new control s700122 exposed the fault at second 1976. In v31 the route invalidation loop uses a string array even for an empty queue. The dispatch rules, ordering and acceptance criteria stay unchanged. The external comparison covers synthetic histories only.

The v31 local comparison matched all 1200 synthetic warehouses, including 29 ending in robot recovery, with zero errors, discrepancies or audit issues. Inventory totals held at all 223426 distinct event-time samples. These controls cover the observed empty-queue failure. They do not establish universal progress, a physical layout, performance on real orders or a Gate 3 decision.

After the supplemental JSON field order was corrected in the Python writer, the entire external comparison ran again in 279.161 seconds. All 1200 histories and the 223426 event-time inventories passed again, with no errors, mismatches or audit issues. The repeated result has the same synthetic scope.

## Rack islands

The [island flow](rack_islands.md) assumes 18 seconds per door operation and 8 seconds per robot pickup or drop. Each rack operation uses 42 seconds, a rounded worst-case duration that overestimates ordinary handling times. The [UR20 station checks](rack_arm.md) cover islands 1 through 7 at discrete heights. The [overview](warehouse_view.md) projects logged events. Its arm strokes, outbound queue and truck coordinates are schematic. The two-view rack cutaway shows geometry and kinematic timing only. Neither film measures physical transfer performance. The higher-capacity arm model for island 8 remains undecided. The new layout excludes checks of the door and outbound arms and the robot-to-belt handoff.

Geometry and static grip estimates assume exact placement. The nominal upper clearance is only 10 mm during insertion of a tall box. A real system would require camera-based alignment and error allowances. The pad dimensions, mass, 30 kPa pressure differential and friction coefficient are assumptions without physical trials. The calculation omits joint torques, vibration, seal deformation, leaks and power loss. Acceleration samples do not establish dynamic feasibility.

Human staff remove rejected boxes at intake. The report records these counts. Scanning occurs at outbound stations only.

The number of accepted boxes must fit the enabled storage slots, including sufficient island 8 capacity for all boxes restricted by grip, height or side payload. Rejected boxes require no slot. Only synthetic schedules have been studied. Finite examples cannot prove freedom from stalls. Gate 3 awaits completion of the new layout.

## Gate 3

The 20 island scenarios are fixed inputs with overlapping sets of five orders. They are not independent trials. Qualification measures only those histories, with a simplified clock and station model. It cannot establish that another load, disturbance or request time will be free of stalls. Intake rejection is reported separately. An unavailable route after acceptance, an unhandled request or an order emptied only by scan failures cannot be excused as an intake rejection. Results are local until a separate GitHub Actions evaluation.

## Heavy handling

The [optional heavy area](heavy_zone.md) assumes an isolated, fenced industrial installation and adequate buffer space. Guards and access control are omitted from the drawing. Link dimensions and the load diagram for the larger arm were unavailable. Reach, collisions, dynamics and grip reliability remain unverified for this model. It uses static payload and torque bounds only. Heavy stock is rare in the supplied population, so the pilot is descriptive.

## Independent large-item aisle

[Only synthetic items](oversize_zone.md) were used for new tests. Travel assumes a one-dimensional, independent route. There is no physical mechanism for lifting, restraint, unloading at the dock, turning or tipping. The exit requires a 500 mm transfer reach to keep a full-length load in bounds. The battery rating is descriptive. The liveness argument assumes recurring trucks, eventual notice, finite arrivals and no equipment failures.

## Service levels

The priority estimate includes remaining placements, exchanges and conveying. It omits traffic uncertainty, breakdowns and future requests. Priority cannot interrupt existing commitments or guarantee a truck. The local tuning pilot counts repeated ranks across two arrival modes and measures accepted cargo only. It does not estimate performance on evaluation data. Narrow shelf marks may overlap at low zoom.

## Express cart

The corner radius is a horizontal screen only. Whether the second intake arm can reach every placement on the E1 pallet has not been checked. No transfer mechanism or gripper sweep was modeled. The service priority override keeps stopped vehicles as obstacles. A docked carrier can require ordinary robots to detour even without collected freight. The compressed pilot schedule and shared heavy hardware are assumptions. Express intake simulates a fixed read result per parcel. It does not estimate optical error rates, transient recovery probabilities or actuator motion. A terminal U2 failure diverts that carton to RET. An equipment rescue can preempt a partial scan and transfer a light carton to the other door. Existing emergency custody rules remain in force. A return that reaches HOLD cannot be counted as an automated label diversion.

## Order changes

The current island workflow keeps withdrawn inventory in assigned slots. It does not reuse that inventory for other orders. The model does not add boxes, change a destination or transfer freight between input doors. A cancellation can leave physical receipts and return work in progress. A cart lift that has already started occupies the arm until its original finish. These rules were checked on synthetic schedules.

## Fault response

[Incident handling](faults.md) is a warehouse simulation with discrete failure times and deterministic staff service. An alarm is a request for help. The model has no staff walking paths, assignment roster, ergonomic check or general deadlock guarantee. A transfer by staff may overlap a manual service elsewhere. An interrupted automatic action can still contribute its initially booked time to legacy busy counters. Use the interruption report and receipts for actual downtime. The carrier stops at an integral anchor and the arm replay checks the planned extraction, without simulating a physical emergency stop.

## Energy model

The [home charging model](battery.md) uses a constant charge rate until full and a constant unit debit while away, including idle time. It omits taper, wear, temperature, charger failures, load dependence and the energy use of E1 and oversize vehicles. The shortest-time dispatch check excludes unknown future delays. Unusually long stops or small custom reserves can exhaust a battery and trigger a simulation error. Pilot timing cannot be generalized to other workloads.

## Supply negotiation

M2 and M3 hold coordinates fixed within each revision. The negotiation estimate uses directed travel without congestion and a representative feed per lane. It does not predict unknown fault lengths. Unavailable service may carry a conservative horizon penalty. Earlier service commitments can outlive a revision. A better estimated cost can lead to a later real finish. The exact small benchmark enumerates static placement orders only. It is not a bound on all possible adaptive dispatch policies. Local timing includes machine load. See the [supply study](supply_order.md).

The v44 search gives finite coverage. Immediate head availability has counterexamples and movement under multiple competing robots has no general proof. The ordinary-warehouse progress clocks exclude passive waits for a scheduled truck after conveyance. Oversize traffic is checked separately.

The [exception gate](exception_gate.md) covers paired timing inputs and twenty scripted disturbances. Confirmed three-scan reductions are reported separately. The stricter edit-only count is also retained. Two runs establish repeatability only for the specified scripts. Gate and tuning outputs do not establish a research conclusion or general safety.

The first v45 local S10 failed at B06. Two ordinary size screens lacked any approved disposition. The second assessment uses the v37 aisle for eligible intake screens, the specified new prefixes and the same 80 previously observed gate orders. It cannot identify separate effects of the seed and operational change. No gate-four observation was used for numeric calibration. A virtual transfer at the intake boundary does not simulate a physical installation.

## Timed warehouse replay

[The E7 model](warehouse_model.md) holds assignments, order notices and the truck manifest fixed. A reserved transfer, acceleration, turning and settling can lengthen the result. The simulator assumes perfect knowledge of task completions and a constant seeded position bias. Each arm runs a service clock. No motor dynamics, sensing noise beyond the declared bias, payload extensions or continuous-time clearance proof are available. Only three historical gate scenarios were prescribed. They were used again for timing and cannot serve as a new independent gate. The lightweight warehouse times are comparative indicators. They should not be interpreted as measured warehouse seconds.

### Observed E7 timing gap

Total time increased by 21.76% to 61.60% across the three archived schedules in normal operation, relative to the original duration. All four small synthetic cases finished by their original truck departure. For individual orders the change in last seal time ranged from 9.96% to 138.53% over all seven normal schedules. The closest sampled vehicle gap was 88.197 mm. There were 2400 below-100 mm pair samples over both conditions. This is a count of observations at 20 Hz. The fixed truck and stopped-turn conventions, lag settings, extra settling time and whole-run reservations all affect these differences. No common conversion factor from light-model seconds to physical time is justified. See the [paired timing and clearance tables](warehouse_model.md#measured-e7-results-on-the-prescribed-schedules).

## Post-pilot controls for E3 and E4

Both changes were proposed after seeing tuning results. The six-position comparison remains first. The ten E3 pilot warehouses supply ten paired units despite 30 arrival patterns per condition. The Bonferroni split covers the two fixed-policy contrasts only, subject to the underlying intervals achieving their nominal coverage. It cannot undo condition selection on the same pilot. The one-way comparisons are secondary. Direct reach at three positions is a geometric motivation.

RebuildAmple gives its staging service unlimited capacity and immediate removal and retrieval at zero cost. It retains all motion and load checks at the active port. This optimistic assumption omits the hardware needed to provide that storage. A handoff ends observation of automated time. Excluding incomplete pairs makes the comparison conditional on successful automation under both methods. The E4 time comparisons can cover different orders. The four-policy bars use their own shared subset. No final-evaluation observation is used.

RebuildFree varies the order but retains the same ideal store and B0 targets. B0 packs cartons without checking whether the arm can reach a destination along a valid path. Some refill failures reflect the chosen layout. They cannot all be credited to local repair. An exhausted pass records the last refusal. This greedy search cannot establish that no sequence or alternative layout would work.

In the [v64 tuning pilot](experiments_cell.md#v64-tuning-results--pilot) all 132 free handoffs occurred during refill at placement. The lower-tier time sample contains 32 of 49 requests. The other 17 are included in the movement comparison. Staff completion time was never measured.

The full-rebuild lower bound counts carton transports only. Equal counts can have different durations. The fastest observed move is no physical lower limit. The charge for a local handoff adds a complete ideal rebuild to work already done. It retains the request without estimating human labor. The pilot informed both changes. The [analysis plan](analysis_plan.md) keeps the time and movement questions separate.

## Equal candidate counts after Gate 1

In the exploratory Gate 1 comparison, M1RB minus B1B2 averaged -0.450183 moves per order with the loose limit and +0.068206 with the tight limit. At the tight limit M1RB had 129 lower, 26 tied and 45 higher costs. The combined simple rules thus had lower mean planned cost under the tight limit. A greater number of small improvements can coexist with a worse mean.

We chose these two portfolios after the Gate 1 results on 200 orders and the tuning results on 50 orders were available. The frozen candidate rows support a retrospective calculation at 3 percent only. They cannot show what would happen under different risks without new simulations. The final 500 orders were not examined. The original gate, the other experiments and every warehouse decision keep their earlier settings.

M1RB can always use the B1 winner. A cost bound against an included option is a property of selection and cannot establish a benefit of the M1R layouts. The nine-against-nine comparison controls list length. Equal list lengths do not ensure equally diverse placements or equal computing time. Each timer measures candidate computation after risk assignment. End-to-end throughput, competition between jobs and the operational cost of determining the B1 limit separately remain outside that measurement.

## What the thirteen-candidate comparison can show

M1RB2 was added on 2026-12-31 JST after examining the 200 Gate 1 orders and 50 tuning orders. This was a response to the higher mean ERC of M1RB at the tight cap. The reserved 500 orders remain unseen. No new warehouse or gate trial followed from this selection change.

At a common limit M1RB2 includes every candidate in B1B2 and in M1RB. Taking the minimum over 13 instead of nine cannot increase the cost beyond the 1e-9 tie tolerance. The paired mean, number of lower costs and intervals describe the magnitude of the additional saving. They cannot demonstrate general superiority or remove the adverse nine-against-nine result. A tie with M1RB under the loose cap is possible even when B2 matters under a tight cap.

B1B2M1 offers the same number of choices. Its last four plans come from M1, an earlier project method. Only B0, B1 and B2 are simple rules. This exploratory control does not establish equal compute cost. The three clocks rotate order but reuse the same tuning cases and computer. The timing of 13 candidates covers M1RB2 only.

At 3 percent recall M1RB2 had higher ERC than B1B2M1 on 45 of 200 prior orders and seven of 50 tuning orders at the tight cap. Lower means can therefore coexist with individual losses even when both lists have 13 entries. The [per-order comparison](experiments_cell.md#e2-readback-at-3-percent) is retrospective. The clock comparison repeats each pilot order at four rates, giving 200 observations on 50 distinct orders.

## Limits of sequence search

The [S19 pilot](experiments_cell.md#s19-pallet-sequence-search) reuses the 50 original tuning orders at a synthetic recall rate of 3 percent. Trying local changes to an ordering is a standard search strategy. M1RS also tests more orders than the frozen M1RB2 menu. A reduction relative to that menu can reflect the additional trials alone.

The paired contrast for the role of recall in placement is M1RS minus B1B2S at the same trial count and effective limit. B1B2S uses ERC to select orders and accept moves, including risk-directed proposals. Only its trial placement weights are zero. The starting plans and available fallback menus differ. Equal proposal counts do not imply equal execution time.

Results at 30 and 100 attempts are dependent observations from one walk. Neither budget is adopted. A future choice would use tuning2 and require a decision rule fixed before examining check2. Both groups remain sealed at the identifier level. S19 has no effect on the warehouse, Gates 1 through 4, E1 through E8, the analysis plan or formal evaluation.
