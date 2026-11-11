# X97 part B: plan for the paired risk comparison of two external CATE scores

Status: **rev 1**, 2026-11-11 (planning step). Code base cleverly-tmle main `f22208d8`; every
`file:line` below is at that commit. Part C (cross-validated selection of the CATE learner) is
not planned here; section 9 holds its placeholder.

Decisions taken before this plan, not reopened: Eric chose option C of the causaltune review
(2026-11-11), so X97 = (B) a paired risk comparison of two external scores plus (C) CV selection;
C waits on `rows/X97/research-brief.md` and may be dropped. No causaltune metric (energy distance,
CODEC, Frobenius, BITE, policy_risk) is adopted. TMLE first (`guide/science.md`). B ships on its
own as one cleverly-tmle PR.

## 0. Sources read

| source | locator | what it gives this plan |
| --- | --- | --- |
| van der Laan, Carone and Luedtke, arXiv:2402.01972**v2** (preprint, no journal version found), read first-hand in `git show 329f5d8:P1-sources.md` | Sec 2.2 Examples 1 and 2, eqs (2), (3); Theorem 1; Sec 3.1; Sec 3.2; Sec 4 Example 1; Lemma 16 | the CATE risk $R^-(\theta)=E[\theta^2-2\theta\tau]$ and the log-CRR risk; the EIF of the risk **at a fixed function** (Thm 1), $D=L_\mu(\theta)+\Delta_{\pi,\mu}(\theta)-R$; for the CATE the one-step risk is the DR-learner risk (Sec 3.1); the one-step log-CRR loss has negative weights and is nonconvex (Sec 3.2); the fixed-dimension debiasing regression is a TMLE of a linear projection (Sec 4 Ex 1); strict convexity of the log-CRR risk (Lemma 16). The paper gives no paired comparison; it follows by linearity |
| Yadlowsky, Fleming, Shah, Brunskill and Wager, arXiv:2111.07966v2, as read for X92 in `git show 329f5d8:X92-sources.md` | Sec 2 p.5 (score "fixed and deterministic", results "conditional on S"); Sec 7 and Sec 8; section 1.6 of the notes (grf) | the fixed-score setting this plan's inference is conditional on; the paired comparison of two rules (on a ranking functional, with a paired half-sample bootstrap) as the precedent for comparing two scores on the same rows and draws |
| EconML `DRTester` v0.17.0, as read for X92 (`X92-sources.md` section 5) | `econml/validate` | single-model calibration, BLP and uplift readings; no paired risk |
| EconML 0.16.0 wheel, read in this session (PyPI download into scratch, deleted) | `econml/score/rscorer.py:11-222`; `econml/validate/drtester.py` method list (`evaluate_cal`, `evaluate_blp`, `evaluate_uplift`) | `RScorer` reports an R-loss "R-square" point score per model and a `best_model` argmax, with no interval and no paired difference. No DR-risk comparison of two models with an interval |
| cleverly-tmle code and docs at `f22208d8` | cited inline | the shipped one-step `score_assessment`, the pooled fluctuation of the targeting curves, the support tables, the conditional-projection study |

R `grf` could not be run or re-read here (no R on this machine). The X92 reading of
`rank_average_treatment.R` (master `5bee99b5`) shows a paired comparison of two priorities on a
ranking functional (RATE), not a squared-error risk. Nothing else was read; nothing else is cited.

## 1. Scope

### What ships

1. **`IdentifiedEffect.assess_score(..., compare=, compare_computed_from=)`.** For two external
   scores $s_1$ (the `column`) and $s_2$ (`compare`) of the same `ConditionalContrast`, on the
   estimand's scale or a declared `scale=`, the result reports both scores' single-score
   parameters (risk difference against the best constant, calibration intercept and slope) and the
   paired risk difference $R(s_1)-R(s_2)$, each with a Wald interval, all from **one** TMLE
   fluctuation of one ATE fit. The API mirrors `targeting_curve(compare=, compare_computed_from=)`
   (`src/cleverly/study.py:5225-5370`, the compare branch at `:5337-5341`).
2. **The single-score path becomes a TMLE.** `assess_score` without `compare=` is converted from
   the shipped one-step (`src/cleverly/effect_curves.py:757-866`) to the same TMLE substitution
   estimator. The one-step stays only as an auxiliary (section 2.5).
3. **Support labels.** Every `ParameterEstimate` of a `ScoreAssessment` carries a `Support` from a
   measured-configuration table, as `targeting_curve` and `DoseResponseTMLE` do, so an assessment
   in a measured configuration reads `supported`. Today every estimate is built with the default
   `UNCLASSIFIED` support (`src/cleverly/_support.py:115-118`;
   `src/cleverly/inference/influence.py:1362`), which is why
   `docs/technical-reference/method-evidence/conditional-projection.md:216` says the estimates
   "still read experimental because they are built outside a classified fit".
4. **A registered study**, `score-assessment` (section 5), and a regeneration of the
   `assess_score_2k` group of `conditional-projection`, whose estimator this PR changes.
