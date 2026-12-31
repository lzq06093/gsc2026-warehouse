# Pilot evidence and its limits

This page keeps exploratory observations outside the four gate decisions. The checks reconstruct the following statements from the archived CSVs. None of the figures describes an unseen evaluation sample.

## Pallets and recovery

The [pallet comparisons](experiments_cell.md) use the tuning set. Each stage has 50 tuning checkpoints. The same planned risks are available to the methods and evaluator. A simulated handoff is not a measured staff completion time.

Pilot E2 had 44 lower, 6 higher and 0 tied costs on 50 orders. The mean M1R minus B1 difference was -0.135 moves. M1RB minus B1B2 averaged -0.456982 moves with 44 lower, 6 tied and 0 higher. Both primary intervals use 97.5%. The descriptive M1RB minus B1 mean was -0.456982 moves, lower in 44 orders. At the tight limit, the exploratory M1RB minus B1B2 difference was +0.128430 moves per order. The descriptive M1RB2 minus B1B2 difference was -0.336869.

Pilot E3 used 10 warehouse means. Two-way minus fixed averaged -9.03 s with six slots and -123.77 s with three. Two-way minus one-way averaged +6.10 s and -58.20 s.

Pilot E4 had 49 lower-tier requests. Local minus rebuildFree averaged -325.90 s for 32 completed pairs, with 0 local and 17 free handoffs (refill/place=17). Local minus the full rebuild bound averaged -29.306122 moves for all 49 requests. Both primary intervals use 97.5%. Local minus rebuildAmple averaged -353.50 s for 24 completed pairs, with 0 local and 25 ample handoffs (refill/approach=4 + refill/place=2 + unload/pick=19). Local minus rebuild averaged -389.20 s for 22 completed pairs, with 0 local and 27 rebuild handoffs (refill/place=2 + unload/buffer=6 + unload/pick=19).

Across all 297 available requests, the charged local move count was below the full rebuild bound in 296 cases, equal in 1 and above in 0. The exploratory mean difference was -37.952862 moves per request. RebuildFree had 132 handoffs (refill/place=132). Manual completion time is unknown.

Across those requests local made 4,212 moves against a combined lower bound of 15,484. The difference was 11,272 moves. The [extended pilot record](experiments_cell.md#v64-tuning-results--pilot) gives all six classes. The only movement tie was the triple request on tuning order 38, with 57 moves for each side. B0 does not test arm access while packing. The remaining refill failures therefore also reflect the target layout.

The third amendment followed the ample-storage pilot. The [analysis plan](analysis_plan.md) separates the paired time differences from the move bound. Local handoffs incur a full rebuild charge in addition to sunk moves. The move comparison retains every available request. It cannot establish a saving in seconds. BCa is primary under the [2027-01-01 JST decision](analysis_plan.md#primary-interval). Percentile and studentized intervals remain visible, including disagreements. No final cohort was extracted or scored. The [historical readback notes](review_v63.md) distinguish the older whole-file eligibility checks from the v63 gate-only replay. Keep adverse and incomplete observations visible. Do not infer the benefit of a policy across all removals from the completed subset.

## Flow, timing and failure discovery

The [flow experiments](experiments_flow.md) compare the same underlying warehouse groups. A negative time difference in one comparison does not imply an earlier truck. Timing changes and extreme delays can reverse a direction.

[Warehouse timing](warehouse_model.md) uses paired clocks. The four synthetic cases and three archived S9 examples retain the scheduled order. The sampling model is a timing comparison with simplified collision geometry.

The [offline discovery design](weak_spots.md) assigns equal initial budgets. Each source has sixty attempts including rejected inputs. Keep duplicates and rejected attempts when describing effort. [Proposal origins](genai/weak_spots.md) distinguish prewritten hypotheses from runtime control.

## E2 after including B2

The fourth amendment follows the 200 Gate 1 orders and the original 50 tuning orders. Both new selections draw from the frozen plans. M1RB2 includes both nine-plan menus. Its differences from those menus describe how many moves the additional choices can save. B1B2M1 uses M1, the earlier project method, to give an equal-size exploratory control. The primary family still contains two contrasts. The [cell guide](experiments_cell.md#e2-all-simple-rules) specifies the candidate sets, timing rotations and private readback. No final order was examined.

At 3 percent recall the descriptive M1RB2 minus M1RB difference was zero at the loose cap and -0.465299 moves per order at the tight cap, lower in 11 of 50 orders. The [v65 order comparisons](experiments_cell.md#e2-readback-at-3-percent) give intervals and the separate historical check. The five-, nine- and thirteen-candidate groups took mean times of 0.242689, 0.427561, 0.626250 seconds respectively across the 200 order-rate pairs.
