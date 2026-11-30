# X5 sources

Rev 1, 2026-11-29

Read first-hand in the cloud on 2026-11-29 by the X5 row thread. The arXiv versions were read in
full, supplements included. The published versions of [1] and [2] are blocked here (HTTP 403 from
`academic.oup.com`); the coordinator has asked the local research thread for their locators and
any text that differs, to land as `rows/X5/sources-published.md`. Until then every locator below
is an arXiv locator and says so. [3] is the published Annals text (the IMS reprint on arXiv).

| id | source | version read |
| --- | --- | --- |
| [1] | Díaz, Hejazi, Rudolph and van der Laan, "Non-parametric efficient causal mediation with intermediate confounders", *Biometrika* 108(3), 627-641 (2021), doi 10.1093/biomet/asaa085 | arXiv:1912.09936v2 (29 May 2020), main text and supplement S1-S8 |
| [2] | Hejazi, Rudolph, van der Laan and Díaz, "Nonparametric causal mediation analysis for stochastic interventional (in)direct effects", *Biostatistics* 24(3) (2023), doi 10.1093/biostatistics/kxac002 | arXiv:2009.06203v4 (11 Jan 2022), main text and supplement S1-S7 |
| [3] | Tchetgen Tchetgen and Shpitser, "Semiparametric theory for causal mediation analysis: efficiency bounds, multiple robustness and sensitivity analysis", *Annals of Statistics* 40(3), 1816-1845 (2012), doi 10.1214/12-AOS990 | arXiv:1210.4654v1, the published typesetting |
| [C1] | R `medoutcon`, github.com/nhejazi/medoutcon | commit `307b576790e52c70d05fef8af00e9a88a2147e06` (2026-10-20), version 0.2.5 |
| [C2] | R `medshift`, github.com/nhejazi/medshift | commit `0ae0572fc5e37a8595b798909057afbc48304236` (2022-02-01), version 0.1.4 |

Not read, so not citable: Díaz and Hejazi (2020) *JRSSB* (the stochastic effects with no
intermediate confounder, arXiv:1901.02776v2 was downloaded but only its title page read); Zheng and
van der Laan (2012, 2017); VanderWeele, Vansteelandt and Robins (2014); Benkeser and Ran (2021);
Kennedy (2019) beyond what the package already cites.

## Notation used in the plan

`O = (W, A, Z, M, Y)`: baseline `W`, treatment `A`, intermediate confounder `Z` (affected by `A`,
confounds `M -> Y`), mediator `M` (possibly multivariate), outcome `Y`. This is [1]'s notation.
[2] writes `L` for the intermediate confounder and `Z` for the mediator; below its formulas are
rewritten in [1]'s letters (`L -> Z`, `Z -> M`).

Nuisances ([1] section 2, eq. (4) and Lemma 1, arXiv p. 5-7):

- `g(a | w) = P(A = a | W = w)`; `h(a | m, w) = P(A = a | M = m, W = w)`;
- `b(a, z, m, w) = E(Y | A = a, Z = z, M = m, W = w)`;
- `q(z | a, w)` and `r(z | a, m, w)`: the densities of `Z` given `(A, W)` and given `(A, M, W)`.

## [1] Interventional effects under an intermediate confounder

**Estimand** (section 2.1, arXiv p. 5-6). `G_a` is a draw from the law of `M_a` given `W`. With
two user-given levels `a'`, `a*`, the interventional total effect decomposes as
`E(Y_{a',G_{a'}} - Y_{a*,G_{a*}}) = E(Y_{a',G_{a'}} - Y_{a',G_{a*}})` (indirect, through `M`)
`+ E(Y_{a',G_{a*}} - Y_{a*,G_{a*}})` (direct), eq. (2). The building block is
`theta_c = E(Y_{a',G_{a*}})`. The paper states that the sum of the interventional direct and
indirect effects is not the ATE (p. 5).

