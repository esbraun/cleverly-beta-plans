# X93 plan review (rev 1 of X93-plan.md), 2026-11-08

Reviewer: plan-review subagent (Opus). Read: X93-plan.md rev 1; X92-sources.md sections 3 and 4;
AGENT-BRIEF.md; cleverly-tmle `CLAUDE.md`; `docs/roadmap.md` (Future investigations, Eligibility,
Three acceptance routes, Comparisons, X10); `docs/architecture-invariants.md` (Theory and
comparators); `src/cleverly/msm.py` (`MSM`, `MSMSet.evaluate`, `solve_projection`);
`estimators/targeting.py` (`build_submodel`, continuous-MSM branch, lines 429-490);
`estimators/_nuisance.py` (continuous-MSM counterfactual designs, about line 2550);
`learners/density.py` (`bin_edges`, `_grid`, `ConditionalDensity.density_at`);
`inference/multiplier.py` (`simultaneous_bands`); `docs/technical-reference/msm-projections.md`,
`cv-tmle.md`, `evidence.md` (the `msm` row), `dr-tmle/index.md`,
`method-evidence/default-simultaneous-bands.md`; `docs/development/method-benchmarking.md`
("Independent statistical evidence"). No paper was read here. Statements about 4b and Kennedy et
al. are checked only against X92-sources.md. **[pending X93-sources]** marks each place where the
verdict depends on the pending verbatim read.

## Verdict: approve with changes

The core is right: the estimand, the influence function, the exact remainder, the
selection-through-the-band argument, the use of Lebesgue measure, and where the F39 line falls.
I derived each of these independently (findings 13 to 16). The checks, the study, and the numerics
need changes before implementation starts:

- Finding 1 (blocking): the C1 Gateaux witness cannot work as written for a continuous dose.
- Finding 2 (blocking): S1's boundary cells would mostly refuse, because the binned density is
  zero outside the sample range.
- Findings 3 to 11 (major): the double-robustness cells gate a coverage claim the theory does not
  give; C3 asserts an equality that does not hold for targeted estimates; the bandwidth diagnostic
  is not defined; the pooled 200-dimensional fluctuation; quadrature across density bin edges;
  the "stays in the outcome's range" claim; a data-chosen D; missing positivity and
  effective-sample-size reporting; and the study's missing controls and sizes.

The fixed-h claim and the band do not depend on the verbatim A1 to A12 or on Theorem 3 of 4b.
Only F39's wording does (finding 16).

---

## Findings

### 1. C1's point-mass Gateaux witness is undefined for a continuous dose (blocking)

**Evidence.** C1 asks for "the numerical Gateaux derivative of $\theta_h$ along point-mass
perturbations". With $A$ continuous, the contamination $P_\epsilon = (1-\epsilon)P +
\epsilon\delta_o$ changes $\bar Q(\cdot, W)$ only at the single dose $a_o$, which is a Lebesgue
null set for $\int_D w(a)\bar Q(a, W)\,da$. The derivative along that path picks up only the $W$
term and misses the clever-covariate term. Point-mass Gateaux checks in this repo run on discrete
laws (`tests/discrete_law.py`, `test_influence_gateaux_msm.py`). The `msm` row of `evidence.md`
records that "a nonlinear continuous-dose Gateaux oracle remains absent", and this is why.

**Fix.** Check the pathwise derivative along smooth score directions. Use
$p_\epsilon(o) = p(o)\{1 + \epsilon s(o)\}$ with bounded, mean-zero $s$, and require
$\frac{d}{d\epsilon}\theta_h(P_\epsilon)|_0 = E_P[D_{h,a_0}(P)\,s]$, computed by exact
quadrature on the C1 law. Use at least three families of $s$:
- $s(Y \mid A, W)$, a conditional score. It loads the clever covariate, including its $1/g$ and
  its value at $A$, not at $a_0$.
- $s(W)$. It loads the integral term.
- $s(A \mid W)$, a score of the dose law. The derivative must be **zero** and $E[D s] = 0$. This
  is the nonzero-free test of the canonical-gradient claim in 3.1 (finding 15).

Keep the C7 mutations, judged against this check. A complex-step derivative works here because
$\theta_h(P_\epsilon)$ is polynomial in $\epsilon$ after normalisation.

### 2. Boundary doses refuse under the binned density, so S1's edge cells would not run (blocking for S1)

