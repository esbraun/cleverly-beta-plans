# X333 independent review, first part, repeat: check

Checked 2026-12-28 at cleverly-tmle 99c12bd2. The [report](independent-review-repeat.md) read the fix of finding 2 and has one finding. It is right. **After the check: 0 blockers, 1 major. The hold stays until the three-line fix is on the branch.**

| finding | reported | checked | closed by |
| --- | --- | --- | --- |
| a stratum whose own model is refused no longer counts as a lost working model | blocker | major | `evidence-review/stratum_count.patch` |

**Reproduced.** With the report's example (300 rows, two strata, an additive model, V of 100 or 101 in one stratum and 120 or 121.4 in the other), 42 of 60 replicates fail. At 99c12bd2 18 of them count and the interval [4.29, 6.12] shows. At 7a19cda9 all 42 counted.

**Cause.** `_estimates_for` cuts the model to the rows of `index` for two callers: the report of one fold, and the estimates of one stratum. The fix of finding 2 turned the refusal into an uncounted error for both. A stratum's own rows have to identify its model, so there the replicate did lose it.

**Severity.** Major. It is a step back from the commit before, and it shows an interval that the rule withholds. It needs a stratum that passes the scaled rank check and fails the model's unscaled one: a feature with a few differing rows, far from 0 against its spread. With a feature coded 0 and 1 the scaled check catches the loss, and it counts. The label and the numbers of the fit itself do not change.

**Fix.** Raise the counted error again when `cell_rows` is given, which only the stratum call does together with `index`. Run here:

| fit | failed | counted at 99c12bd2 | counted with the patch |
| --- | --- | --- | --- |
| the report's strata, additive model | 42 | 18 | 42, interval and contrast withheld |
| finding 2's folds, additive model | 34 | 0 | 0, interval (4.688, 4.974) |

The patch adds one test, which fails without the three lines. All 53 tests of `test_projection_fold_rank.py` pass, and ruff and mypy pass.

**After this.** The patch was written and run in this check. If it goes in unchanged, no further review is due, and the hold is cleared once the new head has been read against it.

The report found nothing on the other points: a fold's own report no longer counts on any route it tried, the example of finding 1 still counts 37 of 37, and the three new tests each fail without their part.
