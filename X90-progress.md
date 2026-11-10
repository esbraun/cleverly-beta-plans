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

## Stage T1, rev 2.2 changes (2026-11-05)

Code: `fit_adaptive_tmle(form="cv")` follows plan 2.5 rev 2.2 (SR(1) step 4(b)); a support
screen runs on both dictionaries in both forms. `ROWS_PER_COLUMN` and its refusal are gone. A
rank-deficient refit on T_v raises `CapabilityError` naming the fold.

### Decisions

17. **Directions from T_v.** `I_A,v`, `I_S,v`, `m_A,v` and `m_S,v` are computed on T_v under its
    empirical measure, with the pair-excluded nuisances used for the T_v selection and refit
    (`target_directions(train_unit, population)`). So the direction is fixed before V_v is
    read, which is the property the plan states. For Psi_2 the means are `E_T[S .] / p_T`.
    No reason found to prefer validation versions: they would make the step a function of V_v
    twice (direction and score), and with V_v at n/V rows the `I_S` inverse is the unstable
    piece the old refit exposed.
18. **m_S,v follows Pi on T_v too.** Each pass fluctuates Pi on V_v and on T_v by the same
    pooled epsilon, each with its own clever covariate (its own g, its own tau_S at the current
    targeted beta_S, and for Psi_2 its own pi(W) / p). The bias direction `I_S,v^{-1} m_S,v` is
    then recomputed on T_v, and `e_S` is re-solved from the T_v refit
    `beta_S,v(e) = beta_S,v + e d_S,v` (not accumulated across passes). The T_v refit itself is
    not repeated: it runs once, at T_v's initial Pi. `e_A` is solved once (`I_A`, `m_A` do not
    involve Pi). Order: e_A, e_S, then per pass {Pi epsilon, fluctuate both units, e_S, check
    the stopping rule}.
19. **Pooled steps.** `pooled_epsilon` solves `sum_v P_{V_v} H (r - e H) = 0` with weights
    1/(V n_v) on validation rows; the bias step uses the bias-model rows (controls when the
    external data are controls only). The fit records `epsilon_effect` and `epsilon_bias`
    (one per solve). `ScoreResiduals` is now the pooled mean of each `InfluenceParts`
    component in both forms, so `effect_model` and `bias_model` are the target-direction
    scores; the old per-unit `max |P_n U|` is gone (the cv refit no longer solves V_v's
    full normal equations, by design).
20. **Support measure: effective support, not nonzero support (deviation from plan 3.3 rev
    2.2 wording).** A column's support in a group is `(sum x^2)^2 / sum x^4` over the group's
    rows: the nonzero count for a 0/1 column, and for a smooth column the number of rows that
    carry its variation. The plan's "nonzero support" does nothing on the default dictionary:
    B-splines with quantile knots are nonzero on at least a quarter of the rows, and
    extrapolate as constants, so the scratch check of the earlier finding dropped no column
    with a nonzero count. The lower-edge spline of N(0, 1) has effective support about n/100
    (2.4 at 250 rows, 13.6 at 1,600), so with k_min = max(10, ceil(sqrt(n)/2)) it is dropped
    in a group of fewer than about 2,500 rows and kept above. Reviewer: confirm or replace.
21. **Screen order and fixed columns.** The phi screen runs on the raw `[1, basis(W)]` columns
    before the phi QR; the psi screen runs on `bias_columns` of the kept phi before the psi QR.
    The unpenalized columns (1; and A when the external data hold treated rows) are always
    kept. psi groups are external (S = 0) and trial rows of the bias-model rows; A columns count
    only the A = 1 rows of each group. phi groups are the A = 1 and A = 0 selection rows.
    k_min uses the rows each screen runs on (all selection rows for phi, bias-model rows for
    psi). Dropped columns are on `WorkingDictionary.phi_unsupported` / `psi_unsupported` and
    by name on `WorkingModel.unsupported_columns`.
22. **k_min.** Kept as specified. A kept coefficient estimated from k effective rows has
    variance of order 1/k, so a k_min that grows without bound is what makes each kept
    coefficient consistent; sqrt(n)/2 rows is the rate of atmle's 1/sqrt(n) share screen
    (n x 1/sqrt(n)). No theory found that fixes the constant, so no change proposed.

### Tests added or changed

- `test_no_validation_row_reaches_its_folds_nuisance_or_selection_fits` now also spies
  `relaxed_refit` (each refit reads exactly T_v, with nuisances fitted without v and without the
  row's own fold) and `pooled_epsilon` (each step reads exactly V_v per fold, with nuisances
  fitted without v). Selection is forced to keep every column so the row-id column is present.
- `test_the_pooled_steps_solve_the_target_direction_scores` (cv, both populations, both
  external designs): each pooled step solves its score to 1e-10 relative, with a witness that
  the refit alone leaves it above 1e-6; the fit's pooled effect and bias scores are below 1e-10.
- `test_the_support_screen_drops_a_bias_column_few_external_treated_rows_carry`: `A*x1==1` on 9
  external treated rows is dropped, on 11 kept (k_min = 10 at 400 rows).
- Removed `test_a_fold_too_small_for_its_working_model_is_refused` (the cap is gone).
- The full-rank dictionary test now accounts for screened columns.

### Scratch check after rev 2.2 (coverage still off for the pooled population; stopped here)