**Evidence.** `learners/density.py:bin_edges` places equal-mass edges at the empirical quantiles
of the **whole sample's** $A$ (`_grid` reads every row before the folds) and pads only by
$10^{-9}\cdot$span. `ConditionalDensity.density_at` returns 0 outside $[\min A, \max A]$. The
continuous-MSM branch of `build_submodel` (targeting.py, about lines 452-466) raises when a
positive weight meets a zero density, and the plan copies that rule (section 2, "Identification").
An $m = 32$ Gauss-Legendre rule on $[a_\mathrm{lo}, a_\mathrm{lo}+h]$ has its first node about
$0.0014h$ from $a_\mathrm{lo}$. S1 puts $A \mid W$ "on $D = [0, 5]$" and asks for doses within
$h$ of each edge. Then $P(\min_i A_i > 0.0014h) \approx \exp\{-n\,g(0)\,0.0014h\}$, which is
close to 1 at $n = 1000$ for any moderate edge density. Almost every replication refuses, and
the replications that run are selected.

**Fix.** Choose one of these, and say which in rev 2:
- (a) In S1, let $A \mid W$ have support strictly wider than $D$, for example a location-scale law
  on $\mathbb{R}$ or on $[-1, 6]$, with $g_0 \ge c$ on $D$. Declare $D$ well inside the observed
  range.
- (b) Also, or instead, let the density's outer edges reach $D$:
  $\text{edges}[0] = \min(a_\mathrm{lo}, \min A)$ and $\text{edges}[-1] = \max(a_\mathrm{hi},
  \max A)$. `_grid` already accepts `edges=`. This is a change to the nuisance estimator, so it
  needs its own check that the tail-bin probability stays consistent.

Whichever is chosen, S1 must record the refusal rate per cell, and a cell must not condition on
non-refusal silently. The user docs must say that D has to lie inside the observed dose range.

### 3. The double-robustness cells cannot gate coverage (major)

**Evidence.** With one nuisance inconsistent, the 3.2 remainder is $O_P(\|\hat g - g_0\|)$ or
$O_P(\|\hat{\bar Q} - \bar Q_0\|)$. That term is first order unless the consistent nuisance is a
correctly specified parametric MLE or known. The package states this for its own TMLE: "With one
nuisance inconsistent ... The rest can stay first order" (`dr-tmle/index.md`). It is the reason
DR-TMLE exists. The cleverly ordinary TMLE gives consistency under one wrong nuisance, not a valid
IC-based interval. S1 lists "coverage" in both one-wrong cells. `method-benchmarking.md` also
requires "a both-wrong nuisance control" for any double-robustness claim, and "at least three
sample sizes" for a convergence claim. S1 has two sizes and no both-wrong cell.

**Fix.**
- Gate only consistency in the two one-wrong cells: a bias that shrinks with $n$ across **three**
  sizes, for example 1,000, 4,000 and 16,000. Check the memory trap at 16k with the declared bin
  count, or use 8,000 and keep under 4 GB.
- Add a both-wrong cell whose bias must stay away from zero. Compute its exact-law bias from the
  3.2 product at the declared misspecifications, and size the cell under the power-cell rule.
- Report coverage in the one-wrong cells as `reporting` only, with no pass claim.
- Say in the technical reference that the interval needs both nuisances consistent at the product
  rate.
- A misspecified $g$ can be a hazard learner that ignores $W$, which gives the marginal density.

### 4. C3 equality holds for the estimand and the influence curve, not for the targeted estimate (major)

**Evidence.** The 3.4 identity is right at the parameter level. `MSMSet.evaluate` with a design
$(1, (a-a_0)/h)$ (`design_kind="known"`), weight $h(a) = K_h(a-a_0)$
(`weights_kind="known"`, non-negative as `MSMSet` requires), and a grid spanning exactly $D$
(observed weight times $1\{A \in [\text{grid}_0, \text{grid}_{-1}]\}$) gives
$\beta_0 = e_1^\top M^{-1}\int\varphi K_h\theta = \theta_h(a_0)$. Its intercept influence curve is
$e_1^\top$ of the MSM curve, which equals $D_{h,a_0}$. I checked the algebra: $e_1^\top
M^{-1}\int \varphi K_h m\,da = e_1^\top\beta$.

