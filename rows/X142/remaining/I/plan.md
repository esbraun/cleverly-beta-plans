# X142 remaining, Part I: a table-free pooled logistic hazard learner (rev 2.1)

Eric chose on 2026-12-18 (card, 15:04Z): ship it as an opt-in learner, not the default.
Source: `remaining/assessment.md` section 1 (C6): the pooled hazard table of the binned density
grows to 6.7 to 523 GiB at wide p and 1M rows. The sparse route's 32-bit limit is liblinear's own,
so no table layout fixes it at that size. This learner fits the same model without the table.

## The model it fits

The binned density's pooled hazard design (`learners/density.py`, `_long_expansion` and
`_bin_block`) gives unit `i` one record per bin `b <= m_i = min(bin_i, K - 1)`, where `K` is
`n_hazards`, with target `y_ib = 1{b = bin_i}`. A record's columns are the unit's covariates
`x_i` (p), then the bin block:

- one-hot design: the bin index `b` and the drop-first indicators `1{b = k}`, `k = 1..K-1`;
- index-only design (`bin_design = "index"`): the bin index `b` alone.

A logistic regression on that table with an intercept has the linear predictor
`eta_ib = x_i' beta + alpha_b`, with `alpha = M theta`. Here `theta` is (intercept, the bin-block
coefficients) and `M` is a fixed `K x (1 + q)` matrix: `q = K` columns for one-hot (row `b`:
`[1, b, e_b]`), and `q = 1` for index-only (row `b`: `[1, b]`). Every record of unit `i` shares
`x_i`, so every sum over records is a sum over units of a sum over that unit's bins.

## The fit (Newton on the exact objective, no table)

The objective is scikit-learn's `LogisticRegression`:
`C * sum_records s_i * logloss(y_ib, eta_ib) + 0.5 * ||(beta, theta without intercept)||^2`,
where `s_i` is the unit's sample weight and the intercept is unpenalized. `C = numpy.inf`
drops the second term (the library keeps `C` as its spelling, `_sklearn_logistic.py`). With one-hot bins the index column and the indicators are
collinear, so without a penalty only `alpha` (and the hazards) are identified. Then the learner
fits `alpha` directly (the `K` free bin effects), and the witness compares hazards, not
coefficients.

Per Newton step, in row blocks of units (`BLOCK_UNITS`, so no `n x K` array is held):

- the hazards `h_ib = expit(x_i' beta + alpha_b)` for `b <= m_i`: a `(block, K)` array, masked
  at `b > m_i`;
- the residual `r_ib = s_i (y_ib - h_ib)` and the weight `v_ib = s_i h_ib (1 - h_ib)`, masked;
- the gradient: `g_beta = X' r_i.` (with `r_i. = sum_b r_ib`) and `g_alpha = sum_i r_i:`
  (length K);
- the Hessian: `H_bb = X' diag(v_i.) X` (p x p), `H_ba = X' V` (p x K, `V` the block's
  `(block, K)` weights), and `H_aa = diag(sum_i v_i:)` (K x K, diagonal).

Then map to `theta`: `g_theta = M' g_alpha`, `H_bt = H_ba M` and `H_tt = M' H_aa M`. Add the
penalty (`I/C` on beta and the penalized part of theta) and solve the `(p + 1 + q)` system by
Cholesky. Use a step-halving line search on the objective. Convergence follows scikit-learn's
`newton-cholesky` (`_newton_solver.py`, `check_convergence`): on the objective written as
`sum s loss + ||w||^2 / (2C)` and divided by `sw_sum = sum_i s_i (m_i + 1)` (finite at
`C = inf`), stop when `max |g| <= tol` and then `0.5 g' H^{-1} g <= tol`. After `max_iter` steps
it stops with a `ConvergenceWarning`.

**No estimate exists.** With `C = inf` and one-hot bins, a bin with no event among its records
(or no record that continues past it) has `alpha_b` at infinity. As scikit-learn does, the fit
then warns (`ConvergenceWarning`) and returns the iterate at `max_iter`; the clip in
`_hazard_matrix` bounds the hazard. A test pins the warning. Index-only has no such bin
effect.

