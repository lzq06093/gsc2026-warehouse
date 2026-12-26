# Gate 3 | Local development

**qualified** at v35 / c3b1eaf4a9f9d47c8.
Formal GitHub Actions evaluation is pending. These cases cannot rule out other stalls.
Order numbers are gate ranks. Box numbers are 1-based indices within each scenario.
Checks in order: completion, conservation, physical audit, recalls, ordinary service, agreement.

| Case | Mode | Ranks | Omitted | Boxes | End (s) | Events | Trips | Failed checks |
|---:|---|---|---|---:|---:|---:|---:|---|
| 1 | stock | 1 2 3 4 5 | - | 264 | 9000 | 2697 | 528 | - |
| 2 | through | 4 5 6 7 8 | - | 245 | 5400 | 2494 | 489 | - |
| 3 | through | 7 8 9 10 11 | - | 258 | 5400 | 2613 | 513 | - |
| 4 | through | 10 11 12 13 14 | - | 287 | 5400 | 2900 | 570 | - |
| 5 | stock | 13 14 15 16 17 | - | 290 | 10800 | 2958 | 580 | - |
| 6 | stock | 16 17 18 19 20 | - | 249 | 9000 | 2537 | 498 | - |
| 7 | through | 19 20 21 22 23 | - | 228 | 5400 | 2318 | 455 | - |
| 8 | stock | 22 23 24 25 26 | - | 236 | 9000 | 2417 | 472 | - |
| 9 | through | 25 26 27 28 29 | - | 318 | 7200 | 3240 | 636 | - |
| 10 | through | 28 29 30 31 32 | - | 315 | 7200 | 3178 | 626 | - |
| 11 | through | 31 32 33 34 35 | - | 270 | 5400 | 2722 | 536 | - |
| 12 | stock | 34 35 36 37 38 | - | 239 | 9000 | 2440 | 478 | - |
| 13 | stock | 37 38 39 40 41 | - | 247 | 9000 | 2526 | 494 | - |
| 14 | through | 40 41 42 43 44 | - | 275 | 5400 | 2797 | 549 | - |
| 15 | stock | 43 44 45 46 47 | - | 271 | 9000 | 2770 | 542 | - |
| 16 | through | 46 47 48 49 50 | - | 270 | 5400 | 2758 | 539 | - |
| 17 | through | 49 50 51 52 53 | - | 225 | 5400 | 2296 | 449 | - |
| 18 | stock | 52 53 54 55 56 | - | 179 | 7200 | 1832 | 356 | - |
| 19 | through | 55 56 57 58 59 | - | 226 | 5400 | 2301 | 448 | - |
| 20 | stock | 58 59 60 1 2 | - | 266 | 10800 | 2733 | 532 | - |

## Case 1

- Rejected at intake: -.
- Gate rank / state / seconds late: 1/Shipped/0 2/Shipped/0 3/Shipped/0 4/Shipped/0 5/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 26.400 26.400
  - rack: 30.800 30.800 30.800 30.800 30.800 30.800 30.800 30.800
  - station: 19.000 22.444 21.889
  - robot: 38.644 39.111 13.856 17.256 14.544 37.067 36.644
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.

## Case 2

- Rejected at intake: -.
- Gate rank / state / seconds late: 4/Shipped/0 5/Shipped/0 6/Shipped/0 7/Shipped/0 8/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 41.667 40.000
  - rack: 49.778 49.778 49.000 48.222 45.111 44.333 46.667 45.111
  - station: 44.630 35.556 17.778
  - robot: 52.037 53.241 42.630 44.481 45.815 51.556 56.389
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.

## Case 3

- Rejected at intake: -.
- Gate rank / state / seconds late: 7/Shipped/0 8/Shipped/0 9/Shipped/0 10/Shipped/0 11/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 43.667 42.333
  - rack: 49.000 50.556 52.889 49.778 48.222 46.667 49.778 46.667
  - station: 36.667 40.185 25.556
  - robot: 58.333 56.778 48.389 46.500 45.722 55.778 55.815
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 209 at 1215 s, expected to expected, Completed, elapsed 1827 s.

## Case 4

- Rejected at intake: -.
- Gate rank / state / seconds late: 10/Shipped/0 11/Shipped/0 12/Shipped/0 13/Shipped/0 14/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 49.000 46.667
  - rack: 57.556 56.778 56.778 54.444 54.444 51.333 54.444 52.111
  - station: 45.185 35.926 32.037
  - robot: 66.074 63.556 51.444 50.870 51.852 62.167 65.741
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 190 at 2443 s, inbound to inbound, Completed, elapsed 260 s.

## Case 5

- Rejected at intake: -.
- Gate rank / state / seconds late: 13/Shipped/0 14/Shipped/0 15/Shipped/0 16/Shipped/0 17/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 24.167 24.167
  - rack: 28.778 28.000 28.778 28.000 28.000 28.000 28.000 28.000
  - station: 21.481 16.759 19.167
  - robot: 35.583 35.648 16.472 13.352 16.167 32.287 35.833
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 82 at 5754 s, rack to rack, Completed, elapsed 114 s.