5. **Two defects fixed along the way** (`guide/science.md`, "Defects found along the way"):
   - `assess_score` passes `repeats=` through to the ATE fit and then reads `fit.nuisance`
     (`study.py:5212-5223`), which on a repeated fit is draw 0 only
     (`src/cleverly/estimators/base.py:615-625`: "the wrong thing to compute a reported number
     from"). B refuses `repeats > 1`.
   - `score_assessment` hands `make_estimate` the cluster codes but no inference status or
     reference degrees of freedom (`effect_curves.py:858-865`), so a fit with 3 to 39 clusters
     reports a normal-reference interval with no `few_cluster_plugin` status. B stamps
     `cluster_inference_status` (`src/cleverly/inference/cluster.py:568-610`) and
     `cluster_reference_df` (`cluster.py:639`).

### What is refused, with the text

Every refusal is raised before any learner is fitted and pinned by a test (section 4, T13).

| request | type | text |
| --- | --- | --- |
| `compare=` names the score column | `DataError` (as `study.py:5340`) | "compare= names the same column as the score" |
| `compare=` holds the same value as the score on every row | `DataError` | "the score column {column!r} and the compare= column {compare!r} hold the same value on every row, so their risk difference is 0 with no spread" |
| `compare=` not declared external, `compare_computed_from` outside the adjustment set, or an in-sample curve | the shipped R13 refusals, read through `_external_score` (`study.py:5090-5124`) | unchanged `SCORE_KIND_REFUSAL`, `SCORE_INPUTS_REFUSAL`, `SCORE_IN_SAMPLE_REFUSAL` (`study.py:4122-4151`) |
| `compare=` a sequence of columns | `CapabilityError`, `IMPLEMENTATION_GAP`, roadmap X97 | "assess_score compares one score with one other; a simultaneous comparison of three or more scores, with a joint interval over every pair, is not built." Alternative: "Pass one column as compare=. Intervals from separate calls do not hold jointly." |
| `repeats` above 1 | `INFERENCE_GAP` | "The assessment targets one cross-fitting split's outcome regression; a median over repeated splits of jointly targeted risks has no reviewed joint covariance, and no study measures it." Alternative: "Fit with repeats=1." (the wording of the P1 projection refusal, `src/cleverly/effect_modification.py:81-84`) |
| `n_bootstrap` above 0 | `IMPLEMENTATION_GAP`, roadmap X97 | "The refit bootstrap of the score assessment is not built; its intervals come from the influence curves." Alternative: "Fit with n_bootstrap=0; the Wald intervals are reported." |
| `target_weights=True` | `IMPLEMENTATION_GAP`, roadmap X97 | "The assessment fluctuates along several score columns at once, and every row loads several of them, which the weighted form of the fluctuation cannot carry." Alternative: "Fit with target_weights=False." (as `targeting_curves.py:1063-1070`) |
| a declared stopping rule | `IMPLEMENTATION_GAP`, roadmap X97 | "The assessment solves its fluctuation under the shipped relative stopping test; a declared stopping rule needs a stopping context the assessment does not build." Alternative: "Fit with stopping='relative'." |
| `targeting_scheme` other than `"pooled"`, or `cv_evaluation=True` | `IMPLEMENTATION_GAP`, roadmap X97 | "The assessment fits one pooled fluctuation over every row from the cross-fitted nuisances, so fold-wise targeting or fold evaluation of the ATE fit would be ignored." Alternative: "Fit with targeting_scheme='pooled' and cv_evaluation=False." |

### Out of scope

- Part C, cross-validated selection of a CATE learner (section 9).
- Any statement about the risk of whichever score wins. The interval covers $R(s_1)-R(s_2)$ for
  the pair named before the fit. Trying many pairs and reporting the best is a selection that the
  interval does not cover; the docs say so.
- A score built from out-of-fold predictions of a model trained on **these** rows. Each value
  comes from a model that did not see its row, but the function changes with the fold and depends
  on these rows' outcomes, so it is not one fixed function and Theorem 1 does not apply. No code
  can detect it; the docs say it is not an external score.
- `curve.diagnostics.risk_comparison()` (`src/cleverly/_curve_assessment.py:509-568`) stays a
  descriptive out-of-fold point reading with no interval.
- No causaltune metric.

## 2. Theory

### 2.1 Data, scores and estimands

$O=(W,A,\Delta,\Delta Y)$ with observation weights $w$ (the weighted law, as every point target),
a binary treatment or a declared pair $(t,r)$, $\bar Q_a(W)=E[Y\mid A=a,\Delta=1,W]$,
$\tau=\bar Q_t-\bar Q_r$. The scores $s_1,s_2$ are bounded functions of the adjustment columns,
fitted on independent rows; inference is conditional on them (the setting of Yadlowsky et al.,
Sec 2 p.5, and of Theorem 1 of van der Laan, Carone and Luedtke). $E$ is under the weighted law.

**Difference scale.** $R(s)=E[s^2-2s\tau]=E[(s-\tau)^2]-E[\tau^2]$, and

$$\psi_{12}=R(s_1)-R(s_2)=E[s_1^2-s_2^2]-2E[(s_1-s_2)\tau]=E[(s_1-\tau)^2]-E[(s_2-\tau)^2],$$

the difference of the two scores' mean squared errors for the conditional effect. If both scores
read only $V\subseteq W$, the $E[\operatorname{Var}(\tau\mid V)]$ terms cancel and $\psi_{12}$ is the
MSE difference for $E[\tau\mid V]$. The single-score parameter stays as shipped:
$R(s)-R(\mathrm{ATE})=E[s^2]-2E[s\tau]+\mathrm{ATE}^2$, and the calibration
$\beta=M^{-1}E[\varphi\tau]$ with $\varphi=(1,s)$.

**Log-ratio scale.** With $\ell_t(\theta)=\log(1+e^{-\theta})$ and $\ell_r(\theta)=\log(1+e^{\theta})$,
the shipped loss $L(\theta)=(\bar Q_t+\bar Q_r)\log(1+e^\theta)-\bar Q_t\theta$ equals
$\bar Q_t\ell_t(\theta)+\bar Q_r\ell_r(\theta)$, so

$$R_L(s)=E[\bar Q_t\ell_t(s)+\bar Q_r\ell_r(s)],\qquad \psi^L_{12}=R_L(s_1)-R_L(s_2).$$

$R_L(s)-R_L(\theta^*)=E[(\bar Q_t+\bar Q_r)\,\mathrm{KL}(\pi_t\,\|\,\operatorname{expit}s)]$ with
$\pi_t=\bar Q_t/(\bar Q_t+\bar Q_r)$ and $\theta^*=\log(\bar Q_t/\bar Q_r)$ **[derivation]**, so
$\psi^L_{12}$ is a difference of weighted Bernoulli divergences from the true log-CRR. The
single-score parameter and calibration stay as shipped (`effect_curves.py:830-857`), with
$c=\log(E\bar Q_t/E\bar Q_r)$.

Both risks have the form $R=E[k(W)+c_t(W)\bar Q_t+c_r(W)\bar Q_r]$ with known $(k,c_t,c_r)$:

| parameter | $k$ | $c_t$ | $c_r$ |
| --- | --- | --- | --- |
| $R(s)$, difference | $s^2$ | $-2s$ | $2s$ |
| $\psi_{12}$, difference | $s_1^2-s_2^2$ | $-2(s_1-s_2)$ | $2(s_1-s_2)$ |
| $R_L(s)$ | 0 | $\ell_t(s)$ | $\ell_r(s)$ |
| $\psi^L_{12}$ | 0 | $\ell_t(s_1)-\ell_t(s_2)$ | $\ell_r(s_1)-\ell_r(s_2)$ |

On the log-ratio scale $c_t\neq -c_r$: $c_t+c_r=-(s_1-s_2)$ for the paired risk. A contrast
weight (one function with opposite signs) is wrong there, and the clever covariate needs
arm-specific numerators.

### 2.2 Identification

The shipped point-treatment conditions (consistency, no interference, no unmeasured confounding
given $W$, positivity for the pair; with missing outcomes, MAR given $(A,W)$ and $\Pi>0$),
`docs/technical-reference/conditional-effects.md` "Identification". The scores must be known
functions of adjustment columns (R13 (ii), `SCORE_INPUTS_REFUSAL`), so $E[s\,\tau(W)]$ is
identified from $\bar Q$ given $W$.

### 2.3 Influence curves

For fixed $s$, Theorem 1 gives the EIF of $R$ as
$k+c_t\bar Q_t+c_r\bar Q_r-R+\sum_{a\in\{t,r\}}\frac{1\{A=a\}\Delta}{g(a\mid W)\Pi(a,W)}c_a(W)(Y-\bar Q_a)$.
The paired EIF is the difference of the two single-score EIFs (**linearity**). Each single-score
curve carries the comparator term ($+2\,\mathrm{ATE}(\tilde D-\mathrm{ATE})$ on the difference
scale, $-[L(c)+\Delta_L(c)-R(c)]$ on the log-ratio scale, `effect_curves.py:827`, `:841-843`), and these
terms cancel exactly in the difference. So

$$\mathrm{IC}_{12}=w\big[(s_1^2-s_2^2)-2(s_1-s_2)\tilde D-\psi_{12}\big],\qquad
\mathrm{IC}^L_{12}=w\big[\{L(s_1)+\Delta_L(s_1)\}-\{L(s_2)+\Delta_L(s_2)\}-\psi^L_{12}\big],$$

evaluated at the targeted $\bar Q^*$ (section 2.4). Two consequences drive the tests: at
$s_1=s_2$ every term is identically 0, so an exact-law check there is blind; and nothing in
$\mathrm{IC}_{12}$ reads the ATE, so a check that the ATE term is right cannot see a paired error.
The joint vector (two single-score blocks and the paired row) is a **fixed-dimension stack** on the
same rows.

### 2.4 The estimator: one pooled TMLE fluctuation

The ATE fit supplies cross-fitted $\bar Q^0$, $g$ and $\Pi$, as now (`study.py:5205-5212`). Then:

- **Difference scale.** Columns $\{1,s_1,s_2\}$ (or $\{1,s\}$ without `compare=`), reduced to an
  orthonormal basis $B$ of their span by the thin SVD of the targeting curves
  (`src/cleverly/targeting_curves.py:907-919`), numerators $B$ at arm $t$ and $-B$ at arm $r$. One
  logistic fluctuation of $\bar Q^0$ on the scaled outcome along
  $H=\sum_a 1\{A=a\}B_a(W)/(g_a\Pi_a)$, solved by `solve_submodel` with the observation weights as
  mass and $\Delta$ in the observed mask, exactly as `targeting_curves._target` does
  (`targeting_curves.py:952-1038`, the numerators at `:978-980`, the solve at `:991-999`).
  Every estimand on this scale is linear in $\tau$ with features in the span, so one solve
  targets all of them.
- **Log-ratio scale.** Arm-specific numerator pairs $(c_t,c_r)$: $(1,0)$ and $(0,1)$ for the two
  arm means (which fix $c$), $(\ell_t(s_k),\ell_r(s_k))$ for each score's risk, and
  $(\varphi_k\{e_k-1\},\varphi_k e_k)$ with $\varphi_k=(1,s_k)$, $e_k=\operatorname{expit}(\varphi_k^\top\beta_k)$
  for each score's calibration (the covariate of the shipped log-CRR projection,
  `src/cleverly/fluctuation/submodel.py:1294-1335`). The span basis is the thin SVD of the stacked
  $2n\times p$ matrix $[c_t;c_r]$. The calibration columns read $\beta_k$, so the fluctuation and
  the projection alternate as `solve_with_projection` does (`src/cleverly/estimators/targeting.py:737-827`):
  $\beta_k$ from $\bar Q^0$; then repeat {numerators at $\beta$, fluctuate **from $\bar Q^0$**,
  $\beta_k\leftarrow$ projection of $\bar Q^*$} until the relative shift in $\beta$ is at most the
  spec's `tol`, with `DEFAULT_MAX_OUTER` (`targeting.py:195`) and the stall rule
  (`targeting.py:152`). The paired column is in the span of the two risk columns.

