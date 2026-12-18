# X142 remaining, Part I: a table-free pooled logistic hazard learner (rev 1)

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
where `s_i` is the unit's sample weight and the intercept is unpenalized. `penalty=None`
(`C = inf`) drops the second term. With one-hot bins the index column and the indicators are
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
Cholesky. Use a step-halving line search on the objective. Stop when the largest absolute
gradient entry (scaled as scikit-learn scales its `tol` on lbfgs) is below `tol`, or after
`max_iter` steps, with a `ConvergenceWarning` as scikit-learn gives.

**Cost.** Memory is `O(n p + BLOCK_UNITS * K + (p + K)^2)`. The design is the caller's `x`; no
record is materialized. Time per step is `O(n p^2 + n K + p K^2)`. The table route's lbfgs costs
`O(n K (p + K) / 2)` per gradient, with about 100 gradients.

**Starting point.** `beta = 0`, and `alpha_b` at the pooled empirical logit of bin `b`'s hazard
(clipped). Newton converges in about 8 to 15 steps on logistic problems.

## The class

`cleverly.learners.PooledHazardLogistic(C=1.0, penalty="l2", tol=1e-10, max_iter=100,
bin_design="onehot")`, in a new module `learners/pooled_hazard.py`.

- It implements the density's pooled-hazard protocol: `fit_hazards(covariates, bins,
  n_hazards, sample_weight)` and `predict_hazards(covariates)`, which returns `(n, K)`. Its
  `bin_design` is `"index"` or `None`, so `_index_only` and the guards read it as they read
  any learner.
- Edits to `learners/density.py`:
  - `fit_on`: when the learner implements the protocol (`_table_free(learner)`), call
    `fit_hazards(w[rows], bins[rows], n_hazards, weights)` on a clone. Skip `_long_expansion`.
  - `_hazard_matrix`: call `predict_hazards`, with the same `_HAZARD_EPS` clip.
- Plain `fit(X, y)` and `predict_proba(X)` on an explicit long table also work: they detect
  the bin block by its declared layout and give the same model. This keeps
  `learner_for_rows`, share refits and the learner-assessment swaps working unchanged.
  Alternative: refuse plain `fit`. Rejected, because the assessment tools call `fit` on
  tables.
- Wrapping: a `SuperLearner` or a screen around it receives the table, so the plain `fit`
  above runs and no memory is saved. The docs say so, and `_table_free` reads only the
  learner itself. Unsupported is the class inside another estimator's hazard role (the
  pooled survival hazards): it refuses there, naming the binned density as its one route.
- It declares `cleverly_learner_family = "donsker"` (a parametric GLM, as `LogisticRegression`
  is read).
- The learner-assessment route (`_UNREAD_ON_ROUTE`) and the ratio-route rules read
  `bin_design` as today.

## Guards

- **Point density guard** (`density_fit_memory`, `_density_checks`): for a table-free learner,
  the `mechanism` term counts the covariate gather (`n p`), one block's `(BLOCK_UNITS, K)`
  arrays (about 6 of them), the `(p + 1 + q)^2` system, and the output probabilities as today.
  It does not count the table.
- **Longitudinal guard** (`_memory_guard.py`): the binned families' draw constants were fitted on
  table fits. A table-free fit reads under them, which is conservative. Recalibrating the
  longitudinal families for this learner is out of scope. The guard keeps the table count,
  and the docs say the prediction over-counts for this learner. Alternative: a `_tablefree`
  family suffix with its own constants, which needs its own grid. It is deferred unless the
  review asks for it.

## Witnesses

1. **Equivalence with the table** (unit test, fast).
   - Cases: n in {200, 2,000}, p in {1, 5}, K in {3, 12, 40}, with and without sample
     weights, one-hot and index-only.
   - Reference: scikit-learn `logistic_regression(C=C, tol=1e-12, max_iter=10_000)` (lbfgs) on
     the explicit `_long_expansion` table.
   - With the l2 penalty: coefficients (beta, intercept, bin block) at rtol 1e-6 and atol 1e-8.
     Predicted hazards at the same rtol.
   - With `penalty=None` (index-only, which is identified; and one-hot, hazards only): the
     reference uses `C=inf`, or its own unpenalized spelling.
2. **The density itself.** `fit_conditional_density` with this learner against
   `LogisticRegression` on the table: bin probabilities at rtol 1e-6 on a 3-fold draw, one-hot
   and index-only.
3. **No table.** tracemalloc on a 50k x 20, K 40 fit: the peak is under `4 n p * 8 + 6 *
   BLOCK_UNITS * K * 8 + 1 MB` and under 1/10 of the table route's peak. A mutation that builds
   the table must fail this check.
4. **Nonzero witnesses for the sums** (CLAUDE.md, exact-law checks): a case where one unit's
   own bin is the last (`m_i = K - 1` with `bin_i = K`, censored-like, all records `y = 0`),
   and a case with zero-weight units. A mutation that drops the `b <= m_i` mask, or counts the
   own-bin record as `y = 0`, must fail witness 1.
5. **The estimator route.** A point TMLE dose fit (`density_bins` set) with this learner as
   the treatment learner, against the same fit with `LogisticRegression`: the estimate at
   rtol 1e-6. Also one longitudinal MTP `LTMLE` fit.
6. **Scale.** A diagnostic measurement, not a gate test: n 1M x 100, K 40 point density fit
   with this learner. Peak and wall time recorded in `I/`, against the table route's guard
   refusal at that size.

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
- The longitudinal memory note: the guard over-counts for this learner.

## Mode and order

New behaviour only on opt-in. No estimate moves for an existing call, and no study moves. One
cleverly-tmle PR after Part H's PR (they touch different files: Part H touches
`_memory_guard.py` constants and the diagnostics, Part I touches `learners/` and
`density_fit_memory`).