Same law as the earlier finding (Psi = Psi_2 = 1.5), 200 replicates, n = 2,000, V = 5, inner
5, linear and logistic learners; every fit met the stopping rule in one pass. Script
`/tmp/claude-0/x90-t1/check200.py` (scratch, not committed).

| form / population | bias | sd | mean SE | cover |
| --- | --- | --- | --- | --- |
| cv / pooled | +0.097 | 0.088 | 0.085 | 0.795 |
| cv / trial | +0.048 | 0.067 | 0.069 | 0.905 |
| pooled / pooled | +0.072 | 0.082 | 0.079 | 0.865 |
| pooled / trial | +0.036 | 0.068 | 0.068 | 0.915 |

The variance problem is gone: the cv/pooled SE now matches the sd (0.085 vs 0.088; it was
0.167 vs 0.408). What is left is bias. Diagnostics, without tuning:

- The screen drops the lower-edge spline of every covariate from phi (`x0_spline0`,
  `x1_spline0`, `x2_spline0` in rep 0; 3 phi and 3 to 4 psi columns per fold on average). The
  effect-model groups (A = 1, A = 0 on 1,600 rows) are below the about 2,500 rows at which the
  edge spline passes k_min. Without its edge spline the remaining splines no longer span the
  linear function, and the true bias 0.3 + 0.8 W1 is linear in W1 in the lower tail, where the
  external rows are (S ~ expit(-0.3 + W1)). So the screen adds working-model bias
  Psi_w - Psi there.
- Evidence, 40 replicates with the screen off (k_min = 0, scratch monkeypatch): pooled/pooled
  bias +0.032, sd 0.104, SE 0.099, cover 0.925; cv/pooled bias +0.127, sd 0.135, SE 0.236,
  cover 0.85. So the screen roughly doubles the pooled-form bias (+0.032 to +0.072), and the cv
  form carries a bias of about +0.1 with or without the screen. With the screen off its SE
  overstates the sd (the T_v directions are unstable on unscreened tail columns); with it on,
  SE and sd agree.
- The estimate is uncorrelated with the number of dropped psi columns (r = 0.02).

Candidate next steps for the reviewer (not tried): screen phi columns by the support of the
group the coefficient is identified on, without dropping edge splines that the span needs (for
example, keep the full spline block of a covariate or drop it whole); and separately find the
remaining cv/pooled bias, for example by computing the working-model truth Psi_w for this law
with the dictionary fixed, to tell projection bias from estimation bias.

## Stage T1, rev 2.2 dictionary change (2026-11-05)

Decision 20 is replaced as the coordinator directed. `WorkingBasis` gives each covariate with
at least 9 distinct values (`CONTINUOUS_LEVELS`) its standardized linear term and first-order
hinges `(z - k_j)_+` at 5 interior quantile knots of z on the selection rows. Tied knots are
merged by `np.unique`, and the pivoted QR removes any hinge left collinear. Few-valued
covariates keep their indicators. Pairwise products of the standardized covariates stay. The
screen counts nonzero rows against k_min = max(10, ceil(sqrt(n_sel)/2)); the effective-support
measure is gone.

23. **Unscreened columns.** The basis marks its linear terms in `unscreened_`. The
    dictionary always keeps them, their A products, the constant and A. A declared
    transformer without `unscreened_` gets every non-constant column screened. Products of
    linear terms are screened (not named in the directive). The new witness shows A*product
    is dropped when external treated rows are below k_min, while A*x stays.
24. **Tests.** The full-rank test now asserts that linear + hinges is full rank and that
    neither the screen nor the QR drops a column on a generic continuous covariate (n = 500).
    The screen witness puts 9 or 11 external treated rows above the top knot of `x0_hinge4`:
    `A*x0_hinge4` is dropped at 9 and kept at 11. A second witness leaves 5 external treated
    rows: every A hinge and `A*x0*x1` is dropped, while `A`, `A*x0` and `A*x1` are kept.

### Scratch check with projection truth (cv/pooled still biased against Psi_w; stopped)

Same law, 200 replicates, n = 2,000, V = 5. Psi_w(P0) is computed per fold from that fold's
selected columns. It uses the true g, Pi, tau_A and tau_S on a 2 x 10^5 panel (seed 12345):
population R-loss projections, integrated analytically over A and S given W. For the CV form
it is averaged over folds. Lemma 2 at the truth gives 1.5 on the panel. Script
`/tmp/claude-0/x90-t1/check_v2.py` (scratch). Every fit converged in one pass.

| cell | bias vs Psi | bias vs Psi_w | mean Psi_w | sd | mean SE | cover Psi | cover Psi_w |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cv / pooled | +0.057 | +0.056 | 1.501 | 0.085 | 0.086 | 0.900 | 0.920 |
| cv / trial | +0.043 | +0.046 | 1.497 | 0.066 | 0.069 | 0.920 | 0.910 |
| pooled / pooled | +0.049 | +0.050 | 1.499 | 0.081 | 0.081 | 0.920 | 0.920 |
| pooled / trial | +0.035 | +0.037 | 1.498 | 0.068 | 0.068 | 0.915 | 0.915 |
| cv / pooled, screen off | +0.057 | +0.056 | 1.501 | 0.085 | 0.086 | 0.900 | 0.920 |

The Monte Carlo SE of each bias is about 0.006, so every cell is biased by 5 to 10 MC SEs.
The bias is about 0.6 sd in all four cells, not only in the CV form.

