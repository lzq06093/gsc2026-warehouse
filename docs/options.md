# Warehouse options

The reference entry point is `rap.runWarehouse(map,inbound,options)`. Omitted switches are off. `rap.warehouseMap()` uses the original rows. The island plant needs both traffic and twoArms, and all gate-four jobs specify seven robots and all 440 slots. The rows and island layouts retain their own geometry.

| Key | Default | Requirement or scope | Reference |
|---|---|---|---|
| robots | 3 | Integer from one through the map fleet size | [Traffic](robot_traffic.md) |
| slotCount | all slots | Use the supplied prefix of legal storage addresses | [Ledger](warehouse_flow.md) |
| planner | rap.warehousePlan | One function handle for the frozen packing rule | [Ledger](warehouse_flow.md) |
| traffic | false | Required by the island floor | [Traffic](robot_traffic.md) |
| stops | empty | Traffic, separate from the outage units | [Traffic](robot_traffic.md) |
| arm | rap.warehouseArm | Traffic and an active extraction path | [Recall](warehouse_recall.md) |
| twoArms | false | Traffic, the island layout has three outbound stations | [Stations](two_arms.md) |
| recalls | empty | Traffic, ordered requests no earlier than order notice | [Recall](warehouse_recall.md) |
| labels | empty | Two-arm mode, unique affected parcels | [Stations](two_arms.md) |
| heavyZone | false | Island layout, enables the heavy lane and door | [Heavy handling](heavy_zone.md) |
| priority | false | Island layout, service classes for active ranking | [Priority](priority.md) |
| expressCart | false | Priority and heavy zone | [Carrier](express_cart.md) |
| changes | empty | Island layout, class changes require priority | [Edits](order_change.md) |
| outages | empty | Island plant, E1 requires the carrier | [Recovery](faults.md) |
| closures | empty | Island traffic and reachable service points | [Recovery](faults.md) |
| battery | off | Island plant, provide a scalar structure to enable charging | [Battery](battery.md) |
| supply | fixed | Island plant for oneway and twoway | [Negotiation](supply_order.md) |
| oversize | off | Provide a manifest for the independent side aisle | [Oversize](oversize_zone.md) |
| jitter | off | Traffic, seed and nonnegative integer maxS for pickup and drop | [Pilot](experiments_flow.md) |
| feedLimit | 6 | Positions 1 through the specified limit of 2 to 6 in each lane | [Pilot](experiments_flow.md) |

Battery fields are start, floor, low, high and together. The defaults are full, 10%, 20%, 80% and the larger of one or the fleet size divided by three rounded down. The capacity is 46800 and the home charge rate is 16 units per second. The optional class on each inbound order defaults to normal. Named classes are urgent, timed, official and normal. The synthetic approach prefix in the fault test adapter is a test input only.

The gate uses the same flow code and then calls the side-aisle collector for its separate manifest. It preserves the original warehouse records. The policy comparison omits measured computer time from its equality test. Model clocks and all operating decisions remain in the test.
