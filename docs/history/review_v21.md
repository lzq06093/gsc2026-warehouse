# P2-3 v21 review guide

The station uses UR20. UR10e serves only as a reference. Read the [arm model](../arm_model.md) for the supplied nominal parameters, frame conventions, visual coverage limits and distance signs. The implementation computes individual poses. It does not choose mounting, a path, a replacement position or clearance thresholds.

## Verification sequence

1. In MATLAB with Robotics System Toolbox, run `addpath('tools')` and `[report,folder] = check_arm_model();`. Check all three flags, the seven body measurements and the hidden-viewer PNG. The standalone check has its own fixed stream and is outside S1. It uses only installed meshes.
2. Run `python -B tools/transitions.py` and `python -B tools/verify_t1.py` for offline verification. `python -B tools/reference_arm.py` compares both synthetic fixture files in memory. Only its explicit `--write` option writes the fixtures.
3. The separate command `python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip` reproduces the archived P1 comparisons. It requires local evidence and read-only access to the original data. No new packing or recall experiment is performed.
4. Run the explicit S1 stage in a fresh copy. Inspect the development verdict separately from the stage status. The arm suite writes `pick.png` and `raised.png` to a new `out/cell-<timestamp>-JST/` directory under the running code copy. These are separate poses, with no assumed motion between them.

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `cb9a70ca4d016f44a` |
| S2 | `c9c8fe0401de9e053` |
| S4 | `c5e9d1b5c89c3b5f4` |
| S5 | `ce242df384a857d65` |
| S6 | `c16c8e1c655ad2e38` |

The code ZIP includes both standalone MATLAB tools. Only the named tool pair is exempt from S1 membership. The Python checks pin the full collector and also remove exactly the new suite registration to verify the preceding version.

## Independent numerical checks

The Python reference reads the model constants from the same parameter definition. Check b in the standalone tool uses independent ROS origin data to catch transcription errors. Python transports axes and origins, finds shoulder tangents, intersects planar circles and obtains the final angle by projection. MATLAB uses DH matrices, cosine rules and a wrist-angle identity. S1 has no random number generation in the arm suite. It reads fixed fixtures produced with Python seed 20270106 for angles and positions and 20270107 for geometry.

| Model | Random targets | 0 / 4 / 8 branches | Full angle comparisons | Original downward poses |
|---|---:|---:|---:|---:|
| UR20 | 300 | 8 / 45 / 247 | 100 | 300 |
| UR10e | 100 | 28 / 21 / 51 | 30 | 100 |

Each inverse branch is checked against the target pose. The tests check the angle interval, ordering, uniqueness, tangent cases and recovery of original angles. For 110 endpoint pairs the wrist bend and the unwrapped sum of joints 2 to 4 stay equal. The interpolation test evaluates endpoints, 101 internal grid points and an additional fixture fraction per pair.

The reference minimizes squared distances by bisection of a monotone derivative and separately refines sampled point grids. For rectangles it compares analytical projection widths with subdivided edges. Each primitive has 200 random cases plus fixed examples. The entire workcell uses 100 random cases and compares every entry of all four matrices. A negative capsule clearance or positive prism intersection occurred in 58 cases and neither occurred in 42. This sign classification adds no clearance margin.

See transcript lines beginning with `V21_IK`, `V21_BLEND` and `V21_CELLS`. The fixed workcell uses the eight unrounded inverse solutions. Tool overlap against the pallet and adjacent box is -200 and -225 mm. The load touches both. The two drawings check equal scale, dimensions, nonblank content, changed geometry and refusal to overwrite an existing image.
