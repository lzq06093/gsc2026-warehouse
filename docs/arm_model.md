# UR20 kinematics and workcell geometry

The project selected UR20 on 2026-12-25 JST. UR10e is an independent algorithm check against a model supplied with MATLAB. The collision approximation, planning ranges, conventions and checks below are project design decisions. This release models poses and distances for simulation.

## Model sources and units

`rap.armModel("UR20")` and `rap.armModel("UR10e")` return the scalar fields `name`, `dMm`, `aMm`, `alphaDeg`, `limitsDeg`, `payloadKg`, `capsules` in that order. The nominal standard DH values come from the [Universal Robots parameter tables](https://www.universal-robots.com/articles/ur/application-installation/dh-parameters-for-calculations-of-kinematics-and-dynamics/). The project uses mm and degrees. The toolbox trees use meters and radians.

| Model | d (mm) | a (mm) | Nominal payload |
|---|---|---|---|
| UR20 | 236.3, 0, 0, 201, 159.3, 154.3 | 0, -862, -728.7, 0, 0, 0 | 20 kg |
| UR10e | 180.7, 0, 0, 174.15, 119.85, 116.55 | 0, -612.7, -571.55, 0, 0, 0 | 12.5 kg |

Both twist rows are 90, 0, 0, 90, -90, 0 degrees. Joint three uses a planning range of +/-180 degrees. This is the reduced ROS planning interval, not a physical stop. Other joints use +/-360 degrees. The nominal payload is descriptive. No payload limit is enforced.

The offsets and planning ranges use the [Universal Robots ROS 2 configuration](https://github.com/UniversalRobots/Universal_Robots_ROS2_Description/tree/rolling/config) (BSD-3-Clause). The shoulder and elbow offsets s and e are 260 and 43 mm on UR20 and 176.2 and 39.3 mm on UR10e. The physical base diameters of 245 and 190 mm inform the corresponding approximate radii. **All radii are modeling assumptions.** Source geometry files are never included.

Each of the eight records has `name`, `frame`, `aMm`, `bMm`, `radiusMm`. A capsule is a line segment swept by a ball. Endpoints below are local to DH frame k, with frame zero at the base.

| Name | k | Start | End | UR20 radius | UR10e radius |
|---|---:|---|---|---:|---:|
| base | 0 | (0,0,0) | (0,0,d1) | 125 | 95 |
| shoulder | 1 | (0,0,0) | (0,0,s) | 125 | 95 |
| upperArm | 2 | (-a2,0,s) | (0,0,s) | 100 | 75 |
| elbow | 2 | (0,0,s) | (0,0,e) | 100 | 75 |
| forearm | 3 | (-a3,0,e) | (0,0,e) | 80 | 60 |
| wrist1 | 3 | (0,0,e) | (0,0,d4) | 65 | 50 |
| wrist2 | 4 | (0,0,0) | (0,0,d5) | 65 | 50 |
| wrist3 | 5 | (0,0,0) | (0,0,d6) | 65 | 50 |

## Independent model checks

From the project root, run the following with Robotics System Toolbox.

~~~matlab
addpath('tools')
[report,folder] = check_arm_model();
~~~

The two standalone tools are outside S1. `armTree("UR20")` uses a row-format rigid body tree, standard DH fixed transforms, joint ranges from the model and zero body masses. A fixed, zero-mass mount at the root holds the base visual. A cylinder and two spheres represent each capsule. The model is unsuitable for dynamics. The output directory `out/arm-<timestamp>-JST/` contains `check_arm_model.json` and a 1600 by 1200 equal-scale `ur20_tree.png` from the toolbox viewer at [0 -90 -90 -90 90 0] degrees.

The standalone comparison used MATLAB R2025a (25.1.0.2943329) and Robotics System Toolbox 25.1 on 2026-12-25 JST. Each path used the same 1,000 configurations, locally generated with MRG32k3a seed 20270106. Position is the Euclidean norm of the translation error in mm. Rotation is the largest absolute matrix element difference. The limits are 1e-6 mm and 1e-9, respectively.

| Check | Translation (mm) | Rotation element |
|---|---:|---:|
| a. UR20 DH tree, all six frames | 1.0664770707e-12 | 9.4368957093e-16 |
| b. UR20 ROS origins, flange | 4.0249005118e-7 | 6.1514334999e-10 |
| c. Installed UR10e tool0 | 3.0073055395e-7 | 6.1183568281e-10 |

The second tree uses the independent [UR20 default kinematics](https://github.com/UniversalRobots/Universal_Robots_ROS2_Description/blob/rolling/config/ur20/default_kinematics.yaml). It translates each joint origin, applies Rz(yaw) Ry(pitch) Rx(roll) using the published decimal values and rotates around its own z axis. There is no flange correction. For the installed UR10e, premultiply the DH result by a 180-degree rotation about base z, with no end correction.

For each installed UR10e visual, transform its scaled vertices through the visual pose and body pose into the DH base frame. At each vertex take the minimum of distance to segment minus radius over **all eight** capsules. The table gives the largest positive excess across vertices and the 1,000 configurations. The radii were left unchanged.

| Body | Vertices | Maximum excess (mm) |
|---|---:|---:|
| base_link_inertia | 2574 | 0.049777 |
| shoulder_link | 15579 | 15.072781 |
| upper_arm_link | 21443 | 20.835786 |
| forearm_link | 9160 | 6.184202 |
| wrist_1_link | 8145 | 16.329515 |
| wrist_2_link | 9343 | 15.907388 |
| wrist_3_link | 532 | 1.074322 |

These sampled UR10e discrepancies cannot establish a clearance margin for UR20.

## Forward and inverse conventions

`rap.armForward(arm,qDeg)` takes a finite 1-by-6 double row and returns a 4-by-4-by-7 array. The first page is identity. Each next page appends Rz(q), Tz(d), Tx(a), Rx(alpha). Degree functions preserve exact quadrants. Forward evaluation does not choose a joint winding.

`rap.armInverse(arm,positionMm,yawDeg)` accepts a 1-by-3 flange center **relative to the arm base** and a scalar yaw. The required rotation has columns (cos yaw, sin yaw, 0), (sin yaw, -cos yaw, 0) and (0, 0, -1). With polar position angle phi and radius r, the shoulder branches are phi + 90 +/- acos(d4/r) in degrees. The lateral component is -d4. Let rho be the radial projection on the shoulder direction. For q5 equal to +90 or -90, the planar target is (d5 sin q5 - rho, d1 - d6 - z) with positive lengths -a2 and -a3. Solve both elbow branches by the cosine rule. Then q4 = q5 - q2 - q3 and q6 = q1 - q5 - yaw.

An inverse cosine argument outside [-1,1] by less than 1e-12 is clipped. A larger excess or equality at the threshold removes that branch. Each angle is in (-180,180]. Merge solutions whose circular differences are below 1e-6 degrees in every joint. Sort lexicographically after rounding comparison keys to six decimals and return the original angles. The result has zero to eight rows and six columns. An unreachable pose gives a 0-by-6 matrix.

For downward poses, q2 + q3 + q4 equals q5 modulo 360 degrees. Linear joint interpolation keeps the flange down if q5 is identical and the two endpoint sums are exactly equal, including the winding. This says nothing about collisions between endpoints. The [single-box planner](motion_planning.md) selects one unwrapped branch with a fixed shoulder convention.

## Workcell and geometry

The cell is a scalar struct of real, finite doubles. Base and pallet axes are parallel. The project uses a horizontal two-component load offset and rectangle rows in the format below.

| Field | Convention |
|---|---|
| baseMm | 1-by-3 base origin in the pallet frame |
| toolMm | Positive [length width height] from flange to suction face |
| loadMm | Positive [length width height] or zeros(0,3) |
| loadOffsetMm | [x y] from suction center to load top center in tool yaw coordinates |
| loadYawDeg | Scalar load rotation relative to tool yaw |
| obstacles | Rows [x y z dx dy h] from minimum corners with positive sizes, including zeros(0,6) for no obstacles |

`rap.armShapes(arm,qDeg,cell)` checks that every flange z-axis component is within 1e-6 of (0,0,-1). It returns pallet-frame `capsules`, `flangeMm`, `yawDeg`, `held` and `obstacles`. The original capsule frame indices identify the source frames. Held rows are [cx cy cz length width height yawDeg] with suction tool first and optional box second. The tool is vertically centered between flange and suction face. Rotate the load offset by ordinary positive planar yaw without reflection. Put the box top at the face and add the relative load yaw.

`rap.armClearance` returns the following quantities in mm. N counts obstacles and M counts held objects. The function makes no acceptance decision.

| Field | Shape | Meaning |
|---|---|---|
| linkObstacle | 7 by N | Links 2 through 8 to axis-aligned obstacles, subtracting radius |
| linkHeld | 5 by M | Links 1 through 5 to tool and box in each prism's local frame, subtracting radius |
| linkLink | 11 by 1 | Base against links 5-8, shoulder against 5-8, upper arm against 6-8, subtracting both radii |
| heldObstacle | M by N | Minimum signed overlap across horizontal axes and vertical intervals |

Negative capsule clearance indicates intersection. For held objects, positive overlap indicates penetration, zero means touching and a negative value indicates separation. Overlap is the length of the intersection of projected intervals, even under containment.

- `segmentBox(a,b,box)` partitions the segment at all face crossings and minimizes the quadratic squared distance on each interval. Endpoints and point segments are included.
- `segmentPair(a,b,c,d)` tests four endpoint projections and the interior common perpendicular. Parallel and point segments require only boundary checks.
- `rectangleOverlap(p,q)` takes rows [cx cy length width yawDeg] and checks projections on both pairs of local axes.

`rap.drawCell(file,arm,qDeg,cell)` uses the same shapes for a hidden equal-scale figure and closes it after printing a 1600 by 1200 PNG. For a sequence, supply an optional fifth argument `limitsMm` with two rows containing the finite lower and upper XYZ bounds. Each lower coordinate must be strictly below the corresponding upper one. This selects a fixed view. Omitting the argument retains the original automatic framing. An existing path raises `rap:FileExists`. Invalid model, pose, geometry or drawing inputs raise `rap:ArmInput`.

## Limits

The single-pose model omits torque, payload curves, speed, acceleration, cables, hoses and link deflection. Inverse, workcell and drawing queries exclude non-downward poses. The separate motion planner supplies a synthetic base, geometric bounds and a payload approximation. Neither the example base nor the motion station is a physical installation specification.

## Rack station

The [side-facing rack model](rack_arm.md) uses the same UR20 DH constants, standard forward map, capsule frames and distance primitives. Its branch-specific inverse and grip geometry are separate. The downward planner and previous stage inputs remain unchanged.
