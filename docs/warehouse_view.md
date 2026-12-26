# Warehouse overview

This read-only view supports the rows layout. Passing [rack islands](rack_islands.md) to `rap.warehouseScene` raises `rap:SceneInput`. The [station checks](rack_arm.md) cover the local UR20 model. The island view is scheduled for v34. Gate 3 follows completion of the layout.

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

The ten counts follow the flow from expected, intake, rack, robot, feed, order pallet and problem pallet to robot returns, human holds and shipment. Each box contributes once. See [record types](data_model.md) and [review checks](review_v33.md).

## Render the synthetic example

```matlab
addpath('tools')
[folder,report] = film_warehouse();
```

The film uses the supplied plan and arm replies for busy-warehouse. It covers model seconds 0 through 1800 inclusive at one second per frame and 30 frames per second. Its first departure is the last frame. The full synthetic run continues to second 3600. Each call creates a new folder under out with warehouse_overview.mp4, warehouse_overview.png at second 1338, five decoded frames and a read-back report. The film uses no real orders.
