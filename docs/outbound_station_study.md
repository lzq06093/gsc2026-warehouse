# Outbound station study

**Decision requested.** Start mechanical design with B if two independent stops and a rear transfer strip are available. Its illustrative mean transfer takes 5.03 seconds. A needs one indexed stop. C shortens the worst transfer by another second compared with B but needs a third presentation point. No option is selected or enabled in the warehouse.

![Split transverse conveyor concept with dimensioned feeds and extra transfer times](media/outbound_station.svg)

## What the current map establishes

The [island map](../src/+rap/islandMap.m) has three arms and six feed addresses per lane. Each bank spans six one-metre cells. Its first and last **centres** are five metres apart. With x measured from the lane midpoint the six offsets in metres are -2.5, -1.5, -0.5, +0.5, +1.5 and +2.5. Any fixed base is at least 2.5 m from one extreme. That exceeds the 1.75 m nominal UR20 reach in the brief even before vertical travel. Even a 2.05 m nominal arm cannot cover both end centres. A downward tool does not remove that horizontal shortfall.

The vehicle stops are in row 14 at y = 13.5 m. Feed records have y = 14.5 m. The x centres of the three banks are 5, 11 and 17 m. Thus H- in the example below is at x = 4.50, 10.50 or 16.50 m. The base and pallet symbols in [sceneLayout](../src/+rap/sceneLayout.m) are schematic. Their offsets do not define a mechanical installation. [Heavy mode](heavy_zone.md) uses a different arm at station 3. Only the UR20 calculations below have a kinematic check.

## A possible interface behind one lane

Use the feed row as local y = 0 and the lane midpoint as x = 0. Positive y points away from vehicle traffic. Coordinates below are study assumptions in metres. Deck surface is z = 0. No vehicle cell, home, rack or reservation moves.

| Point | x | y | Purpose |
|---|---:|---:|---|
| Feed centre | six offsets above | 0 | One selectable, stationary carton per address |
| Transfer strip | between source and matching stop | 0.85 | A short powered spur moves the chosen carton off its feed before lateral travel |
| B pick H- and H+ | -0.50 and +0.50 | 0.85 | Index and square the box for the downward tool |
| Assumed UR20 base | 0 | 1.85 | Mount 1.20 m above the deck datum |
| Order and issue deck centres | -0.90 and +0.90 | 1.85 | Each deck spans 0.80 m in x and 1.20 m in y |

The two pallets extend from y = 1.25 to 2.45 m. A carton presented with its 480 mm side transverse to the strip leaves 160 mm of nominal plan separation from the pallet edge. Even a 670 mm transverse footprint leaves 65 mm before guides or positioning error. The drawing uses centre lines and symbolic belt widths. The rear extent reaches global y = 16.95 m before access or guarding. That space, the OUT path, the arm sweep and clearances have no allocation in the traffic grid. The concept requires a dimensioned rear workcell, with specific checks for overlap with the recall fixtures and pallet exchange. Do not infer fit from an empty part of the display.

## Three feed mechanisms

| Design | Presentation x in metres | Selectable feed groups | Added seconds for F1 through F6 | Mean | Worst |
|---|---|---|---|---:|---:|
| A. One reversible cross belt | 0 | All six on a common transfer | 8.2, 6.2, 4.2, 4.2, 6.2, 8.2 | 6.20 | 8.20 |
| B. Two inward belts | -0.5, +0.5 | 1-3 and 4-6 | 7.2, 5.2, 2.7, 2.7, 5.2, 7.2 | 5.03 | 7.20 |
| C. Three indexed outlets | -1, 0, +1 | 1-2, 3-4 and 5-6 | 6.2, 4.2, 4.2, 4.2, 4.2, 6.2 | 4.87 | 6.20 |

A needs reversal and one shared alignment station. B avoids a lane-wide reversing drive and puts the nearest two feeds straight through. C reaches farther sideways and needs an interlock where the two outer pairs converge on their respective outlets. Its mean saving over B is about 0.17 s at equal use. Choose A if one alignment unit is the constraint. Choose C only if its shorter maximum is worth tighter positioning and more stops.

