# Which resource delays warehouse completion? | pilot

This is a controlled simulation on the 50 tuning orders. Ten groups of five orders each receive the same 150 settings. A group uses exactly the first through-arrival draw of the [timing pilot](experiments_flow.md), with fixed supply, no incident, no jitter and no withdrawal. No final evaluation or operational change is involved.

## What varies

Each local map uses three to seven active vehicles, the first two to six feed addresses per outbound lane, and one rack duration of 30, 36, 42, 48, 54 or 60 seconds. The 1500 runs include every combination. The existing homes stay in place, including inactive homes. Sites retain their physical addresses. A width of two means F1-1, F1-2, F2-1, F2-2, F3-1 and F3-2. It does not move six positions closer together or change the negotiation window. A rack action is one shelving or one retrieval, including a pass through the island. The same time applies to all eight islands. The default remains 42 seconds. The shorter times represent hypothetical services. No mechanical cycle has been certified at those times.

The island map, 440 slots, heavy equipment, normal classes and priority mechanism are unchanged. The deadlines, product data, high-risk flags and frozen packing rule are the same for all partners. The group seed is 2027470100 plus 300 times the zero-based group number. Within each group rack time varies fastest, then width, then fleet size. Setting 147 in each group uses seven vehicles, six feeds and 42 s. Match its history to the existing S16 no-request run. Use a fresh map per setting. A comparison fails if any arrival or initial plan changes between complete partners.

## How to read the measurements

The primary time is the last warehouse event from time zero. The table also reports the last occupied departure and the last pallet seal. A truck leaves every 1800 s while needed. An earlier seal can leave the departure unchanged. A small delay can also miss a truck and add most of a truck period. Compare the clocks separately.

Every setting mean uses ten matched groups. The two rightmost columns are the setting minus the reference in seconds. In the figure, endpoint savings use the opposite subtraction, slower nominal resource minus stronger nominal resource. A positive saving means the modeled end became earlier. Compare 3 versus 7 vehicles at every fixed width and duration, 2 versus 6 feeds at every fixed fleet and duration, and 60 versus 30 seconds at every fixed fleet and width. These are 300, 300 and 250 complete pairs if all succeed. Never multiply the number of independent warehouses by the number of settings. The effects describe these chosen ranges. They do not estimate an effect per unit of investment.

Metrics follow this order in a trial receipt.

- endS, shipS, sealS and lateS give warehouse end, last occupied departure, final seal and summed order tardiness.
- waitS sums idle lane time while an admitted pallet waits for completion. emptyS counts moving robot seconds without a load. busyS sums assigned robot time. These totals can exceed elapsed time.
- rackOps counts shelving and retrieval completions. rackBusyS is summed arm time. peakRackS is the busiest single island's time.
- jobs, events, pallets, held and shipped are transport, event, pallet, screening handoff and shipped-carton counts.

A genuine horizon stall stays in the design. Its setting mean and any incomplete paired estimate are unavailable. A missing file, invalid trace or comparison difference is an audit error. Do not select a replacement case.

### Three checks by hand

1. Index 147 is 4 times 30 plus 4 times 6 plus 3. Its fleet is seven, its usable prefix six and its rack time 42. Adding 150 moves to the next group without changing the setting. Index 1500 ends group ten at seven vehicles, six feeds and 60 seconds.
2. In [synthetic example 2](../tests/fixtures/capacity_trace.json), R1 drops O01-001 at K1-IN at 51 s. The 30 s action finishes at 81. Nine cartons are stored and retrieved. Eighteen operations times 30 give 540 arm-seconds. The last seal is 3842, so the last departure at 5400 follows 1558 s later.
3. In synthetic example 1, nine 36 s actions total 324 arm-seconds. The last seal is at 309 but the first departure is at 1800. Keeping all loads feasible for the same departure makes a five-second seal gain worth zero seconds of end time.

## Repeat locally

Use [the synthetic fixture](../tests/fixtures/capacity.json) for a source-only check. The private comparison is separate. See [the review](review_v57.md) for the full command list, input restrictions and local outcomes.

