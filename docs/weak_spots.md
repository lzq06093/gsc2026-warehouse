# E6 | Can generated scenarios uncover faults?

The controller must handle a package, a withdrawal and an interruption together. One candidate targets an urgent lift cancelled in progress. Another targets a second request on a pallet already held for staff. The experiment compares these offline proposals with two reproducible sources at exactly sixty attempts each. It measures discoveries on the initial program. Verification on the same inputs is reported separately.

## Interchange and exposure

Read [the schema](genai/scenario_schema.json) and call `s = rap.readScenario(file)` for a single UTF-8 JSON object. The frozen files each use one compact object per line inside a 60-element array. The optional second argument selects the one-based row. Only the schema's fields are allowed. Use canonical integers, flat lists of box counts and six dimension bounds, and nested rows for per-box references, closures and stops. An empty list is `[]`. Time is in model seconds. Cross-field checks follow the structural checks.

| Field | Meaning |
|---|---|
| seed, boxes, sizeMm, gapS | Sample each integer dimension including its endpoints. Permute the arrival slots from one to the carton count with seed+1, then multiply by the gap. |
| mode, fleet, supply | Notice at zero for through flow or five load intervals for stock. Use one through seven robots and the selected fixed, one-way or two-way supply policy. |
| recalls, unreadable, heavy | One-based order and carton positions. Requests also give time. A heavy box is 20 kg. An ordinary box is 3 kg. |
| urgent, changes | Index urgent orders. A change supplies an order, time, kind and integer value. Cancellation uses 0. Drop uses a local carton position. Class uses urgent, timed, official or normal indexed 1 to 4. A new due time is in seconds. |
| stops, failures, closures | Stops index robots. A fault identifies a robot or station, start and duration, with -1 permanent. Closures index the six v44 sites, then give start and duration. |
| chargePct | Initial fraction of the 13-hour capacity in integer percent for every robot. |
| oversize | Each independent side item uses the approved maximum envelope, due second 2500, an arrival and a request time (-1 if absent). |
| source, why | Provenance and an English hypothesis. Neither is a controller input. |

Reject missing targets, repeated requests for the same carton, notice violations, invalid edits, a stop conflicting with a fault on the same vehicle, overlapping incidents on a unit, and loss of all agents of a required type. A vehicle interrupted for over 600 s counts as lost. Reject permanent loss of a heavy station when a heavy carton is present. A closure uses the prespecified road sites even if no route uses that site. Retain the rejected entry, diagnostic and ordinal. Never redraw.

[Random](genai/random_scenarios.json) uses seeded uniform field draws from the finite bounds, conditional on the necessary references. Intervals are uniform over ordered pairs with the lower bound no greater than the upper bound. Distinct targets use draws without replacement. The seed for attempt i is 2027490000+i. Field-wise uniformity does not imply uniformity over all complete warehouses. [Fixed rules](genai/rule_scenarios.json) use all 55 unordered pairs of the eleven named settings, followed by the first five again with new seeds. Timed settings share the first minute. Static settings start at zero. Rule seeds are 202749600+i. [Codex](genai/weak_spots.md) uses the sixty committed proposals and rationale. The optional fourth panel was absent. Each source occupies one slot per round in random, rule, Codex order. All sources use the same executable and host.

## One attempt, two histories

In S18 the reference keeps the physical orders, due dates, notice, robot count, oversize items, normal capacities, heavy masses and supply policy. It clears recalls, unreadable labels, stops, faults, closures, changes, expedited service and side recalls, and starts all robots full. Both runs have the same equipment. The challenge activates only the proposed settings. Completion is the later of ordinary and side-aisle end time, including truck wait. The ratio can jump at an opening boundary. Compare only a positive reference duration. Use the v44 active quiet clock to exclude charging, explicit repair and manual recovery intervals. This differs from wall time.

| Priority | Observation |
|---:|---|
| 4 | Inventory loss or duplication, collision, a requested or withdrawn carton leaving, a failed audit or an execution exception. Record the failed check and station type. |
| 3 | Pending work with no events, exhausted model horizon, 3600 active seconds without progress or 3600 consecutive empty-service movement seconds under v44. A horizon exception is this same stall. |
| 2 | More distinct cartons in staff custody than documented mandatory transfers. Recognize alarm and rescue together, a matching extraction failure or a collected carrier load held on a label problem. Screened arrivals and automated problem pallets are separate. |
| 1 | Active quiet duration at least 1800 s or elapsed model duration at least twice the matched reference. Also count the threefold duration threshold separately. |
| 0 | None of the specified alerts. |

