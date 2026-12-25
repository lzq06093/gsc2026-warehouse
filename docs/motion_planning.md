# Single-box motion in the recall station

## Return before pallet departure

As a project design decision, `rap.homeMove(station,qDeg,boxes)` calls the same five ordered `rap.routeLeg` alternatives used by approach and carry. Test the empty tool against fixed solids and all station boxes. If no connection works, keep yaw fixed and try one vertical rise to the maximum box top (zero when empty) plus lift and tool height. The target must be higher. Check this leg with lineLeg and try the five connections again. Failure gives reason home. A success ends at homeDeg with a joint home leg, preceded only when needed by a line rise. The result records the route, minimum link clearance across legs, held clearance and optional flange height riseToMm (NaN without a rise).

Given the current UR20 joints, one source, one destination and all other boxes, the planner either returns a six-leg motion or gives a failure reason. All station settings and motion policies here are **project design decisions** for a synthetic workcell. The geometry is in pallet coordinates, with millimeters, kilograms and degrees. The [recall ledger](recall_model.md) and [pallet safety gate](safety_gate.md) remain separate. The [recall loop](recall_run.md) selects boxes and replacement locations before calling this planner.

## Reproduce transfer A

~~~matlab
addpath('src')
s = rap.recallStation();
move = struct('fromMm',[0 0 0 600 400 200], ...
              'toMm',[s.bufferOriginMm(1,:) 600 400 200],'weightKg',12);
other = [600 0 0 600 400 200];
result = rap.planMove(s,s.homeDeg,move,other);
disp(result)
~~~

Use `result.endDeg` as the next starting configuration only after an accepted move. A failed plan contains no executable legs. Invalid inputs raise `rap:MoveInput`.

## Station

`rap.recallStation()` is the source for the station constants. The [arm model](arm_model.md) supplies the nominal UR20 chain and approximate capsule radii.

| Field | Value or construction |
|---|---|
| arm | UR20 |
| baseMm | [600 -450 1200] |
| toolMm | [100 100 250] |
| toolMassKg | 1.7 |
| linkMarginMm | 50, including 20 for motion and 30 for uncertain link thickness |
| heldMarginMm | 20 on joint legs |
| liftMm | 50 above the selected neighborhood |
| bufferOriginMm | [0 -1700 0] behind and [-1300 -850 0] to the left, each 1200 by 800 |
| returnCenterMm | [1500 -450 0] |
| homeDeg | Fixed posture at flange [1300 -450 1800], yaw zero |

Each row of `fixedMm` is a minimum corner and three positive extents. All six rows participate in checking.

| Solid | [x y z dx dy h] |
|---|---|
| Pallet | [0 0 -150 1200 800 150] |
| Rear buffer | [0 -1700 -150 1200 800 150] |
| Left buffer | [-1300 -850 -150 1200 800 150] |
| Return table | [1100 -850 -150 800 800 150] |
| Base column | [475 -575 -150 250 250 1350] |
| Floor | [-1500 -3000 -250 4500 5000 100] |

The generic suction tool is assumed. Its 100 mm span fits the 110 mm narrow-box design reference. The height balances wrist clearance against the load moment arm. The 30 mm allowance reflects uncertainty in the assumed radii. The UR10e comparison cannot bound actual UR20 dimensions.

## Fixed inverse branch

`rap.armPosture(s,positionMm,yawDeg)` accepts a finite flange position row in the pallet frame. Subtract the base to obtain (x,y,z). Write r = hypot(x,y), A2 = -a2 and A3 = -a3. Use degree functions and the polar angle in (-180,180].

~~~text
q1 = atan2d(y,x) - acosd(d4/r) + 90
u  = sqrt(r^2 - d4^2) - d5
h  = z + d6 - d1
k  = (u^2 + h^2 - A2^2 - A3^2)/(2 A2 A3)
q3 = -acosd(k)
q2 = atan2d(h,u) - atan2d(-A3 sind(q3), -A2 - A3 cosd(q3))
q4 = -270 - q2 - q3
q5 = 90
q6 = q1 - 90 - yaw
~~~

Move q2 into [-270,90) before computing q4. Keep the supplied yaw unwrapped. Return a 0-by-6 matrix when r <= d4, u <= 0, |k| > 1, 1 - k^2 < 0.01, |q4| > 360 or |q6| > 360. Otherwise return a 1-by-6 row. These restrictions keep the elbow away from folded and straight singularities. The shoulder convention takes the front-to-back transfer around the right side. Joint interpolation preserves q5 and the unwrapped sum q2 + q3 + q4, keeping the flange down.

## Payload estimate

