# X274 plan review

**Verdict: amend then implement.** Plan rev 1 at plans commit `812090dd8f41`. Code read at `e47f8b36dd80` (X239), at its
prototype `/home/user/x274-proto`, and at main `ba22c730`.

Counts: 0 blockers, 3 majors, 5 minors, 0 nits.

Part A is right as written. Part B is right for the report that is not the result, but it leaves one false `supported` label on the
report it calls "matching", its label reaches no printed surface, and two of the planned tests cannot fail.

Every command used `/home/user/cleverly-tmle/.venv/bin/python -B` with the worktree root and its `src` on the path, and
`cleverly.__file__` asserted (pytest: `PYTHONPATH=<worktree>/src`). The review scripts were scratch and are deleted. Each finding
gives the fit, so it can be rebuilt.

## Verified claims

| plan claim | result | how |
| --- | --- | --- |
| Anchors `_support_rows.py:456-464` and `:142`, `_support.py:3286`, `:5303` and `:5319`, `few_cluster_fold_variance.py:542`, `fold_evaluated_cvtmle.py:36`, `point-treatment-tmle.md:320`, `reading-output.md:341` | all correct | `git show HEAD:<file> \| sed -n <line>p` |
| The study scores the ATE only, in the primary and in all 12 generated cells (the 2 `root_n_rate` rows are derived from them) | correct | `replicates.parquet` holds `estimand` = `ate` only. `declared_cells()` gives `estimand="ate"` for all 12 |
| Two equal folds | correct | `N_FOLDS = 2`, and every cell n (500, 700, 1,000, 2,000, 8,000) is even |
| `primary/binary/ate` and `interval_calibration/correctly_specified` passed | correct | `performance-tests.csv` coverage 0.958125, passed. `properties.csv` reads 14 of 14 passed |
| On main both means read supported by T04 in every spelling, and `rr` raises X61 | reproduced | `requests.py /home/user/cleverly-tmle` |
| n = 999: pooled 0.0180001449 and result 0.0180503998 (fold). Pooled 0.0113773143 and result 0.0113277927 (T03) | reproduced | `reports.py /home/user/cleverly-tmle` |
| The standard errors differ at equal folds | reproduced | n = 1,000, ATE: 0.0309678521 pooled, 0.0309377692 fold-evaluated |
| Nothing numeric moves | reproduced | points and intervals of the headline are hex-identical on main and the prototype |
| The prototype passes the listed modules except one test | reproduced, and it holds with the limit of part C, which the prototype omits | with a pytest plugin that adds the limit: `test_support_rows.py` 686 passed. A second group of 8 modules: 652 passed, with only `test_the_reports_of_a_cross_validated_fit` failing. The score, status, label, surface and repeat modules: 620 passed. The learned-rule, key, citation and disposition modules: 436 passed |
| `stamped` is the only stamp of the two reports | correct | `grep "\.stamped("`: `tmle.py:1409` and `:9599` only |
| No code reads the labels of the two reports for a decision | correct | the `cv_tmle` and `cv_targeting` readers are `omitted_variable.py:1760` (presence only) and `cv_summary` (finding 2) |

## Findings

### 1. Major: the "matching" report reads supported where the result is experimental

Section 1.B says "The report that matches the result keeps its row's label", and section 4 pins it. The two do not match. The result
gets the arm leverage correction and the sparse-arm status in `_with_leverage`, which runs after the last `stamped` call and
changes `result.estimates` only (`tmle.py:5107-5110`, `:5169-5182`). `cv_targeting.fold_evaluated` keeps the uncorrected standard
error, the `influence_curve` status and the row's label.

Prototype, n = 1,000, two folds, logistic learners, 20 treated rows, seed 3, ATE:

```
fold    head     sparse_arm_plugin  experimental  se 0.09885  [-0.0171, 0.3972]
fold    fold_ev  influence_curve    supported     se 0.09407  [ 0.0057, 0.3744]   Row T04
pooled  head     sparse_arm_plugin  experimental  se 0.10835  [-0.0470, 0.4075]
pooled  fold_ev  influence_curve    supported     se 0.10303  [-0.0217, 0.3822]   Row T03.binary
```