The estimates use a **selected release**, with the other five cartons held at their own addresses. A single first-in-first-out conveyor could trap the requested carton behind another one. A proposed controller would need to retain the original feed claim until scan and placement or diversion finish. Before release, a carton can be requested by a vehicle or transferred to another lane. After release, track its physical position, stop on a fault, inhibit conflicting pickups and handle recalls before authorizing a new movement. Do not free a feed early, issue an extra reservation, or assume a scan made before transfer stays valid. These interfaces would require a separate rule review.

## Reach calculation

The [UR20 parameters](arm_model.md), [vertical branch](../src/+rap/armPosture.m), [tool and lift](../src/+rap/recallStation.m) come from the local model. The transfer height and alternative locations are proposals. Use millimetres here. The downward flange sits 250 above the carton top. Check yaw 0 and 90 degrees. With horizontal base distance r and carton top h, set

```text
u = sqrt(r^2 - 201^2) - 159.3
v = h + 250 - 1200 + 154.3 - 236.3
k = (u^2 + v^2 - 862^2 - 728.7^2) / (2 * 862 * 728.7)
```

The selected branch needs r greater than 201, positive u and 1 - k squared at least 0.01. Also check the wrist and joint ranges and the forward transform. A radius ring alone includes the inner exclusion. The nominal radius is a first screen. The model's exact outer bound for any downward solution over all heights is at most 1761.51 mm. At h = 100 the guarded outer radius is only 1459.83 mm.

- At the assumed base even the closest raw feed is sqrt(500 squared + 1850 squared) = 1916.38 mm away. None can be picked directly.
- At the 100 mm top, A needs 1000 mm, B needs 1118.03 mm and the outer points of C need 1414.21 mm. B retains about 342 mm of radial room and C about 46 mm. This difference is important if the carton is off-centre.
- The far deck corner is sqrt(1300 squared + 600 squared) = 1431.78 mm from the base. The inner edge is at least 500 mm away. At h = 100 the outer corner has only 28.05 mm of radial room. A top at 50 mm at that same corner fails the guarded inverse check. The corner is a conservative geometric test point. A finite carton centre must also respect its own half-widths and support constraints.

The [examples](../tests/fixtures/outbound_study.json) use arm-relative XY, deck-relative top height, yaw and a binary reach result. They include the failed lower corner and the base axis. The [numerical review](review_v54.md) covers top heights from 100 to 430 at transfer, from 100 to 1500 on a deck and 50 mm approach offsets. Cases below 100 mm, different tools and rotated or skewed cartons need a separate screen.

## Time calculation and limits

Take v = 0.50 m/s, a = 1.00 m/s squared and 0.50 s total for indexing and confirmation. These are assumptions. A rest-to-rest leg of length d takes 2 sqrt(d/a) for d at most v squared divided by a, otherwise d/v + v/a. Zero travel takes zero time. Add one 0.85 m spur and the absolute lateral distance to its assigned outlet. There is no parallel movement or queue allowance in this comparison.

For B, F1 takes 2.2 + 4.5 + 0.5 = 7.2 s. F3 takes 2.2 + 0 + 0.5 = 2.7 s. Its equal-use mean is 2 times (7.2 + 5.2 + 2.7) divided by 6. At 0.35 and 0.65 m/s the B means become 6.37 and 4.43 s. The [current clock](two_arms.md) charges a 2 s scan and 18 s placement on a good label. With no overlap, B would give a 22.7 to 27.2 s station interval for that example. The vehicle drop, retries, arm repositioning, recall, interlocks and exchange can change the critical path. These estimates cannot be added to historical warehouse totals as measured effects.

Before choosing, confirm available depth, feed-specific traffic, a feasible centre tolerance, transfer logic after a fault, swept volumes of all links and cartons, suction and load limits, exchange space, guarding and the separate heavy-arm model. Endpoint reach does not establish collision-free travel or physical safety. This study changes no timetable, layout or dispatch rule.