Every reported value is the **substitution** estimate from $\bar Q^*$, for example
$\hat\psi_{12}=P_n[w(s_1^2-s_2^2)]-2P_n[w(s_1-s_2)(\bar Q^*_t-\bar Q^*_r)]$ and
$\hat\psi^L_{12}=P_n[w\{\bar Q^*_t(\ell_t(s_1)-\ell_t(s_2))+\bar Q^*_r(\ell_r(s_1)-\ell_r(s_2))\}]$; the
log-ratio calibration is the projection of $\bar Q^*$, whose loss has positive weights
$\bar Q^*_t+\bar Q^*_r$. The curves are those of 2.3 at $(\bar Q^*,g)$, with $\tilde D^*$ the AIPW
score built from $\bar Q^*$ and the fit's truncated $g$, as `targeting_curves.py:1018-1030` builds
$\Gamma^*$.

**Why a TMLE, on statistical merits.** Both forms have the same influence curve and the same
product remainder, so neither gains first-order efficiency. The TMLE is chosen for three exact
properties the one-step lacks:

1. *A coherent comparison.* $\hat\psi_{12}=P_n w(s_1-\tau^*)^2-P_n w(s_2-\tau^*)^2$ is a difference
   of two nonnegative mean squared errors against one bounded function
   ($\tau^*\in[-(b-a),b-a]$, because $\bar Q^*$ stays inside the declared bounds). Likewise the
   single-score risk difference is $P_nw(s-\tau^*)^2-\operatorname{Var}_n(\tau^*)\geq-\operatorname{Var}_n(\tau^*)$:
   it never says a score beats the constant by more than the estimated total heterogeneity. The
   one-step, $P_n[s^2-2s\tilde D]$, reads pseudo-outcomes that leave the outcome range under
   large inverse weights and has neither property.
2. *A well-posed log-ratio calibration.* The one-step calibration solves an estimating equation
   whose weights $D_t+D_r$ can be negative, so its loss can be nonconvex and its root need not be
   unique (van der Laan, Carone and Luedtke, Sec 3.2; the package's own one-step helper says so,
   `_curve_assessment.py:899-904`). The shipped code solves it with a Jacobian built from
   $\bar Q_t+\bar Q_r$ in place of the equation's own weights (`effect_curves.py:845-853`). The
   TMLE projects $\bar Q^*$, whose loss is strictly convex (Lemma 16), so $\hat\beta$ is unique.
   The same holds for the constant: $c=\log(P_n\bar Q^*_t/P_n\bar Q^*_r)$ always exists, while
   the one-step $\log(P_nD_t/P_nD_r)$ is undefined when an AIPW mean is not positive.
3. *One law for the whole report.* Every estimate, single or paired, is a functional of one
   $\bar Q^*$, as in the targeting curves of the same API family.

The conversion of the single-score path moves the registered `assess_score_2k` cells, so the PR
regenerates that group (section 5.2) under the declared red-cell reading.

### 2.5 The one-step's role

The one-step enters only as an auxiliary, in two places:

- **identity check** (unit tests): the one-step formula evaluated at $(\bar Q^*,\tilde D^*)$
  equals the substitution estimate to the solver's tolerance, because the score equations hold
  for every span column (the targeting curves' check, `docs/technical-reference/conditional-effects.md`
  "The TMLE");
- **study comparison column**: the one-step at the initial fit is computed on the study's fits and
  published ungated beside the TMLE, so a reader sees the difference the conversion makes.