Diagnostics:
- **The screen costs nothing here.** It dropped no column in any fold of any replicate, and
  screen-off cv/pooled is identical. With the hinge dictionary the working model holds the
  truth: Psi_w is within 0.003 of 1.5.
- **The bias is in the estimated betas, not the plug-in.** Fold-averaged decomposition for
  cv/pooled, with true nuisances on the panel:
  - beta error, Psi_w at the fit's targeted betas minus Psi_w: +0.057;
  - plug-in error, fit estimate minus that value: -0.001.
  The pooled form splits the same way (+0.051 and -0.002).
- **Selected sizes and steps.** cv/pooled selects 9.1 effect and 11.6 bias columns per fold
  on average (pooled form: 9.4 and 11.6). e_A is mean -0.0002 (sd 0.001); the last e_S is
  mean -0.003 (sd 0.003). The targeting steps are small.
- **No T_v vs V_v gap** (40 replicates, `/tmp/claude-0/x90-t1/gap.py`). The T_v plug-in at the
  targeted betas, with T_v's fluctuated nuisances, is 1.5685; the V_v plug-in is 1.5687. The
  gap is +0.0003 (sd 0.004), so this is not over-fitting carried from T_v to V_v.
- **Reading.** A bias common to both forms and both populations, located in the betas, points
  to the nuisance fits rather than to the targeting:
  - On this law every learner is misspecified. g is a mixture, 0.5 s1 + (1 - s1) expit(0.5 W1),
    not logistic. Pi(W, a) = 0.5 s1 / P(a | W) is not logistic in (W, A). Qt and theta mix
    the arm means with Pi weights, so they are not linear.
  - The R-loss betas are consistent when g (for beta_A) or Pi (for beta_S) is correct, or
    when theta / Qt is. Here neither is, so they are biased at a product rate that n = 2,000
    does not hide.
  - Untested: rerun with correctly specified or flexible nuisance learners. If the bias then
    vanishes, the engine is fine and the scratch law's learners were the issue. The earlier
    tables used the same learners, so their bias shares this source.

### Nuisance check: the bias came from misspecified learners, not the engine (T1 done)

Same law, n = 2,000, V = 5, projection truth as above. Script `/tmp/claude-0/x90-t1/check_v3.py`
(scratch). Every fit converged.

(i) Correctly specified nuisances. Model classes derived from the law, with
s1 = expit(-0.3 + W1) and a0 = expit(0.5 W1):
- `g = 0.5 s1 + (1 - s1) a0`: the 4-parameter mixture `0.5 expit(b0 + b1 W1) + (1 - expit(b0 + b1 W1)) expit(c0 + c1 W1)`, fitted by MLE (BFGS, best of three starts).
- `Pi(W, a)`: logit Pi(W, 1) = log 0.5 + logit s1 - log a0 = b + W1 + softplus(-0.5 W1), and
  logit Pi(W, 0) = b + W1 + softplus(0.5 W1). An unpenalized logistic regression on
  `[W, A, A softplus(-0.5 W1), (1 - A) softplus(0.5 W1)]` contains it.
- `pi(W) = s1`: an unpenalized logistic regression on W.
- `Qt(W, a) = 2 + 1.5 a + W1 + W2 + 0.3 (1 - Pi(W, a)) + 0.8 W1 (1 - a)(1 - Pi(W, 0))`: OLS on
  `[W, A, 1 - Pi(W, A), W1 (1 - A)(1 - Pi(W, 0))]`.
- `theta(W) = 2 + W1 + W2 + 1.5 g + 0.3 (1 - s1) + 0.8 W1 (1 - s1)(1 - a0)`: OLS on
  `[W, g, 1 - s1, W1 (1 - s1)(1 - a0)]`.
The Qt and theta features use the true functional forms of Pi, g and s1, which are known
transforms of W. Q is not needed, because no outcome is missing.

(ii) The agreed flexible library: `cleverly.SuperLearner` with three candidates, with
`n_folds` (10) and `random_state=0` at their defaults. For probabilities the meta-learner is
"nnloglik" with clip = g_bounds = (0.01, 0.99); for outcomes it is the default NNLS.
- spline GLM: `SplineTransformer(n_knots=5, degree=3)` + `LogisticRegression(max_iter=2000)`
  or `LinearRegression`;
- HistGradientBoosting: `max_depth=3, learning_rate=0.05, l2_regularization=1.0,
  early_stopping=False`, other settings at sklearn defaults;
- the lasso of `default_library(task)`.

Because of run time, (ii) has 40 replicates, not 200: 200 would take about 9.5 h on the VM's
4 cores. Its Monte Carlo SE is about 0.013 on a bias and 0.035 on a coverage. For (i) these
are 0.006 and 0.016.

