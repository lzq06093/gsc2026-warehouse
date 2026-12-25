# Gate 2 - fixed recall scenarios

The sampling schedule, replay thresholds and four local decision conditions are a **project design decision**. This review tests the [automatic recall loop](recall_run.md) on the same gate partition as P1. It does not estimate performance on the final evaluation group.

## Second evaluation (v25)

This project design decision preserves the four criteria and both five-plan comparisons below. For case s search only ranks 10s-5 through 10s-1 inclusive in ascending order. Use seed 20270220+s. The first evaluation used actual ranks 10, 20, ..., 200. The two samples cannot overlap. Exclude the entire pallet if any box has loadMargin below -1e-6 kg. Count every excluded pallet on every inspected rank, including the selected rank. The model assumes intake diverts such loads. Report the added pallets and the number of boxes finally on them for each case and in total. An automatic final Close still counts when a pallet was added.

S7 now starts with six synthetic controls x01 through x06 (K, L, M, N, P, Q). The Python generator supplies expected traces inside probeS7 so the stage remains independent of the S1 test tree. Compare each action, ownership, destination, route, margins, pose count and final angles. Any discrepancy or incident prevents the real probes. Only the twenty r probes enter the verdict.

Replay Home with an empty tool, treating rise as a vertical leg and the final path as joint motion. Apply the same point spacing, margins and pose counts. At each exchange and closure require home within 1e-9 degrees. Track parked stock and all departed decks independently. Only active stock and the two side tables enter station obstacles. Compare parked membership and poses on return. Check final ownership and multiplicity on every pallet.

## First evaluation selection (v24)

Use only the 200 gate orders returned by `rap.gateOrders(200)`. In `rap.recallScenario(orders,s)` start at gate rank 10s, for s from 1 through 20. Search forward only within that ten-order window, stopping at the end of the partition. An empty window is an error. No wraparound or selection from another partition is allowed.

Reconstruct the loose M1R layout on each attempted order using the frozen catalog, `rap.runConfig` and `rap.pickPlan`. Both selections use **five plans**, in the same order as `rap.comparePlans`.

1. Let n0 be the pallet count of B0. Compare B0 first and the four frozen B1 plans under limit n0 + 1.
2. Let n1 be the pallet count actually selected. Compare B0 first and the four frozen M1R plans under limit n1. Retain the winner even if its identifier is B0.

Follow pallet order, then each pallet's current boxIds order. Count every direct or indirect blocker. Cases cycle lower, middle and upper, giving 7, 7 and 6 requests respectively.

| Tier | Bottom | Blockers |
|---|---|---|
| Lower | zero | one or more |
| Middle | positive | one or more |
| Upper | positive | none |

Ignore uncovered boxes on the deck itself. For the first nonempty list of n eligible boxes, take the first one-based index from `rap.seededOrder(n,20270120+s)`. Use the full order ledger and request that single box at time zero. Other pallets remain outside the station. Run the automatic loop once. The scenario stores the case number, tier, gate rank, pallet and original box numbers, winning setting, order and deck counts, and number of blockers.

## Independent inspection

`rap.auditRecall(station,ledger,steps,finalLedger)` keeps its own inventory from the opening box poses, sizes, owners and weights. It uses the final request list to include requests received during handling. Close and Handover have no trajectory. An optional fifth argument adds test obstacles to the geometric inspection only.

Replay each joint segment at evenly spaced parameters. Start with the ceiling of the maximum joint change divided by 5 degrees, subtracting 1e-9 before the ceiling and taking at least one interval. On vertical legs use the absolute height change divided by 20 mm with the same rounding. Solve intermediate heights using armPosture at the recorded pickup yaw for legs 1 to 3 and release yaw for legs 4 to 6. Preserve both recorded endpoints. Count shared endpoints on both adjoining segments.

Track the 16 capsule endpoints and the eight corners of each held solid, including the suction tool. If any point moves more than 20 + 1e-6 mm between consecutive samples, double that segment's interval count and sample again. At every accepted sample compute all the armClearance matrices against the six fixed solids and every other box in the station. Include the moved box at its source on legs 1 and 2, as a held solid on legs 3 through 5 and at its destination on leg 6.

