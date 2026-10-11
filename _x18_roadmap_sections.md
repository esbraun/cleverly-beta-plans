### F4. Multi-arm missing-outcome DR-TMLE

`delta=` under `guard=("Q", "g")` refuses more than two treatment arms
(`src/cleverly/estimators/drtmle.py`, the multi-level check in `DRTMLE._check_drtmle`). This item
implements the armwise form. The [natural-extension verdicts](technical-reference/natural-extension-verdicts.md)
record the review as part (d).

| item | contract |
| --- | --- |
| base result | Díaz and van der Laan (2017), Theorem 2, page 20 of the arXiv v1 manuscript. It is a scalar result for one arm indicator. Their application estimates each arm mean with its own indicator (Figure 1, pages 9–10) |
| steps | an indicator reduction to $1\{A = a\}$ for each arm, with that arm's own $g_A(a \mid W)$, $g_\Delta(a, W)$ and five reductions. Theorem 2 then applies to each arm as stated. A fixed-dimension stack of the arm curves on the same rows gives the joint curve. Linearity gives each difference, and the delta method gives each ratio |
| objection search | the paper gives no joint inference across arms, which is an absence and not an objection. A separate logistic tilt of $P(A = a \mid W)$ for each arm (Step 3, page 19) need not stay compatible with one multinomial mechanism, because each arm's Theorem 2 reads only its own column. The shipped complete-data multi-arm `DRTMLE` tilts each column on its own (`src/cleverly/fluctuation/mechanism.py`), as `drtmle` `R/fluctuate.R` does. Page 26 concerns cross-fitting, not arms |
| inherited conditions | randomized treatment or `treatment_probabilities=`; an outcome missing at random given $(A, W)$; positivity of each arm and of observation; the Theorem 2 rate conditions for each arm |
| scope | in sample, at `guard=("Q", "g")`. At two arms the shipped binary estimator stays unchanged, so the registered binary study still covers two arms. The armwise tilts apply at three or more arms only. An observational fit goes to [X23](#x23-composite-indicator-missing-data-dr-tmle). The cross-fitted fit stays refused under [F21](#f21-other-missing-outcome-cv-tmle-variants) |

Acceptance:

- an exact-law witness for each arm on a three-arm law with a missing outcome;
- a mutation control that feeds another arm's column to an arm's tilt and fails;
- a test that the two-arm fit is bit-identical to the shipped binary estimator;
- a registered study on a three-arm randomized law with a missing outcome, with coverage,
  standard-error calibration, joint-coverage and null-size cells.

### X23. Composite-indicator missing-data DR-TMLE

An observational `DRTMLE` fit with `delta=` refuses unless `randomized=True` or
`treatment_probabilities=` (`src/cleverly/estimators/drtmle.py`). A missing treatment value raises
`DataError` (`src/cleverly/data/validate.py` for a numeric column, `src/cleverly/data/causal_data.py`
for any other column). This item covers both with one construction. The
[natural-extension verdicts](technical-reference/natural-extension-verdicts.md) record the review
as parts (a) and (b).

| item | contract |
| --- | --- |
| base result | Benkeser, Carone, van der Laan and Gilbert (2017), *Biometrika* 104(4), Section 3.2, Theorem 1. It is a result for $\psi = E\{\bar Q(1, W)\}$ on $O = (W, A, Y)$ with a binary $A$ (Section 2.1) |
| step | an indicator reduction. Replace $A$ by the composite $C_a = \Delta_A \Delta_Y 1\{A = a\}$ and use $O' = (W, C_a, C_a Y)$. Theorem 1 then applies as stated. The mechanism is $g_a(W) = P(C_a = 1 \mid W)$, and double robustness holds between $\bar Q$ and $g_a$ |
| identification | $E\{Y(a)\} = E[E\{Y \mid A = a, \Delta_A = 1, \Delta_Y = 1, W\}]$ under consistency, $Y(a) \perp A \mid W$, $Y(a) \perp \Delta_A \mid A, W$ and $Y \perp \Delta_Y \mid A, \Delta_A = 1, W$. The missingness of $A$ may depend on $A$ and $W$, because the fit regresses the composite mechanism directly |
| objection search | Benkeser et al. (2017) mention no missing data and no caveat about coarsening. Díaz and van der Laan (2017) do not establish the observational composition, which is an absence. `drtmle` 1.1.2 uses the same indicator (`R/fluctuate.R` line 28) |
| inherited conditions | the three independence conditions above; composite positivity $P(C_a = 1 \mid W) > \delta$; `W` complete on every row; the Theorem 1 rate conditions |

The construction:

- one binary mechanism regression for each arm on $C_a$, or the `drtmle` factorization
  $P(\Delta_A \mid W)\,P(A = a \mid \Delta_A = 1, W)\,P(\Delta_Y \mid \Delta_A = 1, A = a, W)$;
- no multinomial and no renormalization. The composites of the arms do not partition the rows. A
  row with $\Delta_A \Delta_Y = 0$ belongs to no arm, so $\sum_a P(C_a = 1 \mid W) < 1$, and the
  shipped shared categorical mechanism does not apply;
- an outcome regression on the rows with $C_a = 1$;
- reduced regressions conditioned on the composite $g_a$;
- a missing treatment coded as a missing value, as `drtmle` `R/drtmle.R` line 207 codes it.

| fit | construction |
| --- | --- |
| `delta=` with `randomized=True` or `treatment_probabilities=`, and an observed treatment | Díaz and van der Laan (2017), unchanged |
| `randomized=True` or `treatment_probabilities=` with a missing treatment | `CapabilityError` by name, because Díaz and van der Laan observe the treatment on every row |
| an observational fit with `delta=`, a missing treatment, or both | the composite construction |

The fit is in sample only. The cross-fitted missing-outcome DR-TMLE stays refused under
[F21](#f21-other-missing-outcome-cv-tmle-variants). The data layer admits a missing treatment only
for targets that read the arm indicator: arm means and contrasts on `DRTMLE` at every `guard`, and
on `TMLE`. ATT, ATC, PAR, PAF, shift, incremental, regime, MSM, controlled-direct-effect,
C-TMLE, cross-fitted and `LTMLE` fits refuse a missing treatment by name.

Acceptance:

- a nonzero witness for each of $\Delta_A$ and $\Delta_Y$, on an exact law where each mechanism
  moves the estimate;
- a regression test that a row with $\Delta_A = 0$ and a coded treatment never enters a reduced
  regression. `drtmle` `R/estimate.R` lines 1177-1178 filter on `trainDeltaY` twice, so `DeltaA`
  is absent from that subset;
- a mutation control that renormalizes the composite mechanisms over the arms and fails;
- a registered truth-based study with an observational outcome and a treatment, each missing at
  random. A `drtmle` comparison is optional.

### F20. Missing-outcome attributable effects

PAR and PAF refuse a missing outcome (`population_intervention_refusal` in
`src/cleverly/targets/population_intervention.py`, raised from `tmle.py` and `study.py`). The
[natural-extension verdicts](technical-reference/natural-extension-verdicts.md) record the review
as part (e).

| item | contract |
| --- | --- |
| base results | Díaz, Carone and van der Laan (2016), for the natural-course mean with an outcome missing at random. It ships as `ey_obs`, and Equation (3) gives its remainder. The shipped observational missing-outcome arm mean, with Díaz and van der Laan (2017), Section 2.1 and Equation (1), and Gruber and van der Laan (2012), Section 2.3 |
| steps | a fixed-dimension stack of $\hat\psi_{\mathrm{obs}}$ and $\hat\psi_{a_0}$ on the same rows. Linearity gives $\mathrm{PAR} = \psi_{\mathrm{obs}} - \psi_{a_0}$. The delta method gives $\mathrm{PAF} = \mathrm{PAR}/\psi_{\mathrm{obs}}$, with the shipped complete-data denominator rule. Joint targeting is one pooled fluctuation with both clever covariates, $\Delta/\pi(A, W)$ and $\Delta 1\{A = a_0\}/(g\,\pi)$. Separate targeting of each parent is valid too, because the stack needs only that each parent is asymptotically linear |
| objection search | the earlier text of this item said not to infer the construction from existing results. That was a policy sentence and not a recorded objection. No read source records a defect |
| inherited conditions | the conditions of both parents on one observational law, with one outcome regression $E(Y \mid A, W, \Delta = 1)$; treatment and response positivity; a PAF denominator bounded away from zero |
| scope | in sample first. The cross-fitted form is admitted only where both cross-fitted parents ship: the binary-outcome stacked natural course and the stacked arm-indexed contract. Otherwise [F21](#f21-other-missing-outcome-cv-tmle-variants) keeps the refusal |

Acceptance:

- an exact reduction to complete-data PAR and PAF when $\Delta \equiv 1$;
- nonzero response-score witnesses on the natural-course and the reference paths;
- covariance and denominator mutation controls;
- a registered study on both attributable scales;
- an audit of every post-fit capability, which keeps each unsupported assessment unavailable with
  a target-specific reason.

### X8. Stratified incremental and MSM targeting

Ordinary TMLE refuses stratified incremental targets and stratified nonlinear or continuous MSMs.
DR-TMLE refuses a baseline stratum at a non-empty `guard`, because its reduced regressions add a
second targeting equation for the `mean` group. Each refusal raises `CapabilityError` before any
learner, and `CausalStudy.identify` refuses the incremental and MSM compositions. The refusal
taxonomy records these refusals as
[not written yet](technical-reference/scope-and-refusals.md#not-written-yet). The
[natural-extension verdicts](technical-reference/natural-extension-verdicts.md) record the review
as part (i).

| item | contract |
| --- | --- |
| base results | Kennedy (2019), *Journal of the American Statistical Association* 114(526), Section 3.1, Equation (1), and Corollaries 1 and 2, for the incremental curve. The shipped [MSM projection](technical-reference/msm-projections.md) contract. Benkeser, Carone, van der Laan and Gilbert (2017), Theorem 1, for DR-TMLE |
| step | a finite partition. Restrict each marginal result to $1\{S = s\}$ for a fixed number of baseline strata. The stratum parameter is $\psi_s = E[1\{S = s\}\varphi]/P(S = s)$, so its curve follows by the delta method. The fluctuation uses stratum-indexed coefficients $1\{S = s\} H$, the construction that the package ships for arm, regime and shift targets. The strata stack |
| objection search | the earlier note on "dose-indexed strata semantics" for continuous MSMs is a design note: baseline strata are not dose strata. It is not a theory gap |
| inherited conditions | the conditions of each marginal result inside each stratum; positivity inside each stratum; a fixed number of strata |

Acceptance:

- the stratum-indexed fluctuation for incremental, nonlinear MSM and continuous MSM targets, and
  stratum-restricted reduced regressions for `DRTMLE`;
- `CausalStudy.identify` admits each composition;
- an exact witness for each stratum, and a mutation control that pools the strata and fails;
- a registered study that reuses the strata cell design of STRATA_LINK. Complete
  simulated-confounding replay receives its own audit last.

### X24. Clustered intervals at unequal cluster sizes and at few clusters

A cross-fitted `TMLE` or `DRTMLE` fit at unequal cluster sizes takes `unequal_cluster_plugin`. A
clustered fit with fewer than 40 positive-mass clusters, in the fit or in one reported stratum,
takes `few_cluster_plugin` (`src/cleverly/inference/cluster.py`, `src/cleverly/_inference_status.py`).
Neither reports an interval. The
[natural-extension verdicts](technical-reference/natural-extension-verdicts.md) record the review
as part (g).

| item | contract |
| --- | --- |
| base results | Wang, Park, Small and Li (2024), *Journal of the American Statistical Association* 119(548), Assumption 1(b), the $\mu_I$ definition of Section 2, Section 4.2 and Theorem 4(b). Nugent, Marquez, Charlebois, Abbott and Balzer (2024), *Biostatistics* 25(3), Section 2.2, last paragraph, for a $t$ reference with $J - 2$ degrees of freedom below 40 clusters. Benitez et al. (2023), Sections 3.1.2 and 3.2.1, give the same recommendation |
| step at unequal sizes | a cluster as the unit, with the cluster size $N_j$ a bounded random cluster attribute (Assumption 1(b)). The row-weighted estimand is $\mu_I(a) = E\{\sum_j Y_{ij}(a)\}/E(N_i)$, a ratio of two cluster-level means, so the delta method gives its curve. Wang et al. treat a cluster-level treatment with an AIPW estimator. The package's row-level treatment uses the cluster-sum estimating-equation argument of the shipped equal-size case |
| step at few clusters | the $t_{J-2}$ reference adds no limit theorem. Its quantiles converge to the normal ones, so the asymptotic claim does not change. The sources recommend it as a finite-sample approximation |
| objection search | Park and Kang (arXiv:2110.07740) note that cluster averages equal row weighting only at equal sizes. That concerns the estimand, and the package's estimand is $\mu_I$. Wang et al., Section 5, use a variance factor $m/(m-5)$ and a $t$ reference with $m - 5$ degrees of freedom, and Remark 3 recommends machine learning at about 100 clusters. These are finite-sample warnings, and the registered study measures them |
| inherited conditions | independent clusters; a bounded random cluster size; no interference between units; the remainder rates in the cluster count. A row-level treatment keeps row-level exchangeability given `W`. The cluster size enters only if it confounds, and then it must be a covariate |

The contract fixes these rules before it declares the study.

| decision | rule |
| --- | --- |
| degrees of freedom | $J - 2$ for the fit, and $J_s - 2$ for each reported stratum. A contrast uses the degrees of freedom of its own cluster count |
| minimum cluster count | below $J = 4$ the fit keeps `few_cluster_plugin` |
| simultaneous band | none below 40 clusters. The fit reports pointwise intervals only, and the summary says so |
| `plugin_interval` | keeps the normal reference, as a labelled diagnostic |

Acceptance:

- the ratio-of-cluster-sums curve for cross-fitted `TMLE` and `DRTMLE` in place of
  `unequal_cluster_plugin`, with a nonzero witness that it differs from the row curve at unequal
  sizes;
- the $t$ reference for clustered `TMLE`, `DRTMLE` and in-sample `LTMLE`;
- each status retired or narrowed, with its tests;
- a registered study at unequal sizes, informative and non-informative, and at
  $J \in \{10, 20, 30\}$. Declare the `reporting` policy and the red-cell owner before the run.

### X25. Cross-fitted clustered longitudinal TMLE

`LTMLE._refuse_cross_fitted_design` refuses `id=` above one fold. The in-sample clustered fit runs.
The [natural-extension verdicts](technical-reference/natural-extension-verdicts.md) record the
review as part (f).

| item | contract |
| --- | --- |
| base result | Díaz, Williams, Hoffman and Schenck (2023), Section 5.2, journal page 852, for the cross-fitted TMLE over a random partition, and Theorem 3, page 853 |
| step | a cluster as the unit. Whole-cluster folds make each validation fold independent of its training fold. The estimating equation summed over rows is a cluster-level estimating equation, so the curve is the cluster-summed row curve divided by $E(N)$. The in-sample clustered `LTMLE` ships this curve |
| objection search | the earlier text of F22 said that no read source gives this variance, which is an absence. Balkus, Laith and Hejazi (2026), and Nugent et al. (2024), Section 2.3, support grouped folds with aggregated cluster curves. Schnitzer, van der Laan, Moodie and Platt (2014), Section 3.4.1, give the in-sample clustered longitudinal TMLE with a sandwich variance. None records a defect |
| inherited conditions | independent clusters; no interference between units; a bounded cluster size; the Theorem 3 rates and bounded density ratios in the cluster count; the unequal-size and few-cluster rules of [X24](#x24-clustered-intervals-at-unequal-cluster-sizes-and-at-few-clusters) |

This item inherits the rules of X24, so it cannot ship before X24.

Acceptance:

- whole-cluster folds for `LTMLE` cross-fitting, and the refusal of `id=` lifted;
- a nonzero witness that the cluster-summed curve differs from the row curve under within-cluster
  correlation, and a mutation control that splits a cluster across folds and fails;
- a registered study of the clustered cross-fitted longitudinal fit.

### F1. Stochastic categorical policies at a longitudinal node

The implemented surface assigns one category per unit, because a `DynamicRegimen` node returns one
label per row. This item adds a node that holds a known policy density $q_t(\cdot \mid h_t)$. The
[natural-extension verdicts](technical-reference/natural-extension-verdicts.md) record the review
as part (c).

| item | contract |
| --- | --- |
| base result | Díaz, Williams, Hoffman and Schenck (2023), *Journal of the American Statistical Association* 118(542). Section 2, journal page 849, admits a random regime $d(a_t, h_t, \varepsilon_t)$ when the randomizer is "(i) drawn independently across units and independently of U, and (ii) its distribution does not depend on P". The section places $\varepsilon_t$ in $L_t$ "without loss of generality". Section 4, page 850, keeps the efficiency theory to a $d$ that does not depend on P. Theorem 1, page 849, Section 5.2, page 852, and Theorem 3, page 853 |
| steps | with $\varepsilon_t$ in $L_t$, the estimator that records the randomizer is Theorem 3 as stated. The package ships the integrated estimator, which has no Monte Carlo noise. To marginalize $\varepsilon_{t+1}$ in the Theorem 1 recursion is to average under a known law, so $m_t$ reads $\sum_j q_{t+1}(j \mid h)\, m_{t+1}(j, h)$ and $r_t$ becomes $q_t/g_t$. The curve without $\varepsilon$ is $E[D_{\mathrm{aug}} \mid O]$, the projection of the augmented curve onto the tangent space without $\varepsilon$. The remainder is $E_\varepsilon[\mathrm{Rem}]$, second order by linearity of expectation. The Eligibility row is the chain rule with a known weight |
| conditions met by construction | (i) no $m_t$ reads a randomizer; (ii) each $r_k$ reads $\varepsilon_k$ only; (iii) the randomizers are mutually independent. $q_t$ reads $h_t$ only |
| objection search | page 850 says multiply robust estimation "is not generally possible for random regimes d that depend on P". That applies to a policy that depends on P only, which stays out: [X19](#x19-incremental-interventions-over-time) owns the incremental tilt. The earlier sentence of this item, that a point-treatment stochastic regime is not sufficient evidence, gives way to this direct longitudinal source |
| inherited conditions | the Theorem 3 rate condition $\sum_t \lVert \hat r_t - r_t \rVert\, \lVert \tilde m_t - m_t \rVert = o_P(n^{-1/2})$; bounded ratios, $P\{r_t < c\} = 1$; positivity of $g_t$ wherever $q_t > 0$; a policy density that is known and fixed before the fit (`density_kind="known"`, as the point-treatment `Stochastic` regime requires). A policy that reads the natural value $A_t$ needs Assumption 3 and is a modified treatment policy ([X12](#x12-modified-treatment-policies-beyond-the-additive-point-shift)) |

Acceptance:

- a node with a known policy density inside `DynamicRegimen`, whose recursion evaluates
  $\sum_j q\, m(j, \cdot)$ and whose cumulative ratio uses $q/g$;
- an exact-law Gateaux witness with a nonzero, non-degenerate $q$;
- mutation controls that use a selected column in place of the ratio, or drop a node, and fail;
- an exact reduction to the deterministic regimen when $q$ is a point mass;
- the estimator that records the randomizer, as a cross-check on one law;
- a registered study. `lmtp` has no direct comparator.

<!-- X26 -->
### X26. Plug-in omitted-variable limits with a declared parametric mechanism

`ci_lower`, `ci_upper`, `robustness_value_ci` and `rva` refuse under `nu2_estimator="plugin"`
(`_PLUGIN_LIMITS_REFUSAL` in `src/cleverly/sensitivity/omitted_variable.py`). This item opens them
for one declared mechanism. The
[natural-extension verdicts](technical-reference/natural-extension-verdicts.md) record the review
as part (h).

| item | contract |
| --- | --- |
| base results | Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (2026), the bound and its Theorem 4 limits. Saul and Hudgens (2020), *Journal of Statistical Software* 92(2), for stacked estimating equations and the sandwich variance |
| step | a stacked estimating equation of (i) the mechanism score $s(\gamma) = X\{A - \mathrm{expit}(X\gamma)\}$, or the multinomial score, (ii) the second-moment equation $\alpha(O; \gamma)^2 - \nu^2 = 0$, and (iii) the curves of $\theta$ and $\sigma^2$ that ship. The curve of the plug-in $\nu^2$ is $\alpha^2 - \nu^2 + \partial_\gamma E[\alpha^2] \cdot \{-J_\gamma^{-1} s\}$. The chain rule and the delta method carry it into the bound |
| objection search | [F26](#f26-confidence-limits-of-the-plug-in-omitted-variable-bound) records no curve for an arbitrary learner, and that case stays refused. DoubleML calls the plug-in "non-orthogonal", which describes the arbitrary-learner case and not the parametric stack |
| inherited conditions | a correctly specified mechanism model, because otherwise the plug-in estimates $\nu^2(\gamma^*) \neq \nu^2_0$; smoothness; an invertible Jacobian. `g_bounds` makes $\alpha$ differentiable almost everywhere only, so the contract either requires no active clip at the fit or states that the derivative is zero on clipped rows |
| learner rule | the bound reads the fit's own $\hat g$. So the stack is valid only when the fit's own treatment learner is the declared unpenalized logistic or multinomial model. A Super Learner whose library contains that model is refused |

Acceptance:

- a mechanism-score interface for an unpenalized `LogisticRegression`, binary and multinomial;
- an exact-law Jacobian witness, and a mutation control that drops the $\gamma$ term and fails;
- the four limits open only under the learner rule, with a refusal test for a Super Learner that
  contains the model;
- a registered coverage study.

