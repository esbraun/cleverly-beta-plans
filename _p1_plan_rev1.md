# P1 plan: EP learner, parts (a) to (c) (rev 1)

Row P1 of `docs/roadmap.md` ("P1. EP learner", parts (a) to (c)). Code read at `b7e799cb` (the
working branch `claude/project-thread-r45xys` differs only in `docs/roadmap.md`; roadmap line
numbers below are the branch's). Author: planning subagent, 2026-11-05. Reviewer and implementer
read this file with no other context.

Shorthand used throughout:

- **EPL** = van der Laan, Carone and Luedtke, "Combining T-learning and DR-learning: a framework
  for oracle-efficient estimation of causal contrasts", arXiv:2402.01972**v2** (2026-03-19), a
  preprint. Every locator is v2's. Read first-hand on the owner's machine; the read is
  `P1-sources.md` in this repo. arxiv.org is blocked here, so this plan relies on that read.
- `W` the adjustment covariates, `V` the declared modifiers (`V` is a subset of `W`), `A` the
  treatment, `Y` the outcome on the package's scaled `[0, 1]` scale, `mu(a, w) = E[Y | A=a, W=w]`,
  `pi(a | w) = P(A=a | W=w)`, `tau(w) = mu(1, w) - mu(0, w)`, `phi_k(v)` a declared basis of
  dimension `k`.
- "curve" = a function of `V` that the fit returns for prediction; "projection" = a
  finite-dimensional coefficient vector with an interval.

## 0. Sources read

| source | locator | what it gives this plan |
| --- | --- | --- |
| EPL (`P1-sources.md` sections 1 to 8) | Sec 2.1 | data `O = (W, A, Y)` iid, bounded `Y`, discrete `A` in the general loss (eq (1) sums over arms `s`) |
| EPL | Sec 2.2; eq (1); Example 1 eq (2); Example 2 eq (3) | estimand `theta_0 = argmin_{F closure} R_0(theta)` over a declared convex class; CATE risk `E[theta^2 - 2 theta tau]`; log-CRR risk `E[(mu1+mu0) log(1+e^theta) - mu1 theta]`; the same risks over `L2(P_V)` give the `V`-specific contrasts |
| EPL | Lemmas 15, 16 (Sec 2.2) | existence and uniqueness of `theta_0` under strong convexity; holds for CATE and CRR |
| EPL | Thm 1 (Sec 2.3), A1 | EIF of the **risk at a fixed theta**, `D = L_mu + Delta - R`, `Delta = (1/pi) sum_m H_m h_m(theta)(y - mu)`; for CATE the one-step risk is the DR-learner risk |
| EPL | Algorithm 1, Algorithm 2, eqs (6), (7) | the meta-algorithm; the pooled weighted offset regression over all rows with each row's out-of-fold nuisances; Methods 1 (offset logistic, `Y` in `[0,1]`) and 2 (offset linear) |
| EPL | App C.1 | the CATE simplification: one feature block `(2a - 1) phi_k(w)` |
| EPL | App C.2 | Method 3, bound preserving: rescale to `[a, b]`, then logistic |
| EPL | Sec 3.1, Sec 3.2, Algorithm 3 | final stage: CATE regress `mu*(1,W) - mu*(0,W)` on `V`; log-CRR weighted logistic of `mu*1/(mu*1+mu*0)` with weight `mu*1+mu*0`; the DR CRR loss is nonconvex, so EPL builds no CRR DR-learner |
| EPL | Algorithm 4 and the text after it | `k` by J-fold CV of the one-step risk; nuisance leakage noted; refitting nuisances per training fold avoids it |
| EPL | Sec 2.3 last paragraph, Sec 5.1 | `mu*` depends on all rows through `beta_n`, so the EP loss is not fold-independent; sup-norm entropy (C4) replaces sample splitting |
| EPL | Sec 4 Example 1 | with a linear class and fixed `k`, the debiasing regression is a TMLE of the best linear projection (BLP) of the CATE |
| EPL | Sec 4 after eq (6) | 1/pi weights: instability under weak overlap |
| EPL | Sec 5.1 C1 to C4, Thm 2, Lemmas 12 and 14 | rate and sieve conditions; uniform risk efficiency (Gaussian process over `F`); risk DR when the loss is linear in `mu` (CATE and log-CRR are) |
| EPL | Sec 5.2 Thms 3 to 5, C5, C6 | oracle rate; ERM EP within `O_p(eps_n)` of the oracle learner; oracle efficiency `||theta*_n - theta_n0|| = O_p(E||theta_n0 - theta_0||)` |
| EPL | Sec 5.1 after C3; Sec 7.1 | no theorem for CV-chosen `k` ("it can be shown"); GAM at fixed tuning is the only ERM among experiment learners; MARS, RF, xgboost are greedy and outside the theorems |
| EPL | Sec 7.1, App B.2 | simulation laws (d=3 and d=20 CATE, d=3 log-CRR), 1,000 datasets per cell, `n` 500 to 5,000, additive cosine sieve, first six frequencies by CV |
| EPL | Sec 8; `P1-sources.md` section 8 | `hte3` at `eac64673f6fdf75f130275646657f08d1cb198e9` (`Lrnr_cate_EP`, `Lrnr_crr_EP`); comparator settings: `targeting_style="dr"`, no lasso screening, declared `basisN`, declared interaction order |
| shipped point-treatment theory | `docs/technical-reference/point-treatment-tmle.md` "What this solves"; `src/cleverly/targets/builtin.py:64-80` (`_POSITIVITY`, `_NO_INTERFERENCE`, `_POINT_TREATMENT`) | identification: consistency, no interference, conditional exchangeability given `W`, positivity |
| shipped MSM projection contract | `docs/technical-reference/msm-projections.md:40-55`; `src/cleverly/msm.py:1-95`; `src/cleverly/targets/builtin.py:438-457` | the package's least-squares working-model projection with a **known** design, its identity-link clever covariate, and the refusal of a design computed from the sample. Used as the independent cross-check of the CATE projection (section 4) |
| shipped CV-TMLE | `docs/references.md:157` (Zheng & van der Laan 2011, Section 2, Theorems 1 and 2, as the package records) | pooled fluctuation over out-of-fold nuisances, vector parameter, joint covariance from the stacked curves |
| shipped learned-rule value | `docs/technical-reference/point-treatment-tmle.md:1234-1300`, `:1370-1458`; JCI = van der Laan & Luedtke (2015), Thm 6, Cor 3, as the package records | part (c): conditions C1 to C6; C3 for a rule learner (`:1408`) |
| `LINEAR-REMAINDER-AUDIT.md` | "The pattern" | the test each interval below is put through |

Not read, so not cited: Semenova and Chernozhukov (2021) and Chernozhukov, Demirer, Duflo and
Fernández-Val (GenericML) on BLP and calibration tests; Kennedy (2023) on the DR-learner; Hubbard,
Kherad-Pajouh and van der Laan (2016) on data-adaptive targets. Where this plan would lean on them
it derives the step from standard steps instead, or withholds the claim.

## 1. Scope

### 1.1 The design in one paragraph

One estimand class, `ConditionalContrast`, asks "how does the effect of `A` change with the
modifiers `V`?" on one of two scales: the difference (CATE) or the log ratio (log-CRR). It takes an
optional finite working model `model=` (a declared basis). Two methods answer it:

- `method="tmle"` (part (a)) estimates the **projection** of the conditional contrast onto the
  declared finite model. Its coefficients are a fixed-dimension, pathwise-differentiable parameter,
  so they carry Wald intervals, a joint covariance and a heterogeneity test. It needs `model=`.
- `method="ep"` (part (b)) estimates the **curve** by EPL's efficient plug-in learner, with no
  interval. With `model=None` the target is the conditional contrast itself (approximated within
  the final learner's class); with `model=` it is the same projection as the TMLE estimates, as a
  curve.

Part (c) makes the EP curve a rule learner of the shipped learned-rule value.

### 1.2 What ships, by part

**Part (a): the conditional-effect contract.**

1. `ConditionalContrast` (difference and log-ratio scales; binary treatment, or a declared pair of
   arms of a multi-arm treatment).
2. `Modifiers`, the modifier schema: columns, a declared domain for each continuous modifier, the
   declared levels of each categorical one, and the rule for rows outside the domain.
3. `cleverly.bases`, a declared-basis module: `Constant`, `Linear`, `Cosine`, `BSpline`,
   `Indicators`, `Additive`, `Tensor` (interactions), each fixed before the fit, nested by size so a
   sieve can be truncated. X90 reuses it (section 7).
4. The projection TMLE: a new target group in the shipped point TMLE engine (`TMLE`, cross-fitted
   with the pooled fluctuation), for the CATE projection and the log-CRR projection, with
   intervals, joint covariance, the heterogeneity test, and the projection curve
   `phi(v)' beta` with pointwise intervals and a simultaneous band over a declared grid.
5. `ConditionalEffectResult`, the curve result family: `predict()` on new rows, `to_frame()`,
   `summary()`, `save()` and `cleverly.load()`, the assessment battery. In part (a) the projection
   fit produces it through `TMLEResult.conditional_effect()`.
6. Assessment of a curve: out-of-fold calibration (a refit of the producing procedure on each
   training fold), the one-step DR risk against declared comparison curves (the constant ATE, the
   T-learner, the DR-learner), stability over splits and bases, modifier stability, and support
   (overlap). Plus the inferential assessment of a **fixed external score**:
   `effect.assess_score(column)` (risk of the score with an interval, and its calibration
   projection with an interval).
7. The registered study `conditional-projection` (section 5.1).

**Part (b): the EP learner.**

1. `EPMethod`: cross-fitted `mu` and `pi`; the pooled debiasing regression (EPL Algorithm 2, the
   offset logistic form on the scaled outcome for both scales); the final-stage learner seam; the
   sieve size, fixed or chosen by EPL Algorithm 4 with nuisances refitted inside each CV training
   fold; the curve as a `ConditionalEffectResult`, with no interval.
2. The support rows and status labels of section 2.6.
3. The registered studies `ep-cate`, `ep-crr` and `ep-assessment` (sections 5.2 to 5.4), with the
   `hte3` comparator registered as pending.

**Part (c): the EP curve as a rule learner.**

1. `LearnedRule(loss="ep", modifiers=..., sieve=..., learner=...)`, the EP curve fitted inside each
   outer training fold from the shipped inner cross-fit, with the rule `1{theta_v(V) > 0}`.
2. Condition C3 restated on the EP curve; the identification record, the rule-class text and the
   support rows.
3. The registered study `learned-rule-ep` (section 5.5).

### 1.3 Which outputs carry intervals

| output | interval | why |
| --- | --- | --- |
| projection coefficients, `ConditionalContrast(model=basis)` with `method="tmle"`, both scales | yes, Wald, and the joint covariance | fixed-dimension pathwise-differentiable parameter; product remainder (section 2.4) |
| heterogeneity test (all non-constant coefficients zero) | yes, joint Wald chi-square | a fixed-dimension stack of the coefficients |
| projection curve `phi(v)' beta` at declared points; simultaneous band over a declared finite grid | yes | linearity in `beta`; the shipped multiplier band over a fixed finite set |
| DR risk and calibration projection of a **fixed external score** (`assess_score`) | yes | EPL Thm 2 at a fixed `theta` for the risk; the projection onto `(1, s(V))` with `s` fixed is a part (a) projection |
| learned-rule value with `loss="ep"` (part (c)) | yes, the shipped CV-TMLE interval | the shipped JCI Thm 6 argument; the EP curve only sets the fold rule |
| EP curve predictions, `method="ep"` | **no** | EPL gives no limit law for `theta_0` (P1-sources section 4) |
| out-of-fold calibration, DR-risk comparison, stability readings of a fitted curve | **no**, point readings | data-adaptive targets of a fitted curve; no read source licenses them |
| EP risk process (EPL Thm 2) for the curve's own risk | **no** | a uniform statement over `F`; inference at a data-chosen `theta` is post-selection |

### 1.4 Refused, with text

Every refusal is a `Refusal` record raised before any learner, pinned by a pre-fit test with its
message (Definition of done). The texts:

- **R1. An interval for the EP curve.** `ConditionalEffectResult.predict(..., interval=True)` on an
  EP fit, and `EPMethod(inference=Inference(...))` with any setting other than the default:
  "The EP learner reports the conditional effect curve without confidence intervals. Its source
  (van der Laan, Carone and Luedtke, arXiv:2402.01972v2, Section 5) proves rates and the efficiency
  of the risk, not a limit law for the curve, and an interval for a nonparametric conditional
  effect at a point or over a range needs a limit theorem of a new kind." Alternative: "Declare a
  finite working model, ConditionalContrast(..., model=...), and fit method='tmle': its
  coefficients and its projection curve carry intervals."
- **R2. TMLE without a finite model.** `ConditionalContrast(model=None)` with `method="tmle"`:
  "TMLE estimates a finite-dimensional parameter, and with model=None this estimand is the
  conditional effect given the modifiers, a function that is not pathwise differentiable."
  Alternative: "Declare model=, a basis from cleverly.bases, for the projection with intervals, or
  fit method='ep' for the curve without intervals."
- **R3. A basis computed from the sample.** A basis whose domain, knots or levels are not declared
  (a `Modifiers` entry without a domain or levels), or a user basis without
  `basis_kind="known"`: "The working model must be a known function of the modifiers. A domain,
  knot or level set read off the sample makes the basis a functional of the observed law, and
  the influence curve would need a term for estimating it." Alternative: "Declare each continuous
  modifier's domain and each categorical modifier's levels in Modifiers." This mirrors
  `src/cleverly/msm.py:80-90`.
- **R4. A sieve chosen from the data under `method="tmle"`.** `model=` given a CV-chosen size:
  "The projection's interval holds for a basis fixed before the fit. A basis size chosen by
  cross-validation makes the target data-adaptive, and no reviewed result covers inference after
  that selection." Alternative: "Fix the size, or fit method='ep'."
- **R5. A log ratio on a shifted scale.** `scale="log_ratio"` with a continuous outcome whose
  `q_bounds` lower end is not 0: "A ratio of means changes when the outcome is shifted, so the log
  ratio is computed on the outcome's own scale, which needs q_bounds=(0, upper) for a continuous
  outcome. These q_bounds start at {a}." Alternative: "Declare q_bounds=(0, upper) for a
  nonnegative outcome, or use scale='difference'."
- **R6. A modifier outside the adjustment set.** "Each modifier must be an adjustment column: the
  conditional effect given V is identified from the outcome regression given W only when V is part
  of W, and adding a column to W can break no unmeasured confounding." Alternative: "Add the
  column to PointTreatment(adjustment=...) after checking that it is a baseline covariate."
- **R7. Compositions outside P1.** One record each, `IMPLEMENTATION_GAP`, roadmap `P1` until a
  later row owns it: missing outcomes (`missingness=`) and missing treatments; an intermediate;
  a continuous or vector treatment; `strata=` (the modifiers already condition); `repeats` above 1;
  the full-refit bootstrap. Text pattern: "ConditionalContrast does not yet compose with {axis}:
  {one sentence on what is missing}." For missing outcomes: "the debiasing regression would need
  the observation mechanism in its weight, the composite-indicator step that the shipped arm
  means use, and no study measures it."
- **R8. Scalar aggregates of the EP curve.** Any `average()`/`mean()` with an interval over the
  curve (roadmap P1 text, `docs/roadmap.md:1948`): "An average of the EP curve over a subgroup is a
  separate parameter, and its influence contribution is not implemented." Alternative: "For a
  subgroup's average effect, declare PointTreatment(..., strata=['V']) and fit ATE(); for a
  linear summary with intervals, fit the projection with method='tmle'."
- **R9. Sensitivity analyses and refutations on a curve result.** Each operation in the
  sensitivity and refute catalogs reads unavailable on the `conditional` family with an
  `IMPLEMENTATION_GAP` record: "{operation} reads an estimate with an influence curve, and this
  result is a curve without one." On the projection's `TMLEResult` (point family) the E-value,
  omitted-variable bound, tilt and simulated confounding refuse for the new axis with "{operation}
  is defined for a mean or a contrast of means, and a working-model coefficient of a conditional
  contrast has no derivation of it." Alternative for both: "Run it on ATE() or RiskRatio() on the
  same study."
- **R10. An EP rule learner beyond two arms or with an intermediate** (part (c)): the shipped
  X11 (d2) and X11 (j2) records, reused unchanged (`src/cleverly/interventions/learned.py`).
- **R11. The `ep` method for any other estimand** keeps a `DIFFERENT_ESTIMAND` record, updated:
  "EP estimates a ConditionalContrast." Alternative: "Request ConditionalContrast(modifiers=...)."
  (Today's text is at `src/cleverly/study.py:4364-4376`.)

### 1.5 Out of scope

HAL (owner decision; no HAL learner is added). Losses other than CATE and log-CRR (roadmap P1
text: other losses need their own derivations). Lasso screening of the basis (an `hte3` option EPL
does not cover). The R-learner targeting style. KNN final stage (EPL Thm 6) as a named option; a
user can pass a KNN regressor through the seam and it reads experimental. Policy learning beyond
part (c). Longitudinal designs.

### 1.6 PR sequence

One PR per part, in order, each merging when its Python studies pass (owner's Python-studies
gate):

| PR | content | merges when |
| --- | --- | --- |
| PR-a | part (a): estimands, modifiers, `cleverly.bases`, projection targets, curve result, assessment, `conditional-projection` study, docs | the `conditional-projection` study passes |
| PR-b | part (b): `EPMethod`, `ep-cate`, `ep-crr`, `ep-assessment` studies, the pending `hte3` fixture and comparator record, docs | its three studies pass |
| PR-c | part (c): `loss="ep"`, `learned-rule-ep` study, docs; P1 leaves the roadmap | its study passes |

The one departure from a literal reading of the roadmap's part table is that the projection
estimator, which uses the debiasing regression, lands in part (a). Reason: a result contract with
no producer cannot be tested end to end, persisted or assessed, and the projection is the
row's only output with intervals. Part (b) then reuses the same debiasing code for the curve.
Open question Q1 asks the owner to confirm.

## 2. Theory

### 2.1 Estimands

For a binary `A` (or the declared pair `t`, `r` of a multi-arm `A`), with `tau_V(v) = E[tau(W) |
V = v]`:

- **CATE curve** (`scale="difference"`, `model=None`): `theta_0(v) = tau_V(v)`, the minimizer of
  `R(theta) = E[theta(V)^2 - 2 theta(V) tau(W)]` over `L2(P_V)` (EPL Example 1). The EP estimator
  minimizes it over the final learner's class `F`. If `F` cannot represent `tau_V`, the curve
  estimates the risk projection of `tau_V` onto the closure of `F` (EPL Sec 2.2), and the result
  says so in its target sentence.
- **log-CRR curve** (`scale="log_ratio"`): `theta_0(v) = log E[mu(1,W) | V=v] - log E[mu(0,W) |
  V=v]`, the minimizer of `R(theta) = E[(mu1 + mu0) log(1 + e^theta) - mu1 theta]` (EPL Example
  2). Needs `mu(0, W) > 0` and `mu(1, W) > 0` on the support.
- **CATE projection** (`model=phi`, a known basis of fixed dimension `p`):
  `beta_0 = M^{-1} E[phi(V) tau(W)]`, `M = E[phi(V) phi(V)']`, invertible (rank check before the
  fit). It is the BLP of `tau_V` onto `span(phi)`. With `phi = (1)` it is the ATE.
- **log-CRR projection**: `beta_0` solves `U(beta) = E[phi(V){(mu1 + mu0) expit(phi(V)'beta) -
  mu1}] = 0`, the risk minimizer of the log-CRR risk over `{phi' beta}` (strictly convex by EPL
  Lemma 16). With `phi = (1)`, `expit(beta) = E mu1 / (E mu1 + E mu0)`, so `beta = log(E mu1 / E
  mu0)`, the marginal log risk ratio.

For the difference scale on a continuous outcome with `q_bounds = (a, b)` the package reports on
the outcome scale, `(b - a)` times the scaled contrast. The log ratio needs `a = 0` (R5).

### 2.2 Identification

From the shipped point-treatment theory, with `V` a subset of `W` (R6): consistency
(`Y = Y^a` when `A = a`), no interference, no unmeasured confounding (`Y^a` independent of `A`
given `W`) and positivity (`pi(a | W) > 0` for both compared arms). Then
`E[Y^1 - Y^0 | V] = E[tau(W) | V]` and `E[Y^a | V] = E[mu(a, W) | V]`, so every estimand of 2.1 is
the stated functional of the observed law. EPL states no identification list (P1-sources section
1); the conditions come from the shipped contract (`src/cleverly/targets/builtin.py:64-80`). A new
`Identification` record `_CONDITIONAL_CONTRAST_ID` carries them, plus: "the modifiers are
adjustment columns"; "the working model is a known function of the modifiers" (projection); "the
target of an EP curve with model=None is the conditional effect, approximated within the final
learner's class" (curve); C1 bounded outcome; C2 strong positivity with `g_bounds` regularizing
the fitted denominator only.

### 2.3 Influence curves of the inferential objects

Notation: `Dtilde = (2A - 1)/pi(A | W) (Y - mu(A, W)) + tau(W)` (for a multi-arm pair,
`(1{A=t} - 1{A=r})/pi(A|W)` in place of `(2A-1)/pi(A|W)`).

**CATE projection.** `beta = M^{-1} m`, `m = E[phi(V) tau(W)]`. `m` is a mean of `phi(V) tau(W)`
with the known weight `phi(V)`; its EIF is `phi(V) Dtilde - m` (the shipped ATE curve with a known
weight: chain rule). `M` is a mean of a known function of `V`, EIF `phi phi' - M`. The delta method
on `(M, m) -> M^{-1} m` gives

`IC_beta = M^{-1} [ phi(V) (tau(W) - phi(V)' beta) + phi(V) (2A - 1)/pi(A|W) (Y - mu(A, W)) ]`.

Standard steps only: the chain rule with a known weight, the delta method of a fixed-dimension
smooth map, a fixed-dimension stack. EPL Sec 4 Example 1 names the same estimator a TMLE of the
BLP. Verdict under Eligibility: natural extension, every step standard, no source records a step
as open.

**log-CRR projection.** `U(beta)` is linear in `mu`. For fixed `beta` its EIF (EPL Thm 1
specialized, or the chain rule directly) is

`IC_U = phi(V) [ (mu1 + mu0) expit(eta) - mu1 ] + phi(V)/pi(A|W) [ expit(eta) - A ] (Y - mu(A, W)) - U`,
`eta = phi(V)' beta`. The A = 1 row carries `expit(eta) - 1`, the A = 0 row `expit(eta)`. By the
implicit-function step (a stacked estimating equation), `IC_beta = - J^{-1} IC_U`, with
`J = dU/dbeta = E[phi phi' (mu1 + mu0) expit(eta)(1 - expit(eta))]`, invertible when `M` is and
`mu1 + mu0 > 0`. Standard steps only (stacked estimating equation, chain rule). Natural
extension.

**Projection curve and band.** `phi(v)' beta` at declared points and over a declared finite grid:
linearity, then the shipped multiplier band over a fixed finite set
(`docs/references.md:465` records its basis).

**Heterogeneity test.** `H0: beta_j = 0` for every non-constant term of `phi`, a Wald chi-square
from the joint covariance of the coefficients (fixed-dimension stack). The test is of "no linear
heterogeneity in the declared model", not of "no heterogeneity"; the docs say so.

**DR risk of a fixed external score `s`** (`assess_score`). For CATE, `R(s) = E[s(V)^2 - 2 s(V)
tau(W)]`, EIF `s^2 - 2 s Dtilde - R(s)` (EPL Thm 1, Sec 3.1). The risk difference
`R(s) - R(c)` against the constant `c = ATE` is a linear combination: the constant enters through
the ATE estimate, so its EIF adds `2(c - E s) (Dtilde - c)` by the chain rule. For the log ratio,
EPL Thm 1 with eq (3). The calibration of `s` is the part (a) projection with `phi = (1, s(V))`,
which is a known basis when `s` was fitted on other data.

### 2.4 Remainders and the linear-remainder verdict

**CATE projection.** With `mu*_n` the targeted fit and `pi_n` the fitted mechanism (both
cross-fitted, pooled fluctuation),

`R = M^{-1} P_0 [ phi(V) sum_a s_a (pi_0(a|W) - pi_n(a|W)) / pi_n(a|W) (mu_0(a,W) - mu*_n(a,W)) ]`

with `s_1 = 1`, `s_0 = -1`, plus the usual empirical-process term, which cross-fitting with the
pooled fluctuation controls (Zheng & van der Laan 2011 as the shipped CV-TMLE records it). It is a
product of the two nuisance errors.

**Linear-remainder check** (LINEAR-REMAINDER-AUDIT.md, "The pattern"): does the estimator fit a
reduced regression or mechanism on an estimated index and then condition on `(index_n, index_0)`?
No. The debiasing regression's features are `(2A - 1) phi(V) / pi_n` with `phi` fixed and known; it
is a fluctuation along a fixed submodel, the same kind as the shipped clever covariate, not a
regression of anything on `pi_n(W)` or `mu_n(A, W)` as a conditioning variable. Nothing in the
argument conditions on a fitted index. **Verdict: not the linear-remainder form; the remainder is
a plain product.** It is identically 0 with a known mechanism (`treatment_probabilities=`), the H2
case. Truncation of `pi_n` at `g_bounds` adds the shipped truncation bias when it binds.

**log-CRR projection.** `U` is linear in `mu`, so at fixed `beta` the remainder of `IC_U` is the
same product with weight `phi(V)[expit(eta) - a]`; the nonlinearity in `beta` adds the standard
`O(|beta_n - beta_0|^2)` Z-estimation term. No fitted index is conditioned on. **Verdict: not the
linear-remainder form.**

**DR risk of a fixed score.** The CATE and log-CRR losses are linear in `mu`; the remainder is the
product (EPL Lemmas 12, 14). **Verdict: not the linear-remainder form.**

**Learned-rule value with `loss="ep"`.** The interval is the shipped one, with remainder C4 (fold
average of the product along each fold's rule). The rule is a function of the training rows only;
no regression conditions on it. **Verdict: not the linear-remainder form**, as the audit already
records for the learned-rule rows ("Learned treatment rule" row).

**Studies still include an estimated-mechanism cell on a non-H1 law** (an observational law with a
flexible `pi` learner and a misspecified `mu` learner, section 5.1 cell `dr_outcome_wrong`), so
the evidence can see a linear term if the verdict is wrong.

### 2.5 The EP curve: what the theory claims and what it does not

- Debiasing (EPL Algorithm 2, App C.1): pooled offset **logistic** regression of `Y` (scaled to
  `[0,1]`) on the features below, weight `1/pi_n(A_i | W_i)`, offset `logit mu_n(A_i, W_i)`, each
  row with its out-of-fold nuisances. The logistic score equals the linear one,
  `sum (1/pi) x (Y - mu*) = 0`, so this solves the same equations (6) as Method 2 and keeps
  `mu*` inside `(0, 1)`. That is EPL Method 1 (equivalently Method 3 with the declared `q_bounds`
  in place of the sample range, which the invariant against sample-derived outcome supports
  requires: `docs/architecture-invariants.md`, "A cross-fitted fit of a continuous outcome works on a
  scale the caller declared"). Best option on merits: bounded `mu*` for both scales, the positivity
  log-CRR needs, the same score equations.
  - CATE features: `(2A - 1) phi_k(V)` (App C.1).
  - log-CRR features: `(phi_k(V), -A phi_k(V))` (`H_1 = 1`, `H_2 = -a` for eq (3)), 2k columns.
- Final stage (Algorithm 3): CATE, regress `mu*(1, W) - mu*(0, W)` on `V`; log-CRR, weighted
  logistic regression of `mu*1 / (mu*1 + mu*0)` on `V` with weight `mu*1 + mu*0`.
- Claims available: EPL Thm 2 (risk efficiency, DR), Thms 4 and 5 (rates, oracle efficiency), for
  ERM over a convex `F` with deterministic `k(n)`.
- Not covered: CV-chosen `k` (Algorithm 4; no theorem), greedy final learners (Sec 7.1), any
  interval for `theta_0`.

### 2.6 Status labels

The `experimental` label is a property of the configuration (roadmap "Classify the analysis and
its inference"). Each curve result carries `status` and `status_reason`, from new support rows.

| configuration | label | what the label claims |
| --- | --- | --- |
| projection, `method="tmle"`, fixed declared basis, binary treatment, known or estimated `pi`, no weights or clusters | supported once `conditional-projection` passes | intervals calibrated at the measured laws; conditions C1, C2 and the product rate |
| projection with `weights=` or `id=` | experimental | implemented (weighted law; cluster as the unit), no cell measures it |
| projection on a multi-arm pair | supported once its cell passes | as above |
| EP curve, fixed sieve size, default least-squares final stage on a declared basis | supported once `ep-cate` / `ep-crr` pass | the rate and oracle-efficiency statements of EPL Thms 4 and 5 under their stated smoothness conditions, and the measured oracle-efficiency ratio at the studied laws. No interval |
| EP curve, sieve size chosen by CV (the default) | experimental, reason "the sieve size is chosen by cross-validation, which EPL's theorems do not cover (Sec 5.1)" | the measured readings only |
| EP curve with a user final learner | experimental, reason "the theorems cover empirical risk minimization over a declared convex class, and the package cannot check that this learner is one (EPL Sec 7.1)" | the measured readings only |
| EP curve with weights or clusters | experimental | implemented, unmeasured |
| learned-rule value, `loss="ep"`, fold-evaluated, unweighted, pooled targeting, `repeats=1` | supported once `learned-rule-ep` passes | the shipped CV-TMLE interval under C1 to C6, C3 read on the EP curve |
| `OptimalRuleValue` with `loss="ep"` | supported with known `pi` once its cell passes; otherwise experimental | the shipped X11 (f) reading |

## 3. Code

All anchors at `b7e799cb`. "New" means a new file or symbol.

### 3.1 Modifier schema and bases (part (a))

- **New `src/cleverly/bases.py`**, public as `cleverly.bases`:
  - `Basis` protocol: `terms -> tuple[str, ...]`, `n_terms`, `evaluate(frame, modifiers) ->
    ndarray (n, p)`, `truncate(k) -> Basis` (nested sieve: the first `k` functions of each
    component), `max_size`, `basis_kind` ("known" for every shipped class; a user callable
    declares it, as `MSM` does at `src/cleverly/msm.py:588-605`).
  - `Constant()`, `Linear(columns)`, `Cosine(columns, size)` with
    `sqrt(2) cos(j pi (v - lo)/(hi - lo))`, `j = 1..size`, on the **declared** domain,
    `BSpline(columns, n_interior_knots, degree=3)` with equally spaced knots on the declared domain
    (never sample quantiles), `Indicators(column)` over declared levels (reference level dropped
    under an intercept), `Additive(*bases)` (shared intercept), `Tensor(a, b)` and
    `interactions(basis, order)`.
  - The default sieve (`Sieve.default(modifiers)`): additive cosine over continuous modifiers plus
    indicators of categorical ones, interaction order 1, sizes 1 to 6 (EPL Sec 7.1).
  - Leaf module: imports `numpy` and `cleverly.exceptions` only, so X90 can import it without the
    estimator stack.
- **New `Modifiers`** in `src/cleverly/study.py` beside the estimands (`:1728` onward):
  `columns`, `domains: Mapping[str, tuple[float, float]]`, `levels: Mapping[str, tuple]`,
  `outside: Literal["refuse", "clip"] = "refuse"`. Validation at construction: each column has
  exactly one of a domain or levels (R3). `"clip"` maps a value to the nearest domain end, a known
  fixed transform, so the class `F` is functions of the clipped modifier; the record says so.
- `PointTreatment.prepare` (`src/cleverly/study.py:659`) is unchanged. `CausalStudy.identify`
  checks `Modifiers.columns` against `design.adjustment` (R6) and every row against the domains and
  levels before any learner.

### 3.2 Estimand (part (a))

- **New `ConditionalContrast`** frozen dataclass in `src/cleverly/study.py` after
  `LearnedRuleValue`/`OptimalRuleValue` (`:2041-2160`): `modifiers: Modifiers`, `scale:
  Literal["difference", "log_ratio"] = "difference"`, `model: Basis | None = None`, `treatment:
  Any = None`, `reference: Any = None`, `name = "cate"` or `"log_crr"` (`init=False`),
  `definition`. Docstring with `Examples` and `See Also` (it joins
  `tests/unit/test_documentation_api.py:39` `EXAMPLE_TARGETS`).
- Add it to the `PointEstimand` union (`src/cleverly/study.py:2378-2398`) and to
  `_STRING_ESTIMANDS` handling (`:2403`).
- `ExplicitAdjustmentProvider._identify_point` (`src/cleverly/study.py:3726`) gains the branch
  that builds the functional with `axis="conditional"`, the `_CONDITIONAL_CONTRAST_ID` record
  (new, `src/cleverly/targets/builtin.py` beside `_MSM_ID` at `:438`), and the refusals R5 to R7.
- `IdentifiedEffect.available_methods` (`src/cleverly/study.py:4250-4381`): for
  `axis="conditional"`, `tmle` is available iff `model` is declared (else R2); `ep` is available;
  `collaborative_tmle`, `drtmle`, `adaptive_iptw`, `sdr`, `ipsi`, `gcomp`, `ipw`,
  `parametric_gformula` refuse with `IMPLEMENTATION_GAP` and roadmap `P1`. The `ep` record for
  other estimands is R11 (`:4364-4376`; update the test at
  `tests/unit/test_capability_row_predicates.py:2241`).
- `IdentifiedEffect._method` constructors (`src/cleverly/study.py:4752-4762`) add `"ep":
  EPMethod` in part (b). `IdentifiedEffect.estimate` (`:4636-4701`) routes `axis="conditional"`:
  `TMLEMethod` to `_estimate_point` (`:4779`) with `kwargs["conditional"] = functional.conditional`;
  `EPMethod` to a new `_estimate_conditional`. Return annotation adds
  `ConditionalEffectResult`.

### 3.3 Projection targets in the TMLE engine (part (a))

- `ParameterAxis` (`src/cleverly/_typing.py:143`) gains `"conditional"`.
- Two new targets registered in `src/cleverly/targets/builtin.py`: `cate_projection` (group
  `"conditional"`, scale `"level"`, axis `"conditional"`) and `log_crr_projection` (group
  `"conditional_ratio"`, `requires_family` unset but the R5 scale check, axis `"conditional"`).
  Reported names `cate_projection[<term>]` and `log_crr_projection[<term>]` through
  `parameter_name` (`src/cleverly/targets/base.py:84`). They join the oracle and evidence gates of
  `tests/unit/test_registry.py` (`:83`, `:106`).
- **New submodel builders** in `src/cleverly/fluctuation/submodel.py`, registered in
  `SUBMODEL_BUILDERS` (`:1213`): `conditional_submodel` with clever covariate
  `H = (2A - 1) phi(V) / g(A | W)` (one column per term; for a multi-arm pair
  `(1{A=t} - 1{A=r}) phi / g`), and `conditional_ratio_submodel` with
  `H = phi(V) (expit(eta) - A) / g(A | W)`, which reads `beta`. The ratio group solves the
  fluctuation and the projection alternately through `solve_with_projection`
  (`src/cleverly/estimators/targeting.py:735`), as the logit-link MSM does
  (`docs/technical-reference/msm-projections.md:57-66`). Both follow the shipped
  `target_weights` convention (`src/cleverly/estimators/base.py:207`) so the weighted and the
  covariate forms are the shipped choice, not a new one.
- **New influence builders** in `src/cleverly/inference/influence.py` beside `msm_coefficients`
  (`:2483`): `conditional_projection_coefficients` (the 2.3 curves, with `M_n` and `J_n` from the
  pooled rows) and the heterogeneity Wald statistic.
- `TMLE.__init__` and `fit` (`src/cleverly/estimators/tmle.py`) take `conditional=` the way they
  take `msm=` (`src/cleverly/study.py:4798-4799`), evaluate the basis once on the prepared data
  (a `ConditionalSet`, modelled on `MSMSet` at `src/cleverly/msm.py:839-1180`, with the rank check
  of `check_projection_rank` at `:169`), and refuse every other axis beside it.
- `TMLEResult` (`src/cleverly/estimators/base.py:466`) gains `heterogeneity_test()` (refuses on
  other axes) and `conditional_effect(grid=None)`, which returns a `ConditionalEffectResult`
  whose model is the projection, with pointwise intervals and the band over `grid`.
  `coefficients()` (`:1334`) learns the new axis.
- Inference status: the projection fit uses the shipped hook (`TMLE._inference_status`), so
  clusters and weights get the shipped statuses. No new status record.
- Support rows: new `point_row` entries in `src/cleverly/_support_rows.py` (pattern at
  `:785-830`), family ids `P20` (CATE projection) and `P21` (log-CRR projection), with the
  qualifiers `conditional_known_mechanism` where it applies; cases in
  `tests/studies/support_cases.py`.

### 3.4 Curve result (part (a))

- **New `src/cleverly/conditional.py`** holding `ConditionalEffectResult`, a frozen dataclass,
  modelled on `StructuralNestedMeanResult` (`src/cleverly/longitudinal/structural.py:2039-2120`) for
  its cache and family declarations:
  - fields: `estimand`, `identified_effect`, `method`, `modifiers`, `model` (the fitted curve
    object: `ProjectionCurve` or `EPCurve`, each with `predict(matrix)`), `scale`, `scaler`
    (`OutcomeScaler`, `src/cleverly/utils/bounds.py:202`), `in_sample` (predictions at the fit
    rows), `sieve_record` (sizes tried, CV risks, chosen size, debiasing coefficients, score
    residuals), `nuisance_summary`, `folds`, `provenance`, `status`, `status_reason`,
    `target_sentence` (nonparametric or projection), `fit_warnings`; `assessment_cache` with
    `init=False`; `assessment_family: ClassVar[str] = "conditional"`; `fitted_method: ClassVar`
    set per producer (`"tmle"` or `"ep"`).
  - `predict(data, *, interval=False)`: accepts a frame; checks the modifier columns, the domains
    and levels (or clips under `outside="clip"`); returns predictions on the outcome scale (the
    CATE times `b - a`; the log-CRR as is). `interval=True` works on a projection curve and refuses
    on an EP curve (R1).
  - `to_frame()`, `summary(detail=...)`, `_repr_html_`, `save(path)`.
  - CATE predictions are bounded: the EP curve is clipped to `[-(b - a), b - a]`, the range of a
    contrast of means of an outcome in `[a, b]`. Clipping moves a prediction toward any value in
    that range, so it never increases the pointwise error to a contrast that lies in it. The
    result records the share of clipped rows and the summary prints it when it is not 0. The
    log-CRR has no clip.
  - It is not a `CausalResult` (`src/cleverly/study.py:181`): it has no scalar estimates. The
    protocol's docstring says so.
- Persistence: `src/cleverly/estimators/serialize.py:52-57` `_check_result` accepts it;
  `result.save()` and `cleverly.load()` record and warn on the version as for every result. No
  old-format test (CLAUDE.md).
- Summary: **new `src/cleverly/_summary/_conditional.py`**, using `_render` and
  `_summary/vocabulary.py` (`:198` already names `ep`). It prints the question, the modifiers and
  their domains, the target sentence, the status label in plain words, the sieve and the chosen
  size, the spread of the in-sample predictions (quantiles), and, for an EP curve, "This curve has
  no confidence interval" with the alternative.

### 3.5 Assessment (part (a); EP routes in part (b))

- `src/cleverly/assessment.py`: add `"conditional"` to `_FAMILY_METHODS` (`:317-321`) with
  `("tmle", "ep")`, and declare a row for every operation of `ASSESSMENT_CAPABILITIES` (`:367`)
  for the family (the contract test requires every operation to cover every family). Available
  rows:
  - `support`: overlap of the fitted `pi` (shares at the truncation bounds, weight quantiles),
    reusing the point support report's arithmetic.
  - `calibration` (execution `"refit"`, cost `"expensive"`, `accepts_random_state=True`): refit
    the producing procedure, including its own sieve-size selection, on each outer training fold;
    predict the held-out fold; compute `Dtilde` on the held-out rows from the outer cross-fitted
    nuisances, which never saw them; report (i) the calibration slope and intercept, the
    least-squares fit of `Dtilde` on `(1, prediction)` (the CATE projection onto that basis,
    point only), and (ii) a table of mean prediction against mean `Dtilde` within declared
    prediction bins (default quintile bins of the out-of-fold predictions, labelled descriptive).
    For the log ratio, the analogue with the one-step log-CRR loss. No interval: the slope is a
    data-adaptive target of a fitted curve (section 1.3).
  - `risk_comparison`: the out-of-fold one-step DR risk of the curve against the constant
    (the ATE), the T-learner (`beta = 0`) and, for CATE, the DR-learner (the regression of
    `Dtilde` on the same basis, reusing `pseudo_outcome` at
    `src/cleverly/interventions/_rule_learners.py:97-132`). Point readings, labelled descriptive.
    EPL builds no CRR DR-learner (Sec 3.2), so the log-CRR comparison omits it and says why.
  - `stability`: refits over a declared number of split seeds (default 5) and the alternative
    basis family (cosine against B-spline at matched sizes); reports the across-refit SD of
    predictions at the fit rows relative to the spread of the curve, and the chosen sizes.
  - `modifier_stability`: refit without each modifier; reports the change in out-of-fold DR risk.
  - `score_equations`: for the projection, the shipped report; for the EP curve, the debiasing
    score residuals per basis column.
  - Every sensitivity and refute operation: unavailable with R9.
- **New `IdentifiedEffect.assess_score(column, *, scale=...)`** for a fixed external score (a
  column of the study's frame, declared as computed elsewhere): fits the part (a) projection with
  basis `(1, s)` and the one-step risk difference against the constant, with intervals (2.3).
  The docstring states that the score must not have been fitted on these rows.

### 3.6 EP learner (part (b))

- **New `EPMethod`** in `src/cleverly/methods.py` beside `TMLEMethod` (`:1055`): fields `models:
  ModelSpec` (`:422`), `cross_fitting: CrossFitting` (`:526`; default `n_folds=10`, the shipped
  default), `sieve: Sieve` (default `Sieve.default(...)` resolved at fit from the estimand's
  modifiers, `size="cv"`), `final_learner: Any = None`, `inference: Inference` (`:754`) accepting
  only the default (R1), `runtime: Runtime` (`:814`); `name = "ep"`; `with_overrides` and
  `estimator_kwargs` per the `EstimationMethod` protocol (`:846-916`). `SHORTCUTS` (`:918`) gets no
  new entries.
- **New `src/cleverly/estimators/ep.py`**:
  - `fit_ep(data, conditional, method) -> ConditionalEffectResult`.
  - Nuisances: `fit_nuisances` (`src/cleverly/estimators/_nuisance.py:2075`) with the method's
    learners on the outer folds (`random_partition`, `src/cleverly/learners/crossfit.py:1273`);
    `pi` truncated at the resolved `g_bounds` (`resolve_g_bounds`,
    `src/cleverly/utils/bounds.py:123`), as the shipped rule learners do
    (`src/cleverly/estimators/tmle.py:4276-4284`).
  - `debias(nuisance, y, a, features, scale) -> Debiasing`: the pooled weighted offset logistic
    fit with `logistic_newton` (`src/cleverly/learners/parametric.py:102`, which takes fractional
    `y` and weights; it needs an `offset=` argument added, default `None`, keeping the shipped path
    unchanged per "Option defaults keep the shipped code path"). Shared with the projection
    submodel's covariate builder so the two cannot diverge.
  - Final stage: `final_learner=None` is least squares on the sieve basis at the chosen size for
    CATE (`GLM(family="gaussian")`, `src/cleverly/learners/glm.py:75`) and weighted fractional
    logistic for the log ratio (`logistic_newton`); a user learner is cloned and fitted with
    `fit_learner` (`src/cleverly/learners/_fitting.py`), with `sample_weight` required for the log
    ratio (the same check as `_unweighted_member`, `src/cleverly/interventions/learned.py:482`).
  - **Sieve size by CV (EPL Algorithm 4), without leakage.** The CV folds are the outer nuisance
    folds. For CV fold `j`: refit `mu` and `pi` by an inner cross-fit of the training rows
    `T_j` (the shipped `INNER_FOLDS = 5`, `src/cleverly/interventions/_rule_learners.py:68`, with
    `inner_seed`, `:75`), debias and fit the final stage on `T_j` at each size, and evaluate the
    one-step risk on fold `j` with the outer out-of-fold nuisances at fold `j`, which were trained
    on exactly `T_j`. So no nuisance or curve that is evaluated on fold `j` saw fold `j`. Then
    refit at the chosen size on all rows with the outer nuisances (Algorithm 3). This is the
    paper's own remedy for its leakage (text after Algorithm 4); the cost is five inner nuisance
    fits per fold, the same as a pseudo-outcome rule learner.
  - Fixed size: `Sieve(size=k)` skips the CV and the inner fits.
  - The result records the sieve, the CV risk table, the chosen size, `beta_n`, the score
    residuals, the inner seeds and the clipped share.
- `IdentifiedEffect._estimate_conditional` (new) calls `fit_ep`, stamps `identified_effect`,
  `method`, provenance with the protocol fingerprint, as `_estimate_point` does
  (`src/cleverly/study.py:4806-4825`).
- Support rows for the curve: **new `CONDITIONAL_ROWS`** in `src/cleverly/_support_rows.py`, keyed
  by `(scale, sieve_mode in {"fixed","cv"}, final in {"default","declared"}, mechanism in
  {"known","estimated"}, weights, clusters)`, with the labels of 2.6, read by `fit_ep`; their cases
  join `tests/studies/support_cases.py`.
- `docs/architecture-invariants.md:167` already names `ep` as unavailable-with-reason; update
  that paragraph when `ep` becomes available (the "no method selected from the data" rule is
  unchanged: `ep` is named, never chosen).

### 3.7 Part (c): the rule-learner seam

- `LOSSES` (`src/cleverly/interventions/learned.py:108`) gains `"ep"`; `RULE_CLASS` (`:125-145`)
  gains its text ("the rule 1{theta_v(V) > 0} of the EP curve theta_v of the blip, fitted on the
  training rows of each outer fold from the inner 5-fold cross-fit, with its sieve size chosen by
  cross-validation over the inner folds with nuisances refitted inside each, ..."); `LearnedRule`
  (`:331-421`) gains `modifiers: Modifiers | None` and `sieve: Sieve | None` (keyword-only;
  required and allowed only for `loss="ep"`; `learner` is the optional final learner);
  `_learner_refusal` (`:419-479`) gains the `ep` branch (no learner is fine; a classifier is
  refused; a `SuperLearner` that clips is refused, as for the blip).
- `fit_fold_rule` (`src/cleverly/interventions/_rule_learners.py:273-369`) gains the `ep` branch:
  on `T_v`, with the inner nuisances from `fit_inner` (`:330`), call the part (b) `fit_ep` core on
  the CATE scale with the inner folds as its outer folds (so its CV-size step refits nuisances on
  inner training rows, a second nesting level), and return `FoldRule("ep", curve, False, seed,
  pseudo_outcome=Dtilde)`. `FoldRule.score` (`:160-180`) reads `curve.predict` for `ep`;
  `threshold` is 0.
- The covariates the rule reads are `V` (the declared modifiers), not all of `W`: `FoldRule.score`
  receives the modifier matrix. `rule_learner_treat` (`:372-444`) passes the modifier columns for
  `ep`.
- C3 text: `_LEARNED_RULE_ID` (`src/cleverly/targets/builtin.py:167-178`) adds the sentence
  "For loss='ep' the limit score is the EP limit theta_1, the projection of the blip onto the
  closure of the final learner's class; C3 asks that theta_1(V) = 0 only on a set of probability
  zero. Because the EP risk is doubly robust, theta_1 is that projection when either the inner
  outcome fit or the inner treatment fit is consistent." The docs paragraph at
  `docs/technical-reference/point-treatment-tmle.md:1408` gets the same reading.
- Qualifier `rule_learner_ep` keys the support row (pattern at `src/cleverly/_support_rows.py:785-830`,
  new rows `T40` and `T40.optimal`).
- `src/cleverly/_summary/vocabulary.py:457` gains `"rule_learner_ep": "a rule learner"`.

## 4. Tests (fast tier)

New files, each with the witnesses named below. "Nonzero witness" means a law where the
component's contribution is nonzero and computed exactly; "mutation" means a deliberate code
mutation (function patched in the test) that must make the witness fail.

### 4.1 Exact laws

- **L-disc** (finite support): `W = (V, W2)` with `V` in `{0, 1, 2}` and `W2` in `{0, 1}`, known
  cell probabilities, `pi(1 | W)` in `[0.3, 0.7]` and not constant, `mu(a, W)` a declared table
  with a nonconstant blip. Exact CATE per `V` cell, exact BLP onto `Linear(V)` and onto
  `Indicators(V)` (equal to the per-cell CATE), exact log-CRR projection by Newton on the
  population equation (tolerance 1e-12), exact risks. Fits are run with `OracleOutcome`-style
  supplied nuisances on a frequency-weighted copy of the population (the pattern of
  `tests/unit/test_learned_rule_learners.py`), so estimator arithmetic equals the population
  value to `rtol=1e-10`.
- **L-wrong** (the witness law): the same cells with the supplied `mu` deliberately wrong by a
  declared function `delta(a, W)` that is not in the span of the CATE features, and `pi` exact.
  Then `beta_n` of the debiasing regression equals the exact population projection of the error,
  nonzero by construction, and the debiased projection equals the truth exactly (DR, `pi` right).
  The T-learner projection (`beta = 0`) is off by an exactly computed nonzero amount.
- **L-wrong-pi**: `mu` exact, `pi` wrong: the debiasing coefficient is 0 in the population and the
  projection is exact (the other DR branch).

### 4.2 Witnesses and mutation controls

| component that can vanish at the truth | witness | mutation that must fail it |
| --- | --- | --- |
| targeting sign | L-wrong: debiased CATE projection equals truth to 1e-10 | flip `beta_n` to `-beta_n`: error doubles the T-learner's |
| basis contribution | L-wrong with `delta` chosen to load on one declared basis column: that column's score is nonzero before debiasing and below 1e-10 after | drop the column from the features: its score stays nonzero; projection off by the computed amount |
| contrast construction | L-disc with an asymmetric blip: `mu*(1) - mu*(0)` matches the exact CATE | swap to `mu*(0) - mu*(1)`, or read the reference arm as treatment on a multi-arm pair: sign error |
| offset | L-wrong: with offset `logit mu_n` the projection is exact | drop the offset (fit from 0): projection equals the IPW projection, off by a computed nonzero amount |
| the `(2A - 1)` factor | L-wrong: CATE score `sum (2A-1) phi / pi (Y - mu*)` solved | replace by `1`: the CATE score is not solved; projection off |
| the `1/pi` weight | L-wrong with nonconstant `pi`: score solved; projection exact | unit weights: score along `(2A-1) phi/pi` nonzero; projection off by the computed amount |
| log-CRR two-block features | L-wrong, log-CRR: both blocks' scores solved; projection exact | drop the `-A phi` block: the arm-1 score is not solved |
| log-CRR `expit(eta) - A` covariate | log-CRR projection's EIF score solved after the alternation | use `-A` alone: the EIF score is not solved |
| CRR final-stage weights `mu*1 + mu*0` | L-disc saturated: final logistic recovers the exact per-cell log-CRR | unit weights: per-cell values off |
| the IC term `phi(tau - phi'beta)` | Gâteaux derivative check of the IC at L-disc (pattern of `tests/unit/test_influence_gateaux_msm.py`) | drop the term: derivative mismatch |
| clipping of CATE predictions | a final learner that extrapolates beyond `[-(b-a), b-a]`: predictions clipped, share recorded | remove the clip: a prediction leaves the range |
| fold locality of the CV size step | flip the outcomes of CV fold `j`: fold `j`'s EP fits at every size are unchanged | read the outer nuisances at `T_j` rows instead of the inner refit: fold `j`'s fit moves |
| fold locality of the part (c) rule | flip validation outcomes of outer fold `v`: fold `v`'s rule unchanged | the shipped W-g style mutation reading outer predictions moves it |
| R5 lower bound | log ratio with `q_bounds=(1, 5)` refuses; with `(0, 5)` the ratio equals the unscaled ratio | — |

### 4.3 Score equations, bounds and cross-checks

- After debiasing (EP) and after targeting (projection), every declared score is at most
  `1e-8 * (1 + |scale|)` on random laws (seeded property test), and at least 1e-3 before on L-wrong.
- `mu*` stays in `(0, 1)`; log-CRR `mu*` positive; CATE predictions within the range.
- **Independent cross-check of the CATE projection**: the shipped identity-link MSM
  (`MSMProjection` with design `(phi(V), a phi(V))`, `design_kind="known"`) estimates the same
  `beta` as its `a phi` block. At oracle nuisances on L-disc the two agree to 1e-10; on a random
  law with learned nuisances they agree to within 0.1 SE (a different TMLE of one parameter).
- `phi = Constant()`: the CATE projection's point and SE match the shipped `ATE()` fit at oracle
  nuisances to 1e-10, and the log-CRR projection matches `log` of the shipped `RiskRatio()`.
- `assess_score` with `s = tau` (the true CATE) at L-disc: calibration slope 1 and intercept 0
  exactly; risk difference equals `-Var(tau_V)` exactly.

### 4.4 Contract tests

- Persistence: `save` then `cleverly.load` gives equal `predict` output on new rows, for a
  projection curve and an EP curve (fast learners).
- `predict` refuses missing modifier columns, an unknown level, an out-of-domain row under
  `"refuse"`, and clips under `"clip"`.
- Every refusal R1 to R11 has a pre-fit test pinning its record and message, and a test that no
  learner ran (spy learner).
- Assessment contract: every operation declares a `conditional` row
  (`tests/unit/test_assessment*` contract tests).
- Registry: the two projection targets pass `tests/unit/test_registry.py` both directions, with an
  oracle in its oracle table and an evidence row in `docs/technical-reference/evidence.md`.
- Docstring examples run in the fast tier with explicit `GLM` learners (no default library).
- The `EXAMPLE_TARGETS` list grows by `ConditionalContrast`, `Modifiers`, `EPMethod`,
  `ConditionalEffectResult.predict`.

## 5. Studies

Common rules. Each study is registered (`tests/studies/evidence/registry.py:121` `StudyRecord`),
declared in a commit before its run, with a design test that computes every pass probability and
control power from the law before declaration (AGENT-BRIEF "Power-cell sizing", "Calibration cells
need R sized for pass probability"). Smoke run first, on disjoint seeds. Learners are fast and
declared; no default library. Truths by quadrature or `10^7`-row Monte Carlo with a stated MC
error. Red-cell reading (declared before each run, per AGENT-BRIEF "Reading a red calibration
row"): a red calibration row is finite-sample only when its 99% SE-ratio interval contains 1, its
coverage is consistent with 0.95 and the diagnosis finds no defect; it then goes to `reporting`
with an owner. Every other red is a defect suspect: diagnose, fix, re-run under a fresh
declaration. Never move a margin, add replications, weaken a law, or drop a cell to pass.

CPU-hour figures are estimates from per-fit costs of the declared learners (spline logistic
or GLM at about 5 to 20 ms per fit at n = 2,000; `HistGradientBoosting` at about 0.1 s); the smoke
run measures them and the declaration records the measured budget. Runner: the 4-vCPU cloud VM.

Pass probabilities: under perfect calibration the SE-ratio rule passes with probability about 0.80
at R = 1,600 and 0.95 at R = 2,400 (AGENT-BRIEF). Every calibration cell below uses **R = 2,400**
(pass probability 0.95 per cell, at least 0.90 as required). The coverage floor check at true
coverage 0.95 and R = 2,400 passes with probability above 0.98 (MC SE 0.0044); the design test
computes both exactly from the declared rule.

### 5.1 `conditional-projection` (part (a); gated)

Laws (all `W` independent, bounded; binary `Y` unless stated):

- `trial`: `W1, W2, W3 ~ U(-1, 1)`; `A ~ Bern(0.5)` known (`treatment_probabilities=`);
  `logit mu(a, W) = -0.3 + 0.6 W1 - 0.4 W2 + a (0.3 + 0.5 W1 + 0.4 sin(pi W3))`. `V = (W1, W3)`,
  `model = Linear(V)`: the CATE is not linear in `W3`, so the BLP is a genuine projection. H2 for
  `pi`.
- `observational`: same `mu`; `logit pi = 0.4 W1 - 0.5 W2 + 0.3 W3`; `pi` in about `[0.3, 0.7]`.
  Learners: `mu` per-arm additive B-spline logistic (consistent), `pi` logistic GLM (correct).
- `dr_outcome_wrong`: as `observational`, `mu` learner main-terms logistic (misspecified, non-H1),
  `pi` by a shallow regularized booster (estimated index, data-adaptive): the cell where a linear
  remainder would show. Declared as a calibration cell; a conservative reading (SE ratio above
  1.07 with coverage above 0.95) is declared in advance as the projection case, reported, not a
  defect.
- `crr`: as `observational` with `scale="log_ratio"`.
- `multi_arm`: three arms, pair `(2, 0)`, multinomial `pi` correct.
- `null_heterogeneity`: CATE constant 0.2 on the risk-difference scale (built by a declared
  `mu`), for the test's size.
- `power_heterogeneity`: CATE slope 0.10 in `W1`.

Cells and budgets:

| cell | law | n | R | claim | per-fit cost (est.) |
| --- | --- | --- | --- | --- | --- |
| `trial_2k` | trial | 2,000 | 2,400 | calibration, CATE projection | 0.1 s |
| `obs_1k`, `obs_4k` | observational | 1,000; 4,000 | 2,400 each | calibration | 0.15 s; 0.5 s |
| `dr_wrong_4k` | dr_outcome_wrong | 4,000 | 2,400 | calibration or declared conservative | 0.8 s |
| `crr_1k`, `crr_4k` | crr | 1,000; 4,000 | 2,400 each | calibration, log-CRR projection | 0.2 s; 0.6 s |
| `multi_4k` | multi_arm | 4,000 | 2,400 | calibration | 0.7 s |
| `null_2k` | null_heterogeneity | 2,000 | 2,400 | type-I of the heterogeneity test at most 0.05 (one-sided 99% bound below 0.065) | 0.15 s |
| `power_4k` | power_heterogeneity | 4,000 | 1,000 | power at least 0.90 | 0.5 s |
| control `t_learner` | dr_outcome_wrong, `beta = 0` | 4,000 | 500 | must fail coverage | shares fits |
| control `no_weight` | dr_outcome_wrong, unit debiasing weights | 4,000 | 500 | must fail coverage | shares nuisances |
| control `naive_se` | observational, IC without `phi(tau - phi'beta)` | 4,000 | 500 | must fail the SE-ratio band | shares fits |

Power. The design test computes, from the exact law: the slope IC variance and the heterogeneity
test's power at `power_4k` (rough check: with `V1 ~ U(-1,1)`, `pi = 0.5`, the slope SE at
n = 4,000 is about 0.027, so a slope of 0.10 gives z about 3.7 and power about 0.96; the design
test replaces this with the law's exact value and the declaration commit refuses below 0.90); the
exact bias of each control in SE units (the law is tuned so each control's bias is at least 3 SE,
giving coverage below 0.20 and a detection probability above 0.99 at R = 500).

Budget: calibration cells 8 x 2,400 = 19,200 fits; null 2,400; power 1,000; controls 1,500 (most
share fits). About 3 CPU-hours, 1 hour wall on 4 vCPU. Cloud.

Comparator: none run; the independent MSM cross-check is a unit test (4.3), and `hte3` has no
projection estimator. The record states the absence (Theory and comparators).

### 5.2 `ep-cate` (part (b); gated)

Laws (EPL App B.2, with one declared change: the Gaussian noise of variance 4 is truncated at
`+-8` and `q_bounds` is declared to cover the outcome range, so the outcome is bounded as C1
requires; symmetric truncation keeps the CATE):

- `d3_simple`, `d3_complex` x `moderate`, `limited` overlap (EPL App B.2 d = 3);
- `d20_simple`, `d20_complex` (EPL App B.2 d = 20, 5 active, moderate overlap);
  modifiers `V = W` with domains `[-1, 1]` (d = 3) or `[-2, 2]` (d = 20).

Learners: `mu` per-arm `HistGradientBoostingRegressor(max_depth=3, max_iter=200,
learning_rate=0.1, early_stopping=False)` (data-adaptive, with real error at these `n`); `pi`
logistic GLM (correct for these laws). Folds: 5 outer, 5 inner.

Estimators per replicate, sharing nuisances: EP fixed size (deterministic `k(n)`: 2, 3, 4, 5 at
n = 500, 1,000, 2,000, 4,000, declared), EP CV size (default), T-learner (`beta = 0`, the
control), DR-learner (regression of `Dtilde` on the same basis), oracle learner (the same final
stage fitted to `Dtilde` built from the **true** `mu` and `pi`: EPL Thm 5's `theta_n0`). Final
stage: the default least squares on the sieve (ERM); one greedy set of descriptive cells with an
HGB final learner.

Metric: integrated squared error `ISE = int (theta_hat - theta_0)^2 dP_V` by Monte Carlo on 20,000
fresh `V` draws (MC error recorded).

Claims and controls:

- **Oracle efficiency** (Thm 5, ERM, fixed size): the paired ratio `ISE(EP) / ISE(oracle)`;
  pass when the 99% upper bound of the mean log ratio at n = 4,000 is below `log(1.5)` and the
  ratio does not increase from n = 1,000 to n = 4,000 (paired interval of the change contains or
  lies below 0). Margin 1.5 is declared from Thm 5's `O_p(1)` statement and a disjoint-seed pilot
  of 50 replicates; the pilot seeds are excluded from the run.
- **Convergence**: `rate` family (`tests/studies/evidence/properties.py:1343`) on mean ISE across
  the four `n`; excludes a rate slower than `n^{-1/2}`.
- **Control that must fail**: the T-learner's `ISE / ISE(oracle)` 99% lower bound above 2.0 at
  n = 4,000 on `d3_complex` (shows debiasing matters with this `mu` learner); the design test
  computes its power from the pilot's ratio and SD and the declaration requires at least 0.90.
- **CV size** cells: same instrument, experimental label regardless of verdict.
- **DR-learner**: reported paired ratio `ISE(EP) / ISE(DR)`, descriptive (EPL reports EP about
  equal to DR with an ERM final stage; no claim).
- **Greedy final learner**: descriptive, reporting.

Cells and budget:

| block | cells | n | R | per-replicate cost (est.) | CPU-h |
| --- | --- | --- | --- | --- | --- |
| d = 3 | 2 CATEs x 2 overlaps | 500, 1,000, 2,000, 4,000 | 500 | 6 s (CV size with inner refits dominates) | 13 |
| d = 20 | 2 CATEs | 1,000, 2,000, 4,000 | 300 | 10 s | 5 |
| greedy final | `d3_complex`, moderate | 1,000; 4,000 | 200 | 15 s | 2 |
| pilot (excluded) | all blocks | 2,000 | 50 | | 1 |

About 21 CPU-hours, about 6 hours wall on 4 vCPU. Cloud, one run.

Comparator: `hte3` at `eac64673f6fdf75f130275646657f08d1cb198e9`, `Lrnr_cate_EP` with
`targeting_style="dr"`, no lasso screening, `basisN` and additive interaction order declared to
match, on the owner's local machine later; registered `pending_reference="hte3"` with
`pending_reason` naming this row (method-benchmarking "Comparator runs pending"). A parity fixture
of the debiasing step at supplied nuisances and a supplied basis matrix ships pending in
`tests/canonical/option_fixtures/registry.py` (architecture invariant "Comparator fixtures ship
pending"). Declared difference: `hte3`'s `Sieve` cosine scales by the sample range; the run scales
the comparator's inputs to the declared domain beforehand so the bases match.

### 5.3 `ep-crr` (part (b); gated)

Law: EPL App B.2 log-CRR d = 3, `simple` and `complex`, `moderate` and `limited` overlap. The
printed baseline formula's summation scope is ambiguous (P1-sources section 6); the study declares
`logit mu0(0, w) = -1 + 0.3 sum_k w_k + sum_k sin(4 w_k) / 3` and records the choice, and clips
nothing (the law keeps `mu(1, w) = mu0 exp(theta)` below 1 by a declared check over the domain;
if it does not, the declaration scales `theta` down and records it before any run).
Learners: `mu` per-arm HGB classifier (depth 3), `pi` logistic GLM. Same estimators except the
DR-learner (EPL Sec 3.2; none exists for CRR); the IPW E-learner of EPL Sec 7.1 is not built.
Metric ISE of the log-CRR. Claims, controls and margins as in 5.2.

Budget: 2 x 2 x {1,000, 2,000, 4,000} x 500 = 6,000 replicates at about 6 s: 10 CPU-hours, 3 hours
wall. Cloud. Comparator `Lrnr_crr_EP`, pending, as in 5.2.

### 5.4 `ep-assessment` (part (b); gated)

Measures the assessment diagnostics of a curve, each with a control that can fail.

- **Calibration**: on `d3_complex` moderate at n = 2,000, 300 replicates: the mean out-of-fold
  calibration slope of the EP curve is within `[0.85, 1.15]` (99% interval); control: an
  unregularized deep-tree final learner (`max_depth=None`, `min_samples_leaf=1`) must read a slope
  whose 99% upper bound is below 0.85. The design test computes the control's expected slope from
  the pilot.
- **Stability**: 200 replicates x 5 split seeds x 2 basis families at n = 2,000 on `d3_complex`
  (strong heterogeneity) and on a weak law (CATE 0.1 constant): the stability ratio (across-refit SD
  over curve spread) is below the declared warning threshold at the strong law with probability at
  least 0.9 and above it at the weak law with probability at least 0.9; thresholds declared from a
  disjoint pilot.
- **Risk comparison**: the reported EP-minus-constant DR risk difference has the sign of the exact
  value at both laws in at least 90% of replicates.

Budget: about 300 x 6 x 6 s + 200 x 10 x 2 x 6 s: about 10 CPU-hours, 3 hours wall. Cloud.

### 5.5 `learned-rule-ep` (part (c); gated, with one reporting cell)

Laws: RM30 `non_exceptional` and `misspecified_limit` (`tests/studies/_learned_rule_law.py`:
`W1 ~ U(-1, 1)`, `W2 ~ Bern(0.5)`, binary `A` and `Y`), the shipped learners, 10 outer folds,
`cv_evaluation=True`, `LearnedRule(loss="ep", modifiers=Modifiers(["W1", "W2"], domains={"W1":
(-1, 1)}, levels={"W2": (0, 1)}))`. Truth per replicate by the shipped harness rule L4, refitting
each fold's rule through `fit_fold_rule` (`truth_varies_by_replicate=True`).

| cell | law | n | R | claim |
| --- | --- | --- | --- | --- |
| `ep_nonexc_1k`, `_2k`, `_4k` | non_exceptional | 1,000; 2,000; 4,000 | 2,400 each | calibration of the learned-rule value |
| `ep_misspec_1k`, `_2k`, `_4k` | misspecified_limit | same | 2,400 each | calibration |
| `ep_optimal_4k` | non_exceptional, known `pi`, `OptimalRuleValue` | 4,000 | 2,400 | calibration of the optimal value |
| `ep_exceptional_2k` (reporting) | exceptional (C3 fails) | 2,000 | 2,400 | declared under-coverage reading, as the boundary study |
| control `validation_row_rule` | non_exceptional | 2,000 | 500 | fold-locality violation must resolve below its band |

Value gain over the plug-in rule and the blip learner: descriptive paired comparison.

Budget: per replicate about 10 outer folds x (5 inner + 25 inner-inner) nuisance pairs of GLMs,
about 2 s at n = 2,000; 8 x 2,400 + 500 = 19,700 replicates, about 12 CPU-hours, 3.5 hours wall.
Cloud.

### 5.6 Totals

About 56 CPU-hours over five studies; every run fits in the cloud under 24 hours on 4 vCPU. R
comparator runs (`hte3`, two studies plus the fixture) go to TRACKER's study queue for the local
thread and never block.

## 6. Docs

Each PR updates the pages its part touches, runs `python -m tests.prose` and judges every
finding, refreshes the ledger, and runs `nox -s docs`. New data-scientist pages get the reader
review of `docs/development/writing-for-readers.md`.

Part (a):

- **New** `docs/user-guide/conditional-effects.md` (data-scientist reader): "Effects that differ
  between people". Leads with the projection workflow for a trial subgroup question and an uplift
  question, defines CATE and relative risk in plain words, says what a declared model means, how
  to read the heterogeneity test, why the curve from `method="ep"` (after part (b)) has no
  interval. Linked from `docs/user-guide/index.md`, `docs/user-guide/estimands.md` (new section
  after "Marginal structural models", `:517`), `docs/user-guide/capabilities.md`,
  `docs/workflow.md`.
- **New** `docs/technical-reference/conditional-effects.md` (statistician): estimands 2.1,
  identification 2.2, the projection curves and remainders 2.3 and 2.4 with the linear-remainder
  verdict, refusals, status table; linked from `docs/technical-reference/index.md` and
  `scope-and-refusals.md`.
- **New** `docs/technical-reference/method-evidence/conditional-projection.md`; a row in
  `docs/technical-reference/evidence.md` (instruments: exact law, Gâteaux, mutation, MSM
  cross-check, study; blind spots: weights and clusters unmeasured).
- `docs/user-guide/results-assessment.md`: the curve result, `predict`, persistence (section
  "Persistence and replayability", `:1197`), the curve assessment rows.
- API: `docs/api/estimands.md` (`ConditionalContrast`, `Modifiers`), `docs/api/learners.md`
  (`cleverly.bases`), `docs/api/results-assessment.md` (`ConditionalEffectResult`,
  `assess_score`), `docs/api/object-index.rst`.
- `docs/references.md`: move the EPL entry (`:2567-2570`) out of "Proposed methods on the roadmap"
  into a new section "Conditional effects", cite `arXiv:2402.01972v2` with the v2 locators of
  section 0, state that it is a preprint and that the claims are not peer reviewed.
- `docs/architecture-invariants.md`: the `conditional` result family; curves carry no interval;
  bases and modifier domains are declared, never read off the sample; update `:165-178`.
- `docs/roadmap.md`: P1 part (a) row removed from the part table; the P1 section keeps (b) and
  (c).

Part (b):

- `docs/user-guide/conditional-effects.md`: the EP curve workflow (predict for targeting,
  out-of-fold calibration before acting on it), the experimental label in plain words.
- **New** example notebook `docs/examples/conditional-effects.ipynb` (marketing uplift and a trial
  subgroup), executed by `scripts/execute_notebook.py`, with a slow-tier refit cell; registered in
  `docs/examples/index.md`. Shows working workflows only.
- `docs/technical-reference/conditional-effects.md`: the EP algorithm, Algorithm 4 with nuisance
  refits, final-stage seam, status table, theorems' scope.
- **New** evidence pages `ep-cate.md`, `ep-crr.md`, `ep-assessment.md`, each labelled "Python
  property evidence, with comparator runs pending" for `hte3`; `evidence.md` rows.
- `docs/api/methods.md` (`EPMethod`); `docs/user-guide/methods-learners.md` (one section).
- Roadmap: part (b) row removed.

Part (c):

- `docs/technical-reference/point-treatment-tmle.md` "Rule learners" (`:1370-1458`): the `ep`
  loss, C3 read on the EP curve (`:1408`), cost.
- `docs/user-guide/estimands.md` "Learned treatment rules" (`:180`).
- `docs/examples/treatment-rules.ipynb`: one cell fitting `loss="ep"` (re-executed).
- **New** evidence page `learned-rule-ep.md`; `evidence.md` row.
- Roadmap: P1 leaves `docs/roadmap.md` (grid row `:165`, priority tier 1 `:184`, section
  `:1938-1964`); cross-references from X90 and the priority table updated.

## 7. Order of work and dependencies

1. PR-a: `cleverly.bases` and `Modifiers` first (no dependency), then the estimand and
   identification, the projection targets, the curve result, assessment, the study declaration,
   the run, docs.
2. PR-b on PR-a: `EPMethod`, debiasing reuse, CV size with inner refits, studies, docs.
3. PR-c on PR-b: the rule-learner seam and its study.

**Shared basis module for X90.** X90 needs a declared dictionary (main terms, splines, pairwise
interactions) and lasso working-model selection with a refit (`X90-sources.md`, section 8). Land
`cleverly.bases` in **part (a)**, as a leaf module with no estimator imports, so X90 can start as
soon as PR-a merges and does not wait for the EP learner. X90 adds its own least-squares lasso
(the shipped `L1Logistic`, `src/cleverly/learners/_l1_logistic.py:826`, is the binomial path only)
and needs `Tensor` of a basis with the treatment indicator, which the module supports through a
`Linear(["A"])` component. P1 adds no lasso.

Other rows: none blocks P1. X11 shares `LearnedRule` with part (c); serialize any concurrent edit
of `src/cleverly/interventions/learned.py`.

## 8. Open questions

- **Q1. Projection estimator in part (a).** The roadmap's part table puts the contract in (a) and
  "the EP learner" in (b). Recommendation: ship the projection TMLE (with its interval) in (a), as
  section 1.6 argues, so the result contract has a producer and the row's only intervals land
  first.
- **Q2. Ship the BLP with intervals at all?** Recommendation: yes, both scales, as
  `ConditionalContrast(model=...)` with `method="tmle"`, including the heterogeneity test and
  `assess_score` for a fixed external score. It is a natural extension built only from standard
  steps (2.3), its remainder is a plain product (2.4), and it is the inferential summary trial and
  policy users ask for. Under the best-option rule, leaving it out would be the weaker option.
- **Q3. Default sieve size: CV (experimental) or a fixed size (supported)?** Recommendation: CV by
  default (EPL Algorithm 4, with nuisances refitted per fold), reading experimental with the reason
  in the label; a fixed `Sieve(size=k)` reads supported. CV is what EPL recommends and runs; no
  deterministic rule is known to meet the theorems' growth conditions under unknown smoothness,
  so a fixed default would only trade a labelled theory gap for worse fits.
- **Q4. Default final stage.** Recommendation: least squares on the sieve basis at the chosen
  size (an ERM over a finite linear class), so the default curve equals the projection at that
  basis and stays inside the theorems' ERM scope; flexible learners through `final_learner=`,
  experimental.
- **Q5. Missing outcomes.** The composite-indicator step would extend the projection and the curve
  (a standard step), but it is outside the row's first catalog and needs a study cell.
  Recommendation: refuse in P1 with R7's text and let the owner decide whether a P1 follow-up part
  takes it; do not open a new roadmap row without that decision.
- **Q6. Calibration intervals for the package's own curve.** A sample-split calibration test of a
  fitted curve is a data-adaptive target; the sources that would license an interval for it
  (Hubbard et al. 2016; GenericML) are not read. Recommendation: point readings only in P1; the
  owner may commission a source read, after which the interval would be a separate decision.
- **Q7. Weights and clusters.** Recommendation: implement both (the weighted law; a cluster as the
  unit) and label them experimental until a cell measures them, as the shipped rule-learner rows
  do, rather than refuse.
- **Q8. The CRR study law's ambiguous baseline formula.** Recommendation: the declared reading in
  5.3, recorded in the declaration; the `hte3` comparator run uses the same declared law.
