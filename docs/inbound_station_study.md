# Inbound station study

**Decision requested.** Start with a fixed raised base (B) and a drawing of the carton centres that each door must handle. Keep the ordinary belt at a fixed level. If low corners are indispensable, investigate a levelled pallet support (C) with its own holding and transfer checks. The comparison adds no option, time or machinery to the model.

Both ordinary door centres and both proposed short belts are within the UR20 screen in B. The far corner of either incoming pallet fails at a 430 mm carton top and passes at 449 mm. A nominal reach circle alone would miss this. The live express option uses the large arm at the right door. All UR20 results for its dock are hypothetical.

![U2 plan and U1 inset with belt stops, dock, radial bounds and the corner height intervals](media/inbound_station.svg)

## Which point belongs to which arm

All dimensions below are in mm. Positive x runs to the right and positive y up the map. The [island layout](../src/+rap/islandMap.m) gives the ordinary locations. The [dock record](../src/+rap/expressMap.m) supplies the physical centre for E1. Its lower-left routing anchor is cell (18, 2), covering columns 18 and 19 and rows 2 and 3. Using the centre of that footprint as the pallet point would move the target.

| Door and target | Global x, y | x, y from that base | Distance |
|---|---|---|---:|
| U1 base | 4500, 500 | 0, 0 | 0 |
| IN-1 | 3500, 500 | -1000, 0 | 1000 |
| B1 queue | 5500, 500 | +1000, 0 | 1000 |
| U2 base | 17500, 500 | 0, 0 | 0 |
| IN-2 | 18500, 500 | +1000, 0 | 1000 |
| B2 queue | 16500, 500 | -1000, 0 | 1000 |
| E1 at U2 | 18000, 1450 | +500, +950 | 1073.55 |
| E1 from U1 | 18000, 1450 | +13500, +950 | 13533.38 |

The opposite incoming pallet is 14000 away from each base. The model has no cross-door lift. The [express carrier](express_cart.md) requires priority and heavy handling. [Heavy mode](heavy_zone.md) retains a UR20 at U1 and assigns the M-710iC/50 at U2. Its nominal 2050 mm reach is insufficient information for a motion check. Using a UR20 at the dock is a sensitivity question only.

Assume the incoming and cart decks are axis-aligned, 1200 in x and 800 in y. Test the whole closed rectangle as a conservative bound on carton centres. A real placement must be inset by the carton half-dimensions and meet the support rule. At IN the closest deck point is 400 away. At E1 it is 550. The 150 mm plan gap between IN-2 and E1 comes from 1450 - 400 - (500 + 400). A deck centred in one 1000 mm cell also overhangs by 100 on either side along x. Check the adjacent reservations, frame, guarding and vehicle movement before interpreting either number as free space.

## Three alternatives

Use the unraised pallet surface as the height datum for this study. The map gives zero base z. The physical floor, deck thickness and mount have no measured relationship here. A uses that zero literally as an illustrative common datum. B and C borrow a 1200 mm mount and the same 250 mm downward tool from the [recall station](../src/+rap/recallStation.m). None changes a map coordinate.

| Choice | Mechanism | Incoming outer corner | Hypothetical E1 outer corner | Additional presentation time |
|---|---|---|---|---|
| A | Base at deck level | Top up to 365.6 | Top up to 22.1, below the study range | No lift |
| B | Fixed base 1200 above deck | Top from 448.4 to 1565.6 | Top from 791.9 to 1222.1 | No lift |
| C | B plus a support setting the current carton top to 1000 | Reaches the tested rectangle | Reaches the tested rectangle with little room | 0 to 5.5 s from neutral per adjusted support |

Limits are rounded for reading. Use the unrounded calculation for a threshold decision. The range of original tops tested is 100 through 1500. For C the support would have to move from 500 below to 900 above neutral. A loaded cart would need its own locked interface or a separate supported transfer. Lowering requires real space below the datum. Check the whole remaining stack, exposed faces, sensors and pinch hazards at every setting. Lifting one target can make another object a new obstruction.

### Why the corner matters

Use the [UR20 link values](arm_model.md) and [selected vertical branch](../src/+rap/armPosture.m). Let M be mounting height, h the presented top and r the planar distance from the base. Check touch and a 50 mm approach at yaw 0 and 90 degrees. All values below use mm.

```text
u = sqrt(r^2 - 201^2) - 159.3
v = h + 250 - M + 154.3 - 236.3
k = (u^2 + v^2 - 862^2 - 728.7^2) / (2 * 862 * 728.7)
b = sqrt(862^2 + 728.7^2 + 2 * 862 * 728.7 * sqrt(0.99) - u^2)
M - 168 - b <= h <= M - 218 + b
```

