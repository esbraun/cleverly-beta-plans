# X18 plan: natural-extension reviews

Row: main roadmap priority 1.2, `docs/roadmap.md#x18-natural-extension-reviews`, ten parts (a)-(j).
Worktree: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x18` (branch `agent/beta-x18`, at
origin/main `6a55f038`, includes RM37). RM36 and X20 are in flight and both edit `docs/roadmap.md`.

Policy applied: the generous Eligibility rule (AGENT-BRIEF, memory `natural-extensions-generous`).
A part fails only on a recorded objection: a source that records a step as open or a defect, or a
step that needs a new kind of limit theorem.

Local source copies made by this planning pass (plans dir, never commit):
`_x18_diaz.txt` (Díaz et al. 2023, journal pp. 846-850), `_x18_diaz2.txt` (pp. 850-853),
`_x18_estimate.R`, `_x18_fluctuate.R`, `_x18_drtmle.R` (`benkeser/drtmle` at the pinned `538a3a2`).
The Díaz PDF is `C:/Users/erics/Documents/Projects/pr215-review-notes/diaz2023.pdf` (published JSA
article; pdf page 2 = journal page 846).

---

## 1. Per-part verdicts

Summary: **every part qualifies.** No source read records any step as open or defective, and no
step needs a new kind of limit theorem. One implicit part is added: X17 part (d) says "X18 records
the verdict before this part ships", so this review also gives that verdict, as part (k).

| part | verdict | confidence | where the work goes |
| --- | --- | --- | --- |
| (a) observational missing outcome, DR-TMLE | qualifies | high | new row X23 (with (b)) |
| (b) missing treatment | qualifies | high | X23 |
| (c) stochastic categorical longitudinal policy | qualifies for a known policy density that does not depend on P | medium-high | F1 moves to the main grid |
| (d) multi-arm missing-outcome DR-TMLE, armwise | qualifies | high | F4 moves to the main grid |
| (e) missing-outcome PAR and PAF | qualifies | high | F20 moves to the main grid |
| (f) cross-fitted clustered LTMLE | qualifies | medium-high | new row X25 |
| (g) unequal cluster sizes; few clusters with t(J-2) | unequal sizes: qualifies (high); few clusters: qualifies (medium) | see left | new row X24 |
| (h) plug-in OVB limits, declared parametric mechanism | qualifies, parametric mechanism only | medium-high | new row X26; F26 narrows to arbitrary learners |
| (i) stratified incremental and MSM targets | qualifies | high | X8 pulled from 3.4 into priority 1 |
| (j) `discrete` C-TMLE, one declared full-adjustment candidate | qualifies | high | **this PR implements it** |
| (k) X17 part (d), cross-fitted per-arm scalar design | qualifies | high (Appendix D read by the reviewer) | stays inside X17; note the verdict in X17 |

### (a) DR-TMLE with an observational missing outcome

- **Refusal today.** `DRTMLE` with `delta=` and a non-empty guard raises unless `randomized=True` or
  `treatment_probabilities=` (`src/cleverly/estimators/drtmle.py`, about lines 1166-1171; message
  "Observational treatment remains unsupported by the published theorem").
- **Base result.** Benkeser, Carone, van der Laan and Gilbert (2017), *Biometrika* 104(4), Section
  3.2, Theorem 1 (working paper 356, pp. 10-11). It is a statistical result for
  $\psi = E\{\bar Q(1,W)\}$ on $O=(W,A,Y)$ with a binary $A$ (Section 2.1).
- **Step: indicator reduction.** Replace $A$ by the composite $C_a = \Delta \cdot 1\{A=a\}$ and use
  $O' = (W, C_a, C_a Y)$. Theorem 1 is then applied verbatim. The mechanism is
  $g_a(W) = P(C_a = 1 \mid W) = P(A=a\mid W)\,P(\Delta=1\mid A=a,W)$. Double robustness holds
  between $\bar Q$ and the composite $g_a$.
- **Identification.** $E\{Y(a)\} = E[E\{Y \mid A=a, \Delta=1, W\}]$ under consistency,
  $Y(a) \perp A \mid W$, $Y \perp \Delta \mid A, W$ (MAR), and $P(C_a = 1 \mid W) > 0$. This is
  conditional-independence algebra, the condition the "indicator reduction" row of the Eligibility
  table names.
- **Implementation provenance.** `drtmle` 1.1.2 at `538a3a2` uses exactly this indicator:
  `R/fluctuate.R` line 28 (`H1 <- as.numeric(A == a & DeltaA == 1 & DeltaY == 1) / g`), line 98
  (`fluctuateG`), lines 169-171 (`fluctuateQ2`). `R/estimate.R` `estimateG` factorizes the composite
  mechanism as $P(\Delta_A=1\mid W)P(A=a\mid\Delta_A=1,W)P(\Delta_Y=1\mid\Delta_A=1,A=a,W)$.
- **Discrepancy to pin.** `R/estimate.R` lines 1176-1178 (the `glm_Qr` branch of `estimateQrn`)
  filter on `trainDeltaY == 1 & trainDeltaY == 1`, so `DeltaA` is absent from that subset. Rows
  with a missing `A` are already dropped by `Aeqa[is.na(Aeqa)] <- FALSE`, so the effect is nil when
  missing `A` is coded `NA`. The published derivation governs. X23 needs a nonzero regression test
  that a row with $\Delta_A = 0$ and a non-missing coded `A` never enters a reduced regression.
- **Objection search.** Benkeser et al. (2017): no mention of missing data, and no caveat about
  other coarsening (WebFetch of PMC5793673; the repository already records a first-hand read of the
  Theorem 1 locators). Díaz and van der Laan (2017), as `docs/references.md` records, do not
  establish the observational composition. That is absence, not an objection. No source records the
  composite reduction as defective. **Verdict: qualifies.**
- **Scope decision for X23.** Keep the Díaz and van der Laan (2017) construction for
  `randomized=True` or `treatment_probabilities=` (binary, and armwise after F4). Use the composite
  construction when the treatment is observational. In-sample only, as today. The cross-fitted
  missing-outcome DR-TMLE refusal stays (F21 and the current cross-fit refusal).
- **Construction X23 must state (review finding 3).** The composites of different arms do *not*
  partition the rows. A row with $\Delta_A\Delta_Y = 0$ belongs to no arm, and
  $\sum_a P(C_a=1\mid W) < 1$. The shipped multi-arm complete-data path fits one shared
  categorical mechanism over arms that do partition the rows, so it cannot be reused unchanged.
  The X23 contract states the construction:
  - one **binary** mechanism regression per arm on $C_a$, or the `drtmle` factorization
    $P(\Delta_A\mid W)\,P(A=a\mid\Delta_A=1,W)\,P(\Delta_Y\mid\Delta_A=1,A=a,W)$;
  - no multinomial and no renormalization;
  - an outcome regression on the rows with $C_a = 1$;
  - reduced regressions conditioned on the composite $g_a$.

  `drtmle` `R/drtmle.R` line 207 sets `DeltaA = as.numeric(!is.na(A))`, so it codes a missing `A`
  as `NA`. The package follows that coding.
- **Routing rule.**
  - `delta=` with `randomized=True` or `treatment_probabilities=` keeps D&vdL (2017).
  - `randomized=True` (or `treatment_probabilities=`) with a missing treatment raises
    `CapabilityError` by name. D&vdL observe the treatment on every row.
  - An observational fit with `delta=`, a missing treatment, or both, takes the composite.
- **Conditions X23 writes out.** $Y(a)\perp A\mid W$; $Y(a)\perp\Delta_A\mid A,W$;
  $Y\perp\Delta_Y\mid A,\Delta_A=1,W$; composite positivity $P(C_a=1\mid W) > \delta$. The data
  layer requires `W` complete on every row.

### (b) A missing treatment

- **Refusal today.** A missing treatment value raises `DataError` (`src/cleverly/data/validate.py`
  for a numeric column, `src/cleverly/data/causal_data.py` for any other column).
- **Base result.** As in (a).
- **Step: indicator reduction.** $C_a = \Delta_A \Delta_Y 1\{A=a\}$, which is the indicator `drtmle`
  uses (fluctuate.R lines 28, 98, 169).
- **Identification.** $E\{Y(a)\} = E[E\{Y \mid A=a,\Delta_A=1,\Delta_Y=1,W\}]$ when
  $Y(a)\perp A\mid W$, $Y(a)\perp\Delta_A\mid A, W$, and $Y\perp\Delta_Y\mid A,\Delta_A=1,W$. The
  missingness of $A$ may depend on $A$ and $W$, because the composite mechanism
  $P(C_a=1\mid W)$ is regressed directly and no factor of it needs to be identified on its own.
  $W$ stays observed on every row, so the outer mean uses every row. Positivity is
  $P(C_a = 1\mid W) > 0$.
- **Objection search.** None found. **Verdict: qualifies.**
- **Scope decision.** The data layer admits a missing treatment only for targets that read the arm
  indicator: arm means and contrasts on `DRTMLE` (every guard; `guard=()` is the plain TMLE, which
  then needs the same admission) and on `TMLE`. ATT, ATC, PAR, PAF, shift, incremental, regime, MSM,
  CDE, C-TMLE, cross-fitting and the longitudinal engine refuse a missing treatment by name.

### (c) Stochastic categorical policies at a longitudinal node

- **Refusal today.** F1. `docs/technical-reference/longitudinal-tmle.md` line 308 and
  `scope-and-refusals.md` line 401 call it "a different question". The API cannot express it (a
  `DynamicRegimen` node returns one label per row).
- **Base result.** Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542). Read first-hand in
  the local published PDF this session.
  - Section 2, journal p. 849 (end of Section 2): "the definition of Richardson and Robins (2013)
    allowed for random regimes by letting the functions $d(a_t, h_t, \varepsilon_t)$ depend on a
    randomizer $\varepsilon_t$ ... The methods that we present next also allow for this type of
    random intervention." The conditions are that the randomizer is "(i) drawn independently across
    units and independently of U, and (ii) its distribution does not depend on P". The paper then
    places $\varepsilon_t$ in $L_t$ "without loss of generality". Its example is
    $d_t(a_t,h_t) = 1\{\varepsilon_t < g^d_t(1\mid h_t)\}$, a binary stochastic policy with a known
    probability.
  - Section 4, p. 850: "Efficiency theory in this paper focuses on functions d that do not depend on
    P (recall that the function is deterministic but allowed to take a randomizer as argument)."
  - Theorem 1 (identification), p. 849. Section 5.2 (cross-fitted TMLE), p. 852. Theorem 3, p. 853.
- **Steps.** (1) None for the recorded-randomizer estimator. A policy deterministic in
  $(a_t, h_t, \varepsilon_t)$ is Theorem 3 verbatim. (2) For the integrated estimator, which the
  package should ship (no Monte Carlo noise, no seed in the estimate), the step is: condition
  Theorem 3's gradient on the data without $\varepsilon$. The randomizer has a known law and is
  independent of everything else, so the functional of the $\varepsilon$-free law has gradient
  $E[D_{\mathrm{aug}} \mid O \setminus \varepsilon]$. That law's model is nonparametric, so this
  gradient is its efficient influence function. Three facts make the conditional expectation
  factor. (i) $m_t$ does not depend on past randomizers. (ii) Each $r_k$ depends on $\varepsilon_k$
  only. (iii) The randomizers are mutually independent. The result is the usual stochastic-policy
  curve: the cumulative product of $\bar r_k = q_k(A_k\mid H_k)/g_k(A_k\mid H_k)$, with
  $\bar m_{t+1} = \sum_j q_{t+1}(j\mid H_{t+1})\, m_{t+1}(j, H_{t+1})$.
- **How the contract names the step (review finding 2).** Place $\varepsilon_t$ in $L_t$, as
  Section 2 (p. 849) does "without loss of generality". The recorded-randomizer estimator is then
  Theorem 3 verbatim. To marginalize $\varepsilon_{t+1}$ in the Theorem 1 recursion is to average
  under a known law. So $m_t$ reads $\sum_j q_{t+1}(j\mid h)\,m_{t+1}(j,h)$, and $r_t$ becomes
  $q_t/g_t$. The $\varepsilon$-free curve is $E[D_{\mathrm{aug}}\mid O]$, the projection of the
  augmented EIF onto the $\varepsilon$-free tangent space. The remainder is
  $E_\varepsilon[\mathrm{Rem}]$, which stays second order by linearity of expectation. Eligibility
  row: "the chain rule for influence functions, including a known weight". The contract states
  facts (i)-(iii) as conditions that the implementation meets by construction: no $m_t$ reads a
  randomizer, and $q_t$ reads $h_t$ only.
- **Readiness label.** "published support; known-weight extension". The recorded-randomizer form is
  published. The integrated form that ships is an extension of it.
- **Inherited conditions.** Theorem 3 rate condition $\sum_t \|\hat r_t - r_t\|\,\|\tilde m_t - m_t\|
  = o_P(n^{-1/2})$, bounded ratios $P\{r_t < c\} = 1$, positivity of $g_t$ wherever $q_t > 0$. The
  policy density must be known and fixed before the fit (`density_kind="known"`, as the
  point-treatment `Stochastic` regime requires).
- **Objection search.** p. 850: multiply robust estimation "is not generally possible for random
  regimes d that depend on P". This objection applies to P-dependent policies only, which stay out
  (X19 owns the incremental tilt). F1's sentence "A point-treatment stochastic regime is not
  sufficient evidence" is superseded by this direct longitudinal source. **Verdict: qualifies** for
  a known policy density $q_t(\cdot\mid h_t)$ that does not read the natural value $A_t$. A policy
  that reads $A_t$ needs Assumption 3 and is an MTP (X12).

### (d) Multi-arm missing-outcome DR-TMLE (armwise)

- **Refusal today.** F4. `drtmle.py` raises "missing-outcome DRTMLE currently supports a binary
  randomized treatment" when `n_arms != 2`.
- **Base result.** Díaz and van der Laan (2017), *Statistics in Medicine* 36, Theorem 2, p. 20 of
  the arXiv v1 manuscript (locators already in `docs/references.md`).
- **Steps.** An indicator reduction per arm to $1\{A=a\}$ (one-vs-rest), with that arm's own
  $g_A(a\mid W)$, $g_\Delta(a, W)$ and five reductions. Then a fixed-dimension stack of the per-arm
  curves on the same rows, linearity for differences, and the delta method for ratios.
- **The F4 question.** Can a separate logistic tilt of $P(A=a\mid W)$ for each arm stay compatible
  with one multinomial mechanism? It does not need to. Each arm's Theorem 2 reads only its own
  column. The stacked curve is the stack of the per-arm curves, and none of them reads another
  arm's column. The shipped complete-data multi-arm `DRTMLE` already tilts each column
  independently and does not renormalize (`src/cleverly/fluctuation/mechanism.py` near line 279).
  `drtmle` `R/fluctuate.R` does the same one-vs-rest fluctuation (`docs/references.md`, DR-TMLE
  section).
- **Identification.** Randomization of each indicator follows from randomization of $A$.
- **Objection search.** D&vdL page 26 says cross-fitting "would follow from trivial extensions".
  That is about cross-fitting, not about arms. No source objects to the armwise form. **Verdict:
  qualifies.** In-sample, `guard=("Q","g")`, randomized or known probabilities. Observational
  multi-arm goes to X23.
- **K = 2 (review finding 4).** At two arms F4 keeps the shipped binary estimator unchanged. A
  bit-identity test pins it, so the registered binary study still covers K = 2. The armwise
  independent tilts apply only for K ≥ 3.

### (e) Missing-outcome PAR and PAF

- **Refusal today.** F20, `src/cleverly/targets/population_intervention.py`
  (`population_intervention_refusal`), raised from `tmle.py` and `study.py`.
- **Base results.** Díaz, Carone and van der Laan (2016), for the MAR natural-course mean (shipped
  as `ey_obs`, Equation (3) for the remainder). The shipped observational missing-outcome arm-mean
  contract, with Díaz and van der Laan (2017) Section 2.1 and Equation (1), and Gruber and van der
  Laan (2012) Section 2.3 (`docs/references.md` around line 383).
- **Steps.** A fixed-dimension stack of $\hat\psi_{\mathrm{obs}}$ and $\hat\psi_{a_0}$ on the same
  rows. Linearity: $\mathrm{PAR} = \psi_{\mathrm{obs}} - \psi_{a_0}$. The delta method:
  $\mathrm{PAF} = \mathrm{PAR}/\psi_{\mathrm{obs}}$, with the shipped complete-data denominator rule.
  Both parents are asymptotically linear on one observational law with one outcome regression
  $E(Y\mid A,W,\Delta=1)$. Joint targeting is a pooled fluctuation with both clever covariates,
  $\Delta/\pi(A,W)$ and $\Delta 1\{A=a_0\}/(g\,\pi)$, as the shipped multi-target fits do. Separate
  targeting of each parent is also valid, because the stack needs only that each parent is
  asymptotically linear.
- **Objection search.** F20's "do not infer this construction from existing ... results" predates
  the generous rule. It is a policy sentence and not a recorded objection. **Verdict: qualifies.**
  PAF inherits "denominator bounded away from zero". In-sample first. The cross-fitted form is
  admitted only where both cross-fitted parents ship (binary outcome stacked natural course plus
  the arm-indexed stacked contract). Otherwise it stays refused under F21.

### (f) Cross-fitted clustered longitudinal TMLE

- **Refusal today.** F22 longitudinal row; `LTMLE._refuse_cross_fitted_design` refuses `id=` above
  one fold.
- **Base result.** Díaz et al. (2023), Theorem 3, p. 853, cross-fitted over a random partition
  (Section 5.2, p. 852). Read first-hand.
- **Steps.** A cluster as the unit. Whole-cluster folds make each validation fold independent of its
  training fold. The estimating equation summed over rows is a cluster-level estimating equation,
  so the curve is the cluster-summed row curve divided by $E(N)$. The in-sample clustered LTMLE
  already ships this curve (40 or more clusters). With unequal sizes, (g)'s random-size argument
  applies.
- **Inherited conditions.** Independent clusters, no interference between units, bounded cluster
  size, Theorem 3 rates and bounded ratios in the cluster count.
- **Objection search.** F22 says "No read source gives it". That is absence. Balkus, Laith and
  Hejazi (2026) and Nugent, Kakande, Chamie et al. (2024) Section 2.3 support grouped folds with
  aggregated cluster curves. Schnitzer et al. (2014) Section 3.4.1 gives the in-sample clustered
  longitudinal TMLE with a sandwich variance. None records a defect. **Verdict: qualifies.**

### (g) Clustered intervals at unequal sizes and at few clusters

- **Status today.** `unequal_cluster_plugin` (cross-fitted fit, unequal rows or weight mass) and
  `few_cluster_plugin` (fewer than 40 positive-mass clusters, in sample or cross-fitted, or in one
  reported stratum, and in-sample `LTMLE` with `id=`). See `src/cleverly/inference/cluster.py` and
  `_inference_status.py`.
- **Base results.** Wang, Park, Small and Li (2024), *JASA* 119(548), Assumption 1(b) and Theorem
  4(b) with the cross-fitting of Section 4.2. Assumption 1(b) reads: "The source population size
  $N_i$ follows an unknown distribution $\mathcal P_N$ over a finite support". The paper defines
  the individual-average estimand $\mu_I(a) = E\{\sum_j Y_{ij}(a)\}/E(N_i)$ and allows informative
  cluster size. This was read through WebFetch of PMC11795269 this session; the implementer
  re-reads it first-hand. For few clusters: Nugent, Marquez, Charlebois, Abbott and Balzer (2024),
  *Biostatistics* 25(3), the last paragraph of Section 2.2, $t$ with $J-2$ df below 40 clusters
  (already recorded first-hand). Benitez et al. (2023), Sections 3.1.2 and 3.2.1, give the same
  recommendation.
- **Steps (unequal sizes).** A cluster as the unit, with $N_j$ a cluster attribute of bounded random
  size (Wang Assumption 1(b)). The row-weighted estimator is a ratio of cluster sums, which takes
  the delta method on two cluster-level means. Wang et al. treat a cluster-level treatment and an
  AIPW estimator. The package's row-level treatment uses the same cluster-sum estimating-equation
  argument as the equal-size case that already ships. Park and Kang (arXiv:2110.07740) note that
  cluster averages equal row weighting only at equal sizes. That concerns the estimand choice, not
  validity: the package's estimand is the row-weighted one, $\mu_I$.
- **Steps (few clusters).** The $t_{J-2}$ reference adds no limit theorem. $t_{J-2}$ quantiles
  converge to the normal ones, so the asymptotic claim is unchanged, and the source recommends it
  as a finite-sample approximation. The interval is "asymptotically valid with a source-recommended
  finite-sample reference". The registered study measures finite-sample coverage, and red cells go
  to `reporting` with an owner. No margin or budget is bought.
- **Objection search.** Wang et al. Section 5 used $t$ with $m-5$ df in simulation and recommend
  machine learning only with "sufficiently large" cluster counts, e.g. $m=100$. Those are a
  finite-sample warning, not an objection; the study cells carry it. **Verdict: qualifies.**
  Confidence is high for unequal sizes, and medium for few clusters (the cells may read red).
- **Identification note (review finding 5).** A row-level treatment inherits row-level conditional
  exchangeability given `W` unchanged. Cluster size $N_j$ enters only if it confounds, and then it
  must be a covariate. X24 writes that sentence.
- **First-hand read in this PR.** Read PMC11795269 (HTML) for Assumption 1 and the $\mu_I$
  definition, and record the locators in `docs/references.md`. The WebFetch summary is not a
  locator.
- **Decisions for the X24 contract** (the contract fixes them before it declares the study, per
  R7). Proposed:
  - df: $J - 2$ for the fit, and $J_s - 2$ for each reported stratum. A contrast uses the df of
    its own cluster count.
  - minimum $J$: refuse the interval below $J = 4$ (df ≥ 2). That fit keeps `few_cluster_plugin`.
  - no simultaneous band below 40 clusters: pointwise intervals only, and the summary says so.
  - `plugin_interval` keeps the normal reference, as a labelled diagnostic.

### (h) Plug-in omitted-variable limits with a declared parametric mechanism

- **Refusal today.** F26. `_PLUGIN_LIMITS_REFUSAL` in `src/cleverly/sensitivity/omitted_variable.py`
  (line 212). `ci_lower`, `ci_upper`, `robustness_value_ci` and `rva` refuse under
  `nu2_estimator="plugin"`.
- **Base results.** Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (2026), the bound and its
  Theorem 4 limits. Saul and Hudgens (2020), *JSS* 92(2), stacked estimating equations and the
  sandwich.
- **Steps.** A stacked estimating equation of (i) the parametric mechanism score
  $s(\gamma) = X\{A - \mathrm{expit}(X\gamma)\}$ (or the multinomial score), (ii) the second-moment
  equation $\alpha(O;\gamma)^2 - \nu^2 = 0$, and (iii) the already-curved $\theta$ and $\sigma^2$.
  This gives the curve of the plug-in $\nu^2$:
  $\alpha^2 - \nu^2 + \partial_\gamma E[\alpha^2]\cdot\{-J_\gamma^{-1}s\}$. The chain rule and the
  delta method then carry it into the bound.
- **Inherited conditions.** The mechanism model is correctly specified (otherwise the plug-in
  estimates $\nu^2(\gamma^*) \ne \nu^2_0$), plus smoothness and an invertible Jacobian. Truncation
  by `g_bounds` makes $\alpha$ only almost everywhere differentiable. Either require no active clip
  at the fit or state that the derivative is zero on clipped rows.
- **Objection search.** F26 states that no source gives the curve "for every mechanism learner this
  API accepts". The arbitrary-learner case stays refused. DoubleML calls the plug-in
  "non-orthogonal". That describes the arbitrary-learner case and is not a defect of the
  parametric stack. **Verdict: qualifies,** for a declared unpenalized parametric logistic or
  multinomial mechanism only. No comparator ships it, and `nu2_estimator="doubly_robust"` already
  has limits. Orchestrator decision 4: X26 stays in beta, last in priority 1.
- **Learner constraint (review finding 6).** The bound reads the fit's own $\hat g$. The stack is
  valid only when the fit's **own** treatment learner is the declared unpenalized logistic or
  multinomial model. X26 refuses the plug-in limits for any other learner. That includes a Super
  Learner whose library contains that model. The X26 contract and the F26 narrowing both say this.

### (i) Stratified incremental targets and stratified nonlinear or continuous MSMs

- **Refusal today.** X8 (priority 3.4, "not written yet"). `CapabilityError` before any learner in
  `tmle.py` and `study.py`. `DRTMLE` also refuses a baseline stratum at a non-empty guard.
- **Base results.** Kennedy (2019), *JASA* 114(526), Section 3.1, Equation (1), and Corollaries 1-2
  for the incremental curve (the shipped point incremental). The shipped MSM projection contract
  (`docs/technical-reference/msm-projections.md`). Benkeser et al. (2017) Theorem 1 for DR-TMLE.
- **Step: a finite partition.** Restrict each marginal result to $1\{S=s\}$ for a fixed number of
  baseline strata. The stratum parameter is
  $\psi_s = E[1\{S=s\}\varphi]/P(S=s)$, so its curve follows by the delta method. The fluctuation
  uses stratum-indexed coefficients $1\{S=s\}H$, which is the construction the package already
  ships for arm, regime and shift targets. Stack across strata.
- **Objection search.** X8's "dose-indexed strata semantics" for continuous MSMs is a design note
  (baseline strata are not dose strata), not a theory gap. **Verdict: qualifies.** Pull X8 into
  priority 1 (it removes shipped refusals with a standard step), and include `DRTMLE` with strata
  (the per-stratum reduced regressions) as X8 already names it.

### (j) `discrete` C-TMLE whose declared candidate list is the full adjustment set alone

- **Status today.** `working_mechanism_plugin` on every selector strategy
  (`CTMLE._inference_status`, `src/cleverly/estimators/ctmle.py` line 653).
  `tests/unit/test_ctmle.py::TestEquivalenceWithPlainTmle` pins bit-identity with `TMLE` (in-sample,
  binary, ATE) and pins the refusal as a "deliberate over-refusal".
  `docs/technical-reference/collaborative-tmle.md` near line 203 states the reason: a key on the
  fitted path would give inference to a caller "whose candidate list happened to collapse", which
  the caller cannot predict.
- **Base result.** The ordinary TMLE interval result the package already cites for `TMLE`
  (`docs/technical-reference/point-treatment-tmle.md`).
- **Steps.** None. The caller declares one candidate before the fit. It equals the full adjustment
  set, so no selection occurs and the estimator is `TMLE`. The key reads the declared list and the
  prepared covariates only. It never reads the fitted path, which answers the RM12 reason above.
- **Witnesses.** Bit-identity of point, curve, `std_error` and `ci` against `TMLE` for every
  admitted configuration. The existing nonzero witness
  `TestTheWorkingMechanismDiagnosticMissesTheExactVariance` (a single intercept-only candidate, a
  variance ratio of 0.6345 against the exact variance) proves that a single *non-full* candidate
  must keep refusing. A new control proves that a two-candidate list whose path stops at the full
  set still refuses.
- **Evidence.** The registered `TMLE` studies cover the identical estimator. No study fits a
  single full candidate: `canonical_ctmle_selector` and `canonical_multi_arm_ctmle_selector` use
  four candidates, and their property controls use `((),)`. So no registered result moves.
  **Verdict: qualifies; implement here.**
- **Knock-on surfaces (review findings 8, 9, 11, 12).** The status key reads no fitted state.
  Several readers do not go through the status, so this PR handles each one:
  - **Readers keyed on `fitted_method`:**
    - `sensitivity/omitted_variable.py` lines 317 and 440 (`_refuse_selected_mechanism`).
      Decision: keep the method-keyed refusal for every C-TMLE fit. The omitted-variable bound
      on C-TMLE stays out of scope (F5). On an admitted fit, reword the message so that it does
      not say "selected" for a fit that selected nothing, and add a test.
    - `validation/nuisance.py` line 808: verify the report reads correctly with one candidate.
    - `assessment.py` line 306 and `_simulated_confounding_request.py` line 440: verify only.
  - **Refutation refit.** `refute.py` line 2099 refits on `with_extra_covariate`.
    `CTMLE._configured_for_refit` (`ctmle.py` lines 1159-1190) extends `ordering` only. Extend it
    so that a `discrete` fit appends each added covariate to every candidate, by the same rule.
    Test that the refit of an admitted fit is bit-identical to the `TMLE` refit on the same data.
    Check that placebo, subset and bootstrap replicates keep the admitted status.
  - **X20 `logistic_plugin`.** On an admitted fit it stays a diagnostic with no inferential name.
    After the merge, re-run X20's C-TMLE test files. Adapt any X20 test that uses a one-candidate
    discrete fit.
  - **Simultaneous band.** `tmle.py` line 1514 builds the band from the status, so an admitted fit
    with two or more estimands now builds one. The probe compares it against `TMLE`.
  - **Unknown candidate name.** `ctmle.py` line 1350 raises `ValueError` from `list.index`, which
    is a crash and not a refusal. Not for this PR. The key compares names before any fit and does
    not depend on that path.

### (k) X17 part (d): cross-fitted per-arm scalar design (implicit part)

- **Base result.** Benkeser, Cai and van der Laan (2020), Theorem 1. Section 3.1 builds the
  cross-validated variance with fold-learned outcome and adaptive propensity. Appendix D "sketches
  a cross-validated C-TMLE" (`docs/references.md` near line 950).
- **Step.** Cross-fitted nuisances with one pooled coefficient per arm, which is the Zheng and van
  der Laan (2011) CV-TMLE argument the package uses everywhere. Cross-fitting replaces Theorem 1's
  empirical-process condition. The update is pooled, so the "fold-local update" failure does not
  apply.
- **Source read (review finding 1).** The reviewer read Appendix D of the author preprint
  arXiv:1901.05056, "Cross-validated CTMLE" on preprint pp. 25-26 (saved as
  `_x18_bcvdl_preprint.pdf`). It has fold-trained $\bar Q^0_{n,v}$ and
  $\bar G^0_{n,v}(\cdot\mid\bar Q^0_{n,v})$ and one $\epsilon_n$ "found by pooling over the
  validation samples". It states "we can avoid the Donsker class condition in regularity condition
  (iv)", and that the proof is "completely analogous to" the CV-TMLE proof of Zheng and van der
  Laan (2011), combined with Appendix E. So the source states the step itself, and its pooled
  coefficient matches X17(d)'s design.
- **Verdict: qualifies, high confidence.** Locator: preprint pp. 25-26, Appendix D,
  "Cross-validated CTMLE"; one pooled $\epsilon_n$; it replaces condition (iv). Record this in
  X17's (d) row, naming the locator and the pooled-coefficient match. The X17 implementer takes
  the final page numbers from the published Supplement A.

### Read first-hand vs not

| source | this session |
| --- | --- |
| Díaz, Williams, Hoffman, Schenck (2023), Sections 2, 4, 5.2, Theorems 1 and 3 | first-hand, local published PDF |
| `drtmle` 1.1.2 `R/estimate.R`, `R/fluctuate.R`, `R/drtmle.R` at `538a3a2` | first-hand, fetched raw |
| Benkeser et al. (2017) setup and Theorem 1 | WebFetch summary (PMC5793673); the repository records an earlier first-hand read |
| Wang, Park, Small, Li (2024) Assumption 1, Theorem 4, Section 4.2 | WebFetch summary (PMC11795269); the repository records an earlier first-hand read |
| Benkeser, Cai, van der Laan (2020), preprint Appendix D | first-hand by the reviewer (`_x18_bcvdl_preprint.pdf`, pp. 25-26) |
| `drtmle` `R/drtmle.R` line 207 (`DeltaA = as.numeric(!is.na(A))`) | first-hand by the reviewer |
| Díaz and van der Laan (2017); Díaz, Carone, van der Laan (2016); Nugent et al. (2024); Benitez et al. (2023); Kennedy (2019); Chernozhukov et al. (2026); Saul and Hudgens (2020) | not re-read. The plan relies on the `docs/references.md` records of earlier first-hand reads. Each follow-up row re-reads its own sources before it writes its contract. Wang et al. (2024) is read first-hand in this PR (checklist) |

---

## 2. PR split

### This PR (X18) ships

1. **Verdicts, in two places (orchestrator decision 2; review finding 13).**
   - **The contract of each owning roadmap row.** The Eligibility condition "a written record"
     requires the base result, each step and the argument there.
   - **A persistent page,** `docs/technical-reference/natural-extension-verdicts.md`, added to
     `docs/technical-reference/index.md` and its toctree. It is written in STE, with the table as
     the primary device. Columns: part; refusal; base result and exact locator; steps and the
     Eligibility row each uses; objection search and result; verdict; owning row.
     - An unshipped part reads as an eligibility verdict, not a capability ("qualifies for
       implementation under X23"). The Definition of done forbids presenting a proposal as a
       release claim.
     - Part (j) reads as shipped and links to `collaborative-tmle.md`.
     - Part (k) names X17.
     - The page carries the pointer to the roadmap commit that last held the X18 section
       (finding 14).
     - Each delivering PR later updates the "owning row" column, so the page stays current.

   (j)'s contract also goes into `collaborative-tmle.md`, because it ships. The X18 roadmap section
   is deleted.
2. **Roadmap restructure.**
   - Delete the X18 row and section.
   - Move F1, F4 and F20 into the main grid. They keep their IDs and headings, so anchors and
     source citations stay valid. Move each section to "Detailed implementation contracts",
     rewritten as a contract.
   - Add X23 for (a)+(b), X24 for (g), X25 for (f) and X26 for (h). IDs X23-X26 are unused in the
     file history (checked with `git log -S`).
   - Narrow F5 (drop the observational missing outcome and the missing treatment; point to X23),
     F22 (keep the C-TMLE row only; point the longitudinal row and both boundaries to X24 and X25),
     and F26 (arbitrary learners only; point to X26).
   - Move X8 to priority 1 with readiness "published support; finite-partition extension". The
     label links to the verdict page. No label names X18, which leaves the file (finding 14).
   - Record the (k) verdict in X17 (d).
   - Renumber priority 1 (see the order below). Remove 3.4 and shift 3.5 onward up by one.
   - Each moved or new section carries, in this order (finding 16):
     1. the base result with its exact locator;
     2. each step with its argument;
     3. the objection search and its result;
     4. the inherited conditions;
     5. acceptance, with the nonzero witnesses and the registered study.

     Each narrowed source row (F5, F22, F26) says which part moved and to which ID.
   - The roadmap intro's record sentence ("RM8 to RM33 ... commit `4ce96cda`") gains the
     pre-deletion commit for X18. The verdict page carries the same pointer.
3. **Part (j) implementation.** The status change, tests, and docs.
4. **Reader-facing taxonomy and messages** that the verdicts contradict:
   - The scope-and-refusals rows for these parts move from "a different question" or "waiting on
     published theory" to [not written yet](technical-reference/scope-and-refusals.md#not-written-yet)
     with the new row link.
   - The `longitudinal-tmle.md` row at line 308.
   - The `dr-tmle/supported-estimands.md` refused rows.
   - The refusal message sentences that claim "unsupported by the published theorem" or name a
     moved ID (`drtmle.py` near lines 1162-1171; the F22 status records `reopened_by` move to X24
     or X25 in `_inference_status.py`; the F26 refusal names X26 for the parametric case).

### Follow-up beta PRs (recommended order, after X20 at 1.1 and X18 at 1.2)

| new priority | row | scope sketch | dependencies |
| ---: | --- | --- | --- |
| 1.3 | **F4** multi-arm missing-outcome DR-TMLE (armwise) | Loop the shipped binary randomized D&vdL construction over arms with one-vs-rest $g_A$ and per-arm $g_\Delta$ and five reductions. Stack the curves; add contrasts. Lift the `n_arms != 2` refusal for randomized or known probabilities. At K = 2, keep the shipped binary estimator, pinned bit-identical. Exact-law witnesses per arm. A mutation that feeds another arm's column fails. New registered study: three-arm randomized MAR law, with coverage, SE calibration, joint coverage and null-size cells | none |
| 1.4 | **X23** composite-indicator missing-data DR-TMLE ((a)+(b)) | Route an observational `delta=` fit and a missing-treatment fit (binary and multi-arm) to the Benkeser construction on $C_a = \Delta_A\Delta_Y1\{A=a\}$. Use one binary composite mechanism per arm, with no shared multinomial and no renormalization (Section 1 (a), finding 3). Follow the routing rule there. Data layer: admit a NaN treatment, derive $\Delta_A$, and refuse every non-arm target by name. A nonzero witness for each of $\Delta_A$ and $\Delta_Y$. A regression test for the drtmle line 1177 discrepancy. Registered truth-based study (observational MAR outcome; MAR treatment); optional drtmle comparison | F4 (shares the multi-arm missing path and study helpers) |
| 1.5 | **F20** missing-outcome PAR/PAF | A joint fit of `ey_obs` and the reference arm with missing outcomes. Pooled fluctuation with both covariates, a same-row stack, linearity and the delta method, and the shipped PAF denominator rule. Exact reduction to complete-data PAR/PAF when $\Delta\equiv1$. Response-score witnesses on both paths. Covariance and denominator mutation controls. Registered study on both scales. Audit the post-fit capabilities | none |
| 1.6 | **X8** stratified incremental, MSM and DR-TMLE strata ((i)) | Stratum-indexed fluctuation for incremental, nonlinear and continuous MSM targets, and stratum-restricted reduced regressions for `DRTMLE`. `CausalStudy.identify` admits them. Per-stratum exact witnesses; a mutation that pools strata fails. Registered study (reuse the RM36 strata cell design) | the strata study that RM36 registers. After the merge, take its link from main; do not name RM36, which leaves the file (finding 15) |
| 1.7 | **X24** clustered intervals at unequal sizes and few clusters ((g)) | Unequal sizes: replace `unequal_cluster_plugin` with the ratio-of-cluster-sums curve for cross-fitted `TMLE` and `DRTMLE`, with bounded size stated. Few clusters: a `t` reference with $J-2$ df (per stratum $J_s-2$) for clustered `TMLE`, `DRTMLE` and in-sample `LTMLE`. Fix the df, the minimum $J$, the band policy and the `plugin_interval` reference as Section 1 (g) proposes. Write the informative-size sentence. Retire or narrow both statuses. Registered study at unequal sizes (informative and non-informative) and at J ∈ {10, 20, 30}. Declare red-cell reporting before the run | none |
| 1.8 | **X25** cross-fitted clustered LTMLE ((f)) | Whole-cluster folds for `LTMLE` cross-fitting. Cluster-summed recursion curve, inheriting X24's unequal-size and few-cluster rules. Lift `_refuse_cross_fitted_design` for `id=`. Registered clustered cross-fitted longitudinal study. The contract says it inherits X24's rules and cannot ship before X24 | X24 |
| 1.9 | **F1** known stochastic categorical longitudinal policies ((c)) | A per-node known policy density $q_t(\cdot\mid h_t)$ (a `Stochastic`-like node with `density_kind="known"`) inside `DynamicRegimen`. The recursion evaluates $\sum_j q\,m(j,\cdot)$, and the cumulative ratio uses $q/g$. Exact-law Gateaux witness with a nonzero non-degenerate $q$. Mutations: a selected column instead of the ratio, and a dropped node. Reduction to the deterministic regimen when $q$ is a point mass. Registered study; `lmtp` has no direct comparator | none; lays the node-ratio machinery that X12(b) and X19 reuse |
| 1.10-1.18 | X12, X13, X15, X17 (with the (k) verdict), X16, X4, X14, X19, X22, X21, in their current relative order | unchanged | unchanged |
| 1.19 | **X26** plug-in OVB limits with a declared parametric mechanism ((h)) | A mechanism-score interface for an unpenalized `LogisticRegression` (binary and multinomial). Stacked sandwich for $(\gamma,\nu^2)$ and the chain rule into the bound. Open `ci_lower`, `ci_upper`, `robustness_value_ci` and `rva` only when the fit's **own** treatment learner is that model; a Super Learner that contains it is refused. Exact-law Jacobian witness; a mutation that drops the $\gamma$ term fails. Registered coverage study | none. In beta, last (orchestrator decision 4) |

Orchestrator decision 3 adopts this order: the new rows go before X12, and X26 is last.

---

## 3. Checklist for THIS PR

Implementation starts after RM36 and X20 merge. If X20 lags behind this implementation, X18 may
merge first; X20 then redoes a one-row roadmap conflict and the `collaborative-tmle.md` paragraph.

Preparation
- [ ] `git fetch origin && git merge origin/main` in the worktree. Resolve nothing by hand in
      `docs/roadmap.md` yet: take main's version, then apply this PR's roadmap edits last (below).
- [ ] Use the worktree venv `<wt>/.venv/Scripts/python.exe`. Assert that `cleverly.__file__` is
      under the worktree.
- [ ] After the merge, run these re-checks (finding 18):
  - [ ] Re-run the strategy- and method-keyed reader grep:
        `grep -rn "is_selector_strategy\|collaborative_tmle\|fitted_method" src/cleverly`. X20's
        `contrast`, `ratio_contrast` and `logistic_plugin` should read the status.
  - [ ] Find the X20 C-TMLE tests (`grep -rln "logistic_plugin\|strategy=\"discrete\"" tests`) and
        run them.
  - [ ] Re-read X8's dependency cell for the strata-study link that RM36 introduced.
- [ ] Read PMC11795269 first-hand (Assumption 1, the $\mu_I$ definition, Theorem 4, Section 4.2).
      Record the locators.

Part (j): probe, then implement
- [ ] Write a probe script in the plans dir (not the repo). For each configuration, compare
      `CTMLE(strategy="discrete", candidates=[full])` with `TMLE` at the same learners and seeds.
      Compare point, curve, and `plugin_std_error` against `std_error`, at `abs=1e-12`.
      Configurations:
  - in-sample binary;
  - multi-arm;
  - `cross_fit=True`;
  - fixed weights;
  - `delta=` (missing outcome);
  - estimands `ey`, `ate`, `rr` and `or`;
  - `simultaneous=True` with two or more estimands, comparing the band `ci` (finding 12);
  - `repeats>1`;
  - `n_bootstrap`.

  Admit only the configurations that are bit-identical. Every other configuration keeps
  `working_mechanism_plugin`, and the contract states why.
- [ ] Resolve what "full adjustment set" means. Candidate names may be raw columns, while
      `CausalData.covariate_names` holds encoded names (`_encode_covariates`). Compare like with
      like, by set equality, with no fit. A duplicate entry (`[full, full]`) counts as two
      candidates, so it refuses. Do not route the key through `ctmle.py` line 1350
      (`list.index`).
- [ ] Change `CTMLE._inference_status`. If the strategy is `discrete`, there is one candidate, its
      set equals the full adjustment set, and the configuration is admitted, return
      `super()._inference_status(data)`. Otherwise keep the current branch. Update the docstring
      (line 653 onward).
- [ ] Extend `CTMLE._configured_for_refit` (lines 1159-1190). For a `discrete` fit, append each
      covariate that `data` adds to every candidate, in `data` order, with one docstring sentence
      (finding 9).
- [ ] `sensitivity/omitted_variable.py` lines 191, 317 and 440: keep the refusal for every C-TMLE
      fit. Reword it so that it does not say "selected" for an admitted fit that selected nothing
      (finding 8).
- [ ] Verify `validation/nuisance.py` line 808 with one candidate. Verify `assessment.py` line 306
      and `_simulated_confounding_request.py` line 440. Change nothing unless a reading is wrong.
- [ ] Walk the remaining readers and check that each follows the status: summary, the `to_frame`
      renames, the simultaneous band, E-value, `tipping_gamma`, `truncation_curve`,
      `missingness_tilt`, capability rows, assessment notes, and X20's `logistic_plugin` (it stays
      a diagnostic; finding 11).
- [ ] `variable_importance()` on an admitted fit: it works by an explicit rule, or it refuses
      before the first fit with a named reason. Fix any crash here.
- [ ] `NON_INFERENTIAL["working_mechanism_plugin"].reason` in `src/cleverly/_inference_status.py`:
      add one sentence that states the exception. Update the tests that pin the text.

Tests
- [ ] `tests/unit/test_ctmle.py::TestEquivalenceWithPlainTmle`: replace
      `pytest.raises(CapabilityError)` on `.ci` with equality of `ci`, `pvalue` and `std_error`
      against `TMLE`. Rewrite the "deliberate over-refusal" comment.
- [ ] Parametrize that identity over every admitted configuration from the probe, the band case
      included.
- [ ] Add nonzero refusal controls:
  - [ ] A single non-full candidate refuses. Reference the existing intercept-only witness.
  - [ ] A two-candidate list whose selected path ends at the full set refuses. Assert that the
        selection picked the full set, so the control cannot pass vacuously.
  - [ ] `[full, full]` refuses.
  - [ ] Each non-admitted configuration refuses.
- [ ] Add the status-source control (finding 10):
  - [ ] Call `_inference_status(data)` on an unfitted estimator, and assert that it equals the
        status stamped on the fit.
  - [ ] Monkeypatch a key that reads the fitted path, and show that the two-candidate control then
        wrongly passes.
- [ ] Add the refit identity: `random_common_cause` on an admitted fit gives replicates that are
      bit-identical to the `TMLE` refit on the same data and keep the admitted status. The
      placebo, subset and bootstrap replicates keep the admitted status.
- [ ] Add an omitted-variable test: the admitted fit still refuses, and the message does not say
      "selected".
- [ ] Add a `variable_importance` test on the admitted fit.
- [ ] Update `tests/unit/test_inference_status_registry.py` and the capability-row tests.
- [ ] Update the pinned texts of the messages that change: `test_documentation_links.py`,
      `test_cluster_status.py`, `test_longitudinal_cluster_status.py`,
      `test_omitted_variable_refusals.py`, and the drtmle missing-outcome tests.
      `test_documentation_links.py` checks that every cited roadmap ID exists and covers the new
      verdict page's links.

Docs (STE: one idea per sentence; tables for parallel content)
- [ ] New page `docs/technical-reference/natural-extension-verdicts.md` (Section 2, item 1). Add it
      to `docs/technical-reference/index.md` and its toctree. Write each unshipped part as
      "qualifies for implementation under <ID>". Add the pointer to the pre-deletion roadmap
      commit.
- [ ] `collaborative-tmle.md`: replace "One configuration is refused more than it needs to be" with
      the (j) contract. Give the base result; the argument (no selection, declared before the fit,
      a key that reads the declared list); the admitted configurations; the refit rule; and the
      evidence (identity tests and the `TMLE` registered studies).
- [ ] `scope-and-refusals.md`:
  - [ ] line 60: drop "A `discrete` fit with one full-adjustment candidate is refused too";
  - [ ] lines 49 and 401: X23 and F1, marked "not written yet";
  - [ ] line 403 (`DRTMLE` with `delta=` above two arms): from "waiting on published theory" to
        "not written yet; F4";
  - [ ] the paragraph at line 406 ("A source could close two entries"): rewrite it, because the
        `DRTMLE` entry is no longer source-gated;
  - [ ] every other row for parts (a)-(i).
- [ ] `dr-tmle/supported-estimands.md`: the refused rows, including "observational treatment with
      `delta=`" (to "not written yet; X23") and the multi-arm `delta=` row (to F4).
- [ ] `cv-tmle.md`: the "Grouped folds" paragraph ("No source covers cross-fitted longitudinal TMLE
      with whole-cluster folds") and the four-condition table. Point to X24 and X25; the refusal
      stays until those rows ship. Add the reopening row IDs to the unequal-size and few-cluster
      sentence.
- [ ] `inference.md` status table: the line-86 row, and the "reopened by" entries of the cluster
      rows (X24, X25).
- [ ] `longitudinal-tmle.md` line 308. The `point-treatment-tmle.md` and `validation-methods.md`
      anchors from the grep (`x18-natural`, `#f1-`, `#f4-`, `#f20-`, `#f22-`, `#f26-`, `#f5-`,
      `#x8-`).
