# Express cart pilot

Ten local groups of five tuning orders. Heavy hardware is the same in all runs. The urgent order starts arriving last at 900 s. Earlier arrivals are compressed to fit before it. The baseline uses neither priority nor E1. Compare priority alone with priority plus E1.

Failed runs out of 30 = 0. All clocks are in model seconds. Extra busy time counts scanning on both intake arms. Last intake includes any queueing changes.

| Group | Gap | Urgent shipment, base / priority / cart | E1 trips | Extra busy | Last intake, base / priority / cart | Other orders later vs priority | Gross delay vs priority |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 5 | 5400 / 5400 / 3600 | 3 | 380 | 2339 / 2339 / 2399 | 2 | 3600 |
| 2 | 4 | 5400 / 5400 / 3600 | 2 | 488 | 2987 / 2987 / 3162 | 1 | 1800 |
| 3 | 4 | 5400 / 5400 / 3600 | 4 | 486 | 2878 / 2878 / 3085 | 1 | 1800 |
| 4 | 3 | 5400 / 5400 / 3600 | 2 | 548 | 3368 / 3368 / 3458 | 1 | 1800 |
| 5 | 4 | 5400 / 5400 / 3600 | 3 | 536 | 3336 / 3336 / 3392 | 1 | 1800 |
| 6 | 4 | 7200 / 7200 / 3600 | 3 | 574 | 3399 / 3399 / 4005 | 3 | 5400 |
| 7 | 5 | 3600 / 3600 / 3600 | 2 | 386 | 2301 / 2301 / 2483 | 1 | 1800 |
| 8 | 5 | 5400 / 5400 / 3600 | 3 | 432 | 2567 / 2567 / 2755 | 1 | 1800 |
| 9 | 5 | 5400 / 5400 / 3600 | 2 | 456 | 2800 / 2800 / 3006 | 2 | 3600 |
| 10 | 4 | 5400 / 5400 / 3600 | 2 | 428 | 2623 / 2623 / 2539 | 2 | 3600 |

## Both gains and delays

| Contrast | Urgent earlier | Same | Later | Urgent net saved | Other earlier | Other gains | Other later | Other delays |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Priority vs base | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| Cart vs priority | 9 | 1 | 0 | 18000 | 0 | 0 | 15 | 27000 |
| Cart vs base | 9 | 1 | 0 | 18000 | 0 | 0 | 15 | 27000 |

## Per order

Positive delay means a later truck. Negative means an earlier one.

| Group | Rank | Class | Shipment, base / priority / cart | Delay, priority vs base | Delay, cart vs priority | Delay, cart vs base |
|---:|---:|---|---:|---:|---:|---:|
| 1 | 1 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 1 | 2 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 1 | 3 | urgent | 5400 / 5400 / 3600 | 0 | -1800 | -1800 |
| 1 | 4 | timed | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 1 | 5 | official | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 2 | 6 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 2 | 7 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 2 | 8 | urgent | 5400 / 5400 / 3600 | 0 | -1800 | -1800 |
| 2 | 9 | timed | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 2 | 10 | official | 5400 / 5400 / 5400 | 0 | 0 | 0 |
| 3 | 11 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 3 | 12 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 3 | 13 | urgent | 5400 / 5400 / 3600 | 0 | -1800 | -1800 |
| 3 | 14 | timed | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 3 | 15 | official | 5400 / 5400 / 5400 | 0 | 0 | 0 |
| 4 | 16 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 4 | 17 | normal | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 4 | 18 | urgent | 5400 / 5400 / 3600 | 0 | -1800 | -1800 |
| 4 | 19 | timed | 5400 / 5400 / 5400 | 0 | 0 | 0 |
| 4 | 20 | official | 5400 / 5400 / 5400 | 0 | 0 | 0 |
| 5 | 21 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 5 | 22 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 5 | 23 | urgent | 5400 / 5400 / 3600 | 0 | -1800 | -1800 |
| 5 | 24 | timed | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 5 | 25 | official | 5400 / 5400 / 5400 | 0 | 0 | 0 |
| 6 | 26 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 6 | 27 | normal | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 6 | 28 | urgent | 7200 / 7200 / 3600 | 0 | -3600 | -3600 |
| 6 | 29 | timed | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 6 | 30 | official | 5400 / 5400 / 7200 | 0 | 1800 | 1800 |
| 7 | 31 | normal | 1800 / 1800 / 1800 | 0 | 0 | 0 |
| 7 | 32 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 7 | 33 | urgent | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 7 | 34 | timed | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 7 | 35 | official | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 8 | 36 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 8 | 37 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 8 | 38 | urgent | 5400 / 5400 / 3600 | 0 | -1800 | -1800 |
| 8 | 39 | timed | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 8 | 40 | official | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 9 | 41 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 9 | 42 | normal | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 9 | 43 | urgent | 5400 / 5400 / 3600 | 0 | -1800 | -1800 |
| 9 | 44 | timed | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 9 | 45 | official | 5400 / 5400 / 5400 | 0 | 0 | 0 |
| 10 | 46 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 10 | 47 | normal | 3600 / 3600 / 3600 | 0 | 0 | 0 |
| 10 | 48 | urgent | 5400 / 5400 / 3600 | 0 | -1800 | -1800 |
| 10 | 49 | timed | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
| 10 | 50 | official | 3600 / 3600 / 5400 | 0 | 1800 | 1800 |
