# X333, second part: check of the repeat review of the fix

2026-12-28. The [repeat](independent-part2-repeat.md) read cleverly-tmle `41be5c57` against `1c529006`. A session that wrote neither the change nor either review made this check.

**Result: 0 blockers, 0 majors, 2 minors. Both findings are right. One patch closes them: [part2-repeat.patch](evidence-review/part2-repeat.patch), on `41be5c57`. The hold can go once the branch has the patch unchanged. No further repeat is due.**

| finding | review | check | why |
| --- | --- | --- | --- |
| A log-ratio fold that fails only the rule of the coefficients gets an outcome update without its weakest direction | blocker | minor, confirmed | The estimate moves by .00009 standard errors, the input is built for it, and the parent commit has the same fault. |
| The warning calls nearly collinear columns collinear, and no test reads its new ending | minor | minor, confirmed | Wording. The conclusion, that the fold gives no reliable coefficients, is right. |

## The numerical finding

I ran the review's probe over six spreads of the modifier in one fold, with and without a shift of 1 ([script](evidence-review/part2_repeat_probe.py)).

| spread | slope moved by, before (standard errors) | converged, before | moved by, after | converged, after |
| --- | --- | --- | --- | --- |
| 1e-9 | 9.0e-5 | yes, score −1.1e-3 left | 1.2e-7 | no, last shift 8e-10 |
| 1e-8 | 4.4e-6 | no | 1.7e-8 | yes |
| 1e-7 | 4.7e-8 | no | 3e-9 | yes |
| 1e-6 | 3.1e-9 | no | 6e-14 | yes |
| 1e-4 and 1e-2 | below 1e-14 | yes | the same bits | yes |

Only the first line is silent. There the modifier varies by a billionth of its own level in one fold. The change is the review's one line, `singular=dependent or not identified`. It also ends three false reports of nonconvergence. Folds that pass both rules keep every bit in this probe. The line acts only when a fold's coefficients are already left out of the report.

## The patch

- The one line in `targeting.py`.
- The warning says "are collinear, or nearly so,". The test of the unscaled rule now reads the ending of the warning.
- A new test, `test_a_log_ratio_updates_every_direction_that_its_projection_reads`. It fails without the line.

All 127 tests of `test_projection_fold_rank.py` pass, and ruff and mypy are clean. Over 44 more test modules that use a log ratio, 4,840 tests pass and one fails, because it needs a study file that a lean checkout leaves out.

**Why no further repeat.** The last fix changes an estimate only by these amounts, and only in folds that fail the rule. The check ran the review's own probe on it. Another round would read one line again.

The redundant `or submodel.singular` at `iterative.py:909` can stay or go.
