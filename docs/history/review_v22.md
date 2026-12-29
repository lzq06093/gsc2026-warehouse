# P2-4 v22 single-transfer review guide

The [motion planner](../motion_planning.md) accepts a caller-supplied box and two placements. Selection, alternative locations and changes to the [recall ledger](../recall_model.md) are outside this release. The [static safety gate](../safety_gate.md) remains a separate check.

## Reproduction

Run `python -B tools/transitions.py` and `python -B tools/verify_t1.py` for offline checks. The motion oracle recomputes the fixture in memory. Only an explicit `python -B tools/reference_move.py --write` writes the fixture. To compare the existing P1 evidence use `python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip`. This command reads the original input and archive without executing a new experiment.

Run only the explicit S1 stage in a fresh code copy. The time limit for the complete launcher run is 210 seconds. The v21 timing comparison used all six alternating runs with medians 145.923 and 149.741 seconds. The local development verdict remains separate from the full stage status.

| Component | Version |
|---|---|
| Framework | `fb74aeca1d133477c` |
| S1 | `c3b4372ded174a1d8` |
| S2 | `c9c8fe0401de9e053` |
| S4 | `c5e9d1b5c89c3b5f4` |
| S5 | `ce242df384a857d65` |
| S6 | `c16c8e1c655ad2e38` |

The Python checks retain the prior collector digests after removing only the added registrations. They verify the unchanged arm geometry and reconstruct the earlier arm suite without its fixed-limit drawing test. The optional film tool and two model tools are packaged outside S1.

## Motion cases

The first three examples succeed. B starts at the end of A and J at the end of B. All other examples start at home. D through J exercise heavy, covered, pick, reach, place, approach and carry failures respectively. The checks compare every returned waypoint, route index, sampled minimum and joint endpoint to the independently computed fixture.

| Case | Approach / carry | Flange heights (mm) | Yaws (degrees) | Link minimum (mm) | Held minimum (mm) |
|---|---|---|---|---:|---:|
| A | 0 / 1 | 700 / 500 | 90 / -90 | 111.300000 | 49.956715 |
| B | 0 / 2 | 500 / 500 | -90 / 180 | 111.300000 | 50.000000 |
| C | 0 / 1 | 1200 / 600 | 90 / -90 | 89.716004 | 30.785252 |

The Python oracle uses a planar triangle, explicit world-space link bends and a sweep over changes in the squared-distance derivative. It reads numerical station and arm definitions from the project. Seeds 20270107, 20270108 and 20270109 generate reachable poses, clearance cases and moves. The move generator excludes uncertain numerical decisions close to a clearance or payload threshold. Intended plane contacts remain part of the vertical test.

- 220 postures are checked against forward kinematics and the full inverse solution set.
- 100 clearance queries include 32 with 40 obstacles, both load states and empty scenes. The warm timing marker averages ten passes over the 32 cases.
- Of 40 synthetic moves, 27 succeed, five are too heavy, six are covered and two fail during pickup. Successful cases include both orientations for pallet to buffer, buffer to pallet and pallet to return table.
- The dense checker visits 70,852 poses over all 30 successful fixed and random plans. It reconstructs v21 frames and uses the v21 inverse branches for intermediate vertical positions. Each interval has a point displacement bound of at most 5 mm. Bounding boxes can certify separation, with independent distance solvers for the remaining pairs. The checks enforce the 45, 40 and 15 mm bounds and the vertical overlap tolerance. The interval arguments in the motion document explain why the adaptive check covers the path between sampled poses.

Transcript markers are `V22_POSTURE`, `V22_GAP` and `V22_PLAN`. The film is a separate illustration. In MATLAB add `tools` to the path and run `film_move()`. Inspect `move_A.mp4` and the six leg images under the new `out/film-<timestamp>-JST/` directory. The tool decodes the video to check for blank frames.