| nuisances | cell | bias vs Psi | bias vs Psi_w | beta err | plug-in err | sd | mean SE | cover Psi | cover Psi_w |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| misspecified (above, 200) | cv / pooled | +0.057 | +0.056 | +0.057 | -0.001 | 0.085 | 0.086 | 0.900 | 0.920 |
| (i) correct, 200 | cv / pooled | +0.003 | +0.001 | +0.003 | -0.001 | 0.081 | 0.083 | 0.940 | 0.945 |
| (i) correct, 200 | cv / trial | -0.001 | +0.002 | +0.003 | -0.001 | 0.066 | 0.069 | 0.940 | 0.945 |
| (i) correct, 200 | pooled / pooled | +0.016 | +0.016 | +0.017 | -0.001 | 0.079 | 0.078 | 0.930 | 0.925 |
| (i) correct, 200 | pooled / trial | +0.002 | +0.005 | +0.006 | -0.001 | 0.067 | 0.068 | 0.930 | 0.935 |
| (ii) flexible, 40 | cv / pooled | +0.040 | +0.039 | +0.040 | -0.001 | 0.080 | 0.084 | 0.950 | 0.950 |
| (ii) flexible, 40 | cv / trial | +0.027 | +0.030 | +0.031 | -0.001 | 0.071 | 0.068 | 0.900 | 0.900 |
| (ii) flexible, 40 | pooled / pooled | +0.038 | +0.038 | +0.039 | -0.002 | 0.080 | 0.079 | 0.950 | 0.950 |
| (ii) flexible, 40 | pooled / trial | +0.022 | +0.024 | +0.024 | +0.001 | 0.073 | 0.068 | 0.900 | 0.900 |

Reading:
- **(i) removes the bias in the CV form.** cv bias is within 0.003 of Psi_w, under 0.5 MC SE,
  and coverage is 0.94 to 0.945. So the targeting and CV construction are sound, and the
  earlier bias was nuisance misspecification. No engine defect.
- **The pooled/pooled residual.** It keeps +0.016 (about 2.7 MC SE, 0.2 sd), cover 0.93. It is
  in the betas. One plausible source, not tested: the pooled form selects and refits on the
  same rows whose nuisances it uses.
- **(ii) removes about a third of the bias.** cv/pooled goes from +0.057 to +0.040,
  pooled/pooled from +0.050 to +0.038, and the trial cells from about +0.045 / +0.037 to
  +0.030 / +0.024. The bias is still in the betas; it is about 3 MC SE and 0.3 to 0.5 sd.
  Coverage is 0.90 to 0.95, within MC error of 0.95 for the pooled population and about 1.4
  MC SE low for the trial population.
- So the flexible library reduces the bias but does not remove it at n = 2,000 on this law.
  The likely cause is the mixture forms of g and Pi, which none of the three candidates
  represents exactly. Whether this counts as "mostly" is for the reviewer.

Timing per fit with (ii), each fit on one core, 4 fits running in parallel:
- form="cv": median 254 s (cv/pooled) and 249 s (cv/trial);
- form="pooled": median 86 s and 84 s.
- For comparison: (i) took 6.5 s (cv) and 1.7 s (pooled) per fit; linear/logistic about 3 s
  per cv fit.
- The cv cost is the 5 cross-fits plus the 10 pair fits for each of 5 nuisances, each a
  10-fold SuperLearner of 3 candidates; the lasso's `LogisticRegressionCV(saga)` is the
  slowest candidate. Budget for T3: about 250 s per cv fit and 85 s per pooled fit, per core,
  at n = 2,000.

## Stage T2: design, estimand, method, result, family wiring (2026-11-05)

Branch claude/project-thread-if3miw of cleverly-tmle. No engine statistic changed; the engine's
API is unchanged (the wrapper passes `folds=`, `observed=` and resolved learners).

### T2 decisions

1. F id is **F39** (TRACKER "Next free F39"; F37 is held by X40 outside the roadmap). Heading
   `### F39. Adaptive TMLE: the oracle-approximation condition and the underived scope`, with a
   grid row in Future investigations. Rows: testable oracle condition (adaptive-optimum
   inference), more than two levels / dose / vector (regularity), ratio scale (regularity). The
   plan's "roadmap none" for the binary refusal breaks `test_refusal_codes` (an
   IMPLEMENTATION_GAP must name an id), so the binary and ratio refusals name F39.
2. No TARGETS registration (plan 3.2): TARGETS is the point engine's compute registry. T4 adds
   the evidence row.
3. The functional reuses `BackdoorMeanContrast(axis="trial", target="ate_trial"|"ate_pooled")`.
4. Contrast = second sorted level against the first, alias `ate`; ParameterKey axis "arm".
5. `estimate(method=None)` resolves to "atmle" on the trial axis, "tmle" otherwise.
6. AdaptiveTMLEMethod defaults to n_folds=5; `runtime.n_jobs` is off the allowlist (engine is
   serial).
7. `g_bounds="auto"` resolves with `resolve_g_bounds(spec, n)` at fit time; `None` learners
   resolve to the default SuperLearner by task; `random_state=None` draws `_fresh_seed()`.
8. Result in new `estimators/atmle_result.py` (+ `_atmle_summary.py`); `atmle.py` stays numpy.
9. ParameterEstimate.variance = engine `std_error**2` (keeps the engine's per-fold variance
   mean exactly); covariance_rule "centered" (cv) / "second_moment" (pooled).
10. Support: experimental, "No registered study covers this configuration." + shown_reason,
    evidence ("F39",). Status `working_model_projection` sits last in precedence.
11. Binary-treatment check at prepare time (CapabilityError, IMPLEMENTATION_GAP F39); a vector
    treatment refuses at declaration.
12. Reports are plain frozen dataclasses (no summary/to_frame, so no summary fixtures):
    AdaptiveTMLESupport, AdaptiveTMLEScoreReport, AdaptiveTMLENuisanceReport (+WorkingModelFold),
    AdaptiveTMLECorrections. The nuisance report holds the resolved learners and each fold's
    selection (columns, penalty, min CV risk); the engine keeps no held-out nuisance loss, and
    adding one would change the engine API, so it is not reported.