So one fit withdraws its support for the ATE and also publishes a narrower interval for the same point as supported by T04. In the
first case that interval excludes zero and the result's does not. This is the defect B exists to remove, on the object B edits, and
the planned test would fix it in place. It is not a blocker, because it predates the row and the headline label is right.

**Fix.** After `_with_leverage`, carry the result's support record to the matching report for each name whose result is
experimental. Change `support` only: `CVTargeting.inference` raises on a mix of statuses. State in 1.B that the matching report has
the result's point and not its leverage factor. Add a sparse-arm test on T03 and T04 that asserts the result is experimental and
then that the report is too. Its mutation is to remove the carry.

### 2. Major: the label of part B is not shown on any printed surface

Section 6 says that where a label is shown it is the estimate's own record. That is false for this object. `cv_summary` prints a
`whole-sample` point and standard error, and takes its label notes from `report.fold_evaluated` alone (`_method_summary.py:1094-1097`).
`CVTargeting.to_frame()` has no support column. On the prototype at n = 999, `cv_targeting.summary()` prints the pooled ATE and
one label note, "cleverly marks ey[0], ey[1] experimental". A reader concludes that the pooled ATE is supported.

**Fix.** Add a note to `cv_summary` that names the report that is not the result and says that it is experimental. Add a support
column for each report to `to_frame()`. Pin both, and update the summary fixture built at
`tests/unit/summary_fixtures/point_methods.py:220-231`. Correct section 6, and add `docs/technical-reference/inference.md:871`, which
lists the frame's columns, to section 7.

### 3. Major: two planned tests cannot fail for the rule they name

- **`repeats=3` surface.** No row covers a repeated T03 or T04 fit. On main and on the prototype every label of the T04 fit is
  `('experimental', None)`, including the ATE and the first draw, so the test passes with `targets=None` and with the helper
  disabled. The repeated T03 fit has no row either.
- **Score restamp.** "The pooled report never returns to supported" holds without part B, because a failed score check makes every
  estimate experimental. With `max_iter=0`, the pooled record equals the result's record with the helper active and with the helper
  replaced by the identity. The stated mutation, applying the rule outside `stamped`, therefore passes.

**Fix.** For repeats, assert the pooled report of `T38.split_mean`, the one registered fold-evaluated row with `repeated`. First
assert that its result reads supported. To test an arm rule under repeats, patch a row in, as X239's
`test_each_draw_of_a_repeated_fit_and_its_ratio` does with a declaring row. For the restamp, call `detail.stamped(...)` again with the
fit's passing classification and require the pooled report to stay experimental. Moving the rule out of `stamped` fails that. Keep
the failed-score case only as a check of the reason.

### 4. Minor: one planned equality is false on T03

Section 4 requires the pooled ATE to equal the `cv_evaluation=False` result's point "on T03 and T04". It holds on T04 (0.0180001449
for both). On T03 at n = 999 the values are 0.0113773143 and 0.0112786406 (`reports.py`). `cv_evaluation=True` with pooled targeting
minimises a fold-reweighted loss, so the fluctuation differs at unequal folds, as the `CVTargeting` docstring says.
**Fix.** Assert the equality on T04 only. On T03 assert that the three points differ, and say so in section 2.

### 5. Minor: the reason for not gating on the fold count is incomplete

"Fold count changes the nuisance training share" describes pooled targeting. With `targeting_scheme="fold"` it also sets the rows of
each fluctuation, n/V, so the summed second-order cost of V separate updates grows with V. The default is `n_folds=10`
(`tmle.py:2045`), so an ordinary T04 fit is outside the measured setting. Not gating is still right: the estimand and the variance rule
do not change, V is fixed in the theory, and other rows state the count as a limit (`T38.split_mean`, T40). A probe on the study's
binary law at n = 500 found no failure for the ATE:

```
V=2   reps=1000  bias 0.0020  sd 0.0449  se 0.0430  coverage 0.9400 (MC SE 0.0069)
V=20  reps=373   bias 0.0044  sd 0.0426  se 0.0407  coverage 0.9437 (MC SE 0.0113)
```

The probe is small and is no evidence for a claim. **Fix.** Say in the limit that the key does not hold the fold count, that more folds
leave fewer rows for each fold's update, and that only two folds were measured.