**Identification** (p. 6, citing VanderWeele et al. 2014). Under (i) `Y_{a,m} ⊥ A | W`,
(ii) `M_a ⊥ A | W`, (iii) `Y_{a,m} ⊥ M | (A, W, Z)`, and positivity,
`theta = ∫ b(a', z, m, w) q(z | a', w) p(m | a*, w) p(w) dν`, eq. (3). No cross-world assumption.

**EIF** (Theorem 1, eqs. (4)-(7), p. 6). With
`c(a, z, m, w) = p(m | a*, w) / p(m | a, z, w)`,
`u(z, a, w) = ∫ b(a, z, m, w) p(m | a*, w) dm`,
`v(a, w) = ∫∫ b(a', z, m, w) q(z | a', w) p(m | a, w) dm dz`,
the EIF is `D_P(o) - theta` with

```text
D_P(o) = 1{a = a'}/g(a'|w) * c(a', z, m, w) * {y - b(a', z, m, w)}             (5)
       + 1{a = a'}/g(a'|w) * {u(z, a', w) - ∫ u(z, a', w) q(z|a', w) dz}        (6)
       + 1{a = a*}/g(a*|w) * {∫ b(a', z, m, w) q(z|a', w) dz - v(a*, w)}        (7)
       + v(a*, w).
```

Supplement S1 derives it as the influence curve of the NPMLE on a discrete law (delta method,
"the algebraic derivations ... are omitted").

