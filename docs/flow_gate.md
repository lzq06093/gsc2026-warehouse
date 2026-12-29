# Gate 3 | Warehouse flow

This local development evaluation uses the island layout, traffic, two-arm workflow, real frozen planner and station. Formal evaluation on GitHub Actions is pending. The cases examine a fixed set of histories and cannot establish freedom from stalls on other inputs.

## Fixed inputs

Case s runs from 1 through 20. Each of its five orders has rank 1 + ((3(s - 1) + j - 1) mod 60) for j from 1 through 5. Retain the longest prefix with at most 400 boxes. Only the first 60 gate ranks are available. A separately approved second evaluation after a negative result would use ranks 61 through 120 with 1000 added to all four seed bases. Ranks 121 through 200 are reserved. There is no final evaluation input here.

Within each order use the permutation with seed 20270200 + 10s + j to assign one arrival every 10 seconds beginning at 10. Cases 1, 5, 6, 8, 12, 13, 15, 18 and 20 are stock. Round the last arrival plus one truck period up to a truck boundary to get notice time K. Through cases use K = 0. The first due time is K + 5400 and later orders add successive 1800-second periods. All orders are known at K. The real 7 homes and 440 slots are read from the island map.

| Cases | Added inputs |
|---|---|
| 1 and 2 | Ordinary flow |
| 3 through 9 | One request in each successive category below |
| 10 through 16 | Three requests in the same successive category |
| 17 and 18 | Stops, then one request each for rack, robot and feed |
| 19 and 20 | Four bad scans, then deck and sealed requests |

Stops use the first three robots from seed 20270400 + 10s at K + 600q for 60(q + 1) seconds. Scan defects alternate unreadable and mismatch using the first four intake-eligible entries from seed 20270500 + 10s. Each request q is chosen from a fresh run with all earlier requests and faults. Run once more for the recorded result.

## Request selection

Reconstruct maximal continuous, half-open intervals in input order. Clip starts to K. Require at least four seconds and a floored midpoint strictly after the previous request. Exclude all earlier targets. For the actual category prefer orders not previously used there. Select the first element of the seeded permutation with 20270600 + 10s + q. Record the window, midpoint, number of candidates, chosen position and actual category. Fall forward to the next category when empty and wrap from sealed to rack.

1. Expected from notice to arrival.
2. Inbound from successful intake through either inbound queue until pickup.
3. Rack from shelving to retrieval.
4. Robot from pickup to drop.
5. Feed from staging until the first scan starts.
6. Deck from placement or reopening while unsealed.
7. Sealed after closure and before loading or reopening.

## Six independent requirements

1. No stall or error. Finish every event. Each order must ship unless every box was recalled. An order entirely removed by defective labels does not receive this exception.
2. Reconcile identities at every event, count all boxes in the scene at every event time, then require one terminal place per box. Intake rejections remain separate.
3. Check every decision batch with validateWarehouse, then audit traffic and islands. Recreate each extraction from the captured input before the next event. Compare its full reply and cost and use auditRecall on all poses.
4. Every request reaches RET or a problem pallet without shipment or a manual handoff.
5. In cases 1 and 2 ship every intake-accepted box without handoff.
6. Require identical independent selection, events, transport jobs, layouts and tracks. The additional step comparison checks every origin, route, duration, end state and angle. Only angles permit an absolute error of 0.000001 degrees.

All six are required in every case. A completed negative case remains a passed computation. A stall is a negative result. A program exception is a failed job. The gate reads only the 20 checkpoints. Delivery lateness, utilization, rejected inputs, added pallets and recall wait times are descriptive.

## Three hand checks

- A single box is expected from 0 to 10, unloaded at 28, picked at 38, dropped at 50, shelved at 92 and retrieved at 141. The inbound interval stays [10,38) across unloading. The robot has [38,50) and storage has [92,141). The next pickup is at 150, feed at 162, scan starts at 170, placement at 190, closing at 210 and loading at 300. The final four intervals start at 150, 162, 190 and 210. Notice at 206 leaves exactly four deck seconds and midpoint 208. Notice at 207 excludes that interval.
- Suppose the first request midpoint is 24. Two feed intervals [20,28) and [25,31) have midpoints 24 and 28. With no robot candidate, feed is next. Only the second interval is later, so the selected time is 28.
- Two labels on the same two-box order both fail with no request on that order. Zero boxes remain and the order is Empty. Zero requests is less than two boxes. Check 1 must fail even if every other check succeeds. The synthetic case 19 includes this counterexample.

A further boundary control puts both boxes of one order in the feed. Box 1 was requested at second 3. Reopening a later window for it cannot make it eligible again. Box 2 alone remains in [1,9), so the midpoint is 5. Excluding previous orders by itself cannot enforce this.

## Reproduction and evidence

Use the project interpreter and an isolated output folder for each check. The synthetic commands need no external input.

```text
python -B tools/reference_flow_gate.py
python -B tools/reference_flow_gate.py --small out/small.jsonl
python -B tools/reference_flow_gate.py --synthetic-batch out/controls
```

In MATLAB add tools to the path. Use compare_flow on the JSON lines file and on the absolute controls directory. For split runs give the tool a second argument with the ordered indices. Pass the input and all observed.jsonl files to the Python --check-small mode. The 1000 seeds are 20273500 + i with one to three boxes per order. The synthetic batch runs from a generated 60-order source and checks the movie projection with no real inputs.

Rehearsal uses only the 50 tuning ranks. Use an isolated tree with the code and its sibling p1_data, run rehearse_gate3, generate the independent reference with --rehearsal and check the two output folders with --check-rehearsal. The stride is five modulo 50, with all other rules unchanged. These pilot runs do not count as gate evidence.

Archive the reviewed release first. For a single authorized local evaluation use run_local.py with --stage S9 and --timeout-seconds 25200. The launcher checks the input digest, reserves one attempt, creates six-worker independent controls, stages the verified data and runs the MATLAB jobs. The comparison is available only after each simulated outcome. On a normal budget break the launcher continues in place. Preserve the isolated root and its out/S9 checkpoints on interruption. Re-enter the same root with the same installed MATLAB and START_HERE('S9') only for an interrupted attempt. Never replace a completed checkpoint or start a fresh attempt to change a result.

Use reference_flow_gate.py --bundle with the original evidence for a full independent reconstruction. Use flow_report.py --write once and --compare thereafter. Keep the matching code archive. The comparison validates its archived computation, without requiring later warehouse code to keep that computation ID. For the silent overview add tools to the MATLAB path and pass the absolute f18.mat checkpoint to film_gate3. Only the anonymous recorded scene is used. Cover and frame checks remain under out/film_v35. See [review](history/review_v44.md).
