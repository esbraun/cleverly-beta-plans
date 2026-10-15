# X58 plan: per-arm outcome-adaptive C-TMLE intervals with a parametric outcome

Rev 2, 2026-10-14. Cloud session qm2csl (thread "Plan per-arm OAT intervals"). Code read at
`cleverly-tmle` `507aa11` (main after #299, which added the X58 row). Every `file:line` anchor
below is at that commit. Inputs: Eric's `PER_ARM_OAT_BETA_ROADMAP_PLAN.md` (project upload,
2026-10-14), the roadmap row `docs/roadmap.md:922-1060`, F19 (`docs/roadmap.md:1890-2000`), the
hard-stop review rows `docs/technical-reference/hard-stop-review.md:82-86,175`, the oracle
diagnostic `tests/diagnostics/x17_generated_design/run.py` and its `reading.txt`, and RM42-plan.md
section 9 (RM42b). Probes and logs: `reviews/x58/`. Rev 1 is kept as
`reviews/x58/X58-plan-rev1.md`. Rev 2 remediates the Opus high review `X58-plan-review.md`
(0 blocker, 8 major, 15 minor, 6 nits; review probes in `reviews/x58/review/`). Section 10 is the
remediation log, one row per finding.

Decisions already made and not reopened: X58 owns the plain per-arm parametric cells and X52 (b)
keeps the strata and missing-data cells (Eric, "Move to X58", #299); the Python calibration study
gates the merge and any R comparison does not block (Eric, 2026-10-14 20:16); the best theoretical
option wins over study cost; no backward compatibility; plans never enter `cleverly-tmle`.

**Summary of the result.** The fitted per-arm estimator with a parametric outcome model and a
parametric adaptive mechanism is a finite-dimensional stacked Z-estimator. Its influence curve is
`-A^{-1} U` over the stacked equations of the outcome fit, each arm's mechanism fit, each arm's
fluctuation and each arm's average. That curve needs **no full mechanism `g_0`**: every Jacobian
block is a sample average of observed quantities. Under a correct outcome model it reduces exactly
to the oracle diagnostic's `D_plugin + c_a' IF_beta` when the mechanism model holds for the
projection, and to the same form with a factor `kappa_a` on the residual term otherwise.

Evidence so far. A hand-built stack reproduces the `CTMLE` point estimate to 1.2e-14. Law-level
quadrature gives the asymptotic ATE SD `sqrt(n) sd = 1.1234` on `binary_active`; the shipped
curve's is 0.9494 (ratio 0.845, the registered deficit). The review's 4,000-draw Monte Carlo per
size reads ATE SE ratios of 1.002, 0.992 and 1.008 at n = 500, 1,500 and 6,000 (99% intervals
[0.974, 1.030], [0.963, 1.025], [0.982, 1.038]), coverage 0.946, 0.945 and 0.955; the shipped
curve reads SE ratios 0.848, 0.838 and 0.852 (`review/mc_large.log`). Under two wrong outcome
models the stack covers its limit `psi*` at 0.950 to 0.959 (`review/mc_pseudo_true.log`). An
independent finite-difference Jacobian agrees with the analytic one to 4e-9 relative on every
nonzero block (`review/fd_jacobian.log`). The joint-equation route is chosen; the full-mechanism
route is dominated and is not built.

---

## 0. Sources read

| source | locator | what it gives | read? |
| --- | --- | --- | --- |
| Saul and Hudgens (2020), "The calculus of M-estimation in R with geex", *Journal of Statistical Software* 92(2), doi:10.18637/jss.v092.i02 | Section 2, pp. 2-3 (`V = A^{-1} B A^{-T}`); eq. (2), the empirical sandwich with the sample-average Jacobian; Section 3.5, Example 5, p. 6, eq. (4), a stack whose later block reads the earlier block's parameters | the stacked estimating equation and its sample sandwich, for exactly the triangular structure of 2.1 | **read first-hand from the published PDF by the local research session** (relayed 2026-10-14 21:18Z; `reviews/x58/citations.md`) |
| Stefanski and Boos (2002), "The calculus of M-estimation", *The American Statistician* 56(1):29-38 | Section 1 (partial M-estimators, made M-estimators by stacking); Section 3, the instrumental-variable two-stage example and the lower-triangular `A` | the two-stage structure | read by the research session from the submitted version (Mimeo 2528). Section-level locators only; published pages not verified, so the docs cite sections, not pages |
| van der Vaart (1998), *Asymptotic Statistics*, Theorem 5.21, Section 5.3, p. 52 | a Z-estimator is asymptotically linear under a Lipschitz condition `||U_t1 - U_t2|| <= Udot ||t1 - t2||` with `P Udot^2 < inf`, `P ||U_theta*||^2 < inf`, differentiability of `theta -> P U_theta` at `theta*` with a nonsingular derivative, consistency, and `P_n U(theta_n) = o_P(n^{-1/2})` | the step that admits the clip kinks (2.6) | verified by the research session through secondary sources (arXiv 2011.12858; a Berkeley Stat 210B lecture), not the book. The docs cite the theorem and page; the wording is checked against the book before any verbatim quote (section 8, Q4) |
| Benkeser, Cai and van der Laan (2020), *Statistical Science* 35(3):484-494; arXiv:1901.05056v1 | Theorem 1 and condition (v); Appendix F of the preprint; Section 6 | the base construction per arm, and why the shipped curve omits a first-order term | through the repository's own reading (`docs/roadmap.md:1925-1950`). X58 uses no locator from it for a claim |
| Repository code at `507aa11` | every anchor in section 3 | the shipped per-arm design, targeting and status machinery | read (review re-checked the stage table against `ctmle.py:1466-1603,2617-2729`, `targeting.py:281-470`, `fluctuation/iterative.py:484-616,675-686`) |

## 1. Scope

### 1.1 Parts and pull requests

| PR | parts | study | why split |
| --- | --- | --- | --- |
| X58a | (a), plus the binary `rr` and `or` (review M8): binary treatment, in sample, `ey0`, `ey1`, `ate`, `rr`, `or` and the arm covariance; the learner contract, the stacked curve, the support predicate, the status and the per-parameter failure status | `ctmle-oat-per-arm-parametric` | (a) carries every new mechanism. `ratio()` and `contrast()` inherit the status (`estimators/base.py:942-1080`), so an admitted fit publishes `rr` and `or` anyway; they enter X58a with their own witness and cell rather than leak |
| X58b | (b) more arms, `par`, `paf`, the simultaneous band; (c) cross-fitting with parametric learners and `repeats` above 1; (d) fixed known weights | `ctmle-oat-per-arm-parametric-extensions` | each part changes one map of contributions (2.9) and reuses X58a's stack |

Both PRs are Python only.

### 1.2 What ships in X58a

A per-arm `CTMLE(strategy="oat")` fit supplies `std_error`, `ci`, `pvalue` and the arm covariance
when the support predicate (3.3) admits it. The predicate is an allow-list over every constructor
option; anything not listed is refused.

| axis | admitted value |
| --- | --- |
| design | `strategy="oat"`, `oat_design="per_arm"` |
| outcome learner | exactly `ParametricOutcome` (3.1): an unpenalized logistic GLM on a declared feature map from a fixed vocabulary. Binary `Y`, or a bounded outcome with declared `q_bounds` (quasi-binomial on the scaled outcome) |
| mechanism learner | exactly `ParametricMechanism` (3.1): an unpenalized logistic regression of `1{A = a}` on a declared differentiable basis of the arm's prediction, by default the cubic in `logit q` of the registered studies |
| treatment | binary |
| data | independent rows, complete outcomes and treatment, no `strata=`, no weights, no `id=` |
| fitting | `cross_fit=False`, `repeats=1`, `cv_evaluation=False`, `targeting_scheme="pooled"` |
| targeting | `targeting="iterative"`, `fluctuation="logistic"`, `target_weights=False`; any declared `g_bounds` or `"auto"`; any `alpha` (2.6) |
| options at their defaults | `screen_treatment=False` (it wraps the mechanism learner), no `interventions`, `policies`, `incremental`, `msm`, `learned_rule` |
| target | any subset of `ey0`, `ey1`, `ate`, `rr`, `or`; and `ratio()`, `contrast()` of the arm means |
| simultaneous band | withheld with a stated line until X58b |
| bootstrap | stays a diagnostic (`CTMLE._bootstrap_inferential` keeps `False`) |

Every other `oat` fit keeps `generated_design_plugin`, unchanged.

### 1.3 What stays out

| claim | owner | why |
| --- | --- | --- |
| a flexible outcome learner, or any learner without a coefficient influence function | F19 | no finite-dimensional stack |
| the shared multinomial design | X52 (c) parametric; F19 nonparametric | a different design |
| strata, a missing outcome, a missing treatment with the per-arm design | X52 (b) | decided by Eric (#299) |
| clusters (`id=`) | X52 (d) | few-cluster rules |
| locally uniform coverage of the arm mean over the nonparametric model | F19 | the claim for `psi_0` is regular only in the declared outcome model (2.8) |
| an efficiency or superefficiency claim | none | the plan claims none (2.8) |
| lifting `KNOWN_CTMLE_REFUSAL` | stays | the chosen route needs no `g_0` (2.5) |

## 2. Theory

### 2.1 The fitted estimator as a stack

Binary `A`, arms `a in {0, 1}`, outcome on `[0, 1]` (a binary `Y`, or the outcome scaled by the
declared `q_bounds`). `x(A, W)` is the declared outcome feature row; `x_a(W) = x(a, W)`. The fit
(`ctmle.py:1466-1603`, `_fit_per_arm_factors` at `ctmle.py:2617-2729`, `targeting.py:281-470`,
`fluctuation/iterative.py:484-686`) runs five stages:

| stage | parameter | estimating function for one row |
| --- | --- | --- |
| outcome GLM | `beta` (dimension `p`) | `U_beta = x(A, W) (Y - expit(x(A, W)' beta))` |
| arm `a` mechanism | `gamma_a` (dimension `r`) | `U_gamma_a = phi(q_a) (R_a - G_a)`, with `q_a = expit(x_a' beta)`, `R_a = 1{A = a}`, `G_a = clip(expit(phi(q_a)' gamma_a), 0, 1)` (the prediction clip at `ctmle.py:2715-2717`, inactive for a logistic model) |
| bounds | none | `G~_a = clip(G_a, lo, hi)`, `H_a = 1 / G~_a` |
| arm `a` fluctuation | `eps_a` | `U_eps_a = R_a H_a (Y - Q*_a)`, with `Q*_a = clip(expit(logit(clip(q_a, 1 - alpha, alpha)) + eps_a H_a), 1 - alpha, alpha)`: the inner clip before the logit and the outer re-shrink after each step (`fluctuation/iterative.py:572,675-686`) |
| arm `a` average | `psi_a` | `U_psi_a = Q*_a - psi_a` |

On a row where the outer re-shrink binds, `Q*_a` depends on the path of solver steps, not only on
the final `eps_a` (review m1). The stack therefore carries the outer indicator in the Jacobian
(`dQ*/d(.) = 0` on that row), and the curve module counts those rows. When the count is nonzero,
the estimate takes the per-parameter failure status of 3.5, because the equation the solver met is
then not a function of `eps_a` alone.

The K-column fluctuation has disjoint column supports (`ctmle.py:1484-1487`), so each arm's `eps_a`
solves its own equation. `phi` is the declared basis; for the studied learner
`phi(q) = (1, l, l^2, l^3)` with `l = logit(clip(q, 1e-6, 1 - 1e-6))`. The arm-specific `gamma_a`
reads `beta` through `q_a`: the generated regressor.

`theta = (beta, gamma_0, eps_0, gamma_1, eps_1, psi_0, psi_1)` solves `P_n U(theta) = 0`, a square
system of fixed dimension `p + 2r + 4`. Its Jacobian `A = E[dU / dtheta']` is block lower
triangular in that order (Stefanski and Boos 2002, Section 3).

### 2.2 The curve

Under 2.7, `theta_n - theta* = P_n IF + o_P(n^{-1/2})` with `IF = -A^{-1} U(theta*)` (van der
Vaart 1998, Theorem 5.21), and `psi_a`'s row of `IF` is the curve of the reported arm mean. The
estimated curve is `-A_n^{-1} U_i(theta_n)` with `A_n = P_n dU/dtheta'(theta_n)`, every block
analytic (3.2), as in Saul and Hudgens (2020), eq. (2). The ATE curve is the difference of the arm
rows. `rr` and `or` take the delta method on the two arm rows, which `smooth_contrast` already
applies; the arm covariance is the sample covariance of the two rows divided by `n`.

**No block needs `g_0`.** Every block is a sample average of `x`, `phi`, `R_a`, `Y`, `q_a`, `G_a`,
`Q*_a` and their derivatives. Where a population term reads `g_0`, the sample block reads `R_a`,
whose conditional mean given `W` is `g_0(a | W)`. This confirms the roadmap's open point
(`docs/roadmap.md:1004`): the sample Jacobian estimates `c_a` from the observed treatment.

### 2.3 Closed form, and what each term is

Write `q = q_a(W)`, `G = G~_a` at the limit, `v = q(1 - q)`, `d_a = E[v x_a]`,
`e_a = E[(g_0 / G) v x_a]` (sample form `P_n[R_a H_a v x_a]`), and

`kappa_a = E[v / G] / E[g_0 v / G^2]` (sample form `P_n[v H_a] / P_n[R_a v H_a^2]`).

**Correct outcome model** (`Qbar_0(a, W) = expit(x_a' beta*)`). Then `eps_a* = 0` and `Q*_a = q`.
The blocks `dU_eps / dgamma`, `dU_psi / dgamma` and the paths of `beta` through `G` carry a factor
`eps*` or `E[Y - q | A = a, W]`, so they vanish, and `A_{eps,beta} = -e_a` exactly. The triangular
solve gives

`IF_psi_a = (q - psi_a) + kappa_a R_a H_a (Y - q) + (d_a - kappa_a e_a)' IF_beta`.

When the mechanism model holds for the projection and no bound binds, `G = P(A = a | q)`, the tower
property gives `kappa_a = 1`, and `d_a - e_a = E[(1 - g_0 / G) v x_a] = c_a`: exactly the oracle
diagnostic (`tests/diagnostics/x17_generated_design/run.py:72-96`), with its `g_0` replaced by the
observed `R_a`.

**Wrong outcome model.** `eps_a* != 0` and every block enters; the curve is the general
`-A^{-1} U`, and it covers its own limit `psi*` (2.8).

The quadrature (`quad_study_law.log`, `quad_witness_laws.log`, `review/fd_clip_mask.log`) measures
each term's share of the asymptotic ATE SD by zeroing it:

| law and fit | full `sqrt(n)` SD | shipped curve (ratio) | zero `c' IF_beta` | zero `gamma` blocks | `kappa_a` | force `kappa = 1` |
| --- | --- | --- | --- | --- | --- | --- |
| `binary_active`, correct `Q`, cubic `G` | 1.1234 | 0.9494 (0.845) | 0.845 | 1.0000 | 1.000, 1.000 | 1.0000 |
| same, `Q` without `W1` | 1.1369 | 0.9788 (0.861) | 0.861 | 0.9998 | 1.000, 1.000 | 1.0000 |
| U-shaped `g_0` in `W1`, correct `Q`, cubic `G` | 1.0453 | 1.0357 (0.991) | 0.965 | 1.0000 | 0.937, 1.010 | 1.0097 |
| steep `g_0`, `g_bounds = (0.05, 0.95)`, 12.4% clipped, correct `Q` | 1.2048 | 1.0847 (0.900) | 0.954 | 1.0000 | 1.058, 1.062 | 0.9904 |
| L3: steep `g_0`, `(0.05, 0.95)`, no intercept column in `x` (`eps0* = -0.049`) | 1.1696 | | 1.0045 | 1.0057 | | 0.9552 |

Readings. The generated-design term `c' IF_beta` carries the registered deficit (0.845 against the
measured 0.83 to 0.88). The `gamma` and `beta`-through-`G` contributions are below 0.6% of the SD on
every law tried, including `eps0* = -0.10`: their contributions to the `eps` and `psi` rows nearly
cancel (review n2), so their size is not a consequence of `eps*` being small. `kappa_a` departs from
1 when the mechanism model misses the projection or a bound binds; it moves the ATE SD by up to 4.5%
(L3) and an arm SD by up to 2% (`review/kappa_arm_effect.log`). The code carries every block; 4.2
gives each a witness on a law where it is nonzero, and no study cell is asked to see a term below
its band.

On `binary_active` the generated-design term is large because the outcome design includes the
instrument `W3`. A correct design on `(W1, W2)` alone reads an SD ratio of 0.994 against the
shipped curve. The term grows with outcome-model coefficients that are noise for `Qbar_0` but
correlated with `A`. The docs say this.

### 2.4 Eligibility map

Every step is in the standard-step table (`docs/roadmap.md:380-390`).

| step | standard step | where |
| --- | --- | --- |
| one binary mechanism per arm on `1{A = a}` | an indicator reduction | 2.1 |
| outcome, mechanism, fluctuation and average as one system | a stacked estimating equation (Saul and Hudgens 2020) | 2.1, 2.2 |
| the arm means to the ATE | linearity | 2.2 |
| the arm means jointly | a fixed-dimension stack | 2.2 |
| `rr` and `or` | the delta method | 2.2 |
| the outcome scale map (declared `q_bounds`, a known affine map) | the chain rule | 3.1 |
| more than two arms, `par`, `paf` (X58b) | an indicator reduction per arm, a fixed-dimension stack, the delta method | 2.9 |
| cross-fitting with parametric learners (X58b) | a finite partition, then linearity | 2.9 |
| fixed known weights (X58b) | the chain rule with a known weight | 2.9 |

No step needs Theorem 1 of Benkeser et al. or its condition (v).

### 2.5 The two routes, compared

| | full mechanism (`g_0` known or modelled) | joint estimating equation (chosen) |
| --- | --- | --- |
| what it adds to the shipped curve | `c_a' IF_beta` with `c_a` from `g_0`, and nothing for `kappa` | every block of `-A^{-1} U` |
| extra input | a declared `g_0`, or a further mechanism model whose fit must enter the stack | none |
| correct when | the outcome model is correct **and** `kappa_a = 1` | the conditions of 2.7 |
| what the interval covers | `psi_0` under a correct outcome model only. Knowing `g_0` does not move `psi*`: the design is `G~`, not `g_0` (2.8) | `psi*`, which equals `psi_0` under a correct outcome model or when `G~*_a = g_0` (2.8) |
| code | lift `KNOWN_CTMLE_REFUSAL` for the curve, a new declaration path | one module of analytic blocks |

The full-mechanism route is dominated on every row and is not built. The x17 diagnostic stays as
an oracle cross-check (W3).

### 2.6 Clips and bounds

Four clips act on the stack: `g_bounds` on `G_a`; `alpha` on `q_a` before the logit; the outer
re-shrink of `Q*_a` (2.1); and the basis clip of `logit q`. Each is Lipschitz, with a derivative of
0 or 1 off a kink. The Jacobian carries the indicator of the unclipped side.

Condition C-clip: at `theta*`, no kink has positive probability:
`P(G_{gamma*}(q*(W)) in {lo, hi}) = 0`, `P(q*(W) in {1 - alpha, alpha}) = 0`,
`P(Q*_a(W) in {1 - alpha, alpha}) = 0`, and the same for the basis clip. With a continuous `W` and
a nonconstant index this holds; with a discrete `W` it can fail, and the docs say so. Under C-clip,
`theta -> P U_theta` is differentiable at `theta*`, as Theorem 5.21 requires, and `A_n` is
consistent for `A` (a Glivenko-Cantelli class of indicator-times-smooth functions, continuous at
`theta*` by C-clip). A binding bound is then inside the theory: it changes `kappa_a`, and the
binding-bound cell measures calibration there (5.2). `alpha` has no default restriction: any
`alpha` is admitted under C-clip (review n5).

`g_bounds="auto"` resolves to `lo_n`, which decreases with `n` (`utils/bounds.py:97-118`). The
stack treats the resolved bounds as constants of the fit, which is exact for the fit. Two
consequences go in the docs and the summary (review m4). The limit needs `G*_a` bounded away from 0
and 1, because `lo_n -> 0`. With a wrong outcome model, `psi*_n` can move with `n` while the bound
binds on some rows. One study cell runs `"auto"` (5.2).

### 2.7 Conditions of the claim

Stated for Theorem 5.21 (review m3).

| condition | text |
| --- | --- |
| C-model | the declared feature map and basis are fixed before the fit (a fixed vocabulary, 3.1), of fixed dimension, and the GLMs are unpenalized |
| C-id | a unique `theta*` solves `P U(theta) = 0`; `A(theta*)` is nonsingular; the MLEs exist with probability tending to one (no separation) |
| C-consistency | `theta_n -> theta*` in probability. Each stage is a concave log-likelihood (`beta`, `gamma_a`) or a monotone one-dimensional score (`eps_a`), so consistency follows stage by stage under C-id |
| C-Lipschitz | on a neighbourhood of `theta*`, `||U_t1 - U_t2|| <= Udot ||t1 - t2||` with `P Udot^2 < inf`, and `P ||U_theta*||^2 < inf`. The outcome score's constant is of order `||x||^2`, so `E ||x||^4 < inf` and `E ||phi||^4 < inf` near `theta*`; `G*_a` bounded away from 0 and 1 when `g_bounds="auto"` |
| C-clip | 2.6 |
| C-solve | each fluctuation score is solved to `o_P(n^{-1/2})`: `Fluctuation.converged` with the absolute score at the realised `n` (`fluctuation/iterative.py:579-584`; review m2) |
| C-psi0 | for coverage of `psi_0`: the outcome model is correct, or `G~*_a = g_0(a | .)` for each arm |

C-id and C-solve can fail on one sample. 3.5 turns each failure into a per-parameter status.

### 2.8 What the interval covers, regularity, efficiency

The limit is `psi_a* = E[Q*_a(W)]` at `theta*`, with `eps_a*` solving
`E[(g_0 / G~*_a)(Qbar_0(a, .) - Q*_a)] = 0`. So
`psi_a* - psi_0a = E[(1 - g_0 / G~*_a)(Q*_a - Qbar_0(a, .))]`. It is zero when the outcome model is
correct (then `Q*_a = Qbar_0`) or when `G~*_a = g_0(a | .)` after the clip, and generally not
otherwise. With `W1` dropped from `Q`, `psi* = (0.4041, 0.5959)` against
`psi_0 = (0.4407, 0.5593)` (W-a), and the stack covers `psi*` at 0.954 to 0.959 while covering
`psi_0` at 0.30 to 0.56 (`review/mc_pseudo_true.log`).

`psi*(P)` is defined by smooth equations, so it is pathwise differentiable in the nonparametric
model under 2.7, and the stack is asymptotically linear with that gradient. The estimator is
therefore regular for `psi*`, and its coverage of `psi*` is locally uniform near each `P` that meets
2.7 (review n4). For the arm mean `psi_0`, which differs from `psi*` off the outcome model, the
claim is regular only within the model where the outcome GLM holds; F19 keeps uniformity over the
nonparametric model.

No efficiency claim. Within the parametric outcome model the g-computation plug-in
`P_n expit(x_a' beta_n)` has curve `(q - psi) + d_a' IF_beta`, so the OAT estimator is not more
efficient than it there. The docs report the measured SDs only.

### 2.9 The changed contributions for X58b

| part | change to the stack | new witness |
| --- | --- | --- |
| (b) `K` arms | one `gamma_a`, `eps_a`, `psi_a` per arm; the outcome features carry `K - 1` indicators | the `K = 3` exact-law checks (W0, W1, W4 on a three-arm grid) |
| (b) `par`, `paf` | add `U_obs = Y - psi_obs` to the stack, then the delta method | the stacked `ey_obs` row equals `Y - P_n Y` exactly |
| (b) band | the multiplier band on the corrected stacked curves | a mutation that feeds the shipped curve fails the band witness |
| (c) cross-fitting, `V` folds | for fold `v`, `beta_{-v}` and `gamma_{-v}` solve the training-fold equations (`gamma_{-v}` reads `beta_{-v}` on its own training rows, so its expansion carries the generated-regressor term inside `P_{n,-v}`); `eps` pools the out-of-fold rows; `psi` is the whole-sample plug-in (`ctmle.py:1605-1768`). With fold sizes that differ by at most one row, row `i` enters the training fits with total weight `sum_{v != v(i)} (n_v / n) / (n - n_v) = (1/n)(1 + O(V / n))`, so `sum_v (n_v / n) P_{n,-v} IF = P_n IF + O_P(V n^{-3/2})`. The held-out empirical-process terms are `o_P(n^{-1/2})`: each fold's nuisances are independent of its rows and `U` is Lipschitz. The curve has the in-sample form, at fold-specific fits and averaged Jacobians | an exact fold-weight witness on unequal folds; a mutation that uses the in-sample `beta` in the held-out curve fails |
| (c) `repeats` | each draw is first-order equivalent to one linear term, so the median is; the shipped split-adjusted median variance applies | the per-draw identity witness of X46's pattern |
| (d) fixed known weights | every equation weighted by `w`, and `psi_a` as the `w`-normalized mean; the curve is the weight-tilted law's | the weighted exact-law checks on `BINARY_WEIGHTED` |

Part (c) is the "explicit map of the fold-specific coefficient contributions, and a written
expansion" that the roadmap requires (`docs/roadmap.md:989`). X58b writes it into the theory page
before its study is declared.

### 2.10 Linear-remainder verdict

AGENT-BRIEF requires each interval plan to say whether its remainder is linear in a nuisance error
because a reduced regression is fitted on an estimated index. That pattern is this row's subject,
and the stack removes it: the index `q_a = expit(x_a' beta_n)` is finite-dimensional, and its
estimation error enters through the `beta` column of `A`, which the curve keeps. The remainder is
second order in `theta_n - theta*`. The verdict is **exposed by construction, and corrected**.
Every study cell estimates the index, so the brief's non-H1 cell is every cell.

## 3. Code

### 3.1 The learner contract

New public learners in `cleverly.learners` (names provisional):

| class | fit | exposes |
| --- | --- | --- |
| `ParametricOutcome(features="arm_interactions")` | unpenalized logistic GLM by Newton steps on `features(design)`; binary `y`, or `y` in `[0, 1]` (quasi-binomial) | `coef_`, `features(design)`, `predict_proba`, `converged_`, the final score norm |
| `ParametricMechanism(basis=LogitPolynomial(3))` | unpenalized logistic regression of an indicator on `basis(q)` | `coef_`, `basis(q)`, `basis.derivative(q)` (zero where its clip binds), `converged_`, the final score norm |

`features` takes a fixed vocabulary: `"main_terms"`, `"arm_interactions"` (the study's
`[I, W, I x W]`, `tests/studies/oat_per_arm_laws.py:213`), `"arm_interactions_no_intercept"` (the
witness design) and a polynomial expansion of declared degree. A callable is not admitted, because
it can be data-dependent (knots at quantiles) and the predicate cannot tell (review m8). A bounded
outcome fits on `(Y - lower) / (upper - lower)` with the declared `q_bounds`; a data-derived scale
is not admitted.

Both learners solve on internally equilibrated columns (each column scaled to unit RMS, then
mapped back), so their convergence and conditioning tests are invariant to the scale of the basis
(`|l|` reaches 13.8 at the basis clip; review m15). They refuse at fit time, with a `DataError`
that names separation as the usual cause, when Newton does not converge or the equilibrated
information matrix has a reciprocal condition number below `1e-12`. They are deterministic and
pickle by value.

**Plumbing (review m5).** At `507aa11` the fitted clones are discarded (`ctmle.py:2712-2720`) and
`NuisanceEstimates` has no model field (`_nuisance.py:486-514`). Each learner publishes `coef_`,
the convergence flag and the score norm in its `diagnostics_`, which the per-arm path already keeps
per arm (`ctmle.py:2718-2720`); the outcome learner's diagnostics are kept the same way. The stack
reads the coefficients from there and the arrays from the nuisance. No refit.

The point estimate must not move: W7 (4.2) pins `psi` within `1e-8` against the study pipelines,
which carries the `drtmle` parity of `ctmle-oat-per-arm` to the admitted configuration.

### 3.2 The stacked curve

A private module `cleverly/estimators/_oat_stack.py`:

- `stacked_blocks(...)` builds `U_i` and the analytic `A_n` blocks of 2.1, with every clip
  indicator of 2.6 (the review's independent FD check is the reference implementation;
  `reviews/x58/review/fd_jacobian.py`).
- `corrected_curves(...)` returns the `psi` rows of `-A_n^{-1} U_i` on the outcome scale (times the
  scaler range, as the shipped curves are), one per arm.
- The solve walks the triangular blocks in order with `numpy.linalg.solve` on equilibrated
  diagonal blocks, and records each block's reciprocal condition number.

### 3.3 The support predicate

`per_arm_design_admits` and the flag `OAT_PER_ARM_INFERENTIAL` are removed. A new
`per_arm_parametric_support(estimator, data) -> SupportVerdict` reads only the configuration and
the prepared data. It is an allow-list (1.2): every constructor option of `TMLE` and `CTMLE`
(`tmle.py:825-880`, `ctmle.py:1033-1075`) appears in it with its admitted values, and a test fails
when a new option is added without an entry. Learner types are checked exactly
(`type(learner) is ParametricOutcome`), so a subclass that overrides `fit` is refused. The verdict
names the admitted part or the first unmet axis, which the summary prints. `CTMLE._inference_status`
(`ctmle.py:894-946`) calls it where it called the old key. An admitted fit takes the supplying
status (`"influence_curve"`), and after RM42b the supplying status with its support row's label.

Every reader of the old flag or key moves in the same PR (review m7):

| place | change |
| --- | --- |
| `src/cleverly/_inference_status.py:246` | the `generated_design_plugin` reason names the predicate |
| `src/cleverly/estimators/ctmle.py:119,327,338,346-470,894-946` | docstrings, `__all__`, the key, the status |
| `tests/unit/test_outcome_adaptive_status.py`, `test_outcome_adaptive_per_arm.py`, `test_outcome_adaptive_per_arm_extensions.py`, `test_estimated_weight_status.py`, `test_ctmle_oat_per_arm_study_design.py` | rewritten against the predicate |
| `tests/studies/canonical_ctmle_oat_per_arm.py:38,158,283,287,299` and `ctmle_oat_per_arm_properties.py:384-391,576` | the study's revert-flag text and its band hook (below) |
| `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle.md:164`, `collaborative-tmle.md:310,355` | text |
| `tests/canonical/drtmle_oat_per_arm/manifest.json:25,118` | **unchanged**: it records what ran |

The old study's band cell forces the status for one fit. After the flag goes, the study builds
that cell's band from the plug-in curves with the public band function, not through the status
(which would start the stack, and the stack needs the parametric learners). A 20-seed A/B replay of
the cell must be bit-identical before and after. Module hashes are not gated, so no provenance row
is expected; `tests/canonical/provenance-revisions.md` records it if a gated hash moves.

**RM42b dependency (review m9).** RM42-plan 9.3 keys a support row on target, estimator, outcome,
weighting, splitting, inference and pinned options, with no learner axis. X58 needs one: the
learner class of each nuisance. The requirement goes to the RM42 thread now (7, step 0). The
predicate and the stack do not depend on RM42b; only the support row and its label do.

### 3.4 Curves on the result

Review m6 is adopted. On an admitted fit, `influence_curve` is the corrected curve, and
`std_error`, `ci`, `plugin_std_error` and `plugin_interval` all read it, which keeps the documented
invariant that `plugin_std_error` is `std_error` on an inferential estimate
(`inference/influence.py:812-818`). The shipped adaptive-propensity SE of an admitted fit goes to a
diagnostics entry (`ctmle.shipped_curve_std_error`) for comparison. No registered study fit is
admitted (each uses sklearn pipelines), so `reported_inference` (`schema.py:46-76`) returns the same
numbers for every registered study, and the new study reads through it unchanged.

### 3.5 Numerical failures: a per-parameter status

Review M7 is adopted. A failed stack on one fit is not a theory gap and not a refusal of the fit.
It takes a new **parameter status**, `stack_failure_plugin`, beside `constant_node_plugin` in
`PARAMETER_STATUSES` (`_inference_status.py:296-339`). That mechanism already reads one fitted
quantity, and `smooth_contrast` and `median_estimates` already propagate a parameter status to
every derived estimate (`docs/architecture-invariants.md:148-162`), so `ratio()`, `contrast()`,
`covariance()`, the band, `to_dict`, `summary()` and `save()` all withhold the interval without new
paths.

| failure | where detected | behaviour |
| --- | --- | --- |
| outcome or mechanism MLE does not converge, or separation | the learner (3.1) | the fit refuses with `DataError` (recorded, not fatal, in the study harness, `validation/_failures.py:30-50`) |
| a diagonal block of `A_n` has an equilibrated reciprocal condition number below `1e-12` | `_oat_stack` | the affected estimates take `stack_failure_plugin`; their curve is the shipped curve, so `plugin_*` stay a diagnostic; the record names the block and the number |
| `Fluctuation.converged` is false, or the absolute score exceeds the bar of C-solve | `_oat_stack` | the same status, naming the score |
| the outer re-shrink of `Q*` binds on any row (2.1) | `_oat_stack` | the same status, naming the row count |
| `g_bounds`, `alpha` or the basis clip binds on some rows | `_oat_stack` | no status change: the indicator is in the Jacobian (2.6). The summary prints the clipped share per arm |

The reason code of the `StatusRecord` is chosen with the RM42a owner (numerical failure is not
`INFERENCE_GAP`; 7, step 0). The study pilot measures the rates of separation refusals and of this
status at every size, and the declaration fixes the replicate policy for the `n = 500` rung: a
replicate whose fit refuses or takes the status counts as a failure of the cell's estimator, is
recorded, and is not redrawn; the declared cell budget includes the measured rate.

### 3.6 Persistence and output

`result.save()` and `cleverly.load()` carry the learners (by value), the corrected curves, the
support verdict, the clipped shares and any `stack_failure_plugin` record. Round-trip tests extend
`assert_round_trips` to an admitted fit, its `ratio()` and `contrast()`, a fit with the failure
status, and their summaries. The summary of an admitted fit states: the declared outcome model and
basis; that the interval covers the arm mean when the outcome model is correct, and its limit
`psi*` otherwise; that the `"auto"` bound is a constant of the fit and that, with a wrong outcome
model, the limit can move with `n` while a bound binds; that it is pointwise for the arm mean; and
that the band is withheld until X58b.

## 4. Tests

### 4.1 Exact-law quadrature module

`tests/studies/oat_parametric_quadrature.py` ports `reviews/x58/x58_quad.py`: Gauss-Hermite over
`W`, each node expanded into the four `(A, Y)` cells, population fits as weighted Newton fits, and
`A`, `B` and the asymptotic covariance. It returns `psi*` for a wrong outcome model. On a law with
a binding bound the kink is a level set of a one-dimensional index, so the module integrates that
index piecewise at the kink (review m11). Convergence is pinned per law with a measured tolerance:
1e-8 relative on `binary_active` (30 against 40 nodes reads 8e-10), and on the bound law the
piecewise rule's 40 against 50 nodes, with the 50-node value as the reference for its truth and
`kappa`. One production fit at `n = 2,000,000` checks the pseudo-true `psi*` (SE about 8e-4 against
the 0.037 gap from `psi_0`; review n6).

### 4.2 Witnesses, each nonzero on its law

| id | check | law where the term is material | mutations it must catch |
| --- | --- | --- | --- |
| W0 | the stack's `U` is the system the code solved: on each admitted unit-tier fit (binary, binding bound, bounded outcome with `q_bounds = (2, 10)`, wrong outcome), `P_n U_i(theta_n) = 0` block by block (outcome score, each mechanism score, each fluctuation score, each `psi` row) to the solver tolerance with a named absolute floor (review M5) | every admitted fit | a basis without the intercept; `Q*` without the outer re-shrink; the wrong arm column; a dropped or doubled scaler range |
| W1 | the analytic `A_n` equals a central finite difference of `P_n U` in `theta`, block by block, to `1e-6` relative on blocks above a named size floor, on quadrature grids | L3 (steep `g_0`, `g_bounds = (0.05, 0.95)`, design `[1, W, A W]` with no arm intercept for either arm, so both arms have `eps* != 0` and 16% of arm-0 rows clip: dropping the `g_bounds` mask moves `A` by 0.097); a constructed grid with mass beyond the `alpha` bound and below the basis clip, so the `alpha`, re-shrink and basis-clip indicators are nonzero (review M4) | a wrong sign or dropped factor in any block; each dropped clip mask; a swapped arm index |
| W2 | the corrected arm and ATE SDs at one draw of `n = 200,000` match the quadrature to 3% relative | `binary_active` | the shipped curve (ratio 0.845) |
| W3 | row-wise: on `binary_active` (`kappa = 1`), the corrected curve and the x17 oracle curve with the true `g_0` agree to `O(n^{-1/2})`, correlation above 0.999 at `n = 50,000` | `binary_active` | a `c` built without the `R_a`-for-`g_0` substitution; a reversed `c' IF_beta` (correlation 0.43; review M2) |
| W4 | row-wise closed form on the quadrature grid, where `eps* = 0` exactly: each row of the production arm curve equals `(q - psi) + kappa R H (Y - q) + (d - kappa e)' IF_beta`, to 1e-10 (review M3) | U-shaped `g_0` (`kappa_0 = 0.937`) and the bound law (`kappa = 1.058`) | a curve that forces `kappa = 1` (each mutated row moves by about `|kappa - 1| |R H (Y - q)|`, about 0.06) |
| W5 | fixed-design reduction on the quadrature grid: with the outcome pinned (test-only `OracleOutcome`, no `beta` block), each row equals `(q - psi) + kappa R H (Y - q)` exactly (review m10) | `binary_active` and the U-shaped law | a stack that keeps a `beta` block for a pinned outcome |
| W6 | the ATE row is exactly the difference of the arm rows; `covariance()` equals the stacked covariance; `contrast("ey1", "ey0")` equals the stacked `ate` exactly | the shared-prognosis law (corr 0.337) | a covariance without the cross term |
| W7 | point parity: new learners against the study pipelines, `psi` within `1e-8` | `binary_active` | a mechanism basis that differs from the pipeline |
| W8 | `rr` and `or`: the delta-method gradient against a finite difference of the log ratio and log odds ratio in `(psi_0, psi_1)`; the reported log-scale SE equals the stacked one | the shared-prognosis law | a gradient with a dropped cross term |

Each mutation runs as a deliberate-mutation control in the fast tier: copy the source outside the
repo, record its hash, apply the mutation, assert the witness fails, restore and verify the hash.

### 4.3 Predicate, status, refusals, persistence

- The predicate: one test per allow-list axis (admitted and refused, with the axis named); a test
  that every constructor option has an entry; exact learner types; and a call on an unfitted
  estimator with prepared data only (it never reads a fitted array).
- Status: an admitted fit reports `std_error`; a sklearn-pipeline fit of the same law keeps
  `generated_design_plugin`; `plugin_std_error == std_error` on an admitted fit.
- Each row of the 3.5 table: a separated outcome, a separated mechanism, a forced ill-conditioned
  block, an unsolved fluctuation, a binding outer re-shrink. Each derived contrast of a
  `stack_failure_plugin` estimate withholds its interval.
- Retarget and refit (review m14): a retarget to a non-admitted estimand keeps the right status; a
  refit with a changed configuration is reclassified; a contrast of `ey1` and `ey0` equals the
  stacked `ate` row exactly.
- Round trips of 3.6.

## 5. Study `ctmle-oat-per-arm-parametric` (X58a)

Python only, in sample: one per-arm fit costs about 0.03 s at `n = 1,500` and 0.04 s at
`n = 8,000` on this VM. The study runs in the cloud in saved parts (Eric, 2026-10-14), after the
pre-queue Opus high design review.

### 5.1 Laws

| law | role | truth |
| --- | --- | --- |
| `binary_active` (`oat_per_arm_laws.py`) | the revert law; the primary | `LAW.truth()` quadrature |
| `binary_sharp_null` | type I error | the same |
| shared prognosis: `g_0` of `binary_active`, `logit Qbar_0 = ±0.3 + 3.5 W1 + 0.8 W2` (`review/joint_law_search.log`: correlation 0.337; dropping the cross term gives an ATE SE ratio of 1.228; the shipped ratio is 0.834) | joint covariance, `rr`, `or` | quadrature |
| U-shaped `g_0` (W-b) | calibration where `kappa != 1` | quadrature |
| steep `g_0` with declared `g_bounds = (0.05, 0.95)` (W-c; 12.4% of rows clipped at the limit) | calibration with a binding bound | piecewise quadrature (4.1) |
| bounded outcome: `Y = 2 + 8 B`, `B ~ Beta` with mean `Qbar_0` of `binary_active`, `q_bounds = (2, 10)` (review M6) | the quasi-binomial outcome and the scale map | `2 + 8 x` the `binary_active` truth |
| `binary_active` with `W1` dropped from the outcome features | the pseudo-true cell | `psi*` from the quadrature module, cross-checked by 4.1's large fit |

### 5.2 Cells

Every cell fits the admitted configuration with `ParametricOutcome` and `ParametricMechanism`.

| family | cell | law | n | reads |
| --- | --- | --- | --- | --- |
| `interval_calibration` | `binary_active__corrected` | `binary_active` | 1,500 | SE ratio and coverage of `ey0`, `ey1`, `ate`, with the harness's `shrunken_se_control` and `noise_control` |
| `interval_calibration` | `shipped_curve_control` | same draws | 1,500 | the diagnostics-entry SE (3.4): a negative control that must fail the band (expected ratio 0.845) |
| `root_n_and_efficiency` | `n_500`, `n_2000`, `n_8000` | `binary_active` | ladder | SE ratio and coverage per rung; `sqrt(n)` SD against the quadrature 1.1234 (reported) |
| `joint` | `shared_prognosis__corrected` | shared prognosis | 1,500 | the ATE SE ratio and coverage (gated); the Monte Carlo covariance of `(psi_0, psi_1)` against the mean reported covariance, with a bootstrap interval (gated) |
| `joint` | `cross_term_dropped_control` | same draws | 1,500 | the ATE SE built without the cross-arm covariance: a negative control that must fail the band (expected ratio 1.228; review M1) |
| `interval_calibration` | `shared_prognosis__ratios` | shared prognosis, same draws | 1,500 | `rr` and `or` on the log scale: SE ratio and coverage (review M8) |
| `interval_calibration` | `kappa_law__corrected` | U-shaped | 1,500 | calibration where `kappa != 1`, with the cubic and the linear basis. Role: calibration only; W4 is the evidence for `kappa` (forcing `kappa = 1` moves an arm SE by at most 2%; review m12) |
| `interval_calibration` | `bounds_active__corrected` | steep `g_0` | 1,500 | calibration with a binding bound; the clipped share reported. Role: calibration only; W1 is the evidence for the mask |
| `interval_calibration` | `auto_bounds__corrected` | `binary_active`, `g_bounds="auto"` | 1,500 | calibration under the default bound (review m4; `lo = 0.0177` at this `n`) |
| `interval_calibration` | `bounded_outcome__corrected` | bounded outcome | 1,500 | SE ratio and coverage on the outcome scale |
| `interval_calibration` | `pseudo_true__corrected` | `W1` dropped | 1,500 | coverage of `psi*` (gated); coverage of `psi_0` reported, not gated (expected 0.30 to 0.56) |
| `generated_design` | `oracle_design` against `estimated` | `binary_active` | 1,500 | the pinned-outcome pair, a reporting diagnostic as in the parent study |
| `type_i_error` | `sharp_null` | `binary_sharp_null` | 1,000 | rejection rate of `ate` |
| `power` | `alternative` | `binary_active` | the `n` whose exact-law power is 0.80 to 0.90 (about 700; review m13), fixed in the design test | rejection rate against the declared floor |

The primary rows of `ey0`, `ey1` and `ate` at `n = 1,500` re-measure the in-sample primary rows of
`ctmle-oat-per-arm` (`canonical_ctmle_oat_per_arm.py:296`).

### 5.3 Sizes

Replicates per cell come from a calibration pilot under the arm-pooled predictive rule (project
memory, "Study design lessons"): each estimand's true SE ratio is modelled as
`N(pilot mean, s^2 / k_eff + tau^2)` with `tau` at its 80% upper bound, and the size is the
smallest multiple of 400 whose family-wise pass probability is at least 0.95. The review's ratios
(1.002, 0.992, 1.008) set the expected centres. Every cell is read at its declared size before the
declaration. The pilot also measures the separation-refusal and `stack_failure_plugin` rates per
size (3.5). The power cell's exact-law power is computed in the design test. Expected budget: under
15 CPU-hours.

### 5.4 Declared reading

Declared in the study module before the run: a red calibration row is finite-sample only under the
AGENT-BRIEF rule (its 99% SE-ratio interval contains 1, its coverage is consistent with 0.95, and
diagnosis finds no defect). `shipped_curve_control` and `cross_term_dropped_control` must be red;
if either passes, its cell cannot see its term and the study is redesigned before any reading. The
pseudo-true cell's `psi_0` coverage and the ladder's `sqrt(n)` SD are reported, not gated.

### 5.5 Comparators

No R comparison measures the corrected uncertainty: `drtmle`'s `adapt_g` reports the shipped curve.
R parity of the point estimate carries through W7. The evidence page labels the corrected interval
as Python property evidence with no comparator.

### 5.6 The old study

`ctmle-oat-per-arm` keeps its artifacts, thresholds and red cells under F19. Its fits use sklearn
pipelines, so the predicate does not admit them and no number moves. Its cross-fitted cells
(`interval_calibration/binary_active__correctly_specified` and the `generated_design` pair;
`ctmle_oat_per_arm_properties.py:3-4`) belong to part (c), not (a) as `docs/roadmap.md:992-995`
says. X58a corrects that mapping; X58b re-measures those cells.

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/collaborative-tmle.md` | a section "Parametric per-arm intervals": the stack, the closed form of 2.3, the conditions of 2.7, what the interval covers (2.8), the clips and the `"auto"` bound (2.6), the instrument effect on the term's size (2.3), the predicate and the failure status. The `OAT_PER_ARM_INFERENTIAL` paragraph (`:355`) and key row (`:310`) are rewritten |
| `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle-parametric.md` | new evidence page |
| `docs/technical-reference/inference.md` | the status rows for an admitted `oat` fit and for `stack_failure_plugin` |
| `docs/technical-reference/hard-stop-review.md:175` | the corrected X58 condition (section 9) |
| `docs/roadmap.md` | X58a delivered: part (a) and binary `rr`/`or` leave the row; the corrections of section 9 |
| `docs/technical-reference/scope-and-refusals.md` | the predicate's refused axes |
| `docs/references.md` | Saul and Hudgens (2020), Stefanski and Boos (2002), van der Vaart (1998) with the locators of section 0 |
| the validation grid and `tests/studies/evidence/registry.py` | the new study's row |

Every page goes through the prose ledger, and the theory section gets the Opus high
statistical-claims review before merge (usage control (d)).

## 7. Order of work and dependencies

| step | depends on | where |
| --- | --- | --- |
| 0. Send to the RM42 thread, through the coordinator: the learner-class axis for RM42b's support rows, and the reason code for a numerical failure (3.5) | nothing | now |
| 1. Learners with the `diagnostics_` plumbing (3.1), the stack module (3.2), the quadrature module (4.1), witnesses W0-W8 and their mutation controls | nothing | cloud, now (Python-only groundwork) |
| 2. The pilot and the design test (5.3) | step 1 | cloud, now |
| 3. The predicate, status, curve fields, `stack_failure_plugin`, persistence (3.3-3.6) | RM42a merged (the reason code). The predicate does not depend on RM42b; the support row and label do | cloud |
| 4. Implementation review (Opus high), remediation | step 3 | cloud |
| 5. Pre-queue design review (Opus high), then the declared study in saved parts | step 4 | cloud |
| 6. RM42b support row and label, when RM42b has merged | RM42b | cloud |
| 7. Post-run review, docs, prose ledger, `nox -s docs`, the PR, CI, merge | steps 5 and 6 | cloud |
| 8. X58b: plan delta, then the same loop | X58a merged | cloud |

Steps 1 and 2 go on `claude/project-thread-qm2csl` in `cleverly-tmle` as pushed commits, with no PR
until the study's results are committed (project rule).

## 8. Open questions, each with a recommended answer

| # | question | recommendation |
| --- | --- | --- |
| Q1 | Admit a wrong outcome model, whose interval covers `psi*`? | Yes, with the stated condition, as X52 does. The predicate cannot test correctness, and the stack covers `psi*` (0.950 to 0.959 measured) |
| Q2 | Keep the bounded outcome in X58a? | Yes: the stack is identical and it costs one cell |
| Q3 | Withhold the binary band in X58a? | Yes: the roadmap gives the band cell to part (b) |
| Q4 | Citations | Answered by the research session (section 0). Before any verbatim quote of Theorem 5.21, check the wording against the book |
| Q5 | Ship the full-mechanism route as an option? | No: 2.5 shows it is dominated |
| Q6 | If RM42b stalls on Eric's decisions, merge X58a without its support row? | Yes. The status machinery that X58a uses exists today; RM42b's row follows in a small PR. The coordinator's brief has implementation wait on RM42a and RM42b, so this goes to the coordinator when RM42a merges |

## 9. Corrections this row makes to merged text

| where | current text | correction |
| --- | --- | --- |
| `hard-stop-review.md:175` | coverage of `psi_0` "or a known or consistently estimated `g_0` on the full-mechanism route" | coverage of `psi_0` needs a correct outcome model, or a clipped mechanism limit equal to `g_0`; otherwise the interval covers its limit `psi*` |
| `docs/roadmap.md:955-956` and `:1936` | "With a parametric adaptive mechanism, the `gamma` and `epsilon` terms also enter" | under a correct outcome model the `gamma` terms vanish and the fluctuation term enters with the factor `kappa_a`, which is 1 when the mechanism model holds for the projection and no bound binds; under a wrong outcome model every block enters (review n3) |
| `docs/roadmap.md:992-995` | part (a) takes `interval_calibration/binary_active__correctly_specified` and the binary `generated_design` pair | those cells are cross-fitted, so part (c) takes them; part (a) takes the in-sample primary rows |
| `docs/roadmap.md:1003` | the full-mechanism route "lifts that refusal" | the route is evaluated and not built; the refusal stays |
| `docs/roadmap.md:988` (part (b)) | `rr`, `or` in part (b) | the binary `rr` and `or` move to part (a) |

## 10. Remediation log (rev 1 to rev 2)

| finding | disposition | where |
| --- | --- | --- |
| M1 joint cell cannot see the covariance | adopted: shared-prognosis law (corr 0.337), gated covariance, `cross_term_dropped_control` | 5.1, 5.2, W6 |
| M2 W2 cannot catch a reversed term | adopted: reversal moved to W3's row-wise check | 4.2 |
| M3 W4 cannot catch forced `kappa` | adopted: row-wise closed form on the quadrature grid | 4.2 |
| M4 W1 blind to clip masks; arm-1 blocks zero | adopted: L3 with `[1, W, A W]`, a constructed clip grid, mask mutations, arm-swap mutation | 4.2 |
| M5 no check that `U` is what the code solved | adopted: W0 | 4.2 |
| M6 bounded cell hides the scale | adopted: `q_bounds = (2, 10)`, scale mutations in W0 | 5.1, 4.2 |
| M7 refusal design unsound | adopted: `stack_failure_plugin` parameter status; separation is a recorded `DataError`; reason code with RM42a; replicate policy declared | 3.5, 7 |
| M8 `ratio()` leaks `rr`/`or` | adopted, preferred remedy: binary `rr` and `or` in X58a with W8 and a cell | 1.1, 1.2, 2.2, 4.2, 5.2, 9 |
| m1 outer re-shrink | adopted: in the stage table, the Jacobian, and the failure status when it binds | 2.1, 2.6, 3.5 |
| m2 wrong solver bar | adopted: `Fluctuation.converged` and the absolute score | 2.7, 3.5 |
| m3 Theorem 5.21 conditions | adopted | 2.7 |
| m4 `"auto"` bound | adopted: theory note, summary text, one cell | 2.6, 3.6, 5.2 |
| m5 fitted learners not kept | adopted: `diagnostics_` plumbing | 3.1 |
| m6 dual-curve design | adopted the preferred remedy: `plugin_*` read the corrected curve; the shipped SE goes to diagnostics | 3.4 |
| m7 incomplete caller list; band hook | adopted: full table; band built from the plug-in curves with the public function, 20-seed A/B | 3.3 |
| m8 allow-list, exact type, callable features | adopted: allow-list with a completeness test; exact types; a fixed feature vocabulary | 1.2, 3.1, 3.3 |
| m9 RM42b learner axis | adopted: sent in step 0; RM42b is soft for the predicate (Q6) | 3.3, 7, 8 |
| m10 W5 algebra | adopted: exact identity on the grid | 4.2 |
| m11 quadrature pin on the kinked law | adopted: piecewise integration and per-law tolerances | 4.1 |
| m12 kappa and bounds cells cannot see their terms | adopted: relabelled as calibration cells; W4 and W1 carry the terms | 5.2 |
| m13 power cell saturated | adopted: `n` chosen for exact power 0.80 to 0.90 | 5.2 |
| m14 retarget and refit | adopted | 4.3 |
| m15 scale-dependent conditioning | adopted: equilibrated columns | 3.1, 3.2 |
| n1 mislabelled summary numbers | fixed: summary rewritten with the review's 4,000-draw numbers | summary |
| n2 wrong reason for small `gamma` terms | fixed | 2.3 |
| n3 keep the general case | fixed | 9 |
| n4 regularity for `psi*` | adopted | 2.8 |
| n5 default `alpha` | fixed: any `alpha` admitted | 1.2, 2.6 |
| n6 `psi*` cross-check | adopted | 4.1 |

## 11. Groundwork results and rev 2.1 changes (2026-10-14)

Step 1 is on `cleverly-tmle` branch `claude/project-thread-qm2csl` (pushed, no PR):
`src/cleverly/learners/parametric.py`, `src/cleverly/estimators/_oat_stack.py`,
`tests/studies/oat_parametric_quadrature.py`, `tests/unit/test_parametric_learners.py` and
`tests/unit/test_oat_stack.py` (W0 to W5 and W7 with their mutation controls; W6 and W8 need the
curves on the result, step 3). Step 2's pilot is `reviews/x58/pilot/` (scripts and logs; the
part files regenerate from the scripts' fixed pilot seeds in about 15 minutes on 4 cores).

| item | measured | where |
| --- | --- | --- |
| W7 point parity with the study pipelines | `4e-14` over 5 draws | `test_parametric_learners.py` |
| the stack against the probe and a central FD | rows equal to `6e-15`; FD `1.8e-11` relative | `test_oat_stack.py` |
| quadrature against the 2.3 table | every SD and `kappa` reproduced to 4 digits | `oat_parametric_quadrature.py` |
| W0 on the four admitted fits | every block mean below `6e-14`; recomputed `Q*` equals the fit's to `2e-16` | W0 |
| W1 (Richardson-extrapolated FD) | `1.6e-9` on L3, `8e-8` on the clip grid; each dropped mask fails | W1 |
| W2 at `n = 200,000` | arm SD ratios 0.996 and 1.003, ATE 0.999; shipped 0.844 | W2 |
| W3 | correlation 0.99995; reversed term 0.437 | W3 |
| W4 and W5 | `3e-13` to `6e-13`; the mutations move rows by 0.06 to 16 | W4, W5 |
| pilot, 13 cells x 5,000 draws | no separation refusal, no stack failure, max recomputed-`Q*` gap `4.4e-16`; SE ratios 0.968 to 1.018 | `pilot/pilot_report5k.log` |

Changes adopted in rev 2.1 (for the pre-queue design review):

| change | reason |
| --- | --- |
| The outer re-shrink takes `stack_failure_plugin` only when `Q*_a` recomputed from `eps_a` differs from the fit's targeted predictions by more than `1e-10` (path dependence). A binding row whose recomputed value matches is a clip like the others: its indicator is in the Jacobian (W1 checks it on the clip grid) and C-clip covers it (the kink is at the pre-clip value, which has no atom) | on the shared-prognosis law the re-shrink binds on every draw (rows with `q` beyond the inner `alpha` clip) and the recomputed `Q*` matches to `4.4e-16`; the rev 2 rule would withhold every interval of a law the stack calibrates (ATE SE ratio 1.007, coverage 0.953) |
| The numerical-failure record uses `RefusalReason.INVALID_DECLARATION` through RM42a's `StatusRecord.code` field | RM42 thread's answer (relayed 2026-10-14) |
| Mutation controls patch the stack in memory (`monkeypatch`), not a copied source file | a source edit races other xdist workers; the in-memory patch tests the same seam |
| The steep law uses the plain Gauss-Hermite rule at 50 nodes as its truth; no piecewise rule | 40 against 50 nodes differ by `2.5e-5` relative in the ATE SD and `5e-6` in `kappa`, far below every tolerance that reads it |
| `"arm_interactions_no_intercept"` is `[I, W, I x W]`; on L3 only arm 0 has `eps* != 0` (arm 1's indicator acts as its intercept) | 4.2's "both arms" was wrong; W1 needs one arm with `eps* != 0`, and the clip grid adds a second with `eps*_0 = -0.35` |
| The power cell runs at `n = 800` (exact-law power 0.848) | `n = 700` gives 0.798, below the 0.80 floor of 5.2 |

Proposed budgets (arm-pooled predictive rule with `tau` pooled over the study's 33 gated rows,
`tau_80 = 0.0080`; per cell, family-wise over its gated rows, pass probability at least 0.95;
`pilot/pilot_budget_pooled.log`):

| cell | budget | pilot ratios (ey0, ey1, ate) |
| --- | --- | --- |
| `binary_active__corrected` (`n = 1,500`) | 6,800 | 1.003, 0.980, 0.988 |
| ladder `n = 500` | 14,400 | 0.994, 0.968, 0.980 |
| ladder `n = 2,000`, `n = 8,000` | 4,400 each | 1.005, 0.991, 0.997; 0.995, 1.005, 0.992 |
| `shared_prognosis__corrected` and `__ratios` | 4,800 | ate 1.007, logrr and logor in the log |
| `kappa_law__corrected` (cubic, linear) | 8,400 | cubic 0.977, 1.014, 1.010 |
| `bounds_active__corrected` | 5,200 | 1.002, 0.989, 0.987 |
| `auto_bounds__corrected` | 4,400 | 1.005, 0.996, 1.006 |
| `bounded_outcome__corrected` | 6,800 | 1.016, 1.003, 1.015 |
| `pseudo_true__corrected` | 4,400 | 0.995, 0.998, 0.994 (coverage of `psi*` 0.950) |

The rule's `tau` is pooled over the study, not over each cell's three estimands: a per-cell
80% bound on three ratios has two degrees of freedom and inflates `tau` by a factor of about 2.1,
which made the per-cell rule ask for more than 16,000 replicates in cells whose pilot ratios
all lie within 0.023 of 1 (`pilot/pilot_report5k.log`). The design review decides between the
two. The negative controls separate at any of these sizes: the shipped curve reads 0.83 to 0.85
on `binary_active` and the dropped cross term 1.238 on the shared-prognosis law. The whole study
costs about one CPU-hour at these sizes.

## 12. Reviews, study-wise sizing and the study run (rev 2.2, 2026-10-15)

The implementation review (`claude/project-thread-qm2csl`) found the stacked curve correct on every
check it ran (FD Jacobian to `1.7e-10` relative with every clip binding; reported curves equal the
stacked curves times the scale to `5e-15`). Its blocking findings are fixed on the branch.

| finding | change |
| --- | --- |
| a retarget could request estimands the stack does not cover (`att` raised; `ey_obs`, `par`, `paf` published intervals) | a call outside `STACKED_ESTIMANDS` reads no stack, and its estimates take `generated_design_plugin` |
| a refused fit did not name what is missing | the generated-design refusal names the parametric route and `per_arm_parametric_support`; the summary of a refused per-arm fit prints the first unmet requirement |
| a singular block wrote NaN into the held arm through zero cross-arm entries | a singular block solves to zeros; the arm that reads it fails |
| the point-treatment summary raised on a parameter status | rows with a parameter status print as withheld, with the status note |
| C-clip at the outer kink fails when the inner `alpha` clip binds and `eps* = 0` | stated in the docs: the effect scales with `alpha (1 - alpha)`, negligible at the default `0.9995` |

The pre-queue design review changed the study as follows.

| change | reason |
| --- | --- |
| each of the 12 gated calibration groups (the `generated_design` pair included) is sized to `0.95 ** (1 / 12)`; 182,800 calibration replicates in all | section 11 sized each cell to 0.95 on its own, a study-wise pass probability of about 0.63 under `gated` |
| every group was read at its declared budget on pilot-only seeds before the declaration (`reviews/x58/pilot/x58_declared.py`, `declared_report.log`) | 5.3 requires it; all 35 positive rows calibrated, no failed fit in about 185,000 replicates, predicted study-wise pass probability 0.993 |
| fresh study seeds | the review read draws of the first stream |
| the Monte Carlo covariance is reported, not gated | at 10,000 replicates its 99% interval is about ±12% relative; the ATE row of the shared-prognosis cell and the dropped-cross-term control carry the covariance |
| failures follow RM39b2: `failure_bound` 0.01, property loop through `fit_properties`; a stack failure counts as a failed replicate | RM39b2 merged during the work |

The declared study ran in the cloud at `d1c7628` and is committed (`1355672`): every gated row
passes (SE ratios 0.964 to 1.015, coverage 0.943 to 0.954), the shipped-curve control reads 0.848
and the dropped-cross-term control 1.217, both red on their declared sides; no failed replicate.
