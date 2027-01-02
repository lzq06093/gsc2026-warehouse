# Recall-aware palletizing

**What happens when a warehouse must remove a carton that is already buried?** This MATLAB project plans mixed pallets, simulates the recovery arm and follows the affected orders through a warehouse. Simulink models actuator timing. A separate Python implementation checks the records.

Start in the repository root in MATLAB R2025a. The first example needs only MATLAB and the synthetic inputs included here.

```matlab
addpath('examples')
p = demo_pallet()
```

Open the PNG at `p.image` to see the stack before and after the recall. Each run creates a fresh folder under `out/examples/`. [Read the four local decisions](#local-results-and-limits) or [follow the ten-minute walkthrough](docs/walkthrough.md).

<table>
<tr><td width="59%"><img src="docs/media/warehouse.svg" alt="A recall at K7 while carrier R1 is stopped in a small synthetic warehouse"></td><td><img src="docs/media/cell.svg" alt="The simulated workcell retrieves an orange carton after moving a second carton to the buffer"></td></tr>
<tr><td>Warehouse at the instant of a request</td><td>UR20 recovery station, synthetic case H</td></tr>
</table>

## Try the other examples

Open [gsc2026.prj](gsc2026.prj) to set up the paths automatically, or use the command above. The examples do not need a network connection, a source dataset or a previous build. They leave the earlier evidence untouched.

| MATLAB call | What to inspect |
|---|---|
| `w = demo_warehouse()` | A red outline identifies the requested carton while R1 is unavailable. Follow its final disposition in the printed counts. |
| `demo_bargain()` | Both methods receive the same orders and failure. Compare the last seal with the departure clock in the CSV. |
| `demo_cell` | With Simulink, build a fresh workcell, run synthetic A and compare the controller with MATLAB. The desktop opens the generated model. |

Use [the reading guide](docs/index.md) for the model, assumptions, research references and review history. For a function contract, run `rap_help("packOrder")` after adding the examples folder. [API index](docs/api/index.md)

## Local results and limits

Each gate is an internal decision under stated rules. All four decisions below are local development evidence. The [GitHub run history](docs/ci_plan.md#public-v70-results-on-2027-01-02-jst) records the earlier failures and subsequent verification of all four gates. No result on the reserved evaluation group is available.

### 1. Planned cost on mixed pallets

**Gate 1 qualified locally.** On 200 distinct BED-BPP orders, loose M1R had **12.5% lower mean planned ERC** than B1. It had lower ERC on 172 orders and higher ERC on 28. Expected restacking cost (ERC) counts expected extra moves under synthetic probabilities. The planner knew the probabilities used to score it. Lower ERC alone does not establish faster physical recovery.

| Budget | Method | B1 mean ERC | Method mean ERC | Change | Orders with higher ERC |
|---|---|---:|---:|---:|---:|
| Loose | M1R | 1.5488 | 1.3548 | -12.52% | 28 |
| Loose | M1 | 1.5488 | 2.7477 | +77.41% | 193 |
| Tight | M1R | 3.0354 | 2.6961 | -11.18% | 27 |
| Tight | M1 | 3.0354 | 2.7598 | -9.08% | 125 |

B0 packs in the baseline order. B1 can use at most one extra pallet per order under the loose rule and none under the tight rule. Each proposal receives the pallet count B1 actually used. Loose M1R used 481 pallets overall, B1 used 500 and B0 used 404. Tight M1 reduced the mean even though 125 orders had higher cost.

The prescribed percentile interval for the loose M1R difference was [-0.344, -0.023] moves. Two later skew-sensitive intervals crossed zero. Gate 1 keeps its original percentile decision. For future formal comparisons, only BCa determines the conclusion. We report percentile alongside it and keep studentized intervals in the tables, even when they disagree. [Gate 1 report](results/p1_gate.md) and [limitations](docs/limitations.md)

**Do extra choices explain the result?** We added two selection rules after seeing the 200 Gate 1 orders and the 50 tuning orders. Both start with B0 and the four frozen B1 plans. M1RB adds four M1R plans. B1B2 adds four B2 plans. Each side gets nine candidates and the same pallet limit.

In the exploratory Gate 1 comparison, M1RB minus B1B2 averaged -0.450183 moves per order with the loose limit and +0.068206 with the tight limit. At the tight limit M1RB had 129 lower, 26 tied and 45 higher costs. The simpler combination therefore had a lower mean cost at the tight limit. This later comparison leaves the original gate decision unchanged. The [paired analysis](docs/analysis_plan.md) keeps M1R minus B1 first and treats the improvement over a nested baseline as descriptive.

**What changes if we keep every simple rule?** M1RB2 has 13 candidates, including all nine B1B2 candidates. Four frozen M1R plans complete the list. At the same pallet limit, its expected cost equals the lower of the M1RB and B1B2 costs within the tie tolerance. The difference measures the extra saving available from a larger menu. It cannot establish that one packing method is stronger.

We added M1RB2 after seeing the 200 Gate 1 orders and the 50 tuning orders. The 500 final orders remain unseen. For an exploratory comparison with the same number of choices, B1B2M1 replaces the four M1R plans with four frozen M1 plans. M1 is an earlier project method. The [E2 guide](docs/experiments_cell.md#e2-all-simple-rules) explains the limits and the cost of evaluating each menu.

**Under study.** The local [S19 pilot](docs/experiments_cell.md#s19-pallet-sequence-search) tests more loading orders on the original 50 tuning cases. M1RS can adjust the placement weight. B1B2S keeps it at zero during search. Both use ERC to choose orders. The warehouse, existing gates and E1 through E8 still use their original methods.

### 2. Retrieving a carton

**The [first assessment](results/p2_recall_first.md) failed.** All seven lower requests must end with automatic closure. Six did. Case 4 required a human handoff during arrangement. Case 2 also required a handoff in the middle tier.

The [second assessment](results/p2_recall.md) qualified on a separate set of orders after adding automatic empty-pallet exchange. All twenty recoveries finished automatically, using two extra pallets. This is a simulated station with payload screening, geometric clearance checks and a simplified suction model. The [timing comparison](results/p2_cell.md) does not certify a physical installation.

### 3. Completing warehouse work

**Gate 3 qualified locally.** The [warehouse assessment](results/p3_flow.md) uses 20 predeclared island scenarios. All passed the completion, inventory, physical replay, recall, service and independent agreement checks. This finite set cannot rule out other stalls. [Progress analysis](docs/progress_argument.md)

### 4. Recovering from exceptions

**The [first assessment](results/p4_exceptions.md) failed at B06.** Two cartons failed the size screen. The [repeat](results/p4_exceptions_repeat.md) qualified with the dedicated aisle fallback. B06 sent all 215 cartons, including the two verified aisle transfers. It reused the same 80 observed orders with new seed prefixes. Under the stricter accounting that accepts only order edits as deductions, B16, B19 and B20 still fail. The recorded rule counts confirmed label removals separately. [Exception protocol](docs/exception_gate.md)

## What is being compared

The project asks when anticipating a recall helps, how much space it costs and whether earlier packing leads to earlier shipment. ERC extends expected blocking counts to branching support relationships. Galle et al. studied uncertain retrieval in stacks. Wang et al. showed why high occupancy can change the benefit of information. Bonet Filella et al. modelled soft unloading constraints for known delivery sequences. Gao et al. studied stable rearrangement for insertion. This model couples uncertain pre-shipment removal to fixed pallet geometry, recovery actions and robot supply. The stability property depends on clearing blockers first and checking support from below. [Prior work and equipment sources](docs/third_party.md)

Figure 04 shows eight selection rules. Figure 05 compares the two E2 primary differences on the same scale. Each has a 97.5% interval for its two-comparison family. The footer separates the exploratory tight-limit comparison from the descriptive effect of including B2. Figure 06 compares designs 5 and 10 at 6 and 3 feed slots per lane. Each primary comparison uses a 97.5% interval. Figure 07 compares 4 repair policies and shows handoffs separately. The second E4 primary counts every available lower-tier request against the full rebuild bound.

The first E4 comparison measures time only when both local repair and flexible rebuilding finish automatically. The second counts moves even if either policy hands work to a person. Fewer moves alone do not establish a time saving. The [pilot comparison](docs/pilot_checks.md) includes the fixed-order controls. The [analysis plan](docs/analysis_plan.md) records which comparisons were added after seeing the pilots.

## Reproducibility

### Dataset and citation

[Order and geometry definitions](docs/data_model.md) describe the BED-BPP fields and the simulated recall probabilities. The source is attributed to [Kagerer et al.](https://doi.org/10.1177/02783649231193048). The JSON is excluded from the source, the examples and S1. S2 is a separate, data-dependent operation. Its historical launcher uses an explicit `--stage S2` on an authorized research copy.

### GitHub verification on 2027-01-01

These results come from the GitHub run records for public commit `33e4ab0ea9531ee5fbf788a95a5a83e50b1f982f`, as supplied for review.

| Run | Environment | Outcome |
|---|---|---|
| `53086903999` | GLNXA64, MATLAB R2026b Update 4 | S1 passed all 7 probes and all 757 tests. Time before export was 911.2 s. |
| `53086900654` | Linux, Python 3.13 | Failed. Six of 526 tests failed on last-digit differences. The 55 standalone reference commands were skipped. |

The S1 evidence ZIP contained 70,144 bytes. Its SHA-256 was `0b41491a7c5394a6a82d34a4f2a6454b7a15d96a09c8a95293304fe489626276`. The separate Ubuntu 24.04 / Python 3.12 replay by the reviewer was a local diagnostic. It reproduced those six failures and identified five failing standalone references.

The reviewer supplied these later GitHub results for public commit `fa14ad01bac0e0e39dfc10e425adb8fac850966a` on 2027-01-01 JST. The reported contents match local v68 commit `c3ae7db`.

| Workflow and run | Outcome | Evidence and SHA-256 |
|---|---|---|
| Python `53125262049` | Passed all 57 commands and 535 tests. | `python.zip` `5e19610addb3916db53d347da5f213aa9556df03cd6a8e1c4a6c37b7b9dfbc1b` |
| MATLAB `53125265053` | Passed all 7 probes and 757 tests on R2026b Update 4. Time through export was 1,280.3 s. | `s1.zip` `83d0f0823295e622ac81b9091e71a841199e6271ffc3030a472764634cb495c4` |
| Gate 1 `53127790432` | Passed with 200 orders, 17 settings, 0 violations and bootstrap upper bound -0.0232589634. Maximum differences from the local S2, S4, S5 and S6 results were all 0. | `s6.zip` `5372f14678fb0fa37038f3ab30935a778578853b8a896b826139d0a84b43d4b9` |
| Gate 2 `53130139903` | **Failed**. S7 passed all 27 checkpoints. Automatic completions were 7 lower, 7 middle and 6 upper. Maximum difference from local S7 was 0. S8 completed 25 MATLAB checkpoints but Python could not verify its evidence. UR20 did not run. | `s7.zip` `6b7e51eb11639f7ee9296f48bfa46fc7afd3f37b33279074cfd64b285162779e` |

The reviewer reproduced the S8 failure in a clean Ubuntu checkout. The verifier expected local v29 archives under `dist`. Only S8 failed in the 90-job offline rehearsal using archived outputs in place of MATLAB. This was a diagnostic exercise, separate from formal verification.

### Public v69 update on 2027-01-01 JST

The reviewer reported public commit `2a7cbc4` with the same contents as local `942e02a`. In Gate 2 run `53150670316`, the independent **UR20 job failed**. All three numerical comparisons over 1,000 poses passed before export. The reported maximum position difference was 4.025e-7 mm (limit 1e-6 mm) and the largest rotation element difference was about 6e-10 (limit 1e-9). MATLAB rejected printing a visible control on the headless host. The mandatory PNG was not saved.

#### Run status through 2027-01-02 00:34 JST

The following results come from the review records and the supplied evidence. The earlier runs above remain separate.

| Public commit and run | Outcome | Evidence and SHA-256 |
|---|---|---|
| `2a7cbc4` Python `53150613827` | Passed 57 commands, including 546 tests. | `python.zip` `6ae73f77e9b14aed58eaca0e0f17fab384cbb7a0cb27ab840263dfdc2ffac9ad` |
| `2a7cbc4` MATLAB `53150627539` | Passed all 7 probes and 757 tests on R2026b Update 4. | `s1.zip` `473d641ae54ef50d55578aee70d464361770f3fce1a1189c9518cbc8b93de952` |
| `2a7cbc4` Gate 1 `53150640897` | The reviewer confirmed a pass at 2027-01-01 23:57 JST. 200 orders, 17 settings, 0 violations, bootstrap upper bound -0.0232589634. Maximum differences for S2, S4, S5 and S6 were all 0. | `s6.zip` `20294018d4e881456c3de8cacb2563d5065f77da717a518613eba26af65ae8fe` |
| `2a7cbc4` Gate 2 `53150670316` | **Failed** at UR20 export. S7 passed (7 lower, 7 middle, 6 upper, maximum difference 0). S8 passed all 25 checkpoints. | `s7.zip` `85902ab872bac4fb7b0cb566bd60355a189844522b933809ac121c06eea6cc1b` and `s8.zip` `1d035d50680c6639deb8de75e9063bf434d68367e1eeccc1dd27e481705d0fbc` |
| `fa14ad0` Gates 3 and 4 trial `53136201986` | **Failed**. S9 passed 21 checkpoints. S10 finished the 15 parts and MATLAB join for the first series. Python rejected a cross-platform digest. | The second series did not run. |
| `fa14ad0` experiments trial `53136205814` | **Failed**. S11 through S16 passed. Excluding host timings, maximum differences were 0 for S11, S12 and S14 through S16, and 1.1e-13 for S13. S17 failed to print the s01 model diagram. | S18, `s12-current`, `s13-current` and `s18-current` did not run. |

On `2a7cbc4`, Gates 3 and 4 (`53150700649`) and experiments (`53150730638`) were still in progress in that report. That snapshot preceded v70. For the later results see [the January 2 update](docs/ci_plan.md#public-v70-results-on-2027-01-02-jst). Hosted v71 verification was **not run**. The 500 reserved orders remain locked.

The [S10 replay](docs/ci_plan.md#s10-repeat-evidence-and-clearances) checked the 15 supplied trial partitions offline. All within-host repeat pairs agreed. Of those, 29/30 matched the Windows digest. The original b06 failure remains.

In v70, [the separate Simulink display check](docs/ci_plan.md#simulink-display-check) must pass alongside S1. Run it before the experiments. S17 now runs last and still requires the s01 diagram. [Pilot trace checks](docs/ci_plan.md#pilot-trace-fingerprints) identified negotiation timing as the source of all 720 S14 digest differences.

In v70, the [UR20 print option](docs/ci_plan.md#ur20-export-and-graphics-audit) omits UI controls while retaining the required 1600 x 1200 PNG. In v69, [Gate 2](docs/ci_plan.md#gate-2-evidence-and-failure-handling) uses the verified S7 archive from the same run. UR20 runs independently. The local comparison still uses the original v29 evidence.

### Windows development run

Use the [local instructions](docs/walkthrough.md#full-checks) for MATLAB, Simulink, Python 3.13 and the required toolboxes. For a first check select S1 explicitly. The local launcher can confirm development checks even if a toolbox probe is incomplete.

### Offline checks

From a full local checkout, run `python -B tools/transitions.py`, then `python -B tools/verify_t1.py`. These commands do not start MATLAB. A full checkout includes historical reports under results. The smaller source ZIP deliberately leaves those reports out. For a standalone ZIP check, run the examples and `python -B tools/reference_release.py`.

### Verify the results

The Gate 1 comparison command is `python -B tools/gate_report.py --compare dist/T2_v17_S6_local_results.zip`. It requires the original receipt and authorized data. For restricted historical replay, use the process-only setting in the [review record](docs/review_v71.md#acceptance). That record lists the independent references and the remaining historical checks. [Version changes](docs/computation_versions.md#updating-computation-versions) describe the computation manifests.

- [Pilot evidence](docs/pilot_checks.md) is kept apart from the gate decisions. [Handoff](docs/handoff_v34_onward.md) gives the local release history.
- [Generative AI record](docs/genai/log.md) describes assistance with implementation, tests and writing. [Scenario proposals](docs/genai/weak_spots.md) are fixed inputs. No model makes decisions during a simulation.
- [Manual verification plan](docs/ci_plan.md) covers the six manually dispatched workflows, the [Python checks](docs/ci_plan.md#python-checks-and-failure-evidence), reconstruction of three E7 histories and separate frozen and current pilots.

## License

The project's code and documentation are available under the [MIT License](LICENSE). The original BED-BPP data are outside this repository and outside that license. See [third-party notices](THIRD_PARTY_NOTICES.md) for material from other sources.
