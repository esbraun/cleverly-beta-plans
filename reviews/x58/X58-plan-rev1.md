# X58 plan: per-arm outcome-adaptive C-TMLE intervals with a parametric outcome

Rev 1, 2026-10-14. Cloud session qm2csl (thread "Plan per-arm OAT intervals"). Code read at
`cleverly-tmle` `507aa11` (main after #299, which added the X58 row). Every `file:line` anchor
below is at that commit. Inputs: Eric's `PER_ARM_OAT_BETA_ROADMAP_PLAN.md` (project upload,
2026-10-14), the roadmap row `docs/roadmap.md:922-1060`, F19 (`docs/roadmap.md:1890-2000`), the
hard-stop review rows `docs/technical-reference/hard-stop-review.md:82-86,175`, the oracle
diagnostic `tests/diagnostics/x17_generated_design/run.py` and its `reading.txt`, and RM42-plan.md
section 9 (RM42b). Probes and logs: `reviews/x58/` in this repo.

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
projection, and to `D_plugin` with a factor `kappa_a` on the residual term otherwise. A hand-built
stack reproduces the `CTMLE` point estimate to 1e-14 and reads SE ratios of 1.013 (n = 1,500,
1,000 draws) and 1.038 (n = 6,000, 600 draws), coverage 0.953 and 0.962, where the shipped curve
reads 0.856 and 0.877. A law-level quadrature of the same stack gives the asymptotic SD
`sqrt(n) sd(ate) = 1.1234`, against 1.1231 and 1.1233 measured. The joint-equation route is
chosen; the full-mechanism route is dominated and is not built.

---

## 0. Sources read

| source | locator | what it gives | read? |
| --- | --- | --- | --- |
| Benkeser, Cai and van der Laan (2020), *Statistical Science* 35(3):484-494; preprint arXiv:1901.05056v1 | Theorem 1 and its condition (v); Appendix F of the preprint (the article says Appendix G); Section 6 (irregularity) | the base construction per arm, and why the shipped curve omits a first-order term | through the repository's own reading (`docs/roadmap.md:1925-1950`, `hard-stop-review.md:82`); not re-read here. X58 does not use Theorem 1's curve, so no locator from it carries a claim of this plan |
| Saul and Hudgens (2020), "The calculus of M-estimation in R with geex", *Journal of Statistical Software* 92(2) | the stacked-equation sandwich and its sample Jacobian | the "stacked estimating equation" standard step that the roadmap's Eligibility table names (`docs/roadmap.md:389`) | **not read in this session** (paper sites are blocked in the cloud). The standard-step table already names it, so the plan relies on the table. The docs locator goes to the local research session before any page cites it (section 8, Q4) |
| Stefanski and Boos (2002), "The calculus of M-estimation", *The American Statistician* 56(1):29-38 | Sections 2-3: partial M-estimators, the bread and the meat, two-stage estimators | the same sandwich for a stack whose later equations read earlier parameters | **not read**; to the research session with Saul and Hudgens (section 8, Q4) |
| van der Vaart (1998), *Asymptotic Statistics*, Theorem 5.21 | asymptotic normality of a Z-estimator under a Lipschitz condition and a differentiable expected criterion | the step that admits the clip kinks (`g_bounds`, `alpha`, the basis clip) when no mass sits at a kink | **not read**; to the research session (section 8, Q4). Section 2.6 states the exact condition the step needs, so the plan does not depend on the locator |
| Repository code at `507aa11` | every anchor in section 3 | the shipped per-arm design, targeting and status key | read |
| `reviews/x58/` (this repo) | `x58_probe.py`, `x58_quad.py`, `x58_quad_null.py` and their logs | the hand-built stack, its Monte Carlo reading, and the law-level quadrature | written and run in this session |

No result of this plan rests on an unread locator. Each fact the code needs is derived in section 2
and checked by an exact-law test in section 4.

## 1. Scope

### 1.1 Parts and pull requests

The roadmap parts are kept. The plan delivers all four, in two `cleverly-tmle` PRs, each with its
own registered Python study.

| PR | parts | study | why split |
| --- | --- | --- | --- |
| X58a | (a): binary treatment, in sample, `ey0`, `ey1`, `ate` and their joint covariance; plus the learner contract, the stacked curve, the support predicate and status | `ctmle-oat-per-arm-parametric` | (a) carries every new mechanism (learners, stack, predicate, status, persistence). It must merge on its own evidence first |
| X58b | (b) more arms, `rr`, `or`, `par`, `paf`, the simultaneous band; (c) cross-fitting with parametric learners and `repeats` above 1; (d) fixed known weights | `ctmle-oat-per-arm-parametric-extensions` | each part changes one map of contributions (section 2.9) and adds its own cells. They reuse X58a's stack unchanged |

Both PRs are Python only. Neither changes an R runner or a container.

### 1.2 What ships in X58a

A per-arm `CTMLE(strategy="oat")` fit supplies `std_error`, `ci`, `pvalue` and the arm covariance
when the support predicate (section 3.3) admits it:

