# Simulated recall times in the UR20 cell

20 of 20 scenarios meet all model checks. This is a model check, not a new gate.

Speeds are settings and servo response is assumed. No measured cycle times are available. Pallet exchange, transport robots, vision and computation are excluded. These twenty scenarios do not represent general performance.

Time is in seconds. Each phase column counts time spent in that state. Ideal time sums the continuous profiles. Discrete motion rounds each profile up to a tick. Order is the rank within the 200 gate orders. Errors are in millimeters.

| Tier | Shortest | Median | Longest |
|---|---:|---:|---:|
| lower | 70.324 | 115.618 | 594.120 |
| middle | 51.474 | 75.346 | 585.656 |
| upper | 11.922 | 20.042 | 25.906 |

| Case | Tier | Order | Moves | Extra pallets | Time | Ideal | Settle | Grip | Release | Tool | Lateral | Speed ratio | Result |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | lower | 5 | 27 | 0 | 594.120 | 556.757066 | 19.516 | 6.750 | 10.800 | 0.889095 | 0.065342 | 0.505166 | pass |
| 2 | middle | 15 | 11 | 0 | 179.362 | 165.006618 | 7.098 | 2.750 | 4.400 | 0.767165 | 0.061645 | 0.505166 | pass |
| 3 | upper | 25 | 1 | 0 | 15.584 | 14.165535 | 0.756 | 0.250 | 0.400 | 0.566694 | 0.042423 | 0.505166 | pass |
| 4 | lower | 35 | 11 | 0 | 152.706 | 139.030164 | 6.422 | 2.750 | 4.400 | 0.641888 | 0.041967 | 0.505166 | pass |
| 5 | middle | 45 | 3 | 0 | 58.156 | 53.869025 | 2.304 | 0.750 | 1.200 | 0.681294 | 0.047713 | 0.505166 | pass |
| 6 | upper | 55 | 1 | 0 | 24.854 | 23.443695 | 0.748 | 0.250 | 0.400 | 0.632685 | 0.042171 | 0.505166 | pass |
| 7 | lower | 65 | 7 | 0 | 115.618 | 106.265672 | 4.728 | 1.750 | 2.800 | 0.681646 | 0.047353 | 0.505166 | pass |
| 8 | middle | 75 | 35 | 1 | 585.656 | 541.148281 | 21.410 | 8.750 | 14.000 | 0.863968 | 0.213640 | 0.505166 | pass |
| 9 | upper | 85 | 1 | 0 | 25.906 | 24.400974 | 0.842 | 0.250 | 0.400 | 0.480703 | 0.039686 | 0.505166 | pass |
| 10 | lower | 95 | 5 | 0 | 87.562 | 80.811189 | 3.442 | 1.250 | 2.000 | 0.698367 | 0.060821 | 0.505166 | pass |
| 11 | middle | 105 | 3 | 0 | 51.474 | 47.560464 | 1.930 | 0.750 | 1.200 | 0.897252 | 0.051048 | 0.505166 | pass |
| 12 | upper | 115 | 1 | 0 | 11.922 | 10.577781 | 0.682 | 0.250 | 0.400 | 0.533968 | 0.037934 | 0.505166 | pass |
| 13 | lower | 125 | 5 | 0 | 80.424 | 73.728592 | 3.396 | 1.250 | 2.000 | 0.708984 | 0.044850 | 0.505166 | pass |
| 14 | middle | 135 | 5 | 0 | 75.346 | 68.969828 | 3.076 | 1.250 | 2.000 | 0.769702 | 0.048692 | 0.505166 | pass |
| 15 | upper | 145 | 1 | 0 | 24.500 | 23.088018 | 0.750 | 0.250 | 0.400 | 0.631810 | 0.042508 | 0.505166 | pass |
| 16 | lower | 155 | 5 | 0 | 70.324 | 63.916673 | 3.100 | 1.250 | 2.000 | 0.653084 | 0.047293 | 0.505166 | pass |
| 17 | middle | 165 | 17 | 0 | 294.554 | 271.781459 | 11.538 | 4.250 | 6.800 | 0.839693 | 0.077070 | 0.505166 | pass |
| 18 | upper | 175 | 1 | 0 | 14.532 | 13.119884 | 0.750 | 0.250 | 0.400 | 0.597890 | 0.039107 | 0.505166 | pass |
| 19 | lower | 185 | 13 | 1 | 216.232 | 199.707185 | 7.942 | 3.250 | 5.200 | 0.707770 | 0.057135 | 0.505166 | pass |
| 20 | middle | 195 | 5 | 0 | 69.896 | 63.339387 | 3.254 | 1.250 | 2.000 | 0.666626 | 0.045058 | 0.505166 | pass |
