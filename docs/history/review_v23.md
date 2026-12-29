# P2-4 v23 review guide

The [automatic recall loop](../recall_run.md) joins the [ledger](../recall_model.md), [gate](../safety_gate.md) and [motion planner](../motion_planning.md). Use only synthetic episodes for this review. No P2 performance estimate on real orders is included.

## Reproduction

Run the following checks from the repository root. The last compares existing P1 evidence with read-only access to the original inputs.

~~~text
python -B tools/transitions.py
python -B tools/verify_t1.py
python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip
~~~

Use the explicit S1 option of the local launcher in a clean checkout. The development verdict is separate from the environment status. The elapsed limits are 240 seconds for the launcher and 300 seconds for the Python suite. Release v23 retains the earlier 284 MATLAB cases and 125 Python checks. The fifteenth MATLAB suite is runTest. The package omits previous review guides and real data. Standalone model and film tools remain outside all computation stages.

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `c0711d4c2746e8b53` |
| S2 | `c9c8fe0401de9e053` |
| S4 | `c5e9d1b5c89c3b5f4` |
| S5 | `ce242df384a857d65` |
| S6 | `c16c8e1c655ad2e38` |

## What to inspect

- The second table changes the fixed obstacle list. The regenerated single-box fixture is byte-identical. The ten earlier transfer outcomes and the 40 synthetic transfers remain covered.
- The original two-box search remains [125, 438, 2856, 125]. The extended search adds MakeRoom attempts by both actors and expects [125, 442, 3352, 125]. The numbers are states, accepted events, rejected attempts and states able to reach completion. The old four-box expectation remains 0.411044.
- `tools/reference_run.py` calculates a separate synthetic reference with the existing motion and support oracles. An independent inventory audit uses pairwise intersection, boundary and contact area calculations after each step. The checker regenerates the JSON in memory. Only an explicit `--write` refreshes it on disk.
- Inspect `V23_FIXED` for A through J. A, B, C, D, E, G and J finish with Close. E injects a later request and needs a Shift. G requires an extra rotated removal during rebuilding. F, H and I hand off with heavy, arrange and access respectively. F moves nothing. I reaches 68.713272 mm minimum modeled link clearance. The other moving examples reach 111.3 mm.
- The checker pins all action sequences and destinations and four specified final joint rows. MATLAB compares every source, destination, box ID, rotation and route, audits the ledger and pallet after every step and checks final joints within 1e-6 degrees of Python.
- The twelve random examples use seed 20270108, eight to sixteen boxes and one or two requests. Samples within 1e-5 of a tested motion margin are skipped. Each `V23_RUN` line reports elapsed seconds for the profiled replay including assertions. Poses count calls to poseGap and armClearance, including attempts and repeated evaluations. They are clearance evaluations, not distinct configurations or physical time.
- Separate tests force buffer exhaustion by banning storage alternatives, force the fortieth failure using a covered destination and exercise a gate refusal using an unsupported pose. The 500-step defensive limit is present but has no runtime example.