The **targeted** estimates differ, though. The MSM fluctuates along the two-dimensional covariate
$K_h\varphi/g$, while X93 fluctuates along the one-dimensional $w/g = c^\top K_h\varphi/g$ (or a
$J \times L$ stack). The plug-ins $P_n\int w\bar Q^*$ then differ by $o_P(n^{-1/2})$, not by
quadrature error. That holds under the linear submodel, and more so under the logistic one.

Second, the MSM integrates by a trapezoid rule on its own grid (`MSMSet.evaluate`), which has
$O(\Delta)$ error at a jump unless a node sits there. The uniform kernel has jumps at
$a_0 \pm h$, and $1\{a \in D\}$ jumps at $D$'s edges.

Third, the shipped continuous MSM has no registered study, and its only fast test uses a linear
truth (`tests/unit/test_continuous_msm.py`; `evidence.md`). It is a cross-check, not an
independent oracle.

**Fix.** Restate C3 as two checks at fixed nuisances:
- the untargeted plug-in equals the MSM intercept;
- the per-row influence curve equals the MSM intercept curve;

both to quadrature tolerance, on a grid that contains $a_0 \pm h$ and $D$'s endpoints. Do not
compare targeted estimates to quadrature tolerance. C1 (finding 1) is the oracle, and C3 checks
the implementation.

### 5. The bandwidth diagnostic is undefined as written; it is not needed for validity (major)

**Evidence.** "Cross-validated risk of the targeted curve on the doubly robust pseudo-outcome" has
four problems:
- X93 targets the curve at the $J$ declared doses only. A pseudo-outcome risk
  $\sum_i\{\hat\xi_i - \hat\theta_h(A_i)\}^2$ needs the curve at every observed $A_i$, which is
  $n$ more plug-ins, each with its own boundary kernel and quadrature. That costs $O(n^2 m)$ unless
  $\bar Q$ is pre-tabulated.
- Kennedy's $\xi$ needs the marginal dose density $\hat\varpi$ (X92-sources 3.1). The plan never
  names it.
- Kennedy's LOOCV uses the hat matrix of the local-linear smoother of $\xi$ (X92-sources 3.2,
  Sec 3.5). The Lebesgue-kernel curve has no such hat matrix, so the "cross-validated" rule would
  be a new procedure.
- The criterion targets the MSE against $\theta$ integrated over $\varpi$, which is global. Its
  minimiser is not undersmoothed (X92-sources 3.2), so the band at $\hat h$ covers
  $\theta_{\hat h}$, whose distance from $\theta$ is of the order of the SE.

Under the TMLE-first rule a pseudo-outcome risk is allowed as an auxiliary diagnostic, and the
plan labels it as one. The selection argument (finding 13) covers **any** data-dependent
$\hat h$, so the diagnostic needs only a definition, not optimality.

**Fix.** Choose one:
- (a) Drop the minimiser from X93. Ship the comparison figure: estimates and band across $h$ at
  each dose. Let F39 or a later row own any selector.
- (b) Define the rule exactly: a K-fold split of the targeted fit; $\xi$ with
  $\hat\varpi(a) = P_n\hat g(a \mid W)$; the curve at held-out $A_i$ from the untargeted plug-in
  on a tabulated $\bar Q$ grid. Test that it is deterministic and that it never changes an
  estimate.

In either case `dose_response_bandwidths()` should show the **band** limits at the named $h$, not
the pointwise ones. The docs should say that the band covers $\theta_{\hat h}(a_0)$ and says
nothing about $\theta_{\hat h}(a_0) - \theta(a_0)$.

### 6. The pooled $J \times L$-dimensional fluctuation is unsafe at the cap; use per-pair or the universal path (major)

**Evidence.**
- Covariates at the same $a_0$ with neighbouring $h$, and at neighbouring doses, are strongly
  collinear.
- Each $H_{lj}$ is zero outside its kernel support, so a pair with $h = 0.1|D|$ is fitted from
  about $0.2\,n\,\bar g$ rows: about 200 rows at $n = 1000$, fewer in the tails.
- A 200-dimensional logistic Newton solve with an offset invites ill-conditioning and quasi
  separation. It also adds about $\dim(\varepsilon)/n$ of second-order noise.
- The CV-TMLE theory (Zheng and van der Laan 2011) covers a fixed finite-dimensional fluctuation,
  so both choices are covered. The question is numerical.