### 6. Minor: the plot statement is wrong

Section 6 says a plot of the arm means "will mark them experimental". `result.plot()` on the prototype draws `ey[0]` and `ey[1]` with no
mark in its text. In `src/cleverly/plotting`, only `_zipper.py` and `_sensitivity.py` read the label. **Fix.** Say that the forest plot
does not show labels and that the summary and the frame do. No plot change is needed in this row.

### 7. Minor: a T04 contrast advises a request that is refused

On T04, `result.contrast(...)` now ends with X239's sentence "Request the average treatment effect or a ratio by name to read its own
evidence." A ratio on this fit raises the X61 refusal. **Fix.** Offer only the comparisons the row declares, or drop the ratio when the
row declares none. Pin the text on T04.

### 8. Minor: evidence and documentation gaps

- `requests.py` asks for `ey1` and `ey0`, but the fit reports `ey[1]` and `ey[0]`, so its `contrast` and `ratio` lines are `KeyError`s
  and do not support the last sentence of Confirmation 1. The sentence is true: with the right names both read experimental on main
  ("Row T04 licenses no derived estimate"). Correct the probe.
- Section 7 omits `docs/user-guide/methods-learners.md:1182-1192`, the page that introduces `targeting_scheme="fold"` and
  `fold_evaluation=True`. One sentence there should say that the pair has evidence for the difference only.
- `point-treatment-tmle.md:320` is headed "Which composite estimates a study scored". T04 is not a composite fit, so the heading and
  its anchor need a wider name, not only the sentence on in-sample fits.

## Checks with no finding

- **Theory.** The estimand, the curves, the variance of the difference, the reversal rule and the equal-mass statement are right. No
  new remainder arises.
- **Scope of A.** The headline, `save` and `load`, `retarget`, the truncation curve, a bootstrap fit, `ratio()`, `contrast()` and the
  simultaneous band were run on the prototype. No arm mean reads supported, and the ATE keeps its label on the headline, load,
  retarget and bootstrap surfaces.
- **No study of the arm means.** Declining it is right. The acceptance asks for matching evidence for a supported arm, and none is
  claimed. The two means at V = 2 covered 0.9450 and 0.9660 in the probe of finding 5, which gives no sign of a hidden defect.
- **Scope of B.** `registered_rows()` lists 34 point rows with a fold-evaluated splitting. All use the exact names `fold_evaluated` or
  `fold_targeted_evaluated`, and only `T38.split_mean` adds `repeated`. No registered study scores the pooled report of such a fit:
  `few_cluster_fold_variance.py:542` uses its variance around the fold-evaluated point. Incremental tilts under either setting, and
  strata under fold targeting, have no row.
- **Studies.** None is affected.
- **Nuisance standard.** No label or gate in the plan reads a learner.

## Answer to section 9

Keep B on every fold-evaluated row. The pooled report is a different estimator on each of them, no study scored it there, and a
T04-only branch would leave the same false label on T03 and the learned-rule rows. At equal fold mass the pooled report on T03
has the stacked estimator's point, which T02 supports, but a user who wants that evidence can fit `cv_evaluation=False` and read
T02's own label. Findings 1 and 2 must be fixed for B to do what it says.

## Rev 2 remediation

All eight findings are adopted.

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| 1 (major) | adopted, and widened | 0, 1 (B2), 3.3, 4 | `probe/sparse.py` shows the same false label on `repeats[r].estimates` of T01, T02, T03 and T05. One carry after the leverage correction covers both places |
| 2 (major) | adopted | 1 (B3), 3.4, 4, 6, 7 | a note in the summary, two columns in the frame |
| 3 (major) | adopted | 4 | repeats use a patched row and `T38.split_mean`. The restamp uses the passing classification |
| 4 (minor) | adopted | 2, 4 | the equality is asserted on T04 only |
| 5 (minor) | adopted | 1 | the limit names the rows of each update |
| 6 (minor) | adopted | 6 | the forest plot marks no label |
| 7 (minor) | adopted | 1, 4 | the shared advice text no longer offers a ratio that the fit refuses |
| 8 (minor) | adopted | 7, probe | the probe uses the reported names, and two pages joined the list |
