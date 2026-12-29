# Equipment interruptions and aisle closures

Enable either option on the island layout. Both default to empty. The original stop schedule still retains its task. A robot cannot have both a legacy stop and an outage. All times are integer simulation seconds.

```matlab
addpath('src')
a = jsondecode(fileread('tests/fixtures/faults.json'));
[d,w,in,opts] = rap.changeSynthetic(a.cases(27));
disp(d.report.faults)
opts.outages = struct('unit',"A1",'startS',145,'lengthS',600);
opts.closures = struct('cells',[6 5],'startS',80,'lengthS',33);
m = rap.warehouseMap("islands");
x = rap.runWarehouse(m,in,opts);
assert(isempty(rap.auditTraffic(x.map,x)))
assert(isempty(rap.auditIslands(x.map,in,opts.recalls,opts.labels,x)))
```

## Inputs and observation order

Each row of `outages` identifies an enabled R, U, K, A or E1 unit, a nonnegative startS and a positive lengthS. Inf denotes permanent loss. The synthetic interchange file uses -1 for Inf. Times on one machine may touch but cannot overlap. A complete permanent loss of the R, U or A group, or loss of U2, K8 or A3 on a heavy order, fails input validation. Robots withdrawn after 600 s are counted in the availability check.

Each row of `closures` has an n by 2 integer cells matrix, startS and finite positive lengthS. Protect homes, stopping points, transfers, sorting, returns and the carrier endpoints. At each closure start check the union of active restrictions. Traverse the directed graph forward and backward. Homes are endpoints only. The four-cell carrier must also retain an outward and a return route.

Dispatch sees only observations up to the current instant. Complete work first, observe failures, closures, repairs and reopenings in queue order. The alarm is cancelled if a repair is present in the same batch. Thus a repair at 599 or 600 s calls nobody. A 601 s outage calls once at 600 s. A co-timed completion can enqueue the next step before a failure cancels it. The recorded log prefix distinguishes this from starting work on a failed unit.

Closing a cell triggers replanning and forbids entry from the start of that second. A robot already inside may leave. A step started earlier finishes. The carrier checks all newly occupied cells including its leading edge, retaining any already committed step through a closure. A failure freezes it at its last completed anchor. Reopening triggers a second replan.

## Custody and recovery

- Before pickup starts, cancel the job and preserve its reservation. Once handling has begun, keep the box with its job through repair. A 600 s alarm removes the robot permanently, releases its cell and sends its remaining load to staff custody in HOLD. A pending recall ends as HandedToHuman.
- A failed arm leaves the uncompleted move at its source. Reconsider the action on recovery. New light receipts use the other door. Heavy pieces wait at IN-2. At the alarm move each waiting transferable receipt to the other door and log it separately.
- A down rack stops accepting new ordinary assignments. After the alarm staff transfer the next active or recalled box to the two-place output at 60 s per box. A blocking input head may need manual storage in its reserved slot. Manual transfers have separate HK receipts. Repair allows the automatic arm to resume after any manual transfer in progress.
- Stop admissions and service at a down outbound lane. At the alarm seal the built prefix, convey it and place new decks containing the remaining work first in the waiting list. Move staged pieces to the new feeds by robot. During a fetch the source stays outbound. During extraction the stand goes to staff. A cancelled sort transfers its box to HOLD and releases the provisional issue pallet. A repaired lane cannot merge the split.
- E1 holds its footprint until repaired or removed. Removal puts cargo in HOLD, releases ordinary processing for the outstanding boxes and prevents further carrier dispatch. For a batch already committed to a shared U2 lift, use the original door until the lift resolves or rescue releases the unfinished batch.

See [review decisions](decisions.md) for boundary assumptions. These are discrete event tests. They do not certify physical equipment or staff access.

## Independent checks

`auditFaultTime` matches the input script, alarms, retirement, assignment and restart chronology. `auditFaults` reconstructs individual custody, queues, pallet membership, changes and loading using recorded transactions. `auditDeckGeometry` checks bounds, insertion and support. Traffic checks independently replay one-cell tracks, frontiers, adjacency and carrier sweeps. The existing arm checks and per-tick inventory checks still run. The disruption outcome vector keeps human custody distinct. It checks termination, inventory, safety, request handling, staff accounting and reference agreement. The original gate conditions remain separately visible and can fail when a box needs human assistance.

The fault view adds crosses, shaded cells with diagonal strokes, a cumulative help count and retired vehicle labels. Model time is independent of video frame rate.

## Three small calculations

1. Control 26. One box reaches IN-1 at 10. U1 takes 18 s, so R1 gets the B1 to F1-1 job at 28. R1 fails at 29 before pickup. R2 takes that reservation at 29. The empty trip and pickup take 13 s, then travel and delivery take 24 s. Pickup is at 42 and delivery at 66. R1's failure costs zero seconds before the task restarts.
2. Control 27. Two boxes. A1 places the first at 144 and fails at 145 for 601 s. The alarm is at 745. The first box stays on P01 and reaches OUT at 805. A2 receives P02 at 745. R1 picks at F1-2 at 770 and delivers at F2-1 at 783. Scanning plus placement takes 20 s. P02 closes at 803 and reaches OUT at 863. The first two loading slots end at 1260 and 1320. Recovery at 746 cannot reunite the decks. In the 600 s tie control 7, recovery at 745 suppresses the alarm and all three boxes retain the original pallet.
3. Control 29. An urgent single box reaches the carrier at 30. Failure at 35 gives an alarm at 635. The box goes to HOLD. Repair at 735 cannot bring E1 back. A second one-box order arrives at 800, uses U1 for 20 s, reaches its feed at 854 and closes at 874. One box is shipped and one remains with staff.

## Cancellation after a recall

A carton is protected while a Place action is active. If an outage cancels that action before physical placement, the ordinary request update must consider the waiting return again. The carton remains on the feed. Only the unplaced suffix can change. A finished placement is still a normal pallet recall. See the [interruption example](progress_argument.md#interruption-at-an-outbound-arm).