## Case 6

- Rejected at intake: -.
- Gate rank / state / seconds late: 16/Shipped/0 17/Shipped/0 18/Shipped/0 19/Shipped/0 20/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 25.000 24.800
  - rack: 29.867 28.933 28.933 28.933 28.933 28.933 28.933 28.933
  - station: 19.444 21.556 17.778
  - robot: 36.378 34.267 18.911 13.700 14.167 33.067 36.522
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 196 at 7335 s, robot to robot, Completed, elapsed 12 s.

## Case 7

- Rejected at intake: -.
- Gate rank / state / seconds late: 19/Shipped/0 20/Shipped/0 21/Shipped/0 22/Shipped/0 23/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 38.333 37.667
  - rack: 45.889 43.556 44.333 43.556 43.556 43.556 43.556 42.778
  - station: 36.667 32.778 21.111
  - robot: 49.833 50.056 42.130 43.037 45.593 50.519 50.963
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 40 at 629 s, feed to feed, Completed, elapsed 20 s.

## Case 8

- Rejected at intake: -.
- Gate rank / state / seconds late: 22/Shipped/0 23/Shipped/0 24/Shipped/0 25/Shipped/0 26/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 23.600 23.600
  - rack: 28.000 28.000 28.000 28.000 27.067 27.067 27.067 27.067
  - station: 18.889 19.978 18.111
  - robot: 35.256 32.167 18.011 14.956 12.144 30.978 33.811
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 1 station calls and 514 poses.
- Box 211 at 7685 s, deck to deck, Completed, elapsed 88 s.

## Case 9

- Rejected at intake: -.
- Gate rank / state / seconds late: 25/Shipped/0 26/Shipped/0 27/Shipped/0 28/Shipped/0 29/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 40.000 39.500
  - rack: 47.833 45.500 47.833 46.667 44.917 44.333 46.667 46.667
  - station: 41.250 34.583 20.833
  - robot: 52.611 55.083 42.764 41.403 41.819 49.125 52.889
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 1 station calls and 3352 poses.
- Box 140 at 3104 s, sealed to sealed, Completed, elapsed 114 s.

## Case 10

- Rejected at intake: -.
- Gate rank / state / seconds late: 28/Shipped/0 29/Shipped/0 30/Shipped/0 31/Shipped/0 32/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 39.750 39.000
  - rack: 45.500 46.083 45.500 46.667 44.333 44.333 44.917 44.333
  - station: 35.556 35.833 20.278
  - robot: 54.375 55.292 41.486 41.681 42.847 51.389 52.472
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 92 at 525 s, expected to expected, Completed, elapsed 652 s.
- Box 235 at 1235 s, expected to expected, Completed, elapsed 1967 s.
- Box 272 at 1350 s, expected to expected, Completed, elapsed 2168 s.

## Case 11

- Rejected at intake: -.
- Gate rank / state / seconds late: 31/Shipped/0 32/Shipped/0 33/Shipped/0 34/Shipped/0 35/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 46.333 43.667
  - rack: 52.889 50.556 52.111 49.778 50.556 49.000 52.111 52.111
  - station: 39.074 32.778 33.704
  - robot: 62.759 60.704 53.870 49.852 47.722 56.278 56.574
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 153 at 1216 s, inbound to inbound, Completed, elapsed 88 s.
- Box 184 at 2472 s, inbound to inbound, Completed, elapsed 250 s.
- Box 243 at 2973 s, inbound to inbound, Completed, elapsed 370 s.

## Case 12

- Rejected at intake: -.
- Gate rank / state / seconds late: 34/Shipped/0 35/Shipped/0 36/Shipped/0 37/Shipped/0 38/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 24.000 23.800
  - rack: 28.000 28.000 28.000 28.000 28.000 27.067 28.000 28.000
  - station: 16.667 18.889 21.111
  - robot: 34.133 37.000 13.144 13.389 16.989 31.711 33.544
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 208 at 6589 s, rack to rack, Completed, elapsed 83 s.
- Box 207 at 6596 s, rack to rack, Completed, elapsed 86 s.
- Box 119 at 6753 s, rack to robot, Completed, elapsed 34 s.

## Case 13

- Rejected at intake: -.
- Gate rank / state / seconds late: 37/Shipped/0 38/Shipped/0 39/Shipped/0 40/Shipped/0 41/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 24.800 24.600
  - rack: 28.933 28.933 28.933 28.933 28.933 28.933 28.933 28.000
  - station: 24.000 17.000 18.111
  - robot: 34.589 33.456 17.633 15.667 17.467 33.356 35.956
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 216 at 7936 s, robot to robot, Completed, elapsed 37 s.
- Box 223 at 8008 s, robot to robot, Completed, elapsed 30 s.
- Box 234 at 8009 s, robot to robot, Completed, elapsed 19 s.

## Case 14