The MATLAB driver is compare_capacity(group,indices), after adding src and tools. Use the groups synthetic or tuning. For a full run take the odd and even indices as disjoint parts. Each trial is saved in a fresh dated output directory before the next starts. Disjoint continuation uses the still missing indices only. Use separate, empty destinations. Keep failed rows. The tuning workspace must already contain the authenticated out/pilot_tuning.json. Its SHA-256 is checked before reading. Use the selective pilot export, never a copy of the original order file.

The Python reference accepts --export under out, a --group and, for tuning only, --manifest pointing at the same protected pilot export. Use up to eight worker processes. Pass both MATLAB directories to --observed, the reference directory to --oracle and the manifest to --manifest with capacity_report.py --write. This local command creates the two aggregate files and a private receipt index once. For synthetic data use --synthetic without a manifest. For an existing complete pilot use --compare, which rebuilds the table and figure from the locked receipts and compares them byte by byte. The index and all raw histories stay outside the code archive.

## Observed pilot

**The largest average change over the tested ranges came from vehicle count.** Going from three to seven vehicles shortened mean completion by 42.3 minutes. Going from two to six usable positions per lane saved 22.4 minutes. Cutting rack service from 60 to 30 seconds saved 9.72 minutes. Each comparison holds the other two factors fixed, with equal weights. The ranges differ and their effects interact. Adding the three savings would count some waiting twice.

![Pilot means for all 150 settings and the three endpoint contrasts](../results/capacity_pilot.svg)

The [150-row table](../results/capacity_pilot.csv) gives the same experiment in seconds. Every cell contains all ten groups. All 1500 runs finished with the last occupied departure as their final event. All five deadlines were met in each trial. There were no stalls, intake handoffs or audit failures. The ten reference histories matched their earlier S16 records. No parameter was selected or updated.

### Where the delay moves

- The mean end-time gains from adding one vehicle at a time were 24.7, 10.5, 4.4 and 2.7 minutes. The first extra vehicle mattered most. Across the full three-to-seven comparison, 287 of 300 groups paired at fixed width and speed finished earlier, 13 finished on the same departure and none finished later.
- The corresponding gains per extra feed were 13.9, 5.7, 2.3 and 0.5 minutes. At the standard 42-second rack service, widening from two to six saved nine minutes on average with three vehicles and 30 minutes with seven. More vehicles can expose a feed constraint. In the full endpoint comparison, all 300 final seals were earlier but only 204 departures were earlier.
- Shortening rack service from 60 to 30 seconds brought 81 of 250 departures forward. The other 169 were unchanged. Seals were earlier in 244 pairs, equal in one and later in five, by up to 51 seconds. With seven vehicles and two feeds the departure gain averaged 30 minutes. With three vehicles and six feeds it averaged zero. The relative delay from the three resources depends on their combination.

At the reference of seven vehicles, six feeds and 42 seconds, the last seal averaged 3678.1 seconds and the last truck left at 5400 in each group. At 30 seconds the seal averaged 3614.2, 63.9 seconds earlier, while every last truck still left at 5400. In this pilot, looking at the seal alone would overstate the end-to-end benefit of faster racks at the reference setting.

### One missed departure

For group seven with seven vehicles and six feeds, the last order uses two pallets. At a 36-second rack time its last seal was at 2935. Conveyor transfer ended at 2995, five seconds before the truck became available at 3000. Both pallets joined that load and departed at 3600. The 30-second setting changed the handling sequence. Its last seal was at 2987 and transfer ended at 3047. The order was still waiting at the opening. Under the [loading rule](../src/+rap/applyWarehouse.m) a waiting order with two remaining pallets could not join mid-window. Both left at 5400. The 42-second control missed the same opening with transfer at 3045.

The 87-minute minimum plotted mean occurs twice, with seven vehicles, 36-second service and either five or six feeds. It is only three minutes below the 90-minute reference mean. In the six-feed comparison that gap comes from one of ten groups catching one earlier departure. A separate test would be needed to recommend any physical change. The 1500 trials reuse 50 tuning orders and a single arrival draw per group.
