# X403: independent review of the build

2027-01-01. **Verdict: clear to merge**, once the one commit of the review is read and CI is green. Build 2a572f1a on main f53face3, reviewed as e2f757a2. **0 blockers, 1 major, 3 minors**, all repaired in e2f757a2. The library code is right; the major is a study reader that the join with newer main had left behind. Scripts in [independent-review/](independent-review/).

## What I ran

| check | result |
| --- | --- |
| the change in `src/`, with the renaming to `_repeats` and `_node_fits` taken out, read in full | follows rev 2. No number, threshold, floor, label, seed or gate moves |
| reports of main against the build on other data than the builder's (`parity.py`): TMLE weighted and clustered with 3 splits, and ATT with 2, DR-TMLE, LTMLE weighted and clustered with 4, SDR, IPSI, a structural fit with 11, blip fits with 2 and 5 folds | points, intervals, covariances, contrasts, ratios, truncation curves and summaries identical, also after save and load. Only the planned sentence on blip nodes differs |
| search of the library for a public read of `repeats` on a fitted result | only the repeat plot, as planned |
| own mutation: a longitudinal result shows full records at 2 splits | passed the builder's tests (m1), fails the new one |
| tests that read a split's record, 230 selected, and the end-to-end tests on repeats | pass at e2f757a2 |
| static tier, Ruff, mypy, docs impact, strict Sphinx build | pass. Sphinx ran before the last three edits to docs text |

C-TMLE was not in my comparison, since my setup of it failed on both trees. The builder's comparison covers it.

## Findings

- **M1, repaired.** Readers that came with newer main still took full records from the public attribute. `policy_difference_interval.py:120` catches its own exceptions, so each repeated fit would have been recorded as an error, without a failure: 8 of 8 cases (`policy_reader.py`). With the full records the 8 outputs equal main's. Tests in ten files failed for the same reason, so CI would have been red. They check what they checked before.
- **m1, repaired.** No test of the longitudinal results used 2 splits, the smallest repeated fit. `test_split_points_of_two_draws` does, for four estimators.
- **m2, repaired.** The docstrings of `LongitudinalRepeat` and `StructuralRepeat` said that a repeated fit shows these records.
- **m3, repaired.** One curly apostrophe in `longitudinal-tmle.md`.

## The commit that changed tests only (2a572f1a)

It makes 13 replacements of `.repeats` by `._repeats` in 6 files and nothing else. Each test still compares the same fields.

## The two questions of the report

- **X316's replay.** `curve_levels_replay.py:368` leaves out the fit scope that the label now names, and it stops on main too. No number and no committed verdict depends on it. Leave it to [X413](../X413/scope.md), which changes these labels. It does not hold this row.
- **44 readers against 43.** The count came with the amendment, not from the review, and it depends on the filter of the script. No planned reader is missing. The one reader that was missing came from newer main (M1).

## Studies

No study needs a rerun. The change moves no fitted value, and every study reader now gets the records it had.

## Reading of the repair

e2f757a2 was read by a second reviewer: one major, which the build had too. A test in `tests/e2e/test_sensitivity_and_validation.py` still passed the old field name; my selection of end-to-end tests had not run it. Repaired in 7a5fe794, 119 tests of that file pass. Everything else is clear.
