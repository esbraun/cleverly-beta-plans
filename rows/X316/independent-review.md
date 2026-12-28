# X316 independent review of the finished G14 change

Reviewed 2026-12-28: cleverly-tmle `codex/x316-g14` @ 7a7542d6ce9e, one commit on 42b6aabcc3b, against
[the corrected amendment](g14-amendment.md), [its review](g14-review.md) and
[Eric's decision](g14-decision.md#erics-answers-2026-12-27). The reviewer wrote none of the change.

**Verdict: the G14 change is right, but its branch must not be merged.** The change does what Eric
allowed and no more. A pull request from the branch would also put 63 earlier commits on `main`, and
only the row's own sessions have reviewed those.

**1 blocker (on the branch, not on the change) · 0 majors · 4 minors.** The hold stays.

## The six questions

| Question | Answer |
| --- | --- |
| 1. Can only one contrast regain a label? | Yes: the visit-3 difference between arms 2 and 0, in either direction. |
| 2. Are the six earlier findings closed? | Yes, all six. Finding 2 below is about how part of the text reached users. |
| 3. Do exactly 1,592 of 1,600 fits regain it? | Yes, and no other label, number or warning moves. |
| 4. Does a test fail when each part is removed? | For all but two parts that matter (findings 2 and 3). |
| 5. Does the hold line permit the merge? | No. It allows the implementation only. |
| 6. What would a pull request from the branch hold? | 67 commits in 61 files. Only the last one now has a review from outside the row (finding 1). |

## Blocker

### 1. The branch carries 63 commits that this review does not cover

- **Where:** `origin/main..7a7542d6` has 67 commits: the G14 change, 63 earlier X316 commits and 3 merges of
  `main`. The branch is 344 commits behind `main`.
- **What they contain:**
  - eight primary study modules for new arm-risk studies (`canonical_curve_levels_*.py`), with their pilot
    and property code. None has run or is registered;
  - the replay, recount and recovery code of the width census;
  - new public text about the G51 survival rows, in `_support_rows.py` and seven documentation files. It changes no label;
  - a corrected column count in the learners of the survival studies.
- **What was reviewed:** the row's review files name or span all 63. Those reviews came from the row, and most
  were read-only. Eric asked on 2026-12-24 for a review of the row's change from outside the row before it
  merges ([row.md](row.md)). Also, a row's pull request waits until its Python studies pass and
  are committed ([rules](../../guide/rules.md#branches-pull-requests-and-merges)), and these studies are on hold.
- **It would also fail CI:**
  - `test_documentation_prose.py` fails on three paragraphs, in `theorem.md`, `survival-dr-tmle.md` and
    `survival-fitting.md`. It fails the same way at 42b6aabc, so the G14 change did not cause it.
  - Merging `main` conflicts in `_support_rows.py`, `survival-dr-tmle.md` and `survival-fitting.md`. `main` has since
    split the support rows into `_support_families/`, so the G51 text has to move to `_survival.py`. Taking
    `main`'s side drops it, and four tests in `test_survival_guard_support.py` then fail.
- **Smallest fix:** open a pull request with only the G14 change, as [below](#a-pull-request-with-only-the-g14-change). The other
  route is a review of the 63 commits from outside the row, after the held studies are finished or taken out.

## Minor findings

### 2. Users do not see all of the approved text, and no test holds it

- **Where:** `_studied_widths.py`, `width_limits`, which writes the limits of the `G14.three_arm` row.
- **What is missing:** three statements of the approved wording. The study used samples of 2,000 people. The exception does not
  cover either arm's risk alone. Support does not guarantee coverage on the user's data. The evidence page states the second.
- **What no test sees:** with the new text removed, the row falls back to the old general sentence, and the
  new test file and six related test files still pass.
- **Smallest fix:** add the three statements, and assert the main sentences in `test_g14_width.py`.

### 3. One check on the other arm's regression has no failing test

- **Where:** `longitudinal/estimator.py`, `_FitWidths.scope`, `not n.lower_bound`.
- **Witness:** arm 2 past the ordinary limit with 31 columns, 400 rows and 200 event units, and arm 0 inside it at
  5,000 of each, with arm 0's column count marked as only a lower bound. The code refuses. Without the check it answers, and every test passes.
- **Reach:** I know of no real fit that gets there, because both arms use the same learner.
- **Smallest fix:** add this case to `test_contributors`.

### 4. Two boundary tests that the amendment lists are absent

- **Where:** the amendment asks for the ordinary limit at 1,549 and 1,550 rows, and at 387 and 388 events, for 31
  columns. `test_g14_width.py` has neither pair.
- **Smallest fix:** add them. The change does not touch the ordinary limit, so nothing suggests a fault.

### 5. The row's `progress.md` is out of date

- **Where:** "Current state" and "Next" still say to write the amendment, and name only `codex/x316-risks`.
- **Smallest fix:** name `codex/x316-g14` @ 7a7542d6ce9e and the next step of this review.

## What was checked

**The recount.** I applied my own version of the rule to the 1,600 raw captures of the census (plans
`dd68127d`), without the library:

| Rule | Supported | Not supported |
| --- | ---: | --- |
| Old limits, corrected column count | 0 | all 1,600 |
| With the exception | 1,592 | 84, 97, 124, 305, 986, 1364, 1417, 1585 |

The label equals the one before the column correction on every fit, in the report and in the repeat. The
committed fixture matches the captures on every regression read of every fit. All 6,400 visit-3 reads of arms 0 and 2 have 31 columns.

**Real refits.** I refitted all 1,600 recorded samples with the library before and after the commit. The same 1,592 fits
gain the label and the same eight do not. Across all 15 estimates of each fit, no estimate, standard error, interval,
p-value or warning changes. No other estimate changes its label, reason or evidence.

**Other kinds of fit.** I ran 16 fits, the first recorded sample as it stands among them, before and after the commit:

| Fit | New label |
| --- | --- |
| arm 0 or arm 2 as reference, arms in another order, 4,000 or 7,000 people | only the visit-3 difference between arms 2 and 0 |
| with a simultaneous band, or with percentile or BCa bootstrap | the same one; the band and the bootstrap records gain none |
| 99% interval | the same one, as the amendment's review said |
| arm 1 as reference, 1,200 or 1,700 people, isotonic, two folds, weights, clusters | none |

Three further attempts were refused by the library before fitting, so they show nothing.

**Removed parts.** I took out 56 parts of the library change one at a time. The new tests catch 43.

- One survivor, the integer check on the columns, was a weak removal of mine. Taken out whole, it is caught.
- Two are findings 2 and 3.
- Ten are second copies of a check that another line still makes: the row, the target's visit, two arms,
  the horizon, the cause (twice), the plan name, finite units, the visit of the plan, and the bootstrap record.

Of eight parts of the counting code and its two tables, six are caught. The other two have a backstop: the duplicate
check, and the fixture's pinned hash. An unchanged copy passes, so the failures come from the removals.

**The six earlier findings.**

| Finding | Closed by |
| --- | --- |
| 1. No narrower width was tested | the corrected sentences, in the row's limits and on the evidence page |
| 2. The missing-mate rule | the check runs once, before filtering, and is stored; the 7,000-person fit, its saved copy and its replay agree |
| 3. Wrong count | 28,800 in the amendment |
| 4. The limits were built to give 1,592 | "The limits were set so that all but eight of the 1,600 fits qualify", in both places |
| 5. Earlier visits and arm numbers | both sentences, with the visit-2 numbers in `inference.md` |
| 6. Withdrawal after release | the sentence in the amendment, and refits of IDs 0 and 124 |

**Test runs.** Ruff and mypy pass. Of 10,457 related tests, 10,452 pass. Four of the five failures needed study files that a lean
checkout leaves out, and pass with them. The fifth is the documentation test of finding 1.

## A pull request with only the G14 change

I tried this on `main` @ 581e1a3a, and nothing was pushed. It takes:

- the commit 7a7542d6, with only the `g14_width` entry kept in `tests/tiers.py` and `main`'s `tests/docs_map.py`;
- `curve_levels_recount.py` and `curve_levels_replay.py`, which the new test imports;
- the corrected column count, in `point_survival_common.py` and the six study modules that call it.

**The corrected count has to ship with the exception.** `main` still counts 23 columns where the study's
learner fits 31, so on `main` the study's fits keep their label on a wrong count. The new live tests
call the corrected learner, so they fail without it.

The new test file and the related width, support and documentation tests pass on that tree. CI has not run on it. `docs_impact`
asks for an update or a waiver on six pages. The two census modules and the corrected count had only
the row's own reviews, so the check of that pull request must read them.

**The hold.** The `row-hold` check fails every X316 pull request while the line exists, and deleting the line would
also release the launches and G51 work that it stops. I recommend a row of its own for the G14 pull request. X316 then keeps its hold.

## Could not be checked

- Coverage at 24 to 30 columns, at both limits together, or for arm 0 near them. No fit exists. Eric's decision accepts this.
- The full test suite, which only CI runs. No CI run exists for this commit.
- The 63 earlier commits. I read what they contain and which reviews name them, not their code.

## Scripts

In [change-review](change-review/): `recount.py` (captures), `live.py` and `cmp.py` (refits), `probes.py` (other kinds of
fit), `mutants.py` (removed parts) and `witness.py` (finding 3).
