# Reading guide

Start with the [four examples](walkthrough.md), follow the carton and robot records below, then read the gate decisions before looking at the exploratory studies. All paths are relative to this repository.

Review records cite local commit IDs from before publication. Those IDs cannot be looked up in the rewritten public history. The corresponding Git tree IDs remain searchable when the file contents and modes are unchanged.

## From carton to pallet

- [Data model](data_model.md) defines carton, pallet and placement records, probabilities, units and the planned cost.
- [Limits of the packing comparison](limitations.md) explains why a lower mean can hide large individual losses.
- [Recall states](recall_model.md) explains which party owns a requested carton during each move.
- [Safety checks](safety_gate.md) describes the stack, contact, load and gripping conditions.
- [UR20 kinematics](arm_model.md) defines the joint reference frames, capsules and comparison model.
- [Motion planning](motion_planning.md) follows an individual pick and place between specified poses.
- [Automatic recovery](recall_run.md) covers buffering, extraction, rearrangement and exchange of a full pallet.
- [Cell timing](cell_model.md) explains the fixed-step servo, vacuum sensor and MATLAB comparison loop.
- [Recovery scenarios](recall_gate.md) records the request selection and automatic completion conditions.

## From intake to departure

- [Inbound station study](inbound_station_study.md) compares reachable points, timing assumptions and physical limits.

- [Outbound station study](outbound_station_study.md) compares reachable points, timing assumptions and physical limits.

- [Ledger and processes](warehouse_flow.md) follows boxes, vehicles and pallets through the event queue.
- [Flow drawing](warehouse_flow.svg) gives a compact schematic of the material path.
- [Traffic](robot_traffic.md) explains reservations, robot assignments and the conditions for breaking a queue.
- [Pre-load recalls](warehouse_recall.md) shows how physical custody changes the response to a request.
- [Scan before placement](two_arms.md) describes retries, issue pallets and arm ownership.
- [Island layout](rack_islands.md) defines the rack, belt, station and right-hand traffic geometry.
- [Rack reach](rack_arm.md) documents reachability, side pickup and clearance checks.
- [Warehouse in 3D](warehouse_orbit.md) follows a synthetic transfer sequence through one camera turn.
- [Overhead replay](warehouse_view.md) describes how to infer a view from completed history.
- [Warehouse model](warehouse_model.md) compares event times with discrete vehicle and station motion.
- [Floor scenarios](flow_gate.md) explains the six Gate 3 checks and fixed scenario selection.

## Optional behaviors

- [Option reference](options.md) lists the configuration fields and their defaults.
- [Heavy handling](heavy_zone.md) describes the high-capacity stations and the limits of their model.
- [Oversize handling](oversize_zone.md) defines the separate vehicle, its motion and the aisle handoffs.
- [Priority](priority.md) explains service classes, promotions and ordinary orders.
- [Express cart](express_cart.md) tracks a reserved pallet through collection, travel and exchange.
- [Order changes](order_change.md) distinguishes withdrawals, rescheduling and cancellation from recalls.
- [Interruptions](faults.md) defines equipment outages, path closures and assisted handling.
- [Charging](battery.md) accounts for energy, emergency returns and unavailable robots.
- [Supply sequence](supply_order.md) compares fixed, one-way and two-way ordering on a common layout.
- [Progress argument](progress_argument.md) separates tested cases from properties requiring a proof.
- [Exception scenarios](exception_gate.md) defines paired schedules, shipments and the second Gate 4 assessment.

## Decisions and evidence

