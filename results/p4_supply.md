# Supply order pilot

Ten tuning groups of five in both v38 modes, paired across all three policies. Priority is on. A mode is a repeat of the same five orders. No final evaluation was run.

Last placement is the time of the last Place event. Idle time counts arm-seconds with a pallet on the lane excluding scans, placements and exchanges. Empty travel counts moving robot-seconds without cargo, including returns. Computation uses local elapsed microseconds per decision. Every observation is in the companion JSON, in receipt order. These clocks are machine dependent.

## Totals and comparisons with fixed

| Method | Earlier | Same | Later | Last (s) | Idle (s) | Empty (s) | Decisions | Median (us) | Max (us) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 0 | 20 | 0 | 115454 | 41115 | 160018 | 0 | 0 | 0 |
| oneway | 14 | 0 | 6 | 113923 | 33764 | 160287 | 4712 | 3239.5 | 70322 |
| twoway | 16 | 0 | 4 | 113344 | 31711 | 158354 | 4712 | 3805.0 | 21086 |

## All paired runs

| Group | Mode | Method | Pallets | ERC | Last (s) | Idle (s) | Empty (s) | Changes | Decisions | Mean (us) | Max (us) | Pass |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | stock | fixed | 10 | 5.142305559 | 7513 | 1808 | 6904 | 0 | 0 | 0 | 0 | True |
| 1 | stock | oneway | 10 | 5.142305559 | 7365 | 1303 | 6792 | 82 | 189 | 4415.9 | 70322 | True |
| 1 | stock | twoway | 10 | 5.142305559 | 7397 | 1315 | 6722 | 46 | 189 | 4356.38 | 20943 | True |
| 1 | through | fixed | 10 | 5.142305559 | 2938 | 1804 | 6262 | 0 | 0 | 0 | 0 | True |
| 1 | through | oneway | 10 | 5.142305559 | 2997 | 1401 | 6397 | 91 | 189 | 3790.54 | 9385 | True |
| 1 | through | twoway | 10 | 5.142305559 | 2948 | 1684 | 6290 | 71 | 189 | 4080.31 | 7003 | True |
| 2 | stock | fixed | 13 | 7.382138661 | 8065 | 2131 | 8460 | 0 | 0 | 0 | 0 | True |
| 2 | stock | oneway | 13 | 7.382138661 | 7828 | 1532 | 8690 | 120 | 244 | 4122.56 | 55064 | True |
| 2 | stock | twoway | 13 | 7.382138661 | 7800 | 1458 | 8390 | 75 | 244 | 4403.2 | 21086 | True |
| 2 | through | fixed | 13 | 7.382138661 | 3638 | 2059 | 8075 | 0 | 0 | 0 | 0 | True |
| 2 | through | oneway | 13 | 7.382138661 | 3622 | 2098 | 7845 | 110 | 244 | 3786.39 | 9888 | True |
| 2 | through | twoway | 13 | 7.382138661 | 3582 | 1926 | 7834 | 78 | 244 | 4207.43 | 7978 | True |
| 3 | stock | fixed | 12 | 5.074660741 | 7784 | 1635 | 8243 | 0 | 0 | 0 | 0 | True |
| 3 | stock | oneway | 12 | 5.074660741 | 7768 | 1382 | 8274 | 108 | 243 | 3563.72 | 6091 | True |
| 3 | stock | twoway | 12 | 5.074660741 | 7648 | 1184 | 8204 | 61 | 243 | 4254.68 | 7231 | True |
| 3 | through | fixed | 12 | 5.074660741 | 3692 | 2191 | 7854 | 0 | 0 | 0 | 0 | True |
| 3 | through | oneway | 12 | 5.074660741 | 3632 | 1765 | 8030 | 131 | 243 | 3502.23 | 5703 | True |
| 3 | through | twoway | 12 | 5.074660741 | 3670 | 1612 | 8015 | 64 | 243 | 4152.46 | 6799 | True |
| 4 | stock | fixed | 12 | 5.253020422 | 8206 | 1927 | 9809 | 0 | 0 | 0 | 0 | True |
| 4 | stock | oneway | 12 | 5.253020422 | 8112 | 1509 | 9633 | 144 | 274 | 3577.34 | 6319 | True |
| 4 | stock | twoway | 12 | 5.253020422 | 8084 | 1366 | 9569 | 87 | 274 | 3854.62 | 6618 | True |
| 4 | through | fixed | 12 | 5.253020422 | 4453 | 2502 | 9095 | 0 | 0 | 0 | 0 | True |
| 4 | through | oneway | 12 | 5.253020422 | 4418 | 2119 | 9148 | 151 | 274 | 3419.55 | 6249 | True |
| 4 | through | twoway | 12 | 5.253020422 | 4401 | 1908 | 8934 | 63 | 274 | 4027.86 | 6332 | True |
| 5 | stock | fixed | 12 | 8.435730847 | 8195 | 2153 | 9688 | 0 | 0 | 0 | 0 | True |
| 5 | stock | oneway | 12 | 8.435730847 | 7936 | 1624 | 9144 | 120 | 268 | 3429.02 | 5578 | True |
| 5 | stock | twoway | 12 | 8.435730847 | 7972 | 1524 | 9193 | 77 | 268 | 4040.31 | 7359 | True |
| 5 | through | fixed | 12 | 8.435730847 | 4146 | 2622 | 8449 | 0 | 0 | 0 | 0 | True |
| 5 | through | oneway | 12 | 8.435730847 | 4153 | 2026 | 9027 | 133 | 268 | 3350.06 | 6225 | True |
| 5 | through | twoway | 12 | 8.435730847 | 4035 | 2004 | 8600 | 65 | 268 | 4034.57 | 6755 | True |
| 6 | stock | fixed | 12 | 5.388698185 | 8257 | 2106 | 9851 | 0 | 0 | 0 | 0 | True |
| 6 | stock | oneway | 12 | 5.388698185 | 8099 | 1666 | 10142 | 121 | 287 | 3821.39 | 10565 | True |
| 6 | stock | twoway | 12 | 5.388698185 | 8075 | 1660 | 10231 | 91 | 287 | 4603.34 | 9767 | True |
| 6 | through | fixed | 12 | 5.388698185 | 4319 | 2697 | 9171 | 0 | 0 | 0 | 0 | True |
| 6 | through | oneway | 12 | 5.388698185 | 4349 | 2371 | 9111 | 133 | 287 | 4018.68 | 8797 | True |
| 6 | through | twoway | 12 | 5.388698185 | 4287 | 2471 | 9089 | 91 | 287 | 4554.03 | 8992 | True |
| 7 | stock | fixed | 11 | 5.635569007 | 7537 | 1570 | 6883 | 0 | 0 | 0 | 0 | True |
| 7 | stock | oneway | 11 | 5.635569007 | 7374 | 1186 | 6831 | 104 | 193 | 2682.3 | 7137 | True |
| 7 | stock | twoway | 11 | 5.635569007 | 7331 | 1111 | 6704 | 49 | 193 | 3281.18 | 6153 | True |
| 7 | through | fixed | 11 | 5.635569007 | 2945 | 1801 | 6271 | 0 | 0 | 0 | 0 | True |
| 7 | through | oneway | 11 | 5.635569007 | 3005 | 1792 | 6308 | 86 | 193 | 2782.57 | 5188 | True |
| 7 | through | twoway | 11 | 5.635569007 | 2987 | 1310 | 6322 | 54 | 193 | 3199.39 | 5731 | True |
| 8 | stock | fixed | 12 | 8.802312323 | 7926 | 1880 | 7582 | 0 | 0 | 0 | 0 | True |
| 8 | stock | oneway | 12 | 8.802312323 | 7692 | 1332 | 7442 | 98 | 216 | 3118.96 | 7315 | True |
| 8 | stock | twoway | 12 | 8.802312323 | 7700 | 1318 | 7396 | 49 | 216 | 3756.09 | 7568 | True |
| 8 | through | fixed | 12 | 8.802312323 | 3495 | 2280 | 7009 | 0 | 0 | 0 | 0 | True |
| 8 | through | oneway | 12 | 8.802312323 | 3547 | 1939 | 7139 | 95 | 216 | 2564.91 | 4521 | True |
| 8 | through | twoway | 12 | 8.802312323 | 3528 | 1684 | 7010 | 52 | 216 | 2525.78 | 4873 | True |
| 9 | stock | fixed | 14 | 3.470852233 | 7872 | 1842 | 8504 | 0 | 0 | 0 | 0 | True |
| 9 | stock | oneway | 14 | 3.470852233 | 7749 | 1513 | 8628 | 106 | 228 | 2845.93 | 5850 | True |
| 9 | stock | twoway | 14 | 3.470852233 | 7652 | 1252 | 8256 | 49 | 228 | 3729.07 | 8381 | True |
| 9 | through | fixed | 14 | 3.470852233 | 3532 | 2386 | 7259 | 0 | 0 | 0 | 0 | True |
| 9 | through | oneway | 14 | 3.470852233 | 3599 | 2501 | 7192 | 105 | 228 | 2871.59 | 4603 | True |
| 9 | through | twoway | 14 | 3.470852233 | 3575 | 2239 | 7333 | 50 | 228 | 3379.8 | 5459 | True |
| 10 | stock | fixed | 10 | 10.527051955 | 7632 | 1545 | 7645 | 0 | 0 | 0 | 0 | True |
| 10 | stock | oneway | 10 | 10.527051955 | 7435 | 1167 | 7356 | 92 | 214 | 2671.58 | 5518 | True |
| 10 | stock | twoway | 10 | 10.527051955 | 7453 | 1146 | 7316 | 52 | 214 | 2659.86 | 4698 | True |
| 10 | through | fixed | 10 | 10.527051955 | 3309 | 2176 | 7004 | 0 | 0 | 0 | 0 | True |
| 10 | through | oneway | 10 | 10.527051955 | 3243 | 1538 | 7158 | 102 | 214 | 2646.64 | 5173 | True |
| 10 | through | twoway | 10 | 10.527051955 | 3219 | 1539 | 6946 | 48 | 214 | 3089.77 | 5883 | True |

## Synthetic enumeration

Ran all 13500 feasible static orders in 200 small warehouses. Signed gap is actual last placement minus the earliest static finish. A negative gap is possible because later revisions can change reservations. The static benchmark does not optimize over adaptive strategies. Two-way ordering has no guarantee of a best realized finish.

| Method | Mean gap (s) | Median (s) | Maximum (s) | Tied best | Earlier than static |
|---|---:|---:|---:|---:|---:|
| fixed | 8.585 | 6.0 | 36 | 50 | 0 |
| oneway | 7.845 | 4.0 | 41 | 44 | 0 |
| twoway | 2.35 | 0.0 | 18 | 117 | 8 |
