# Heavy-zone option

Set options.heavyZone to logical true with the island layout, traffic and twoArms. The default is false. Read the configured arm assignments from W.map.armModels. The standard configuration and its histories remain available.

## Scope of the hardware model

The supplied project brief transcribed the [FANUC M-710iC/50 specification](https://www.fanucamerica.com/products/robot/m-710ic-50) on 2026-12-26. No online lookup was performed during implementation. The catalog gives 50 kg payload, 2050 mm reach, six axes, 560 kg body mass, 206/206/127 Nm at J4 through J6 and 175/175/175/250/250/355 degrees per second. The last door, island eight and the last outbound station receive this model. The other stations retain the UR20.

The overhead margin is 47.5 minus tool and box mass in kg. The static fork margin is 195.7 minus 9.81 times the sum of w times (0.4 + L/2000) and 2.4, in Nm. L is the long edge in mm. Both margins must be at least -0.000001. The 8 kg tool, 100 mm tool offset, 200 mm J5-to-flange distance and 200 mm fork offset are modeling assumptions. In particular the flange distance is unconfirmed. Under-support replaces the suction check on the strong island.

Link geometry and wrist load diagrams are unavailable. Nominal reach is a catalog number only. There is no large-arm reach, interference, dynamic torque or grip certification. Assume an isolated fenced industrial cell, no people in normal operation and guards outside the illustrated floor. A human exception means routing to a separate hold area. The drawing omits fencing. There is no cooperative lifting.

## Flow rules

Invalid geometry, size and general weight limits retain precedence. Only a former armLoad failure that passes both new tests becomes a heavy box. Other armLoad failures go to HOLD with reason bigArm. Each heavy box uses door 2 and island 8. Capacity is reserved before dispatch together with loads already limited to that island by the side-grip model.

A heavy order retains its classification after removal, splitting and refitting. Look at free lanes in increasing order. The first two select the first waiting ordinary order. The final lane prefers the first waiting heavy order and otherwise takes ordinary work. A lane with no eligible pallet releases the next ready order in due order until it has work or exhausts ready orders. Never interrupt a busy lane. This keeps a queue of heavy pallets from blocking unrelated ordinary work.

A fetched sealed deck needs the large arm only if it still physically contains a heavy box. The other two arms can recover an ordinary deck of a heavy order. Only one extraction may be active. Even for ordinary stock the last station uses the same top-down service. It handles all upward obstructions including separated layers, taking higher tops before lower ones and breaking ties by x, y and box ID. Only requested boxes leave permanently. The temporary buffer is assumed large enough. Replace the others in reverse, trying the original pose first and then the first stable open position. Search older pallets first. A new pallet costs one exchange. Check physical equilibrium after each operation and raise an error on impossible placement. The audit independently reconstructs upward dependencies, stack order, bounds, overlap, loads, contact forces, timestamps, final poses and target identity.

## Hand checks

1. At second 3600, ranks O01, O02 and O03 become available together in that order. Only O01 has a heavy box. Lane 1 skips O01 for O02, lane 2 takes O03, and lane 3 takes O01. If all three are ordinary, admission order is O01, O02, O03. For a 300 by 200 by 150 mm, 22 kg load the overhead margin is 17.5 kg and the fork margin is 53.455 Nm.
2. Five equal 300 by 200 by 150 mm boxes start in one vertical column. Request the bottom box. The order is 5, 4, 3, 2, 1 with extraction at 5 times 18 = 90 s. Return 2, 3, 4, 5 at 108, 126, 144 and 162 s. The original supports have gone. Each first open position is on the floor. The successive x/y coordinates are (0,0), (0,200), (300,0), (0,400).
3. A 600 by 400 mm bridge spans two 300 by 400 mm bases. Three other floor quadrants are filled to 1200 mm. The bridge is 400 mm high. Removing one base leaves only half support and no alternative footprint. Buffer, extract, exchange and replace take 18 + 18 + 30 + 18 = 84 s. Exactly one extra pallet holds the bridge.

## Reproduction

Use the synthetic reference without arguments to reproduce seven cases. Generate 1008 more with the --random option and a fresh JSON lines file. Use compare_heavy in MATLAB with the same file and disjoint ranges of indices. Supply that input and all observed files to the reference --compare command. The streams use 20273600 + i for dimensions, weights and mode, 20275600 + i for the affected orders and 20277600 + 10i + j for box order. The six heavy counts from zero through five each have 168 histories. Negative controls retain the two tiny orders emptied by label defects.

The independent real-input pilot reads the tuning ranks and gate ranks 1 through 120 only. Run heavy_report.py --prepare with a fresh control directory. In isolated release copies supply a sibling p1_data directory and the original gate report in results. Add tools to the MATLAB path and call check_gate3_heavy with the reference directory and a logical switch. An optional third argument selects case numbers, where zero means all nearest-neighbor pilots. Save each mode in its own directory. Compare the generated reports with heavy_report.py --compare followed by the control and output directories.

For each qualifying heavy rank, find four nearest ordinary ranks within its group. At equal distance take the smaller rank first. Run the group sorted by rank with the through schedule from case 2. The gate replays use exactly the v35 request identities and times. The old residence labels describe selection only. The actual new residence may change. The off runs must recover all archived event, trip, pallet and path hashes. The on runs retain the six checks and cannot increase the rejection count. Neither run is a new S9 evaluation.

The report shows individual clocks. Wait is measured from the later of order notice and final arrival to first placement, including any handling in between. It also reports release time separately. Arm 3 ordinary share divides its busy seconds attributed to non-heavy orders by all its busy seconds. Scans, exchanges, fetches and recalls follow the order that caused the work. The brief reports only 9 heavy boxes among 12290 in the earlier population. This pilot cannot establish productivity benefits or size a real station. See the [review record](history/review_v44.md).
