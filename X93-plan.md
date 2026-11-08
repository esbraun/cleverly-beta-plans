# X93 plan: smooth dose-response curve for a continuous treatment (rev 2, 2026-11-08)

Row: TRACKER row 42. Owner: cloud thread "Add smooth dose-response curves".
Decision (Eric, 2026-11-07 03:34Z): the estimator is the TMLE approach, the CV-TMLE line of
Bibaut and van der Laan (arXiv:1706.07408). Kennedy, Ma, McHugh and Small (2017) and npcausal
`ctseff` enter only as a comparator (TMLE-first rule, AGENT-BRIEF.md).

Sources: X93-sources.md (plans #505, first-hand: Bibaut and van der Laan v2 with LaTeX, "4b";
Díaz and van der Laan 2013 JCI; Neugebauer and van der Laan WP 134, 2003) and X92-sources.md
sections 3 and 4 (Kennedy et al.). Chapter 25 of *Targeted Learning in Data Science* is unread
(purchase or institutional login only). **[derivation]** marks this plan's own reasoning.
Rev 1 review: X93-plan-review.md (approve with changes; findings 1 to 12 are addressed below and
listed in section 10).

## 1. The open theory, settled

| claim | status | why |
| --- | --- | --- |
| point estimate and interval for the **kernel-smoothed curve** $\theta_h(a_0)$ at a declared bandwidth $h$ and dose $a_0$ | ships | route: **established method**. For fixed $h$ the parameter is pathwise differentiable. Neugebauer and van der Laan (WP 134, Sec 2.3, p 6) name exactly this kind of parameter, "$E_{F_X}[\sum_{\bar a} m^*(\bar a, V)\lambda(\bar a, V)]$, where λ can be defined as $\frac1h K(\frac{v - v_0}{h})$", and the projection $\beta_{m,\lambda}$ with weight λ ("causal kernel smoother", Sec 2.1 eq (1)); 4b gives the canonical gradient of $\Psi_{a_0,\delta}$ under known $g$ (Sec 1.3, p 5). The CV-TMLE theory is Zheng and van der Laan (2011, WP 273, Theorems 1 and 2), already cited in `cv-tmle.md`. Two written steps carry it to this package: the sum over regimes becomes an integral over doses, as the shipped continuous-dose MSM already does, and the canonical gradient under an estimated $g$ (section 3.1 **[derivation]**, with its own witness, check C1c) |
| a simultaneous band over a declared finite set of doses **and** bandwidths | ships | a fixed-dimension stack (Eligibility standard step) with the shipped multiplier band |
| reading the band at a bandwidth chosen after seeing the data | ships, through the band only | the band covers every declared pair at once, so it covers $\theta_{\hat h}(a_0)$ for any data-dependent $\hat h$ in the set, by inclusion of events (review finding 13). A pointwise interval at a chosen $\hat h$ has no such guarantee, and the result and docs say so |
| a bandwidth selector | not in X93 | review finding 5: the guarantee above needs no selector, and the obvious criterion (Kennedy et al.'s LOOCV on a pseudo-outcome) has no analogue for this estimand. X93 ships the comparison across declared bandwidths |
| an interval for the **unsmoothed** curve $\theta(a_0)$ | refused, new future-investigation row **F39** | see below |
| a band over the continuum of doses | refused, part of F39 | growing target dimension (Eligibility failing example); Kennedy et al. App 8 leave weak convergence to future work |

**What F39 records** (from X93-sources.md section 1):

- With an **estimated** $g$, no result exists. 4b's Example 3, Section 5.3 and Corollary 4 hold
  $g_0$ known, where "$\Psi_{a_0, \delta}$ is linear in $P$ and thus the remainder term $R_\delta$
  ... is zero" (p 24). The Discussion defers the unknown mechanism to "a forthcoming article"
  (p 32). The remainder conditions A3, A5, A7, A8 and A10 become rate conditions on a product that
  nobody has verified. Missing-argument kind: adaptive-optimum inference.
- 4b's CV-TMLE (Theorem 3, p 20) rests on A9 and A12, of which the authors write "we conjecture
  that assumptions A9 and A12 hold in the case where the approximating family is obtained by kernel
  smoothing" (p 20). Its hypotheses are also inconsistent: it cites "lemma 1, i.e. A1 through A4"
  while Lemma 1 assumes A1 through A5, and its proof reuses Theorem 1's remainder argument, which
  used A7, not A10. Section 4 never defines how $\hat\delta_n$ is chosen for the CV-TMLE.
- With a **known** $g_0$ (a randomized dose trial), 4b's Theorem 1 one-step is published:
  Corollary 4 verifies A2 to A8 for the dose example, under positivity and a uniform rate for
  $\hat{\bar Q}$, and A1 (a power law in δ for the bias and the variance) is assumed. That
  estimator is excluded by the TMLE-first rule, as a non-TMLE primary estimator, not by missing
  theory. Its simulations show coverage near 1.00, consistent with the conservative interval CI'
  (Theorem 2, "coverage ... converges to one"), not calibrated 95% intervals (X93-sources 1.6).
- Díaz and van der Laan (2013) give a CV-TMLE of the **risk** of candidate curve estimators and an
  oracle selector. They give no interval for the curve, and they say an aggressively estimated $g$
  "will usually" break their condition (4) (Sec 3.1, p 180). Nothing there supplies the unsmoothed
  claim.
- Chapter 25 is unread. F39 names it as the first source to read if access appears.

What the user gets: the smoothed curve with honest intervals and a band, the smoothing bias stated
in plain words (it is $O(h^2)$ where the curve is twice differentiable, so prefer a narrower
bandwidth when the data support it), and one figure comparing bandwidths. Kennedy et al. make the
same kind of claim for their own interval (X92-sources 3.2: it covers their smoothed curve, not
$\theta(a)$).

## 2. Estimand

Data $O = (W, A, Y)$, $A$ continuous. The user **declares**, without reading the data:

- a dose interval $D = [a_\mathrm{lo}, a_\mathrm{hi}]$;
- evaluation doses $a_{0,1} < \dots < a_{0,J}$ in $D$;
- bandwidths $h_1 < \dots < h_L$, each $> 0$;
- a kernel $K$ from a closed set: `"epanechnikov"` (default), `"triweight"`, `"uniform"`.

For each pair $(h, a_0)$ the **local-linear equivalent kernel under Lebesgue measure on $D$** is

$$
w_{h,a_0}(a) = e_1^\top M_{h,a_0}^{-1} \, g_{h,a_0}(a) \, K_h(a - a_0) \, 1\{a \in D\}, \quad
g_{h,a_0}(a) = \bigl(1, (a - a_0)/h\bigr)^\top, \quad
M_{h,a_0} = \int_D g_{h,a_0} g_{h,a_0}^\top K_h(a - a_0) \, da,
$$

with $K_h(u) = K(u/h)/h$, and the target is

$$
\theta_{h}(a_0) = \int_D w_{h,a_0}(a) \, \theta(a) \, da, \qquad \theta(a) = E_P\{\bar Q(a, W)\}.
$$

Facts (review finding 14 confirmed them; each gets a test in C4):

- $w$ depends on $(K, h, a_0, D)$ only, so $\theta_h$ is a known linear functional of $\theta$.
- $\int_D w = 1$ and $\int_D w(a)(a - a_0)\,da = 0$, so $\theta_h(a_0) = \theta(a_0)$ wherever
  $\theta$ is linear on the support of $w$, at interior and boundary doses.
- Interior (kernel support inside $D$), symmetric $K$: $w = K_h(\cdot - a_0) \ge 0$, which is 4b's
  $\Psi_{a_0,h}$ (Sec 1.3, p 5).
- At a boundary $w$ is **signed**. For Epanechnikov at $a_0 = a_\mathrm{lo}$: $\min w \approx
  -0.92/h$, $\int |w| \approx 1.57$, and $\int w^2$ is about 7.5 times its interior value (review
  finding 8, numeric). The boundary estimate is therefore not a convex combination of the curve,
  and its variance is much larger.
- Where $\theta$ is $C^2$: $|\theta_h(a_0) - \theta(a_0)| \le \tfrac12 \sup|\theta''|
  \int |w(a)|(a - a_0)^2 da \le \tfrac12 \sup|\theta''| \, h^2 \int|w|$, which is $O(h^2)$
  uniformly in $a_0 \in D$ because $\int |w| \le 1.57$ for Epanechnikov (review finding 14).

**D is a declaration**, with the contract of `MSM.doses`: part of the estimand, chosen without the
data. A $D$ set from sample quantiles of $A$ moves the target by $O_P(n^{-1/2})$ at boundary pairs
and the reported curve omits that term (review finding 9), for the reason `MSM` refuses an
estimated design or weight. The docs say so, and `DoseResponse` never reads $A$.

**Why Lebesgue measure.** Kennedy et al.'s smoothed curve weights by the marginal dose density
$\varpi$, a functional of $P$ whose influence function adds a term for $\hat\varpi$. Lebesgue weights
are known, equal 4b's parameter in the interior, and are the measure the shipped continuous MSM
uses. The plain kernel average is biased at order $h$ at the edges (C4 mutation).

**Identification.** Consistency, conditional exchangeability, and positivity: $g_0(a \mid W) \ge
c > 0$ for every $a$ in the union of the supports of the declared weights, almost surely.

## 3. Influence function, remainder, estimator

### 3.1 Influence function

$$
D_{h,a_0}(P)(O) = \frac{w_{h,a_0}(A)}{g(A \mid W)} \{Y - \bar Q(A, W)\}
+ \int_D w_{h,a_0}(a) \bar Q(a, W) \, da - \theta_h(a_0).
$$

4b gives this form under known $g$ (Sec 1.3, p 5; its PDF prints $\bar Q(a, W)$ in the first term,
a typo for $\bar Q(A, W)$, X93-sources 1.1). It is the canonical gradient in the nonparametric
model with $g$ unknown **[derivation]**: $\theta_h$ depends on $P$ only through $(P_W, \bar Q)$, so
its pathwise derivative along every score of $g(\cdot \mid W)$ is zero; $D$ is a gradient along the
scores of $P_W$ and of $Y \mid A, W$ (4b, known $g$); so $D$ is a gradient in the full
nonparametric model, where the gradient is unique, provided $w/g_0 \in L_2(P_0)$, which positivity
gives. It is also Neugebauer and van der Laan's DR estimating function (WP 134, Sec 3.4.1, p 12) for
a point treatment with the sum replaced by $\int da$, normalised by its derivative, which for the
equivalent kernel is $1$. Check C1c tests the zero derivative along $g$-scores.

Variance: 4b states $\operatorname{Var} D_\delta \sim C\delta^{-1}$ (p 5, "One can readily show").
The plan uses it as the scale of the pair's standard error, about $(nh)^{-1/2}$, larger at the edges
by the factor in section 2.

### 3.2 Remainder

$$
\theta_h(P) - \theta_h(P_0) + P_0 D_{h,a_0}(P)
= E_0 \int_D w_{h,a_0}(a) \frac{g(a \mid W) - g_0(a \mid W)}{g(a \mid W)}
\{\bar Q(a, W) - \bar Q_0(a, W)\} \, da,
$$

exact, sign confirmed independently (review finding 15; X93-sources 1.5 gives the same form
**[derivation]**). It needs $g > 0$ where $w \ne 0$. **Linear-remainder audit:** no regression or
mechanism is fitted on an estimated index, so the pattern does not apply; the binned density's
quantile edges are a discretisation, not an index regression.

Conditions, stated in both forms in `dose-response.md`:

- asymptotic, fixed $h$: the remainder is $o_P(n^{-1/2})$, which holds when the product of the
  $L_2$ rates of $\hat g$ and $\hat{\bar Q}$ over the kernel's support is $o_P(n^{-1/2})$ and
  $1/\hat g$ is bounded there;
- finite-sample honesty: the remainder must be small **relative to the pair's own standard error**,
  about $(nh)^{-1/2}$, the form of Kennedy et al.'s condition (f). A narrow bandwidth asks for
  better nuisances, not worse.

With **one nuisance inconsistent**, the remainder is first order unless the consistent one is known
or a correct parametric MLE (the package's own `dr-tmle/index.md` says so). The estimate stays
consistent, but the influence-curve interval is not claimed. The docs say the interval needs both
nuisances consistent at the product rate.

### 3.3 Estimator: CV-TMLE

1. Cross-fit $\bar Q$ and $g$ over $V$ folds (default $V = 5$). $g$ is the package's conditional
   density (pooled-hazard binned density, `density_bins=`); $\bar Q$ any outcome learner with the
   dose as a feature.
2. **One pooled one-dimensional fluctuation per pair** (review finding 6), over all rows, with the
   out-of-fold clever covariate $H_{lj}(A, W) = w_{h_l, a_{0,j}}(A) / \hat g(A \mid W)$. A bounded
   outcome uses the logistic submodel on the scaled outcome; an unbounded one the linear submodel,
   as the shipped point TMLE does. Each pair is then its own CV-TMLE, which is the pooled form of
   `cv-tmle.md` and of 4b Section 4 ("one ε pooled over the splits", X93-sources 1.4). The joint
   covariance and the band come from the stacked per-pair influence curves (fixed-dimension stack).
   `targeting="one_step"` (the shipped universal path, `fluctuation/one_step.py`) is accepted as an
   option. A joint $J \times L$ fluctuation is not offered.
3. The submodel is one function of $(a, W)$: $\text{logit}\,\bar Q^*_{lj}(a, W) =
   \text{logit}\,\bar Q(a, W) + \varepsilon_{lj} H_{lj}(a, W)$ with $\hat g$ at every $a$. The
   plug-in reads it at quadrature nodes, so the score equation $P_n D(\hat P^*) = 0$ holds exactly
   once the fluctuation is solved (review finding 16), as in the continuous-MSM branch of
   `build_submodel`. Each pair has its own updated regression; nothing is shared between pairs
   except the initial fits.
4. Plug-in: $\hat\theta_h(a_0) = n^{-1} \sum_i \int_D w_{h,a_0}(a) \bar Q^*_{lj}(a, W_i) da$ by the
   composite rule of section 3.5.
5. Inference: per-pair Wald interval from the cross-fitted influence curves; the joint covariance
   from the stacked curves; the band from `cleverly.inference.multiplier.simultaneous_bands` over
   the declared set (studentized max-t, which tolerates the near-collinear curves of neighbouring
   bandwidths).

Range: in the interior ($w \ge 0$) the estimate lies in the outcome's range. At a boundary the
signed weight can take it outside even though every $\bar Q^*$ is in range; the docs say so
(review finding 8).

### 3.4 Relation to the shipped continuous-dose MSM

For one pair, $\theta_h(a_0)$ is the intercept of the identity-link continuous MSM with design
$(1, (a - a_0)/h)$ and known weight $K_h(a - a_0)$ over a grid spanning $D$, and its influence
curve is the MSM intercept curve (review finding 4 checked the algebra). The **targeted** estimates
differ by $o_P(n^{-1/2})$, because the MSM fluctuates in two dimensions. Check C3 therefore
compares the untargeted plug-in and the influence curve at fixed nuisances, on a grid containing
$a_0 \pm h$ and $D$'s endpoints. The shipped MSM has no registered study and only a linear-truth
test, so C3 is a cross-check; C1 is the oracle. The new code does not route through `MSM`, whose
single shared weight would need one fit per pair.

### 3.5 Quadrature and memory

- **Composite rule** (review finding 7). One global partition of $D$ whose break points are the
  density's bin edges inside $D$, every $a_0 \pm h$ inside $D$, and $D$'s endpoints, with a
  $q$-node Gauss-Legendre rule on each piece (default $q = 4$). The weight is a polynomial on each
  piece and $1/\hat g$ is constant there, so the only integration error is that of $\bar Q$ and of
  the logistic map. The nodes are shared by all pairs.
- **Doubling diagnostic.** The fit recomputes with $2q$ and records the largest change relative to
  each pair's SE. It warns when that exceeds 0.05, and the fast test C5 checks it.
- **Memory.** Predictions are stored, not designs: the fit builds counterfactual designs in chunks
  of nodes, predicts, and keeps an $(n, \text{nodes})$ array for $\bar Q$ and for $\hat g$. A
  preflight, in the style of `_refuse_unaffordable` in `learners/density.py`, refuses with the
  estimated bytes before any learner fits when that exceeds the declared budget.

## 4. API

```python
from cleverly import DoseResponse
from cleverly.estimators import TMLE

curve = DoseResponse(
    doses=np.linspace(0.5, 4.5, 9),
    bandwidths=(0.5, 0.8, 1.2),
    support=(0.0, 5.0),
)
res = TMLE(dose_response=curve, outcome_learner=..., treatment_learner=...).fit(
    frame, outcome="Y", treatment="A", covariates=covs, treatment_kind="continuous"
)
res.dose_response_frame()     # dose, bandwidth, estimate, se, lower, upper, band_lower, band_upper, support columns
cleverly.plotting.curve(res)  # one line per bandwidth, the band as a ribbon
```

- Parameter names `dose_response[h=<h>,a=<a>]` with a fixed `%.10g` format; a declaration test
  checks that no two declared values collide after formatting (review 12f).
- `DoseResponse` validates: $D$ finite with $a_\mathrm{lo} < a_\mathrm{hi}$; every dose in $D$;
  bandwidths positive and distinct; at most 200 pairs; the kernel in the closed set. It has no
  data-dependent default. `DoseResponse.spanning(support, n_doses, fractions=(0.1, 0.15, 0.2,
  0.3))` builds doses and bandwidths from $D$ alone; S1's smallest-bandwidth tail cell justifies the
  smallest fraction (review finding 10).
- The doc string, the summary and the frame name the target as the smoothed curve and say that a
  pointwise interval at a bandwidth chosen after seeing the results is not adjusted for the choice,
  while the band is.
- `dose_response=` refuses beside `msm=`, `interventions=`, `policies=`, and on a non-continuous
  treatment.
- The fit refuses, naming the failing doses, when the fitted density is zero at an observed dose or
  node where a weight is positive (the continuous-MSM rule). The binned density is zero outside the
  sample's dose range (`bin_edges`, `density_at`), so the user docs say that $D$ must lie inside the
  observed dose range, and the refusal says the same (review finding 2).

### Support report (review finding 10)

Per pair: the rows with $w(A_i) \ne 0$; the Kish effective size $(\sum |H_i|)^2 / \sum H_i^2$; the
smallest $\hat g$ over observed doses and nodes in the support; the largest $|H|$. A pair below a
declared floor (default: Kish size below 50) is labelled through `_support_rows` (the
experimental-standard rows) and the summary warns. `diagnostics.support()` dispatches to a new
dose-response support question, replacing the "no implemented dose-grid support diagnostic" note
in `assessment.py`.

### Compositions

| composition | X93 | reason |
| --- | --- | --- |
| cross-fitted and in-sample fits | both | cross-fit is the default |
| baseline strata | **yes** | a finite partition (Eligibility standard step); the continuous MSM already stratifies (`test_stratified_continuous_msm_exact.py`) (review 12b) |
| observation weights, clusters | as the continuous MSM supports them; the implementation lists the exact set from `msm.py` and the fit-time refusals, and each one either works with a test or refuses by name | weights enter the empirical measure; a cluster as the unit is a standard step |
| missing outcome, intermediate | refused, `implementation_gap`, roadmap X10 | the second mechanism must be evaluated at the nodes, the continuous-MSM gap |
| sensitivity, simulated confounding, the X82 assessments | refused by name, `implementation_gap`, listed in the contract | each needs a representer on a continuous dose |
| `CausalStudy` | yes | a dose-response estimand declaration and its refusal wiring in `study.py`, beside `MSMProjection` (review 12e) |

## 5. New code

| piece | where |
| --- | --- |
| `DoseResponse`, equivalent-kernel weights, composite quadrature | new `src/cleverly/dose_response.py` |
| the axis in the nuisance fit: $\bar Q$ and $\hat g$ at the nodes, chunked, with the memory preflight | `estimators/_nuisance.py`, beside the continuous-MSM branch |
| per-pair submodel builder | `estimators/targeting.py`, beside the continuous-MSM branch of `build_submodel` |
| plug-in, influence curves, band | the new module and `inference/` |
| result frame, support report, serialization | `estimators/base.py`, `serialize.py`, `assessment.py`, `_support_rows.py` |
| `CausalStudy` estimand | `study.py` |
| plot | `plotting/_curves.py`: a dose-response branch of `curve` |
| docs | `docs/technical-reference/dose-response.md` (statistician), a user-guide section and one example notebook (data scientist), roadmap (X93 leaves; F39 enters), refusal table, references (4b, Díaz and van der Laan 2013, Neugebauer and van der Laan WP 134), evidence grid row |

## 6. Checks (fast tier)

| id | check | what it would catch |
| --- | --- | --- |
| C1 | **smooth-score pathwise derivative** on an exact law (review finding 1): $W$ with 3 levels, $A \mid W$ with a known piecewise-polynomial density whose support is wider than $D$, nonlinear $\bar Q$. For bounded mean-zero scores $s$, $\frac{d}{d\epsilon}\theta_h(P_\epsilon)\vert_0 = E_P[D_{h,a_0} s]$ by exact quadrature (complex step), at interior and boundary doses, in three families: (a) $s(Y \mid A, W)$, which loads the clever covariate, its $1/g$ and its value at $A$; (b) $s(W)$, which loads the integral term; (c) $s(A \mid W)$, where both sides must be **zero** | a wrong clever covariate or plug-in term; the canonical-gradient claim |
| C2 | exact remainder: wrong $g$ and wrong $\bar Q$ together give the section 3.2 product (nonzero), and zero when either is correct | a sign or a missing factor |
| C3 | at fixed nuisances, the untargeted plug-in and the influence curve equal the continuous-MSM intercept and its curve, to quadrature tolerance, on a grid containing $a_0 \pm h$ and $D$'s endpoints | an implementation error, against a second code path |
| C4 | equivalent-kernel identities at interior and boundary doses: $\int w = 1$, $\int w(a)(a - a_0) = 0$, $w \ge 0$ in the interior, $\min w < 0$ at the boundary; the plain kernel fails the second (mutation control); the uniform kernel's break points at $a_0 \pm h$ | a boundary weight error |
| C5 | quadrature: the composite rule is exact for a piecewise-polynomial integrand with breaks at the declared points; the doubling diagnostic stays below tolerance on a nonlinear truth; a rule that ignores the bin edges fails | an integration error |
| C6 | every pair's score is solved to `tol`, including the smallest-$h$ pair and a 200-pair declaration | an unsolved pair |
| C7 | mutation controls, each must fail C1 or C2: drop $1/g$; evaluate $g$ at $a_0$ instead of $A$; omit the integral term; the plain kernel at a boundary dose | terms that vanish at the truth |
| C8 | declaration: $w$ is a function of $(K, h, a_0, D)$ only and the fit never reads $A$ to build it; parameter names do not collide; positivity and composition refusals raise before any learner fits; the memory preflight refuses | silent extrapolation; a data-chosen weight |
| C9 | save, load, `CausalStudy` round trip; strata reproduce the per-stratum fits | serialization; the partition |
| C10 | support report values on a fixed small fit | the diagnostic |

## 7. Studies

Design review (Opus medium) before any run. Runs go to a Sonnet runner thread from a mechanical
brief. The design below is the starting point for that review; its sizes are computed in the
design test before the declaration commit.

**S1, Python property study (gates the merge).**

- Law. $W \in \mathbb{R}^3$. $A \mid W$ location-scale on $\mathbb{R}$ (or a support wider than
  $D$, such as $[-1, 6]$) with mean nonlinear in $W$, so an estimated $g$ matters, and $g_0 \ge c$
  on $D = [0, 5]$ (review finding 2). $\bar Q(a, W)$ nonlinear in $a$, with curvature at an
  interior dose and near an edge. Binary or bounded $Y$, so the logistic submodel runs.
- Truth. $\theta_h(a_0)$ by quadrature over a large Monte Carlo $W$ sample whose Monte Carlo SE is
  below 1/20 of the smallest cell's SE (review 11).
- Pairs. Doses: interior, curvature, and one within $h$ of each edge, plus one tail dose. Three
  bandwidths, the smallest at `spanning`'s smallest fraction.
- Learners, declared: $\bar Q$ a shallow regularized booster with the dose as a feature; $g$ a
  pooled-hazard density with a shallow regularized booster or a degree-2 logistic hazard (never a
  bare `HistGradientBoostingClassifier` below 10k rows, AGENT-BRIEF "Coverage readings").
- Sizes: $n \in \{1{,}000, 4{,}000, 16{,}000\}$, or 8,000 at the top if the memory check at
  16,000 with the declared bin count exceeds 4 GB.

| cell | measures | gate |
| --- | --- | --- |
| correct nuisances (flexible learners) | pointwise coverage of $\theta_h(a_0)$, SE ratio, band coverage | pass rules of the SE-ratio and coverage gates, R sized for family-wise pass ≥ 0.95 |
| band control: `pointwise_joint_control` | joint coverage of the unadjusted pointwise intervals over the family | must fall below 0.95, power computed from the family's correlation (`default-simultaneous-bands.md`) |
| smallest bandwidth at the smallest $n$, tail dose | coverage and SE ratio at the worst normal approximation the defaults allow | gated as above; failing it moves the default smallest fraction or the support floor, not the gate |
| $\bar Q$ misspecified, $g$ flexible | bias across the three sizes | bias shrinks with $n$; coverage `reporting` only (review finding 3) |
| $g$ misspecified (marginal density, ignores $W$), $\bar Q$ flexible | the same | the same |
| both misspecified | bias | stays away from zero; exact-law bias from the 3.2 product, sized by the power-cell rule |
| claim-boundary control: the pointwise interval read for the unsmoothed $\theta(a_0)$ at the curvature dose | coverage | expected coverage $\Phi(1.96 - b/\mathrm{SE}) - \Phi(-1.96 - b/\mathrm{SE})$, $b = \theta_h - \theta$, computed before the run at the widest $h$ and at a bandwidth a user would pick from the comparison figure; must under-cover |
| refusal rate | refusals per cell | recorded; a cell never conditions on non-refusal silently |

Each control has its own cells and seed stream. Replications follow the calibration-cell rule
(about 25 SE-ratio rows, so R well above 2,400 for a family-wise pass of 0.95; computed, not
cut to a smoke budget). Budget comes from a smoke run on cheap cells after the design review. A
selection demonstration (reading the band at a data-chosen $\hat h$) is not a cell: it is implied by
the band cell and cannot fail on its own (review finding 11).

**S2, R comparator (non-blocking).** npcausal `ctseff` (code readable in the cloud through
raw.githubusercontent.com; runs local) at a law where $\theta$ is linear on each kernel's support,
so both smoothed curves equal $\theta(a_0)$. One pinned bandwidth per run, the matched kernel, the
npcausal revision recorded. A related comparison of target recovery, not of the smoothing measure.
Queued locally, `pending (not blocking)`. Until it lands, docs label the evidence as Python property
evidence with the comparator run pending.

## 8. PR plan

One cleverly-tmle PR, opened only after S1 passes and its results are committed: code, checks C1
to C10, docs, notebook, S1 study and artifacts, roadmap edits (X93 leaves, F39 enters). Plans PRs:
this plan, reviews, the runner brief, TRACKER updates. Implementation is complicated, so it stays
on Opus; mechanical parts (docs tables, refusal wiring) may go to a Sonnet worker.

## 9. Open items for the implementation

- The exact set of observation-weight and cluster compositions the continuous MSM accepts.
- Whether the binned density's outer edges should be allowed to reach $D$ (review finding 2,
  option b). X93 does not do this: it changes a shipped nuisance estimator, and the refusal plus the
  docs give the user a clear path.

## 10. Review findings and their resolution

| finding | resolution |
| --- | --- |
| 1 C1 point mass | C1 uses smooth scores in three families |
| 2 edge refusals | S1 law has support wider than $D$; docs and refusal state that $D$ lies inside the observed range; refusal rates recorded |
| 3 DR coverage | one-wrong cells gate bias shrinkage over three sizes, coverage `reporting`; both-wrong cell added |
| 4 C3 | compares untargeted plug-in and curve at fixed nuisances |
| 5 diagnostic | dropped; comparison figure and the band |
| 6 pooled fluctuation | one fluctuation per pair; `one_step` option |
| 7 quadrature, memory | composite rule on a global partition; chunked prediction and a preflight |
| 8 range claim | interior only; boundary signed weights and variance stated |
| 9 data-chosen D | D is a declaration; C8 declaration test |
| 10 support | per-pair support report, floor, assessment dispatch; relative rate condition |
| 11 study controls | band control, tail cell, computed claim-boundary coverage, declared learners, truth MC error, sizing; selection cell removed |
| 12a to 12g | variance cited as 4b's statement and used as a scale; strata in X93; route named; uniform-kernel breaks; `CausalStudy` wiring; name format; `ctseff` bandwidth pinned |
