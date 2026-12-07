# X143 part 1 plan: exact fixes for X175-F2 and X176-F2

Rev 1, 2026-12-07

Comparison plan under the [scaling review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
for the two audit fix-table entries X143 owns first. Both fixes are equivalent implementations:
they solve the same optimization problems as the current code, so the analysis does not change.
The other chokepoints in [scope.md](scope.md) (plugin `nu2` stack, balance, refuter copies, balance
plot) are later parts with their own plans; the audit found C2 not reproduced at 100k x 100
([X175 evidence](audit-evidence-X175.md)) and the refuter copies within thresholds
([X172 evidence](audit-evidence-X172.md)).

Baseline: cleverly-tmle `main` @ `4e57880a` (the commit both findings pin). One cleverly-tmle PR,
branch `claude/project-thread-1qxgmk`.

## 1. X175-F2: benchmark-covariate calibration

### Diagnosis

`simulated_confounding(..., benchmark_covariates=names)` builds the calibration table in
`_calibrate` (`src/cleverly/sensitivity/simulated_confounding.py:1716`). For each covariate and
each binary target (the treatment, and the outcome when binary) `_calibration_row` (`:1675`)
calls `_binary_calibration` (`:1558`), which:

1. runs `_classes_separate` (`:1507`), the Konis (2007) LP with a dense `n(K-1) x K(p+1)`
   constraint matrix built by `np.zeros((n_k, K, p+1))` blocks and `vstack`, handed to HiGHS
   (dense `A_ub` of 100,000 x 712 at R0; HiGHS's own copies take about 110 KB per row);
2. fits an unpenalized `LogisticRegression` and predicts the baseline classes;
3. copies the design, zeroes the block and predicts again.

Steps 1 and 2 and the baseline prediction do not depend on the covariate, yet run once per
covariate. `_calibration_row` also copies `data.covariates[recorded]` and `design[recorded]` on
every call, though the binary branch never reads the former. The longitudinal
(`_simulated_confounding_longitudinal.py:618`) and continuous-treatment
(`_simulated_confounding_continuous.py:959`) calibrations call `_binary_calibration` in the same
per-covariate loop; the survival replay (`_simulated_confounding_survival.py:662`) runs
`_classes_separate` on the pooled person-node design.

Measured (X175, 4 cores, 15 GB): the R0 cell `X175-R0-calibration-k1` (100k x 100, 355 encoded
columns, binary outcome, one covariate) was stopped at the 13 GB budget after 449 s, peak RSS
14.1 GB. LP alone: +0.31 / +0.94 / +2.17 GB at n = 5k / 10k / 20k.

### Change

**(a) Row-generation separation LP.** Same LP, same optimum, solved by constraint generation:

- The objective vector `c = sum of margin rows` is formed in closed form without the matrix:
  block `j` of `c` is `K S_j - T`, with `S_j` the sum of class `j`'s rows (with intercept) and
  `T` their total. Derivation: each row `i` of class `y_i` contributes `+x_i` to block `y_i` once
  per other class (`K-1` times) and `-x_i` to every other block once.
- Start from a deterministic subset of margin pairs `(i, k)`, `k != y_i` (evenly spaced over the
  pair list, at least `max(1000, 2K(p+1))` pairs), stored as a sparse CSR matrix with `2(p+1)`
  nonzeros per row. Solve the restricted LP (same `highs` method, same box `|b| <= 1`).
- Evaluate every pair's margin at the solution blockwise (`O(n K (p+1))` work, `O(n K)` memory).
  If no pair outside the active set has margin below `-tol`, the restricted optimum is feasible
  for the full LP and, being optimal for a relaxation, is optimal for it: return the same test as
  now, `-fun > _SEPARATION_TOLERANCE * n(K-1)` (the threshold still counts every pair). Otherwise
  add the most violated pairs (at most one batch per round) and repeat. The loop is finite (the
  active set grows strictly each round).
- `tol` is HiGHS's primal feasibility tolerance scale (1e-9 absolute on margins with entries of
  standardized size), so the accepted solution is as feasible as the dense solve's.

Why this is the right fix rather than a screen: it returns the dense LP's optimum, so the
`nan` + `SEPARATION_METHOD` decision is unchanged; memory is the active set (a few thousand pairs
by Carathéodory: a non-separation certificate needs at most `K(p+1)+1` pairs) plus `O(nK)` margin
vectors. Prototype (p = 100, overlap law): n = 20,000 one round, 1,000 active pairs, 0.2 s and
+0.0 GB, against 3.5 s and +0.5 GB for the dense LP; separable, quasi-separated, rare-class and
three-class laws gave the same verdict in 1 to 4 rounds. A two-class reduction to `n x (p+1)` was
considered and rejected: it halves the matrix but keeps it linear in `n` at HiGHS's per-row cost.

**(b) Covariate-independent work hoisted.** Split `_binary_calibration` into a per-target model
(separation verdict, unpenalized fit, convergence flag, method text, baseline classes) built once
per target, and a per-block strength. Each caller (point, longitudinal, continuous treatment)
builds the model once per target and reuses it for every covariate; `_binary_calibration` stays
as the one-covariate composition so its tests and the survival path keep their entry point.
`_calibration_row` takes the recorded-row design and target once per target, and indexes
`data.covariates` only on the Gaussian branches. The removed-block prediction runs in row chunks
(chunk copy, zero the block, `model.predict`) instead of a full design copy.

### Equivalence witnesses (fast suite)

- Verdict and objective: a test-only copy of the baseline dense `_classes_separate` (the
  reference) against the new one on fixed laws: overlap, separable, quasi-separated (ties on the
  boundary), rare class (5 events in 2,000), three classes overlap and separable, a constant
  column, weighted rows with zeros (the caller's `carried` mask), and the survival pooled design
  of an existing survival fixture. Same boolean on all; restricted-LP objective within 1e-7 of the
  dense objective on the separable ones.
- Deliberate mutation: a test that replaces the row-generation feasibility check with "accept the
  first round" must make the separable-law verdict wrong on a law built so the first subset is not
  separating-feasible for the full problem (a law whose separating direction is only pinned by
  rows outside the first subset). This shows the check has something to catch.
- Calibration table: on the existing point, longitudinal and continuous-treatment fixtures, the
  table from the hoisted path equals the per-covariate `_binary_calibration` results exactly
  (bitwise strengths and method text), with two or more covariates, a categorical block, fixed
  weights, missing outcomes and a vector treatment.
- Work guard (deterministic, no wall clock): patch `linprog` to record `A_ub.shape`; at
  n = 20,000, p = 50 overlap the largest restricted LP has at most 5% of the `n(K-1)` pairs; and
  `_calibrate` with three covariates calls the separation test and the logistic fit once per
  target (counted through patches).

## 2. X176-F2: continuous `marginal_bounds` default quantile learner

### Diagnosis

`_default_quantile_candidates` (`src/cleverly/sensitivity/marginal.py:633`) includes
`QuantileRegressor(quantile=tau, alpha=0.0, solver="highs")`, fitted (`:794-806`) on each fold
half, side, arm and non-unit Gamma: 40 fits on about n/5 rows each for a default ATE call at two
Gammas. scikit-learn solves the primal LP: `m` equality rows, `2(p+1) + 2m` columns. Measured
(X176): 20,000 x 355 takes 1,133 s and 2.1 GB per fit; row exponent 1.9; extrapolated default call
at 100k x 100 about 12.6 h on one thread.

### Change

A library-internal estimator `_LinearQuantile(quantile)` in `sensitivity/marginal.py` (fit with
`sample_weight`, predict, scikit-learn clone-compatible) solves the dual of the same LP (Koenker
2005, section 6.2):

    maximize  y'd   subject to  Z'd = 0,   -(1 - tau) w_i <= d_i <= tau w_i,

with `Z = [1, X]` over rows of positive weight. The dual has `p+1` equality rows and `m` bounded
columns, so the simplex basis is `(p+1) x (p+1)` instead of `m x m`. It is solved by HiGHS's
interior point with crossover (`method="highs-ipm"`), which ends at an optimal basis; the
coefficients are the equality constraints' dual values (`-eqlin.marginals`), i.e. the primal
vertex solution. If the IPM reports anything but success the fit retries with the dual simplex
(`highs-ds`), and if that fails too it raises the same `ConvergenceWarning` text scikit-learn
uses and keeps the returned point. The default candidate name stays "linear quantile".

Prototype (Gaussian design, t3 errors, tau = 2/3): coefficients equal scikit-learn's to
1.6e-14 (2,000 x 100) and 2.1e-14 (8,000 x 100); time 0.28 s vs 1.76 s, 1.26 s vs 23.5 s;
20,000 x 355: 22.3 s against 1,133 s measured by X176; 40,000 x 355: 47.8 s (linear in m).
Dual simplex on the same dual was 63.8 s at 20,000 x 355, so IPM with crossover is the default.

Where the primal optimum is not unique (tied or discrete outcomes), both solvers return an optimal
vertex but possibly different ones; any optimal vertex is the linear quantile regression, and the
pinball objective is equal. The study law (SH1, Gaussian outcome) has a unique optimum almost
surely.

Why not an approximate solver (first-order, smoothed, or plain interior point without crossover):
those return a different point than the exact fit the study validated. Why not a new dependency:
scipy's HiGHS already ships the IPM and crossover. Portnoy-Koenker preprocessing would add a
further constant factor at much larger `m/p`; it is noted as a follow-up only if the 1M x 500
confirmation needs it.

### Equivalence witnesses (fast suite)

- Coefficients against `QuantileRegressor(alpha=0, solver="highs")` on continuous laws (tau in
  {0.2, 0.5, 2/3, 0.8}, with and without sample weights, a zero-weight row, a constant column, a
  collinear pair of columns compared through predictions rather than coefficients): predictions
  within 1e-8 absolute.
- Tied law (outcome on 5 values): pinball objective within 1e-9 relative.
- Work guard: patch `linprog` and assert the LP the default candidate passes has `p+1` equality
  rows and no `m x m` block.
- End to end: `marginal_bounds` on the existing continuous fixtures gives bounds and standard
  errors within 1e-8 of the baseline values, recorded from the baseline run of the same test
  (the test computes both through a `quantile_learner=` factory for scikit-learn's estimator).

### Affected study

`marginal-bound-limit-coverage` (study SH) ran "the default quantile and tail learners" on SH1
(Gaussian outcome) and SH2 (binary, closed form, untouched). Exact-equivalence check before the
PR: replay SH1's first 100 replicates (both ends, both Gammas) at the baseline and the candidate
commit and compare estimates, standard errors and the selected quantile candidate. If every
estimate and standard error agrees within 1e-8 and the selection is identical, the PR states
"study moved: none" with the comparison file; otherwise SH is regenerated (its own design review
and runner first).

## 3. Measurements (acceptance, X145 harness)

Same machine class as the audit (4 cloud cores, BLAS and OpenMP on one thread, no other load),
baseline `4e57880a` against the candidate head, fresh subprocesses, cold call then warm repeats
as the harness does. Budgets as the audit's plan section 4.

| cell | baseline (audit) | acceptance |
| --- | --- | --- |
| `X175-R0-calibration-k1` (100k x 100, one covariate) | stopped at 13 GB, 449 s | completes; peak above the fit's at most 1 GB (major line 3 GB); wall at most 1.3x one refit (about 9 s) plus the logistic fit's own time, reported |
| same, five covariates | not run | peak equal to k = 1 within 0.2 GB (covariate-independent work hoisted) |
| `X175-R0-simulated` (no calibration) | 57 s, 1.32 GB | unchanged within noise (no regression) |
| X176 `marginal_g2`, continuous L0, p = 100: n = 10k, 30k, 100k | 231 s at 10k; 100k censored | 10k at least 10x faster; 100k completes under 1 h single-thread |
| X176 small-data control n = 2,000 | measured in the comparison | not slower than baseline + 0.5 s |

Paired repetitions: three warm repeats per cell for the candidate; baseline cells that run under
30 minutes get three too, the censored ones keep the audit's bound. Results go to
`rows/X143/evidence/part1/` with the harness records. Then the 1M x 500 confirmation of C1 and C3
(scope step 1) for the candidate only, under the harness's memory guard, as a reading.

## 4. Tests and docs

- Fast suite: the witnesses above in `tests/unit/test_simulated_confounding.py` and
  `tests/unit/test_marginal_sensitivity.py`; targeted runs only here, the full suite in CI.
- Docs: `docs/user-guide/sensitivity.md` keeps its examples; no cost statement is needed for the
  calibration once the cell passes. The capability row's `cost` for continuous marginal bounds and
  its docs cost note are X176's minors PR (X176-F2's disposition); this PR tells X176 the measured
  cost so its label is set from evidence.
- PR body: "study moved: none" (with the SH replay comparison) or the regeneration PR.

## 5. Risks and fallbacks

- A law where row generation needs many rounds (near-separation in high p): each round costs one
  `O(nK(p+1))` margin pass and a small LP; a round cap is not added, since stopping early would
  change the verdict. The work guard and a near-separated witness bound it in tests.
- HiGHS IPM numerical failure on an ill-conditioned design: dual simplex retry, then the
  scikit-learn warning path. A witness with a near-collinear pair covers it.
- If any equivalence witness fails beyond tolerance, the fix is wrong, not the tolerance; the
  tolerances above are fixed now and not moved after runs.
