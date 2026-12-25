# Timed pallet recall

S8 evaluates how closely the simulated UR20 flange follows the paths inspected in [the second recall evaluation](recall_gate.md). Every timing rule and limit below is a **project design decision**. This discrete model sends no commands to equipment.

## Inputs and assumptions

The [automatic sequence](recall_run.md) uses the ledger and geometry without consulting the clock. With the given requests, precomputing it with `rap.runRecall` yields the same decision order as invoking the planner between movements. No new request arrives during a timed experiment.

| Quantity | Setting | Basis |
|---|---|---|
| Sampling | 0.002 s, 500 Hz | Discrete project clock |
| Joint command | 60 deg/s and 80 deg/s squared | Rounded down from 1.05 rad/s and 1.4 rad/s squared in [UR movej](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-scriptmanual/all_scripts/movej_qa14v105t0r.htm) |
| Vertical command | 250 mm/s and 1200 mm/s squared | [UR movel](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-scriptmanual/all_scripts/movel_posea12v025t.htm) defaults |
| Joint limits | 120, 120, 150, 210, 210, 210 deg/s | [UR20 technical specification](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-usr-man/complianceUR20/H_g5_sections/appendix_g5/tech_spec_UR20.htm) |
| Grip and release | 0.25 s and 0.4 s | Reference only from [OnRobot VGP20 data sheet v1.7](https://onrobot.com/storage/datasheets/vgp20/datasheet_vgp20_v1.7_en.pdf). The modeled tool is different. |
| Grip deadline | 1 s | 500 wait ticks |
| Rate ramp | 0.75 s | Command speed divided by acceleration |
| Gain and velocity lag | 25 per second and 0.01 s | Assumptions without identified servo measurements |
| Settled | At most 0.02 deg and 0.1 deg/s in every joint | Also require full rate |

Values and source links come from the project specification. `rap.cellTiming` is the executable parameter source. The Python reference reads it and separately checks the fixed values.

## Motion rows

`rap.cellTable` retains each original step index and leg name. Each joint waypoint pair becomes a row with length equal to the largest absolute joint change. Each vertical leg becomes a row with length equal to the absolute flange height change. Discard lengths at most 1e-9. Zero pad to 1000 rows for Simulink. Reject larger tables. NewPallet, Close and Handover carry no motion or duration.

| Numeric columns | Meaning |
|---|---|
| 1-6 and 7-12 | Start and end joint angles |
| 13-17 | Vertical flag, length, ideal duration, after action, final-row flag |
| 18-19 | Speed and acceleration settings |
| 20-24 | Initial flange x, y, z, ending z and initial yaw |
| 25-33 | Base translation, four DH offsets and two arm lengths |

For length L, speed v and acceleration a, ideal time is 2 sqrt(L/a) through the threshold L = v squared / a and L/v + v/a above it. Each row accelerates from rest, optionally cruises, then decelerates to rest. No corners are blended. `rap.cellReference` interpolates joint rows directly. For a vertical path it solves the positive radial, elbow-up posture at the new z while retaining x, y and yaw q1 minus 90 minus q6. Tests compare this formula with armPosture.

## Reading the diagrams

`rap.buildCell(folder)` creates pallet_cell.slx. On the left a Constant supplies the table and two sampled Step blocks supply the stop request. In the center the Controller calls `rap.cellControl`. On the right are Joint servo, a Stop Simulation block, the history recorder, a closed Scope and the Vacuum sensor calling `rap.cellVacuum`. Two Unit Delay blocks return the controller and sensor states. Each [MATLAB Function configuration](https://www.mathworks.com/help/simulink/ug/configure-matlab-function-blocks-programmatically.html) contains a single call. The model workspace defaults to synthetic A. `rap.simCell` sets per-run variables through SimulationInput under a fixed discrete solver. An unfinished simulation at 1200 simulated seconds raises `rap:CellTimeout`.

In Joint servo the upper branch multiplies position error by gain. The lower branch converts the reference increment to velocity. Saturation clamps their sum to the six joint limits. Velocity error divided by lag feeds the speed integrator. The speed output feeds the angle integrator. Both use forward Euler with the previous state. Count blocks under all masks and links including MATLAB Function internals and query their Virtual flags.

## One tick

State is [row, elapsed profile time, phase, counter, rate, vacuum command], initially [1, 0, 1, 0, 1, 0]. Start at the first commanded joints with zero speed and an empty tool. Each tick moves rate toward one minus the stop signal by at most stepS / brakeS. The zero-based stop interval excludes its final index. Only the motion phase advances profile time, by rate times stepS up to the row duration.

1. Move to the end of the row, then enter settling.
2. Wait for both tolerances and full rate. After descend start gripping. After lower start releasing. Other rows advance directly.
3. Wait for confirmed vacuum and full rate before lifting. If still unconfirmed after 500 ticks, enter phase 6.
4. Wait for a clear sensor and full rate before advancing.
5. Finish after the last successful advance.
6. Stop for human intervention after a failed grip.

Only one phase executes per tick. The vacuum model consumes the new command immediately and switches after 125 or 200 consecutive different samples. Agreement clears the counter. A positive failRow suppresses grip confirmation on that row. The controller reads the delayed sensor state. A stop reduces profile progress without selecting another route. See [operating limitations](limitations.md).

## Measurements

The log columns are segment, phase, updated rate, six reference angles, six simulated angles, six velocities, confirmed vacuum and the new command. Include the first terminal observation. Compare all discrete signals exactly and joints within 1e-9 degrees. Terminal index times the step gives duration. A completed row ends one tick before advancement. Unfinished ends use JSON null. Sensor edges count grips and releases. Phase counts measure dwell. Motion rounds up to ticks, so ideal time plus dwell can differ from simulated time.

Before the terminal tick, project each measured joint vector onto the clamped joint line and compare the two flange positions. For vertical motion measure distance to the finite vertical segment and horizontal drift separately. Take maxima over the episode. Speed ratio is the largest absolute speed divided by its joint limit. Require completion, one grip and release per transfer, final errors at most 0.02 degrees, tool error at most 1 mm, lateral error at most 0.5 mm and speed ratio below one. Compare the 1 mm screen with the planning allowances of 50 mm for links and 20 mm for the held load. These checks do not certify continuous clearance or equipment safety.

## v29 timing regression

The single-box ledger correction changes the S8 computation version. The v29 regression uses the verified v29 S7 routes to repeat the five controls and the same twenty scenarios from the second evaluation. The [v29 timing report](../results/p2_cell.md) requires exact agreement with the original timing run on all twenty scenarios, including sample counts, model times and errors. This is a regression check of evaluation 2. See the [run log](genai/log.md) for measured program runtimes.