Let w and H be the positive box mass and height, m the tool mass and T its height. The combined mass is M = w + m and the flange-to-center offset is X = (w(T + H/2) + mT/2)/M. The headroom returned by `rap.loadMargin(s,w,H)` is

~~~text
0.95 min(20, 24 - X/50) - M
~~~

The line is a visual approximation of the [UR20 datasheet plot](https://www.universal-robots.com/manuals/latest/en/datasheets/ur20/), using 20 kg at 200 mm, 16 kg at 400 mm and 8 kg at 800 mm. The 0.95 factor accounts for reading a graph. This estimate is not a certified load envelope.

## Clearance at one pose

`rap.poseGap(s,qDeg,loadMm,obstacles)` uses the same shapes as `rap.armClearance`. The load is a positive size row in suction coordinates or zeros(0,3) for an empty tool. The suction point is centered with zero relative yaw. Obstacles have six columns, including zeros(0,6) for none.

| Field | Reduction |
|---|---|
| linkObstacleMm | Minimum link-to-obstacle distance minus capsule radius |
| linkHeldMm | Minimum clearance to tool or carried box |
| linkLinkMm | Minimum clearance of the eleven specified self pairs |
| heldOverlapMm | Largest signed prism overlap, positive for penetration |

Each segment lies inside its axis-aligned bounding box. The distance between bounding boxes minus radii is therefore a lower bound. Visit pairs in ascending order of this bound and stop once no pending pair can improve the exact minimum. The local tool frame permits the same pruning for held objects. For overlap, intersect the projected intervals along both horizontal pairs of axes and vertical z. Containment uses actual intersection length. With no obstacles the external link minimum is positive infinity and maximum held overlap is negative infinity.

## Adaptive legs and interval bounds

Both leg queries return `accepted`, `linkMm`, `heldMm` and `poses`. The reported minima are measured at checked poses. A vertical leg reports NaN for held clearance because it checks the full swept prisms instead. The counts include evaluated gap poses, excluding trial heights used only to bound the step.

Write a, b, c for the three link minima and f for minus the maximum held overlap. The nominal limits are 50 for link distances and 20 for joint-leg carried clearance. Reject only if the inner minimum below is less than -1e-6 mm, before applying the 10 mm floor. This project design decision avoids changing routes on floating-point noise at exact contact margins.

~~~text
L = max(10, min(a - 50, (b - 50)/2, (c - 50)/2, f - 20))
~~~

Omit the last term on vertical legs. Distances to fixed objects can decrease at most by the displacement of a moving set. Distances between two moving sets can decrease by the sum of their displacements. A positive separating projection gap gives a lower bound on Euclidean separation. This argument does not require the same separating axis to remain optimal.

### Joint interpolation

`rap.jointLeg(s,qFrom,qTo,loadMm,obstacles)` uses the straight segment between the specified unwrapped joint rows. Require the same q5 and agreement of the q2 + q3 + q4 sums to 1e-9 degrees. Use the following bound with joint differences in radians.

~~~text
rho = hypot(A2 + A3 + d5, shoulder length)
w   = max(tool horizontal diagonal, load horizontal diagonal)/2
M   = |dq1| rho + |dq2| A2 + |dq2 + dq3| A3 + |dq1 - dq6| w
~~~

The first term bounds the sweep of the link axes and flange center about the base. The next two bound the two planar link rotations using arc lengths. With a downward flange, wrist orientation in the vertical plane is fixed and the horizontal yaw changes by dq1 - dq6. The last term bounds the rotation of the centered prisms. A capsule is a segment plus a fixed ball, so moving the axis endpoints by a bounded distance gives the same set-displacement bound. Convex interpolation along each segment extends that bound to the entire axis.

Start at t = 0. Advance by L/M capped at t = 1 and check the endpoint. When M is zero check both endpoints. For every point inside a certified subinterval, one checked endpoint is at most half the interval away in the interpolation parameter.

### Vertical translation

`rap.lineLeg(s,xyMm,zFrom,zTo,yawDeg,loadMm,obstacles)` holds xy and yaw fixed. Yaw must be within 1e-6 degrees of a multiple of 90. Check the full height swept by each prism against every obstacle before testing the links. The minimum projected overlap across all axes may be at most 1e-6 mm. Face contact is allowed. The tool and box are swept separately so that a larger load cannot enlarge the entire tool column.

For each flange height use the fixed inverse branch. At fixed xy the shoulder and wrist yaw stay constant. In the planar two-link chain, the elbow velocity is perpendicular to the upper link. Its projection onto the forearm equals the projection of the wrist velocity because the forearm has fixed length. The projection factor in absolute value is |sin q3|. Unit vertical travel thus bounds elbow displacement rate by 1/|sin q3|. All other link-axis endpoints are fixed, translate vertically or share the elbow's displacement.

On an interval let m be the minimum elbow sine magnitude. The cosine k is affine in h squared, so its largest absolute value occurs at an endpoint or at h = 0 when that height is crossed. Check these locations, including the level baseZ + d1 - d6 when applicable. Start with e = min(L, remaining height). Require m >= 0.1 and e/m <= L. Halve a failing step and reject if a step below 0.5 mm still fails. Check the terminal height.

### Between samples

A point at most half a subinterval from an endpoint moves at most L/2 from that endpoint's geometry. When the minimum slack determines L, the available slack covers even the full interval, with a factor of two for two moving sets. When the 10 mm floor determines L, the nearest sampled endpoint bounds single-set loss by 5 mm and two-set loss by 10 mm. The modeled minima between checks are therefore 45 mm from a link to a fixed obstacle, 40 mm between checked links or a link and a held object, and 15 mm between a carried prism and an obstacle on a joint leg. Vertical held-object motion uses the swept-contact rule instead. These nominal bounds concern only the geometric pairs defined by the model and carry the stated numerical tolerance. The [post-run audit](recall_gate.md) samples independently.

## Planning and rejection order

`rap.planMove(s,qDeg,move,boxes)` requires a current fixed-branch angle row and a scalar move with `fromMm`, `toMm` and `weightKg`. Use [x y z dx dy h] for both placements. Heights must agree. The two horizontal dimensions may be swapped. The N-by-6 boxes array excludes the moving box. Always include the five fixed obstacles.

| Leg | Motion | Load | Extra obstacle |
|---|---|---|---|
| approach | Joint | Empty | Source |
| descend | Vertical | Empty | Source |
| lift | Vertical | Box | None |
| carry | Joint | Box | None |
| lower | Vertical | Box | None |
| retreat | Vertical | Empty | Destination |

First reject a load margin below -1e-6 kg as `heavy`. Reject `covered` if another box or fixed object overlaps by more than 1e-6 mm in both horizontal directions and rises more than 1e-6 mm above either placement's bottom. At pickup try yaw multiples of 90 in [-720,720]. Among reachable candidates minimize absolute q6 change from the starting angle. Break ties within 1e-6 degrees toward smaller yaw. Failure gives `reach`.

For each placement, consider boxes with both horizontal gaps strictly below 25 mm, then below 800 mm. Take the larger of the placement bottom and the highest neighbor top, add the lift allowance, box height and tool height to get flange height. Ignore fixed objects for this calculation. Collapse equal heights.

For each reachable pickup height, check descend and lift, then approach. Choose the destination yaw closest in q6 to the raised pickup configuration, with the same tie rule. Candidates are pickup yaw plus 90 degrees for swapped dimensions, otherwise zero additional degrees, then plus 180 times each integer from -4 through 4. Account for pickup yaw when expressing the box size in tool coordinates. For each reachable destination height check lower and retreat before trying carry. Return the first success.

Joint routes are tried in order. Route 0 is direct. Routes 1 through 4 use two waypoints with (radius, extra height) in mm of (700,0), (700,300), (850,0) and (850,300). Pull the two flange endpoints horizontally toward the base to at most the selected radius. Retain each endpoint yaw and use the higher endpoint height plus the extra height. Skip unreachable waypoints. If all combinations fail, return the furthest stage reached, in increasing order of `reach`, `pick`, `approach`, `place`, `carry`.

The scalar result contains `accepted`, `reason`, `legs`, `endDeg`, `linkMm`, `heldMm`, `route`, `flangeZMm` and `yawDeg`. A success has an empty reason. Each leg records its name, kind, K-by-6 waypoint angles and loaded flag. Use height interpolation with fresh postures for vertical legs. The two route indices describe approach and carry. The two heights and yaws follow pickup and destination order. Link clearance is the minimum across all six legs. Held clearance covers the two joint legs. Failure leaves a 1-by-0 leg array, 0-by-6 final angles and NaN measurements and route fields.

## Illustration and limitations

`tools/film_move.m` renders A at approximately 60 mm of motion bound per joint sample or 60 mm of vertical travel per height sample. The camera remains fixed. The floor is omitted only from the drawing and the placed box stays on its destination during retreat. Short pauses separate legs. Playback at 30 fps is illustrative and does not represent real actuator speeds.

The model omits velocity and acceleration limits, joint torques, available suction, impact on placement, hoses, box deformation and positioning errors. No physical safety certification, packing choice, recall decision or stability reassessment is implied.
