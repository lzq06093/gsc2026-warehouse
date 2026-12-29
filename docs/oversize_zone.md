# Dedicated aisle for oversize items

All examples and the ten groups in the [local pilot](../results/p3_oversize.md) use synthetic goods. No observations of appliances or real oversized freight are claimed.

## Map and vehicle

The island grid ends at x = 22000 mm. A wall separates the grid from an independent 3000 mm aisle spanning x = 23000 through 26000 and y = 0 through 17000. The vehicle travels along x = 24500. The six storage stands at x = 27500 are transfer endpoints outside the driving aisle. The navigation marks are O-IN at 1000, O-1 through O-6 at 3000 through 13000 in 2000 mm steps, O-RET at 15000 and O-OUT at 16500.

**REVIEW.** A 2000 mm load centered at the last mark would extend past the aisle by 500 mm. The mark remains at 16500 for service and travel timing. The physical center stops at 16000, assuming a 500 mm dock interface. The audit checks the entire moving envelope. The cart and item are centered over one another. The wider of the two is at most 1200 mm, leaving 900 mm on each side. No cross-wall travel is possible. These are geometric model assumptions.

The supplied brief cites the [MiR1350 specification](https://mobile-industrial-robots.com/products/robots/mir1350/specifications) as read on 2026-12-26. The catalog values transcribed there are 1350 by 910 by 322 mm, 1350 kg payload, 1.2 m/s maximum speed, 1800 mm nominal single-vehicle aisle and 405 minutes loaded battery life. No online lookup was performed. The pilot assumes a charged vehicle, 1 m/s maximum, 0.3 m/s squared acceleration and 30 seconds each for pickup and deposit. Length, width, height and mass limits are 2000, 1200, 2200 mm and 1080 kg inclusive. Larger loads are rejected at the entrance.

The rest-to-rest minimum for distance d is twice sqrt(d/a) up to v squared divided by a. Above that point it is d/v + v/a. Round up to an integer T. Use equal ramps lasting the smaller of T/2 and v/a with a constant-speed segment between them. The peak is d divided by T minus one ramp duration. This respects acceleration and speed. For an en-route request, brake to rest on the current profile, wait for the next integer second if needed and redirect. Pickup and placement cannot be interrupted.

## Dispatch and independence

An item has one unique ID, an optional order label, dimensions, mass, arrival, notice, due and optional recall times. Use NaN for an absent recall. Times are nonnegative integer seconds. Absolute completion times drive the calendar. The engine jumps over seconds without events and samples vehicle positions at every second. Completions precede requests, which precede arrivals. Same-second requests and arrivals follow input order. An item waiting outside keeps its place. Entry capacity is two. Each bay holds one. Exit capacity is two including reservations.

Choose the earliest outstanding recall, then a known outbound job by due time and item ID, then the earliest incoming item for the lowest free bay. One vehicle reserves one task at a time, so a second delivery cannot consume the same destination. If no item is eligible, complete the bounded empty trip to O-IN and park. A recall during pickup redirects the carry. A recall after placement has started leaves the deposit intact and creates an urgent return task. A recall at or after loading completion is a manual exception. It cannot stop the departing shipment.

Truck openings are the first second of each 600-second window before the next 1800-second departure. Use the exit snapshot at opening, due time and ID priority, and 60 seconds per load. A request before a booked loading time cancels that slot. Newly arrived freight waits for the next truck.

Presence of options.oversize enables the independent calculation, even with a correctly shaped 1-by-0 manifest. Ordinary intake diversions use the earliest request in the original log and the original arrival, due and notice times. Only size, weight and bigArm reasons qualify. An ordinary order does not wait for its transferred items. The combined report removes those intake holds and their requests from ordinary totals and lists sentAsItem. No shared cart, aisle, bay, buffer, arm or loading capacity is modeled. The ordinary log supplies a one-way input. Its decisions cannot depend on the separate timeline. The optional right panel extends the canvas by 300 pixels, preserving the original scene scale.

## Termination under stated assumptions

Assume a finite input, finite arrival and notice times, finite service durations, at most one request per item, no failures and indefinitely recurring trucks. At most one diversion can interrupt any carry and braking has a finite bound. There is no circular vehicle wait. Each return reaches the unlimited return area after bounded earlier work. At most two eligible items wait at the exit, so a full truck window can drain its opening snapshot. A cancelled load becomes return work. Each stored item eventually becomes known, at which point dispatch can free a stand after the next available departure. Each item can enter once, go to storage at most once, go to the exit at most once and then leave or return. These finite tasks and FIFO entrance admission eventually drain the outside queue. This argument assumes independent truck service, uninterrupted power and sufficient holding space outside.

## Hand checks

1. Two known, equal-deadline items arrive at second zero. For 15.5 m the minimum is 18.8333 s, rounded to 19. The first pickup completes at 30, placement runs from 49 to 79, and the empty return ends at 98. The second pickup completes at 128 and placement runs from 147 to 177. The vehicle parks at 196. The truck opens at 1200, loads at 1260 and 1320 and leaves with both at 1800.
2. With only the first item, a recall at second 49 occurs after placement begins. Deposit completes at 79, pickup at 109 and the 1.5 m triangular move takes 5 s. The return ends at 144. A request at 1259 instead cancels a reserved load, while a request at 1260 follows loading and goes to a human.

## Scope and replay

The model omits the mechanism that loads the cart, cargo restraint, tipping, transfer mechanics at the truck, turning, battery degradation and access guarding. The independently replayed motion and inventory checks are simulation checks only.

Use reference_oversize.py without arguments to regenerate the 15 controls. With --batch supply a fresh file. Run compare_oversize in MATLAB with that file and a new output path. The Python report tool takes --write once or --compare and the observed file. Each comparison rebuilds all synthetic cases. See [review](history/review_v44.md).