**A singular Hessian.** Plain `fit` at `C = inf` on a one-hot table (the index column and the
indicators are collinear, e.g. through a SuperLearner) gives a singular Hessian. Like
scikit-learn, the learner then warns and solves with a least-squares (pseudo-inverse) step,
which reaches the same hazards; the coefficients are the minimum-norm ones. A test pins the
warning and the hazards.

**Cost.** Memory is `O(n p + BLOCK_UNITS * K + (p + K)^2)`. The design is the caller's `x`; no
record is materialized. Time per step is `O(n p^2 + n K + p K^2)`. The table route's lbfgs costs
`O(n K (p + K) / 2)` per gradient, with about 100 gradients.

**Starting point.** `beta = 0`, and `alpha_b` at the pooled empirical logit of bin `b`'s hazard
(clipped). Newton converges in about 8 to 15 steps on logistic problems.

## The class

`cleverly.learners.PooledHazardLogistic(C=1.0, tol=1e-10, max_iter=100, bin_design=None)`
(`bin_design="index"` for the index-only design), in a new module `learners/pooled_hazard.py`,
exported from `cleverly.learners` and added to `tests/docs_map.py`. `get_params`/`set_params`
follow scikit-learn's estimator contract, so `clone_learner` round-trips it (tested).

- **Protocol.** `fit_hazards(covariates, bins, n_hazards, sample_weight, units, groups)` fits
  from the units' rows, and `predict_hazards(covariates)` returns `(n, K)` hazards. `units` is
  each unit's originating row and `groups` its cluster (or `None`), for the wrappers below.
- **The seam in `learners/density.py`.** `_table_free(learner)` is a type test, never
  `hasattr`, because `ScreenedLearner.__getattr__` (`screeners.py:570-578`) forwards attributes
  and a `hasattr` test would fit without the screen. It recurses through the wrappers the code
  nests, each of which exposes its inner learner: `_TrainingShare` (its wrapped role learner,
  `_learner_assessment.py:542`) and `ScreenedLearner` (its `learner`), in either order, to a
  `PooledHazardLogistic`. It is tested on the learner `fit_on` receives, before
  `learner_for_rows` turns a `ScreenedLearner` into `_ScreenPipeline`. When it holds, `fit_on`
  calls `fit_hazards` on a clone, passing `units=rows` and `groups`, and skips
  `_long_expansion`.
- **The fitted flag.** `_hazard_matrix` branches on a fitted flag (`hazards_fitted_`) on the
  object it receives, not on its class, so a model fitted on a table is never asked for
  `predict_hazards`. That object is the outermost fitted wrapper (the fitted `_TrainingShare`
  or the screened adapter below), which sets the flag and delegates `predict_hazards`.
- **Plain `fit(X, y)`** is an ordinary logistic regression on whatever columns it is given,
  fitted by the same Newton solver with an identity bin map. That is exactly the table model
  when it receives a table, so it detects nothing. The pooled survival hazards
  (`longitudinal/pooled_hazards.py`), the stacked classifier design and any outcome role
  therefore work and need no refusal; they just hold their own tables.
- **Wrappers.**
  - `_TrainingShare` (`_training_share.py:59, 140, 274-324`), which the learner assessment's
    share refits use: it gains `fit_hazards`, which thins as `fit` thins (whole groups when
    `groups` is given, else whole units, with the `unit_groups` / `unit_strata` thinning read
    from `units`) and delegates.
  - `ScreenedLearner`: the screened branch of `fit_on` computes the support from the training
    rows (`screen.support(rows)`, as `learner_for_rows` does), fits the inner clone on
    `covariates[:, support]`, and returns a fitted adapter that holds the support and slices at
    prediction.
  - `_TrainingShare(ScreenedLearner(PooledHazardLogistic))` combines the two, the share
    outermost. Today `_TrainingShare(ScreenedLearner)` calls `ScreenedLearner.fit`, which raises.
    The protocol path makes this nesting work for this learner only, and a test covers it.
  - `SuperLearner` and other wrappers receive the table through plain `fit`. That is correct,
    but saves no memory; the docs say so.
