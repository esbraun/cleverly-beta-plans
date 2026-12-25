**Verdict: needs another review**, limited to the fixes of findings 1 to 4.

# X140 implementation review

Reviewed commit: cleverly-tmle `952b54d5`, diff `394c8a57...952b54d5`, against plan rev 6. Compared with `eccc61e2` (main) and `394c8a57` (main plus X137) in a temporary worktree, one BLAS thread unless stated.

**Counts:** blocker 2, major 3, minor 0, nit 1.

In every fit that completed both ways, the selection, the estimates and the intervals did not move against `394c8a57`. The findings are a refusal that is gone, warnings and errors that are new, memory that stays after a lasso fit, and the baseline of the acceptance runs.

## Verified, no finding

- **Survival fits.** 70 random designs (n 80 to 350, T 2 to 12, weights with zeros, copies, two outer folds, `max_iter` 1, 3 and 100, `penalty=False`, `g_bounds=(1e-5, 1)`): every field of every `SurvivalSelection` and the result frame equal `394c8a57` bit for bit. The few designs that were refused gave the same error.
- **Point fits.** The 27 pinned cases, and 80 random fits of greedy, ordered, lasso, learners, patience and outcome-adaptive with and without weights, equal `394c8a57` bit for bit, except `cv_risk` in 7 fits, by at most 1.5e-16 relative. The plan allows that.
- **Question (a), trial against position.** 5,260 further trials in 35 whole fits, on designs of mine: T up to 19, row blocks of 7 and 64, Fortran-ordered covariates, weights with a log SD of 6, `g_bounds` down to 1e-9. 190 took the fallback, 2,813 hit the iteration limit and 1,134 had clipped cells. No risk, clip count, `n_iter` or `converged` differed. Competing causes and three treatment levels are refused before the search.
- **Sums over nodes (rev 6).** True. With one cause, no node bound and no trim, a trial's solve takes `_closed_scale`, and its other steps over nodes are `cumsum` and `cumprod`. The one grouped sum over nodes, the loop of `_score_block`, needs three causes, a bounded node or a trimmed weight, and none reaches this search. `source_penalty` already read only the nodes up to t.
- **Rows that can score.** Reading them at the first node is right: `event_indicators` gives a risk set that never grows.
- **Question (b).** The search equals one scored by `position()` throughout, and the rescoring after a wrong best trial works.
- **Other CPUs.** The survival speed and retention tests pass with NumPy's AVX-512 code off and OpenBLAS set to Haswell, and with AVX2 off as well and OpenBLAS set to Prescott. The speed tests also pass at 4 BLAS threads.
- **Row designs, path length, final step, cache eviction, pooled penalty, ties and non-finite scores in an indexed pass:** no finding. `candidates=` refuses a repeated set, so dropping its cache entry is safe.
- **Tests run:** the changed and named unit test files, `test_ctmle.py`, `test_simulated_confounding.py`, and the witness, replay and design tests of `ctmle-sequences`. All pass. Ruff and mypy are clean on the changed source.
- **Mutations of mine.** Counting zero-weight rows in the separation check, and leaving the last all-censored node unheld in `retention_at`, both fail a test. Dropping `fit.active[column]` in `retention_at` fails none. The risk sets are nested, so I found no valid input that aliases a node indicator, and the guard is only defensive.

## Findings

### 1. Blocker: `penalty=False` no longer refuses a ratio target it cannot form

`src/cleverly/estimators/ctmle.py:5439` (`cross_validate`) and `:5532` (`_cross_validate_patient`).

The baseline computed the influence curve of every fold candidate and left it out of the risk when `penalty=False`. That call also refuses a log ratio with a mean outside its range. The new code skips the call, so the refusal is gone.

Input: `rng = default_rng(8)`, n 300, `u, v = rng.normal(size=(n, 2)).T`, `A ~ Bernoulli(expit(0.8 u))`, `Y ~ Bernoulli(expit(-3.5 + 0.8 u + A))`, drawn in that order. `CTMLE(strategy="greedy", penalty=False, fluctuation="linear", selection_estimand="rr", estimands=("ate", "rr"), cross_fit=False, selection_folds=4, random_state=0, simultaneous=False)` with binomial `GLM` for both learners.

- Baseline: `ValueError: the risk ratio needs both counterfactual means strictly positive; got EY1=0.0677588, EY0=-0.00840913`.
- Now: a result, with a risk ratio of 1.3341.
- `selection_estimand="or"` does the same (now 1.3532). It was 1 of 30 seeds.

**Smallest fix:** call `influence` whatever `penalty` is, and pass it to the accumulator only when `penalty` is true, in both functions. Pin this input. If the new behaviour is wanted, it is a change of a refusal and belongs in the plan and the release note.

### 2. Blocker: a held full cell with a zero-weight row gives a new `RuntimeWarning`

`src/cleverly/longitudinal/collaborative.py:1485` (`_Trials.begin`).

`begin` always fills the unclipped loss cells. In a held full cell the log term of a row without an event is infinite. When that row has weight zero, the product is `0 * inf`. The shipped `selection_loss` does not reach this product there, because a clipped cell sends it to the clipped form.

Input: `_panel(400, 4, 12, kind="cells", weights=True)` of `test_survival_ctmle_search_speed.py`, horizon 4, 2 selection folds. Seeds 13 and 14 do the same.

