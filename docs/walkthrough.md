# Ten minutes with the simulator

Use a clean local checkout and start MATLAB in its root. No example opens a real order file. Each creates a new, timestamped directory below `out/examples`. The clock in the directory name is JST. Paths and clocks printed by your installation will differ.

Open [the project](../gsc2026.prj) to add the source, tools and examples while the project is active. Alternatively, run `addpath('examples')`. The four examples add their source path for the duration of each call. The first three need MATLAB. The fourth also needs Simulink. Python is optional for this walkthrough.

## 1. Pull the bottom carton

```matlab
p = demo_pallet()
open(p.image)
```

The starting pallet is 1200 by 800 mm. The bottom carton measures 700 by 620 by 240 mm. The upper carton measures 660 by 580 by 190 mm. Together the two shortest sides exceed the pallet width, and they cannot fit side by side along the length either. The checked plan stacks carton 02 directly over carton 01.

The probability of requesting carton 01 is 2/35. For carton 02 it is 1/350. A move is charged only when the lower carton is requested and the upper one is retained. Under independence the charge is `(2/35) * (349/350) = 0.05697959` expected moves. The actual demonstration deliberately requests 01. The arm buffers 02, extracts 01, puts 02 back at deck height, returns home and closes the pallet. The reported ERC is an expectation before the request. The arm executes three transfers in this particular recovery.

## 2. Read an interrupted delivery

```matlab
w = demo_warehouse()
open(w.image)
```

Follow R1 and the red outline near rack K7. R1 is unavailable from second 55 up to second 145. At second 125 a request arrives for a carton in storage transfer. Its request ends at 221 in the fixed run. The inventory closes with seven cartons shipped and one returned. The eight cartons, two orders and robot incident are synthetic.

## 3. Change only the supply policy

```matlab
pair = demo_bargain()
```

The same eight cartons, arrivals, outage and recall feed the fixed and two-way runs. A supply change may reorder permissible placements. The two-way run closes its last pallet at 976 seconds instead of 978. Both departures occur at 1800. Saving two seconds on a station cannot advance the truck in this example. The returned table and `bargain.csv` show the two clocks separately. Do not generalize from this illustration.

## 4. Inspect the control loop

```matlab
demo_cell
```

With Simulink installed, this builds a new `pallet_cell.slx`, runs synthetic motion A once and checks measured angles, grip and phase against an independent time loop. A tick lasts 0.002 s. There are 7044 pre-terminal ticks, so the model duration is 14.088 s. The final observation records completion. The desktop call opens the generated model after the check. Use `result = demo_cell()` for a noninteractive report and the model path. Keep the source path available through the project to run the generated model again. A loaded model of the same name blocks a new build. No existing model will be replaced or closed by this demo.

## Check the examples independently

Run this from a shell in the repository with Python 3.13. Use `py -3.13` on Windows when necessary.

```text
python -B tools/reference_release.py
```

The checker reconstructs both fixture files in memory. It compares geometry, expected cost, custody, supply choices, timings and the complete B20 rehearsal input and events. A modified fixture fails. It also checks the synthetic workcell control parameters. The examples do not launch S2 or any later stage.

For an input contract and error identifiers, try `rap_help("packOrder")`. To see the original MATLAB description use `addpath('src')` and `help rap.packOrder`. The [API index](api/index.md) covers the frozen files whose own help text cannot change.

## Full checks

The full suite is longer than the walkthrough. Use MATLAB R2025a or later with Optimization Toolbox, Statistics and Machine Learning Toolbox and Simulink, plus Python 3.13 with its standard library. The environment-only Simulink probe remains optional in the framework. The workcell example test actually runs Simulink. Robotics System Toolbox is used only for the optional independent kinematics comparison.

```text
python -B tools/transitions.py
python -B tools/verify_t1.py
python -B tools/package_t1.py
```

Run those commands in a clean Git checkout containing the tracked results directory. Four historical Python tests read earlier reports. The source ZIP omits those reports by design. Its examples and the standalone Python walkthrough check above need no historical evidence. The second command is the full Python test suite. The third constructs a deterministic ZIP below `dist`. Keep earlier ZIPs. The builder refuses to replace a different archive with the same name. The tested source revision precedes the commit that records its measurements. The source archive contains the runnable checks and current review, while original gate reports and older reviews are retained in Git.

For direct MATLAB testing in a fresh copy, use `START_HERE("S1")` with an explicit stage. An unqualified call can advance to later stages. The local Windows launcher accepts the installed executable's absolute path.

```text
py -3.13 -B tools/run_local.py --stage S1 --timeout-seconds 3600 --exe "<installed MATLAB executable>"
```

Inspect the result ZIP, test count and missing toolbox list. An unavailable Statistics and Machine Learning Toolbox leaves the normcdf check and S1 at ERROR. A launcher exit of zero can represent only a local development check. The five original gate decisions can be inspected in [the archived reports](index.md#decisions-and-evidence) without launching evaluation stages or downloading data.

## Local visual materials

For silent synthetic source shots use `addpath('tools')` and `film_walkthrough("overview")`, or replace the name with `"cart"`, `"aisle"`, `"cell"` or `"rack"`. Use the local Windows MATLAB MPEG-4 writer. Each call requires a new destination. A preview such as `film_walkthrough("cart",fullfile(pwd,'out','preview-cart'),true)` writes sample images. The cell uses Simulink. The separate S17 timing comparison requires the private, original pose samples. No source movie or private result is distributed with the code.
