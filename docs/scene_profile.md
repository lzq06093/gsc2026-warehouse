# Timing the warehouse replay

A recorded scene is a projection of a completed run. A shorter projection does not change the simulated shipment time. This study times one synthetic four-order history at three sampling densities. It does not estimate throughput for the evaluation set.

## What costs time

On the 64-carton island film history, the MATLAB R2025a profiler separated simulation, independent traffic and island audits, and projection. A first diagnostic reused the fixture's stateful handler and was discarded. A fresh decode before each run restores all 648 events and 125 transport jobs. With profiling enabled the three blocks took about 2.10, 0.71 and 1.85 s respectively. The sum of exclusive times was used to avoid counting children twice.

The largest individual exclusive cost across the blocks was the scene reader at 1.061 s. The station dispatcher used 0.388 s of its own time. In the archived reader, line 279 called a membership test on all 440 shelf labels once per sample. The profiler attributed 1.257 s including descendants to that line for 1801 calls. The line cost and the exclusive function cost overlap. Do not add them. The profiler changes timing, so a separate paired experiment below measures the benefit.

## What changes

Within **one call** to `rap.warehouseScene`, build a dictionary for the shelf addresses. Test small station groups by matching each carton against the group, then count each occupied carton once. The count of positions starting with S still belongs to the rows layout. A rack input such as K1-IN is not a shelf such as K1-01-1.

On islands, reuse only the visible ID and location pairs, pallet rows and occupancy counts while all three stream cursors stay unchanged. The first sample always computes these fields. The event, deck and fetch streams retain their original tie order. Records can trigger conservative recomputation even if nothing moved. At a new query no cached values survive. Apply the oversize adjustment to the copy for that sample. Vehicle motion, interruptions, battery state, requests, service intervals, cart state and priority can vary without a carton movement and are read at every sample. There is no new operational switch or persistent state.

The scene projection is used after scheduling. The S9, S10 and S18 source identifiers therefore change even though their stage definitions and every scheduling routine remain intact. Existing archives retain their original identifiers. No gate is run by the benchmark.

## Two hand traces

The [one-carton fixture](../tests/fixtures/speed.json) gives seconds, one-based occupied bin, first robot x and y, failure bit, pending request count and visible pallet count. Each occupied bin contains one carton. All other bins must be zero.

1. In mix-8300086, before 1151 s the carton has not arrived. Arrival moves the one unit to bin 2. Unloading takes 18 s, giving 1169 and bin 3. Pickup at 1179 puts it on R1 in bin 4. At seconds 1179, 1180 and 1181 the coordinates are (6,1), (6,2) and (6,3). The cargo and four-bin prefix remain the same despite this motion. The request at 1196 is pending through the feed drop at 1203 and scan at 1205. Sorting ends 18 s later at 1223. Bin 10 then contains the carton and the pending count is zero.
2. In mix-8300175, pickup at 41 s moves the carton from bin 3 to bin 4. R1 stops at (6,4) at 44 s and recovers at 175 s. Those two frames differ in failure state while ownership stays the same. A feed drop at 196 and request at 199 precede placement at 216. At 233 the single carton is on a pallet in bin 9. At 234 the 18 s recall ends in a human handoff. The pallet remains visible, with a held count of one, and the carton appears only in bin 12. That state still holds at 235.

As a larger boundary check, a fetch recorded at 662 begins at 662 - 60 = 602 s in mix-8300147. The deck changes from OUT to MOVE, then to A1 at 662. After a return, the five remaining cartons split into three plus two at 746. Merely checking the total five misses the split. Separate replay probes omit the coincident request or delay the extra revision by one second to exercise each cursor independently. They are intentionally altered display inputs.

## Reproduction

Use a local source checkout with the old revision available. Create an unused comparison directory inside `out`. Put the exact archived `src/+rap/warehouseScene.m` from commit `a7fe11ecc9e6e9a49d02049faac09dca936c464a` in its `+before59` package. Use the Git blob, preserving LF. The tools check the resolved path and its SHA-256 `9c94d7fe760669154f769ca77f1d9489f1c10599f1473b04c346ca9381b55262`. No historical source needs editing.

In a fresh MATLAB session, add `tools` to the path. In the commands below, `baseline` names the comparison directory and `firstBank` and `secondBank` are the two original v33 synthetic JSON inputs.

```matlab
paired = profile_scene(baseline);
one = compare_speed(firstBank,0,baseline);
two = compare_speed(secondBank,512,baseline);
options = compare_scene_options(baseline);
history = replay_scene_archive(switchOffDirectory,baseline);
```

The archive reader expects the existing 20 v36 switch-off histories. It reconstructs timestamped events, deck changes, recalls and compressed vehicle tracks. It replays only the recorded event clocks. All inputs are local. No new order is selected.

- Warm both readers and the scheduler. Profile a separate pass. With profiling disabled, collect eight pairs per grid alternating the first reader every time. Start a fresh fixture handler in each pair. Require identical inputs and both value and byte equality. Exclude serialization, validation of the output and file writes from reader timings. Record the simulation and audit once per pair. The combined measurement sums these two common terms and each dense time within that pair before taking medians.
- Use `python -B tools/reference_speed.py --paired PAIRED_FILE` on the resulting `paired.json`. The summary checks the old and current source identity, the ordered runs and each output signature. It reports the ratio of medians, including slower runs if present. Timing is never a unit-test threshold.
- For each external bank use `python -B tools/reference_speed.py --bank BANK REPLAY_JSONL OFFSET` on the two outputs with offsets 0 and 512. Draw the endpoints, five clock pivots by modular arithmetic, four event pivots, and adjacent valid seconds. Deduplicate and sort. Read the original history independently of the decisions. Verify each native MATLAB JSON payload against both digests and the independent field values, including singleton dimensions and cell traversal order.
- Plain `python -B tools/reference_speed.py` recomputes the hand traces. The [review](review_v59.md) preserves the observed before and after table, local receipts and limitations.
