# Warehouse overview

The projection supports rows and [rack islands](rack_islands.md). It reads the map layout, leaving dispatch untouched. The [station checks](rack_arm.md) cover the local UR20 model.

This read-only view uses completed [two-arm runs](two_arms.md). It never advances the warehouse clock or changes a dispatch decision.

## Sample a run

```matlab
addpath('src')
S = rap.warehouseScene(W,[0 600 1200 1338 1800]);
h = rap.drawWarehouse(W.map,orderIds,S(1));
h = rap.drawWarehouse(W.map,orderIds,S(4),h);
imwrite(print(h.figure,'-RGBImage','-r100'),'overview.png')
close(h.figure)
```

Supply an ordered string vector of order IDs and strictly increasing integer seconds between zero and the end of the run. The renderer creates an invisible figure. Reuse its handles to update the picture in place. Export at 100 dots per inch using the configured paper size for 1920 by 1080 pixels.

## Reading the map

The grid uses one-based cell centers. Positive x points right and positive y points up. Intake ports are at the bottom. Four bars within each rack cell show levels from left to right. Order colors repeat after eight colors. A numbered robot carries a small colored rectangle above its number when loaded. The fleet row also identifies stopped robots. Red outlines mark pending recalls in racks, on robots and at sorting lanes. The adjacent station tiles give order and problem pallet quantities. The action and active identifiers appear in the side panel. An overflow marker counts additional pallets.

The arm center sits 2.45 cells inward from the center of its feeds. Its order pallet appears on the left and its problem pallet on the right. Both pallets, the arm base, outbound buffer and truck are schematic. During the 60-second transfer the inventory still counts boxes on the moving pallet. The renderer does not place that pallet on a route.

## Reconstruction

Use only the map, identities, event and deck logs, request intervals, original arm call times and robot tracks. At each second apply logged events in order, then deck changes, then departures from OUT for a fetch. A sparse query processes the intervening history too. A robot carries a box from Pick through the instant before Drop. A failure remains active until recovery. Every track holds its last position when it ends.

Scan, exchange and fetch durations come from the map. Sort and placement start when scanning finishes. A take starts at the recorded call and ends at Recall, including any problem pallet exchanges. All intervals exclude their end second. New extra decks take ownership of their recorded members. The first placement makes a pallet visible. Depart removes the loaded decks and moves their boxes to the shipped total.

The ten counts follow the flow from expected, intake, rack, robot, feed, order pallet and problem pallet to robot returns, human holds and shipment. Each box contributes once. See [record types](data_model.md) and [review checks](history/review_v44.md).

## Render the synthetic example

```matlab
addpath('tools')
[folder,report] = film_warehouse();
```

The film uses the supplied plan and arm replies for busy-warehouse. It covers model seconds 0 through 1800 inclusive at one second per frame and 30 frames per second. Its first departure is the last frame. The full synthetic run continues to second 3600. Each call creates a new folder under out with warehouse_overview.mp4, warehouse_overview.png at second 1338, five decoded frames and a read-back report. The film uses no real orders.

## Island view

The 13 inventory columns are expected boxes, inbound pallets, intake belts, robots, rack inputs, slots, rack outputs, feeds, order pallets, issue pallets, returns, human holds and shipments. They partition all scheduled boxes. The 18 belts are variable-length rows in a cell column, with the address first and up to two box identifiers in arrival order. Unload, Shelve, Retrieve and a pass through the island remove the source box only on completion. Door and rack actions occupy half-open intervals ending at their logged completion. The map provides both durations. A retrieval indicates its last source shelf. A pass indicates the island input.

The eight islands use five narrow rectangles per column in increasing level order from left to right on long faces and bottom to top on rear faces. Turquoise frames mark rack inputs and grey-blue frames mark outputs. The lower or left position is the front of a FIFO. Small chevrons show one-way travel. A triangular tab shows the island opening. Active arms extend toward the task. The arm directions, transfer count, outbound area and truck positions are schematic. Red outlines mark pending requests and their visible locations. Station counts show pallet quantities. A stopped robot changes color and the fleet row spells out its status. All figures update existing artists.

The example uses four orders with sixteen single-layer boxes each. Use the seeded order generator with consecutive seeds for the four arrival permutations. Search base seeds in ascending order starting at 34001. Keep the first with stored, staged and stacking requests completed, an unreadable label, a 90-second stop, a direct pass and departure of all four orders on the first truck. The first match was 34021 after 21 candidates. The BR deck uses a scripted synthetic reply at 910 seconds with a return 31 seconds later and a 46-second cycle. This choice is for illustration only.

Run `python -B tools/make_film_case.py` and `python -B tools/reference_scene.py` to verify the history and records. Each control selects sorted distinct event seconds and floor midpoints. Over 80 entries, take positions floor(j (n - 1) / 79) for j from 0 through 79. Each island scene JSON wraps gzip-compressed, base64-encoded JSON lines to preserve all fields within the file limit. A header row gives the name and times. One row per sample follows, retaining all empty queues. The reference compares decoded records. The original rows files retain their byte checks.

The external comparison uses the concatenated v33 synthetic files in order. Select global indices 1, 6, ..., 996 and use the same spacing for 20 times. Generate the lines with `python -B tools/reference_scene.py --external A.json B.json --output samples.jsonl`. In MATLAB call `compare_islands(file,indices,sceneFile,offset)` once per input using all indices and offset zero or the size of the preceding input. This checks 4000 projections in addition to 1040 complete histories.

### Small manual checks

1. One ordinary box arrives at 10 with one robot. The first door stays active at seconds 10 through 27 because 10 + 18 = 28. The box occupies B1 at 28 through 37 because the robot starts two cells away with an eight-second pickup. At 38 the robot holds it.
2. Raise that box to 431 mm. It exceeds 430 by one, so HOLD has one box on arrival and neither arm starts.
3. Use two robots and stop the first for five seconds at 1. The half-open interval [1,6) makes the flags at 1, 5 and 6 equal to 1, 1 and 0. No box has arrived yet.

In MATLAB, `film_islands()` renders 1801 frames covering seconds 0 through 1800 at 30 fps, from the synthetic log. Above 3600 frames the sampling interval becomes two seconds. Six stills show startup, peak inbound inventory, simultaneous activity, recall, a stopped robot and the last minute before departure. `check_film` decodes all frames.