13. score_equations gates |P_n D| against the engine's own stopping rule sd(D)/(sqrt(n) log n)
    and ignores `tolerance=`; the three component scores are reported beside it.
14. `assessment_capabilities` returns the family's six rows untouched (no point/longitudinal
    gate reads this fit). corrections is available on the family (the drtmle gate is skipped).
15. truncation_curve refused with a new "truncation" kind (INFERENCE_GAP): each bound's refit
    selects its own working model. refute refused with the "refutation" kind.
16. All ten sensitivity rows refused with `augmented_trial_refusal(op, "bound")` (INFERENCE_GAP,
    UNAVAILABLE), the tilt rows included.
17. Every public sensitivity/validation function with `result` first (16) calls
    `refuse_augmented_trial` first; positivity_report, score_check, nuisance_diagnostics and
    correction_check use the "report" kind (API_REDIRECTION to result.diagnostics).
18. n4 sites: explicit branches in `_simulated_confounding_request._refuse_longitudinal`,
    `marginal.marginal_bound_refusal`, `refute.refute_refusal`, `_interpretation` fit
    configuration, the facade's support/nuisance/score/corrections/influence/refute gate,
    `_capability_for_arguments` (evalue), benchmark argument check and `_dispatch`.
    assessment.py:725 and `_structural_refute.is_structural` need none (family-gated already).
19. Replayability: summarize + rerun_configuration only.
20. "pooled" is an internal summary term (`INTERNAL_TERMS`), so DESIGN_WORDS, CONDITION_WORDS,
    TrialATE.definition and the summary say "combined"/"every row".
21. Stratified folds: `CrossFitting` itself raises the fold-strata refusal (F32), so the method
    adds no check.
22. `StudyDesign` alias in study.py for the CausalStudy annotations.
23. PointTreatment now lists `atmle` as refused, so the point notebooks' stored "N other methods
    cannot" lines rise by one on re-execution; left to T4.

### T2 review remediation (2026-11-05)

An Opus review of the T2 diff found fifteen items. Each was checked before the fix.

1. `form="pooled"` with `CrossFitting(enabled=False)` crashed in `random_partition(n, 1)`. It now
   fits on `Folds.single(n)`; the engine's one-fold case trains on every row. `form="cv"` with
   `enabled=False` is refused in `__post_init__` (`ATMLE_CV_OFF_REFUSAL`: the CV form needs
   folds), and `n_folds < 3` keeps `ATMLE_CV_FOLDS_REFUSAL`. Tests for both.
2. A null in the trial-membership column of any dtype is a `DataError` in `from_frame`
   (object and boolean columns were already refused; the float NaN path was the hole).
3. A3 is reported only for `population="pooled"`. The PositivityWarning is not issued for
   `"trial"`; `AdaptiveTMLESupport` carries `population` and `adequate` is true for the trial
   effect; the summary uses a neutral `atmle_overlap_trial` note and `assess()` support passes.
   The shares stay on the record as information.
4. `score_equations(tolerance=None)`: the default is a sentinel resolved to `DEFAULT_TOLERANCE`
   for the shipped families (cache key unchanged); an explicit tolerance on the
   `augmented_trial` family is refused (INVALID_DECLARATION) naming `|P_n D| <= sd/(sqrt(n) log
   n)`.
5. `ATMLE_ASSUMPTIONS` is split into the trial items, the coverage item (pooled only) and the
   missing-outcome item (design `missingness` only, MAR in the trial, nothing assumed about
   external outcomes). The identification record drops the `with delta=` wording and the item
   appears only when `design.missingness` is set.
6. Tests: (a) the fold-role test spies `target_directions` and asserts every call reads a
   training complement `T_v` (mutation to the validation units fails it, checked and
   reverted); (b) the pooled-step spy asserts the recorded `Pi` for the two unfluctuated steps;
   (c) the data fingerprint changes with membership and equals the pre-change digest form when
   `source` is None; (d) no existing test replayed a shipped path against a frame with an
   unused extra column, so a cheap PointTreatment fingerprint and estimate test was added.
7. Each refused group has its true reason (`_ATMLE_UNREAD_REASONS`): ModelSpec, split and
   targeting scheme, no fluctuation, no bootstrap or simultaneous band, serial engine.
   `cross_fitting.split_plan` is now supported (verified against the data, one repeat, passed
   as `folds=`), with a test. `runtime.n_jobs` stays refused (engine is serial).
8. `trial_treatment_range` is now `trial_row_treatment_range`, documented as the combined-data
   `g(1 | W)` read on the trial rows; the assess text says "treatment probability on trial rows".
9. `ATMLE_SETTINGS_BOUNDS` states that treatment and trial-membership probabilities are clipped
   and the observation probability is bounded below.
10. `result.covariance()` returns the fit's own variance (`std_error ** 2`), the mean of the
    fold variances for the CV form. Test for both forms.
11. The `lasso_solutions` docstring now describes the feature-sign search.
12. The KKT failure keeps INVALID_DECLARATION (the declared dictionary cannot be solved on these
    rows; no other code fits a solver failure on a declared basis) and now carries the
    alternative of a smaller or less collinear `basis=`.
13. Engine warnings go through a helper that sets the stacklevel to the first frame outside the
    package, so they point at the user's call. Test for the PositivityWarning location.
