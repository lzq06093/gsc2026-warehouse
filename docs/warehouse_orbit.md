# Eight storage islands in motion

The silent 36-second source uses the existing [synthetic island case](../tests/fixtures/island_film.json). It is a cutaway illustration for video use. It contains no customer order data. The isolated camera shows all eight islands, five shelf levels, the seven ordinary vehicles, two intake arms and three outbound arms. The warehouse history is unchanged. See the [check record](review_v58.md) and [projection conventions](warehouse_view.md).

## Play or recreate

The local file is `out/video_v58/warehouse_orbit.mp4`. The decoder sheet is `out/video_v58/decoded.png`. The code archive includes the source, synthetic examples and checks. It omits the movie and private render outputs.

Run in a fresh local working copy in MATLAB R2025a. The movie mode requires a fresh destination and never replaces an existing take.

```matlab
addpath('src','tools','tests')
film_orbit('trace')
film_orbit('preview')
film_orbit('movie')
```

Trace mode only calculates poses. Preview produces 18 selected source frames. A full run creates an invisible figure, draws all frames with MATLAB geometry, encodes with VideoWriter and decodes the MP4 twice with VideoReader. The first pass checks the entire stream. The second checks the scene region on every frame, compares 18 points against their rendered originals and writes the contact sheet. A separate standard-library reader verifies the existing sample table and motion records.

## Timeline

Frame numbers start at zero. Frame k displays warehouse time 390 + k/5 seconds. The half-open range covers 216 model seconds at six times speed. The last frame is 1079 at 605.8 model seconds. The output is 1920 by 1080 at 30 frames per second. The main number at the top right is the model clock in minutes and seconds. The lower band reads the recorded inventory and resource state.

- During the first five video seconds the view is fixed. It starts at -65 degrees. All four arrival groups are already in progress.
- From seconds five to 33 the view turns once. Angular speed rises linearly over two seconds, holds for 24 seconds and falls over two seconds. The integrated speed equals 26 seconds at peak speed. The peak is 360/26 degrees per second. Half a turn takes 14 seconds from the start of rotation. The view returns to the original direction at frame 990.
- The last three seconds settle on the same orientation. Elevation follows 24 + 11 times the squared sine of the azimuth in degrees. A constant aspect ratio and a smoothly varying orthographic window keep the entire animated floor within the frame.
- At 440 s vehicle R3 is unavailable while carrying a carton. It returns to service at 530 s. This is the half-open range from frame 250 to 700, exactly 450 frames. A pending withdrawal from 580 s is visible near the end. Its later extraction falls outside this excerpt.

## Geometry and ownership

The [island map](../src/+rap/islandMap.m) controls all physical addresses. The 22 by 14 vehicle floor remains intact. Decorative crossbars, shelf pads, robot casings, the apron and the transfer strip are only display geometry. Two indexed meshes use world-space face normals. One carries the fixed structure. The other carries the vehicles, articulated links, tools and cartons. Vehicle centres move along a single approved cell segment over a second. Loads, faults and displayed counts change on recorded completion boundaries.

A 280 by 190 by 180 mm carton keeps one identity and one displayed centre. The last two seconds of a pickup or drop interpolate a short raised transfer. A receiving arm has a clear belt berth before lowering its load. Berths remain fixed during residence. Reading a job does not alter the FIFO. The ledger counter can still list an item in its earlier location while the drawn hand holds it. There is no extra item.

Rack service follows the existing [side-pick chain](rack_arm.md). Each occupied interval includes a change from the preceding rest position as needed, approach, grip, loaded retreat, delivery, release and empty return. The local path is played across the recorded rack interval. Right-facing and left-facing islands are related by a rigid half-turn, with a matching column and belt permutation. All eight arms use the UR20 model in this specific synthetic run. The illustration makes no claim about the large-arm option.

The intake and outbound poses are illustrative. Use vertical postures above a raised tray and a 250 mm tool. The scene shows a selected feed moving to a central presentation point. It also shows a short arc above the mounting column and a short return to rest. See the [feed reach study](outbound_station_study.md) and [inbound limits](inbound_station_study.md). These decorative mechanisms are outside the approved traffic map and add no routing option or service time. They do not establish mechanical fit, throughput, link clearance, grasp reliability or machine safety.

## Three hand checks

1. The first frame has 21 cartons on the shelf ledger, four loaded vehicles and three occupied feed slots. The seven rack arms in service work on carton ordinals 22, 8, 24, 19, 40, 18 and 37. Island 6 is idle. The two not yet arrived plus all live cartons total 64.
2. At frame 250, the third vehicle is in cell (18,9). Its centre is (17500,8500) mm. Both its load and stop flags are one. At frame 700 the centre and load remain, while the stop flag clears.
3. At frame 570 the orbit has traversed 180 degrees, so the camera azimuth is 115 degrees. At frame 540 it is one second earlier, at 115 - 360/26 degrees.

The carton overlap test uses the two in-plane axes of each rectangle and the independent height interval, with a 0.01 mm tolerance. A pure horizontal separation of 280 mm between parallel parcels gives contact. At 45 degrees the limiting horizontal distance is 140 + (235 / sqrt(2)), approximately 306.17 mm. Checks apply at the sampled frames. The replay does not cover all times between frames or all pairs of mechanical surfaces.