- [ ] `docs/references.md` additions:
  - [ ] Díaz et al. (2023) randomizer locators: Section 2, p. 849; Section 4, p. 850.
  - [ ] `drtmle` entry: `R/fluctuate.R` lines 28, 98 and 169-171; `R/drtmle.R` line 207; the
        `R/estimate.R` lines 1176-1178 discrepancy.
  - [ ] Wang et al. (2024): Assumption 1(b) and the $\mu_I$ definition, from the first-hand read.
  - [ ] Benkeser, Cai and van der Laan (2020): the preprint Appendix D locator (pp. 25-26) and its
        quoted statements.
- [ ] `evidence.md` C-TMLE variants paragraph (near line 99): one sentence on the (j) identity.
- [ ] Prose ledger:
  - [ ] Run `python -m tests.prose` and review every finding.
  - [ ] Run `python -m tests.prose --update`.
  - [ ] Judge each retained finding in `tests/prose-report.md`.

Roadmap (`docs/roadmap.md`; do this last, on main's merged version)
- [ ] Delete the X18 row (1.2) and the `### X18` section.
- [ ] Insert and renumber priority 1 as in Section 2 (decision 3). Remove 3.4 and shift 3.5 onward
      up by one.
- [ ] Set the readiness labels. Each one links to the verdict page instead of naming X18:
  - F4: "published support; armwise extension".
  - X23: "published support; indicator-reduction extension".
  - F20: "published support; stack extension".
  - X8: "published support; finite-partition extension".
  - X24 and X25: "published support; cluster-as-unit extension".
  - F1: "published support; known-weight extension".
  - X26: "published support; stacked-equation extension".
- [ ] Write each new or moved contract in the five-part order (finding 16), with the specific
      sentences from Section 1:
  - X23: construction, routing, MAR conditions, composite positivity;
  - F4: K = 2;
  - X24: informative size, df, minimum $J$, band, `plugin_interval`;
  - X25: inherits X24, and cannot ship before X24;
  - X26: the fit's own learner;
  - F1: the step wording and conditions (i)-(iii).
- [ ] Future grid: remove F1, F4 and F20, and move their sections under "Detailed implementation
      contracts" with their headings unchanged (decision 1). Narrow F5, F22 and F26. Each narrowed
      row names the part that moved and its new ID. F26 states the own-learner rule.
- [ ] X17 (d) row: the (k) verdict with the Appendix D locator and the pooled-coefficient match.
- [ ] X8 dependency: the strata-study link from main.
- [ ] Add the pre-deletion X18 commit to the intro's record sentence.
- [ ] Confirm that `grep -rn "X18" docs src tests` returns only the verdict page's historical
      pointer. Confirm that `test_documentation_links` passes.

Checks
- [ ] `ruff format .` and `ruff check .` over the tree.
- [ ] mypy as configured.
- [ ] Fast suite: `pytest -q -n auto --dist loadgroup`.
- [ ] `python -m tests.prose`, with the ledger clean.
- [ ] `nox -s docs` (`-W`).
- [ ] Studies: none regenerated, and the budget is none.
  - No registered study fits a single full candidate.
  - The refit-rule change reaches only `discrete` fits that refit with an added covariate.
    `canonical_ctmle_selector` and `canonical_multi_arm_ctmle_selector` use four candidates: check
    whether either runs `random_common_cause`. If one does, its candidates gain the noise column.
    That is result-determining, so regenerate that study once, last, and declare the reporting
    policy first. Planning grep: none of the four C-TMLE selector study or property modules
    references `random_common_cause` or `refute`. Re-run that grep after the merge.
  - The changed Python module text has no gated hash. No container or R-runner hash changes.
- [ ] Write the PR body per `docs/development/pull-requests.md`, with the verdict table and the
      follow-up list.

---

## 4. Risks and open questions (resolved)

- **R1. Where the verdicts live.** Resolved by decision 2: the owning contracts and the persistent
  page `natural-extension-verdicts.md`.
- **R2. F IDs in the main grid.** Resolved by decision 1: keep F1, F4 and F20.
- **R3. Roadmap merge conflicts.** Merge after RM36 and X20. Take main's roadmap, and apply this
  PR's edits last. If X20 lags, X18 may go first (finding 18).
- **R4. (j) admitted configurations.** The probe decides. Admit only bit-identical
  configurations.
- **R5. (j) knock-on surfaces.** These are enumerated in Section 1 (j) and the checklist: the
  method-keyed readers, the refit rule, the band, `variable_importance`, and X20 `logistic_plugin`.
  Any crash found is fixed here.
- **R6. (h) value.** Resolved by decision 4: in beta, last in priority 1.
- **R7. (g) few-cluster cells may read red.** The X24 contract fixes the df, the minimum $J$, the
  band and the `plugin_interval` reference before it declares the study. Declare `reporting` and an
  owner before the run.
- **R8. (c) estimator choice.** Ship the integrated estimator. The recorded-randomizer form is the
  cross-check (same limit on one law).
- **R9. Unread sources.** Appendix D is now read (finding 1). Wang et al. are read first-hand in
  this PR. The other bases rest on recorded earlier reads, and each follow-up row re-reads its own.
- **R10. Message churn.** Fix the refusal sentences that the verdicts contradict, here, and keep
  the change small.
- **R11. The refit rule moves a study.** The planning grep found no selector study that refutes.
  The checklist re-runs that grep after the merge, and the regenerate-once-last rule applies if it
  finds one.

## Review disposition

All 18 findings of `X18-plan-review.md` are adopted. None is rejected.

| finding | disposition | where |
| --- | --- | --- |
| 1 | adopted: (k) high confidence, with the Appendix D locator | Section 1 (k); verdict table; R9 |
| 2 | adopted: step wording, conditions (i)-(iii), F1 label | Section 1 (c); roadmap checklist |
| 3 | adopted: binary composite per arm, routing, MAR conditions; `R/drtmle.R` line 207 | Section 1 (a); X23 row |
| 4 | adopted: K = 2 keeps the binary estimator, pinned | Section 1 (d); F4 row |
| 5 | adopted: informative-size sentence; first-hand Wang read in this PR; X24 decisions proposed | Section 1 (g); checklist |
| 6 | adopted: own-learner rule | Section 1 (h); X26 row; F26 narrowing |
| 7 | adopted: inherited conditions in each contract; X25 after X24 | X25 row; roadmap checklist |
| 8 | adopted: method-keyed readers enumerated; omitted-variable message; tests. I verified the code at `omitted_variable.py` 317/440, `nuisance.py` 808 and `assessment.py` 306 | Section 1 (j); checklist |
| 9 | adopted: `_configured_for_refit` extends candidates. I verified that lines 1159-1190 extend `ordering` only and that `refute.py` 2099 adds the column | checklist; R11 |
| 10 | adopted: the unfitted-status control replaces the wrong alternative | Tests |
| 11 | adopted: `logistic_plugin` stays a diagnostic; re-run X20 tests | Section 1 (j); Preparation |
| 12 | adopted: band in the probe; key independent of `list.index` | checklist |
| 13 | adopted, with decision 2: the verdict page | Section 2, item 1; Docs |
| 14 | adopted: labels link the page; X18 commit pointer | Section 2, item 2; Roadmap |
| 15 | adopted: strata-study link from main | X8 row; Preparation |
| 16 | adopted: the five-part contract order | Section 2, item 2; Roadmap |
| 17 | adopted: the extra docs rows (`scope-and-refusals` 403/406, `supported-estimands`, `cv-tmle`, `inference`). I verified line 403 in the worktree | Docs |
| 18 | adopted: post-merge re-checks; the fallback order | Preparation; R3 |

## Orchestrator decisions (2026-10-02)
1. Keep the F IDs (F1, F4, F20) when they move into the main grid; the roadmap rule says IDs never change.
2. Record verdicts in the owning row contracts AND on a persistent technical-reference page (rows leave the roadmap on delivery, so the verdict record must survive there).
3. New rows go before X12, in the recommended order.
4. Keep (h)/X26 in beta, ordered last within priority 1.