The interval combines the outer limit at h and h + 50. It applies only for a real b and positive u. Also check the inner limit, 1 - k squared at least 0.01 at each endpoint, joint ranges and the forward transform. A different inverse solution may exist when this branch rejects a point. Do not switch branches in service on this evidence.

1. IN far corner has r = sqrt(1600 squared + 400 squared) = 1649.24 and b = 583.597. At M = 1200 the lower limit is 1032 - 583.597 = 448.403. At 448 touch fails even though the approach succeeds. At 449 both succeed. The centre at r = 1000 works at every sampled top in B.
2. E1 far corner has r = sqrt(1100 squared + 1350 squared) = 1741.41. Here b = 240.121 and the upper limit is 982 + 240.121 = 1222.121. At 1223 touch still works but the approach fails. At a 1000 top the guarded model gives an outer radius of 1759.22, only 17.81 beyond the corner. Even the nominal 1750 circle leaves only 8.59. Neither allowance includes a docking tolerance.
3. The proposed belt stops are 700 and 1300 from the base along the queue axis, positive at U1 and negative at U2. In B a 100 mm top allows 1459.83 at touch and a 430 top allows 1641.90. Both stops and the queue centre work for both test heights and both approaches. For A the outer stop has a top limit of 903.72.

For B, the radius band from 400 through 1450 covers the full tested height interval on the selected branch for these inward and outward targets. The lower bound avoids the inner exclusion. The tight outer height is the 100 mm touch. This is useful for checking actual centre distributions. It grants no permission to remove inconvenient placements or orders.

### Coverage at fixed positions

Number of successful points out of 117 per deck and height. Each grid spans 13 by 9 points at 100 mm pitch, edges included. Each point needs both approach and contact. The two yaw counts agree. The two incoming grids are mirrored. The [examples](../tests/fixtures/inbound_study.json) include the one-millimetre boundary pairs.

| Target and choice | 100 | 430 | 750 | 1000 | 1200 | 1500 |
|---|---:|---:|---:|---:|---:|---:|
| Either IN, A | 117 | 113 | 97 | 72 | 45 | 0 |
| Either IN, B | 99 | 115 | 117 | 117 | 117 | 117 |
| E1, A | 116 | 113 | 100 | 66 | 27 | 0 |
| E1, B | 103 | 114 | 116 | 117 | 117 | 115 |
| Any local deck, C | 117 | 117 | 117 | 117 | 117 | 117 |

The C row models a changed presentation height for every original height. Repeated points and uniformly spaced edges have no interpretation as order frequencies. The [review](review_v55.md) gives the random comparison, including inaccessible points and other inverse solutions.

## Transfer and timing

The two-stop belt is a proposal centred on the existing queue address. Use a 600 mm pitch, a near stop for release and a far stop for vehicle pickup. A carton 480 mm long in the travel direction leaves 120 mm between successive equal cartons before tolerances. A 670 mm side in that direction overlaps by 70 mm. Confirm orientation, squaring and width or size the belt again. Two queued cartons cannot be inferred to fit within one traffic cell. The [overhead drawing](../src/+rap/sceneLayout.m) shows icons only.

For rest-to-rest travel over d at speed v and acceleration a, use 2 sqrt(d/a) through d = v squared divided by a, then d/v + v/a. Add 0.5 s confirmation only when moving. At 500 mm/s and 1000 mm/s squared, advancing the belt one pitch takes 600/500 + 0.5 + 0.5 = 2.2 s. Keep that separate from the optional support.

For C take 200 mm/s and 400 mm/s squared. Raising the lowest top from neutral takes 900/200 + 0.5 + 0.5 = 5.5 s. Lowering the highest takes 500/200 + 0.5 + 0.5 = 3.5 s. Staying at the same level costs zero in this illustrative allowance. A direct move between extremes takes 8 s. Reset, additional interlocks and a second support are separate. These are design assumptions, with no measured cycle or throughput claim.

The existing good-label example charges 2 s scan and 18 s handling in express operation. A serial belt advance would bring that example to 22.2 s for the belt route. Adding one 900 mm adjustment would bring it to 27.7 s. Direct E1 loading bypasses that belt. Keep both ordinary queue positions in order, hold the original claim through confirmed handoff, wait for docking and arrival, inhibit shared motion on interruption and preserve the existing recall and ownership checks. No queue, service, carrier load or recorded result was changed.

**Before a selection**, obtain mount and deck heights including tolerances, usable side clearance, carton centre envelopes, retention and exchange design and arm-specific data. Check link and load sweeps, occlusion, gripping and braking separately. Endpoint reach alone cannot establish collision-free motion or physical safety.