| axis | admitted value |
| --- | --- |
| design | `strategy="oat"`, `oat_design="per_arm"` |
| outcome learner | `ParametricOutcome` (section 3.1): an unpenalized logistic GLM on a declared feature map of the treatment design. Binary `Y`, or a bounded outcome with declared `q_bounds` (quasi-binomial on the scaled outcome) |
| mechanism learner | `ParametricMechanism` (section 3.1): an unpenalized logistic regression of `1{A = a}` on a declared differentiable basis of the arm's prediction, by default the cubic in `logit q` that the registered studies use |
| treatment | binary |
| data | independent rows, complete outcomes and treatment, no `strata=`, no weights, no `id=` |
| fitting | `cross_fit=False`, `repeats=1` |
| targeting | `targeting="iterative"`, `fluctuation="logistic"`, `target_weights=False`; any declared `g_bounds` and the default `alpha` (section 2.6) |
| target | any subset of `ey0`, `ey1`, `ate` |
| simultaneous band | withheld with a stated line until X58b; pointwise intervals ship |
| bootstrap | stays a diagnostic (`CTMLE._bootstrap_inferential` keeps `False`) |

Every other `oat` fit keeps `generated_design_plugin`, unchanged. `plugin_std_error` and
`plugin_interval` keep the ordinary adaptive-propensity curve on every fit, admitted or not
(section 3.4), so the `drtmle` parity of `ctmle-oat-per-arm` keeps its subject.

### 1.3 What stays out

