# Side-grip rack arm

## Scope and reproduction

This geometric and static calculation models a nominal UR20 on each of islands 1 through 7. The two island orientations are rigid rotations of one local station. The [islands schedule](rack_islands.md) budgets 42 seconds per operation and reserves space on island 8 for boxes outside the grip envelope. The original row layout is separate.

From the project root in MATLAB R2025a, run the following on synthetic geometry.

```matlab
addpath('src','tools')
path = rap.rackPath("slot",[6 1],100,true);
[boxes,shelf] = rap.rackScene(6,1,0);
leg = rap.rackLeg(path.legs(end).qDeg,100,boxes,shelf);
assert(leg.accepted)
[folder,report] = check_rack();
```

The last call writes a fresh summary under out with timestamps in JST. The standalone command `python -B tools/reference_rack.py` recalculates all ten groups from the control inputs. Only --write regenerates the file. The slower independent sweep is `python -B tools/reference_rack.py --heights 100,130,160,190,220,250,280,310,340,370,400,430`. Python uses radial projections, slab distances and the prescribed stepping rule. MATLAB also checks coverage between samples. See the [review procedure](history/review_v44.md).

## Coordinate contract

The local origin is at the floor under the base. X faces the opening and Z points up. Coordinates use mm, angles use degrees, mass uses kg and durations use seconds. Map XY equals the island base XY plus facing times local XY. Facing is +1 on right-facing islands and -1 on left-facing islands. For the latter, local columns 1 through 11 correspond to map columns 8, 9, 10, 11, 7, 6, 5, 1, 2, 3, 4. Map transfer coordinates are display addresses only.

For heading psi the forward axis is (cos psi, sin psi) and the lateral axis is (-sin psi, cos psi). Add a times the first and t times the second. Slot map centers use a = 1600. Floors are at 200, 700, 1200, 1700 and 2200.

| Columns | Heading | Lateral centers | Face extent in t |
|---|---:|---|---|
| 1 through 4 | -90 | -900, -300, 300, 900 | -1950 to 1220 |
| 5 through 7 | 180 | 600, 0, -600 | -1240 to 1240 |
| 8 through 11 | 90 | 900, 300, -300, -900 | -1220 to 1950 |

The UR20 sits on a 250 by 250 post at Z = 1100. The horizontal gripper has a 150 by 100 by 100 neck and a 50 by 300 by 200 plate. Its face contacts the middle of the short side. For clearance, the box extends 670 forward and 480 across, with actual height h. The four one-box lanes lie at Y = -840, -320, 320, 840. On right-facing islands the first two are inbound, on left-facing islands the last two are inbound. The tabletop is at 700 and the front of a box is at X = 1200.

`rap.rackStation()` returns the model and constants. `[world,support] = rap.rackScene(column,level,lane)` returns sorted [x y z length width height] rows and a one-based support index. Select a slot with lane zero or a belt with both slot indices zero. Three zeros close the station and give support zero. The world includes floor, post, tabletop, aisle, other belt loads and unopened rack faces. Each occupied face extends from 1240 to 1950 and up to 2630. On an active face, a 560 by 460 aperture starts at a = 1250 at the slot floor. The adjacent load envelope starts at 1240 and leaves 360 on either side of the center, from 70 below the floor through 500 above it. Empty intervals produce no obstacle.

## Kinematics and paths

`rap.rackInverse([wx wy],z,psi,mode,side)` returns an unwrapped six-angle row or an empty 0 by 6 matrix. The wrist XY lies 154.3 behind flange XY. Use e = -1 for low and +1 for high. Side s selects the shoulder and elbow, +1 at t at or below zero and -1 otherwise. The radial wrist offset is 201. Reject radius r at or below that offset.

1. Set q1 to the wrist bearing plus 90 plus s times acos(201/r). Project XY on (cos q1, sin q1) to get u. Set H = z - 159.3 e - 1336.3.
2. With L2 = 862 and L3 = 728.7, K = (u^2 + H^2 - L2^2 - L3^2)/(2 L2 L3). Reject abs(K) at least one. Set q3 = s acos(K) and q2 = atan2(-H,-u) - atan2(L3 sin q3,L2 + L3 cos q3).
3. Set q4 to 90 (1 + e) minus q2 and q3. Set q5 to atan2(e cos(q1 - psi),sin(q1 - psi)) and q6 to zero. The nominal [forward model](arm_model.md) provides all subsequent geometry.

