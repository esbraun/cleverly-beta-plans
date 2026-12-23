# X274 plan review 3

**Verdict: amend then implement.** Plan rev 3 at plans commit `55eefad33e6e`. Code read at `e47f8b36dd80` with the uncommitted
prototype in `/home/user/x274-proto`.

Counts: 0 blockers, 1 major, 0 minors, 0 nits.

This is a repeat review of the four fixes only. All four mechanisms work. The one finding is the wording of the new summary note, which
is false on a fit that the plan tests. No further review is needed after the wording changes.

Each check ran as `/home/user/cleverly-tmle/.venv/bin/python -B <script>` on a scratch copy of the prototype with the `headline` field added as 3.2 describes. The scratch is deleted. Fits use `data(n, treated, seed)` of
[probe/sparse.py](probe/sparse.py), two folds and logistic learners, unless stated.

## The four fixes

| review 2 finding | verdict | note |
| --- | --- | --- |
| 1 (major) which report is the result | resolved in code, finding 1 on the text | the field is right on every fit tried, below |
| 2 (minor) sparse-arm test | resolved | every expected label holds, and each of the four mutations changes a pinned record |
| 3 (minor) uncorrected copies | resolved | sections 1, 7 and 8 agree, and the numbers match review 2 |
| 4 (minor) advice | resolved | the row data gives the right text for every declaring point row |

## Finding

### 1. Major: the note "no study scored it" is false when the result is pooled under fold targeting (3.4)

Section 3.4 has the note say that no study scored the other report, and print on every fit. With `targeting_scheme="fold"` and
`cv_evaluation=False`, the other report is the fold-evaluated one. That is exactly the estimate T04's study scored. 400 treated, seed 3:

```
n     estimate  result, cv_evaluation=True   fold_evaluated report, cv_evaluation=False   variances equal
999   ate       0.16304994164768621          0.16304994164768621                          True
1000  ate       0.1442214094136634           0.1442214094136634                           True
```

The first column reads `supported` at n = 1000, with evidence `('fold-targeted-cvtmle',)`. So the summary would deny evidence that exists,
in the row whose subject is what the evidence covers. This is also one of the two `repeats=3` fits of the "printed" test, so
that test would pin the wrong text. The statement is doubtful for the opposite case too. On the equal-fold T03 fit the pooled report has the same
point as the stacked result, which T02 supports (`psi True`, `T02.binary`).

B1's reason does not have this fault. It speaks only of "the studies behind the result's label", and it is written only where the result had a row.

The note also falls short of B3 in section 1, which promises the label of both reports. "No study scored it" is not a label.

**Fix.** Make the note say only what `headline` establishes, in the summary's own column names (`vocabulary.FOLD_AVERAGED`, `WHOLE_SAMPLE`). For example: "The
result reports the fold-averaged estimate. Its evidence label does not cover the whole-sample estimate, which is experimental in this
report." The mirror text swaps the names. Both sentences hold on a matched fit, on a fit with no row, after a failed score check and over
repeats. Change 3.4 to this, and have the "printed" and "mirror" tests assert the text for both headlines and that neither says "no study".

## Checks with no finding

**`headline`.**
- Construction: `estimates.update(fold_evaluated if self.cv_evaluation else pooled)` (`tmle.py:9501`) and the strata branch, which
  requires `cv_evaluation`, choose the result by the same setting. There is one `CVTargeting(` call. A fit whose folds collapse builds no object.
- Repeats: `_cv_detail` returns the first draw or `replace(first, ...)`, so the field carries over, for the learned-rule mean too.
- Save and load, `repeats=3`: `cv_evaluation=True` gives `fold_evaluated` before and after, and `False` gives `pooled` before and after.
- Failed score check (T04, 20 treated, seed 3): headline `fold_evaluated`, and both the result and the pooled report give the score's reason.
- Label agreement, `repeats=3`: `labels agree True fold_evaluated pooled`. So the "printed" test does need the field and fails when the note is read from labels.
- `to_frame`: the two columns read the two reports by name and need no headline.

**Mirror test.** With T04's row copied to the key `fold_targeted` and `cv_evaluation=False`, the result, the draw and the pooled report read
supported for the ATE. The fold-evaluated report reads experimental, "This is the fold-evaluated report of a fit whose result is the
pooled one." A fixed `fold_evaluated` headline would swap the two labels.

**Sparse-arm test, 20 treated.** Records that change under each mutation:

| mutation | T03, seed 3 | T04, seed 1 | T02, seed 3 |
| --- | --- | --- | --- |
| no carry | ATE and `ey[1]`, draw and matching report: experimental to supported | ATE, draw and matching report: the same | ATE and `ey[1]`, draw: the same |
| no condition on the copy | pooled ATE and `ey[1]` lose B1's reason | the reasons of the pooled ATE and of every copy of `ey[1]` | none |
| neither condition | pooled `ey[0]`: experimental to supported | as the line above | none |
| the ATE's record to every name | `ey[0]`, draw and matching report: supported to experimental | none | `ey[0]`, draw: supported to experimental |

On T01 and T05 with 3 repeats the result and each draw read as the plan states. The `ratio()` on the repeated fit has no duplicate sentence (`ratio dup 0`).
At 400 treated the ATE's draw and matching report read supported on T03 and T04. T04's means stay experimental by A, so that
sentence of the test applies to T04's ATE only.

**Uncorrected copies.** Coverage of a nominal 95% interval that lacks a factor of 1.0046, 1.0206 and 1.038 is 0.9489, 0.9452 and 0.9410.
The three factors in section 1 are review 2's, rounded.

**Advice.** Eight point rows declare targets. `T04`, `T53.stacked.binary` and `T53.stacked.bounded` hold a `difference` only. The five
D10 rows hold `difference`, `risk_ratio` and `odds_ratio`. So "average treatment effect" is right for all eight and the ratio clause for five. `qualify_derived` and
the point branch of `unchecked_derived` both hold `row` where they build the text.

**Whole plan.** No other contradiction between sections. B1, 3.2, 3.3 and the tests agree on which reason each copy keeps. Section 8's difference from X273 matches section 1.

## Rev 4 remediation

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| 1 (major) | adopted | 3.4, 4 | the note uses the text of the review, and both forms are pinned |