Assign the highest level. At levels 2 through 4 a tied severity selects the challenge before the reference. Use the documented check order in weakMetrics, with quiet before the duration ratio at level 1. Combine the check, facility type and episode families into the signature. Count static settings and timed incidents introduced up to detection, including retained effects. The quiet alert uses its threshold instant. A runtime exception with no clock uses the full bounded script. Flag a reference-side problem explicitly. This grouping is operational. One underlying defect may affect several combinations, and a combination may hide multiple defects. Retain every observation.

The event verifier uses only recorded operations and their outcomes. It checks the arrival and return ledger, departures, loaded pallet membership, change records, request times and station receipts. Separately, the Python implementation reconstructs the full independent warehouse, including robot tracks, supplier decisions, staff transfers, side loads and arm calls. MATLAB ordinal, source and slot must match the hashed panel. The launcher distinguishes an observed failure from a failed checkpoint. A completed experiment may contain serious faults.

## Hand controls

1. In the [three-carton fixture](../tests/fixtures/weak_spots.json), seed 202749752 gives first fractions 0.68812754, 0.31401901 and 0.24984945. Floor their products with inclusive spans 111, 56 and 71 to obtain 76, 17 and 17. Add the minima 235, 175 and 120 for 311 by 192 by 137 mm. The permutation 2,1,3 at gap 6 gives arrival seconds 12,6,18. Only the third carton weighs 20 kg. Two half-full robots start at 23400 units each.
2. With one vehicle a 600 s outage ending at its alarm retains the vehicle. A 601 s interruption loses it and makes the proposal invalid. For a 100 s reference, a 199 s challenge with 1799 quiet seconds stays below both thresholds. A 200 s challenge or a quiet interval of exactly 1800 s triggers level 1. A 300 s challenge also triggers the sensitivity. An inventory failure outranks all these observations.
3. In the same fixture retain only the condition that a heavy carton exists. Delete the request, the side item, the first order and the first carton of the remaining order. All are first candidates. The survivor keeps rank 2, due 7200, dimensions 268 by 200 by 160 mm and arrival 18. For a predicate requiring a request and two cartons, deletion indices 2 and 4 retain the original first and last cartons. All three remaining deletions fail the predicate.

## Reproducing and reducing findings

See [the review guide](history/review_v49.md). The deletion pass uses the v44 candidate order for requests, stops, closures, outages, bad labels, edits, side items, complete orders and individual cartons. The first preserving deletion restarts the pass. Keep original masses, physical times, risk ordinals and local target references. Require the same severity and full signature. One final exhaustive pass proves minimality under single deletions in this candidate set. This does not establish a global minimum under all possible input transformations. Keep an index path to replay the reduced case and record negative results.

The first synthetic pass is the E6 discovery result. Sixty related attempts are too few to infer a reliable ordering of methods. Keep both counts per attempt and counts of distinct signatures. An absence of findings only describes the tested cases. Use the original controls after major changes and treat reruns as regression evidence.

## Discovery and a verifier regression

The [discovery table](../results/p5_weak_spots.md), [row-level observations](../results/p5_weak_spots.csv) and [machine-readable record](../results/p5_weak_spots.json) preserve the original findings. Neither pass used an order file. Only a complete set of 60 attempts per source qualifies. The full log runs through the last scheduled event, even if an unrelated vehicle recovers later than the last shipment. A post hoc breakdown therefore shows the final actual ordinary order shipment separately. A positive shipment needs a matching Depart event. It is possible to have no ordinary shipment after requests or cancellations. Do not interpret the full-duration count as a count of delayed deliveries.

The initial independent reader rejected two histories. The recorded events agreed between both engines. Consider a carton returned physically at second 60 after a withdrawal at second 5. When the public request arrives at 100, both engines acknowledge it at 100 in the existing location. The original reader assumed the public acknowledgement occurred at 60. In random20, the order cancellation was at 748, withdrawal at 844 and receipt at 869. In random60 the corresponding times were 660, 738 and 854 for a single drop. The opt-in check needs all of these observations. Missing proof, a subsequent transfer, a changed location or an incorrect timestamp causes rejection. Earlier gate checks retain their original behavior.

The initial run had only level 1 alerts. No dispatch or resource setting was changed. The 46 first appearances generate one minimized control per group, with associated rank, physical dimensions and time. The [regression list](../tests/fixtures/e6_minimized.json) stores the path, the last pass count and a digest of the independent deletion log. An empty path means the original representative already satisfied the single-deletion criterion. A final count of zero means there was no remaining eligible deletion. The tests preserve the observed time pair and twofold alert. They make no assertion that a delay was eliminated. The two hundred historical v33 records and the independent thousand small warehouses are separate from this fixed membership.