Posture indices are 1 low positive, 2 low negative, 3 high positive and 4 high negative. Use low on levels 1 through 3. Positive rests have wrist XY and flange Z (-140,-520,900) and (-60,-440,2250). Raised targets are (260,-250,1550) and (300,-200,1600). Negate Y for negative side. All four headings are zero. Anchor posture 3 in (-180,180], then wind 4 nearest 3 and 1 and 2 nearest 3 and 4 respectively. Keep q3 unchanged and wind other targets to their nearest turns relative to the previous point.

`rap.rackPath(kind,key,heightMm,loaded)` takes a string, a pair of indices, a height and a logical. The returned legs give the name, joint rows qDeg, load flag, straight flag, seconds, speed v and acceleration a. The startDeg and wayDeg rows identify the starting pose and major endpoints. For a belt the latter omit the raised pose. The heightMm output is zero on empty legs. Invalid arguments raise rap:RackInput.

- "slot" takes [column level]. Turn at rest by the heading, using 180 s on the rear. Draw to a = 350, then slide to 1040. Column 6 needs an intermediate wrist at (-230,450) with heading 210 and draws to 584.3 to avoid the post. Flange Z equals floor plus h/2, raised by 20 while loaded. Only the loaded route ends with a 20 mm set-down.
- "lane" takes [lane posture]. Raise, reach the lane above at Z = 1400 and descend to 700 + h/2. A loaded gripper uses X = 1000. An empty one uses 980 and then advances 20. The lift and above legs keep all four lanes occupied. restToLiftS and toLiftS split the duration at the raised target.
- "change" takes [from to], height zero and false. Follow the chain 1, 3, 4, 2 in either direction without a load.

Each straight motion uses ceil(distance/10 - 1e-9) equal subintervals with inverse solutions at their endpoints. Within each chord interpolate all joints together. The sum of q2 through q4 is constant outside posture changes. Return travel reverses the corresponding route.

## Timing and acceleration

All axes share a trapezoidal or triangular progress profile. For distance D, cap v and acceleration A, use D/v + v/A if D A exceeds v squared and 2 sqrt(D/A) otherwise. Joint segments have D = 1. Divide the axis speed limits [96 96 120 168 168 168] and acceleration limits [80 80 80 160 160 160] by absolute joint travel, then take each minimum. Both limits halve under load. For straight motion use A = 1200 mm/s squared and v capped by 1000 mm/s or 250 on the final shelf descent. Also cap v by the chord length divided by the largest ratio of joint travel to allowed joint speed over the chords. Halve this final speed under load.