The 20 mm spacing targets a 10 mm allowance to the nearer sample. Add 1 mm of reserve for motion against a fixed solid and allow twice that sum for two moving solids. These are discrete screening margins. Chord lengths between samples alone cannot certify an arbitrary continuous path.

| Quantity | Requirement in mm |
|---|---:|
| Link to obstacle | at least 11 |
| Link to held solid | at least 22 |
| Link to link | at least 22 |
| Held overlap on joint legs | at most -11 |
| Held overlap on contact legs | at most 1e-6 |

Count at most one collision per action. Retain the three minima and two maximum overlaps. With no motion they are positive and negative infinities respectively, encoded as nulls in the JSON evidence. The extra obstacle for synthetic case A is excluded from surface checks.

At lift and again at set-down, inspect the active pallet and each occupied temporary table separately. Subtract each table's origin. Count one unstable surface per snapshot for any overlap, violation of the 1200 by 800 by 1500 mm envelope or failed nonnegative force and moment balance. A returned box leaves the station immediately.

Check source poses, joint continuity from home and between legs (1e-9 degrees), contact at each top center (1e-6 mm), quarter-turn orientation and the closing inventory including multiplicity. Compare deck membership and poses against the final ledger. Every requested box must have reached the return table on an automatically completed run. A human handoff can leave requests open. Store the step, measurement and value for each incident. The audit uses independent sampling, storage tracking and stability logic. It shares the nominal arm dimensions and armClearance with the geometric model, so an error in those dimensions can affect both sides.

## Prespecified decision

All four conditions are required. The totals across the twenty cases must be zero for collisions, unstable surfaces and mismatches. All seven lower cases must end with Close. One lower handoff fails condition 4. A handoff is recorded with its reason and never counted as an automatic completion. A failed condition remains reportable. Do not change the sample or retry to obtain a favorable outcome.

## First local decision and threshold history

**Gate 2 is not qualified.** Six of seven lower cases closed automatically. Case 4 required a handoff (`arrange`) when the greedy search found no complete rebuild sequence. The other handoff, case 2, belongs to the middle tier. The three audit counts are zero.

The original implementation accepted six or more lower completions. The user required all seven while the first S7 run was in progress, before the results were available. The task specification records the correction at 2026-12-25 19:26 JST. The first archive reflects the earlier implementation. The revised verdict changes the S7 computation version and requires a fresh run of the same cases. The sampling and motion policies remain fixed.

## Local evidence

After the controls, S7 has twenty episode checkpoints named r01 through r20 and one gate checkpoint. Session, reserve and cumulative budgets are 1200, 120 and 14400 seconds. A normal budget break can resume in the same work directory with passed checkpoints retained. A program exception fails the job. A completed observation remains passed even with an incident, and an incident blocks further scenarios. The gate reads only the twenty compatible checkpoints.

Each observation retains the scenario, the complete initial layout by numeric indices, step poses, rotations, routes, yaws, leg angles, counts, final joints, outcome, audit and separate timings. Only local evidence archives contain motion details. The tracked reports omit source identifiers, box sizes and coordinates.

Both the launcher and `tools/recall_report.py` independently rebuild the frozen packing choices from the original gate rows. They compare the selected settings and pallet counts with the P1 gate CSV, then compare the layout and chosen box, every action and pose, routes and joint rows, including final angles within 1e-6 degrees. The Python geometric audit only replays synthetic cases. The real geometric inspection in these archives is the MATLAB calculation pending separate review.

Use `python -B tools/recall_report.py --compare dist/T2_v29_S7_local_results.zip` for the current regression. The read-only `--compare` mode checks archive provenance, reconstructs results and compares them with the stored files. A reproducible unfavorable outcome still exits successfully. Local evidence is preliminary. The formal gate must be repeated in GitHub Actions.

## v29 regression of the second decision

The singleton fix removes false ledger errors for an empty selection from one box. The v29 regression repeats the same six controls and twenty scenarios. Publication of the [v29 report](../results/p2_recall.md) requires exact agreement with the second decision on all twenty scenarios, including every move, position, path, count and reason. Only release provenance and measured program runtimes change in the report. This remains evaluation 2. See the [regression record](genai/log.md) for the comparison.
