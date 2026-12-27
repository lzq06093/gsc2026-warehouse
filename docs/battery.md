# Optional home charging

This is an integer model of ordinary island vehicles R1 through R7. Use `opts.battery = struct()` for the defaults. Omitting the field disables the feature. Every charger occupies the robot's existing home cell. E1 and the oversize carrier are outside the model.

The project brief cites the manufacturer's MiR250 specifications as checked on 2026-12-26 JST. The supplied figures are 13 hours at full load and 160 minutes of operation per 10 minutes of charging. This offline implementation uses them as modeling inputs. The capacity is 46800 units and the home rate is 16 units per second. Charging is assumed linear until saturation. Motion, service, congestion, waiting and failed time all cost one unit per second.

| Input | Default | Meaning |
|---|---:|---|
| start | full | One integer per active robot in ID order |
| floor | 4680 | Emergency return threshold |
| low | 9360 | Away alert threshold |
| high | 37440 | End of mandatory charging |
| together | max(1, floor(n/3)) | Normal mandatory sessions including return travel |

Use positive, strictly increasing thresholds at most capacity and a positive integer quota at most fleet size. An empty battery at startup or during service raises `rap:BatteryEmpty`. A retired robot's trace freezes at removal.

```matlab
addpath('src')
a = jsondecode(fileread('tests/fixtures/battery.json'));
[d,w,in,opts] = rap.changeSynthetic(a.cases(1));
assert(isempty(rap.auditBattery(w.map,w.paths,w.jobs,w.log,w.batteryLog)))
disp(d.report.battery)
```

## Timeline

Only a complete stationary second at a functioning home charger earns energy. A movement into or out of the home costs one. Reports count each consecutive positive charging interval as one session. This includes an initial top-up. Mandatory sessions count separately. A vehicle charging voluntarily can leave immediately.

At each second, LowBattery marks the first observation away at or below low since the last recovery above low. A vehicle that starts below low at home receives its alert on the first away second if still low. The approved event sort puts completions before failures and recoveries, then battery notices before arrivals. ReserveCheck is a TaskCompletion receipt for reaching the emergency threshold if no low alert already schedules the tick. ChargeReady records the first eligible charging second. Neither adds any ticks to an uneventful short full-charge run.

Finish assigned work. Each eligible idle robot at low waits for a mandatory slot, in increasing charge and then ID order. The fleet may keep working when slots are full. When a slot is granted, return via the existing traffic plan and admit no more jobs before high. A vehicle at floor is locked immediately against new work, including while completing an existing task. Retiring through rescue releases any slot. Mandatory sessions can extend the clock after the last shipment.

For each proposed assignment, sum the directed shortest distances to pickup, then drop and then home, with pickup and drop service. Compare twice the remaining energy against floor. A failure forces charging and returns all tentative batch reservations before rematching. The calculation is a lower bound on elapsed time. It cannot guarantee progress through arbitrary future outages.

## Independent evidence

`rap.batteryProfile` replays final tracks second by second using only positions and the stop and outage schedules. `rap.auditBattery` compares snapshots, alert times, mandatory entry order, the next eligible release, completed jobs and withdrawn assignments, including their original destinations before diversions. It reconciles home visits, minima, totals and session summaries. The controller instead advances to the earliest external or energy event using bounded path prefixes. The Python reference implements its own second clock.

The map overlay shows integer percentages. Green plus signs identify robots currently charging. Remaining low values away from home are red. A removed vehicle no longer appears.

## Hand checks

1. One box, one robot, starting at low + 100 = 9460. U1 releases at second 28. The robot leaves with 9460 + 28 times 16 = 9908. It picks at 38 and fails at 39 for 550 seconds. Waiting still consumes energy. The 548th away second ends at 576 with exactly 9360. Recovery at 589 is followed by delivery at 612 and 18 seconds of travel home. At 630 the battery has 9306 units. It needs ceiling((37440 - 9306) / 16) = 1759 charging seconds. At 2388 it has 37434 and at 2389 it has 37450. The mandatory session ends at 2389.
2. One robot at 4680 is immediately locked. It needs ceiling(32760 / 16) = 2048 seconds. The next pickup is assigned at 2048. If three start at the same floor with one regular slot, all three must charge.
3. A 28-second breakdown at home leaves 81 or 82 units from 109 or 110. The B1 to F1-1 trip including home and both services takes at least 52 seconds. With floor 60, 81 - 52 = 29 fails and 82 - 52 = 30 passes. With floor 61 the latter also fails. In the two-robot case R2 takes the declined job at 28.

The [pilot](../results/p4_battery.md) uses paired tuning runs. See [decisions](decisions.md) for support assumptions and boundary cases.
