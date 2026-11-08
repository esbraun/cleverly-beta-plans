# X93 plan: smooth dose-response curve for a continuous treatment (rev 1, 2026-11-08)

Row: TRACKER row 42. Owner: cloud thread "Add smooth dose-response curves".
Decision (Eric, 2026-11-07 03:34Z): the estimator is the TMLE approach, the CV-TMLE line of
Bibaut and van der Laan (arXiv:1706.07408). Kennedy, Ma, McHugh and Small (2017) and npcausal
`ctseff` enter only as a comparator (TMLE-first rule, AGENT-BRIEF.md).

Sources: X92-sources.md section 3 (Kennedy et al.) and section 4 (Bibaut and van der Laan, "4b";
the book chapter "4a" unread). X93-sources.md (pending, requested 2026-11-08 from the local
research thread) adds the verbatim A1 to A12 and Theorem 3 of 4b, Díaz and van der Laan (2013,
JCI), and the chapter if Eric has access. **[derivation]** marks this plan's own reasoning, which
the plan review must check. Locators below are from the X92-sources.md read; rev 2 replaces them
with X93-sources.md locators where they differ.

## 1. The open theory, settled

X92-sources.md section 4 flagged three gaps in the CV-TMLE line for the dose-response curve
$\theta(a_0) = E\{E(Y \mid A = a_0, W)\}$:

1. 4b's dose-response example assumes the treatment density $g_0$ is **known** (Ex 3, Sec 5.3).
2. 4b's CV-TMLE theorem (Theorem 3) rests on A9 and A12, which the authors **conjecture** hold for
   kernel smoothing and do not prove.
3. The chapter 4a, which may prove more, is paywalled and unread.

The repository's [Eligibility](docs/roadmap.md#eligibility) table already names "the mean outcome
when every unit takes one fixed value of a continuous treatment, in a nonparametric model" as an
example of new theory. A data-adaptive bandwidth that undersmooths toward $\theta(a_0)$ is also
"inference after a data-adaptive selection step", the table's first failing example.

**Verdict.** X93 splits the row into the claim the theory covers and the claim it does not.