- The package already ships a universal least favorable path (`targeting="one_step"`,
  `fluctuation/one_step.py`, called from `solve_submodel`). That path solves a vector of scores
  along a one-dimensional path.

**Fix.**
- Default to a separate one-dimensional pooled fluctuation per pair. Each pair is then its own
  CV-TMLE, and the joint covariance and band come from the stacked curves (a fixed-dimension
  stack).
- Or default to the universal path. Allow the joint $J \times L$ logistic fluctuation only below
  a small dimension, and refuse with a named reason when $P_n HH^\top$ is ill-conditioned.
- C6 should check every pair's score at the cap and on the smallest-$h$ pair.
- Keep the "Option defaults keep the shipped code path" invariant out of it. This is a new axis
  with no shipped path.

### 7. Quadrature across density bin edges, and node memory (major)

**Evidence.**
- $1/\hat g(a \mid W)$ is piecewise constant in $a$, with jumps at every bin edge. There are
  $\max(20, \lceil 2n^{1/3}\rceil)$ bins (`default_density_bins`).
- So $\bar Q^*(a, W) = \text{expit}\{\text{logit}\,\bar Q + \varepsilon w(a)/\hat g(a \mid W)\}$
  jumps at every edge inside each kernel support. A tree-based $\bar Q$ adds its own jumps.
- A single Gauss-Legendre rule over a discontinuous integrand converges at $O(1/m)$, not
  spectrally. The 3.5 statement that the error is "that of integrating $\bar Q^*$, which a binned
  density makes piecewise smooth" is right, but $m = 32$ on the whole support is not then
  accurate by construction.
- The edges are global, the same for every fold and row (`_grid`), so the break points are known
  in advance.
- Memory: the plan predicts $\bar Q$ at the union of nodes, about $J \cdot L \cdot m$ distinct
  nodes. `_nuisance.py` builds one `counterfactual_design` of size $(n, p)$ per dose. At the cap,
  $200 \times 32 = 6400$ designs; at $n = 10^4$ and $p = 20$ that is about 10 GB.

**Fix.**
- Use one composite rule on a global partition of $D$: the break points are the bin edges, every
  $a_0 \pm h$, and $D$'s endpoints, with a low-order Gauss-Legendre rule on each piece. That rule
  is exact for $w/\hat g$ and is shared by all pairs, which caps the node count.
- Keep C5's doubling check as a reported diagnostic that warns when it fails, not only as a test.
- Add a memory preflight for the node designs, like `_refuse_unaffordable`.

### 8. The "stays in the outcome's range" claim is false at boundary doses (major, docs and summary claim)