| claim | owner | why |
| --- | --- | --- |
| a flexible outcome learner, or any learner without a coefficient influence function | F19 | no finite-dimensional stack |
| the shared multinomial design | X52 (c) parametric; F19 nonparametric | a different design |
| strata, a missing outcome, a missing treatment with the per-arm design | X52 (b) | decided by Eric (#299) |
| clusters (`id=`) | X52 (d) | few-cluster rules |
| local uniformity over the nonparametric model | F19 | the X58 claim is pointwise and regular in the declared outcome model only |
| an efficiency or superefficiency claim | none | the plan claims none (section 2.8) |
| lifting `KNOWN_CTMLE_REFUSAL` (a declared `treatment_probabilities=` on `CTMLE`) | stays | the chosen route needs no `g_0` (section 2.5) |

## 2. Theory

### 2.1 The fitted estimator as a stack

Binary `A`, arms `a in {0, 1}`, outcome on `[0, 1]` (a binary `Y`, or the scaled bounded outcome).
`x(A, W)` is the declared outcome feature row; `x_a(W) = x(a, W)`. The fit at `507aa11`
(`ctmle.py:1466-1603` and the shared targeting at `targeting.py:281-470`) runs five stages. The
probe (`reviews/x58/x58_probe.py`) refits each stage by hand and reproduces `CTMLE`'s `ey0` and
`ey1` to at most 1.2e-14 on three draws (`probe_n1500reps1000.log`, first line; three draws in the
20-draw smoke).

| stage | parameter | estimating function for one row |
| --- | --- | --- |
| outcome GLM | `beta` (dimension `p`) | `U_beta = x(A, W) (Y - expit(x(A, W)' beta))` |
| arm `a` mechanism | `gamma_a` (dimension `r`) | `U_gamma_a = phi(q_a) (R_a - G_a)`, with `q_a = expit(x_a' beta)`, `R_a = 1{A = a}`, `G_a = expit(phi(q_a)' gamma_a)` |
| bounds | none | `G~_a = clip(G_a, lo, hi)`, `H_a = 1 / G~_a` |
| arm `a` fluctuation | `eps_a` | `U_eps_a = R_a H_a (Y - Q*_a)`, with `Q*_a = expit(logit(clip(q_a, 1 - alpha, alpha)) + eps_a H_a)` |
| arm `a` average | `psi_a` | `U_psi_a = Q*_a - psi_a` |

The K-column fluctuation has disjoint column supports (`ctmle.py:1484-1487`), so each arm's `eps_a`
solves its own equation, which the iterative logistic solver reaches to `tol`. `phi` is the
declared basis; for the studied learner `phi(q) = (1, l, l^2, l^3)` with `l = logit(clip(q, 1e-6,
1 - 1e-6))`. The arm-specific `gamma_a` reads `beta` through `q_a`: the generated regressor.

`theta = (beta, gamma_0, eps_0, gamma_1, eps_1, psi_0, psi_1)` solves `P_n U(theta) = 0`, a
square, smooth (section 2.6) system of fixed dimension `p + 2r + 4`. Its Jacobian
`A = E[dU / dtheta']` is block lower triangular in that order.

### 2.2 The curve

Under the conditions of 2.7, `theta_n - theta* = P_n IF + o_P(n^{-1/2})` with
`IF = -A^{-1} U(theta*)`, and `psi_a`'s row of `IF` is the curve of the reported arm mean. The
estimator of the curve is `-A_n^{-1} U_i(theta_n)` with `A_n = P_n dU/dtheta'(theta_n)`, every
block analytic (section 3.2). The ATE curve is the difference of the arm rows, and the arm
covariance is the sample covariance of the two rows divided by `n`. The variance is
`Var_n(curve) / n`, the stacked sandwich `A_n^{-1} B_n A_n^{-T}` read at the `psi` rows.

**No block needs `g_0`.** Every block is a sample average of `x`, `phi`, `R_a`, `Y`, `q_a`, `G_a`,
`Q*_a` and their derivatives. Where a population term reads `g_0`, the sample block reads `R_a`,
whose conditional mean given `W` is `g_0(a | W)`. This confirms the roadmap's open point (`docs/
roadmap.md:1004`): the sample Jacobian estimates `c_a` from the observed treatment.

### 2.3 Closed form, and what each term is

Write `q = q_a(W)`, `G = G~_a` at the limit, `v = q(1 - q)`, `d_a = E[v x_a]`,
`e_a = E[(g_0 / G) v x_a]` (sample form `P_n[R_a H_a v x_a]`), and

`kappa_a = E[v / G] / E[g_0 v / G^2]` (sample form `P_n[v H_a] / P_n[R_a v H_a^2]`).

**Correct outcome model** (`Qbar_0(a, W) = expit(x_a' beta*)`). Then `eps_a* = 0`, `Q*_a = q`,
and the blocks `dU_eps / dgamma`, `dU_psi / dgamma` and the paths of `beta` through `G` all carry
a factor `eps*` or `E[Y - q | A = a, W]`, so they vanish. Solving the triangular system gives

`IF_psi_a = (q - psi_a) + kappa_a R_a H_a (Y - q) + (d_a - kappa_a e_a)' IF_beta`.

When the mechanism model holds for the projection, `G = P(A = a | q)`, the tower property gives
`kappa_a = 1`, and `d_a - e_a = E[(1 - g_0 / G) v x_a] = c_a`: exactly the oracle diagnostic of
`tests/diagnostics/x17_generated_design/run.py:72-96`. So the diagnostic is the correct-model,
correct-mechanism special case of this curve, with its `g_0` replaced by the observed `R_a`.

**Misspecified outcome model.** `eps_a* != 0`, every block enters, and the curve is the general
`-A^{-1} U`. The stack then covers its own limit `psi*` (section 2.8).

The quadrature (`reviews/x58/quad_study_law.log`, `quad_witness_laws.log`) measures each term's
share of the asymptotic ATE SD by zeroing it:

| law and fit | full `sqrt(n)` SD | shipped curve | without `c' IF_beta` | without `gamma` blocks | `kappa_a` | without `kappa` |
| --- | --- | --- | --- | --- | --- | --- |
| `binary_active`, correct `Q`, cubic `G` | 1.1234 | 0.9494 (ratio 0.845) | 0.845 | 1.0000 | 1.0000, 1.0000 | 1.0000 |
| same, linear-in-`logit q` `G` | 1.1234 | 0.9494 | 0.845 | 1.0000 | 1.0000, 1.0000 | 1.0000 |
| same, `Q` without `W1` (the confounder) | 1.1369 | 0.9788 | 0.861 | 0.9998 | 1.0000, 1.0000 | 1.0000 |
| U-shaped `g_0` in `W1`, correct `Q`, cubic `G` | 1.0453 | 1.0357 | 0.965 | 1.0000 | 0.937, 1.010 | 1.0097 |
| steep `g_0`, `g_bounds = (0.05, 0.95)`, 12.4% of rows clipped | 1.2048 | 1.0847 | 0.954 | 1.0000 | 1.058, 1.062 | 0.9904 |

Three readings follow. The generated-design term `c' IF_beta` carries the deficit (the shipped
ratio 0.845 equals the measured 0.83 to 0.88). The `gamma` and `beta`-through-`G` blocks are
below 0.1% of the SD even with a wrong outcome model, because the logistic MLE's arm intercepts
make `eps*` near zero (`|eps*| <= 4e-5` on every law above). `kappa_a` departs from 1 when the
mechanism model misses the projection or the bound binds, and moves the ATE SD by up to 1%. The
code still carries every block: each is first order whenever `eps* != 0`, and section 4.2 gives
each a nonzero witness on a law where it is material.

One more reading matters for the docs: on `binary_active` the term is large because the outcome
design includes the instrument `W3`. A correct design on `(W1, W2)` only reads 0.9556 against the
shipped 0.9494 (ratio 0.994). The term grows with outcome-model coefficients that are noise for
`Qbar_0` but correlated with `A`.

### 2.4 Eligibility map

Every step is in the standard-step table (`docs/roadmap.md:380-390`).

| step | standard step | where |
| --- | --- | --- |
| one binary mechanism per arm on `1{A = a}` | an indicator reduction | 2.1 |
| outcome, mechanism, fluctuation and average as one system | a stacked estimating equation | 2.1, 2.2 |
| the arm means to the ATE | linearity | 2.2 |
| the arm means jointly | a fixed-dimension stack | 2.2 |
| the outcome scale map for a bounded outcome (declared `q_bounds`, a known affine map) | the chain rule | 3.1 |
| `rr`, `or`, `par`, `paf` (X58b) | the delta method | 2.9 |
| more than two arms (X58b) | an indicator reduction per arm, then a fixed-dimension stack | 2.9 |
| cross-fitting with parametric learners (X58b) | a finite partition, then linearity | 2.9 |
| fixed known weights (X58b) | the chain rule with a known weight | 2.9 |

No step needs Theorem 1 of Benkeser et al. or its condition (v). The base result is the stacked
Z-estimator; the published construction supplies only the algorithm.

### 2.5 The two routes, compared

| | full mechanism (`g_0` known or modelled) | joint estimating equation (chosen) |
| --- | --- | --- |
| what it adds to the shipped curve | `c_a' IF_beta` with `c_a` from `g_0`, and nothing for `kappa` | every block of `-A^{-1} U` |
| extra input | a declared `g_0`, or a further mechanism model whose own fit must enter the stack | none |
| correct when | the outcome model is correct **and** `kappa_a = 1` (the mechanism model holds for the projection, and no bound binds) | the stack's regularity conditions (2.7) |
| what the interval covers | `psi_0` under a correct outcome model only. Knowing `g_0` does not move `psi*`: the design is `G`, not `g_0` (2.8) | `psi*`, which equals `psi_0` under a correct outcome model or when `G* = g_0` (2.8) |
| code | lift `KNOWN_CTMLE_REFUSAL` for the curve, a new declaration path | one module of analytic blocks |

The full-mechanism route is dominated on every row. It is not built. The x17 diagnostic stays as
an oracle cross-check: on a law where `kappa_a = 1`, the chosen curve and the diagnostic must agree
(section 4.2, W3).

**Correction to the hard-stop review.** `hard-stop-review.md:175` reads "Coverage of `psi_0` needs
a correct outcome model on the joint-equation route, or a known or consistently estimated `g_0` on
the full-mechanism route." The second half is wrong for this estimator: the point estimate's limit
does not read `g_0`. X58a replaces the sentence with the statement of 2.8.

### 2.6 Clips and bounds

Three clips act on the stack: `g_bounds` on `G_a`, `alpha` on `q_a` before the fluctuation, and the
basis clip of `logit q`. Each is Lipschitz with a derivative of 0 or 1 off a kink. The Jacobian
carries the indicator of the unclipped side (probe: `m` and `mq` in `x58_quad.py:jacobian`).

Condition C-clip: at `theta*`, no clip kink has positive probability, that is
`P(G_{gamma*}(q*(W)) in {lo, hi}) = 0`, `P(q*(W) in {1 - alpha, alpha}) = 0`, and the same for the
basis clip. With a continuous `W` and a nonconstant index this holds; with discrete `W` it can fail,
and the docs say so. Under C-clip, `theta -> P U_theta` is differentiable at `theta*`, which is
what the Lipschitz Z-estimator theorem needs (van der Vaart 1998, Theorem 5.21; locator to verify,
section 8, Q4). A binding bound is then inside the theory: it changes `kappa_a` (the table in 2.3,
12.4% clipped, `kappa = 1.06`) and the study measures it (cell `bounds_active`, section 5.2).

`g_bounds="auto"` resolves to constants from `n` (`utils/bounds.py:97`). The stack treats the
resolved bounds as fixed constants for the fit. That is exact for the fit, and the evidence covers
declared bounds; the docs state that the auto bound is a constant of the fit.

### 2.7 Conditions of the claim

| condition | text |
| --- | --- |
| C-model | the declared outcome feature map and mechanism basis are fixed before the fit, of fixed dimension, and the GLMs are unpenalized |
| C-id | a unique `theta*` solves `P U(theta) = 0`; `A(theta*)` is nonsingular; the MLEs exist with probability tending to one (no separation) |
| C-moments | `E sup ||U||^2` and `E sup ||dU/dtheta||` are finite on a neighbourhood of `theta*`; this holds with bounded features and `G~ >= lo > 0` |
| C-clip | 2.6 |
| C-solve | the fluctuation score is solved to `o_P(n^{-1/2})`; the shipped solver's negligible bar (`targeting.py:173-215`) is that test |
| C-psi0 | for coverage of `psi_0`: the outcome model is correct, or `G*_a = g_0(a | .)` for each arm (2.8) |

C-id and C-solve can fail on a sample. Section 3.5 turns each failure into an explicit refusal of
the interval at fit time. The support predicate does not read them, because it never reads a
fitted array.

### 2.8 What the interval covers, regularity, efficiency

The limit is `psi_a* = E[expit(logit q*_a + eps_a* / G*_a)]`, with `eps_a*` solving
`E[(g_0 / G*_a)(Qbar_0(a, .) - Q*_a)] = 0`. So
`psi_a* - psi_0a = E[(1 - g_0 / G*_a)(Q*_a - Qbar_0(a, .))]`, which is zero when the outcome model
is correct (then `Q*_a = Qbar_0`) or when `G*_a = g_0(a | .)`, and generally not otherwise. The
quadrature confirms the size: with `W1` dropped from `Q`, `psi* = (0.4041, 0.5959)` against
`psi_0 = (0.4407, 0.5593)` (`quad_witness_laws.log`, W-a). The interval always targets `psi*`;
the docs state that it covers the arm mean only under C-psi0, as X52 states for its cells.

`psi*(P)` is defined by smooth equations, so the stack is regular and asymptotically linear for
`psi*` at each `P` that meets 2.7. Over the nonparametric model `psi*` differs from `psi_0`, so
the claim for `psi_0` is regular only in the model where the outcome GLM holds. The claim is
pointwise; no locally uniform coverage over the nonparametric model is claimed (F19 keeps it).

No efficiency claim. Within the parametric outcome model the g-computation plug-in
`P_n expit(x_a' beta_n)` has curve `(q - psi) + d_a' IF_beta`, so the OAT estimator is not more
efficient than it there, and over the nonparametric model the comparison is not a valid efficiency
statement. The docs report the measured SDs only.

### 2.9 The changed contributions for X58b

| part | change to the stack | new witness |
| --- | --- | --- |
| (b) `K` arms | one `gamma_a`, `eps_a`, `psi_a` per arm; the outcome features carry `K - 1` indicators | the `K = 3` exact-law check; cross-arm covariance from the shared `beta` |
| (b) `rr`, `or` | the delta method on `(psi_a, psi_ref)` from the stacked curves | gradient witness against a finite difference |
| (b) `par`, `paf` | add `U_obs = Y - psi_obs` to the stack; then the delta method | the stacked `ey_obs` row equals `Y - P_n Y` exactly |
| (b) band | the multiplier band on the corrected stacked curves | the band reads the corrected covariance; a mutation that feeds the shipped curve fails |
| (c) cross-fitting, `V` folds | for fold `v`, `beta_{-v}` and `gamma_{-v}` solve the training-fold equations; `eps` pools the out-of-fold rows; `psi` is the whole-sample plug-in (the shipped construction, `ctmle.py:1605-1768`). Expansion: `beta_{-v} - beta* = P_{n,-v} IF_beta + o_P`, and `sum_v (n_v / n) P_{n,-v} IF = P_n IF + O_P(V / n)` when fold sizes differ by at most one row. The held-out empirical-process terms are `o_P(n^{-1/2})` because each fold's nuisances are independent of its rows and `U` is Lipschitz in `theta`. So the cross-fitted curve has the in-sample form, evaluated at fold-specific fits and averaged Jacobians | an exact fold-weight witness on unequal folds; a mutation that uses the in-sample `beta` in the held-out curve fails |
| (c) `repeats` | each draw is first-order equivalent to one fixed linear term, so the median is too; the shipped split-adjusted median variance applies | the per-draw identity witness of X46's pattern |
| (d) fixed known weights | every equation weighted by `w`, and `psi_a` as the `w`-normalized mean; the curve is the weight-tilted law's | the weighted exact-law check on `BINARY_WEIGHTED` |

Part (c) is the "explicit map of the fold-specific coefficient contributions, and a written
expansion" that the roadmap requires (`docs/roadmap.md:989`). X58b writes it into the theory page
before its study is declared.

### 2.10 Linear-remainder verdict

AGENT-BRIEF requires each interval plan to say whether its remainder is linear in a nuisance error
because a reduced regression is fitted on an estimated index. That pattern is this row's subject,
and the stack removes it: the index `q_a = expit(x_a' beta_n)` is finite-dimensional, and its
estimation error enters through the `beta` column of `A`, which the curve keeps. The remainder of
the stacked Z-estimator is second order in `theta_n - theta*` (C-moments and a second derivative
bounded off the clip kinks). The verdict is **exposed by construction, and corrected**. The study
carries the non-H1 cell that the brief asks for: every cell estimates the index.

## 3. Code

### 3.1 The learner contract

New public learners in `cleverly.learners` (names provisional; the implementation review may
rename them):

| class | fit | exposes |
| --- | --- | --- |
| `ParametricOutcome(features="arm_interactions")` | unpenalized logistic GLM by Newton steps on `features(design)`; binary `y`, or `y` in `[0, 1]` (quasi-binomial) | `coef_`, `features(design)`, `predict_proba`, and a `converged_` flag with the final score norm |
| `ParametricMechanism(basis=LogitPolynomial(3))` | unpenalized logistic regression of an indicator on `basis(q)` | `coef_`, `basis(q)`, `basis.derivative(q)` (with zero where its clip binds), `converged_` |

`features` accepts `"main_terms"`, `"arm_interactions"` (the study's `[I, W, I x W]`,
`tests/studies/oat_per_arm_laws.py:213`) or a callable of the treatment design. No derivative of
`features` in its input is needed: `q` is linear in `beta` on the logit scale. A bounded outcome
fits on `(Y - lower) / (upper - lower)` with the declared `q_bounds`; a data-derived scale is not
admitted, because its endpoints are an estimated quantity outside the stack.

Both learners refuse at fit time when Newton does not converge or the information matrix is
singular or ill-conditioned (reciprocal condition number below `1e-12`), with a reason that names
separation as the usual cause. They are deterministic and pickle by value.

The point estimate must not move: a unit witness fits the study's sklearn pipelines and the new
learners on the same draws and pins `psi` within `1e-8` (the solvers converge to the same MLE).
That witness is what lets the `drtmle` parity of `ctmle-oat-per-arm` carry to the admitted
configuration.

### 3.2 The stacked curve

A private module `cleverly/estimators/_oat_stack.py`:

- `stacked_blocks(data, nuisance, fluctuations, learners)` builds `U_i` and the analytic `A_n`
  blocks of 2.1 (the probe's `jacobian` is the reference; `reviews/x58/x58_quad.py:118-181`).
- `corrected_curves(...)` returns the `psi` rows of `-A_n^{-1} U_i`, on the outcome scale (times
  the scaler range, as the shipped curves are), one per arm, and the ATE row.
- The solve uses `numpy.linalg.solve` on the triangular blocks in order, not a full inverse, and
  checks the reciprocal condition number of each diagonal block (3.5).

It reads the fitted learners and the nuisance arrays already on the result; no refit.

### 3.3 The support predicate

`per_arm_design_admits` and the flag `OAT_PER_ARM_INFERENTIAL` (`ctmle.py:346-470`) are removed.
A new `per_arm_parametric_support(estimator, data) -> SupportVerdict` reads only the configuration
and the prepared data: the strategy and design, the learner types (3.1), `cross_fit`, `repeats`,
the targeting options, the arm count, missingness, strata, weights, `id=`, `q_bounds` on a
continuous outcome, and the requested estimands. It returns the admitted part (`"a"`, and in X58b
`"b"`, `"c"`, `"d"`) or the first unmet axis, which the summary prints. `CTMLE._inference_status`
(`ctmle.py:894-946`) calls it where it called the old key. An admitted fit takes the supplying
status (`"influence_curve"`), or, after RM42b, the supplying status with its support row's label.

Every caller of the old key moves to the predicate in the same PR: `is_per_arm_oat` readers stay,
`test_outcome_adaptive_status.py`, `test_outcome_adaptive_per_arm.py`,
`test_outcome_adaptive_per_arm_extensions.py`, `test_estimated_weight_status.py` and
`test_ctmle_oat_per_arm_study_design.py` are rewritten against the predicate.

### 3.4 Curves on the result

An admitted estimate's `influence_curve` is the corrected curve, so `std_error`, `ci`, `pvalue`,
`covariance()` and derived contrasts read it. The ordinary adaptive-propensity curve moves to a
named diagnostic field that `plugin_std_error` and `plugin_interval` read on every `oat` fit. This
keeps `tests/studies/evidence/schema.py:46-76` (`reported_inference`, which reads the plug-in
accessors) returning the shipped numbers bit for bit for every registered study, and keeps the
`drtmle` parity subject. The schema docstring's sentence "an estimate whose inference the package
supplies gives the numbers it always gave" gains the X58 exception, and the new study reads
`std_error` and `ci` directly.

The old study's simultaneous-band cell sets the flag for one fit
(`tests/studies/ctmle_oat_per_arm_properties.py:384-391`). The flag goes, so that cell gets a
study-only hook that reproduces the shipped plug-in band. That is a result-neutral edit: an A/B
replay of the cell's first 20 seeds must be bit-identical before and after, and
`tests/canonical/provenance-revisions.md` records it if any gated hash moves (none is expected:
module hashes are not gated).

### 3.5 Numerical boundaries

| failure | where detected | behaviour |
| --- | --- | --- |
| outcome or mechanism MLE does not converge, or separation | the learner's fit (3.1) | refuse the fit with the learner's reason |
| a diagonal block of `A_n` is ill-conditioned (reciprocal condition below `1e-12`) | `_oat_stack` | the fit keeps its point estimates; `std_error` and `ci` raise `InferenceError` with reason code `INFERENCE_GAP` (RM42a) and the measured condition number; the summary prints why |
| the fluctuation score is not solved below the negligible bar | the shipped solver's check | the same `INFERENCE_GAP` refusal, naming the score |
| `g_bounds` or `alpha` binds on some rows | `_oat_stack` | no refusal: the indicator enters the Jacobian (2.6); the summary prints the clipped share per arm |

A data-dependent refusal of the interval is not a status. The status stays configuration-keyed;
the refusal is a numerical error on one fit, as the learners' convergence errors are.

### 3.6 Persistence and output

`result.save()` and `cleverly.load()` carry the learners (by value), the corrected curves, the
plug-in curves, the support verdict and the clipped shares. Round-trip tests extend
`assert_round_trips` to an admitted fit, a derived contrast of it and its summary. The summary of
an admitted fit states: the declared outcome model and mechanism basis; that the interval covers
the arm mean when the outcome model is correct, and its limit `psi*` otherwise; that it is
pointwise; and that the band is withheld until X58b.

## 4. Tests

### 4.1 Exact-law quadrature module

`tests/studies/oat_parametric_quadrature.py` ports `reviews/x58/x58_quad.py`: Gauss-Hermite over
`W`, each node expanded into the four `(A, Y)` cells, population fits as weighted Newton fits, and
`A`, `B` and the asymptotic covariance of `(psi_0, psi_1, ate)`. It also returns `psi*` for a
misspecified outcome model. A test pins its convergence (30 against 40 nodes per axis, relative
change below `1e-6` in every reported SD and in `psi*`).

### 4.2 Witnesses, each nonzero on its law

| id | check | law where the term is material | the mutation it must catch |
| --- | --- | --- | --- |
| W1 | the analytic `A_n` equals a central finite difference of `P_n U` in `theta`, block by block, to `1e-6` relative, on the quadrature grid | a misspecified outcome with no arm intercept in `x` (so `eps* != 0` and every block is nonzero; the design probe confirms each block's size before the test is written) | a wrong sign or a dropped factor in any single block |
| W2 | the corrected arm and ATE SDs at one draw of `n = 200,000` match the quadrature to 3% relative | `binary_active` | the shipped curve (ratio 0.845) and a reversed `c' IF_beta` (ratio well above 1.2) both fail |
| W3 | on a law with `kappa = 1` (`binary_active`), the corrected curve and the x17 oracle curve with the true `g_0` agree row-wise to `O(n^{-1/2})` (correlation above 0.999 at `n = 50,000`) | `binary_active` | a `c` built without the `R_a`-for-`g_0` substitution |
| W4 | `kappa_a` from the fit converges to the quadrature `kappa_a` | U-shaped `g_0` (0.937) and the bound law (1.058) | a curve that forces `kappa = 1` |
| W5 | the fixed-design reduction: with the outcome pinned (`OracleOutcome`, test-only, `beta` not estimated) the stack has no `beta` block and the curve equals the shipped curve times `kappa` | `binary_active` and the U-shaped law | a stack that keeps a `beta` block for a pinned outcome |
| W6 | the ATE curve is exactly the difference of the arm curves; the reported covariance equals the stacked one | the asymmetric law (W-d, correlation 0.039) | a covariance that drops the cross term |
| W7 | point parity: new learners against the study pipelines, `psi` within `1e-8` | `binary_active` | a mechanism basis that differs from the pipeline |

Each mutation runs as a deliberate-mutation control in the fast tier (the X16 and X46 pattern):
copy the source outside the repo, record its hash, apply the mutation, assert the witness fails,
restore and verify the hash.

### 4.3 Predicate, status, refusals, persistence

- One test per predicate axis: the admitted value is admitted, and each neighbour is refused with
  the axis named (learner type, `cross_fit`, `repeats`, targeting options, arms, missingness,
  strata, weights, `id=`, `q_bounds`, estimands). The predicate never reads a fitted array: a test
  calls it on an unfitted estimator and prepared data only.
- Status: an admitted fit reports `std_error`; a sklearn-pipeline fit of the same law keeps
  `generated_design_plugin`.
- `plugin_std_error` on an admitted fit equals the shipped curve's SE (the parity subject).
- Numerical refusals of 3.5: a separated outcome, a separated mechanism, a forced ill-conditioned
  block, an unsolved fluctuation.
- Round trips of 3.6.

## 5. Study `ctmle-oat-per-arm-parametric` (X58a)

Python only, in sample, cheap: one `CTMLE` per-arm fit costs about 0.03 s at `n = 1,500` and
0.04 s at `n = 8,000` on this VM. The study runs in the cloud in saved parts (Eric, 2026-10-14),
after the pre-queue Opus high design review.

### 5.1 Laws

| law | role | truth |
| --- | --- | --- |
| `binary_active` (`oat_per_arm_laws.py`) | the revert law; the primary | `LAW.truth()` quadrature |
| `binary_sharp_null` | type I error | the same |
| U-shaped `g_0` (new, from `x58_quad.py` W-b) | `kappa != 1` | quadrature |
| steep `g_0` with declared `g_bounds = (0.05, 0.95)` (new, W-c; 12.4% of rows clipped at the limit) | a binding bound | quadrature |
| a bounded continuous outcome: `Y ~ Beta` with mean `Qbar_0` from `binary_active`, `q_bounds = (0, 1)` | the quasi-binomial outcome | the same truth as `binary_active` |
| `binary_active` with `W1` dropped from the outcome features | the pseudo-true cell | `psi*` from the quadrature module |

### 5.2 Cells

Every cell fits the admitted configuration with `ParametricOutcome` and `ParametricMechanism`.

| family | cell | n | reads |
| --- | --- | --- | --- |
| `interval_calibration` | `binary_active__corrected` | 1,500 | SE ratio and coverage for `ey0`, `ey1`, `ate`, with the harness's `shrunken_se_control` and `noise_control` |
| `interval_calibration` | `shipped_curve_control` | 1,500, same draws | the plug-in SE: a negative control that must fail the band (expected ratio 0.845) |
| `root_n_and_efficiency` | `n_500`, `n_2000`, `n_8000` | ladder | SE ratio, coverage and `sqrt(n)` SD against the quadrature SD 1.1234 |
| `interval_calibration` | `kappa_law__corrected` | 1,500 | SE ratio and coverage with the cubic and the linear basis |
| `interval_calibration` | `bounds_active__corrected` | 1,500 | SE ratio and coverage; the clipped share reported |
| `interval_calibration` | `bounded_outcome__corrected` | 1,500 | SE ratio and coverage |
| `interval_calibration` | `pseudo_true__corrected` | 1,500 | coverage of `psi*`; coverage of `psi_0` reported, not gated (it is expected to fail: bias 0.037 per arm) |
| `joint` | `arm_covariance` | 1,500 | the Monte Carlo covariance of `(psi_0, psi_1)` against the mean reported covariance, with a bootstrap interval; reported on the asymmetric law, where it is nonzero |
| `generated_design` | `oracle_design` against `estimated` | 1,500 | the pinned-outcome pair, a reporting diagnostic as in the parent study |
| `type_i_error` | `sharp_null` | 1,000 | rejection rate of `ate` |
| `power` | `alternative` | 2,000 | rejection rate, exact-law power computed in the design test |

The primary rows of `ey0`, `ey1` and `ate` (bias, SE ratio, coverage) at `n = 1,500` are the
part (a) re-measurement of the `ctmle-oat-per-arm` primary rows (in sample there,
`canonical_ctmle_oat_per_arm.py:296`).

### 5.3 Sizes

Replicates per cell come from a calibration pilot under the arm-pooled predictive rule
(project memory, "Study design lessons"): each estimand's true SE ratio is modelled as
`N(pilot mean, s^2 / k_eff + tau^2)` with `tau` at its 80% upper bound, and the size is the
smallest multiple of 400 whose family-wise pass probability is at least 0.95. The probe's
finite-sample ratios (1.013 at 1,500, about 1.04 at 6,000) and the ladder's `n = 500` rung decide
the size. Every cell is read at its declared size before the declaration (lesson: a probe below
size can hide a deficit). The power cell's exact-law power reaches the declared floor in the design
test. Expected budget: under 10 CPU-hours for the whole study.

### 5.4 Declared reading

Declared before the run, in the study module: a red calibration row is finite-sample only under
the AGENT-BRIEF rule (its 99% SE-ratio interval contains 1, its coverage is consistent with 0.95,
and diagnosis finds no defect). The `shipped_curve_control` cell must be red; if it passes, the
cell cannot see the term and the study is redesigned. The pseudo-true cell's `psi_0` coverage is
reported, not gated.

### 5.5 Comparators

No R comparison measures the corrected uncertainty: `drtmle`'s `adapt_g` reports the shipped
curve. R parity of the point estimate carries through W7 (4.2). The evidence page labels the
corrected interval as Python property evidence with no comparator, which the theory-and-comparators
rule allows.

### 5.6 The old study

`ctmle-oat-per-arm` keeps its artifacts, its thresholds and its red cells under F19. Its fits use
sklearn pipelines, so the predicate does not admit them and no number moves (3.4). Its
cross-fitted cells (`interval_calibration/binary_active__correctly_specified` and the
`generated_design` pair are cross-fitted, `ctmle_oat_per_arm_properties.py:3-4`) belong to part
(c), not (a) as `docs/roadmap.md:992-995` says. X58a corrects that mapping; X58b re-measures those
cells under its fresh declaration.

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/collaborative-tmle.md` | a new section "Parametric per-arm intervals": the stack, the closed form of 2.3, the conditions of 2.7, what the interval covers (2.8), the clip behaviour, and the support predicate; the `OAT_PER_ARM_INFERENTIAL` paragraph (`:355`) and key row (`:310`) are rewritten |
| `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle-parametric.md` | new evidence page for the study |
| `docs/technical-reference/inference.md` | the status table row for an admitted `oat` fit |
| `docs/technical-reference/hard-stop-review.md:175` | the corrected X58 condition (2.5) |
| `docs/roadmap.md` | X58a delivered: part (a) leaves the row; the part mapping of 5.6 is corrected; F19's per-arm text names the delivered part |
| `docs/technical-reference/scope-and-refusals.md` | the predicate's refused axes |
| the validation grid and `tests/studies/evidence/registry.py` | the new study's row |

Every page goes through the prose ledger (`python -m tests.prose`, then `--update`), and the
theory section gets the Opus high statistical-claims review before merge (usage control (d)).

## 7. Order of work and dependencies

| step | depends on | where |
| --- | --- | --- |
| 1. Learners (3.1), the stack module (3.2), the quadrature module (4.1), witnesses W1-W7 and their mutation controls | nothing | cloud, now (Python-only groundwork) |
| 2. The pilot and the design test for the study (5.3) | step 1 | cloud, now |
| 3. The predicate, status, curve fields, numerical refusals, persistence (3.3-3.6) | RM42a merged (reason codes for 3.5) and RM42b merged (support rows and the label) | cloud, after RM42a and RM42b |
| 4. Implementation review (Opus high), remediation | step 3 | cloud |
| 5. Pre-queue design review (Opus high), then the declared study run in saved parts | step 4 | cloud |
| 6. Post-run review, docs, prose ledger, `nox -s docs`, the PR, CI, merge | step 5 | cloud |
| 7. X58b: plan delta, then the same loop | X58a merged | cloud |

Steps 1 and 2 go on `claude/project-thread-qm2csl` in `cleverly-tmle` as pushed commits, with no
PR until the study's results are committed (project rule). If RM42b's row design changes the
predicate's return type, step 3 adapts the predicate; the stack and learners do not depend on it.

## 8. Open questions, each with a recommended answer

| # | question | recommendation |
| --- | --- | --- |
| Q1 | Should X58a admit a misspecified outcome model, whose interval covers `psi*` and not the arm mean? | Yes, with the stated condition, as X52 does. The predicate cannot test correctness, and refusing every fit would refuse the correct ones too |
| Q2 | Keep the bounded continuous outcome in X58a? | Yes: the stack is identical and it costs one cell |
| Q3 | Withhold the binary band in X58a? | Yes: the roadmap gives the band cell to part (b). The pointwise intervals ship |
| Q4 | Citations for the docs: Saul and Hudgens (2020), Stefanski and Boos (2002) and van der Vaart (1998) Theorem 5.21 | Send the three locator checks to the local research session through the coordinator now, so the docs step has first-hand reads |
| Q5 | Should the full-mechanism route ship as an option? | No: section 2.5 shows it is dominated |

## 9. Corrections this row makes to merged text

| where | current text | correction |
| --- | --- | --- |
| `hard-stop-review.md:175` | coverage of `psi_0` "or a known or consistently estimated `g_0` on the full-mechanism route" | coverage of `psi_0` needs a correct outcome model, or a mechanism limit equal to `g_0`; otherwise the interval covers `psi*` |
| `docs/roadmap.md:955-956` and `:1936` | "With a parametric adaptive mechanism, the `gamma` and `epsilon` terms also enter" | under a correct outcome model the `gamma` terms vanish, and the fluctuation term enters with the factor `kappa_a`, which is 1 when the mechanism model holds for the projection |
| `docs/roadmap.md:992-995` | part (a) takes `interval_calibration/binary_active__correctly_specified` and the binary `generated_design` pair | those cells are cross-fitted, so part (c) takes them; part (a) takes the in-sample primary rows |
| `docs/roadmap.md:1003` | the full-mechanism route "lifts that refusal" | the route is evaluated and not built; the refusal stays |