14. An arm of the trial or the external rows whose outcomes are all missing is a `DataError`
    (Q(arm, .) would be extrapolation). Tests for each of the four groups, plus the passing
    case with one observed row.
15. A custom method named "atmle" that is not `AdaptiveTMLEMethod` raises `CapabilityError`
    (INVALID_DECLARATION, alternative named) instead of reaching an assert. Test.

Plan: the binary-treatment and ratio refusals now say roadmap F39 (`test_refusal_codes`
requires an id for an IMPLEMENTATION_GAP), and the cross-fitting refusal rows reflect item 1.

## T3 design review (2026-11-05)

- Engine fix 2c4a4b06: bias working model penalizes A (only the constant is unpenalized). Root cause of
  efficiency ratio ~1. Comparator pin force_A=FALSE. Witness test added. Efficiency gate on a0 only;
  a1a/a1b report the ratio (gain needs selection to drop A and A-hinge columns, not guaranteed).
- a5 instability came from the study's spline nuisance learners (missingness and Q badly off at
  an extreme W1); learners changed to correctly specified linear/logistic in cells. Re-pilot SE ratio 0.95.
- h2_trial bias was noise (+0.075 sd at 240 reps). Watch a1b (-0.26 sd raw, paired excess -0.16 sd).
- Sizing follows the guide's 80% lower-bound rule (e10a1166); needs an 800-rep pilot (trial) and a
  400-rep pilot (selective) first, then PRIMARY_REPLICATES pinned. Runs go to the local queue.
- K6 stays a reporting row (no cheap failing law).

## Canonical diff closure (2026-11-09)

Source: `X90-canonical-diff.md`. Code `a779f233`, docs `e605b0fb` on `claude/project-thread-if3miw`
in `cleverly-tmle`. Item 1 (CV-form standard error) is diagnosed in a separate session and is not
touched here.

| diff row | disposition |
| --- | --- |
| data and fold roles, pooled form | no difference; kept |
| CV form | atmle has none; documented as App C option (b), "none to compare" |
| nuisances: what is fit, controls-only | numerical; kept; documented |
| nuisances: cross-fitting | kept (matches the paper); comparator pin: multi-learner stack or note in-sample prediction |
| nuisances: bounds | numerical; kept; documented (`g_bounds`, no division) |
| pseudo-outcomes and R-loss weights | kept |
| dictionary, effect model | kept (linear + hinge at 5 knots + pairwise products, not HAL); documented with the projection consequence; HAL is outside this library's scope, a user passes a transformer through `basis=` |
| dictionary, bias model, arm column | done: `force_arm: bool = False` on `fit_adaptive_tmle` and `AdaptiveTMLEMethod`; True leaves A unpenalized (atmle `force_A = TRUE`) and `arm_hierarchy` is a no-op; moot with controls-only external data (no arm column; the fit records `force_arm=False`); tests: forced selects A where the penalized fit drops it, mutation ignoring the flag fails, controls-only, method-to-engine, save/load; reason for the default documented (sd ratio 0.48 vs 1.00 on a0). Convex combination not ported |
| arm hierarchy | kept; skipped when `force_arm=True` |
| lambda choice | kept; inner folds are now stratified like the outer ones |
| undersmoothing sequence | not offered; atmle's path defect noted in the diff, not ported |
| targeting the coefficients | kept (relaxed refit, as the paper); documented that atmle defaults to `"tmle"`; comparator pin `target_method = "relaxed"` |
| information matrix | kept (empirical, exact score identity); documented |
| Pi targeting: clever covariate | kept (one epsilon along C); documented |
| Pi targeting: stopping | kept; documented (atmle uses 1e-4 times the threshold) |
| Psi~ targeting | no difference |
| estimate assembly | no difference |
| variance, pooled form | kept uncentred (Alg 1 line 18); documented |
| variance, CV form | not touched here (item 1, separate session) |
| missing outcomes | kept AIPCW; documented as extending App B's IPCW; atmle has none |
| Psi_2 | no difference |
| defaults: folds | done: the default outer split and the inner selection folds are stratified by S (and S by Y for a binary outcome), falling back to S alone, then to unstratified, when a stratum has fewer rows than folds; a supplied `split_plan` is unchanged; test: every fold's trial share is within one row of n_trial/V (two for S by Y). Result-determining: the trial notebook was re-executed (standard error 0.51 to 0.46) and the registered studies are to be rerun |
| defaults: `target_method`, `force_A` | see the two rows above |

Comparator pins updated in `X90-plan.md` (force_A matches force_arm on both sides,
`target_method = "relaxed"`, multi-learner stack or the in-sample note). Docs: "Differences from
the published algorithm and the atmle package" in `adaptive-tmle.md`; `references.md` records that
the journal text was read and matches v2's locators.

## S6 red-cell diagnosis: s6_cv SE ratio 1.160 (2026-11-09)

Run: branch `claude/x90-selective-red-run` @ 7be1f9b2 (from bd99bbd4), R = 2,400, n = 3,200.
s6_cv SE ratio 1.160 (99% 1.114 to 1.209, margin 1.2), coverage 0.9675, bias 0.026 (inside).
s6_pooled passes (0.959).

