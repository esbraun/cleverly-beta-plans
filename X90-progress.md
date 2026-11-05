# X90 progress

## Stage T1: numpy engine and exact-law tests (2026-11-05)

Base `b7e799cb`, cleverly-tmle branch `claude/project-thread-if3miw`. Plan rev 2 sections 2,
3.3 (dictionary, lasso scaling), 3.4 and the engine rows of section 4.

Files: `src/cleverly/estimators/atmle.py` (engine), `src/cleverly/estimators/_working_basis.py`
(dictionary), `tests/unit/test_atmle_exact.py` (48 exact-law tests),
`tests/unit/test_atmle_engine.py` (58 tests on random draws).

### Engine API (for T2)

`fit_adaptive_tmle(outcome, treatment, source, covariates, *, outcome_learner,
treatment_learner, source_learner, g_bounds, observed=None, missingness_learner=None,
basis=None, form="cv"|"pooled", population="pooled"|"trial", folds=None, n_folds=5,
inner_folds=5, random_state=0, outcome_family="gaussian"|"binomial") -> AdaptiveTMLEFit`.

`AdaptiveTMLEFit` (frozen): `estimate`, `std_error`, `influence_curve`, `population`, `form`,
`working_models` (one `WorkingModel` per selection: `fold`, `dictionary`
(`WorkingDictionary`: fitted transformer, `phi_keep`, `psi_keep`, names, `phi(W)`,
`psi(W, a)`), `effect`/`bias` (`Selection`: penalty, selected, coef, grid, risk, kkt),
`beta_a`, `beta_s`, `inner`, `selection_rows`, `estimate`, `variance`, column names),
`epsilon` (per pass), `passes`, `converged`, `scores` (`ScoreResiduals`), `diagnostics`
(`AdaptiveTMLEDiagnostics`, plan 3.6), `folds`.

