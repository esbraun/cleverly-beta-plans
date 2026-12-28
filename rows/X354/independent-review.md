# X354 independent review

Reviewed 2026-12-28: cleverly-tmle `codex/x354-g14` @ 5b4daa15b65, against `main` @ e5b8b2c15, [the scope](scope.md),
[the owner's approval](../X316/g14-decision.md#erics-answers-2026-12-27) and [the amendment](../X316/g14-amendment.md).
The reviewer wrote none of the change. The core was [reviewed before](../X316/independent-review.md), so this review covers what that one did not.

**0 blockers, 0 majors, 3 minors. Recommendation: merge.** None of the minors has to hold the merge.

| Question | Answer |
| --- | --- |
| 1. Is the branch exactly the scope? | Yes. Nothing else of X316 is in it. |
| 2. Is 31 right, and does the correction disturb another study? | 31 is right. No other registered study changes a label, a number or an artifact. |
| 3. Are the earlier minor findings closed? | Yes. Each has a named test that fails when the part is removed. |
| 4. Are the labels right? | Yes: 1,592 of 1,600, with the same eight left out. No number or other label moves. |
| 5. Is the text true and complete? | True. One closing sentence of the approved text is not in the row's limits (finding 3). |
| 6. Do the checks pass? | Yes. |

## Minor findings

### 1. The test of the corrected column count was left behind

- **Where:** `CellMeans.cleverly_design_columns` and `CellProbabilities.cleverly_design_columns` in `point_survival_common.py`.
- **What is missing:** the X316 branch holds `tests/unit/test_curve_levels_columns.py`, which compares every declared count with the rank of
  the design. The scope does not list it, and this branch does not have it.
- **Witness:** I put in four wrong counts, one at a time: 7 for the necessity control, 48 for the dose policy, 8 for a design without the arm,
  and 8 for the assignment model. All 465 tests of the affected studies and their width rules pass each time, and so does the new test file.
  Only the three-arm count of 31 is held here.
- **Reach:** no result is wrong today. The counts are correct, as shown below.
- **Smallest fix:** add that file unchanged and one tier entry. Its 34 tests pass on this branch and catch all four wrong counts.
  The attached patch does this.

### 2. Most of the two census modules cannot run on this branch

- **Where:** `curve_levels_recount.py` (578 lines) and `curve_levels_replay.py` (853 lines).
- **What the new test uses:** `seed` from the replay module, and `check_history`, `derive`, `_past`, `_kept` and three constants from the recount
  module. Those functions and their helpers are about 100 lines.
- **What does not work:**
  - The capture code refuses the library it ships with. Samples 0 and 84 stop with "width or units" on the old side, because it expects 23
    columns, and with "width overlay" on the new side, because it does not know the exception.
  - The check of the archived census also stops. It demands the recorded coverage and rejection decisions, and 12 of them differ in the archive,
    as X316 already recorded. The two serial smoke parts are not in the archive either.
- **Why this is only minor:** neither path gates anything. The replay file has the same hash as the driver that the census recorded, so
  keeping its bytes has some value as a record.
- **What could go:** the capture, merge and command-line code of both modules, later. If they stay, one sentence at the top of each should say
  that it is the record of a finished census and does not run against this library. I do not ask for a rewrite.

### 3. Two details of the text

- **Not held by a test:** "(third and first treatment levels in data order)" and "You choose and validate your nuisance fits." can be deleted from
  `width_limits` and every new test still passes. The patch adds both to `test_width_limits`.
- **Left out:** the approved text ends "Use the assessment tools to check them." The evidence page says it and the row's limits do not.
- **Smallest fix:** add the sentence to the limits.

## 1. What the branch contains

- Its 22 files are the 13 kept files of commit 7a7542d6, the two census modules, and the common module with its six callers.
  The entry in `tests/docs_map.py` is left out, as the earlier review advised.
- The two census modules, three fixtures, the counting module, the common module and its six callers have the same bytes as 7a7542d6.
- The library differs from 7a7542d6 in docstrings, comments and the added sentences only. No statement of logic differs. The three documentation
  pages carry the same changes.
- The tests differ by the closing of earlier findings 2 to 4 and nothing else.
- `tests/tiers.py` gains one entry. The merge of `main` adds and drops no line of the change.

## 2. The column count and the census code

**My own count.** I read the matrices that the learner receives in six recorded samples, without asking it for its count:

| Visit | Inputs | Fits | Distinct cells | Rank beside the intercept |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 2 | 54 | 8 in each | 7 |
| 2 | 3 | 36 | 16 in each | 15 |
| 3 | 4 | 18 | 32 in each | **31** |

The learner's predictions equal least squares on those cells to 1e-15. The old count of 23 is wrong because it treats the two later covariates as
one block of arm indicators.

**Other studies.** I ran every label of the three property modules under three nuisance settings, the two policy fits, the cross-fitted
scenarios and the necessity control, on `main` and on the branch. That is 83 fits.

| Result | Fits |
| --- | ---: |
| identical in every number, label, reason and width | 74 |
| three-arm fits: 23 becomes 31 at visit 3 | 2 |
| necessity control: 7 becomes 3, which is right for two binary covariates | 1 |
| refused by the library before fitting, the same way on both sides | 6 |

- No estimate, standard error or label differs in any of them. The necessity fit matches no evidence row, and its count is not in the width tables.
- No committed study artifact or manifest is touched. The provenance tests pass. The module hashes in the manifests record the run and
  no test gates them, so they need no change.
- The library never asks for the counts of the assignment and retention models. Those two branches are for diagnosis only.

**The recount.** On all 1,600 archived captures the shipped recount gives the archived report exactly, field by field. The projection matches the
digest of the merge, both historical tables match, and the view comparisons agree on the 206 samples I reran. To get there I counted the 12
differing decisions instead of stopping on them (finding 2).

**The fixtures.** My own rule, written without the library, gives the `amended` column of `g14_cells_v1.csv` on every row. The two minima and their
witness samples are right. So are the text's 443 rows and 63 events (252 event units) for arm 0. The historical control in `g14_views.json.gz` keeps
23 columns on purpose, and the counting module says so.

## 3. The earlier minor findings

| Part removed or changed | Test that fails |
| --- | --- |
| the sentence on 2,000 people | `test_width_limits` |
| the sentence that the exception does not cover an arm's risk | `test_width_limits` |
| the sentence that support does not guarantee coverage | `test_width_limits` |
| the check that the other arm's count is exact | `test_contributors` |
| the ordinary limit moved to .0201 or to .0199 | `test_ordinary_limit`, `test_census` |
| a ratio exactly at the ordinary limit counted as past it | `test_ordinary_limit` |

I also removed or changed 21 other parts of the exception, its text, its stored scope, the two minima, the static count and the census code. Tests catch
18. Of the other three, one is the skipped source in the counter, and one is a single clause of the history check. Both have a second check behind them. The third is the rounding
tolerance on the ordinary limit, which this change does not touch.

## 4. Labels

**Refits.** I refitted 80 recorded samples, all eight exceptions among them, three ways:

| Comparison | Scored difference | Everything else |
| --- | --- | --- |
| `main` to `main` with the corrected count | 72 supported labels are lost | no label moves |
| corrected count, `main` to the branch | the same 72 return; 84, 97, 124, 305, 986, 1364, 1417 and 1585 do not | nothing moves |
| `main` as it is to the branch | the same label on all 80 | no label moves; reasons at visit 3 now say 31 columns |

Estimates, standard errors, intervals, p-values, influence curves and warnings are bit for bit equal in all 80, for every estimate, component and
repeat. Over all 1,600 samples the fixture gives 1,592 and the same eight.

**Neighbours.** With the corrected count on both sides:

| Fit | What gains a label |
| --- | --- |
| arm 2 as reference; two plans only; plans renamed or crossed; horizons without visit 1; equal weights; percentile or BCa bootstrap; band; 3,000 or 7,000 people; levels coded 1 to 3 or as text; 24 or 30 columns | only the visit-3 difference between the third and first level |
| arm 1 as reference; visits 1 and 2 only; 1,200 or 1,700 people; 32 columns | nothing |
| unequal weights; clusters; two or five folds; isotonic; node bounds; four visits; two or four arms; sequentially doubly robust fit; user contrasts | nothing |

The band and the bootstrap records gain nothing. A second plan that names the same arm gains the same label, because it is the same estimate. When the text
levels are reordered, the label follows the order in the data and not the plan's name, as approved.

## 5. The text for users

- Every number and statement in the row's limits and on the three pages agrees with the captures and the approval. The visit-2 numbers in
  `inference.md` agree with the old designs that still apply.
- The page `longitudinal-tmle.md` states the exception inside a general table and does not say that arms 2 and 0 mean the third and first level.
  The page it links to does.
- The documentation check passes with the drafted waivers, and I found each of the six reasons true.

## 6. Checks

| Check | Result |
| --- | --- |
| new test file | 19 pass, 17 seconds, of which the census takes 10 |
| 39 related test files (width, support, tier, provenance, documentation and the point-survival studies) | 3,431 pass; 10 need study files that a lean checkout leaves out, and all 10 pass with them |
| Ruff at the pinned version, check and format | pass |
| mypy at the pinned version, the four changed library files | pass |

## Could not be checked

- The full suite, the interpreter matrix and the documentation build. Only CI runs them.
- The capture code on its original commits. I read it and ran it on this branch only.
- Coverage at 24 to 30 columns or at both limits together. No study fit exists there, and the approval accepts that.

## Recommendation

**Merge.** The patch for findings 1 and 3 is worth taking into the same pull request if it costs no extra round. Otherwise it can follow. The hold can go,
because this review has read the two census modules and the column correction and found no blocker.

## Scripts

`live.py` and `live_cmp.py` (refits), `count_cells.py` and `fixture.py` (own counts), `other_studies.py` and `other_cmp.py` (the other studies),
`neighbours.py` and `neighbours_cmp.py`, `mutants.py` and `column_mutants.py` (removed parts), `replay_head.py` and `recount_archive.py` (census code).

## Follow-up patch

`evidence-review/follow-up.patch` applies to 5b4daa15b65. It closes findings 1 and 3, adds the missing sentence "Use the assessment tools to check them.", and lists the seed root that `curve_levels_replay.py` shares with its study. CI asked for that last entry: the module rebuilds the study's registered draws on purpose. The two census modules keep their bytes, because the census recorded their hashes (finding 2).