A store or retrieval adds the posture change, both empty and loaded routes to each endpoint, 0.25 s for suction and 0.4 s for release. Direct passing keeps the posture and omits both loaded rest-to-lift legs. All 55 slots, four lanes and four initial postures enter the maximum. For each loaded joint segment check lengths 100, 400 and 670. Write the horizontal center as the rotating radial links plus lateral offset and a forward vector of length 354.3 + L/2. For each phasor exp(i (angle + u rate)), the acceleration multiplier is i rate u'' - rate^2 (u')^2. Differentiate the two vertical sine terms likewise. Sample 101 points per phase including both sides of each switch, using squared speed min(v^2,2 A u,2 A (1-u)). Require a norm at most 1.8 m/s squared.

## Clearance and coverage

`rap.rackGap(q,h,world,support,change)` gives four signed mm values. Use h = 0 for no load. Defaults are support zero and change false. The optional second output contains capsule endpoints and solid corners or change-envelope endpoints. The third gives held centers and axis-aligned half extents. The fourth gives the box-only world gap when loaded.

1. Links 2 through 8 to obstacles, using segment-to-box distance less the link radius.
2. Links 1 through 5 to tool and box in the local flange frame, less the radius.
3. The eleven self pairs of armClearance, less both radii.
4. Minimum separation over held solids and obstacles. For each pair maximize absolute center separation minus both half projections over Z, X, Y, forward and lateral axes.

Exclude only the carried box against the tabletop during lane descent or the selected shelf during set-down. The neck and plate always count. Tilted empty poses use a 200 mm axial capsule of radius hypot(150,100). The sweep uses that conservative envelope throughout a change, including horizontal instants. Isolated horizontal controls use the actual tool solids.

`rap.rackLeg(qRows,h,world,support,change,linkMm)` reports accepted, minMm, poses, boundMm per chord, boxMm and limitsOK. The last three arguments default to 0, false and 40. Joint limits apply at the endpoints and hence throughout interpolation. Require at least 40 mm for the first three values and 8 mm for the last one. The stronger 60 mm test is diagnostic only.

For joint increments d in radians let W = hypot(L2 + L3,201) and U = abs(d1) W + abs(d2) L2 + abs(d2 + d3) L3. The first term bounds rotation of the wrist around the base. The shorter upper link with its 260 offset also fits inside W. The next terms bound the two radial link arcs. Translation of each capsule centerline bounds motion of its radius envelope. With a horizontal hand, the wrist height offset is vertical and the remaining yaw rate is bounded by abs(d1) + abs(d5). Add this times the wrist-to-farthest-corner distance f to U. For a change use f = 354.3 + hypot(150,100) and add (abs(d1) + abs(d2 + d3 + d4)) (159.3 + f) + abs(d5) f. These arc bounds follow by adding distances due to the individual rotations.

Advance by the smallest clearance surplus, halving the two moving-pair surpluses, with a 10 mm minimum step and clipping at the endpoint. A negative surplus fails. The step floor alone leaves a potential gap in coverage. MATLAB checks that both endpoint surpluses together cover each interval at the relevant movement bound. For rotating tool axes also allow yaw travel times W plus the largest obstacle corner radius, accounting for world vertices in the rotating frame. If needed, enclose each horizontal solid by its endpoint bounds expanded by a chord error. For a parameter interval of width t this error is at most t squared times the second derivative bound divided by eight. Sum each radial link length times the square of the sum of absolute base and link rates, the lateral term 201 d1 squared and f times squared yaw rate. This follows by differentiating the rotating link projections twice. Any unresolved interval is bisected and checked again, failing closed at the recursion limit. Reported minima are observed pose values. The coverage check concerns the thresholds.

`rap.auditRack(heights)` takes distinct heights from 100 to 430. It tests 110 slot and 32 lane routes per height, plus the three reversible change edges once. slotMm, laneMm and changeMm hold the four minima. slotBoxMm and laneBoxMm isolate the box. maxMoveS and slowMove give the maximum and [column level lane height prior]. maxPassS and slowPass use [fromLane toLane height posture]. maxChangeS covers all posture pairs. maxAccel, paths, changes, poses and failed summarize the sweep.

## Static side grip

`rap.rackLoad(box)` accepts positive lengthMm, widthMm, heightMm and weightKg. Sort the footprint into long L and short B. The assumed 1.7 kg gripper has its center 100 mm from the flange. With a = 9.81 + 1.8, A = min(300,B - 20), E = min(200,h - 20) and F = 0.03 A E, marginNNmKg reports the following values.

| Check | Residual |
|---|---|
| Sliding in N | 0.5 F - 2 w a |
| Tipping in Nm | (F E/2 - 2 w (a L/2 + 1.8 h/2))/1000 |
| Side payload in kg | 0.95 min(20,24 - z/50) - m with m = w + 1.7 and z = (w (200 + L/2) + 170)/m |

The [Schmalz holding-force example](https://www.schmalz.com/en/support/know-how/vacuum-knowledge/the-vacuum-system-and-its-components/system-design-calculation-example/theoretical-holding-force-of-a-suction-cup) supplied in the task describes vertical loading using mass times total acceleration times the safety factor divided by friction. It gives 0.5 as a reference friction value for materials such as wood and metal and a factor of at least two for porous materials. The tipping moment is a project calculation. The gripper size, mass, pressure differential of 30 kPa, friction and factor two are model assumptions. The islandEightOnly flag is true below 100 mm height or if any margin is below -1e-6. The intake screen remains separate.

## Limits

This is a geometric and static check with sampled kinematic accelerations. It omits torques, vibration, seal deformation, leakage and power loss. No physical grip trials were conducted. Box alignment is exact. At 430 mm a lifted load has just 10 mm nominal headroom, so a physical design would need camera alignment and error allowances. Only the specified discrete heights are checked. Island 8, intake and outbound arms and robot-to-belt handoffs are outside this model. Charging a rounded worst case of 42 seconds to every rack transfer biases warehouse times upward. See [limitations](limitations.md).

## Rack cutaway (v34)

Run `film_rack()` from the tools path. Lane 1 supplies a 560 by 400 by 240 mm, 6 kg box to column 6 level 1. The second box leaves column 2 level 5 for lane 3. The low positive posture changes to high positive at rest. The loaded return and empty return reverse their corresponding paths. The two takes use the same joint rows, trapezoidal timing, grip and release intervals. The camera first shows the entire station and then follows the flange at the shelf opening. The near rack is removed in both views for visibility. This display choice leaves all clearance checks intact. The band marks the load, and the capsule drawing suppresses duplicate end surfaces at shared joints.

Each 30 fps take advances the model by 2/30 s per frame. The 59.624091 s sequence occupies 895 frames per take. The standard-library reference computes 150 samples of angles, flange position, axis, load and target from the independent routes. This is a kinematic illustration. No dynamics, seals or camera tracking errors are modeled.