Artifacts (replicates.parquet; no fold columns). The CV SE is heavy tailed (median 0.150, p99
0.38, max 0.66; pooled max 0.19). Over-estimation runs through every SE decile (z sd 0.92 in the
lowest, 0.71 in the highest; overall 0.853), so it is not a few positivity outliers. The CV
estimator's empirical sd (0.141) exceeds the pooled form's (0.125): the SE is too large, the sd
is not too small.

Proxy: 140 s6_cv replicates (0 to 139) refitted with the study's seeds on Linux, reproducing the
committed estimates on 138 of 140 (|diff| < 0.01; mean SE 0.1678 against the committed 0.1687),
with each fold's influence-curve parts captured (scratch spy on `atmle._assemble`).
- n var(D) per fold: 105 on average; the bias-model term m_S'U_S carries 97 (pooled form on the
  same draws: 35 of 40). Per replicate the median fold reads 56 and the largest 134 (median),
  so one fold per replicate drives the excess.
- Cause: decision 17's T_v direction d_S = I_S,Tv^{-1} m_S,Tv (pair-excluded nuisances, 37
  selected psi columns) is used on V_v with coefficient 1 in D. Out of sample
  d'I_S,Vv d exceeds d'I_S,Tv d (largest fold ratio median 1.56, max 4.9). The pooled bias step
  then moves the estimate by rho_S = -sum_v m_S,Vv'd_v / sum_v d_v'I_S,Vv d_v times the
  validation score, not by 1: rho_S mean 0.83 (0.55 to 0.98). The effect model reads
  rho_A = 0.996. Sanity: with V_v directions both rhos are 1.0000.
- Theory: Theorem 2's sigma^2_v is P0 D^2 at d0 = I0^{-1} m0. The current plug-in estimates
  sigma^2 d_tr'I0 d_tr = sigma_0^2 + E[delta'I0 delta] (delta = d_tr - d0): consistent, but
  biased upward by a nonnegative term that is large here (37 columns, (S - Pi)^2 weights).
  Centring (np.var) only lowers it; the IC is post-targeting; cross terms match the pooled
  form. No positivity defect: the pooled form, with the same cross-fitted g and Pi, is
  calibrated.
- Alternatives on the same 140 draws (mean ratio to the current SE, 99% bootstrap; projected
  SE ratio = 1.160 x ratio):
  V_v directions in D (I, m on the validation measure): 0.847 [0.773, 0.912] -> 0.983 [0.896, 1.057];
  rho-scaled D (pooled rho_A, rho_S): 0.828 [0.798, 0.856] -> 0.961 [0.926, 0.992];
  per-fold rho: 0.799 -> 0.927. Point estimates unchanged by any of them.

Reading: the reported influence curve is neither D at one P* (it mixes T_v's I and m with V_v's
scores and mean) nor the linearization of the pooled step the engine performs. This is the T1
finding ("with the screen off its SE overstates the sd; the T_v directions are unstable"),
reappearing with 37 bias columns under the flexible library. No engine change committed;
route decision with the owner.

## Decision: CV-form variance directions (2026-11-09)

Code `3b29c757` on `claude/project-thread-if3miw` of `cleverly-tmle` (item 1 of
`X90-canonical-diff.md`; follows the S6 red-cell diagnosis above).

- **Change (variance only).** Each fold's `D_v` for the variance takes `d = I^{-1} m` estimated on
  **every row**, with each row's targeted cross-fitted nuisances (the folds' validation units
  stacked) and fold v's selected columns; `sigma^2_v` is the centred variance of that `D_v` over
  `V_v`. The estimate, the scores, the stopping rule and the targeting keep the `T_v` directions
  (decision 17 stands). Covariate and `Pi` components hold no direction and are unchanged.
