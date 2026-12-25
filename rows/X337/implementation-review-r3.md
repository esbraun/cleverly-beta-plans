# X337 implementation review, third round

**Verdict: merge after fixes.** R1 and R3 are fixed. R2 is fixed for the input that raised it. The new exemption for an arm with one outcome value opens a second route to a `supported` interval that is far too narrow.

Reviewed: `git diff 7f8fc769 3113d450`, against the second review and its Remediation table.

| severity | count |
| --- | --- |
| blocker | 1 |
| major | 0 |
| minor | 3 |
| nit | 0 |

## Verified, no finding

- **R1, interval kept.** The joined answer of the folds withholds an arm that one fold leaves open. Pooling the folds again fails `test_an_arm_that_one_fold_cannot_solve_is_withheld`. Strata with `targeting_scheme="fold"` are refused, so that combination needs no rule. When the columns are not the parameters, one open column withholds all of them. `cv_evaluation=True` keeps its carry.
- **R2, first input.** A stratified fit with an empty cell reads experimental with the new sentence, pooled and with `cv_evaluation=True`. Removing the condition fails both cases of the new test.
- **R2, other routes.** Repeated fits, C-TMLE, the controlled direct effect, and a stratified ATT of a cost read experimental for a separate reason: no registered row matches them. In the runs I made, the separation condition added nothing there. The truncation sweep of the stratified fit passes the fit's conditions, and its rows read experimental. The omitted-variable and ratio replays pass the conditions too (code read).
- **Exemption, yes/no outcome.** With arm 0 constant, `ey[0]`, `att` and `atc` take `constant_arm_cell_plugin`, and `ey[1]` stays `supported`. Rows of zero weight and rows without an observed outcome are left out of `constant_arm_rows` (code read). Removing either half of the exemption fails `test_a_constant_arm_cell_is_left_to_its_status`.
- **R3.** The dose tests take the floor of `resolve_dose_floor`, as `fit` does. The controls remove both checks and still assert a definite status. The RM19 diagnostic passes .9995 to the fit, which is the value of its transcription. The restricted-mean case still pins the full old sentence and asks for the new one. I ran 28 tests of the constant-cell, dose and score-label files, and `test_outcome_floor_witnesses.py` with `test_score_label.py` (36). All pass.

## Blocker

### T1. The effect among the treated keeps a `supported` interval beside a cost arm that is all zero

`src/cleverly/estimators/_outcome_floor.py:129` (`constant=constant_arm_rows(...)`), used at `src/cleverly/utils/bounds.py:294`. The same assumption is in `src/cleverly/estimators/tmle.py:1551-1553`.

The exemption drops the few-event flag of an arm with one outcome value, because "every estimate that reads such an arm takes `constant_arm_cell_plugin`". That is true for a yes/no outcome. For a continuous outcome the constant-cell check runs only when the solve has no finite solution (`tmle.py:11287`). The ATT and ATC use one column over both arms, so the other arm gives them a solution. Nothing withholds them, and the exemption now removes the only label they had.

- Input: 2,000 rows, a cost in arm 1, zero cost for all of arm 0, `estimands=("att",)`, `LinearRegression` for the outcome, default folds, `q_bounds=(0, 3000)`. `att` reads `influence_curve` and `supported` (row T02.continuous). `atc` does the same. So does `att` when it is asked for with `ate`. Without the exemption all of them read experimental, from the few-event sentence.
- Size of the error: 954 draws of n = 1,000 with `estimands=("att",)`. Treated costs are common and small (mean 5). Control costs are rare (probability .002) and large (mean 1,000), so the true control mean is 2 and the true ATT is 3.

| draws | number | coverage | mean SE | mean estimate | label |
| --- | --- | --- | --- | --- | --- |
| arm 0 has a cost | 599 | .903 | 2.62 | 1.82 | experimental in 586 |
| arm 0 is all zero | 355 | .000 | 0.32 | 5.03 | `supported`, all 355 |

The label is upside down: one cost in arm 0 reads experimental, and none reads `supported`.

These sentences are false for this case: `point-treatment-tmle.md`, "no estimate that averages those rows keeps an interval" and "its status already withholds"; the docstrings of `FloorSource.constant`, of `withheld` in `resolve_outcome_floor` and of `_separated_outside_constant_arms`.

Smallest fix: exempt an arm only where its status does withhold. In `floor_source`, pass `constant` only when `data.family == "binomial"`, or when `group == "mean"` and the arm's one value is an end of the range. A constant value inside the range has a solution, so its mean is not withheld either. In `_separated_outside_constant_arms`, exempt only when no estimate that reads the arm keeps its interval. Test `att` with the first input above, alone and with `ate`. The other choice is to run the constant-cell check on every bounded continuous outcome. It withholds the ATT and makes the sentences true, but it is a wider change.

## Minors

- **t1. An arm loses its interval because of folds that hold none of its rows.** `tmle.py:12051`, through `open_ = scale == 0.0` in `separated_columns` (`fluctuation/_score.py`). Input: 1,500 rows, three arms, `targeting_scheme="fold"`, 20 folds over 50 clusters, arm 2 present in half of the clusters, and one event in arm 0. Every fold that holds arm 2 solves it. `ey[2]` still reads `separated_score_plugin`, because a fold without arm 2 also fails to solve arm 0, and the zero column of arm 2 then counts as open. With events in arm 0, the same design keeps `ey[2]`. The error is on the safe side. Fix: count a column in a fold only when a scored row of that fold has a nonzero entry in it, in `_unsolved_codes` and in `joined_separation`.
- **t2. The longitudinal condition has no test.** `longitudinal/estimator.py:6578`. Replacing `with_separation_condition` there by the identity fails no test in `test_outcome_floor_witnesses.py` or `test_score_label.py`. The existing working-model test sets the flag, but its fit matches no registered row, so the condition adds nothing. Fix: test the flag with a matched classification, or say in the comment that no registered working-model row can reach it, if that is so.
- **t3. The release note is too broad.** `pr-body.md`: "other estimates of that fit read experimental". When the only separated rows are an arm with one outcome value, the other arm stays `supported`, by the choice stated on the page. Add "unless the cause is a treatment group with one outcome value".

## Not checked

- The registered study, the screen and the support-row labels, as the brief says.
- Two-phase and case-control fits were read and not run. Both call the same label function on the final fit.
- A stratified DR-TMLE was not run to the end; my call lacked a required learner. Its label goes through the same function.
- The RM19 and tile tests were read and not run.

## Remediation

Fixed on cleverly-tmle `claude/project-thread-mf2t03` at `759b5935`.

| finding | answer | what changed |
| --- | --- | --- |
| T1 | adopted, the smallest fix | An arm with one outcome value is exempt for a yes/no outcome only, in the few-event flag and in the separation condition. The cost input is a test, for `att` alone and with `ate` and `atc`. The page and the docstrings say it |
| t1 | adopted | A column that is zero on every scored row of a fold does not count as open there. Tested on `separated_columns` |
| t2 | adopted | The working-model test passes its fit through the label step with a registered row |
| t3 | adopted | The release note names the exemption |

Reviews of this kind stop here. The blocker took the review's own fix, which gives back the label the fit had one commit earlier, and it has a test. The independent review reads the whole change next.

Open question outside this row: the interval of `att` or `atc` for a cost, when one arm costs nothing, is far too short on main too (coverage 0 in the 355 draws above). This row labels it experimental. Withholding it needs the constant-cell check to run on every bounded cost.