**Evidence.** The boundary equivalent kernel is signed. A numeric check with Epanechnikov at
$a_0 = a_\mathrm{lo}$: $\min w = -0.92/h$, $\int|w| = 1.57$, and $\int w^2$ is 7.5 times the
interior value. At $a_0 = a_\mathrm{lo} + 0.3h$, $\min w = -0.10/h$. So
$\theta_h(a_0) = \int w\theta$ is not a convex combination, and a substitution estimator of it can
leave $[y_\mathrm{min}, y_\mathrm{max}]$ even when every $\bar Q^*$ lies inside. Section 1 ("a
targeted, substitution estimator that stays in the outcome's range") and the user docs would
overclaim.

**Fix.**
- State the range property for interior doses only, where $w = K_h \ge 0$.
- Say that a boundary estimate is a range-respecting curve combined with signed weights.
- Add the variance inflation at the edges to the docs: about 7.5 times at the edge for
  Epanechnikov, so the effective sample size there is far below $nh$.
- Add the facts "$w \ge 0$ in the interior" and "$w$ takes negative values at the boundary" to C4.

### 9. A data-chosen D adds a missing influence-curve term (major)

**Evidence.** $w$ depends on $D$ through $M_{h,a_0}$ and the indicator. A user who sets $D$ to
sample quantiles of $A$ (5% and 95%, say) gives $\hat D - D = O_P(n^{-1/2})$, and
$\theta_h(\hat D)$ then carries a first-order term
$\partial_D\theta_h \cdot (\hat D - D)$ at boundary-affected pairs. The reported curve omits it.
That is the same reason `MSM` refuses `design_kind="estimated"` and `weights_kind="estimated"`
(`msm-projections.md`, refusal table). Min and max give $O_P(1/n)$, which is negligible, but they
collide with finding 2. The plan's C7 mutation "use the sample dose range for D" cannot fail C1 or
C2, which are exact-law checks with no sample.

**Fix.**
- Make `DoseResponse` a declaration with the same contract as `MSM.doses`: "part of the estimand",
  chosen without the data.
- Document that a D taken from sample quantiles changes the target and omits a term.
- Replace the C7 item with a declaration test: $w$ is a function of $(K, h, a_0, D)$ only, and the
  fit never reads $A$ to build it.
- Optionally add a witness that a quantile-chosen D moves the exact-law influence curve at a
  boundary pair, as `test_msm_design_declaration.py` does for a sample-centred design.

### 10. Positivity, effective sample size, and the honest scale of a fixed-h interval are missing (major)

**Evidence.** The plan states $\operatorname{Var} D \asymp h^{-1}$ and "effective sample size of
about $nh$", and nothing else is reported. In practice:
- The rows that load pair $(h, a_0)$ number about $n\int_{\mathrm{supp}\,w} g$. For $h = 0.1|D|$
  at the tails of the dose law, that is tens of rows.
- The boundary variance is 7.5 times larger (finding 8).
- The remainder must be small relative to the pair's own SE, about $(nh)^{-1/2}$, not relative to
  $n^{-1/2}$. The 3.2 rate statement "$o_P(n^{-1/2})$ for fixed $h$" is correct as an asymptotic
  statement, but finite-sample honesty needs the relative form
  $r_n s_n = o_P\{(nh)^{-1/2}\}$, the form of Kennedy et al.'s condition (f) (X92-sources 3.2).
- `assessment.py` notes that "a continuous MSM has no implemented dose-grid support diagnostic",
  so there is no shipped diagnostic to reuse.

**Fix.**
- Report per pair: the rows with $w(A_i) \ne 0$; the Kish effective size
  $(\sum|H_i|)^2/\sum H_i^2$; $\min\hat g$ over nodes and observed doses; and $\max|H|$.
- Declare a floor: warn below it, or label the pair `experimental` in `_support_rows`.
- Implement a dose-response support diagnostic in `assessment`.
- State the rate condition in both forms in `dose-response.md`.
- S1 must include the smallest declared $h$ at the smallest $n$, at a tail dose, so that the
  evidence covers the worst normal approximation the defaults allow. `DoseResponse.spanning`'s
  smallest fraction of 0.1 should be justified by that cell.

### 11. S1 is missing controls the rules require, and the selection cell cannot fail (major)

**Evidence and fixes.**
- **Band control.** `default-simultaneous-bands.md` pairs every band cell with a
  `pointwise_joint_control` whose joint coverage must fall below 0.95, with power computed from
  the family's correlation before the run. S1 has none. Add it.
- **Selection cell.** Its pass is implied by the band cell, since it covers the event that every
  pair is covered. It is a demonstration, not evidence that can fail. Keep it if wanted, but
  declare it with `truth_varies_by_replicate=True`, because $\theta_{\hat h}$ changes by
  replication (`method-benchmarking.md`). Do not count it as an independent pass.
- **Claim-boundary control.** At the widest $h$ the result is foregone. Compute the exact-law
  coverage $\Phi(1.96 - b/\mathrm{SE}) - \Phi(-1.96 - b/\mathrm{SE})$ with
  $b = \theta_h - \theta$ by quadrature, and size the cell under the power-cell rule. Add the
  case that matters to users: the pointwise interval at the **diagnostic-chosen** $\hat h$, read
  for $\theta(a_0)$ at the curvature dose. That is the realistic misuse F39 refuses.
- **Calibration sizing.** About 12 pairs times 2 sizes, plus band rows, makes about 25 SE-ratio
  rows. A family-wise pass of at least 0.95 needs about 0.998 per row, which puts R well above
  2,400. Compute it in the design test before declaring, as the plan says, and do not cut it to
  fit the smoke-run budget.
- **Learners.** "Flexible learners" for $g$ must not be a bare `HistGradientBoostingClassifier`
  hazard below 10k rows (AGENT-BRIEF "Coverage readings"). Use a shallow regularized booster or a
  degree-2 logistic hazard, and declare it.
- **Truth.** State the Monte Carlo SE of the $W$-sample truth and require it to be below a small
  fraction, about 1/20, of the smallest cell's SE.

### 12. Minor points

- **12a. 3.1 variance.** 4b gives $\operatorname{Var} D_h \le Ch^{-1}$ (X92-sources 4.2), an upper
  bound. $\asymp$ also needs $\operatorname{Var}(Y \mid A, W)$ bounded below and $g_0$ bounded
  above on the support. Mark it **[derivation]** or cite it as the bound.
- **12b. Strata.** "Roadmap entry inside X93's contract" contradicts the rule that delivered rows
  leave `roadmap.md`. A finite partition is a standard step, and the continuous MSM already
  stratifies (`test_stratified_continuous_msm_exact.py`). Implement it in X93, as the
  generous-extension rule favours, or open a new roadmap row in the same PR.
- **12c. Eligibility route.** Name the route explicitly. The fixed-h CV-TMLE is an established
  method: CV-TMLE of a pathwise-differentiable parameter (Zheng and van der Laan 2011, Theorems 1
  and 2), with the canonical gradient from 4b Sec 1.3 under known $g$ plus the orthogonality step
  in finding 15 for estimated $g$. That step is a written derivation with its own witness (finding
  1, the $s(A \mid W)$ direction). If Díaz and van der Laan (2013, JCI) state this gradient for an
  estimated $g$, cite them and the step disappears **[pending X93-sources]**.
- **12d. Kernel set.** For the uniform kernel, the composite quadrature (finding 7) and the C3 grid
  (finding 4) need break points at $a_0 \pm h$. Say so in 3.5.
- **12e. `CausalStudy`.** The study layer identifies MSMs through `MSMProjection` and refuses
  continuous-MSM mechanisms in `study.py`. A dose-response source likely needs its own estimand
  declaration and refusal wiring, not only "named parameters". List it in section 5.
- **12f. Parameter names.** `dose_response[h=0.8,a=2.5]` needs a fixed float format (repr or
  `%.10g`) so that names are stable across platforms and a save and load. Test that two declared
  values never collide after formatting.
- **12g. S2 matching.** `ctseff` selects its own bandwidth by default. Pin one bandwidth per run,
  record the npcausal revision, and match its kernel. At a dose-linear law both smoothed targets
  equal $\theta(a_0)$, so S2 tests target recovery, not the smoothing measure. Label it a related
  comparison, as planned.

---

## Checks of the plan's own claims (where I agree)

### 13. Selection through the band is sound (question 1)

Let $E = \bigcap_{l,j}\{\theta_{h_l}(a_{0,j}) \in B_{lj}\}$, where $B$ is the band. For any
data-dependent $\hat h$ (or $\hat h_j$ per dose) taking values in the declared set,
$\{\theta_{\hat h}(a_0) \in B_{\hat h}\} \supseteq E$, so the coverage is at least $P(E) \to 1 -
\alpha$. This is inclusion of events. It needs no selection theorem and no independence between
$\hat h$ and the estimates. It holds because the band is over the full declared set, under the
fixed-$h$ joint asymptotic normality of the $J \times L$ stack (a fixed-dimension stack).
`simultaneous_bands` uses a studentized max-t multiplier over the curve matrix
(`multiplier.py`, lines 489-560), which tolerates the near-singular covariance that close
bandwidths produce. The diagnostic is not needed for this guarantee (finding 5).

### 14. The equivalent-kernel facts hold (question 2)

- $\int_D w\,g_{h,a_0}^\top = e_1^\top M^{-1}M = e_1^\top$, which gives both moment identities.
- Interior with symmetric $K$: $M = \mathrm{diag}(1, \mu_2)$ and $w = K_h$.
- $M$ is nonsingular for $K > 0$ on $(-1, 1)$ and any support of positive length.
- The $O(h^2)$ bound follows from Taylor's theorem with the constant
  $\tfrac12\sup|\theta''|\int|w|$. $\int|w| \le 1.57$ for Epanechnikov uniformly in $a_0$
  (numeric check), so the bound is uniform.

Lebesgue measure on a declared $D$ is the right choice for X93. It gives known weights, so no
$\hat\varpi$ term enters. It equals 4b's parameter in the interior. It is the measure the shipped
continuous MSM uses. The plain kernel average is biased at order $h$ at the edges (the C4 mutation
shows this). Kennedy's $\varpi$-weighted version adds an estimated-weight derivative, which
`weights_kind="estimated"` refuses on `MSM` for the same reason.

### 15. Influence function, canonical gradient, and the exact remainder (questions 3 and 4)

Write $\Psi(P) = E_{P_W}\int_D w\bar Q\,da$. Then
$P_0 D(P) = E_0\int_D w\,(g_0/g)(\bar Q_0 - \bar Q)\,da + E_0\int_D w\bar Q\,da - \Psi(P)$, so

$$
\Psi(P) - \Psi(P_0) + P_0 D(P) = E_0\int_D w\,\frac{g - g_0}{g}\,(\bar Q - \bar Q_0)\,da .
$$

This matches 3.2 exactly, sign included. It needs $g > 0$ wherever $w \ne 0$.
Linear-remainder audit: no regression or mechanism is fitted on an estimated index, so the
pattern does not apply. I agree. The binned density's data-quantile edges are a discretisation,
not an index regression.

Canonical gradient: $\Psi$ depends on $P$ only through $(P_W, \bar Q)$, so its derivative along
every score of $g$ is zero. $D$ lies in $T_W \oplus T_Y$, and it is a gradient along those
directions (4b, known $g$). It is therefore a gradient in the nonparametric model, which is the
saturated model with an open positivity restriction, and in that model it is the unique, hence
canonical, gradient. It needs $w/g_0 \in L_2(P_0)$, which positivity gives. Rewrite the 3.1
sentence to name the zero derivative along $g$-scores, not only the orthogonality.

### 16. The logistic submodel at quadrature doses; the F39 boundary (questions 5 and 6)

- **Logistic submodel.** The submodel
  $\text{logit}\,\bar Q^*(a, W) = \text{logit}\,\bar Q(a, W) + \sum\varepsilon H(a, W)$, with
  $H(a, W) = w(a)/\hat g(a \mid W)$ at every $a$, is one function of $(a, W)$. Its score at the
  observed rows is the first term of $D$. The plug-in reads that same function at the nodes, so
  $P_nD(\hat P^*) = 0$ holds exactly once the score is solved. This is what `build_submodel`
  already does for the continuous MSM: $\hat g$ at every grid dose, and a refusal at a zero
  density. The claim is correct. It does mean that a small $\hat g$ at a node far from any
  observed dose drives $\bar Q^*$ toward the bound there, which is one more reason for the node
  diagnostics in finding 10.
- **F39 boundary.** The line is drawn in the right place. A band over the continuum is growing
  dimension, and the unsmoothed $\theta(a_0)$ is not pathwise differentiable (Eligibility). An
  adaptive undersmoothing bandwidth is a data-adaptive selection whose limit law is not
  established with an estimated $g$: 4b's dose example assumes $g_0$ known, and its Theorem 3
  rests on conjectured A9 and A12 (X92-sources 4.3).
- **Question 4 (known-g randomized trials).** 4b's Theorem 1 one-step with known $g_0$ appears,
  from X92-sources 4.3, to be published: Corollary 4 gives A2 to A8 for the dose example, and A1
  is assumed. So for known $g_0$ the exclusion rests on the TMLE-first rule, which forbids a
  non-TMLE primary estimator, and on assumption A1, a modelled power law for the bias and
  variance. It does not rest on missing theory. F39's row should say this accurately, with the
  missing-argument kind "adaptive-optimum inference" for the CV-TMLE with an estimated $g$, and
  "policy (TMLE-first)" noted for the known-$g$ one-step **[pending X93-sources: verbatim A1, A9,
  A12, Theorem 1 conditions, Corollary 4]**. If the verbatim read shows that A9 and A12 hold for
  kernel smoothing with known $g$, a known-$g$ CV-TMLE for $\theta(a_0)$ in randomized dose trials
  becomes a candidate for a later row, not for X93.

## Answers to the plan's section 9 questions

| question | answer |
| --- | --- |
| 1. Selection through the band | Sound (finding 13). It is not a reason to ship a minimiser; see finding 5 |
| 2. Projection measure | Lebesgue on a declared D (finding 14), declared without the data (finding 9) |
| 3. Remainder and rate | The remainder is exact and correct (finding 15). Add the relative rate $o_P\{(nh)^{-1/2}\}$ for honesty (finding 10) |
| 4. F39 boundary | Correctly placed. Reword the known-$g$ part (finding 16), pending the verbatim read |
| 5. Pooled $J \times L$ fluctuation | Not by default. Use per-pair or the universal path (finding 6) |