- Rejected at intake: -.
- Gate rank / state / seconds late: 40/Shipped/0 41/Shipped/0 42/Shipped/0 43/Shipped/0 44/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 46.000 45.667
  - rack: 52.889 52.889 52.889 54.444 52.889 52.889 54.444 51.333
  - station: 41.481 43.333 24.259
  - robot: 61.963 54.944 53.296 51.444 51.944 58.556 61.481
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 6 at 642 s, feed to feed, Completed, elapsed 24 s.
- Box 157 at 1965 s, feed to feed, Completed, elapsed 20 s.
- Box 64 at 2174 s, feed to feed, Completed, elapsed 26 s.

## Case 15

- Rejected at intake: -.
- Gate rank / state / seconds late: 43/Shipped/0 44/Shipped/0 45/Shipped/0 46/Shipped/0 47/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 27.200 27.000
  - rack: 31.733 31.733 31.733 31.733 31.733 31.733 30.800 31.733
  - station: 21.867 22.600 27.156
  - robot: 41.144 41.033 15.989 9.444 18.133 37.378 39.678
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 3 station calls and 25312 poses.
- Box 102 at 6004 s, deck to deck, Completed, elapsed 708 s.
- Box 165 at 7109 s, deck to deck, Completed, elapsed 68 s.
- Box 208 at 7316 s, deck to deck, Completed, elapsed 122 s.

## Case 16

- Rejected at intake: -.
- Gate rank / state / seconds late: 46/Shipped/0 47/Shipped/0 48/Shipped/0 49/Shipped/0 50/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 45.333 44.667
  - rack: 55.222 52.111 52.889 52.889 51.333 49.778 51.333 50.556
  - station: 47.000 36.815 32.852
  - robot: 60.148 58.056 50.093 48.259 50.778 56.519 57.741
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 3 station calls and 10192 poses.
- Box 42 at 2117 s, sealed to sealed, Completed, elapsed 96 s.
- Box 135 at 3030 s, sealed to sealed, Completed, elapsed 168 s.
- Box 184 at 3950 s, sealed to sealed, Completed, elapsed 78 s.

## Case 17

- Rejected at intake: -.
- Gate rank / state / seconds late: 49/Shipped/0 50/Shipped/0 51/Shipped/0 52/Shipped/0 53/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 39.333 35.667
  - rack: 45.111 42.000 45.111 44.333 42.778 40.444 43.556 43.556
  - station: 34.444 33.333 21.481
  - robot: 53.815 52.093 40.167 40.056 40.963 50.611 54.167
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 109 at 1485 s, rack to rack, Completed, elapsed 102 s.
- Box 140 at 2389 s, robot to robot, Completed, elapsed 22 s.
- Box 176 at 3051 s, feed to feed, Completed, elapsed 31 s.

## Case 18

- Rejected at intake: 163 (armLoad).
- Gate rank / state / seconds late: 52/Shipped/0 53/Shipped/0 54/Shipped/0 55/Shipped/0 56/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 22.250 22.250
  - rack: 26.833 25.667 26.833 25.667 25.667 25.667 25.667 25.667
  - station: 20.694 15.972 16.806
  - robot: 35.069 31.208 17.333 11.431 13.236 28.014 33.361
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 0 station calls and 0 poses.
- Box 66 at 3955 s, rack to rack, Completed, elapsed 96 s.
- Box 175 at 5473 s, robot to robot, Completed, elapsed 12 s.
- Box 153 at 5559 s, feed to feed, Completed, elapsed 20 s.

## Case 19

- Rejected at intake: 52 (armLoad).
- Gate rank / state / seconds late: 55/Shipped/0 56/Shipped/0 57/Shipped/0 58/Shipped/0 59/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 37.000 38.000
  - rack: 45.111 42.000 45.111 43.556 43.556 39.667 40.444 42.778
  - station: 41.815 25.630 33.852
  - robot: 50.667 46.852 43.889 41.963 42.519 47.667 50.870
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 2 station calls and 18400 poses.
- Box 101 at 2084 s, deck to deck, Completed, elapsed 61 s.
- Box 65 at 2344 s, sealed to sealed, Completed, elapsed 312 s.

## Case 20

- Rejected at intake: -.
- Gate rank / state / seconds late: 58/Shipped/0 59/Shipped/0 60/Shipped/0 1/Shipped/0 2/Shipped/0.
- Additional pallets: 0. Splits: 0.
- Busy percentages in equipment order over the whole run
  - door: 22.167 22.167
  - rack: 26.444 25.667 26.444 25.667 25.667 25.667 25.667 25.667
  - station: 16.963 18.963 18.259
  - robot: 33.389 30.833 18.046 12.880 12.194 28.509 31.833
- Lost 0, duplicates 0, collisions 0, unstable 0, mismatches 0. Replayed 2 station calls and 1302 poses.
- Box 251 at 8147 s, deck to deck, Completed, elapsed 88 s.
- Box 257 at 8557 s, sealed to sealed, Completed, elapsed 78 s.