| claim | status | why |
| --- | --- | --- |
| point estimate and interval for the **kernel-smoothed curve** $\theta_h(a_0)$ at a declared bandwidth $h$ and dose $a_0$ | ships | for fixed $h$ the parameter is pathwise differentiable (4b Sec 1.3, Ex 3). Its CV-TMLE is an ordinary CV-TMLE of a pathwise-differentiable parameter (Zheng and van der Laan 2011, WP 273, Theorems 1 and 2, already cited in `cv-tmle.md`). The parameter is a known-weight linear functional of the dose-response curve, the same shape as the shipped continuous-dose MSM (section 3.4) |
| a simultaneous band over a declared finite set of doses **and** bandwidths | ships | a fixed-dimension stack of the above (Eligibility standard step), with the shipped multiplier band |
| choosing a bandwidth from the declared set after seeing the data | ships, through the band only | the simultaneous band covers every member of the declared set at once, so it covers $\theta_{\hat h}(a_0)$ for any data-dependent $\hat h$ in the set, by inclusion of events **[derivation]**. A pointwise interval at a selected $\hat h$ carries no such guarantee, and the result says so |
| an interval for the **unsmoothed** curve $\theta(a_0)$ (4b's undersmoothed CV-TMLE with its adaptive bandwidth) | refused, new future-investigation row **F39** | (i) the Eligibility table lists it; (ii) 4b Theorem 3 rests on conjectured A9 and A12; (iii) 4b covers known $g_0$ only, and the package's fits estimate $g$; (iv) the adaptive bandwidth is a data-adaptive selection step. A comparator cannot lift a missing theorem (architecture invariant) |
| a band over the continuum of doses | refused, part of F39 | growing target dimension (Eligibility failing example); Kennedy et al. App 8 leave weak convergence to future work |

Rev 2 checks the verdict against the verbatim A9 and A12 in X93-sources.md. If the chapter turns
out to prove A9 and A12 for kernel smoothing **and** covers an estimated $g$, the plan review
decides whether the unsmoothed claim can move into X93; otherwise F39 stands.

What the user gets: the smoothed curve with honest intervals and a band, the bias of smoothing
stated in plain words (it is $O(h^2)$ where the curve is twice differentiable, and it is the
reason a narrow bandwidth is preferred when the data allow), and a bandwidth comparison drawn on
one figure. This is the claim Kennedy et al. also make for their own interval (X92-sources 3.2:
their Wald interval covers their smoothed $\theta_h(a)$, not $\theta(a)$), but with a targeted,
substitution estimator that stays in the outcome's range.

## 2. Estimand

Data $O = (W, A, Y)$, $A$ continuous. The user declares, without reading the data:

- a dose interval $D = [a_\mathrm{lo}, a_\mathrm{hi}]$;
- a finite set of evaluation doses $a_{0,1} < \dots < a_{0,J}$ in $D$;
- a finite set of bandwidths $h_1 < \dots < h_L$, each $> 0$;
- a kernel $K$ (default Epanechnikov, a symmetric density on $[-1, 1]$).

For each pair $(h, a_0)$ the **local-linear equivalent kernel under Lebesgue measure on $D$** is

$$
w_{h,a_0}(a) = e_1^\top M_{h,a_0}^{-1} \, g_{h,a_0}(a) \, K_h(a - a_0) \, 1\{a \in D\}, \quad
g_{h,a_0}(a) = \bigl(1, (a - a_0)/h\bigr)^\top, \quad
M_{h,a_0} = \int_D g_{h,a_0} g_{h,a_0}^\top K_h(a - a_0) \, da,
$$

with $K_h(u) = K(u/h)/h$. The target is

$$
\theta_{h}(a_0) = \int_D w_{h,a_0}(a) \, \theta(a) \, da, \qquad \theta(a) = E_P\{\bar Q(a, W)\}.
$$

Facts **[derivation]**, each to get a unit test:

- $w$ is a known function: it depends on $(K, h, a_0, D)$ only. So $\theta_h$ is a fixed linear
  functional of $\theta$ with known weights.
- $\int_D w = 1$ and $\int_D w(a)(a - a_0) da = 0$, so $\theta_h(a_0) = \theta(a_0)$ whenever
  $\theta$ is linear on the support of $w$, at interior **and** boundary doses. This is why the
  local-linear form is used rather than the plain kernel average, which is biased at $D$'s edges.
- In the interior (support of $K_h(\cdot - a_0)$ inside $D$) and with symmetric $K$, $M$ is
  diagonal and $w = K_h(\cdot - a_0)$: the estimand is 4b's $\Psi_{a_0,h}$ (Sec 1.3) exactly.
- Where $\theta$ is twice continuously differentiable, $\theta_h(a_0) - \theta(a_0) = O(h^2)$
  uniformly in $a_0 \in D$.
- $M$ is invertible whenever the support of $w$ has positive length, which holds for $h > 0$ and
  $a_0 \in D$.

**Why Lebesgue measure and not the marginal dose density.** Kennedy et al.'s $\theta_h$ is the
local-linear regression under the observed dose distribution $\varpi$, which is a functional of
$P$; its influence function carries a term for $\hat\varpi$ (X92-sources 3.2). Under Lebesgue
measure the weights are known, the parameter is 4b's, and the shipped continuous MSM already
integrates over doses with known weights. The two smoothed curves agree wherever $\theta$ is
linear on the kernel's support, which is what the comparator study uses (section 7).

**Identification.** Consistency, conditional exchangeability, and positivity: there is $c > 0$
with $g_0(a \mid W) \ge c$ for every $a$ in $\bigcup_{j,l} \operatorname{supp} w_{h_l, a_{0,j}}$,
almost surely. The fit checks the fitted density at the observed doses and at the quadrature
doses where a weight is positive, as the continuous MSM does (`build_submodel`), and refuses with
the failing doses named.

## 3. Influence function, remainder, estimator

### 3.1 Influence function

$$
D_{h,a_0}(P)(O) = \frac{w_{h,a_0}(A)}{g(A \mid W)} \{Y - \bar Q(A, W)\}
+ \int_D w_{h,a_0}(a) \bar Q(a, W) \, da - \theta_h(a_0).
$$

4b gives this form with $g_0$ known (Sec 1.3, Ex 3, with $w = K_{h,a_0}$). It is also the
canonical gradient in the nonparametric model **[derivation]**: the first term has mean zero given
$(A, W)$ and the second is a function of $W$, so $D$ is orthogonal to the tangent space of
$g$, and the known-$g$ and unknown-$g$ canonical gradients coincide. It is the identity-link
clever covariate of the shipped continuous MSM (`msm-projections.md`, "The algorithm as
implemented") with $h(a, V)\phi(a, V)$ replaced by $w(a)$. $\operatorname{Var} D \asymp h^{-1}$
(4b Sec 1.3), which the docs state as an effective sample size of about $nh$ near $a_0$.

### 3.2 Remainder

$$
\theta_h(P) - \theta_h(P_0) + P_0 D_{h,a_0}(P)
= E_0 \int_D w_{h,a_0}(a) \frac{g(a \mid W) - g_0(a \mid W)}{g(a \mid W)}
\{\bar Q(a, W) - \bar Q_0(a, W)\} \, da
$$

**[derivation]**, exact. It is a product of the density error and the outcome-regression error,
weighted by a known kernel, so it is zero when either nuisance is correct. **Linear-remainder
audit** (AGENT-BRIEF.md): no reduced regression or mechanism is fitted on an estimated index, so
the pattern does not apply. For fixed $h$ the CV-TMLE theorem needs this remainder to be
$o_P(n^{-1/2})$, which holds when the product of the local $L_2$ rates of $\hat g$ and $\hat{\bar
Q}$ over the kernel's support is $o_P(n^{-1/2})$, with $1/\hat g$ bounded there.

### 3.3 Estimator: CV-TMLE

1. Cross-fit $\bar Q$ and $g$ over $V$ folds (the package's fold machinery, default $V = 5$).
   $g$ is the package's conditional density (pooled-hazard binned density, `density_bins=`);
   $\bar Q$ any outcome learner with the dose as a feature.
2. One pooled fluctuation over all rows (the shipped CV-TMLE shape; `cv-tmle.md`, Zheng and van der
   Laan 2011). The submodel has one dimension per declared pair $(h_l, a_{0,j})$, with clever
   covariate $H_{lj}(A, W) = w_{h_l, a_{0,j}}(A) / \hat g(A \mid W)$, evaluated out of fold. A
   bounded outcome uses the logistic submodel on the scaled outcome and an unbounded one the
   linear submodel, as the shipped point TMLE does. It solves
   $P_n D_{h_l, a_{0,j}}(\hat P^*) = 0$ for every pair at once.
3. The updated regression is needed at quadrature doses for the plug-in, so the submodel is
   evaluated there: $\bar Q^*(a, W) = \bar Q(a, W) + \sum \varepsilon_{lj} H_{lj}(a, W)$ (or its
   logistic version), with $\hat g$ at the quadrature doses. This is what the continuous MSM
   already does.
4. Plug-in: $\hat\theta_h(a_0) = n^{-1} \sum_i \int_D w_{h,a_0}(a) \bar Q^*(a, W_i) da$, by
   Gauss-Legendre quadrature on the support of each weight (section 3.5).
5. Inference: per-pair Wald interval from the cross-fitted influence curves; the joint
   covariance of all $J \times L$ pairs from the stacked curves; the simultaneous band from
   `cleverly.inference.multiplier.simultaneous_bands` over the declared set.

This is 4b's CV-TMLE (Sec 4: V-fold splits, initial fit on training, least favorable submodel,
cross-validated fluctuation solving $E_{B_n} P^1_{n,B_n} D_h(P^*_{n,B_n}) = 0$) with the
bandwidth fixed by declaration instead of selected, and with the package's pooled fluctuation. Rev
2 checks against X93-sources.md whether 4b pools the fluctuation; the package's pooled form is the
one its CV-TMLE theory covers, and the AGENT-BRIEF lists a training-fold fluctuation as new theory.

### 3.4 Relation to the shipped continuous-dose MSM

For one pair $(h, a_0)$, $\theta_h(a_0)$ is the intercept of the shipped identity-link
continuous MSM with design $(1, (a - a_0)/h)$ and known weight $K_h(a - a_0) 1\{a \in D\}$ over a
fine dose grid on $D$ **[derivation]**: the MSM's normal equations are
$M \beta = \int_D g K_h \theta \, da$. That gives an independent implementation check (section 6,
check C3). The new code does not route through `MSM`: an MSM has one weight shared by every term,
so $J \times L$ pairs need $J \times L$ fits there, and its grid is a user-declared trapezoid
grid rather than a quadrature rule fitted to each kernel's support.

### 3.5 Quadrature

Each weight's support $[\max(a_0 - h, a_\mathrm{lo}), \min(a_0 + h, a_\mathrm{hi})]$ gets an
$m$-node Gauss-Legendre rule (default $m = 32$). The Epanechnikov kernel is a polynomial on its
support, so the error is that of integrating $\bar Q^*(\cdot, W)$, which a binned density makes
piecewise smooth. The fit reports the quadrature node count and a check that doubling $m$ moves
no estimate by more than a declared fraction of its standard error (test C5). The union of nodes
over all pairs is predicted once per fold.

## 4. API

A new parameter axis on `TMLE`, beside `msm=`:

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
res.dose_response_frame()   # dose, bandwidth, estimate, se, lower, upper, band_lower, band_upper
cleverly.plotting.curve(res)  # one line per bandwidth, ribbon for the band
```

- Parameter names `dose_response[h=0.8,a=2.5]`.
- `DoseResponse` validates: $D$ finite with $a_\mathrm{lo} < a_\mathrm{hi}$; every dose in $D$;
  bandwidths positive and distinct; at most a declared cap of pairs (default 200) to bound memory;
  kernel in a closed set (`"epanechnikov"`, `"triweight"`, `"uniform"`).
- It holds no data-dependent default. A helper `DoseResponse.spanning(support, n_doses,
  fractions=(0.1, 0.15, 0.2, 0.3))` builds doses and bandwidths from the declared interval only.
- `dose_response=` refuses beside `msm=`, `interventions=`, `policies=` (one fluctuation per
  parameter axis, as `msm=` does), and on a non-continuous treatment.
- A bandwidth suggestion, `res.dose_response_bandwidths()`, reports for each declared $h$ the
  cross-validated risk of the targeted curve on the doubly robust pseudo-outcome (Kennedy et al.
  Sec 3.5 criterion, an auxiliary diagnostic) and names the minimiser. Its docstring and the
  frame say that a pointwise interval at the chosen $h$ is not adjusted for the choice and that
  the band is.
- An unsmoothed request has no keyword to refuse. The docs and the refusal table name F39, and
  the result's summary states the target as the smoothed curve.

### Compositions

| composition | X93 | reason |
| --- | --- | --- |
| cross-fitted and in-sample fits | both | the in-sample fit is the ordinary TMLE; cross-fit is the default |
| observation weights, clusters | as the continuous MSM supports them | weights enter the empirical measure; a cluster as the unit is a standard step. Rev 2 lists the exact set after reading `msm.py` compositions |
| missing outcome, intermediate | refused, `implementation_gap`, roadmap X10 | the same gap as the continuous MSM: the second mechanism must be evaluated at quadrature doses |
| strata (`V`) | refused in X93, roadmap entry inside X93's contract as a natural extension (finite partition) | keeps the first PR small; implement in the same row if the review asks |
| sensitivity, simulated confounding, assessment | refused with `implementation_gap`, listed in the contract | each needs its own representer on a continuous dose |
| `CausalStudy` | yes, as an estimate source | the study layer reads named parameters |

## 5. What is new code

| piece | where |
| --- | --- |
| `DoseResponse` declaration, equivalent-kernel weights, quadrature rules | new `src/cleverly/dose_response.py` |
| `dose_response` axis in the nuisance fit (predict $\bar Q$ and $g$ at the node union) | `estimators/_nuisance.py`, mirroring the continuous-MSM branch |
| submodel builder for the axis | `estimators/targeting.py`, mirroring the continuous-MSM branch of `build_submodel` |
| plug-in and influence curves | `targets/` or the new module |
| result frame, bandwidth diagnostic, serialization | `estimators/base.py`, `serialize.py` |
| plot | `plotting/_curves.py`: a dose-response branch of `curve` |
| docs | `docs/technical-reference/dose-response.md` (statistician), a user-guide section and an example notebook (data scientist), roadmap (remove X93, add F39), refusal table, references, evidence grid row |

## 6. Checks (fast tier)

| id | check | what it would catch |
| --- | --- | --- |
| C1 | exact-law Gateaux witness: a discrete $W$ (3 levels), $A \mid W$ with a known piecewise-polynomial density, nonlinear $\bar Q$; the numerical Gateaux derivative of $\theta_h$ along point-mass perturbations equals $D_{h,a_0}$ at interior and boundary doses | a wrong clever covariate, a wrong plug-in term |
| C2 | nonzero remainder witness: wrong $g$ and wrong $\bar Q$ together; the exact remainder equals the section 3.2 product, and is zero when either is correct | a sign or a missing factor in the double-robust form |
| C3 | the single-pair estimate equals the shipped continuous MSM intercept with the same weight on a fine grid, to quadrature tolerance | an independent implementation of the same functional |
| C4 | equivalent-kernel identities: $\int w = 1$, $\int w(a)(a - a_0) = 0$ at boundary doses; the plain kernel fails the second (mutation control) | a boundary weight error |
| C5 | quadrature: doubling $m$ moves no estimate beyond tolerance; a deliberately coarse rule ($m = 2$) fails on a nonlinear truth | a quadrature that hides an integration error |
| C6 | the pooled fluctuation solves every pair's score to `tol` | an unsolved dimension |
| C7 | mutation controls, each must fail C1 or C2: drop $1/g$; use $g$ at $a_0$ instead of at $A$; omit the integral term; use the sample dose range for $D$ | terms that vanish at the truth |
| C8 | positivity refusal names the failing doses; composition refusals raise before any learner fits | silent extrapolation |
| C9 | save, load, `CausalStudy` round trip | serialization |

## 7. Studies

Design review (Opus medium) before any run, as the project rule requires. Runs go to a Sonnet
runner thread from a mechanical brief. Sketch for that review:

**S1, Python property study (gates the merge).** Law: $W \in \mathbb{R}^3$, $A \mid W$ a
location-scale law on $D = [0, 5]$ with mean depending nonlinearly on $W$ (so an estimated $g$
matters and a non-H1 law is present), $\bar Q(a, W)$ nonlinear in $a$ with curvature at an interior
point and near an edge. Truth $\theta_h(a_0)$ by quadrature over a large Monte Carlo $W$ sample.
Doses: an interior point, a curvature point, and one within $h$ of each edge. Bandwidths: three.
Sizes: $n \in \{1{,}000, 4{,}000\}$. Cells:

| cell | measures |
| --- | --- |
| correct nuisances (flexible learners) | coverage of $\theta_h(a_0)$, pointwise and band, SE ratio |
| $\bar Q$ misspecified, $g$ flexible | double robustness: bias $\to 0$, coverage |
| $g$ misspecified, $\bar Q$ flexible | the same |
| selection control: choose $\hat h$ by the bandwidth diagnostic, read the band at $\hat h$ | band coverage of $\theta_{\hat h}$ holds |
| claim-boundary control: the pointwise interval read as an interval for the unsmoothed $\theta(a_0)$ at the widest $h$ and the curvature dose | must **under**-cover; shows the refused claim is a real failure, not caution |

Replications sized by the SE-ratio rule for pass probability at least 0.90 (AGENT-BRIEF
"Calibration cells"), smallest multiple of 400 with family-wise pass at least 0.95. Each control on
its own cells and seed stream. Budget estimated after a smoke run on cheap cells.

**S2, R comparator (non-blocking).** npcausal `ctseff` at a law where $\theta$ is linear in the
dose on each kernel's support, so both smoothed curves equal $\theta(a_0)$; compare estimates and
standard errors at matched bandwidths, as a related comparison. Queued locally, `pending (not
blocking)`. Until it lands, docs label the evidence as Python property evidence with the comparator
run pending.

## 8. PR plan

One cleverly-tmle PR, opened only after S1 passes and its results are committed: code, fast-tier
checks C1 to C9, docs, notebook, S1 study and artifacts, roadmap edits (X93 leaves, F39 enters).
Plans PRs: this plan, its reviews, the runner brief, TRACKER updates.

## 9. Questions for the plan review

1. Is the selection-through-the-band argument (section 1) sound as stated, and is it enough to
   ship the bandwidth diagnostic?
2. Is Lebesgue measure on a declared $D$ the right projection measure, versus 4b's plain kernel
   (equal in the interior) or Kennedy's marginal-density weighting?
3. Is the remainder in 3.2 right, and is the rate condition correctly stated for fixed $h$?
4. Is the F39 boundary drawn in the right place, or does any part of 4b (one-step under known
   $g_0$, Theorem 1) qualify as an established method that X93 should ship for randomized dose
   trials? The TMLE-first rule argues against a one-step estimator.
5. Is the pooled $J \times L$-dimensional fluctuation numerically safe at the pair cap, or should
   each pair be targeted separately (both are CV-TMLEs with the same theory)?
