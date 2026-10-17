# X58 plan: per-arm outcome-adaptive C-TMLE intervals with a parametric outcome

Rev 3.2, 2026-10-16: 13.6 and 13.12 apply the X58b1 pre-queue design review
(`reviews/x58/x58b/X58b1-design-review.md`: 0 BLOCKER, 1 MAJOR, 7 MINOR, 5 NIT). Rev 3.1,
2026-10-15: section 13 remediates the X58b design review
(`reviews/x58/x58b/X58b-plan-review.md`: 0 BLOCKER, 2 MAJOR, 14 MINOR, 6 NIT, all adopted; log in
13.12). Rev 3.0, 2026-10-15: section 13 adds the X58b plan delta (parts (b) to (d)), with code read at
`cleverly-tmle` `4e0f34ef`; sections 0 to 12 are unchanged. Rev 2, 2026-10-14. Cloud session qm2csl (thread "Plan per-arm OAT intervals"). Code read at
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

## 13. X58b plan delta (rev 3.1, 2026-10-15)

Cloud session qm2csl. Code read at `cleverly-tmle` `4e0f34ef` (main after X58a #314 at `5bd51b1e`
and #315; #315 touches none of the files below, so every anchor holds at both commits). This
section supersedes 2.9 where they differ; 13.9 lists each difference. Probes and logs:
`reviews/x58/x58b/` (each script runs from the `cleverly-tmle` clone in seconds). Rev 3.1
remediates the design review `reviews/x58/x58b/X58b-plan-review.md` (0 BLOCKER, 2 MAJOR, 14
MINOR, 6 NIT, all adopted; review probes in `reviews/x58/x58b/review/`). 13.12 is the
remediation log, one row per finding.

### 13.1 Scope, starting point and decisions

X58b adds parts (b) to (d) of 1.1 to the shipped X58a predicate. The shipped stack already loops
over arms (`_oat_stack.py:178-187`, `:312-354`, `:420-422`) and accepts row masses
(`_oat_stack.py:154-177`). The shipped fit already runs every X58b configuration; only the
predicate refuses it. A cross-fitted, a repeated and a weighted per-arm parametric fit each
return today with `generated_design_plugin` (`reviews/x58/x58b/fit_timing.log`); a three-arm fit
runs and meets the binary axis (`ctmle.py:707-712`).

**Base: the m3/m4 hotfix.** Two defects of the shipped predicate are reachable on main at `K = 2`
(review section 5). A separate hotfix PR from this thread fixes them now, and X58b builds on it:

| finding | hotfix change | what stays in X58b |
| --- | --- | --- |
| m4 (F12): `ParametricOutcome.arm_columns` is unchecked, and binary data with `arm_columns=2` is admitted and publishes `influence_curve` intervals for an undeclared model (`review/probe_arm_columns.py`) | the predicate refuses an `arm_columns` that differs from the width of `data.treatment_block`; its detail names both numbers | the estimator-wide preflight refusal of Q8 (13.2), which also protects `TMLE` and a `ParametricOutcome` inside a library or a wrapper |
| m3 (F7): the held set is built from names (`held = {f"ey{arm:g}"}`, `ctmle.py:1729`), so with `estimands=("ey", "ate")` one failed arm withholds both `ey[0]` and `ey[1]` (`review/probe_held_set_ey.py`) | the held set is built from the arms each estimate reads, recorded where the target computes the estimate (for example in `TargetContext.finish`), not parsed from names; a `K = 2` case with `estimands=("ey", "ate")` | the `K >= 3` generalisation: the contrasts against a reference, `ey_obs`, `par`, `paf`, and KW6 at `K = 3` |

The X58b PRs rebase on the hotfix. If the hotfix changes shape in review, 13.2 follows it.

| part | predicate today | X58b admits before RM42b (studied values, M1) | X58b admits with RM42b (D6) |
| --- | --- | --- | --- |
| (b) arms | binary only (`ctmle.py:707-712`) | a discrete treatment with `2 <= K <= 3` | any discrete treatment with `K >= 2` |
| (b) targets | `STACKED_ESTIMANDS` = ate, rr, or, ey, ey0, ey1 (`ctmle.py:732`) | adds `ey_obs`, `par`, `paf` | the same |
| (b) band | `simultaneous=False` (`ctmle.py:678-681`) | `simultaneous=True` | the same |
| (c) folds | `cross_fit=False` (`ctmle.py:647`) | `cross_fit=True` with `n_folds=5`, a binary outcome, `targeting_scheme="pooled"`, `cv_evaluation=False`, `split_plan=None` | `2 <= n_folds <= 20` with every held-out fold of at least 30 rows (m13), any outcome family the in-sample predicate admits |
| (c) repeats | `repeats=1` (`ctmle.py:652`) | `repeats` in `{1, 3}` (the engine refuses `repeats > 1` without cross-fitting, `learners/crossfit.py:316`) | any `repeats` |
| (d) weights | no observation weights (`ctmle.py:713-717`) | weights with `target_weights=False` and `repeats=1`; fixed weights at the admitted status, estimated weights at `estimated_weight_plugin` (D8) | weights with any admitted `repeats` |

Decisions taken in this delta (each with its evidence in 13.2 to 13.5):

| # | decision | reason |
| --- | --- | --- |
| D1 | Part (c) uses the **exact V-fold stack**: one copy of `(beta, gamma_1..K)` per fold, the pooled `eps_a`, the whole-sample `psi_a`. Its curve is `-A_n^{-1} U_i` of that finite system | the cross-fitted fit is exactly this Z-estimator. 2.9's "in-sample form at fold-specific fits and averaged Jacobians" is first-order equivalent only, and leaves which `beta` evaluates row `i`'s score undefined (13.9). Best theoretical option |
| D2 | Under `repeats=R`, each estimate whose draws share one fit status takes the precedent of its draws' **parameter** statuses before `median_estimates`. Differing fit statuses across draws still raise `ValueError` | today a stack failure on one draw makes `median_estimates` raise `ValueError` (`inference/influence.py:1196-1201`), and the whole fit fails. The fit-status guard catches a real defect and stays (m8) |
| D3 | A band covers only the estimates that supply inference, and none below two; the summary names the omitted estimates | today one `stack_failure_plugin` estimate makes `simultaneous_bands` raise inside `_fit_single` (`multiplier.py:469`, `tmle.py:1777-1799`) |
| D4 | A parameter status reaches only the estimates that read the failed arm, for any `K` | the hotfix records the arms each estimate reads; X58b2 extends the record to `K >= 3` targets |
| D5 | `target_weights=True`, `cv_evaluation=True`, fold-specific targeting, a supplied split plan and clusters stay outside the predicate, each with the missing piece named | 13.5 |
| D6 | With RM42b merged, the predicate admits every composition of (b) to (d) that the stacked theory covers, inside the fold-count cap of m13 (for example `K = 4`, `V = 10`, weights with repeats). A composition with no studied support row returns its interval with the `experimental` label. Before RM42b merges, the predicate admits only the studied values (the table above) | RM42b decision of 2026-10-15 14:07: no opt-in, no gate (`RM42b-plan.md` section 0). RM42b is a hard dependency of the widening (M1, 13.10) |
| D7 | Two PRs: X58b1 = part (c) on binary unweighted fits; X58b2 = parts (b) and (d), including their cross-fitted cells | 13.8 |
| D8 | `weights_estimated=True` is admitted. An admitted fit with estimated weights stamps `estimated_weight_plugin`, because the stacked curve conditions on the weights | the package rule: `TMLE` reports its interval conditional on the weights (`weighting.py:120-128`), and the DRTMLE and sequential-baseline rows of `docs/technical-reference/inference.md:106` stamp this status for the same reason. RM42b shows the status with the `experimental` label (evidence X50) (M2) |

### 13.2 Part (b): `K` arms, `ey_obs`, `par`, `paf` and the band

**Theory change.** Arms `a = 1..K`. The outcome features `x(A, W)` carry `K - 1` indicator columns
(`ParametricOutcome(arm_columns=K - 1)`, `learners/parametric.py:300-367`), and `x_a = x(a, W)`.
Each arm keeps its own binary mechanism of `1{A = a}` on `phi(q_a)`, its own `eps_a` and `psi_a`
(an indicator reduction per arm, 2.4). The stack is `theta = (beta, gamma_1, eps_1, ..., gamma_K,
eps_K, psi_1, ..., psi_K)`, of fixed dimension `p + K (r + 2)`, block lower triangular in that
order (`_oat_stack.py:1-22`). The fluctuation columns have disjoint supports, because
`R_a R_b = 0` for `a != b`, so these blocks are structural zeros:

`A_{gamma_a, gamma_b} = A_{eps_a, gamma_b} = A_{eps_a, eps_b} = A_{psi_a, gamma_b} = A_{psi_a, eps_b} = 0` for `a != b`.

Arms correlate only through the shared `beta` column. The closed form of 2.3 holds per arm with
`K - 1` indicators in `x_a`. C-id and C-clip apply per arm.

`ey_obs`, `par` and `paf` add one equation, `U_obs = w (Y - psi_obs)` (with `w = 1` unweighted).
`psi_obs` reads no other parameter and no other equation reads `psi_obs`, so its row of
`-A^{-1} U` is exactly `w (Y - P_n^w Y)`, the shipped curve (`targets/base.py:449-453`). `par`
and `paf` then take the delta method on `(psi_obs, psi_ref)`: gradients `(1, -1)` and
`(psi_ref / psi_obs^2, -1 / psi_obs)`, which `targets/builtin.py:354-380` already applies to the
arm curves. The new content is that the reference-arm curve inside them is the stacked one. That
term is material: on `binary_active` the shipped curve gives `par` an SD ratio of 0.766 and `paf`
0.764 against the stack (`reviews/x58/x58b/par_paf_quadrature.log`).

**The band.** The multiplier band of `inference/multiplier.py:407-530` over a fixed finite set of
estimates of the stack: the stacked vector is asymptotically normal with covariance from the
stacked curves (2.2), each `rr`, `or`, `paf` is a smooth map of it, and the max-|t| statistic of
a fixed-dimension Gaussian vector is consistently calibrated by the multiplier draws on consistent
curves. A fixed-dimension stack and the delta method; no new limit theorem. On
`three_arm_active` (five estimates: the three arm means and the two ATEs against the reference),
the exact-law joint coverage is (`band_joint_coverage.log`; 10^6 Gaussian draws):

| reference | stacked band | band on the shipped curves | pointwise stacked intervals |
| --- | --- | --- | --- |
| `"0"` (`ate[1 vs 0]`, `ate[2 vs 0]`) | 0.9505 | 0.867 | 0.826 |
| `"1"` (`ate[0 vs 1]`, `ate[2 vs 1]`) | 0.9497 | 0.861 | 0.826 |

Three-arm exact-law numbers (`three_arm_weighted_quadrature.log`, 20 and 26 nodes agree to 4
digits):

| estimand on `three_arm_active` | stacked `sqrt(n)` SD | shipped / stacked |
| --- | --- | --- |
| `ey[0]`, `ey[1]`, `ey[2]` | 0.9404, 1.0176, 1.0332 | 0.988, 0.780, 0.780 |
| `ate[1 vs 0]`, `ate[2 vs 0]` | 1.3855, 1.4033 | 0.882, 0.882 |
| `log rr[1 vs 0]`, `log rr[2 vs 0]` | 3.0345, 2.8767 | 0.901, 0.915 |
| `par[0]`, `paf[0]` | 0.8455, 1.5489 | 0.985, 0.985 |
| `par[1]` (reference arm `1`) | 0.9306 | 0.730 |
| arm-curve correlations | -0.000, -0.009, -0.037 | |

Two consequences. The reference arm `0` of this law carries almost no generated-design term, so
the in-sample `three_arm` group fits with `reference="1"` to see `par[1]`. The cross-fitted
three-arm groups that re-measure old cells keep the old cells' `reference="0"` (13.6, m11). The
arm curves are nearly uncorrelated, so this law cannot see the cross-arm covariance. A new law
`three_arm_shared` (the mechanism of `three_arm_active`, `logit Qbar_0(a, W) = c_a + 3.5 W1 +
0.8 W2`, `c = (-0.4, 0, 0.4)`) has arm correlations 0.25 to 0.26, a dropped-cross-term ATE SE
ratio of 1.163, and shipped ATE ratios of 0.890 and 0.895 (`three_arm_shared_quadrature.log`).

**Code changes** (X58b2, on the hotfix).

| place | change |
| --- | --- |
| `ctmle.py:707-712` (`treatment` data axis) | `d.is_discrete_treatment and d.n_arms >= 2` (names checked at implementation), text "a discrete treatment"; before RM42b also `d.n_arms <= 3` (13.1) |
| `ctmle.py:732` | `STACKED_ESTIMANDS` adds `ey_obs`, `par`, `paf` |
| `ctmle.py:786-794` | the predicate reads `resolve_estimands(estimator.estimands, data.family, data.n_arms)` (pure, `targets/__init__.py:206`) inside a `try`. A raise reads "refused, axis `estimands`". It does not call `_resolve_estimands_for_data`, which runs refusals and can raise from `_inference_status`, `_stack_report`, `_estimates_for` or `summary()` (m5). The detail drops "X58 part (b) holds ey_obs, par and paf" |
| `ctmle.py:673-674` (`ratio`, `reference`) | texts "any value; any arm" |
| `ctmle.py:678-681` (`simultaneous`), `n_multiplier`, `multiplier_kind` | any value; text "the band reads the stacked curves" |
| the hotfix's arms-read record | extended to `K >= 3`: `ey[a]` reads `a`; `ate`, `rr`, `or` read `a` and the reference; `par`, `paf` read the reference; `ey_obs` reads none. The record comes from the target definition, never from the name. An estimate takes `stack_failure_plugin` iff it reads a failed arm (D4) |
| `tmle.py:1777-1799` | the band is built over `{name: e for name, e in estimates.items() if supplies_inference(e.inference)}`; with fewer than two, no band. `TMLEResult.summary` prints the omitted names and their status. This is the LTMLE rule (`docs/architecture-invariants.md`, row "a band") on the point path (D3) |
| `ctmle.py:1178-1183` (`_STACKED_INTERVAL_NOTE`) | drops "No simultaneous band is built (X58 part (b))"; states that the band is joint over the reported estimates that supply inference |
| `learners/parametric.py:300-326` docstring and the `TMLE` preflight | `TMLE._preflight_fit_configuration` refuses a `ParametricOutcome` whose `arm_columns` differs from the treatment block width, with `MethodConfigurationError` and `RefusalReason.INVALID_DECLARATION`. The check runs where the outcome learner is resolved, so it also finds a `ParametricOutcome` inside a library or a wrapper, not only `type(outcome_learner) is ParametricOutcome` (m4). The hotfix's predicate refusal stays as the CTMLE interval's own guard |

The shipped-curve change at `_oat_stack.py:620-626` moves to X58b1 (13.3, m2). X58b2 relies on it.

**Status and persistence.** An admitted fit keeps `precedent_status(["influence_curve", TMLE
status])` (`ctmle.py:1612-1616`). The band is a `SimultaneousBands` on the result, which `save()`
carries already. `CTMLEOutcomeAdaptiveFit.stacked_interval` (`ctmle.py:1186-1191`) adds the arm
count.

**Witnesses** (each with a deliberate-mutation control in the fast tier, by in-memory
`monkeypatch` as in 11):

| id | check | law where the term is nonzero | mutation that must fail |
| --- | --- | --- | --- |
| KW0 | W0 at `K = 3`: `P_n U_i(theta_n) = 0` block by block for each arm; recomputed `Q*_a` equals the fit's to `MAX_TARGETED_GAP` | `three_arm_active`, `n = 3,000` | arm 1's indicator with arm 2's features |
| KW1 | W1 at `K = 3`: analytic `A_n` against a Richardson FD, block by block; every cross-arm block of the list above is exactly 0 | a three-arm grid with `"arm_interactions_no_intercept"` (one arm with `eps* != 0`) and `g_bounds` binding on one arm | an arm index swap; a cross-arm coupling (`R_a` replaced by `R_a + R_b` in one fluctuation score) |
| KW2 | arm and contrast SDs at one draw of `n = 200,000` within 3% of the three-arm quadrature | `three_arm_active` | the shipped curve (`ey[1]` ratio 0.780) |
| KW4 | W4 row-wise closed form at `K = 3`, to 1e-10, where `eps* = 0` | a three-arm U-shaped law (`kappa_a != 1` on one arm, pinned by the design test) | `kappa = 1` |
| KW6 | failure isolation at `K = 3`: one arm's stack forced to fail; the estimates that do not read it keep `influence_curve`, the others take `stack_failure_plugin`. Run with `reference="0"` and `"1"` and with `estimands=("ey", "ate", "par")` | `three_arm_active` | an arms-read record that maps every contrast to the reference only (then `ate[2 vs 1]` keeps `influence_curve` when arm 2 fails) |
| PW1 | exact: the `ey_obs` curve equals `w (Y - P_n^w Y)`; the `par` curve equals the `ey_obs` curve minus the stacked reference curve; `covariance(["ey_obs", "ey0"])` equals the sample covariance of the two stacked rows | `binary_active` | `par` built from the shipped reference curve; `_par` reads the reference arm mean's curve from before the stack correction (a seam mutation, n2) |
| PW2 | `par` and `paf` SDs at `n = 200,000` within 3% of the quadrature (0.6605 and 1.3164) | `binary_active` | the shipped curve (0.766, 0.764) |
| PW3 | `paf` gradient against a central FD of `1 - psi_ref / psi_obs` | `binary_active` | a dropped `psi_ref / psi_obs^2` term |
| BW1 | exact: the band's critical value equals `multiplier_critical_value` on the reported (stacked) curve matrix with the same seed, and each half-width equals critical value times the stacked SE (`rtol = 1e-12`) | `three_arm_active`, `n = 1,500` | a band fed the shipped curves (the `ey[1]` half-width moves by about 22%) |
| BW2 | band half-widths at `n = 200,000`, times `sqrt(n)`, within 3% of `c* sd*` from the quadrature covariance | `three_arm_active` | the shipped curves |
| BW3 | with one arm failed (KW6 setup) and `simultaneous=True`, the fit returns, the band covers the held estimates only, and the summary names the others | `three_arm_active` | the unfiltered band (raises `CapabilityError`) |

**Unit tests.** The allow-list completeness test stays (`test_oat_per_arm_support.py:99`). New:
admitted at `K = 3`; at `K = 4`, refused on the `treatment` axis before RM42b and admitted with
RM42b (the PR carries the state that matches its merge, 13.10); the `TMLE` and `CTMLE` preflight
refusal of a mismatched `ParametricOutcome`, given bare, inside a library and inside a wrapper;
`K = 3` with `estimands=None` admitted, judged by the resolved set `(ate, ey, rr, or)`; binary
`estimands=None` still raises the CTMLE `att`/`atc` refusal (`ctmle.py:3157-3170`) before any
predicate runs; `ey_obs`, `par`, `paf` admitted; `simultaneous=True` builds a band on an admitted
fit; retarget of a `K = 3` fit to `att` keeps `generated_design_plugin` (`ctmle.py:1711-1722`);
round trips of a `K = 3` fit with its band, its `par`, and a failed arm (`assert_round_trips`,
3.6); `summary()` golden text of a band with an omitted estimate. No `"all"` test: `"all"` holds
`att` and `atc` at every `K`, so no CTMLE fit with `"all"` exists (m5).

### 13.3 Part (c): cross-fitting and `repeats`

**What the code does** for `cross_fit=True` on a per-arm fit (`ctmle.py:2714-2716`,
`_cross_fit_outcome_adaptive` at `ctmle.py:2801-2964`):

| stage | code | the estimating equation |
| --- | --- | --- |
| outcome, fold `k` | `fit_on_rows` on the training rows `T_k` with the data weights (`ctmle.py:2873-2881`) | `sum_{i in T_k} w_i x_i (Y_i - expit(x_i' beta_k)) = 0` |
| mechanism, fold `k`, arm `a` | `_fit_per_arm_factors(data, generated, learner, train, test)` (`ctmle.py:2891-2893`, `:4202-4282`): the generated column is fold `k`'s own outcome model at every row | `sum_{i in T_k} w_i phi(q^k_{a,i}) (R_{a,i} - G(phi(q^k_{a,i})' gamma_{a,k})) = 0`, `q^k_{a,i} = expit(x_{a,i}' beta_k)` |
| predictions | each held-out row `i` (fold `v(i)`) reads `beta_{v(i)}` and `gamma_{a,v(i)}` (`ctmle.py:2884-2952`) | |
| fluctuation | the shared pooled targeting over all `n` rows (`targeting.py:850`) | `sum_i w_i R_{a,i} H^{v(i)}_{a,i} (Y_i - Q*_{a,i}) = 0`, one `eps_a` |
| mean | `counterfactual_means` (`inference/influence.py:1351`) | `sum_i w_i (Q*_{a,i} - psi_a) = 0` |

The base nuisance fit also cross-fits an outcome model whose predictions the fold-local ones
replace (`ctmle.py:2224-2232`, `:2954-2963`); it enters no equation (and costs `V` extra outcome
fits).

**Theory change: the exact V-fold stack.** With folds `k = 1..V` and `T_k` the training rows of
fold `k`, the cross-fitted estimate solves `P_n U^{CF}(theta^{CF}) = 0` exactly, with

`theta^{CF} = (beta_1, ..., beta_V, gamma_{1,1..V}, eps_1, ..., gamma_{K,1..V}, eps_K, psi_1, ..., psi_K)`

of fixed dimension `V (p + K r) + 2K`, and row functions

| block | `U^{CF}_i` |
| --- | --- |
| `beta_k` | `1{v(i) != k} w_i x_i (Y_i - expit(x_i' beta_k))` |
| `gamma_{a,k}` | `1{v(i) != k} w_i phi(q^k_{a,i}) (R_{a,i} - G_{a,k,i})` |
| `eps_a` | `w_i R_{a,i} H^{v(i)}_{a,i} (Y_i - Q*_{a,i})`, with `H^{v(i)}`, `q^{v(i)}` and `Q*` at row `i`'s own fold |
| `psi_a` | `w_i (Q*_{a,i} - psi_a)` |

`gamma_{a,k}` reads `beta_k` only; `eps_a` and `psi_a` read `beta_k` and `gamma_{a,k}` only on the
rows of fold `k`. The Jacobian is block lower triangular in the order above, so the curve is a
forward substitution as in `_oat_stack.py:399-448`, with these structural zeros:
`A_{gamma_{a,k}, beta_j} = 0` for `j != k`, and every cross-arm zero of 13.2.

*The limit argument* (m1). The result holds for a fixed `V` as `n` grows. The fold labels come
from the seed alone (`stratify_folds="none"` is the only value a cross-fitted fit accepts,
`tmle.py:680-692`), so they are independent of the data. Condition on the partition. Each row
function depends on its own label, so the rows are independent but not identically distributed,
and Theorem 5.21 of van der Vaart (1998), which is stated for i.i.d. data, does not apply to the
pooled rows directly. Write the system as

`P_n U^{CF}(theta) = sum_k (n_k / n) P_{n,k} U^{(k)}(theta)`,

with `P_{n,k}` the empirical measure of fold `k`'s rows and `U^{(k)}` the common row function of
those rows. Given the partition, fold `k`'s rows are an i.i.d. sample of size `n_k` from `P`, and
the `V` samples are independent. This is a `V`-sample Z-estimator. Its conditions are the
Theorem 5.21 conditions checked fold by fold: each `U^{(k)}` is Lipschitz in `theta` with a
square-integrable constant (C-Lipschitz), `theta -> P U^{(k)}` is differentiable at `theta*`
under C-clip, and `n_k / n -> 1 / V` (the folds differ by at most one row). The general
Z-estimator theorem of van der Vaart and Wellner (1996, Theorem 3.3.1) then gives
`sqrt(n)(theta_n - theta*) = -A^{-1} sqrt(n) P_n U^{CF}(theta*) + o_P(1)`, with
`A = sum_k (1 / V) P dU^{(k)} / dtheta'`. Its equicontinuity condition holds for each fold's
empirical process by the Lipschitz condition, and so for the finite sum. The Lindeberg condition
enters only the last step: the conditional CLT for the independent sum
`sqrt(n) sum_k (n_k / n) P_{n,k} U^{(k)}(theta*)`. At `theta*`, every `beta_k = beta*` and
`gamma_{a,k} = gamma_a*`, each row function has mean zero given its label, and `A` is nonsingular
when the in-sample derivative is and every `pi_k` is bounded away from 0 and 1. The conditional
limit does not depend on the partition, so it is also the unconditional limit. No held-out
empirical-process lemma is needed, because the equations are exact.

*The explicit map of the fold-specific coefficient contributions* (the roadmap requirement,
`docs/roadmap.md:830` at `4e0f34ef`, `:989` at `507aa11`). Write `pi_k = P_n^w[1{v = k}]` (the
weighted fold share; `n_k / n` unweighted). At `theta*`, `A_{beta_k, beta_k} = (1 - pi_k)
A_{beta beta}`, `A_{gamma_{a,k}, beta_k} = (1 - pi_k) A_{gamma_a beta}`,
`A_{gamma_{a,k}, gamma_{a,k}} = (1 - pi_k) A_{gamma_a gamma_a}`, and every block of `eps_a` or
`psi_a` in `beta_k` or `gamma_{a,k}` is `pi_k` times its in-sample block. The forward substitution
gives, for row `i` in fold `v`,

`IF^{CF}_{psi_a, i} = [eps- and psi-row terms of the in-sample curve at row i's own fold fit] + m_v N_{a,i}`,

`m_v = sum_{k != v} pi_k / (1 - pi_k)`,

with `N_{a,i}` the in-sample contribution of row `i` through `(beta, gamma_a)`: under a correct
outcome model `N_{a,i} = (d_a - kappa_a e_a)' IF_{beta, i}` (2.3). Row `i`'s nuisance score enters
through the `V - 1` fits it trained, each weighted by `pi_k / (1 - pi_k)`, and is evaluated at
those fits, never at its own fold's fit. With equal folds, `m_v = (V - 1) (1/V) / (1 - 1/V) = 1`
exactly. Unweighted, with fold sizes that differ by one row, `m_v - 1 = O(1/n)` for fixed `V`: at
`n = 1,503`, `V = 5`, `m_v` is 0.999585 for the three folds of 301 rows and 1.000624 for the two
of 300. Under weights, `pi_k = P_n^w[1{v = k}]` is random, so `m_v - 1 = O_P(n^{-1/2})`; the
limit is still 1, and the exact stack carries the realized `pi_k` (n1). So the cross-fitted
estimator has the in-sample estimator's influence function, and the finite-sample curve keeps
each fold's own fits and weights.

*The fold-count cap* (m13). The argument needs `V` fixed as `n` grows. The dense build also
scales with `V`: `StackProblem.blocks` allocates a `(dim, dim)` Jacobian and an `(n, dim)` row
matrix, with `dim = V (p + K r) + 2K`. At `K = 3`, `p = 12`, `r = 4`, leave-one-out at
`n = 1,500` gives `dim = 36,006` and a 10 GB Jacobian; `V = 20` gives `dim = 486`, and the row
matrix at `n = 100,000` takes 389 MB. The predicate therefore withholds the interval (axis
`n_folds`, status `generated_design_plugin`, point estimate kept) when `V > 20` or when the
smallest held-out fold has fewer than 30 rows. The reason text: "the V-fold stack covers a fold
count fixed as n grows; above 20 folds, or with a held-out fold below 30 rows, the fit is outside
that regime and the dense stack does not scale". Before RM42b the predicate admits `V = 5` only
(13.1), so the cap acts only after the widening.

**Repeats.** Each draw `r` is a cross-fitted estimate with the expansion above, the same `IF` for
every draw, and a remainder `o_P(n^{-1/2})`. The median of `R` such estimates has that expansion
too, and the split-adjusted variance `median_r {sigma_r^2 + (psi_r - psi_med)^2}`
(`inference/influence.py:1136-1246`; Chernozhukov et al. 2018, eq. 3.14, as the shipped
point-treatment repeat rule cites) is consistent for it. The displacement term is `O_P(n^{-2})`
for parametric nuisances. The point-treatment refusals under repeats stay: no band
(`tmle.py:1784-1790`, `_REPEATED_BANDS_TEXT` at `tmle.py:462`), and no post-fit `contrast()`,
`ratio()` or `covariance()` (`base.py:937`, `:1004`, `:1093`). X46 keeps these for point
treatment (X46-plan Q2).

**Per-draw record** (m7). `RepeatFit` (`_nuisance.py:710-740`) holds `nuisance`, `fluctuations`,
`psi` and `seed`, and no per-draw inference. X58b1 adds a field `inference: Mapping[str,
DrawInference]`, one entry per reported name, with `status` (the draw's parameter status before
the D2 restamp), `se` (the reported SE of the draw), `curve` (the draw's reported curve, length
`n`) and `shipped_se` (the SE of the uncorrected curve; `None` for a fit without a stack). Every
repeated point fit writes `status` and `se`; the per-arm stacked path also writes `curve` and
`shipped_se`. `save()` carries the field. The `repeats` group's `shipped_curve` median control
reads `shipped_se` from it, and RW1 and RW2 read it.

**Code changes** (X58b1).

| place | change |
| --- | --- |
| `_oat_stack.py` | `FoldStackProblem(features, outcome, arms, alpha, folds, weights)`: the blocks of the table above, built from per-fold `ArmDesign` copies, on the same analytic block formulas as `StackProblem.blocks` (`:287-355`), each multiplied by the training or test indicator. `StackProblem` becomes the `V = 1` case (training = test = all rows), so one code path serves both. `corrected_curves` walks the enlarged order and records each fold block's reciprocal condition (`"beta[k]"`, `"gamma[a,k]"`) |
| `_oat_stack.py:551-556` (`stack_from_fit`) | reads a `FoldCoefficients` record (below) instead of unpacking one diagnostics entry. `_arm_failure` (`:641-658`) checks every fold block of the arm |
| `_oat_stack.py:620-626` | moved here from rev 3.0's part (b) (m2). The shipped curve and its SE are read from the fit's arrays (the bounded propensity and the targeted predictions, with the data weights), not recomputed from one `beta` and one `gamma`. A cross-fitted fit has `V` of each, and the correction `shipped_recomputed - stacked` is exact only when the rebuilt curve equals the one `counterfactual_means` subtracts it from. The recomputation from coefficients moves into W0 |
| `_oat_stack.py:690-691` (`fitted_stack`) | drops the in-sample-only guard; under repeats it reads the draw given (`result.repeats[r]`) |
| `ctmle.py:2938-2952` | the fold loop writes `FoldCoefficients(outcome=tuple[beta_k], mechanism=tuple per arm of tuple[gamma_{a,k}], folds=V)` into `nuisance.diagnostics["stack"]`, keyed by fold index. The loop no longer filters `None` (`if q_diagnostic is not None`, `if entry is not None`); `FoldCoefficients` construction raises if any fold lacks its entry (m14). The in-sample path writes `V = 1` |
| `ctmle.py:647`, `:652`, `n_folds` | `cross_fit` any bool; `repeats` in `{1, 3}` before RM42b and any value with RM42b, text "the engine refuses repeats above 1 without cross-fitting"; `n_folds == 5` before RM42b, the cap of m13 with RM42b; a cross-fitted fit needs a binary outcome before RM42b |
| `tmle.py:1713-1738` | the D2 restamp, scoped by m8: for each name, if every draw has the same **fit** status, the name takes `precedent_status` over its draws' statuses in `PARAMETER_STATUSES` (today `stack_failure_plugin`), and the draws' estimates are restamped with it before `median_estimates`. Differing fit statuses are not restamped, so `median_estimates` still raises `ValueError` on them. The restamp runs **before** RM42b's support stamp (RM42b-plan 3.2 step 8), so `support` is computed from the final status; if RM42b merges first and stamps per draw, the helper recomputes `support` from the restamped status. The X46 helper that both rows share names this order in its docstring; whichever row merges second reuses the first's helper |
| `RepeatFit` (`_nuisance.py:710-740`) | the `inference` field above |
| `ctmle.py:1178-1183` | the note states the fold count, and under repeats the median and its split-adjusted variance |
| `CTMLEOutcomeAdaptiveFit` | `stacked_interval` adds `folds=V` and `repeats=R`; the record survives `save()` |

**Status.** Unchanged rule: the admitted fit status, and `stack_failure_plugin` per parameter.
Under repeats, D2 gives the median the precedent parameter status, so a draw whose arm failed
withholds that arm's estimates in the median.

**Witnesses.**

| id | check | where the term is nonzero | mutation that must fail |
| --- | --- | --- | --- |
| CW0 | the fit solved the V-fold system: `P_n U^{CF}_i(theta_n) = 0` block by block (each fold's training outcome and mechanism scores, each pooled `eps_a`, each `psi_a`) to the solver tolerance; recomputed `Q*` per row equals the fit's. Exact, cross-fitted and in sample: the shipped curve that `stack_report` reads equals the fit's shipped curve from `counterfactual_means` without corrections, to `1e-14` (m2) | `binary_active`, `n = 1,503`, `V = 5` (unequal folds) | the whole-sample `beta` in every fold (the 2.9 mutation; each training score is then nonzero); the fold coefficients rotated by one fold; the shipped curve rebuilt from fold 0's `beta` and `gamma` (the shipped-curve check fails) |
| CW1 | analytic `A^{CF}_n` against a Richardson FD of `P_n U^{CF}`, block by block, on one sample with `g_bounds` and the basis clip binding in some folds; every structural zero exact | the steep law, `n = 2,000`, `V = 5` | a dropped fold mask in `A_{eps, beta_k}` (all rows instead of fold `k`'s); a dropped training mask in `A_{beta_k, beta_k}` |
| CW2 | **the fold map**, exact: on a fold-replicated grid (`V` copies of the quadrature grid as folds, masses `pi = (0.30, 0.25, 0.20, 0.15, 0.10)`), every fold fit equals the population fit, and each row's V-fold curve equals its in-sample `eps`/`psi` terms plus `m_v N_{a,i}` with `m_v = sum_{k != v} pi_k / (1 - pi_k)`, to 1e-12 | `binary_active` and L3 (`eps* != 0`) grids | 2.9's averaged form (`m_v = 1`; off by 13% for the fold with `pi = 0.30`) |
| CW3 | `V = 1` reduction: `FoldStackProblem` with training = test = all rows reproduces `StackProblem`'s curves to 1e-12 | every X58a W0 fit | a `1 - pi_k` factor applied when `V = 1` |
| CW4 | cross-fitted arm and ATE SDs at one draw of `n = 200,000` within 3% of the in-sample quadrature (1.1234 for the ATE) | `binary_active` | the shipped cross-fitted curve (0.845) |
| CW5 | `FoldCoefficients` construction with one fold's entry set to `None` raises, and a fit whose fold loop drops one entry raises instead of shifting later folds (m14) | `binary_active`, `V = 5` | today's `None` filter (the record then holds four entries, and CW0's fold-3 score is nonzero) |
| RW1 | per-draw identity (X46's pattern): each draw's stored `inference` record of a `repeats=3` fit equals a `repeats=1` fit at that draw's fold seed in `psi`, curve, SE and shipped SE (`rtol = 1e-12`), and the reported median and variance equal `median_estimates` of those single fits | `binary_active`, `n = 1,500` | every draw reads draw 0's stack |
| RW2 | status precedence: one draw's arm forced to fail; the fit returns; that arm's estimates take `stack_failure_plugin`; each draw's stored `RepeatFit.inference[name].status` keeps its own pre-restamp status (the failed draw `stack_failure_plugin`, the others `influence_curve`), and the record round-trips through `save()` | `binary_active` | no precedence (raises `ValueError`); a restamp that also overwrites the stored per-draw status |
| RW3 | fit-status guard (m8): two draws with different **fit** statuses, forced by a monkeypatched draw, still raise `ValueError` in `median_estimates` | `binary_active` | a restamp over every status (it then returns the more restrictive status) |

**Unit tests.** Admitted: `cross_fit=True` at `V = 5`; `repeats=3`. Before RM42b, refused on the
named axis: `V = 2` and `V = 10` (`n_folds`), `repeats=5` (`repeats`), a cross-fitted bounded
outcome. With RM42b: `V = 2, 5, 10` and `repeats=5` admitted. Always refused, axis `n_folds`:
`V = 21`, and `V = 10` at `n = 250` (held-out folds of 25 rows). Refused with the axis named:
`cv_evaluation=True`, `targeting_scheme` other than `"pooled"`, a `split_plan`. The engine
refusals stay first: `stratify_folds` other than `"none"` and `repeats > 1` without
cross-fitting. A cross-fitted fit with one fold separated refuses with the learner's
`DataError`, as in-sample (3.5). Round trips of a cross-fitted fit and a repeated fit with a
failed draw, with the `RepeatFit.inference` record. The `FoldCoefficients` record holds `V`
entries keyed by fold index. Retarget of a cross-fitted fit re-reads its own fold record.

### 13.4 Part (d): observation weights

**Theory change.** The weights `w` are a function of the observed row, and the stack treats them
as known (the target is `Psi(P_w)` on the tilted law `dP_w = w dP / E[w]`,
`data/weighting.py:132-174`, `:230-249`). Every equation carries `w`: the outcome and mechanism
GLMs (`fit_on_rows` passes `data.weights`, `ctmle.py:2873-2881`, `:4274-4276`), the fluctuation
(`targeting.py:850`), and `psi_a` as the `w`-normalized mean (`inference/influence.py:1351`). The
stack is `P_n[w U(theta)] = 0`, and its curve is `w_i (-A_w^{-1} U_i)` with
`A_w = P_n[w dU / dtheta']`. Each equation is homogeneous in `w`, so the mean-one normalization
(`weighting.py:135`) moves neither the solution nor the curve. That is the chain rule with a
known weight (2.4). `g_bounds="auto"` resolves at Kish's effective `n` (`tmle.py:3418-3426`), a
constant of the fit, as 2.6 treats it. On `binary_active_weighted`
(`oat_per_arm_laws.py:423-429`, `w = 0.5 + 1{W1 > 0}`), the shipped curve reads SD ratios of
0.819 (`ey0`), 0.870 (`ey1`), 0.843 (`ate`), 0.750 (`par`) and 0.748 (`paf`)
(`three_arm_weighted_quadrature.log`, half-line grid, 60 and 80 Legendre nodes agree to 4 digits).

**Estimated weights** (D8, M2). The theory sentence: with `weights_estimated=True`, the stacked
curve is the fixed-weight curve above evaluated at the estimated weights, so the interval is for
`Psi(P_w)` conditional on the weight estimate, and it omits the term that the weight model's own
estimating equation adds (`weighting.py:203-229`). This is the rule of `TMLE`
(`weighting.py:120-128`: "the interval conditions on the weights, which `weights_estimated=`
declares"), of `DRTMLE` with a guard, and of `SequentialGComputation` and `SequentialIPW`, whose
stacked curve conditions on the weights (`docs/technical-reference/inference.md:106`,
`longitudinal/estimator.py:3501-3534`). The status `estimated_weight_plugin` records it. Today
that status withholds the interval; RM42b shows it with the `experimental` label, evidence X50.
Constant weights fit the unweighted estimator (`causal_data.py:713-720`,
`declares_estimated_weights` is `False`) and keep `influence_curve`.

**Code changes** (X58b2).

| place | change |
| --- | --- |
| `ctmle.py:713-717` (`weights` data axis) | admits observation weights with `target_weights=False`; before RM42b also `repeats == 1`. Text "observation weights with the default targeting; the interval conditions on the weights" |
| `ctmle.py:1610-1616` (`_inference_status`) | an admitted fit with `data.declares_estimated_weights` returns `precedent_status(["estimated_weight_plugin", super()._inference_status(data)])`; otherwise `influence_curve` as today. The detail: "the stacked curve conditions on the estimated weights". A parameter's `stack_failure_plugin` still applies on top |
| `_oat_stack.py:569-574` | `StackProblem(..., mass=data.weights)`; `StackProblem` already normalizes the mass (`:173-177`) and keeps the rows unweighted, so `counterfactual_means` multiplies the corrected unweighted curve by `w` (`influence.py:1355-1365`) and the correction stays "shipped minus stacked", with no division by `w` |
| `_oat_stack.py:575` | `psi` packed as the `w`-weighted mean of the targeted predictions (today the unweighted mean) |
| `_oat_stack.py:620-626` | no change: X58b1 already reads the fit's weighted arrays (13.3). DW3's control reads it |
| `ctmle.py:662` (`target_weights`) | stays `False`, with the reason of 13.5 |
| `docs/technical-reference/inference.md:106` | the `estimated_weight_plugin` row: "A per-arm `CTMLE` fit with `strategy="oat"` and estimated weights" moves from `generated_design_plugin` to this status, with the reason "its stacked curve conditions on the weights" |

**Status.** A fit with fixed weights takes the admitted status. A fit with estimated weights
takes `estimated_weight_plugin` (D8).

**Witnesses.**

| id | check | where nonzero | mutation that must fail |
| --- | --- | --- | --- |
| DW0 | W0 weighted: `P_n[w U_i(theta_n)] = 0` block by block | `binary_active_weighted`, `n = 3,000` | the unweighted `psi` (today's `_oat_stack.py:575`) |
| DW1 | duplication identity, exact: integer weights `w in {1, 2}`; the weighted fit's `theta_n`, `A_n` and per-row `u_i = -A_n^{-1} U_i` equal those of the unweighted fit on the duplicated rows (`rtol = 1e-10`) | a law with `w` a function of `W1` | the unweighted mass in `A` (m6: DW1 carries this mutation, not DW0) |
| DW2 | scale invariance, on `StackProblem` directly with no data layer: raw masses `w` and `7 w` give the same curves and SEs (`rtol = 1e-12`). At the fit level, the stored `data.weights` are identical for `w` and `7 w`, the real invariant (`weighting.py:134-141`) | `binary_active_weighted` | `StackProblem` with the mass normalization removed and the `psi` Jacobian left at `-1` (m6) |
| DW3 | SDs at `n = 200,000` within 3% of the weighted quadrature (0.9500, 0.8134, 1.2598 for `ey0`, `ey1`, `ate`) | `binary_active_weighted` | the shipped curve; the curve without the factor `w_i` |
| DW4 | estimated weights (M2): on the same data and weights, a fit with `weights_estimated=True` has the stacked curves and SEs of the fixed-weight fit exactly (`rtol = 1e-12`), and status `estimated_weight_plugin` with the detail above; with RM42b, the shown interval carries the `experimental` label, evidence X50. Constant weights with `weights_estimated=True` keep `influence_curve` | `binary_active_weighted`, `n = 1,500` | the status branch removed (the fit then reads `influence_curve`); an estimated-weight branch that drops `w_i` from the curve (the curve equality fails) |

**Unit tests.** Admitted with fixed weights; admitted with `weights_estimated=True` at
`estimated_weight_plugin` (DW4); refused with `target_weights=True` (axis `target_weights`);
before RM42b, refused with weights and `repeats=3` (axis `weights`); the weighted summary note;
round trip of a fixed-weight and an estimated-weight fit. Constant weights fit the unweighted
estimator (`causal_data.py:709-720`), and a test pins that the stack then equals the unweighted
one exactly.

### 13.5 Compositions and what stays out

Before RM42b the predicate admits the studied values of 13.1. With RM42b it admits the product of
the admitted values of 13.2 to 13.4 inside the cap of m13 (D6): one `FoldStackProblem` carries `K`
arms, `V` folds and a mass. Each composition runs W0 and W1 in the unit tier on one sample:
`K = 3` with `V = 5` and weights. The study measures one composition cell (13.6).

Each row below withholds the interval at `generated_design_plugin` and keeps the point estimate.
The reason names what is missing (m12):

| configuration | reason text | missing piece |
| --- | --- | --- |
| `target_weights=True` | "not implemented in the stack: the weighted clever covariate `w H` is one more fluctuation equation" | the `eps_a` row with `w H` in place of `H`; `Q*` reads `eps w H` |
| fold-specific targeting (`targeting_scheme` other than `"pooled"`), `cv_evaluation=True` | "not implemented in the stack: a per-fold fluctuation is one `eps_{a,k}` (and `psi_{a,k}`) per fold" | for parametric nuisances, the same finite stack with fold masks on the `eps` and `psi` rows, the standard step of 2.4. Not carried in X58b; a follow-up row can add it to `FoldStackProblem` (masks only) and admit it as experimental under RM42b |
| `split_plan` | "a supplied partition can depend on the data, and the conditional argument of 13.3 needs fold labels independent of the data" | a theory step for data-dependent partitions; X53 holds the audit of supplied plans (the shipped entry `ctmle.py:654`) |
| `n_folds` above 20, or a held-out fold below 30 rows | the text of 13.3 (m13) | the fixed-`V` regime and a block-sparse build |
| clusters (`id=`), strata, missing data | as in 1.3 | X52 (d) and X52 (b) |
| `simultaneous=True` with `repeats > 1` | the shipped refusal (`tmle.py:1784-1790`) raises | the point-treatment rule (X46-plan Q2) |

The last row is a behaviour change (n4). `simultaneous` defaults to `True`. Today the predicate
refuses a repeated per-arm fit, so its band is skipped and the fit returns. After X58b1 admits
`repeats=3`, a default-configured repeated fit meets `refuse_after_repeats` and raises, as a
`TMLE` fit does. A unit test pins the raise, the CTMLE docs page states it, and the `repeats`
study group passes `simultaneous=False`.

**n4 moves to X58b2** (X58b1 implementation review, m4). In X58b1, `CTMLE._builds_default_band`
returns `False` on an admitted fit, so no band is built and the repeat refusal never fires: a
default-configured `repeats=3` fit returns its pointwise intervals. The behaviour change starts
when X58b2 admits the band (D3). X58b2 carries the change with its unit test (today
`test_a_hook_that_builds_the_band_hits_the_repeat_refusal` pins the path through a patched
hook) and its docs line. The `repeats` study group keeps `simultaneous=False`.

### 13.6 Studies

Python only, no comparator (5.5 applies unchanged: `drtmle`'s `adapt_g` reports the shipped
curve). Under D7 the cells split into two registered studies along the PRs: the part (c) groups
form `ctmle-oat-per-arm-parametric-crossfit` (X58b1), and the rest form
`ctmle-oat-per-arm-parametric-extensions` (X58b2). The design below is one table; the PR column
says where each group goes. Estimated weights (D8) take no study cell: their stacked curve is the
fixed-weight curve, which DW4 pins exactly.

**Laws.**

| law | source | role |
| --- | --- | --- |
| `binary_active` | `oat_per_arm_laws.py:406-411` | cross-fitting, repeats, `par`/`paf`, the binary band |
| `binary_sharp_null` | `:415-420` | type I error, cross-fitted |
| `binary_active` without `W1` in the outcome features | X58a pseudo-true | cross-fitted coverage of `psi*` |
| `binary_active_weighted` | `:423-429` | part (d); truth on the half-line grid (`:382-403`) |
| `three_arm_active` | `:431-436` | part (b), re-measures the old three-arm cells and band |
| `three_arm_shared` (new) | 13.2 | the three-arm covariance |
| `three_arm_active_weighted` (new: `three_arm_active` with `weighted=True`) | `OatLaw` supports it (`:296-310`, `:315-343`) | the composition |
| `three_arm_null` (new: every arm with `c = -0.3`, `u = (0.8, -0.8)`) | | type I error at `K = 3` |
| `binary_active` with `Qbar_0` pinned (`OracleOutcome`, `:443`) | X58a | the cross-fitted generated-design pair |

**Groups and cells.** `n = 1,500` unless stated; `V = 5` where cross-fitted. The reference arm is
per group (m11): `three_arm` fits `reference="1"` (in sample, to see `par[1]`); the groups that
re-measure old cross-fitted three-arm cells fit `reference="0"`, the old cells' setting
(`ctmle_oat_per_arm_properties.py:362-383`), so they read `ate[1 vs 0]` and `ate[2 vs 0]`.
`three_arm_shared`, `composition` and `three_arm_null` fit `reference="1"`. "Gated" rows enter
the study-wise rule; each positive calibration row reads SE ratio and coverage with the
harness's `shrunken_se_control` and `noise_control` derived from the group's `ate` row.

| PR | group | law, fit | gated rows | controls (must be red) | reported only |
| --- | --- | --- | --- | --- | --- |
| b1 | `crossfit_1500` | `binary_active`, cross-fitted | `ey0`, `ey1`, `ate`, `log_rr`, `log_or` | `shipped_curve` on `ate` (expected 0.845) | |
| b1 | `crossfit_500` | same at `n = 500` | `ey0`, `ey1`, `ate` | | `sqrt(n)` SD against 1.1234 |
| b1 | `crossfit_8000` | same at `n = 8,000` | `ey0`, `ey1`, `ate` | | `sqrt(n)` SD |
| b1 | `crossfit_pseudo_true` | `W1` dropped, cross-fitted | `ey0`, `ey1`, `ate` against `psi*` | | coverage of `psi_0` |
| b1 | `crossfit_generated_design` | the oracle pair, cross-fitted, `ate` | oracle and estimated, joint verdict (re-measures the old binary pair) | | the paired deficit |
| b1 | `repeats` | `binary_active`, cross-fitted, `repeats=3`, `simultaneous=False` | `ey0`, `ey1`, `ate` (re-measures `binary_repeats__correctly_specified`) | `shipped_curve` median on `ate`, from the stored `shipped_se` per draw (13.3) | per-draw spread |
| b1 | `crossfit_null` | `binary_sharp_null`, `n = 1,000` | `type_i_error` on `ate` | | |
| b2 | `three_arm` | `three_arm_active`, in sample, `reference="1"`, `ey`, `ate`, `rr`, `or`, `ey_obs`, `par`, `paf`, band | `ey[0..2]`, `ate` x2, `log_rr` x2, `log_or` x2, `par[1]`, `paf[1]`; `simultaneous_coverage` band | `shipped_curve` on `ey[1]` (0.780); `pointwise_joint_control` (0.826); `shipped_curve_band_control` (0.861) | `ey_obs` (its curve is the shipped empirical one) |
| b2 | `three_arm_shared` | `three_arm_shared`, in sample, `ey`, `ate` | `ey[0..2]`, `ate` x2 | `cross_term_dropped` on `ate[0 vs 1]` (about 1.16, above the band) | Monte Carlo covariance against reported |
| b2 | `binary_population` | `binary_active`, in sample, `ey0`, `ey1`, `ate`, `ey_obs`, `par`, `paf`, band | `par`, `paf`; band | `shipped_curve` on `par` (0.766); `pointwise_joint_control`; `shipped_curve_band_control` | `ey_obs` |
| b2 | `three_arm_crossfit` | `three_arm_active`, cross-fitted, `reference="0"`, `ey`, `ate`, band | `ey[0..2]`, `ate[1 vs 0]`, `ate[2 vs 0]`; band (re-measure the old three-arm cell and band) | `shipped_curve` on `ey[1]` (0.780; the shipped ATE ratio there is 0.882) | |
| b2 | `three_arm_generated_design` | the three-arm oracle pair, cross-fitted, `reference="0"`, `ate` | joint verdict on `ate[1 vs 0]` and `ate[2 vs 0]` (re-measures the old three-arm pair) | | the paired deficit |
| b2 | `weighted` | `binary_active_weighted`, in sample, `ey0`, `ey1`, `ate`, `rr`, `or`, `ey_obs`, `par`, `paf` | `ey0`, `ey1`, `ate`, `log_rr`, `log_or`, `par`, `paf` | `shipped_curve` on `ey0` (0.819) | `ey_obs` |
| b2 | `weighted_crossfit` | same, cross-fitted, `ey0`, `ey1`, `ate` | `ey0`, `ey1`, `ate` (re-measures `binary_weighted__correctly_specified`) | | |
| b2 | `composition` | `three_arm_active_weighted`, cross-fitted, `ey`, `ate` | `ey[0..2]`, `ate` x2 | | |
| b2 | `three_arm_null` | `three_arm_null`, in sample, `n = 1,000` | `type_i_error` on `ate[0 vs 1]`, `ate[2 vs 1]` | | |

The primary phase of X58b2 (truth rows, `n = 1,500`, in sample, gated) re-measures the old
in-sample primary rows that X58a did not take: `three_arm_active` (every estimand of
`canonical_ctmle_oat_per_arm.py:114-124`) and `binary_active` `par`, `paf` (`:113`). X58a's study
already re-measured `ey0`, `ey1`, `ate`, `rr`, `or`.

The old cells by part (`ctmle_oat_per_arm_properties.py:362-383`: every property cell except
`in_sample_control` cross-fits at `V = 5`; the three-arm cells fit `reference="0"` with
`estimands=("ate",)`):

| old cell | config | re-measured by |
| --- | --- | --- |
| `binary_active__correctly_specified`, binary `generated_design` pair | cross-fitted | `crossfit_1500`, `crossfit_generated_design` |
| `binary_repeats__correctly_specified` | cross-fitted, `repeats=3` | `repeats` |
| `three_arm_active__correctly_specified`, three-arm pair, `three_arm_active__simultaneous_band` | cross-fitted, `reference="0"` | `three_arm_crossfit`, `three_arm_generated_design`, both at `reference="0"` |
| `binary_weighted__correctly_specified` | cross-fitted, weighted | `weighted_crossfit` |
| primary truth rows | in sample | X58a (binary), this study's primary phase (three-arm, `par`, `paf`) |

**Declared reading** (5.4 carried over). A red calibration row is finite-sample only under the
AGENT-BRIEF rule. Each control must be red on its declared side; a control that passes means its
cell cannot see its term, and the study is redesigned before any reading. A `simultaneous_coverage`
control passes when the upper end of its joint-coverage interval is below 0.95
(`property_verdicts.py:806-824`). The exact-law values on five three-arm estimates are 0.826
(pointwise, either reference), 0.861 (shipped band, `reference="1"`, `three_arm`) and 0.867
(shipped band, `reference="0"`, `three_arm_crossfit`); the pilot recomputes them on each declared
band set. A band cell counts a replicate as lost when any estimate of its declared band set has a
status other than `influence_curve` (then the band covers a subset or is not built, D3), as
RM39b2 counts the pointwise cells (n5). Those losses count against `FAILURE_BOUND`.

**RM39b2 contract.** Both study modules declare `FAILURE_BOUND = 0.01`, and the records carry
`failure_bound={IMPLEMENTATION: 0.01}`. Every property loop runs through `fit_properties` with
`draw=`, `seed_of=`, `cells_of=` and the derived controls (`DERIVED_CELLS`), as
`ctmle_oat_per_arm_parametric_properties.py:288-333` does. `PROPERTY_WITNESS =
property_verdicts.SAMPLE_WITNESS`. `PROPERTY_RULES` declares
`property_verdicts.generated_design_rule(group="family", shared="_generated_design_verdicts")`, the
only verdict a module writes outside a shared function; the bands read the shared
`simultaneous_coverage_verdicts`. A raised fit and an admitted fit whose status is not
`"influence_curve"` both count as lost replicates. New rows in
`tests/canonical/clause-bindings.csv` (m9). The X58a rows are copied exactly from
`clause-bindings.csv:509-518`; X58a's `power` row is not copied, because neither study has a
power cell:

| subject | property | clause | perturbation | source |
| --- | --- | --- | --- | --- |
| both slugs | `interval_calibration` | coverage in calibration band | `bias` | X58a `:511` |
| both | `interval_calibration` | noise se ratio below band | `se_high` | X58a `:512` |
| `ctmle-oat-per-arm-parametric-extensions` only | `interval_calibration` | se ratio above band | `se_low` | X58a `:513`; X58b2 has an inflated control (`cross_term_dropped`, 1.163). X58b1 has none, so its slug does not take this row unless the binding search shows a positive row decides it alone |
| both | `interval_calibration` | se ratio below band | `se_high` | X58a `:514` |
| both | `interval_calibration` | se ratio in calibration band | `affine` | X58a `:515` |
| both | `generated_design` | coverage in calibration band | `affine` | X58a `:509` |
| both | `generated_design` | se ratio in calibration band | `se/0.05` | X58a `:510` |
| both | `type_i_error` | coverage floor | `coverage/0.5` | X58a `:517` |
| both | `type_i_error` | rejection ceiling | `rejection/0.1` | X58a `:518` |
| `ctmle-oat-per-arm-parametric-extensions` | `simultaneous_coverage` | joint coverage below nominal | from the binding search | precedents disagree: `canonical-multi-arm-tmle` `se_low` (`:316`), `ctmle-oat-per-arm` `se_high` (`:505`) |
| `ctmle-oat-per-arm-parametric-extensions` | `simultaneous_coverage` | joint coverage in calibration band | from the binding search | `canonical-multi-arm-tmle` `se_low` (`:317`), `ctmle-oat-per-arm` `none` (`:506`) |

The binding search (`method-benchmarking.md:249`) confirms each row before the declaration and
fixes the two `simultaneous_coverage` perturbations.

**Sizing** (m10). Section 12's study-wise rule, with `G` counting every gated unit of the study:
each gated calibration group (the generated-design pairs and the bands among them), each type I
group, the primary phase, and each declared negative control. The derived harness controls
(`shrunken_se_control`, `noise_control`) read the group's own fits and enter that group's
family-wise pass probability. Each unit is sized so that its pass probability (for a control, the
probability that it is red on its declared side) is at least `0.95 ** (1 / G)`, so the study
passes with probability at least 0.95.

| study | calibration groups | type I groups | primary phase | negative controls | `G` | per-unit target |
| --- | --- | --- | --- | --- | --- | --- |
| X58b1 `-crossfit` | 6 | 1 | 1 | 2 (`crossfit_1500`, `repeats`) | 10 | `0.95 ** (1/10) = 0.99488` |
| X58b2 `-extensions` | 8 | 1 | 1 | 9 (`three_arm` 3, `three_arm_shared` 1, `binary_population` 3, `three_arm_crossfit` 1, `weighted` 1) | 19 | `0.95 ** (1/19) = 0.99730` |
| one combined study (Q1 alternative) | 14 | 2 | 1 | 11 | 28 | `0.95 ** (1/28) = 0.99817` |

X58b1 counts its primary phase (rev 3.2, design review M1). The phase fits `binary_active`
cross-fitted at `n = 1,500` for `ey0`, `ey1`, `ate`, `rr` and `or`. It is not X58a's in-sample
phase, and `tests/canonical/regenerate.py` gates it. The pass verdict needs the lower 99%
Clopper-Pearson bound of coverage at or above `coverage_floor = 0.90`, which is at least 742 of
800 covered. The bootstrap of the 15,200 `crossfit_1500` pilot replicates gives a joint pass
probability of 0.9915 at 800 replicates, below the per-unit target 0.99488, and 0.99985 at 1,200.
The phase therefore takes 1,200 replicates (`PRIMARY_REPLICATES`).

The predictive model centres each calibration row on its pilot ratio with variance
`s^2 + tau_80^2`, `tau_80` pooled over the study's gated rows; a band row uses the exact
Clopper-Pearson pass probability of its joint coverage. The design test computes, from the pilot:

- each type I group's exact pass probability at the declared ceiling. The verdict passes when the
  upper end of the 99% Clopper-Pearson interval of the rejection rate is at most
  `alpha + type_i_margin = 0.10` (`property_verdicts.py:378`, `registry.py:62`). At 800
  replicates that allows at most 58 rejections, and at a true rate of 0.05 the pass probability
  is 0.99774 per row. Two rows (`three_arm_null`) give about 0.9955, below 0.99730, and a true
  rate of 0.055 gives 0.9849 per row. Both type I groups therefore take 1,200 replicates: at most
  93 rejections, pass probability 0.99998 per row at 0.05 and 0.99953 at 0.055. The design test
  recomputes it at the pilot's rejection rate and with the worst case of `FAILURE_BOUND`;
- each control's probability of being red on its declared side at its group's budget;
- the primary phase's pass probability by the predictive model. The planning size is 1,600
  replicates per law (two laws), and it rises in steps of 400 until it meets 0.99730. For X58b1
  the phase is one law at 1,200 replicates (0.99985 by the pilot bootstrap, above 0.99488).

The X58b1 design test (rev 3.2, m3 and m4) pins these pilot figures (pilot commit `0cb5fd5b`,
seed `9_158_000_058`). The type I pass probability is 0.99999 at the pilot rate 0.0483 (at most
93 of 1,200 rejections), and 0.99868 with the 12 lost replicates counted as rejections (at most
81). Each shipped-curve control is red at its budget with probability 1.000. The primary phase
passes with 0.99985, and the study-wise figure over all ten units is at least 0.95 (the pilot
gives 0.9997). The exact-law shipped ratios are 0.833 (ATE on the sharp-null law, so the type I
cell sees the stack term and the shipped curve would reject at about 0.10), 0.855 and 0.861 (arms
and ATE of the pseudo-true fit), and 0.845 (`binary_active`). The test also pins the declared
coverage of `psi_0` by the pseudo-true cells, `Phi(1.96 - b) - Phi(-1.96 - b)` at the
standardized gaps 1.797 (arm means) and 2.495 (ATE): 0.5646, 0.5646 and 0.2963. The pilot reads
0.571, 0.562 and 0.303, and the test recomputes the prediction from the quadrature to 1e-4. The
two controls are declared under their cell names with the exact ratio 0.845 and the pilot ratios
0.852 and 0.853 beside it.

The design test reports the study-wise figure with every unit included. No power cell: the
extensions change the variance map, not the estimator, and X58a's power cell measures the
estimator.

Expected budgets from X58a's realized sizes (three rows near 1 needed 7,600 to 9,200; a 0.98 row
17,200; a 0.968 row at `n = 500` 63,600; `canonical_ctmle_oat_per_arm_parametric.py:126-140`),
before the pilot fixes them. The stricter per-unit target raises the calibration budgets of rev
3.0 by the ratio of the squared normal quantiles at a family of five rows, `z(1 - (1 - p) / 10)`:
1.076 for X58b1 (`p` from 0.99149 to 0.99432) and 1.154 for X58b2 (0.99361 to 0.99730). Each
budget is rounded up to a multiple of 400.

| group | rev 3.0 replicates | rev 3.1 replicates | CPU-s per replicate (measured fit x 1.5 overhead) | CPU-h |
| --- | --- | --- | --- | --- |
| `crossfit_1500` | 14,000 | 15,200 | 0.18 | 0.76 |
| `crossfit_500` | 60,000 | 64,800 | 0.12 | 2.16 |
| `crossfit_8000` | 9,000 | 10,000 | 0.62 | 1.72 |
| `crossfit_pseudo_true` | 9,000 | 10,000 | 0.18 | 0.50 |
| `crossfit_generated_design` (2 fits) | 10,000 | 10,800 | 0.30 | 0.90 |
| `repeats` | 10,000 | 10,800 | 0.55 | 1.65 |
| `crossfit_null` | 800 | 1,200 | 0.15 | 0.05 |
| primary phase (cross-fitted, rev 3.2) | 800 | 1,200 | 0.10 | 0.03 |
| **X58b1 study** | 113,600 | **124,000** | | **7.7** |
| `three_arm` | 25,000 | 29,200 | 0.12 | 0.97 |
| `three_arm_shared` | 12,000 | 14,000 | 0.10 | 0.39 |
| `binary_population` | 8,000 | 9,600 | 0.10 | 0.27 |
| `three_arm_crossfit` | 15,000 | 17,600 | 0.30 | 1.47 |
| `three_arm_generated_design` (2 fits) | 10,000 | 11,600 | 0.50 | 1.61 |
| `weighted` | 15,000 | 17,600 | 0.07 | 0.34 |
| `weighted_crossfit` | 10,000 | 11,600 | 0.18 | 0.58 |
| `composition` | 15,000 | 17,600 | 0.30 | 1.47 |
| `three_arm_null` | 800 | 1,200 | 0.10 | 0.03 |
| primary phase (2 laws) | 1,600 | 3,200 | 0.10 | 0.09 |
| **X58b2 study** | 112,400 | **133,200** | | **7.2** |
| **both studies** | | **257,200** | | **15.0** |

The per-fit times (n6). In sample, `fit_timing.log` gives 0.045 s at `n = 1,500` with the stack.
The review's timings (`review/probe_stack_cost_and_estimands.log`) give the in-sample stack alone
at 0.005, 0.011 and 0.049 s at `n = 500`, 1,500 and 8,000, and a cross-fitted fit without the
stack at 0.047, 0.062 and 0.161 s. A V-fold stack costs about `V` times the in-sample stack, so
`crossfit_1500` is about `(0.062 + 0.055) x 1.5 = 0.18` CPU-s, `crossfit_500` about
`(0.047 + 0.027) x 1.5 = 0.11` (0.12 kept) and `crossfit_8000` about `(0.161 + 0.25) x 1.5 =
0.62` (rev 3.0: 0.50). The factor 1.5 is X58a's realized overhead: its run took 4,788 wall
seconds at 3 jobs for about 213,600 fits, 0.067 CPU-s each
(`tests/canonical/ctmle_oat_per_arm_parametric/run.log`), against 0.045 s measured for one fit.
The three-arm rows are provisional. The 0.026 s three-arm time of `fit_timing.log` was measured
on a refused fit, which ran no stack. Pilot step 0 measures an admitted three-arm fit, in sample
and cross-fitted, before the budget table is fixed.

**The pilot**, before any declaration, on pilot-only seeds (the X58b1 record of steps 2 and 4 is
in `reviews/x58/x58b/pilot/README.md`; design review m7):

0. The time of an admitted three-arm fit, in sample and cross-fitted, at `n = 1,500` (n6).
1. Design numbers by quadrature for every law: the stacked SDs, each control's exact-law ratio or
   joint coverage on the declared band set and its reference, `kappa` of the three-arm U-shaped
   witness law, and the weighted truth. The design test pins each one, and asserts each control's
   exact separation from the band (for example `cross_term_dropped` above 1.07, every
   `shipped_curve` control below 0.93).
2. 5,000 draws per group: SE ratios, coverage, joint coverage, separation refusals (fold fits at
   `n = 500` train on 400 rows, and three-arm mechanisms on about 500 rows per arm),
   `stack_failure_plugin` rates, the type I rejection rates, and the time per replicate.
3. Budgets by the study-wise rule from step 2, with every unit of `G`.
4. Every group read at its declared budget on fresh pilot-only seeds (section 12 practice), with
   the predicted study-wise pass probability reported.

Steps 2 and 4 of X58b1 (design review m7). Both steps read the same pilot seed, so the first 400
rows of `crossfit_1500` in the two parts directories carry the same estimates, and step 4 contains
step 2's 5,200 draws per group. Step 4 is not on fresh seeds relative to step 2. Step 2's
predictive model at the declared budgets gave a study-wise 0.913, with five groups below target
(`step2_report.log`). The budgets kept the rev 3.1 expected values, because step 4 reads 1.000 at
the declared budgets. Step 4's figure governs, because its interval half-widths equal the
declared run's. At three times the data every positive row lies at least 3.9 sampling SDs inside
the band, and the generated-design pair is the closest.

Pilot cost (n6). Step 2 is 16 groups x 5,000 = 80,000 replicates. The per-replicate costs of the
16 groups sum to 3.87 CPU-s, so step 2 takes `5,000 x 3.87 = 19,350` CPU-s, about 5.4 CPU-hours
(rev 3.0 said 4). Step 4 repeats the study's size, about 15.0 CPU-hours. **Total for X58b: about
20.3 CPU-hours of pilot and 15.0 of declared runs, 35.3 CPU-hours, about 12 hours wall on the
4-core container at 3 jobs.** The range is 28 to 50 CPU-hours. The main uncertainties are the
`crossfit_500` budget (a 0.96 row there would ask for more than 100,000 replicates) and the
three-arm fit times of step 0. Each run saves its parts and resumes, as X58a's did.

### 13.7 Support rows (RM42b)

RM42b has no opt-in and no gate: an unstudied configuration shows its interval with the
`experimental` label, and refused per-arm configurations stay point-only at
`generated_design_plugin` (Eric's Q1 answer, `RM42b-progress.md`). Each X58b PR adds, in the same
PR as its study slug, one support row per studied configuration, each with
`learners={"outcome": ParametricOutcome, "treatment": ParametricMechanism}` (RM42b-plan section
9) and a `RowCase` in `tests/studies/support_cases.py` (M1):

| PR | row | key (splitting, treatment, weighting) | kinds | evidence cells |
| --- | --- | --- | --- | --- |
| X58b1 | stacked, binary | stacked, binary, none | `point`, `wald`, `derived` | `crossfit_*` |
| X58b1 | repeated, binary | repeated, binary, none | `point`, `wald` | `repeats` |
| X58b2 | in sample, `K` arms | in sample, arm count 3, none | `point`, `wald`, `derived`, `band` | `three_arm`, `three_arm_shared`, `three_arm_null` |
| X58b2 | in sample, binary, population targets | in sample, binary, none | adds `band` and `par`/`paf` to the X58a row | `binary_population` |
| X58b2 | in sample, binary, fixed weights | in sample, binary, fixed | `point`, `wald`, `derived` | `weighted` |
| X58b2 | stacked, binary, fixed weights | stacked, binary, fixed | `point`, `wald` | `weighted_crossfit` |
| X58b2 | stacked, `K` arms | stacked, arm count 3, none | `point`, `wald`, `band` | `three_arm_crossfit` |
| X58b2 | stacked, `K` arms, fixed weights | stacked, arm count 3, fixed | `point`, `wald` | `composition` |

`n_folds` is on RM42b's option allow-list, so any `V` inside the cap matches a stacked row. A fit
at `K = 4`, or repeats with weights, matches no row and shows its interval labelled
`experimental`, with the nearest row named. An estimated-weight fit shows its interval at
`estimated_weight_plugin` with the `experimental` label (evidence X50, D8).
`stack_failure_plugin` declares `code=INVALID_DECLARATION` and `interval="withheld"`
(RM42b-plan section 9).

**X58b1 as implemented (2026-10-16).** The key holds neither `n_folds` nor `repeats`, so a row
alone cannot separate the studied counts. `CTMLE._resolve_estimands_for_data` adds one group-A
`INFERENCE_GAP` condition (roadmap X58) for an admitted cross-fitted fit at `n_folds != 5`, and
one for `repeats` outside `{1, 3}`. Such a fit matches `C11.stacked` or `C11.repeated` and reports
its interval labelled `experimental`, with the condition as the reason. The rows follow X58a's
form (no `learners`, kinds `point` and `wald`, engine `parametric_stack`): `C11.stacked`
(P1, P2) and `C11.repeated` (P1).

### 13.8 PR split

Two PRs, (c) first, both on the m3/m4 hotfix and after RM42b (13.10):

| PR | contents | study | why |
| --- | --- | --- | --- |
| X58b1 | part (c) on binary unweighted fits: `FoldStackProblem`, `FoldCoefficients` (keyed, no `None` filter), the `V = 1` reduction of `StackProblem`, the shipped-curve reading of `_oat_stack.py:620-626` (m2), the fold-count cap, the repeats precedence (D2 scoped by m8, a `tmle.py` change for every point fit), `RepeatFit.inference`, CW0 to CW5, RW1 to RW3, the support rows of its slug | `ctmle-oat-per-arm-parametric-crossfit` | the only new stack structure and the most expensive cells. Its review concentrates on the fold map |
| X58b2 | parts (b) and (d), with their cross-fitted cells on X58b1's stack: the K-arm predicate, the `K >= 3` arms-read record (D4), the band filter (D3, a `tmle.py` change), `ey_obs`/`par`/`paf`, fixed and estimated weights (D8), the estimator-wide `arm_columns` preflight, KW, PW, BW, DW witnesses, the `inference.md` row, the support rows of its slug | `ctmle-oat-per-arm-parametric-extensions` | the old three-arm and weighted cells cross-fit, so they need (c) |

One PR is the alternative (Q1). Each PR follows 7's loop: implementation review, pilot, pre-queue
design review, declared run, post-run review, support rows, docs, merge. Each PR is built and
studied on the restricted predicate of 13.1. After it rebases on main with RM42b, it adds its
rows and `RowCase`s and the widening of D6 in the same PR.

### 13.9 Findings against 2.9 and the shipped code

| # | where | finding | handled in |
| --- | --- | --- | --- |
| F1 | 2.9 (c) | "The curve has the in-sample form, at fold-specific fits and averaged Jacobians" is first-order equivalent only. It does not say which `beta` evaluates a row's nuisance score: no whole-sample `beta` exists in a cross-fitted fit, and `beta_{v(i)}` never trained on row `i`. The exact V-fold stack evaluates row `i`'s score at the `V - 1` fits it trained, with weights `pi_k / (1 - pi_k)`, and has a zero sample mean | D1, 13.3 |
| F2 | 2.9 (c) | the fold weight `sum_{v != v(i)} (n_v / n) / (n - n_v)` is correct; unweighted, its error is `O(1/n)` for fixed `V` (at most `4/n`), tighter than the stated `O(V/n)`. Under weights the shares become `P_n^w[1{v = k}]`, which are random, so `m_v - 1 = O_P(n^{-1/2})` with limit 1 (n1) | 13.3 |
| F3 | 2.9 (c) | the anchor `ctmle.py:1605-1768` is stale; the fold path is `ctmle.py:2801-2964` and the plug-in `inference/influence.py:1313-1365` | 13.3 |
| F4 | 2.9 (c) | the mutation "the in-sample `beta` in the held-out curve" fails exactly only against CW0's training equations; against the averaged form it moves the curve by `O_P(n^{-1/2})` and no tolerance separates it | CW0 |
| F5 | 2.9 (c) repeats; `inference/influence.py:1196-1201` | a stack failure on one draw makes `median_estimates` raise, so the whole repeated fit fails. Not reachable on main: the predicate refuses `repeats != 1` | D2, RW2 |
| F6 | 2.9 (b) band; `tmle.py:1777-1799`, `multiplier.py:469` | a band over a fit with one `stack_failure_plugin` estimate raises `CapabilityError` inside the fit. Not reachable on main: the predicate refuses `simultaneous=True` | D3, BW3 |
| F7 | `ctmle.py:1729` | the held set names `ey0`/`ey1`. Reachable on main at `K = 2` with `estimands=("ey", "ate")` (m3); at `K >= 3` one failed arm would withhold every estimate | the m3/m4 hotfix (`K = 2`); D4, KW6 (`K >= 3`) |
| F8 | 2.9 (b) `par`, `paf` witness | "the stacked `ey_obs` row equals `Y - P_n Y`" holds by construction and fails under no mutation of the new term. The material term is the stacked reference curve inside `par` (shipped ratio 0.766) | PW1, PW2 |
| F9 | `_oat_stack.py:575`, `:620-626` | `psi`, the shipped curve and its SE use unweighted means; with weights, `U_psi` would not be solved | 13.3 (`:620-626`), 13.4 (`:575`), DW0 |
| F10 | `_oat_stack.py:551-556`, `ctmle.py:2938-2952` | a cross-fitted fit stores `V` outcome entries and `V` mechanism entries per arm as positional lists, and `stack_from_fit` unpacks one entry. `map_parallel` returns in job order (`utils/parallel.py:46-52`), so the order itself is sound. The fragility is that the loop drops `None` diagnostics, so a missing entry shifts every later fold (m14) | `FoldCoefficients`, CW5 |
| F11 | `docs/roadmap.md:833-838`, 2.9 | the old three-arm cells, the three-arm band and `binary_weighted__correctly_specified` cross-fit (`ctmle_oat_per_arm_properties.py:362-383`), so they need part (c) beside (b) or (d). The roadmap gives them to (b) and (d) alone | 13.6, D7; the roadmap text changes in X58b2 |
| F12 | `learners/parametric.py:352-367` | an `arm_columns` that differs from the treatment block width reads a covariate as an arm, or an arm as a covariate, with no error. Reachable on main: the fit is admitted (m4) | the m3/m4 hotfix (predicate); 13.2 estimator-wide preflight |
| F13 | `ctmle.py:786-794` | the predicate reads the raw estimand declaration. On main this has no observable effect: binary `None` and `"all"` hold `att`/`atc`, which `CTMLE._check_estimands` refuses first (m5). After X58b2 admits `K >= 3`, `estimands=None` resolves to `(ate, ey, rr, or)`, and the raw reading would refuse it | 13.2 (`resolve_estimands`) |
| F14 | `ctmle.py:2224-2232` | a cross-fitted per-arm fit also fits `V` base outcome models whose predictions it discards | noted; out of scope (a cost, no estimate moves) |
| F15 | 13.2 | `three_arm_active`'s reference arm `0` carries almost no generated-design term (shipped ratio 0.988), and its arm curves are nearly uncorrelated, so a cell on it cannot see `par[0]` or the cross-arm covariance | `reference="1"` for `three_arm`; `three_arm_shared`. The re-measuring cross-fitted cells keep `reference="0"` (m11) |

### 13.10 Dependencies and merge order

| dependency | state | effect |
| --- | --- | --- |
| X58a (#314) | merged | the base |
| m3/m4 hotfix (this thread) | in flight | the predicate refuses a mismatched `arm_columns`; the held set reads the arms each estimate reads. Both X58b PRs rebase on it |
| RM39b2 (#304) | merged | the property contract of 13.6 |
| RM42b | in progress (G3) | **hard dependency of the widening (D6) and of the support rows** (M1). Until RM42b merges, the predicate admits only the studied values of 13.1, so no main commit shows an unstudied composition without its `experimental` label. The support rows and `RowCase`s land in the same PR as each study slug |
| X46 | declared, local run queued | D2 shares X46's status-precedence helper, restricted to parameter statuses and ordered before RM42b's support stamp (m8); whichever merges second reuses the first's. X46 keeps the point-treatment refusals of bands and post-fit contrasts under repeats (X46-plan Q2) |
| X52 (b), (d) | open | strata, missing data and clusters stay out (13.5) |
| F19 | open | flexible learners, the shared design and the old red cells stay; the re-measured cells close only the parametric part |

**Merge order:** the m3/m4 hotfix, then RM42b, then X58b1, then X58b2. RM42b's
`test_support_rows.py` requires every registered study to be the evidence of a row (RM42b-plan
3.6, item 3), and each X58b PR adds its rows with its slug, so an X58b PR does not merge before
RM42b. If an X58b PR is ready first, it waits. It does not merge without its rows. The
coordinator is told now that RM42b's G2a will meet the two new slugs
(`ctmle-oat-per-arm-parametric-crossfit`, `ctmle-oat-per-arm-parametric-extensions`) only after
RM42b merges. If the coordinator orders an X58b PR ahead of RM42b anyway, that PR merges with the
restricted predicate, and RM42b's G2a must carry the slug's rows or an `EXEMPT_STUDIES` entry,
whichever merges first.

### 13.11 Open questions, each with a recommended answer

| # | question | recommendation |
| --- | --- | --- |
| Q1 | Split X58b into two PRs? | Yes, (c) first (13.8). One PR gives one review of about twice the size and one 15 CPU-hour run at `G = 28`; two PRs give smaller reviews and let (c) merge first |
| Q2 | The exact V-fold stack, or 2.9's averaged form? | The exact stack (D1). It is the cross-fitted estimator's own Z-system, costs `V` block solves, and has exact witnesses (CW0, CW2) |
| Q3 | Admit `weights_estimated=True`, with an interval conditional on the weights, as `TMLE` reports one? | Yes (D8, decided): status `estimated_weight_plugin`, the theory sentence and DW4 of 13.4, no study cell |
| Q4 | Admit `target_weights=True`? | No in X58b. The reason is "not implemented in the stack" (13.5): `Q*` reads `eps w H`, one more fluctuation equation |
| Q5 | Build a band under `repeats > 1`? | No. The point-treatment refusal stays, as X46 decided for point treatment. 13.5 records the behaviour change |
| Q6 | Admit unstudied compositions (`K >= 4`, weights with repeats)? | Yes, under RM42b's experimental label (D6), and only after RM42b merges (13.10) |
| Q7 | Gate `ey_obs`? | No, report it. Its curve is the shipped empirical curve, which no X58b change moves |
| Q8 | Refuse a mismatched `ParametricOutcome.arm_columns` at fit time for every estimator? | Yes, `INVALID_DECLARATION` in the preflight, at the learner's resolution site (13.2). The hotfix covers the CTMLE predicate |
| Q9 | Cross-fitted ladder at `n = 500` and `8,000`? | Yes. `n = 500` is where fold fits separate first, and `8,000` checks the first-order equivalence of 13.3 |
| Q10 | Power cells? | None. The estimator does not change, and X58a's power cell stands |
| Q11 | Remove the `V` discarded base outcome fits of a cross-fitted per-arm fit (F14)? | Not in X58b. It moves no number; file it with the coordinator as a cost item |
| Q12 | Carry fold-specific `eps_{a,k}` in `FoldStackProblem` (m12 option)? | Not in X58b. It is masks only, but no cell measures it; a follow-up row can admit it as experimental under RM42b |

### 13.12 Remediation log (rev 3.0 to rev 3.1, then rev 3.2)

Review: `reviews/x58/x58b/X58b-plan-review.md`. Every finding is adopted.

| id | grade | change in rev 3.1 | where |
| --- | --- | --- | --- |
| M1 | MAJOR | RM42b is a hard dependency of the widening to unstudied compositions. Until RM42b merges, the predicate admits only the studied values (`2 <= K <= 3`, `repeats` in `{1, 3}`, `n_folds = 5`, weights without repeats, cross-fitting with a binary outcome). The support rows and `RowCase`s land in the same PR as each study slug; "follow in a small PR" is dropped. Merge order: hotfix, RM42b, X58b1, X58b2; the coordinator is told about RM42b's G2a | 13.1, D6, 13.7, 13.8, 13.10, Q6 |
| M2 | MAJOR | `weights_estimated=True` is admitted at `estimated_weight_plugin`, as the DRTMLE and sequential-baseline rows of `inference.md:106` do: the curve conditions on the weights. Theory sentence, DW4 witness and mutations, `inference.md` row change; no study cell | D8, 13.4, 13.7, Q3 |
| m1 | MINOR | the limit argument writes the system as `sum_k (n_k / n) P_{n,k} U^{(k)}`, checks the Theorem 5.21 conditions per fold, and cites van der Vaart and Wellner (1996, Theorem 3.3.1) for the `V`-sample Z-estimator; Lindeberg enters only the CLT step | 13.3 |
| m2 | MINOR | the `_oat_stack.py:620-626` shipped-curve change moves into X58b1; CW0 adds the exact check (recomputed shipped curve equals the fit's to `1e-14`, cross-fitted and in sample) with a fold-0 mutation | 13.2, 13.3, 13.8 |
| m3 | MINOR | the hotfix builds the held set from the arms each estimate reads (with a `K = 2` `("ey", "ate")` case); X58b keeps only the `K >= 3` generalisation and KW6 at `K = 3` | 13.1, 13.2, F7, 13.10 |
| m4 | MINOR | the hotfix makes the predicate refuse a mismatched `arm_columns`; X58b keeps the estimator-wide preflight, checked where the learner is resolved (bare, library, wrapper) | 13.1, 13.2, F12, Q8 |
| m5 | MINOR | the predicate reads the pure `resolve_estimands` inside a `try`; the `"all"` test is replaced by a `K = 3` `estimands=None` admission test and a binary `None` refusal test; F13 restated | 13.2, F13 |
| m6 | MINOR | DW0 drops the `A`-mass mutation (DW1 carries it); DW2 runs on `StackProblem` with raw masses `w` and `7 w`, and the fit-level check asserts identical stored `data.weights` | 13.4 |
| m7 | MINOR | `RepeatFit.inference` stores each draw's status, SE, curve and shipped SE, carried by `save()`; RW1 reads it, RW2 checks the stored per-draw status, and the `repeats` control reads the stored shipped SEs | 13.3, 13.6 |
| m8 | MINOR | the D2 restamp covers parameter statuses beside one shared fit status; differing fit statuses still raise (RW3); the restamp runs before RM42b's support stamp, or `support` is recomputed; the X46 helper names the order | D2, 13.3, 13.10 |
| m9 | MINOR | the clause bindings copy X58a's rows exactly (`coverage in calibration band` binds `bias`), `se ratio above band` is limited to the X58b2 slug, and the `simultaneous_coverage` perturbations come from the binding search | 13.6 |
| m10 | MINOR | `G` counts every gated unit: calibration groups, type I groups, the primary phase and each negative control. `G = 9` (X58b1) and 19 (X58b2); type I groups at 1,200 replicates with their exact pass probabilities; budgets rescaled | 13.6 |
| m11 | MINOR | `three_arm_crossfit` and `three_arm_generated_design` fit `reference="0"`, the old cells' setting, and read `ate[1 vs 0]`, `ate[2 vs 0]`; `three_arm` stays at `reference="1"` | 13.2, 13.6, F15 |
| m12 | MINOR | each refusal names what is missing: `target_weights` and fold-specific targeting are "not implemented in the stack"; `split_plan` breaks the label-independence step. The optional fold-specific `eps_{a,k}` is deferred (Q12) | 13.5, Q4, Q12 |
| m13 | MINOR | 13.3 states the result for fixed `V`; the predicate withholds the interval above 20 folds or with a held-out fold below 30 rows, with the memory figures as the reason | 13.1, 13.3, 13.5 |
| m14 | MINOR | F10 restated (positional entries, a dropped `None` shifts them); `FoldCoefficients` raises on a missing fold and the loop stops filtering; CW5 | 13.3, F10 |
| n1 | NIT | F2 and 13.3 add the weighted rate `m_v - 1 = O_P(n^{-1/2})` | 13.3, F2 |
| n2 | NIT | PW1's second mutation is the seam mutation "`_par` reads the reference mean's curve from before the correction" | 13.2 |
| n3 | NIT | the band numbers are quoted for both references (0.867 at `"0"`, 0.861 at `"1"`) and each cell names its reference | 13.2, 13.6 |
| n4 | NIT | the `simultaneous=True` with `repeats > 1` behaviour change is recorded, with a unit test and a docs line; the `repeats` group passes `simultaneous=False`. The X58b1 implementation review (m4) moves the change, its unit test and its docs line to X58b2, because X58b1 builds no band on an admitted fit | 13.5, 13.6 |
| n5 | NIT | a band cell counts a replicate as lost when any estimate of its band set is not at `influence_curve` | 13.6 |
| n6 | NIT | pilot step 2 is 5.4 CPU-h; `crossfit_8000` is 0.62 CPU-s; pilot step 0 measures an admitted three-arm fit; the total is 35.3 CPU-h (range 28 to 50) | 13.6 |

**Rev 3.2: the X58b1 pre-queue design review** (`reviews/x58/x58b/X58b1-design-review.md`, code
`b8894bd8`). The declared run has not started. The code and the design test change; no fit, seed
or budget other than `PRIMARY_REPLICATES` moves, and replicate 0 of every group is bit-identical.

| id | grade | change in rev 3.2 | where |
| --- | --- | --- | --- |
| M1 | MAJOR | the primary phase is a gated unit: `UNITS["primary_phase"] = 1`, `G = 10`, per-unit target 0.99488, `PRIMARY_REPLICATES = 1,200` (0.99985 against 0.9915 at 800) | 13.6 sizing |
| m1 | MINOR | open: the binding row `interval_calibration`, `coverage in calibration band`, `bias` does not bind on the pilot rows. After the declared run, run `python -m tests.canonical.property_differential --bindings <dir> --subjects ctmle-oat-per-arm-parametric-crossfit` and write the row from the search (`affine` is the likely result). Test metadata only | 13.6 |
| m2 | MINOR | the declared reading and `negative_control_expected_se_ratio` use the cell names; each control declares the exact ratio 0.845 and the pilot ratio (0.852, 0.853) | 13.6 |
| m3 | MINOR | `psi0_coverage_expected = {ey0: 0.5646, ey1: 0.5646, ate: 0.2963}` in `CONFIGURATION`, pinned in the design test | 13.6 |
| m4 | MINOR | the design test pins the pilot figures: type I, control red probabilities, primary phase, study-wise, and the shipped ratios 0.833, 0.855, 0.861 | 13.6 |
| m5 | MINOR | `C11.stacked` states the `psi*` limit | `_support_rows.py` |
| m6 | MINOR | `C11.repeated` states that the cells cannot see the split-adjustment term and that a unit identity pins it | `_support_rows.py` |
| m7 | MINOR | the step 2 and step 4 seed overlap and the 0.913 prediction are recorded | 13.6, `pilot/README.md` |
| n1 | NIT | no change: 32-bit draw seeds coincide a few times across studies, each at a different `n` or law | |
| n2 | NIT | the support case points at the `def` of `estimator` | `support_cases.py` |
| n3 | NIT | open: the evidence page cites CW2 for the unbalanced-fold witness | evidence page |
| n4 | NIT | open: land the declaration and the artifacts in one PR | |
| n5 | NIT | `C11.stacked` states the 30-row minimum held-out fold | `_support_rows.py` |