- **Route declarations.** A table-free learner counts as a density-route declaration:
  `_declares_bin_design` (`_ratio_route.py:89-90`), `refuse_classifier_settings` (`:115`) and
  `resolve_ratio` (`:168`) read it through the same wrapper-aware type test (swaps re-resolve
  the route with wrapped learners), so a policy fit on a continuous dose resolves to the binned
  density and `ratio="classifier"` with it is refused, as with a `bin_design` learner. The
  refusal names it in its own phrase ("a table-free hazard learner,
  PooledHazardLogistic"), not as `bin_design=None`.
  `_UNREAD_ON_ROUTE` and `_route_sentences` (`_learner_assessment.py:1817`) name it on the
  classifier route.
- It declares `cleverly_learner_family = "donsker"` (a parametric GLM, read as
  `LogisticRegression` is).

## Guards

- **Point density guard.** One function, `_table_free_bytes(n, p, K)`, replaces
  `records * columns` everywhere the table size is read for a table-free learner:
  - `density_fit_memory`'s `mechanism` term;
  - `_density_checks`, through `_table_size` and `_refuse_unaffordable`;
  - `preflight_conditional_densities` (`joint_density.py:1644, 1953`, vector nodes);
  - `_table_at` (the bisection that advises a bin count);
  - `plan_conditional_density` (`density.py:2417`).

  The count: the covariate gather (`n p`), about 6 `(BLOCK_UNITS, K)` block arrays, the
  `(p + 1 + q)^2` system, and the output probabilities as today. A tracemalloc test holds the
  count at or above the measured peak, and under 1.5 times it.
- **Longitudinal guard.** Keeping the table count is not acceptable. `check_fit` raises when the
  prediction passes the budget, so every large longitudinal MTP fit would be refused, and those
  are the fits this learner exists for (review 1: the `ltmle_continuous` BB term alone is about
  155 GB at n 1M, B 200). So:
  - `density_route` gains a `_tablefree` suffix, and with it the families `ltmle_continuous_tablefree`
    and `sdr_continuous_tablefree`, added the way `_index` was.
  - They are calibrated on a grid of the existing tool (`tests/diagnostics/x106_j2d_memory/`):
    the X106 part D `mtp`/`sdr_mtp` cells with this learner as the treatment learner, plus the
    Part H width cells. That is a diagnostic grid, not a study. It runs after Part H's grid,
    through a runner, with its own design review.
  - `FITTED` and `EXTENSIONS` follow from `extbox.py`.
  - The learner-allowance wording (`learner_bytes`, the `unmeasured_density` phrase,
    `_memory_guard.py:1845-1913`) names the class.

## Witnesses

The reference for every equivalence check is scikit-learn's `newton-cholesky` at `tol=1e-14`
(`logistic_regression(C=C, solver="newton-cholesky", tol=1e-14, max_iter=1000)`) on the
explicit `_long_expansion` table. lbfgs stops on the function change (`ftol = 64 eps`) and was
1e-5 to 2e-3 off the optimum in review 1's probe, so it serves at most as a loose second check
at rtol 1e-3.

1. **Equivalence with the table** (unit test, fast).
   - Cases: n in {200, 2,000}, p in {1, 5}, K in {3, 12, 40}, with and without sample weights,
     one-hot and index-only, C in {1, 0.05, inf} (inf on index-only, and on one-hot with every
     bin holding events).
   - Coefficients (beta, intercept, bin block) and hazards at rtol 1e-6 and atol 1e-8.
   - One-hot at `C = inf`: `newton-cholesky` on the full table meets a singular Hessian and
     falls back to lbfgs, so the reference drops the index column (intercept plus the `K - 1`
     indicators is full rank), and only the hazards are compared.
2. **Nonzero witnesses and mutation controls.** Each of these mutations must fail a test:
   - the penalty scaled by n instead of C, through the C = 0.05 case;
   - the intercept penalized, through a baseline hazard far from 1/2 (logit about -4);
   - the `b <= m_i` mask dropped, or the own-bin record counted as `y = 0`. The fixtures hold
     units whose own bin is the last (`bin_i = K`, so every record is `y = 0`);
   - weights ignored (unequal weights; zero-weight units too);
   - drop-first broken (bin 0 given an indicator);
   - `_hazard_matrix` skipping `predict_hazards` while keeping the clip;
   - the wrapper forwarding of `_TrainingShare` and `ScreenedLearner` dropped. A share refit
     (unclustered and clustered) and a screened fit must equal the same fit on the thinned or
     screened table.

   Two behaviours get their own tests:
   - unreached top bins: a training fold where no unit reaches bin `K - 1`, so its indicator
     column is all zero and prediction there extrapolates through `c + d b`;
   - `C = inf`, one-hot, with an event-free bin: the `ConvergenceWarning` is pinned.
3. **The density itself.** `fit_conditional_density` with this learner against the same call
   with `newton-cholesky` on the table: bin probabilities at rtol 1e-6, on a 3-fold draw, one-hot
   and index-only, and through a vector node (`joint_density`).
4. **No table.** On a 50k x 20, K 40 fit, the tracemalloc peak is at or under the guard's count
   and under 1/10 of the table route's peak. A mutation that builds the table must fail.
5. **The estimator routes.** Each runs with this learner, against the same fit with the
   `newton-cholesky` table learner, both at tight tolerances. The estimate must agree at rtol
   1e-6. The routes:
   - a point TMLE dose fit (`density_bins` set);
   - a policy fit on a continuous dose, which must resolve to the binned density;
   - one longitudinal MTP `LTMLE` fit.

   One more check on routing: `ratio="classifier"` with this learner is refused.
6. **Scale** (a diagnostic, not a gate). A point density fit at n 1M x 100, K 40, with this
   learner: peak and wall time are recorded in `I/`. The table route is refused at that size.

## Study

None. The learner reproduces `LogisticRegression` on the pooled table to rtol 1e-6, and the
binned density's registered studies already validate that model. Under the nuisance-learner
policy (Eric, 2026-11-29: no learner certification), an equivalence test is the right evidence
for a reimplementation. This replaces the outline's "own validation study cell": a property
study of a learner that equals an existing one would certify a learner, not an estimator. The
review is asked to confirm.

## Docs

- `docs/user-guide/methods-learners.md` (or the nuisance-learners page): when to use it (a wide
  `p` or many bins at a large `n`), what it is (the same model as `LogisticRegression` on the
  table), that it is opt-in, and that wrapping it in a Super Learner or a screen gives back the
  table.
- The API page, through the module docstring and an `Examples` section.
- `docs/technical-reference/` density section: the Newton fit, the memory and time counts,
  and the measured 1M x 100 cell.
- The longitudinal memory section: the `_tablefree` families and their measured ranges.
- `nox -s docs` before the PR.

## Mode and order

New behaviour only on opt-in. No estimate moves for an existing call, and no study moves.

Order:
1. **I-a.** The class, the density seam, the wrappers, the route declarations, the point
   guard, and witnesses 1 to 5. One cleverly-tmle PR.

   Until I-b lands, the longitudinal guard reads this learner under the existing table
   families (`""` or `_index`). That count is conservative but not silent: a fit within the
   budget runs.
   - When the prediction passes the budget, the refusal says that it counts a table this
     learner does not build, and offers `max_memory_bytes`.
   - The density's own `_density_checks`, with the table-free count, still guards the fit
     itself.
   - No user-facing message names I-b.
2. **I-b.** The `_tablefree` longitudinal families, calibrated by a runner grid after Part H's
   grid lands. A second PR, built on Part H's branch, since both touch `_memory_guard.py` and the
   diagnostics.

## Review log

- Rev 1, Opus medium review 1: NOT READY. Every finding is taken in rev 2:
  - an exact Newton reference;
  - `C` only;
  - type-based seam, with no detection in plain `fit`;
  - the `_TrainingShare` and `ScreenedLearner` protocol;
  - route declarations;
  - every point guard site;
  - longitudinal `_tablefree` families, not an over-count;
  - more witnesses and mutation controls;
  - docs_map, clone and the allowance wording.

  The "no study" call was agreed.
- Rev 2, review 2: READY WITH MINORS. Taken in rev 2.1:
  - scikit-learn's two-part stopping rule on the `sw_sum` scale;
  - a full-rank reference at one-hot `C = inf`, and the singular-Hessian behaviour of plain
    `fit`;
  - I-a reads longitudinal fits under the table families, with no blanket refusal;
  - `groups` in the protocol;
  - the screened seam order and adapter;
  - the fitted flag on the outermost wrapper;
  - the route phrase.