The shipped arithmetic moves into a pure private helper, `_one_step_estimates(q_t, q_r, d_t, d_r,
scores, *, scale, weights)`, that both callers use. It is not on the result object.

### 2.6 Remainder and the linear-remainder verdict

With cross-fitted nuisances and the pooled fluctuation (the shipped stacked argument of the
CATE projection), for each parameter of the table in 2.1

$$\hat\psi-\psi_0=(P_n-P_0)D^*+\sum_{a\in\{t,r\}}P_0\Big[w\,c_a(W)\,\frac{(g_0\Pi_0-g_n\Pi_n)(a,W)}{(g_n\Pi_n)(a,W)}\,(\bar Q_{0,a}-\bar Q^*_{n,a})\Big]+o_P(n^{-1/2}),$$

plus $(\widehat{\mathrm{ATE}}-\mathrm{ATE})^2$ for the single-score difference-scale risk,
$O((c_n-c_0)^2)$ for the log-ratio constant (the derivative of $R_L(c)$ in $c$ vanishes at $c_0$),
and $O(\lVert\beta_n-\beta_0\rVert^2)$ for the log-ratio calibration (a Z-estimator, as
`conditional-effects.md` "Remainders" states for the log-CRR projection).

**Verdict: not of the linear-remainder form**, by the test of `guide/linear-remainder-audit.md`.
The estimator fits no reduced regression on an estimated index: the fluctuation features are
known functions of the fixed scores and constants, and the only estimated quantity inside them,
$\beta_k$ on the log-ratio scale, is a finite-dimensional parameter whose error enters
quadratically. The remainder is a product of the two nuisance errors. It is identically 0 with a
known treatment mechanism and complete outcomes.

So the intervals ship wherever both nuisances converge at the product rate
($\lVert g_n\Pi_n-g_0\Pi_0\rVert\,\lVert\bar Q_n-\bar Q_0\rVert=o_P(n^{-1/2})$), with strong
positivity, a bounded outcome and bounded scores, and with any outcome regression under a known
mechanism and complete outcomes. One consistent nuisance gives a consistent point, not a valid
interval, as for the projection. No withholding status is needed; configurations no cell measures
read `experimental` (section 3.4).

**When a score is an in-sample curve.** Then $s=s_n$ depends on these rows. The target becomes the
random $R(s_n)$; the term $(P_n-P_0)(D_{s_n}-D_{s_0})$ is not $o_P(n^{-1/2})$ when $s_n$ was fitted
on the same outcomes (own-observation bias); and the calibration onto $(1,s_n)$ is a regression on
an estimated index, the linear-remainder pattern exactly. The interval does not hold. The shipped
R13 checks stay and the paired form applies them to both columns through `_external_score`
(`study.py:5090-5124`): the declaration `score_kind="external"`, `computed_from` inside the
adjustment set, and the best-effort refusal of a column that matches a curve registered under the
study's fingerprint (`study.py:5000-5003`, `:5063-5088`) or carries the `effect_curve:` prefix.
Detection stays best effort, and the docs say so.

### 2.7 Natural-extension record

Base: Theorem 1 of arXiv:2402.01972v2 (EIF of the risk at a fixed function), already the base of
the shipped `assess_score`. Steps: linearity (the paired difference), a fixed-dimension stack (the
joint report), and the shipped log-CRR alternation for the calibration. No step needs a new
argument and no read source records an objection, so B qualifies (roadmap "Eligibility"). The
TMLE conversion is the standard TMLE of a linear functional with known weight functions (Sec 4
Example 1 is the projection case). A new row (au) of `natural-extension-verdicts.md` records it.

## 3. Code

### 3.1 New module `src/cleverly/_pooled_targeting.py`

Shared by the targeting curves and the score assessment.

- `span_basis(columns)`: moved from `targeting_curves.py:907-919` (callers renamed; no alias).
- `arm_span_basis(c_t, c_r) -> (B_t, B_r, out_of_span)`: thin SVD of the stacked $[c_t;c_r]$,
  the same singular-value cut `TARGETING_SPAN_RTOL` (`targeting_curves.py:113`).
- `solve_pooled(fit, data, numerators_t, numerators_r, pair, *, what) -> PooledFit`: the body of
  `_target` (`targeting_curves.py:952-1038`) with the numerator blocks passed in. It reads the
  fit's truncated $g$ (`:922-924`), the bounded missingness, builds
  `effect_modification_submodel(..., msm=numerators)` (`submodel.py:1214-1291`), calls
  `solve_submodel` (`targeting.py:541`), raises the two `DataError`s of `:1000-1013` with `what`
  ("the targeting curve" or "the score assessment") in the text, and returns
  $(\bar Q^*_t,\bar Q^*_r,\tilde D^*_t,\tilde D^*_r)$ on the outcome scale, the initial
  $(\bar Q^0,D)$ from `_pseudo_outcomes`, and the span record (columns, rank, out-of-span,
  score norm, Hessian condition).
- `targeting_curves._target` calls `solve_pooled` with the same `(basis, -basis)` arrays it builds
  today, so its inputs to the solver are unchanged and the refactor is result-neutral. The PR
  records a before/after equality check of `targeting_fit` outputs on the unit-test fixtures.

### 3.2 `src/cleverly/effect_curves.py`

- `_pseudo_outcomes` (`:711-755`) stays byte for byte: the `conditional-projection` controls read
  it (`tests/studies/conditional_projection.py:850-852`), and the targeted rerun of 5.2 needs
  every other group's path unchanged.
- `score_assessment` (`:757-866`) is replaced by
  `score_assessment(fit, data, scores: Mapping[str, ndarray], *, scale, pair, alpha) -> ScoreAssessment`,
  taking the fit as `targeting_fit` does (`targeting_curves.py:1081`). Difference scale: one
  `solve_pooled`. Log-ratio scale: `_alternate_log_ratio`, the loop of 2.4; the projection of
  $\bar Q^*$ reuses the Newton block of `:845-857` with $\bar Q^*$ in place of $D$ (positive
  weights, convex). Estimates and curves by the formulas of 2.3 and 2.4.
- `_one_step_estimates(...)`: the shipped arithmetic of `:822-857` as a pure function of arrays
  (section 2.5).