- [Gate 1](../results/p1_gate.md) reports the packing comparison on the fixed development partition.
- [Gate 2 first](../results/p2_recall_first.md) preserves the initial failure including lower-tier case 4.
- [Gate 2 second](../results/p2_recall.md) records the separate cases with pallet exchange.
- [Cell comparison](../results/p2_cell.md) reports trajectory replay and simulated station timing.
- [Gate 3](../results/p3_flow.md) gives all twenty local warehouse outcomes.
- [Gate 4 first](../results/p4_exceptions.md) preserves the B06 shipment failure.
- [Gate 4 repeat](../results/p4_exceptions_repeat.md) reports the changed handling route on previously observed ranks.
- [Decision log](decisions.md) identifies implementation choices and points for independent review.
- [Release walkthrough review](review_v52.md) records checks of the four demos, source materials and video clocks.
- [Expanded stall search](review_v53.md) records the previous local checks.
- [Outbound station study](review_v54.md) records the previous local checks.
- [Inbound station study](review_v55.md) records the previous local checks.
- [Capacity sensitivity](review_v57.md) records the previous local checks.
- [Warehouse orbit](review_v58.md) records the previous local checks.
- [Scene profiling](scene_profile.md) explains paired timings, archived projections and the hand traces.
- [Replay timing](review_v59.md) records the previous local checks.
- [Warehouse properties](warehouse_properties.md) compares five input changes with paired synthetic runs.
- [Paired property checks](review_v60.md) records the previous local checks.
- [Express intake checks](review_v61.md) records the v61 correction and regression evidence.
- [Revised supply and recovery trials](review_v62.md) covers the v62 analysis and replay.
- [Matched candidate counts](review_v63.md) covers the v63 selection rules and the restricted historical replay.
- [Flexible rebuilding](review_v64.md) covers the flexible rebuild, the movement bound and the v64 verification commands.
- [All simple rules](review_v65.md) covers the two thirteen-candidate E2 selections and the v65 verification commands.
- [Verification preparation](review_v66.md) lists the checks for the six verification templates before publication.
- [Version 67](review_v67.md) covers MIT, third-party notices and the BCa decision.
- [v68 review](review_v68.md) covers portable Python comparisons and workflow reporting.
- [v69 review](review_v69.md) covers the S7 to S8 handoff, failure reports and UR20 independence.
- [v70 review](review_v70.md) covers UR20 and Simulink printing, S10 distances and safe diagnostics.
- [Current review](review_v71.md) covers the local sequence search and independent pilot verification.
- [History](history/index.md) indexes each earlier review in implementation order.
- [Discovery report pointer](review_v49.md) preserves the original link from the frozen weak-spot report.
- [Continuity report](handoff_v34_onward.md) records release outcomes, unresolved questions and the local evidence boundary.

## Pilot studies

- [Pilot observations](pilot_checks.md) separates exploratory numbers from the README decisions.
- [Pallet study](experiments_cell.md) compares expected and observed moves, budgets and recovery policies.
- [Warehouse study](experiments_flow.md) defines common random inputs, matched disturbances and request times.
- [Weakness search](weak_spots.md) defines offline adversarial scenarios and duplicate accounting.
- [Analysis plan](analysis_plan.md) explains why BCa is primary, with percentile and studentized sensitivity intervals.
- [Heavy-zone trial](../results/p3_heavy.md) records diverted orders and changes in departure.
- [Oversize trial](../results/p3_oversize.md) records synthetic transfer and braking checks.
- [Priority trial](../results/p4_priority.md) separates accelerated and delayed shipments.
- [Cart trial](../results/p4_cart.md) compares equivalent arrival schedules under different handling policies.
- [Charging trial](../results/p4_battery.md) reports the cost of mandatory charging.
- [Supply trial](../results/p4_supply.md) gives the matched sequence and timing checks.
- [Stall search](../results/p4_stall.md) records observed stalls and the scope of the search.
- [Expanded search](../results/p4_stall_extended.md) gives the two new failure mechanisms, full repeat and limits of the control panel.
- [Capacity pilot](capacity_pilot.md) compares active vehicles, usable feeds and rack service durations on matched tuning groups.
- [Interval study](../results/p5_interval_study.md) compares coverage under constructed populations.
- [Discovery trial](../results/p5_weak_spots.md) reports the findings under equal proposal budgets.

## Maintenance

- [API index](api/index.md) gives function signatures, units, return values and errors, including locked dependencies.
- [Code quality](quality.md) explains the release-specific refactoring, coverage gaps and profiling commands.
- [Versioning and recovery](computation_versions.md) explains checkpoint identity and safe resume behavior.
- [Manual workflows](ci_plan.md) lists GitHub results, offline checks and the remaining verification work.
- [MIT License](../LICENSE) covers the project code and documentation. The [third-party notices](../THIRD_PARTY_NOTICES.md) include the BSD-3-Clause text for the robot parameters.
- [External materials](third_party.md) lists the data, publications, equipment assumptions, tools and unresolved rights.
- [AI work log](genai/log.md) and [continuation](genai/log_2.md) record requests, decisions and verification work.
- [Proposal record](genai/weak_spots.md) explains the specific offline scenario contributions.