- Baseline: no warning.
- Now: `RuntimeWarning: invalid value encountered in multiply` from `begin`. The estimate that I compared, on another such panel, is unchanged. The fit fails with that error where warnings are errors, or under `np.errstate(invalid="raise")`.

The tests miss it because they ignore warnings, and no design has both held cells and zero weights.

**Smallest fix:** fill `plain` when the first trial of a pass with a clip count of zero needs it. That is when the baseline computes it. Do the same for `clipped`, which most passes never read. Add this design to the tests with `RuntimeWarning` as an error. With this warning hidden, 220 random panels showed no other new warning.

### 3. Major: a Newton sweep raises NumPy errors that the baseline did not

`src/cleverly/longitudinal/collaborative.py:805` (`_sweep`).

Plan B3 says that the deviance keeps its own `errstate` scope, "so a user who asks NumPy to raise sees the errors of today". The scope covers `_deviance_sum`, but `eta = x @ coef` is outside it, and so are the score and information of a point that the baseline never scored: a rejected halving and the last step.

- A rejected step that overflows now warns `overflow encountered in matmul`, and raises under `np.errstate(over="raise")`. The baseline does neither. I produced it with the forced long step of the halving test, and found no natural input for it.
- Under `np.errstate(all="raise")`, 1 of 220 random survival panels fitted at the baseline and now raises `FloatingPointError: underflow encountered in multiply` in `_sweep`.

The test helper `_fits` hides this: it runs both versions under `np.errstate(over="ignore", invalid="ignore")` (`test_survival_ctmle_search_speed.py:93`).

**Smallest fix:** compute `eta` inside the ignoring scope, and skip the score and information once the running deviance is not finite. That closes the first case. For the last step, either accept the underflow case and correct the plan's sentence, or run the sums under `under="ignore"`. Test the halved step with warnings as errors.

### 4. Major: a lasso result keeps the propensities of every penalty

`src/cleverly/estimators/ctmle.py:5149` (`_lasso_propensities`).

The clip is now in place, and each cache entry is a view `values[k]` of the `(penalties, n, K)` array. The selected view becomes `nuisance.propensity`, so the fitted result keeps the whole array alive. The baseline clipped into a new array per penalty, so only the selected one lived on.

Input: any `strategy="lasso"` fit. With n 300 and the default grid, the array behind `result.nuisance.propensity.values` has shape (101, 300, 2). At the baseline it has shape (300, 2). By that shape, a result at n 100,000 holds 162 MB instead of 1.6 MB, and at 1M rows 1.6 GB instead of 16 MB, for as long as it lives. Pickles are not affected.

This is the only place in the row's code where I found a kept view of a larger array. The acceptance cell measures the peak only, so it can pass with this defect.

**Smallest fix:** copy the selected propensity when `analysis_path` keeps it, or when `_nuisances` hands it on. Do the same for the candidate that `final_step` returns if its array is kept. Test that the kept array owns no more than `(n, K)`.

### 5. Major: the acceptance runs cannot pass as the plan states them

Plan, header and section 5: the baseline is `eccc61e2`, and every cell must give the baseline's selection, `cv_risk` and estimates exactly.

- **Part B.** X137 moves last digits. Between `eccc61e2` and `394c8a57`, with none of this row's code, 10 of 22 survival fits changed an estimate (at most 4.4e-12) and 4 changed the order of moves in a path, where two moves are close to a tie. No selected position changed. An exact check against `eccc61e2` can fail for X137's reasons, and its times and memory would credit X137's work to this row.
- **Part A.** A4 moves `cv_risk` in its last digit, as section 3 says, so "exactly" contradicts the plan there.

**Smallest fix, before any candidate run:** name `394c8a57`, or main once X137 is on it, as the baseline. Ask for `cv_risk` within 1e-12 relative in the A cells, and exact equality of everything else.

### 6. Nit: `_PathCounts.solves`

`src/cleverly/longitudinal/collaborative.py:1287`. The docstring counts "the trials the path scored" and the `rebuilt` positions. The number also counts the first position, which is not a trial, and leaves out the second solve of each pass's best trial. Say both.

## Remediation

Fixed at cleverly-tmle `a36ce9bc` and plan rev 7.

| finding | fix | check |
| --- | --- | --- |
| 1 | both functions form the fold's influence curve whatever `penalty` is; its penalty is added only when `penalty` is true | `test_a_ratio_of_means_out_of_range_in_a_fold_is_refused_without_the_penalty`: rr and or, with and without `patience` |
| 2 | each form of the pass's loss cells is made when a trial first needs it (`_Trials._other_cells`) | `test_a_held_cell_with_a_row_of_no_weight_gives_no_warning`, and the design `held_cells_and_weights` in the trial comparison |
| 3 | `_sweep` computes the linear predictor inside the ignoring scope. A step that is the last one makes no score and information, and a rejected one stops at the first block that is not finite | `_fits` fails on a warning that the two-pass fit does not give; the halved step runs under `errstate(over="raise", invalid="raise")` |
| 4 | the propensity that `_nuisances` hands on, after the final step, is copied when it is a view (`_owned`) | `test_a_lasso_result_keeps_one_propensity_not_the_whole_path` |
| 5 | plan rev 7, before any candidate run: baseline with X137, `cv_risk` within 1e-12 relative in the A cells | plan section 5 |
| 6 | docstring corrected | |

After the fixes the 27 pinned point fits are equal to the baseline bit for bit, and 11 test files on both searches pass (485 passed, 1 skipped), as do the two files of this row.