Exact-law building blocks shared with the estimator: `WorkingUnit`, `Nuisances`,
`pseudo_responses`, `residuals`, `bias_term`, `source_covariates`, `evaluate`, `refit_unit`,
`relaxed_refit`, `target_source`. Every quantity is computed under the unit's measure
(`weights`: 1/n_v in a fold, a finite law's masses in the tests), so the tests run the
estimator's arithmetic exactly.

### Section-4 rows done (all passing)

Lemma 2 identity with |Psi#| > 0.1 and both mutations; controls-only invariance to tau_S(W,1)
and the "keeps it" mutation; saturated-dictionary projection (4 laws x 2 populations, with a
too-small-dictionary witness); Gateaux checks of D_w and D_2 on 4 laws (complete, missing,
controls-only, both) along Y, S|(W,A), A|W, W, Delta and a generic direction at 1e-8;
each component nonzero and its drop breaking the identity, plus the pi(W)/p mutation;
remainder slope 2 for (g, theta), (Pi, Qt), (g, Pi), (Pi, pi), all jointly, (gDelta, Q) and
controls-only pairs, betas moved jointly; slope-1 mutations (trial g in C; plain IPCW residual);
relaxed refit and Pi fluctuation scores at 1e-10 on random draws, Pi score also for Psi_2;
lasso at lambda = 0, above lambda_max, KKT at every grid point, agreement with an
independent coordinate descent with penalty factor 0; Lemma 1 reduction against the shipped
`mean_submodel` + `counterfactual_means` with Delta = S (with a mutation); the CV fold-roles
spy test (with a leak witness); the default-dictionary full-rank test; refusals of V < 3 and
of a fold too small for its working model; the few-treated and A3 warnings.

Not in T1 (T2 rows): the A/B replay of shipped paths (CausalData unchanged by T1), refusals
table, allowlist, family wiring, persistence.

### Decisions (plan silent or changed)

1. **Lasso solver: exact feature-sign search, not sklearn coordinate descent.** Plan 3.4 names
   `lasso_path` with a pinned tolerance. Measured on a default dictionary at n = 2,000
   (44 columns): CD at tol 1e-12, 1e5 iterations left a KKT residual of 5e-5 x lambda_max at
   one grid point and took 2.3 s per path, about 60 paths per CV fit. The engine uses the
   active-set feature-sign search (Lee, Battle, Raina and Ng 2007), warm-started down the grid,
   with two guarded fallbacks (exact coordinate step on an entering coefficient whose sign
   flips; move to a near-zero crossing). Result: KKT about 1e-13 relative, 0.05 s per path.
   The KKT check stays and refuses a selection that misses 1e-8 x lambda_max. A 400-problem
   stress run is in the T1 report. Objective, standardization and lambda.min rule are glmnet's.
2. Grid ratio 1e-4 when n >= p (glmnet's rule; plan wrote n > p).
3. Coefficient Hessians are the R-loss Hessians E_n[(A - g)^2 phi phi'] and
   E_n[(S - Pi)^2 psi psi'], not E[g(1 - g) phi phi']. They agree at the truth (Gateaux checks
   pass either way), the empirical form is the M-estimation bread and makes the beta-term of the
   remainder cancel exactly.
4. g_bounds clip g, Pi(1 | W, a) and pi(W) on both sides; P(Delta = 1 | S, W, A) is clipped
   from below only (an upper clip biases rows that are nearly always observed).
5. Alternation: every pass is a Pi step then a bias-model refit, at least one pass. So
   P_n U_S = 0 exactly at the end and the Pi score meets the stopping rule; the 1e-10 Pi-score
   row is tested on the step itself (`target_source` and the fluctuated unit).
6. CV Pi step weights each validation row by 1/(V n_v) (SR(1) step 4 option (b)); the stopping
   rule uses the same pooled mean and the sd of the stacked fold D_v.
7. CV standard error uses the centred fold variance of D_v; the pooled form uses P_n D^2 (Alg 1).
8. Controls-only: Pi is fitted on the A = 0 rows with W only, Pi(1 | W, 1) = 1 is fixed and
   not fluctuated, psi = phi, the bias model is selected and refitted on control rows; the cap
   counts those rows.
9. Missing outcomes: Q(S, W, A) on observed rows with design [W, S, A]; theta and Qt built
   from Q, Pi and g (plan 2.8). Without Delta theta and Qt are fitted directly.
10. A3 warning: when any external row's raw (unbounded) cross-fitted pi(W) is below 0.01.
11. Inner lambda folds: an unstratified partition of the selection rows, seeds drawn from
    `default_rng(random_state)`; the pooled form also draws its own inner partition. T3's
    atmle parity (atmle reuses the nuisance fold ids for cv.glmnet) will need an explicit inner
    assignment argument.
12. Pair-excluded nuisances: one fit per unordered fold pair, V(V - 1)/2 fits per nuisance.
13. Pivoted QR: the unpenalized columns are forced in; other columns are scaled to unit norm,
    projected off them, and kept while the pivot exceeds 1e-10.
14. WorkingBasis indicators drop the smallest level; a level unseen at fit maps to zeros.
15. Exact-law witness: on F the main-terms dictionary's Psi_2 projection misses Psi_2 by only
    1.6e-4 (the B1 product form at work), so the saturated test's "can fail" witness uses an
    intercept-only dictionary (misses by 0.026 and 0.16).
16. Remainder slopes are fitted over t = 1e-3 x 2^-k, k = 0..4: at t = 0.02 the slope-1
    mutation read 1.41 because its linear coefficient is small; at 1e-3 it reads about 1.04.

### Finding for review: CV-form refit is unstable with the default dictionary (plan 2.5 step 3)

This is a scratch check, not a study: 60 replicates, n = 2,000, V = 5, inner 5, linear and
logistic learners. W ~ N(0, 1)^3, S ~ expit(-0.3 + W1), trial A ~ Bern(0.5), external
A ~ expit(0.5 W1), Y = 2 + 1.5 A + W1 + W2 + e + I(S = 0)(0.3 + 0.8 W1 (1 - A)), so
Psi = Psi_2 = 1.5. Script: `/tmp/claude-0/x90-t1/sanity.py` (scratch).

| form / population | mean | sd | mean SE | cover |
| --- | --- | --- | --- | --- |
| pooled / pooled | 1.523 | 0.111 | 0.101 | 0.900 |
| pooled / trial | 1.536 | 0.074 | 0.069 | 0.883 |
| **cv / pooled** | **1.243** | **0.408** | 0.167 | **0.633** |
| cv / trial | 1.519 | 0.079 | 0.073 | 0.917 |

Diagnosis (rep 0, fold 1). The lasso on T_v selects bias columns such as `A*x0_spline0` and
`A*x2_spline0`. Their spline value exceeds 0.05 on only 3 and 1 external treated rows of
T_v. The relaxed refit on V_v (400 rows) then gives coefficients of -77 and -856, and
tau_S(W, 1) reaches -86. The refit passes the rank check and the |V_v|/10 cap because the
columns are not exactly zero. The pooled population weights tau_S(W, 1) by Pi(0 | W, 1) over
the external rows, so the fold estimate falls to -0.42. The trial population puts little
weight there, which is why it is unaffected. The pooled form shows the same mechanism more
mildly (tau_S(W, 1) down to -12). glmnet's standardization makes a column with small
weighted SD cheap to select (penalty lambda s_j |b_j|), which favours these tail columns.

Remedies tried on 30 replicates of the same law, as scratch monkeypatches only (no source
change; scripts `/tmp/claude-0/x90-t1/screen*.py`):

- atmle's screen, which drops a column whose share of nonzero rows is below 1/sqrt(n), has no
  effect. B-splines extrapolate as constants, so no column is exactly zero.
- Dropping bias columns that exceed 5% of their maximum on fewer than max(20, sqrt(n))
  external selection rows gives mean 1.476, sd 0.19, mean SE 0.105 and coverage 0.77. The bias
  is gone, but the validation refit still has about twice the variance its SE reports.

The engine stays as the plan specifies. Choosing a remedy is a plan decision for the
reviewer, before T3. Candidates:
(a) an external-support screen on the bias dictionary;
(b) a per-column support cap at refit in place of the |V_v|/10 total-row cap;
(c) SR(1) step 4(a): a per-fold targeting from the T_v coefficients along the target
direction only, instead of the full refit on V_v;
(d) a smaller default bias dictionary, for example without A x spline columns.
The plan's pilot refusal-rate gate (section 5, M2) would not see this, because nothing is
refused.