- `ScoreAssessment` (`:650-708`) gains `compare: str | None`, `compared: ScoreAssessment | None`
  (the compare column's three estimates, from the same fluctuation), `status`, `status_reason` and
  `span`. The primary score keeps its keys (`risk_difference`, `calibration[(intercept)]`,
  `calibration[<column>]`), so `tests/studies/conditional_projection.py:889-890, 914-915` reads the
  new path unchanged; the paired row is `risk_difference[<column> - <compare>]`, the label
  `targeting_curves.py:1571` uses. `to_frame()` adds a `score` column (`column`, `compare`,
  `"column - compare"`) and the status columns. `__repr__` shows the paired value when present.
- Support (section 3.4): `SCORE_ASSESSMENT_MEASURED`, `SCORE_PAIRED_MEASURED`,
  `score_assessment_support(...)`. Every `make_estimate` call (`influence.py:1349`) passes
  `support=`, `inference=cluster_inference_status(cluster, weights=w)` and
  `reference_df=cluster_reference_df(...)`.
- The module docstring (`:11-14`) says "TMLE substitution estimates".

### 3.3 `src/cleverly/study.py`

- `assess_score` (`:5126-5223`) gains `compare` and `compare_computed_from` (after `score_kind`,
  as `targeting_curve` orders them). Order: the estimand check; `_external_score` for the column
  and the compare column; the same-column, sequence and identical-value refusals; the scale and
  `log_ratio_scale_refusal` as now; `_check_score_settings(kwargs)` for repeats, `n_bootstrap`,
  `target_weights`, stopping, `targeting_scheme` and `cv_evaluation` (the table of section 1);
  then the ATE fit and `score_assessment(fit, data, scores, ...)`. The docstring describes the
  TMLE, the paired row and its sign (negative: `column` predicts better), and gains an Examples
  block on the pattern of `targeting_curve`'s (`:5289-5321`), with explicit learners so it runs in
  the fast tier.
- New refusal constants next to `SCORE_*` (`:4122-4151`).

### 3.4 Support

Modelled on `TARGETING_MEASURED` and `targeting_status` (`targeting_curves.py:118-132`,
`:561-619`) and on how `dose_response_support` builds a `Support` per estimate
(`src/cleverly/estimators/dose_response.py:329-437`).

```python
#: (scale, outcome, mechanism) -> "<study>: <cells>" for the single-score parameters.
SCORE_ASSESSMENT_MEASURED = {
    ("difference", "binary", "estimated"): "conditional-projection: assess_score_2k; score-assessment: paired_2k",
    ("difference", "binary", "known"): "score-assessment: paired_trial_2k",
    ("difference", "continuous", "estimated"): "score-assessment: paired_cont_2k",
    ("log_ratio", "binary", "estimated"): "score-assessment: single_crr_2k, paired_crr_2k",
}
#: The configurations whose paired row a cell measures.
SCORE_PAIRED_MEASURED = frozenset({
    ("difference", "binary", "estimated"),       # paired_2k
    ("difference", "binary", "known"),           # paired_trial_2k
    ("difference", "continuous", "estimated"),   # paired_cont_2k, equal_cont_2k, power_cont_2k
    ("log_ratio", "binary", "estimated"),        # paired_crr_2k
})
```

A single-score estimate reads `supported` when its key is in the first table and the fit has a
binary treatment, iid unweighted rows, complete outcomes and cross-fitted nuisances; the paired row
needs its key in the second set as well. Each departure adds its reason, worded as
`targeting_curves.REASONS` (`:139-162`): unmeasured configuration, weights, clusters, missing
outcomes, a pair of a multi-arm treatment, not cross-fitted. The key ignores whether `compare=`
was passed for the single-score rows: the estimator is the same TMLE along a span that contains
the row's features, and `single_crr_2k` measures the no-compare fit on the scale where the
fluctuation alternates. `_support_rows.EXEMPT_STUDIES` (`src/cleverly/_support_rows.py:5296`)
gains `score-assessment`, worded as the `targeting-curves` entry (`:5323-5327`): it measures no
`Target` and no point-row fit, and `SCORE_ASSESSMENT_MEASURED` records what it licenses.

### 3.5 Summary

`score_assessment_summary` (`src/cleverly/_summary/_effect_curve.py:247-306`): the METHOD line
becomes "TMLE: one pooled fluctuation of an ATE fit's outcome regression"; the table gains a
`score` column and a status column; a note gives the paired row's sign and the selection caveat;
`detail="full"` adds p-values and the span record (rank, score norm). New strings go in the
summary vocabulary beside `score_external`.

## 4. Tests

Witness law: `tests/discrete_law.py` (empirical law equals the law; oracle nuisances give
$\epsilon=0$), with the shipped `SCORE = (0.10, 0.40, 0.20)`
(`tests/unit/test_conditional_contrast.py:39`) and a second score `SCORE_B = (1.00, 0.00, 1.00)`.
On that law (my quadrature, which the test recomputes): $E[S^2-S_B^2]=-0.639$,
$E[(S-S_B)\tau]=-0.131$, $\psi_{12}=-0.377$, $\psi^L_{12}=-0.028$, and $S_B$ is not affine in $S$
on the three cells (largest residual 0.214), so it adds a span direction. A first candidate,
$(0.40,0.30,0.50)$, gave $\psi_{12}=0.000$ by coincidence; the test asserts each witness
magnitude so such a choice cannot pass silently.

New file `tests/unit/test_score_assessment_tmle.py` unless noted; refusals stay in
`TestScoreRefusalsBeforeAnyLearner` (`test_conditional_contrast.py:680-750`).

| id | check | what fails it (mutation or blind spot it closes) |
| --- | --- | --- |
| T1 | paired point equals the functional and the paired curve equals `law.gateaux_eif` of it, both scales, `atol=1e-11` | a wrong paired formula; the test first asserts $\lvert\psi_{12}\rvert>0.3$, $\lvert\psi^L_{12}\rvert>0.02$ |
| T2 | identity: paired $\hat\psi$ and curve equal single($S$) minus single($S_B$) from the same fit, to $10^{-12}$ | a paired row built from a different fluctuation than the singles |
| T3 | **sign swap**: `(S, compare=S_B)` and `(S_B, compare=S)` give negated $\hat\psi_{12}$ and curve; the label follows the order | a builder that reports $R(\text{compare})-R(\text{column})$ (monkeypatched) fails T1 by 0.754 |
| T4 | mutation: the point without $E[s_1^2-s_2^2]$ | fails T1 by 0.639 |
| T5 | mutation: the paired curve without the residual term | fails the curve check by more than 0.05 at the cells |
| T6 | mutation: the paired curve with one comparator term left in ($+2\mathrm{ATE}(\tilde D-\mathrm{ATE})$; on the log-ratio scale $-[L(c)+\Delta_L(c)-R(c)]$) | fails the curve check; the test asserts the term exceeds 0.1 at some cell, since it vanishes at $s_1=s_2$ |
| T7 | **targeting witness**: a declared wrong outcome regression (an `OracleOutcome` over a variant law from `law.cell_counts(q=...)`) with the oracle $g$; every TMLE estimate (single risks, calibrations, paired, both scales) equals the exact functional to $10^{-8}$ under `tol=1e-12`, while the untargeted plug-in misses by more than $10^{-2}$ | (a) the $S_B$ column dropped from the span; (b) the log-ratio fluctuation with contrast numerators $(c,-c)$ in place of $(c_t,c_r)$; (c) the log-ratio calibration columns frozen at the initial $\beta$ (no alternation). Each is applied by `monkeypatch` and must miss by at least $10^{-3}$; the variant law is chosen so all three do |
| T8 | **one-step identity**: on a variant law with both nuisances wrong, the substitution equals `_one_step_estimates` at $(\bar Q^*,\tilde D^*)$ to $10^{-8}$, and differs from the initial one-step by more than $10^{-3}$ | a clever covariate with untruncated $g$ while $\tilde D^*$ reads the truncated one, on `g_bounds=(0.3, 0.7)` where $G=0.25$ binds (as the targeting-curve check) |
| T9 | **bounds**: on a binary law with a near-positivity cell, $\tau^*\in[-1,1]$ and $\bar Q^*_t+\bar Q^*_r>0$, while the initial $D_t+D_r<0$ on some row (the witness that the one-step loss is nonconvex there); the TMLE calibration's gradient is 0 and its Hessian positive definite | a one-step calibration in place of the projection of $\bar Q^*$ |
| T10 | missing outcomes: on `tests/discrete_law_mar.py`, the paired curve equals `law.contamination_eif`, both scales (extends `test_conditional_contrast.py:599-634`) | dropping $1/\Pi$ fails by more than 0.05 |
| T11 | weights: integer weights equal the duplicated frame, paired, both scales | weights dropped from the mass or the curve |
| T12 | clusters: the paired SE is the cluster-summed curve with $G/(G-1)$; 20 clusters stamp `few_cluster_plugin` and a $t$ reference | the row-level SE, or the shipped normal reference |
| T13 | every refusal of section 1, before any learner (`NeverFit` spy, `test_conditional_contrast.py:62-65`), with its text | — |
| T14 | support: each measured key reads `supported` with its study slug; each departure (weights, clusters, missing, three arms, `cross_fit=False`, a continuous log ratio, a known-mechanism log ratio) reads `experimental` with its reason; a paired row in a single-only configuration reads `experimental` while its singles read `supported`. A registry test asserts that each cell named in `SCORE_ASSESSMENT_MEASURED` exists in its study's `PROPERTY_CELLS` and passed in the committed `properties.csv` | a table that names a cell no study ran |
| T15 | `targeting_fit` outputs equal the pre-refactor arrays on the unit fixtures (the existing `tests/unit/test_targeting_curves.py` stays green) | a refactor that moves the curve |
| T16 | `summary()`, `to_frame()` and `__repr__` structure, single and paired | — |

The existing Gâteaux, mutation and calibration tests of the single path
(`test_conditional_contrast.py:585-679`) keep passing unchanged: with oracle nuisances on the
exact law $\epsilon=0$, so TMLE and one-step coincide there. That is why T7 and T8 exist.

## 5. Studies

### 5.1 The `score-assessment` study (new, gated)

Files: `tests/studies/score_assessment.py` (declaration and driver),
`tests/studies/score_assessment_properties.py`, `tests/studies/score_assessment_pilot.py`,
`tests/canonical/score_assessment/regenerate.py` (declared run; red-cell reading in its
docstring), `tests/unit/test_score_assessment_design.py` (design numbers), the method-evidence
page. Seeds `20261112` and `20261113`; each group draws from its own labelled stream, the pilot from
its own.

**Laws** (reused):

- `assess`/`crr` and `trial`: the `conditional-projection` laws
  (`tests/studies/conditional_projection.py:109-121, 199-256`): $W\sim U(-1,1)^3$, binary $Y$,
  $\operatorname{logit}\mu(a,W)=-0.3+0.6W_1-0.4W_2+a(0.3+0.5W_1+0.4\sin\pi W_3)$,
  $\operatorname{logit}g=0.4W_1-0.5W_2+0.3W_3$, or $g=0.5$ declared known (`trial`). Learners: its
  `spline` set (spline GLM per arm, logistic $g$).
- `noweight_law` with the `declared_noweight` learner (`conditional_projection.py:124-126,
  177-191`): $\operatorname{logit}g=2.5W_1$, outcome logit error $1.5(W_1^2-1/3)$ in arm 1 and
  $-W_1$ in arm 0, a correct-family logistic $g$.
- `H`: the `targeting-curves` continuous law (`tests/studies/targeting_curves.py:98-182`):
  $\tau=1+W_1$, $Y=0.5W_1-0.5W_2+W_3+A\tau+0.25\varepsilon$, $\operatorname{logit}g=0.5W_1-0.5W_2+0.25W_3$,
  spline-per-arm linear outcome learner, logistic $g$, `q_bounds=(-12, 12)`.

Truths: closed form on law H; Gauss-Legendre quadrature (48 nodes per axis, as
`conditional_projection.py:277-283`) on the binary laws, with its quadrature-error check.

**Groups and cells.** $R_{\mathrm{cal}}$ is the calibration replication count of the sizing below
(provisionally 4,000). Provisional numbers come from my quadrature of the stated formulas; the
design test recomputes every one.

| group | law, $n$ | R | scale | scores | gated cells | controls (must fail) |
| --- | --- | --- | --- | --- | --- | --- |
| `paired_2k` | `assess`, 2,000 | $R_{\mathrm{cal}}$ | difference | $S=0.2+0.3W_1$, $S_B=S+0.15\sin\pi W_3$; $\psi_{12}=0.0022$ | 7 calibration rows: both scores' three parameters and the paired row | `unpaired_se` on the paired row: SE $\sqrt{V_1+V_2}$ ignoring the covariance; SE ratio 3.03 must lie above the band |
| `paired_trial_2k` | `trial`, 2,000, $g$ known | $R_{\mathrm{cal}}$ | difference | as `paired_2k` | 7 calibration rows | — |
| `paired_cont_2k` | H, 2,000 | $R_{\mathrm{cal}}$ | difference | $S=1+0.8W_1$, $S_B=S+0.3W_3$; $\psi_{12}=-0.03$ exactly | 7 calibration rows | `unpaired_se`: ratio 4.40 |
| `equal_cont_2k` | H, 2,000 | $R_{\mathrm{cal}}$ | difference | $S=1+1.5W_1$, $S_B=1+W_1+0.5W_3$: $S-\tau$ and $S_B-\tau$ are $0.5W_1$ and $0.5W_3$, so $\psi_{12}=0$ exactly with both curve terms nonzero | the paired calibration row, and `type_i_error` of the Wald test of 0 (**size**) | `no_residual_se`: the curve without its residual term; SE ratio 0.246 must lie below the band |
| `power_cont_2k` | H, 2,000 | 1,000 | difference | $S=\tau+cW_3$, $S_B=\tau$; $\psi_{12}=c^2/3$; $c=0.13$ gives exact-law power 0.904 | `power` of the Wald test of 0 | — |
| `single_crr_2k` | `crr`, 2,000 | $R_{\mathrm{cal}}$ | log ratio | $S=0.15+0.25W_1$, no compare | 3 calibration rows | — |
| `paired_crr_2k` | `crr`, 2,000 | $R_{\mathrm{cal}}$ | log ratio | $S$ as above, $S_B=S+0.2\sin\pi W_3$; $\psi^L_{12}=0.0019$ | 7 calibration rows | — |
| `paired_dr_4k` | `noweight_law`, declared wrong $\bar Q$, 4,000 | 1,000 | difference | $S=0.2+0.3W_1$, $S_C=0.1+0.1W_1+0.4W_1^2$ | `bias` (positive): the paired row and both single risk differences | `untargeted`: the plug-in at $\bar Q^0$; displacement $-7.2$ of its own SD |
| `paired_crr_dr_4k` | as above | 1,000 | log ratio | $S=0.15+0.25W_1$, $S_C=0.05+0.1W_1+0.4W_1^2$ | `bias` (positive), as above | `untargeted`: displacement $-4.1$ of its own SD |

Each control targets one failure: `unpaired_se`, an interval that treats the two scores as
independent (the reason a paired row exists); `no_residual_se`, a paired curve without its
augmentation term, on the one law whose paired curve is half augmentation; `untargeted`, an
estimator without the fluctuation, on a law where only targeting removes the outcome
regression's error. The DR groups claim bias and not calibration: with a wrong $\bar Q$ and a
parametric $g$, the $g$-estimation term is first order and mean zero, so the plug-in variance can
be conservative (the projection effect of `guide/linear-remainder-audit.md`). Their coverage is
published ungated, as `conditional-projection` does for its ladder. The scores of the DR groups
differ from `paired_2k`'s on purpose: $S-S_B$ there loads on $\sin\pi W_3$, which is independent
of the declared error (a $W_1$ function), so its untargeted displacement is $-0.09$ SD and the
control could not fail. The one-step at the initial fit is published ungated on every calibration
group (section 2.5).

**Primary phase.** `paired_2k`'s paired row, 2,000 replications on the primary stream, with the
framework's primary verdicts.

**Sizing** (`guide/studies.md` "Sizing"):

- Calibration: `tests/studies/repeated_sizing.calibration_replicates` (`:725`), the arm-pooled
  predictive rule, at the pilot's SE ratios: the smallest multiple of 400 with family-wise pass
  probability at least 0.95 over the 32 gated calibration rows. Under perfect calibration the
  per-row probability of `calibration_pass` (`repeated_sizing.py:281`) is 0.9767 at 2,400, 0.9992
  at 3,600 and 0.9998 at 4,000, and the independent-rows lower bound for 32 rows is 0.975 at
  3,600 and 0.994 at 4,000. Hence the provisional $R_{\mathrm{cal}}=4{,}000$; the pilot can raise
  it. It is computed here, not copied (`conditional-projection` uses 4,800).
- Power: true power 0.904 at $n=2{,}000$, $R=1{,}000$; the probability that the 99%
  Clopper-Pearson lower end reaches 0.80 is $>0.9999$ (0.94 even at a true power of 0.85).
- Size: at $R_{\mathrm{cal}}=4{,}000$ the 99% upper end stays at or below 0.10 with probability
  $\approx1$ for a true size up to 0.07.
- Controls: `calibration_control_probability` (`repeated_sizing.py:352`) is $\approx1$ at ratio
  0.246; the mirror computation for ratios 3.03 and 4.40 above the band is $\approx1$; the
  untargeted displacements need 0.33 own-SD units (0.25 plus the 99% half-width $2.576/\sqrt{1000}$)
  and read 7.2 and 4.1.
- Bias rows: the half-width 0.081 leaves the positive rows a pass probability $\approx1$ at zero
  bias.

**Pilot.** 800 fits of each calibration group on the pilot stream, committed as
`tests/studies/score_assessment_pilot.csv` (SE ratios, kurtosis, seconds per fit), before the
declaration commit. Then the design review, then a smoke of two replicates per group.

**Comparator.** None. EconML 0.16.0's `RScorer` and `DRTester` (section 0) score one model at a
time with no interval and no paired risk; grf's paired comparison is of a ranking functional
(X92 reading). No R was available to check further. A zero-row equivalence artifact records the
absence, and the evidence reads "no comparator".

**Red-cell reading** (declared in the regenerate docstring before any run): the
`guide/studies.md` rule. A red calibration row is finite-sample only when its 99% SE-ratio
interval contains 1, its coverage interval contains 0.95 and the diagnosis finds no defect; it
then goes to `reporting` with an owner. A red `type_i_error` or `power` cell, or a red positive
bias row, is a defect suspect: the power and the truths are exact-law numbers. A control that
does not fail is a red of the study, and the claim of the cell it guards is withheld until the
control is repaired under a fresh declaration. No replicate count, law, learner, margin or seed
moves after a verdict.

**Budget** (single-thread seconds per fit are provisional, from the shipped 0.30 s of
`assess_score_2k` plus the fluctuation; the pilot measures them):

| item | fits | s/fit | CPU-h |
| --- | --- | --- | --- |
| `paired_2k`, `paired_trial_2k`, `paired_cont_2k`, `equal_cont_2k` | 16,000 | 0.30 to 0.35 | 1.5 |
| `single_crr_2k`, `paired_crr_2k` | 8,000 | 0.45 to 0.50 | 1.1 |
| `power_cont_2k` | 1,000 | 0.35 | 0.1 |
| `paired_dr_4k`, `paired_crr_dr_4k` | 2,000 | 0.55 to 0.75 | 0.4 |
| primary | 2,000 | 0.35 | 0.2 |
| pilot | 4,800 | 0.4 | 0.5 |
| **total** | | | **3.8** |

About 1 hour of wall time on the 4-core cloud runner; budget 8 CPU-hours (twice the estimate).

### 5.2 Regenerating `assess_score_2k` of `conditional-projection`

The group calls `assess_score` (`tests/studies/conditional_projection.py:889-890`) and its three
cells (`docs/technical-reference/method-evidence/conditional-projection.md:89-91`) measure the
one-step, which this PR replaces. The fix and the regeneration land in the same PR.

**Route: a targeted rerun** of that group's 4,800 replications (testing-strategy "Targeted
reruns"), every other group and the primary inherited. Its conditions hold: the affected keys are
identified from code before fitting (only the `assess` law reaches `score_assessment`,
`conditional_projection.py:889-890, 914-915`); the design is fixed (law, learner, $n$, $R$, seeds,
margins and reading are unchanged, and the study module does not change, because the primary
score keeps its estimate names); the unchanged-path condition holds because `_pseudo_outcomes`,
the projection TMLE and every other group's code stay byte-identical (3.2); the runner matches
the recorded stack (Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, scikit-learn 1.9.1,
`tests/canonical/conditional_projection/run.log`). The manifest follows "Targeted regeneration
record" in `docs/development/method-benchmarking.md`, and an independent review checks the reuse
boundary. Cost 4,800 x 0.35 s = 0.5 CPU-hours.

**Fallback: the full declared run** when the recorded stack cannot be reproduced or the review
rejects the reuse boundary: about 51 CPU-hours (`weighted_sl_2k` alone is 3,600 x 43.8 s =
43.8 CPU-hours), a local-queue item.

The declared red-cell reading of `tests/canonical/conditional_projection/regenerate.py` applies
unchanged. The declaration's pilot ratio for this group was read on the one-step; the design
review confirms that $R=4{,}800$ still passes with probability at least 0.90 at the TMLE's ratio
from the `score-assessment` pilot on the same law and learner (`paired_2k`'s single rows).

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/conditional-effects.md` | "What this solves" table row of the external score (`:17`): TMLE, paired row. "Remainders" (`:108-123`): the score paragraph of 2.6. "External scores" (`:205-230`): rewritten for the TMLE, the paired risk and its two scales, the arm-specific log-ratio weights, the KL reading, the one-step's role, the in-sample and out-of-fold limits, the selection caveat. "Weights, clusters and missing outcomes" (`:358-364`): the assessment inherits them, with the few-cluster rule. "Refusals" (`:394-420`): the new rows. "Status and evidence" (`:422-476`): the `score-assessment` study, the measured-configuration table, and the sentence that the external-score check reads experimental (`:440`) |
| `docs/technical-reference/method-evidence/score-assessment.md` | new, from the registered results |
| `docs/technical-reference/method-evidence/conditional-projection.md` | rows `:89-91` from the regenerated artifacts; the limitation at `:216`; the manifest and run-log links |
| `docs/technical-reference/method-evidence/validation-grid.md` | a `score-assessment` row; the conditional-projection row's "the score check on one scale" (`:82`) |
| `docs/technical-reference/index.md` | row `:35` (external-score check), and a row for the paired comparison |
| `docs/technical-reference/evidence.md` | a section "Assessment and comparison of external scores", on the pattern of "Targeting curves of a priority score" (`:552-564`), listing T1 to T16 and the study |
| `docs/technical-reference/natural-extension-verdicts.md` | row (au), section 2.7, verdict "shipped", owning row the "External scores" section |
| `docs/user-guide/conditional-effects.md` | "Check a score fitted elsewhere" (`:192-215`): a `compare=` example and paragraph (what the paired number means, its sign, that both scores must come from other data, that the interval is for one pair named in advance), and the status label |
| `docs/references.md` | the arXiv:2402.01972v2 entry (`:2652-2662`): `assess_score` estimates the risk at a fixed function and the paired difference by TMLE; no new source |
| `docs/roadmap.md` | a new section `### X97. CATE model comparison and selection by efficient risk` under "Detailed implementation contracts", after X92, with a parts table: (B) the paired risk comparison and the TMLE conversion, state "shipped" with the study result; (C) cross-validated selection by the one-step or EP risk, state "pending the source read; may be dropped". A milestone-table row: "after beta \| CATE model comparison by efficient risk \| preprint support read first-hand (Theorem 1) and linearity for part B; part C pending source read \| the shipped `assess_score` and pooled fluctuation \| X97". A Red-cell owners row only if a cell ends red |
| red-cell ledger | only if a cell ends red |

Then the documentation procedure: `python -m tests.prose`, judge every finding,
`python -m tests.prose --update`, record `accepted: <reason>` for each retained finding in
`tests/prose-report.md`, and `nox -s docs` before handoff. Grep `docs/` and `tests/` for
`assess_score`, `one-step`, `ScoreAssessment` and "external score" and update every hit the change
makes false.

## 7. Order of work

1. `_pooled_targeting.py` and the result-neutral `targeting_curves` refactor; T15 green.
2. The TMLE `score_assessment`, `compare=`, the refusals, the two defect fixes, the support
   table pointing at the planned cells, the summary.
3. Tests T1 to T16; fast suite (`pytest -q -n auto --dist loadgroup`).
4. Study declaration, pilot, design test with computed numbers; design review
   (`guide/step-prompts.md` section 7); fix findings; smoke with two replicates per group.
5. Push the branch; runner brief(s) for the `score-assessment` declared run and the
   `assess_score_2k` targeted rerun (or the fallback full run on the local queue).
6. Read the gates, route any red cell, register the study, commit artifacts, finalize T14 against
   the committed `properties.csv`.
7. Docs, roadmap, prose ledger, `nox -s docs`, fast suite; PR.

Steps 4 to 6 need step 2 merged into the PR branch at a pushed commit (the run guard needs a
clean tree at a pushed HEAD). The targeted rerun and the new study are independent and can run
together.

## 8. Open questions

1. **More than two scores (a fixed-dimension stack with a simultaneous band) in B?** It
   qualifies as a natural extension. Recommendation: **not in B**; refuse it with the text of
   section 1 under roadmap X97. Part C asks how to choose among K candidates and whether any source
   gives inference after the choice (brief question 4); a K-score report would invite exactly that
   selection, so its claims should be written once, after C's sources land.
2. **Targeted rerun or full rerun of `conditional-projection`?** Recommendation: targeted rerun
   of `assess_score_2k` (5.2), with the full run as the fallback.
3. **Expose the initial one-step on the result?** Recommendation: no; a private helper serves the
   identity tests and the study column.
4. **Result shape.** Recommendation: one `ScoreAssessment` with `compare`, `compared` and the
   paired row in `estimates`, as `TargetingCurve` holds both scores; `to_frame()` gains a `score`
   column.
5. **Should `targeting_curve` also refuse a fold targeting scheme and `cv_evaluation`?**
   `targeting_fit` reads only `fit.nuisance`, the bounds, the targeting spec and `cross_fit`
   (`targeting_curves.py:964-967, 1138, 1181-1182`), so it silently replaces those settings with its pooled
   fluctuation. Recommendation: yes, in this PR, with the same text; a refusal moves no estimate,
   so no study regenerates.
6. **One-sided test ("$s_1$ beats $s_2$")?** Recommendation: no; the two-sided Wald interval and
   p-value, as the rest of the library.
7. **Roadmap priority of X97.** Recommendation: tier 1b after X92, because it extends the same
   external-score tools; Eric decides.

## 9. Part C: dropped

Part C, cross-validated selection of the CATE final-stage learner by the one-step (DR) or EP risk,
is dropped (Eric, 2026-11-11 23:48Z, after the source read in `rows/X97/sources.md`). The only
theorem with an estimated nuisance in the loss is van der Laan and Dudoit (2003), UC Berkeley
Div. Biostat. WP 130, Theorems 1 and 2: unpublished, not worked out for the CATE pseudo-outcome
loss, benchmarked against the oracle at training size, and with no interval. Nothing covers the EP
risk. In Mahajan et al. (ICLR 2024) the best DR or TMLE selector is still about 56% above the best
candidate's PEHE on ACIC 2016. X97 ships part B alone. The multi-score refusal text in section 1
names no follow-up row.
