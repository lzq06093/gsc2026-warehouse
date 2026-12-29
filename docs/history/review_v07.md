# v07 implementation review

Status: v07 code completed, not executed in MATLAB. Only S1 is registered. Order validation and its MATLAB tests are written but not executed in MATLAB. Data reading, grouping, recall generation, sampling and S2 are outside this release.

## Checker rules and damage injections

All three rules feed `package_t1.stage_versions()`, which is also called before packaging. Every damage scenario begins with a valid project. Tests bind changed computation hashes before comparing complete diagnostics where appropriate, so a stale hash cannot substitute for the intended rejection.

| Rule | Behavior | Offline test methods in verify_t1.py |
|---|---|---|
| C1 | Every file under src/ must be a direct src/+rap/<name>.m file, registered or not. Packaged .m files may only be START_HERE.m, direct src/+rap/<name>.m or direct tests/<name>.m. Report each invalid path once. | test_c1_source_locations covers src/helper.m, src/+rap/private/helper.m, src/+data/helper.m and src/+rap/table.mat both listed and unlisted; also checks packaging rejection. test_c1_root_member covers listed helper.m. test_c1_untracked_stage_helper preserves rap.shared() and adds a helper() call outside the S2 closure. |
| C2 | Reject direct array concatenation of fragile, uprightOnly and valuable regardless of variable name. Mask comments and literal contents without changing offsets. | test_c2_injected_concatenations injects [boxes.fragile], [order.boxes.valuable] and vertcat(b.uprightOnly) independently into a stage helper, stand-in START_HERE.m and tests/sampleTest.m. test_c2_lexical_cases covers cat, horzcat, indexing, grouping, continuation, transpose, comments, strings and safe alternatives; checks mask length for every packaged .m. |
| C3 | Reject Chinese and Japanese characters, related punctuation and full-width characters in every packaged Markdown file. | test_c3_document_characters patches reads of each packaged document with a Chinese character, hiragana, katakana, a Chinese full stop and a full-width comma; compares the complete diagnostic and filename. |

The existing question-mark-run and version-link damage checks remain. The historical docs/review_v06.md is translated but excluded from the release list; it receives a separate content scan. Older AI-log entries are retained verbatim. Five v06 pending-commit references now identify 54259e1.

## Order contract and MATLAB tests

`rap.validateOrder` accepts one scalar struct with nonblank scalar string orderId, nonblank scalar string or missing-string destination, matching schemaVersion and a nonempty struct row or column of boxes. It returns a string column of all issues without changing input. Every box passes through validateBox; errors carry their position. Box order IDs must match and box IDs must be known and unique. Duplicate diagnostics point to the first occurrence. See [the data model](../data_model.md#order).

Sixteen methods are appended to contractsTest.m: valid row and column, nonscalar input, each missing field, each wrong field type, blank or missing order ID, optional missing destination, wrong schema version, empty boxes, a box matrix, duplicate and missing box IDs, mismatching box order ID, second-box error position, unknown logicals and simultaneous order/box problems. Single-error cases compare full messages. Tests contain no conditional or loop control flow. The original 27 contract tests and 50 recovery tests are unchanged: 43 + 50 = 93 MATLAB tests, all written but not executed in MATLAB for v07.

## Versions and release

v07 uses ZIP member time `(2026, 12, 24, 17, 0, 0)` and 37 members. The release adds validateOrder.m, this guide and computation_versions.md, replacing review_v06.md in the list. Framework files remain unchanged at `fb74aeca1d133477c`. Only S1 is registered and its revision remains 1. The exact new S1 computation label is recorded in stage_versions.json and the Hub delivery. See [the stable update procedure](../computation_versions.md#updating-computation-versions) and [rerun rules](../computation_versions.md#when-a-rerun-is-required).

## Known limitations and choices

- C2 is a conservative text check, not a MATLAB parser. It also rejects multi-output assignment such as [b.fragile,y] = f(), indexed field expressions such as [b.fragile(1)] and comparisons such as [b.fragile == true]. Use a temporary value where necessary. Dynamic fields, concatenation through function handles and concatenation after collecting values in cells are not detected.
- Source locations are restricted instead of extending static closure analysis to arbitrary MATLAB scopes. Existing literal rap dependency analysis remains conservative and cannot discover path-string inputs automatically.
- Invalid top-level order IDs suppress cascading per-box mismatch messages. Invalid box ID types, absent IDs and blank IDs use validateBox diagnostics. Missing-string box order IDs count as mismatches. IDs compare exactly; extra fields are accepted. Destination equality between the order and boxes is unspecified and is not enforced.
- Offline checks verify text, structure, synthetic decisions and in-memory packaging. They do not demonstrate MATLAB execution or runtime correctness. tools/check_windows_job.py remains written but unexecuted.

Tool choices: reuse the repository packager, transition reference and offline checker, using Python's official standard library (no installation cost). MathWorks' official requiredFilesAndProducts would require starting MATLAB, prohibited here, and is not used. Third-party MATLAB parsers, pywin32 and psutil would add dependencies and are not used. No network, installation, release ZIP write, git add or git commit is performed. Local skills and tools were consulted by index; no additional skill was needed for the frozen plan. The tool inventory and .learnings are outside the writable allowlist; implementation notes remain in the AI log.