**Reparameterization for a high-dimensional mediator** (Lemma 1, eqs. (8)-(10), p. 7; proof S2,
Bayes' rule):

```text
c(a, z, m, w) = [g(a|w) q(z|a,w) h(a*|m,w)] / [g(a*|w) r(z|a,m,w) h(a|m,w)]     (8)
u(z, a, w)    = E{ b(A,Z,M,W) c(A,Z,M,W) | Z = z, A = a, W = w }                (9)
v(a, w)       = E{ ∫ b(a', z, M, W) q(z|a', W) dz | A = a, W = w }              (10)
```

So `M` enters only through regressions (`h`, `r`, `b`), and `u`, `v` are regressions of
pseudo-outcomes built from the other nuisances on `(Z, A, W)` and `(A, W)`. `Z` must be
low-dimensional because `q` and `r` are densities of `Z` (p. 7). The text allows at most one of
`M`, `Z` to be high-dimensional (section 2, p. 3).

**Multiple robustness** (Lemma 2, p. 7-8): `P D_{eta1} = theta` when (i) `v1 = v` and one of
`(q1, h1, r1) = (q, h, r)`, `(b1, q1) = (b, q)`, `(b1, u1) = (b, u)`; or (ii) `g1 = g` and one of
the same three. The paper notes (p. 8) that under Lemma 1's reparameterization a consistent `u`
or `v` generally needs consistent `(b, q, r, h)`.

**Second-order remainder** (supplement Theorem 4, arXiv supplement p. 3-4, proof eqs. (S3)-(S12)).
`P D_{eta1} - theta` is a sum of four terms, each a product of two nuisance errors:
`(v1 - v)(1 - g/g1)` at `a*`; `(density-ratio error in q, h, r, g) x (b - b1)`;
`(u - u1)(q1 - q)`; `(b1 - b)(q1 - q)`. As typeset in the arXiv supplement, the second term's
weight reads `g(a')/g1(a*)`, which does not match eq. (8)'s `g(a'|w)/g(a*|w)` ratio; the local
read of the published supplement is asked to check it. Every term is a product. No nuisance is a
regression on an estimated index (`u` and `v` regress generated outcomes on the fixed covariates
`(Z, A, W)` and `(A, W)`), so the remainder does not have the linear-remainder form of
`guide/linear-remainder-audit.md`.

**One-step** (section 4.1, eq. (11), Theorem 2, p. 8-9): cross-fitted mean of `D_{eta_hat}`.
Theorem 2 conditions: (i) positivity `P{g(a*|W) > ε} = P{r(Z|a',M,W) > ε} = P{h(a'|M,W) > ε} = 1`;
(ii) `||v̂ - v|| ||ĝ - g|| + ||b̂ - b|| {||q̂ - q|| + ||ĥ - h|| + ||r̂ - r||} + ||û - u|| ||q̂ - q||
= o_P(n^{-1/2})`. Then `sqrt(n)(theta_os - theta) -> N(0, Var D)`, the efficiency bound, and the
Wald interval uses the empirical variance of the cross-fitted `D` (p. 9). Weight stabilization of
terms (5), (6), (7) by their weights' empirical means keeps Theorem 2 (p. 9-10).

**TMLE** (section 4.2, eqs. (12)-(14), Steps 1-6, Theorem 3, p. 10-11). Binary `Z` and
`Y in [0, 1]` (bounded `Y` rescaled). For binary `Z`, (6) becomes
`1{a=a'}/g(a'|w) {u(1,a',w) - u(0,a',w)} {z - q(1|a',w)}`, eq. (13), and (7) sums over
`z in {0, 1}`, eq. (14). Steps:

1. initialize at the cross-fitted `eta_hat`;
2. covariates `H_Y = 1{A=a'}/g(a*|W) * c*(A,Z,M,W)` and
   `H_Z = 1{A=a'}/g(a'|W) * {u(1,A,W) - u(0,A,W)}`;
3. logistic tilts `logit b_β = logit b + β_Y H_Y` and `logit q_β(1|A,W) = logit q + β_Z H_Z`, no
   intercept, offset the initial fit;
4. iterate 2-3 until the score equations are solved to `{sqrt(n) log n}^{-1}` times their
   standard deviation;
5. pseudo-outcome `Ỹ = Σ_z b̃(a', z, M, W) q̃(z | a', W)`; cross-fitted regression `ṽ` of `Ỹ`
   on `(A, W)`; covariate `H_M = 1{A = a*}/g(A|W)`;
6. tilt `logit v_β = logit ṽ + β_M H_M` (logistic regression of `Ỹ` on `H_M`, no intercept,
   offset `logit ṽ`); `theta_tmle = n^{-1} Σ ṽ(a*, W_i)`.

Theorem 3: binary `Z`, Theorem 2's (i) and (ii) with `η̃`; then the TMLE is asymptotically normal
at the efficiency bound, with the Wald interval of the EIF variance. Proof (supplement S4): the
last iteration solves the summed scores of (12)-(14); the empirical-process term is handled
conditional on the training folds over the finite-dimensional tilt class `{D_{η_j, β}: β in B}`
(van der Vaart and Wellner 1996, Theorems 2.14.2 and 2.7.2). The TMLE is the cross-fitted form of
Zheng and van der Laan (2011): pooled tilts over out-of-fold initial fits.

**What [1] leaves open** (p. 11-12): a continuous `Z` "may also be incorporated" with continuous
fluctuation models (not developed); a multivariate `Z` "would require a multivariate fluctuation
model and is the subject of future research". The one-step covers a high-dimensional `Z` with a
low-dimensional `M` (supplement S6, Lemma 4, Lemma 5, Theorem 5, the roles of `M` and `Z`
swapped in the reparameterization).

**Simulation** (section 5, p. 12-13): binary `W1, W2, W3, A, Z, M, Y` law; n in {200, 800, 1800,
3200, 5000}; 500 datasets; super learner (HAL, GLM, intercept) and one-at-a-time misspecification
by an intercept-only model. Only an inconsistent `q` breaks consistency, as Lemma 2 predicts. TMLE
beats the one-step in finite samples. Coverage near nominal in several misspecified scenarios is
attributed to anti-conservative variance and is not expected in general (p. 12-13).

**Natural effects as a special case.** With no intermediate confounder (`Z` degenerate), `q = r = 1`,
`c = g(a') h(a*|m,w) / {g(a*) h(a'|m,w)}`, term (6) vanishes, and `theta` is the mediation
functional of [3]. [C1] uses exactly this reduction for its natural effects (below). [1] does not
state this reduction as a result; it follows from eqs. (3)-(8) by setting `Z` constant.

## [3] Natural effects with no intermediate confounder

**Identification** (section 2.1, p. 1821-1822). Under consistency, sequential ignorability
(`{Y_{e',m}, M_e} ⊥ E | X` and `Y_{e',m} ⊥ M | E = e, X`, a cross-world condition on
`Y_{e',m}` and `M_e`) and positivity, `theta_0 = E(Y_{1,M_0}) = ∫∫ E(Y|E=1,M=m,X=x) f(m|E=0,x)
f(x)`, eq. (2), and `delta_e = E(Y_e)`, eq. (3). NDE `= theta_0 - delta_0`, NIE `= delta_1 -
theta_0`; risk-ratio and odds-ratio scales (p. 1822). The paper (p. 1822-1823, citing Avin,
Shpitser and Pearl 2005) states natural effects are not identified with an exposure-induced
mediator-outcome confounder, even an observed one, and that the second ignorability condition
cannot be enforced by randomization, so it calls for a sensitivity analysis (section 8).

**EIF** (Theorem 1, p. 1823-1824):
`1{E=1} f(M|E=0,X) / {f(E=1|X) f(M|E=1,X)} {Y - E(Y|X,M,E=1)} + 1{E=0}/f(E=0|X) {E(Y|X,M,E=1)
- η(1,0,X)} + η(1,0,X) - theta_0`, with `η(e,e*,X) = ∫ E(Y|X,m,E=e) f(m|E=e*,X) dm`; the NDE and
NIE EIFs follow by subtraction, and the ratio scales by the delta method (p. 1824). This equals
[1]'s `D` with `Z` constant and `(a', a*) = (1, 0)` after Bayes' rule on `f(M|E)`. Theorem 2
(section 2.3) gives triple robustness of the estimating equation (not needed for a TMLE plan).

## [2] Stochastic interventional effects, including an incremental tilt

**Estimand** (section 2.2, eq. (6), p. 5). `A_δ` is a draw from a user-given law `g_δ(a|w)`;
`G_δ` a draw from the law of `M_{A_δ}` given `(A_δ, W)`; `G` the same under the natural `A`. The
effect `ψ_δ = E{Y_{A,G} - Y_{A_δ,G_δ}}` decomposes into DE `= E{Y_{A,G} - Y_{A_δ,G}}` and
IE `= E{Y_{A_δ,G} - Y_{A_δ,G_δ}}`. Note the sign: both compare the natural course against the
intervention, and `ψ` is a population-intervention effect, not an arm contrast.

**Identification** (Theorem 1, eq. (7), p. 6; proof supplement S2). In [1]'s letters,
`theta_{1,δ} = ∫ b(a,z,m,w) q(z|a,w) p(m|a,w) g_δ(a|w) p(w)` and
`theta_{2,δ} = ∫ b(a,z,m,w) q(z|a,w) p(m|w) g_δ(a|w) p(w)`, with `p(m|w)` the mediator law
marginal over the natural `A`. `ψ_D = theta_{1,0} - theta_{2,δ}`, `ψ_I = theta_{2,δ} -
theta_{1,δ}`, where `theta_{1,0}` uses `g_0 = g`. Assumptions A2 (support of `g_δ` inside that of
`g`), A3 (mediator positivity `p(m|a,w) > 0`, `p(m|z,a,w) > 0`), A4-A6 (no unmeasured `A-Y`,
`M-Y` given `(Z, A, W)`, and `A-M` confounding). No cross-world assumption (p. 6). With no
intermediate confounder the effects reduce to Díaz and Hejazi (2020) (p. 6; not read here).

**EIF** (Theorem 2, eqs. (8)-(12), p. 7-8). With
`u(m,a,w) = ∫ b(a,z,m,w) q(z|a,w) dz`, `ū(a,w) = ∫ u(m,a,w) p(m|a,w) dm`,
`v(z,a,w) = ∫ b(a,z,m,w) p(m|a,w) dm`, `v̄(a,w) = ∫ v(z,a,w) q(z|a,w) dz`,
`s(z,a,w) = ∫ b(a,z,m,w) p(m|w) dm`, `s̄(a,w) = ∫ s(z,a,w) q(z|a,w) dz`,
`H1 = g_δ(a|w) p(m|a,w) / {g(a|w) p(m|a,z,w)}`, `H2 = g_δ(a|w) p(m|w) / {g(a|w) p(m|a,z,w)}`,
the EIF of `theta_{j,δ}` is `S^j + S^{j,A} - theta_{j,δ}` with

```text
S^1 = H1 {y - b} + g_δ/g {v(z,a,w) - v̄(a,w) + u(m,a,w) - ū(a,w)} + ∫ ū(a,w) g_δ(a|w) da
S^2 = H2 {y - b} + g_δ/g {s(z,a,w) - s̄(a,w)}                        + ∫ u(m,a,w) g_δ(a|w) da
```

and `S^{j,A}` the score of `g`, which depends on the intervention. For the exponential tilt
`g_δ ∝ exp(δa) g(a|w)` (eq. (4)), Lemma 2: `S^{1,A} = g_δ/g {ū(a,w) - ∫ ū g_δ}` and
`S^{2,A} = g_δ/g {q̄(a,w) - ∫ q̄ g_δ}`, with `q̄(a,w) = ∫ u(m,a,w) p(m|w) dm` (the paper's
`q(a, w)`, renamed here to avoid a clash with [1]'s `q`). Lemma 3 (binary `A`, Kennedy's IPSI,
odds multiplied by `δ' = exp(δ)`): `S^{j,A} = δ' q_j(w) {a - g(1|w)} / {δ' g(1|w) + 1 - g(1|w)}^2`,
`q_1(w) = ū(1,w) - ū(0,w)`, `q_2(w) = E{u(M,1,W) - u(M,0,W) | W = w}` (the inner expectation
over the natural law of `M` given `W`). Unlike [1], the `g` score is nonzero, so the efficiency
bound differs between an observational study and a trial (p. 8).

**Reparameterization** (Lemma 4, eq. (18), p. 9): for a low-dimensional intermediate confounder,
`v`, `s` and `ū` are regressions with density-ratio weights `q(z|a,w)/r(z|a,m,w)` and
`g(a|w)/h(a|m,w)` (the paper's `b/d` and `g/e`), and `H1 = (g_δ/g)(q/r)`, `H2 = (g_δ/h)(q/r)`.

**Robustness** (Lemmas 5 and 6, Table 1, p. 9-10). For a modified treatment policy satisfying A1,
six configurations; for the exponential tilt only configurations 1-4, all with `g1 = g`: "the EIF
... is not robust to inconsistent estimation of g" (p. 10), though the bias stays second order.
Lemma S2 (supplement S7) gives the remainder: the MTP terms (S6)-(S10) plus two terms in
`(c1 - c)`, with `c(w) = {∫ exp(δa) g(a|w) da}^{-1}`, one of them squared. Every term is a
product of two errors; no regression on an estimated index.

**Estimators** (section 4, p. 10-12). One-step eq. (19); Theorem 3: (C1) the EIF and its estimate
bounded; (C2) `||b̂ - b|| {||ĝ - g|| + ||ĥ - h|| + ||r̂ - r||} + ||ĝ - g|| {||ū_hat - ū|| +
||q̄_hat - q̄||} + ||q̂ - q|| {||v̂ - v|| + ||ŝ - s||} = o_P(n^{-1/2})` (rewritten in [1]'s letters);
and (C3) an A1 policy, or (C4) the exponential tilt with `∫ (ĝ - g)^2 = o_P(n^{-1/2})`. Then the
one-step is asymptotically normal at the bound, pointwise in `δ`, with a Wald interval
(p. 10-11). TMLE: Theorem 4 under the same conditions (p. 12); algorithm in supplement S4, for a
binary intermediate confounder: tilts of `b` on covariates `H_D, H_I`, of `q(1|A,W)` on
`K_D, K_I`, of `g(1|W)` on `M_D, M_I`, then `ū` on `(1, J = g_δ/g)` with an intercept; the TMLE
is the substitution `n^{-1} Σ ∫ {ū(a,W) g(a|W) - u(M,a,W) g_δ(a|W)} da` for DE and
`n^{-1} Σ ∫ {u(M,a,W) - ū(a,W)} g_δ(a|W) da` for IE (eq. (21)). Proof (supplement S6) as in [1].
The S4 algorithm states one pass per step and does not state a stopping rule beyond "iteratively
... solved up to ... o_P(n^{-1/2})" (p. 11).

## [C1] `medoutcon` at `307b5767`

- `medoutcon(W, A, Z, M, Y, effect = c("direct", "indirect", "pm"), contrast, ...)`,
  `R/medoutcon.R:124-149`. `Z = NULL` selects the natural effects by setting `Z := 1`
  (`R/medoutcon.R:155-160`) and forcing intercept-only `q`, `r` (`R/estimators.R:126-181`);
  it asserts the `u` term is zero (`:273-276`). `effect = "pm"` adds a proportion mediated on the
  log scale, natural effects only (`R/medoutcon.R:300-337`).
- Defaults: `cv_folds = 10`, `max_iter = 10`, `tiltmod_tol = 2`, `g_bounds = c(0.005, 0.995)`
  (`R/medoutcon.R:141-149`); GLM for `g, h, b, q, r`, HAL for `u, v`.
- Each contrast `(a', a*)` is a separate cross-fit with its own folds (`R/medoutcon.R:188-262`).
  DE `= theta(1,0) - theta(0,0)`, IE `= theta(1,1) - theta(1,0)` with `contrast = (a', a*)`;
  the effect's EIF is the difference of the two runs' EIFs (`:265-297`).
- EIF (`R/estimators.R:253-279`): `c* = (g'/g*)(q/r)(h*/h')`, each of terms (5)-(7)
  stabilized by its weight's mean.
- `u` pseudo-outcome `b(a',Z,M,W) c*` regressed on `(Z, A, W)` over all rows, predicted at `A = a'`
  (`R/fit_mechanisms.R:596-725`); `v` pseudo-outcome `Σ_z b(a',z,M,W) q(z|a',W)` regressed on
  `(A, W)` (`:727-930`). Pseudo-outcomes use the training-fold in-sample predictions of the other
  nuisances.
- TMLE (`R/estimators.R:694-1030`): weighted logistic tilts with covariate in the linear predictor
  and the IPW `1{A=a'}/g'` as a case weight (`:825-869`, `:887-937`), so the solved score is
  Step 2's; the `q` tilt keeps the initial `u` difference (`:888`) rather than recomputing `u`
  after `b` moves; a tilt coefficient above `tiltmod_tol = 2` in absolute value, or a fit that
  does not converge, is set to zero (`:848-854`, `:915-921`); the convergence tests read
  `mean(score) > crit` without an absolute value (`:801`, `:881`), so a negative mean score skips
  that tilt; the `v` tilt is an intercept-only weighted logistic fit (`:982-994`); the reported
  EIF is the initial cross-fitted EIF re-centred at the TMLE (`:998`, `:1025`), not the EIF at the
  targeted nuisances.
- Each listed behaviour is a comparator difference to document, not a behaviour to copy (the
  roadmap's rule: a comparator's bug stays a bug).

## [C2] `medshift` at `0ae0572f`

Implements stochastic (incremental) mediation effects with arguments `W, A, Z, Y, delta` and no
intermediate confounder (`R/medshift.R:59-79`; its `Z` is the mediator). It is a related-target
comparator for [2] with no intermediate confounder only; nothing implements [2] with one.
