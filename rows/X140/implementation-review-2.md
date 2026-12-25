**Verdict: merge after fixes.** Neither fix changes a result, and neither needs another review.

# X140 implementation review 2

Reviewed commit: cleverly-tmle `a36ce9bc`, diff `952b54d5..a36ce9bc`, against plan rev 7. Scope: the fixes of review 1 and the code they touched. Baseline: `394c8a57` in a temporary worktree, one BLAS thread.

**Counts:** blocker 0, major 0, minor 1, nit 1.

All six findings of review 1 are fixed in the code. No result, refusal or warning differed from the baseline in any whole fit that I ran.

## Verified, no finding

- **Finding 1.** The input of review 1 is refused with the baseline's message, for `rr` and `or`, with and without `patience`. 160 point fits with `penalty=False` (greedy, ordered and lasso; `ate`, `rr` and `or`; binary and continuous outcomes; 12 seeds; one outcome near 1e160) match the baseline bit for bit: selection record, `cv_risk`, estimates, variances, influence curves, propensity, targeted fit, and the text of errors and warnings. 108 completed and 52 were refused by both.
- **Finding 2.** 96 survival fits match the baseline bit for bit in the selection record and the result frame, and in the set of distinct warning texts (4 of them are refused by both). They cover held cells, heavy tails and plain panels, with and without zero weights, n 41, 90 and 400, seeds 13 to 16, and held cells also with `penalty=False`. A further 120 fits under `np.errstate(all="raise")` match too, 35 of them with the same error.
- **`_other_cells`.** Each form is made at most once per pass, and `begin` empties both. Every trial overwrites all scored rows of the arm, so nothing stays from the trial before. The other arm's cells do not change along a path, so even a kept array would hold the right values.
- **Finding 3.** 8,000 Newton runs match the baseline in the bits of `coef`, in `converged` and in warnings: one block and blocks of 7 rows, n 1 to 150, copied and near-singular columns, columns scaled by 1e150 and 1e-160, separated outcomes, all-zero and infinite weights, forced long steps at the first and last iteration, and iteration limits of 1, 2, 3, 5 and 25. The same runs under `over="raise", invalid="raise"` and under `all="raise"` give the same results and errors.
- **The convergence test.** It reads the same `move` and the same new coefficients as the baseline's, and a halving evaluates it again. The sums are skipped only when the loop ends after an accepted step, or when the step is rejected, so nothing reads them later.
- **Finding 4.** I walked every object that a result reaches, array bases included, for the 5 lasso cases of the pinned fits, greedy and learners. The largest array is the `(400, 5)` design. The final step ran in all 5 lasso cases. Without it, the same line copies the selected propensity, so I checked that branch by reading only.
- **Mutations.** Undoing the refusal in either function, `_owned`, the lazy loss cells, or the place of the linear predictor makes the new tests fail. Undoing the skipped sums does not: finding 1 below.
- **Tests run.** 25 tests of `test_survival_ctmle_search_speed.py` (Newton, halved step, held cells, every trial), and all of the search memory, counts, speed, slim-path and cache-retention files (101). All pass. Ruff is clean on the four changed files.
- **Texts.** The `_PathCounts` docstring is right. Plan rev 7 moves no limit in section 5; it changes only the baseline and the `cv_risk` tolerance.

## Findings

### 1. Minor: no test fails when the skipped sums of finding 3 are computed again

`tests/unit/test_survival_ctmle_search_speed.py:149`, for `src/cleverly/longitudinal/collaborative.py:768`.

Finding 3 had two parts: the linear predictor, and the score and information of a rejected or last step. The halved-step test covers the first part alone. With `sums="all"` in place of the expression in `_newton_passes`, or with `sums="finite"` for the last step, the 25 tests above still pass. The skip does matter: with `sums="all"`, 3 of my 8,000 runs raise an underflow under `np.errstate(all="raise")` that the baseline and the shipped code do not. The remediation row therefore names a check that covers half of the fix.

**Smallest fix:** in the halved-step test, wrap `module._sweep`, record the `sums` argument and the returned deviance of each call, and assert that the last call has `"none"` and each other step has `"finite"`. Do the same for a fit stopped at `_GLM_MAX_ITER`.

### 2. Nit: two sentences claim slightly more than the code does

`src/cleverly/longitudinal/collaborative.py:810` ("So no step warns about a sum that no step uses") and plan section 3, B3 ("a rejected or last step makes no score and information, so no step raises or warns about a sum that today's code does not make").

A rejected step does make the sums of the blocks before the first one that is not finite. The remediation table says this correctly. Direct call: blocks of 2 rows, `x = [[1, -1], [1, -1], [1, 1e306], [1, 1e306]]`, `coef = (0, 707.2018)`, target 0, weights 0.3, `sums="finite"`, under `np.errstate(all="raise")`. `_sweep` raises an underflow and the baseline's deviance pass does not. I found no whole fit that does this, and default NumPy settings ignore underflow.

**Smallest fix:** say in both places that a rejected step makes the sums only of the blocks read before its deviance stops being finite, and drop "no step". No code change is needed.

## Remediation

Fixed at cleverly-tmle `6ec8c3c8`. The halved-step test and a new test at the iteration limit assert which sums each step asks for. They showed that a step whose deviance overflows only when it is doubled still made its sums; it no longer does. Both sentences now say that a rejected step stops at the first block that shows it. All 37 tests of the file pass.