- **Why not `V_v` alone** (the diagnosis' proposal): it fixes s6 but inflates the variance where
  the selected columns are nearly collinear (e1: effect-model fold variance up to 8x; `I` on
  800 rows, scaled condition number ~7e4). Every row gives n rather than n/V rows to an estimate
  of `d0` that reads no outcome, with nuisances that match `D_v`'s residuals; the selection rows'
  share is a second-order effect on `I` and `m`.
- **Guard.** Fewer than `VARIANCE_ROWS_PER_COLUMN = 10` rows with nonzero `m phi` per selected
  column, or collinear columns by the refit's rank rule: the fold's component falls back to the
  `T_v` direction with a UserWarning (consistent, can be too large). Not a refusal (the estimate is
  valid); not ridge (no rule for the penalty, bias of unknown sign). Recorded in
  `WorkingModel.variance_fallback` / `variance_directions`. `ScoreResiduals.threshold` added so
  `score_report` keeps the engine's own stopping threshold.
- **Proxy (scratch, not a study).** s6_cv, 100 draws with the study's seeds and fold seeds: SE
  ratio 1.233 (T_v) / 1.044 (V_v) / 0.993 (every row), paired new/old mean SE 0.805; coverage
  0.95 / 0.91 / 0.91, 0.94 on the centred error (this sample's bias 0.046 against the committed
  0.026). Trial study, 200 draws per CV cell: new/old mean SE 0.95 to 1.00; e1 1.045 -> 0.995; no
  cell moved more than 2% except e1 (-5%) and a4 (-3%). Cells under 0.9 or 0.93 coverage (a1b,
  a3, h2_trial; b1y the reported stress row) read the same with the old SE (paired ratios 0.98 to
  1.00); a1b, a3 and h2_trial pass at 2,800 committed replicates, so 200-draw noise, and b1y's
  0.84 / 0.905 matches its committed 0.885 / 0.890 (the known super-efficiency cost).
- **Studies.** Result-determining for every CV-form row: the trial and selective studies need a
  rerun (already pending from the stratified-folds change). The trial notebook's printed numbers
  do not move.

## S6 red-cell diagnosis 2: s6_cv bias leg (2026-11-10)

Run: branch `claude/x90-selective-red-run-2` @ 8f2a91a5 (code 11e46810, declared at c6f9e51c),
R = 2,400, n = 3,200. s6_cv bias 0.0290 (99% 0.0215 to 0.0364, margin 0.0355), standardized
0.204; coverage 0.937 and SE ratio 0.953 pass. s6_pooled passes (bias 0.0129, 0.103 sd).

**Reading: no defect; a finite-sample term of the CV form. Route: publish red under
`reporting` with an owner row, declared before any repeat run.**

Artifacts.
- (i) Projection gap is small: mean projection truth 1.50352 (gap +0.0035, 0.025 sd) for s6_cv,
  1.50327 for s6_pooled; projection coverage 0.939 [0.925, 0.951]. Against the projection the CV
  bias is still 0.025 (0.18 sd).
- (iv) Run 1 (bd99bbd4, unstratified folds) vs run 2 on the same draws: s6_cv per-replicate
  correlation 0.76, mean shift +0.0032 (se 0.0020); s6_pooled shift +0.00003. The bias was
  there in run 1 (0.0257) and passed only because its interval stopped at 0.0331 < 0.0352.
- s6_cv and s6_pooled use different draws; CV minus pooled 0.0161 (se 0.0038).

Proxy: replicates 0 to 99 of s6_cv refitted with the study's seeds (Linux, 1 core each;
estimates match the committed ones to 5.3e-4), with the pooled form fitted on the same draws and
folds (outer nuisances cached, so identical), and `_target_cv` inputs captured so the targeting
replays offline. Committed bias of this sample is 0.0457 (the high-bias draws noted before), so
read the paired columns. Scripts `/tmp/claude-0/x90-red2/{proxy,analyze,trial_proxy}.py`
(scratch, deleted).

| CV step direction | bias | minus current | minus pooled | sd | mean SE | SE ratio | cover |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T_v (current, decision 17) | +0.0457 | 0 | +0.0196 (0.0084) | 0.139 | 0.1375 | 0.99 | 0.91 |
| every row (the variance's d) | +0.0401 | -0.0056 (0.0046) | +0.0140 (0.0046) | 0.115 | 0.139 | 1.21 | 0.94 |
| V_v, empirical I | -0.0023 | -0.0480 (0.0128) | -0.0283 (0.0093) | 0.136 | 0.140 | 1.03 | 0.93 |
| V_v, model I (App C's P*_{n,v}) | +0.0531 | +0.0074 (0.0066) | +0.0270 (0.0057) | 0.123 | 0.139 | 1.13 | 0.94 |
| pooled form, same draws | +0.0261 | | | 0.112 | 0.120 | 1.07 | 0.96 |

- (iii) The T_v step does leave the validation score unsolved: along the every-row direction
  P_n D_bias = -0.089 SE on average (sd 0.36 SE), along the V_v empirical direction -0.40 SE
  (se 0.09). rho_S = 0.89 (validation), 0.86 at P0. The every-row residual explains CV minus
  pooled per draw (r = -0.93) and solving it moves the estimate by -0.77 x the residual
  (r = 0.99). But it is mostly spread, not mean: solving it along a consistent direction
  removes 17% of the sd and only 0.006 of the bias, and App C's literal P*_{n,v} direction
  (model-based information on V_v) raises the bias.
- The V_v empirical direction is exactly the validation-fold relaxed refit for the target
  functional (m_V'(beta* - beta_0) = m_V' I_V^{-1} S_V(beta_0) identically), App C's option 5. Its
  bias reduction is an O(K/n_v) term of the opposite sign (K = 36.8 bias columns, n_v = 640): it
  sits 0.028 below the pooled form, whose beta remainder is also exactly zero. It is unstable
  where the columns are nearly collinear: trial study e1, 200 draws, sd 0.0699 -> 0.0793, SE
  ratio 0.97 -> 0.86, coverage 0.95 -> 0.89. Adopting it would pick a first-order-equivalent
  variant by its finite-sample offset on the gated law.
- (ii) T_v refit bias is close to the pooled refit's: -m0_S'(beta_S,refit - beta_S,0) = -0.026
  (cv, fold mean) vs -0.022 (pooled); effect parts +0.012 both. Pair-excluded nuisances do not
  make the selection-fold refit materially worse; the CV form's extra bias enters through the
  targeting's K/n_v terms, not a first-order term.
- Trial study, 200 draws per CV cell (a0, a1b, a3_pi, h2_trial, e1): every-row step changes
  the estimate by <= 0.0014 and the sd by <= 1%; nothing there moves.

Owner-row text proposal (not yet in the roadmap): `X90-cv-finite-sample` holds the s6_cv bias
row: the CV form's targeting with ~37 selected bias columns on n/V = 640 validation rows carries
an O(K/n_v) bias of about 0.2 sd (0.13 sd above the pooled form on the same draws); no defect;
standing record of a reading. Follow-up worth an ask (not a fix of this cell): the every-row step
direction removes 17% of the CV form's sd on S6 but then the SE overstates (ratio 1.21), so it
needs its own variance reading before adoption.
