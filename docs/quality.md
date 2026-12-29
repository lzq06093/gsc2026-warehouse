# Code quality in the release walkthrough

Use [the API index](api/index.md) for the inputs, outputs, units, error identifiers and original signatures. [The review](review_v52.md) distinguishes the test archive from the later record of its results.

## Protected calculations

The framework has nine files. The fixed framework and established stage manifests constrain which source headers can be expanded in place. The governing condition for this release is membership in S1 only. Even there, the individual historical pins on armInverse, smallExact, compareSmall and the two final-approval files are retained. probeS1 has only the necessary test registration. The two generated label files are produced by the package builder.

At v52 there were 401 source files including classes. Every one has original MATLAB help and a companion entry. MATLAB read all 401 entries and all native headers. The 67 eligible source files have inline contract headings as well. For an individual lookup try `rap_help("auditWarehouse")`. This lookup never calls the named function.

## Shorter functions

Count from the function declaration to the last nonblank line before a new local or nested function, or the file end. This counts a nested function separately. The initial 394 sources included 23 bodies of 150 lines or longer.

| S1 file | Original body | Lines | Extracted responsibilities |
|---|---|---:|---|
| auditWarehouse | replay | 281 | Index pallets, validate event numbers, check transfers, packing, trucks and admissions |
| auditTwoArms | observe | 166 | Dispatch the physical service completion to a separate helper |
| drawWarehouse | create | 170 | Initialize counts and the operations panel |
| drawIslands | drawIslands | 183 | Update arms and service labels separately |
| drawIslands | create | 221 | Construct the service stations after the base map |

No eligible package body remains at or above 150 lines. The other 18 bodies are shared calculations. The two extracted auditors are bound to their new digests. The previous checks reconstruct the prior order, vector collection, loop names, indentation and comparison text before comparing the original SHA-256 values. Moving a line in the new function or altering an extracted check is detected. No old signature or acceptance control was discarded.

The split was tested against the 73 checks in the affected suites. Across 32 images the raw RGB bytes and complete synthetic B20 history agreed. Five temporary PNG wrappers had different creation timestamps. Printing with the vector flag instead of the earlier painters spelling reproduced the entire pilot gallery, including all 49 byte streams. The 13 cart images before the copy edit also agreed after the graphics handles were preallocated. The updated captions in the cart and side aisle were rendered and decoded separately. A further pass reserved fixed storage for the three drawing coordinates, bounded recall labels, map signs and plot matrices. Individual sample and pallet rows are concatenated once per group. All 49 files matched again. Six additional tests cover the gallery, final cart preview, cost and repair calculations, arm receipt, paired synthetic floor and display. Those additional tests are local diagnostics outside the S1 count.

## Read the local diagnostics

Use `checkcode(path,'-id')` on START_HERE.m and each MATLAB file in src/+rap, examples, tests and tools. The readout depends on the installed MATLAB release. Do not disable code checks to reduce the count. Each location in the local inventory carries a reason for retention. Changing shared source bytes would change the experiment identifiers. Sparse construction in the pinned small solver and dynamic lists of variable-length audit failures are retained. The checks remain useful in a later authorized revision.

For direct coverage, use a fresh source-only directory with no real inputs, add src to the path and run the following from its root.

```matlab
[r,c] = runtests('tests',ReportCoverageFor=fullfile(pwd,'src','+rap'));
assertSuccess(r)
generateCoberturaReport(c,fullfile(pwd,'coverage.xml'))
```

Measure distinct executable line numbers in each class or source file. Do not mix these percentages with the number of tests, classifier branches, or a proportion of the whole repository. The v51 baseline recorded 19235 of 22114 lines. The primary release run uses all registered tests. A separate rendering exercise in a private directory measures additional coverage of the gallery and preview. The detailed records stay under out/quality. None of these exercises grants access to reserved orders.

Coverage gaps must be assessed against direct callers, exported entry points and cold paths. In particular, do not call the final reader to raise a metric. Simulation-only and real-order stage paths, refused authorizations, injected failures, resource errors and host-dependent probes have different reasons for remaining uncovered. No program can be declared unused on the basis of a single test invocation.

See also the [decision log](decisions.md), [historical reviews](history/index.md) and [continuous handoff](handoff_v34_onward.md).

## Analyzer and retention decisions

On R2025a, checkcode reported 362 messages across 501 files. The earlier run reported 388 across 484 files. No new suppression was added. The updates include batched plot series, reserved numeric and graphics buffers, distinct loop indices in nested functions, explicit scalar checks and the vector print flag.

| Scope | Messages | Retention reason |
|---|---:|---|
| Shared experiment sources | 151 | A change would alter at least one protected calculation. Inspect the loop name in auditIslands separately during an approved revision. |
| Historical tests | 127 | Retain the existing cases, including test doubles intended to fail before returning a value. |
| Readers, solver and other pinned source | 38 | Keep the historical pins and their exact contracts. Sparse construction dominates the solver notices. |
| Older standalone tools | 27 | The previous rendering and audit programs are outside the S1-only refactor. |
| Eligible package source | 18 | The remaining notices concern variable-length lists for replay, geometry, synthetic inputs and greedy reduction. Their append order carries meaning. |
| Framework | 1 | An old suppression is within the fixed framework. |

The source review found a caller outside each of the 401 package entries. Of 514 other declarations, ten methods with no second local name occurrence had explicit external callers. The twelve flagged comments describe temporal visibility, superseded events or unused fields. No obsolete routine or comment was established, so none was deleted on these grounds. This is a textual check followed by inspection of candidates. A name match alone cannot establish reachability.

The reports at `out/quality/v52/` include the analyzer list, per-source checksums, all long bodies, helper and comment review, and a line-by-line list of misses with reasons. Raw checkcode results and Cobertura files remain in their original local run directories. The reports carry no additional permission to run a historical stage.

## Measured lines

All 614 registered tests passed under instrumentation in 922.5493 s on an isolated copy of the distributed source. All MATLAB and fixture bytes in that copy match the source revision. The 401 package entries contributed 22317 executable lines. The registered checks reached 19811 (88.7709 percent). All executable lines in the seven new package files were reached. The separate six-check run reached 1084 additional lines. The union covers 20895 (93.6282 percent). These are line counts. Branch coverage is unknown. These measurements use the corrected integer frame clock. The earlier candidate was also exercised and its 11 reports are retained under out/quality/initial52. All 16 separate clock changes, including the original floating interpolation, were detected by checking every sample against independently reduced fractions.

Of the 2506 initially unvisited lines, 1422 remained after the six additional checks. Thirteen source files remained unentered. They are the order suppliers gateOrders and tuningOrders, the flowPilotProbe wrapper, and the probes for S2, S8 and S11 through S18. The test environment deliberately lacks their ordinary inputs or stage workspaces. A refusal test covers the reserved reader's initial lock without reading any data. Other gaps include alternate poses, error paths, scheduling combinations and host-specific conditions.

The supplemental measurements use the archived chart inputs and pure functions operating on fabricated orders. The review did not rerun a completed gate. Neither this coverage pass nor the separate examples count as a complete S1 environment check.
