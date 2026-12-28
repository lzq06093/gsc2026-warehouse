# Exception gate | Second local assessment

Local verdict is **qualified**. This was not an official verification.

This reuses the same 80 previously seen gate orders. The [first assessment](p4_exceptions.md) failed B06. The new prefixes are 202720 and 202721. All scenarios use the automatic v37 fallback for eligible screens. Sent includes verified departures of screened boxes and excludes additional synthetic aisle items. End is the ordinary clock. The CSV also records the combined end time.

Methods share the input schedule. Finishing times are descriptive observations only. They do not establish a research result. Ranks identify positions in the gate group. Zero denotes a separate synthetic heavy order. A repeated attempt reuses the same observed orders.

The scanner reduction rule requires three scans, confirmed removal and an issue-pallet deposit. Edit-only shipment equality, excluding scanner reductions from the allowed deductions, fails in B16, B19, B20.

Both versions of all 20 gate-three histories retained their 80 hashes per configuration. See the companion JSON for individual digests, withdrawals, scripts, closures and outcomes.

| Trial | Last place (s) | End (s) | Boxes | Sent | Recalls | Label reductions | Staff calls | Moves | Failed checks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| a01_fixed | 8258 | 9000 | 255 | 255 | 0 | 0 | 0 | 0 | - |
| a01_oneway | 8104 | 9000 | 255 | 255 | 0 | 0 | 0 | 0 | - |
| a01_twoway | 8148 | 9000 | 255 | 255 | 0 | 0 | 0 | 0 | - |
| a02_fixed | 3856 | 5400 | 242 | 242 | 0 | 0 | 0 | 0 | - |
| a02_oneway | 3797 | 5400 | 242 | 242 | 0 | 0 | 0 | 0 | - |
| a02_twoway | 3780 | 5400 | 242 | 242 | 0 | 0 | 0 | 0 | - |
| a03_fixed | 7727 | 9000 | 240 | 240 | 0 | 0 | 0 | 0 | - |
| a03_oneway | 7692 | 9000 | 240 | 240 | 0 | 0 | 0 | 0 | - |
| a03_twoway | 7687 | 9000 | 240 | 240 | 0 | 0 | 0 | 0 | - |
| a04_fixed | 3333 | 5400 | 213 | 213 | 0 | 0 | 0 | 0 | - |
| a04_oneway | 3271 | 5400 | 213 | 213 | 0 | 0 | 0 | 0 | - |
| a04_twoway | 3275 | 5400 | 213 | 213 | 0 | 0 | 0 | 0 | - |
| a05_fixed | 8228 | 9000 | 284 | 284 | 0 | 0 | 0 | 0 | - |
| a05_oneway | 8096 | 9000 | 284 | 284 | 0 | 0 | 0 | 0 | - |
| a05_twoway | 7958 | 9000 | 284 | 284 | 0 | 0 | 0 | 0 | - |
| a06_fixed | 3872 | 5400 | 230 | 228 | 2 | 0 | 0 | 0 | - |
| a06_oneway | 3937 | 5400 | 230 | 228 | 2 | 0 | 0 | 0 | - |
| a06_twoway | 3897 | 5400 | 230 | 228 | 2 | 0 | 0 | 0 | - |
| a07_fixed | 8250 | 9000 | 273 | 271 | 2 | 0 | 0 | 0 | - |
| a07_oneway | 8223 | 9000 | 273 | 271 | 2 | 0 | 0 | 0 | - |
| a07_twoway | 8229 | 9000 | 273 | 271 | 2 | 0 | 0 | 0 | - |
| a08_fixed | 3416 | 5400 | 218 | 216 | 2 | 0 | 0 | 0 | - |
| a08_oneway | 3456 | 5400 | 218 | 216 | 2 | 0 | 0 | 0 | - |
| a08_twoway | 3435 | 5400 | 218 | 216 | 2 | 0 | 0 | 0 | - |
| a09_fixed | 8353 | 10800 | 262 | 260 | 2 | 0 | 0 | 0 | - |
| a09_oneway | 8175 | 9000 | 262 | 260 | 2 | 0 | 0 | 0 | - |
| a09_twoway | 8151 | 9000 | 262 | 260 | 2 | 0 | 0 | 0 | - |
| a10_fixed | 3866 | 5400 | 254 | 252 | 2 | 0 | 0 | 0 | - |
| a10_oneway | 3830 | 5400 | 254 | 252 | 2 | 0 | 0 | 0 | - |
| a10_twoway | 3993 | 5400 | 254 | 252 | 2 | 0 | 0 | 0 | - |
| b01 | 4182 | 5400 | 255 | 255 | 0 | 0 | 0 | 0 | - |
| b02 | 4377 | 5400 | 257 | 256 | 0 | 0 | 1 | 1 | - |
| b03 | 4819 | 7200 | 242 | 242 | 0 | 0 | 2 | 0 | - |
| b04 | 4241 | 5400 | 266 | 266 | 0 | 0 | 0 | 0 | - |
| b05 | 3834 | 5400 | 240 | 240 | 0 | 0 | 1 | 0 | - |
| b06 | 3592 | 5400 | 215 | 215 | 0 | 0 | 0 | 0 | - |
| b07 | 3380 | 5400 | 213 | 213 | 0 | 0 | 1 | 2 | - |
| b08 | 4813 | 7200 | 259 | 259 | 0 | 0 | 1 | 1 | - |
| b09 | 4298 | 5400 | 284 | 284 | 0 | 0 | 0 | 0 | - |
| b10 | 3763 | 5400 | 234 | 234 | 0 | 0 | 0 | 0 | - |
| b11 | 3737 | 5400 | 230 | 230 | 0 | 0 | 0 | 0 | - |
| b12 | 6118 | 7200 | 253 | 253 | 0 | 0 | 0 | 0 | - |
| b13 | 4372 | 5400 | 273 | 273 | 0 | 0 | 0 | 0 | - |
| b14 | 3676 | 5400 | 252 | 192 | 0 | 0 | 0 | 0 | - |
| b15 | 3357 | 5400 | 218 | 208 | 10 | 0 | 0 | 0 | - |
| b16 | 3410 | 5400 | 221 | 214 | 2 | 5 | 0 | 0 | - |
| b17 | 4293 | 5400 | 265 | 264 | 1 | 0 | 0 | 0 | - |
| b18 | 3673 | 5400 | 241 | 241 | 0 | 0 | 0 | 0 | - |
| b19 | 3894 | 5400 | 254 | 249 | 3 | 2 | 0 | 0 | - |
| b20 | 2906 | 3600 | 175 | 141 | 3 | 2 | 0 | 0 | - |

## Screened freight

| Trial | ID | Reason | Arrival | Load | Finish | Receipt |
|---|---|---|---:|---:|---:|---|
| b06 | O04-018 | size | 1480 | 3120 | 3600 | Depart |
| b06 | O04-017 | size | 1750 | 3060 | 3600 | Depart |

## Interpretation

A checks shared input, placement identity on unperturbed groups, automated fulfillment, and bounded repeatable negotiation. B checks completion, physical audits, pre-load requests, staff accounting, shipment reconciliation and exact independent agreement.

These 50 local trials and the regression controls do not prove general progress.
