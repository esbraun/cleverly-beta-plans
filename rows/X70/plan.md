# X70 plan: hazard targeting beyond a held baseline treatment

Rev 1, 2026-11-13. Code cited at cleverly-tmle `main` 9246a334. Planner: thread "Add hazard
targeting beyond held baseline". Roadmap: `docs/roadmap.md` section "X70. Hazard targeting beyond
a held baseline treatment" (lines 811-830); refusals H1, H2, H5, H7, H11 in
`docs/technical-reference/scope-and-refusals.md` lines 591-620.

Status of the parts in this revision:

| part | roadmap text | this revision |
| --- | --- | --- |
| (d) working model over the hazard curve | MSM coefficients over regimen and horizon cells from the targeted hazards | full design, for review |
| (c) continuous baseline treatment or modified treatment policy | hazards at the shifted dose, ratio in the clever covariate | full design, for review |
| (a) treatment at several nodes | hazard model and fluctuation at each decision node | full design, for review; the Stitelman et al. (2012) reading is a confirmation, not an input |
| (b) covariates after baseline | model and fluctuation of each later covariate | provisional outline only. Waits on the first-hand reading of Stitelman, De Gruttola and van der Laan (2012) and Rytgaard, Gerds and van der Laan (2022), requested from the local research thread on 2026-11-13. Not for review in rev 1 |

## 0. Sources

This session did not read any paper first-hand. Every source below except the two pending ones was
read first-hand by an earlier row and recorded with locators in cleverly-tmle `docs/references.md`;
this plan uses those locators and says so. The two pending sources are not cited for any claim.

| source | locator (as recorded) | what this plan takes from it |
| --- | --- | --- |
| Moore & van der Laan (2009), *J Biopharm Stat* 19(6), PMC2895464 (`references.md` 1682-1691) | Section 4, (9)-(10); Section 4.1, (11)-(16); 4.1.2 | the hazard log-likelihood, the logistic hazard fluctuation, the clever covariates and EIF of a treatment-specific survival probability under a baseline treatment, double robustness. The shipped engine follows it |
| Cai & van der Laan (2020), *Biometrics* 76(3), arXiv:1802.09479v3 (`references.md` 1692-1701) | Section 2.1 (2)-(3); Section 5 (12), Algorithm 2 | the EIF of a survival probability; the universal least favorable submodel and the one-step walk of the whole curve |
| Rytgaard & van der Laan (2024), *Biometrika* 111(1), arXiv:2107.01537v2 (`references.md` 1702-1710) | Section 3.1; 3.3 Definition 1; 3.4; Remark 2 | clever covariates of several causes; the multi-target walk; the fixed metric |
| Rosenblum & van der Laan (2010), *IJB* 6(2), DOI 10.2202/1557-4679.1238 (`references.md` 1863-1872) | (14) p. 10; (17) p. 11; pp. 12-13 | the MSM parameter as the maximiser of a weighted expected log-likelihood (a projection); its EIF; the clever covariate h·phi/g and the TMLE of the MSM coefficient |
| Díaz Muñoz & van der Laan (2012), *Biometrics* 68(2), PMC4117410 (`references.md` 49-56) | Section 3, Result 1, (5); Section 4.3 | the EIF of the shifted mean at one decision; the TMLE variance is consistent only when the mechanism and outcome fits both are |
| Díaz, Williams, Hoffman & Schenck (2023), *JASA* 118(542) (`references.md` 713-720) | Definition 1; Theorem 1; (3); Section 4; Section 5.4 | the modified treatment policy, its identification, the policy density of a piecewise map, the non-pathwise-differentiability of a static dose, the classifier density ratio. At one decision Theorem 1 gives the EIF the point-survival studies already use (`tests/studies/point_survival_common.py:1-20`) |
| Stitelman, De Gruttola & van der Laan (2012), *IJB* 8(1), DOI 10.1515/1557-4679.1334 | **pending** (local research thread) | (a) confirmation; (b) design |
| Rytgaard, Gerds & van der Laan (2022), *Ann Statist* 50(5), DOI 10.1214/21-AOS2114 | **pending** | (b) design |

Every new EIF below is built from these by standard steps (the chain rule, an indicator reduction,
a fixed-dimension stack, the delta method), so no part needs a new limit theorem
(`guide/science.md`, "Natural extensions").

## 1. Scope

### 1.1 What ships

The row ships as four cleverly-tmle PRs in the order (d), (c), (a), (b) (section 7). Each PR carries
its registered study and closes the refusal it delivers. The row closes after PR (b).

**(d) `msm=` with `survival_model="hazard"`, `targeting="one_step"`.** Every design the hazard
engine fits (after PR (a), multi-node designs too). Every link of `cleverly.msm.Link`; cells are
`(regimen, horizon)`; effect modifiers `V` among the baseline covariates; competing causes each get
their own projection, as on the iterated-mean MSM (`src/cleverly/longitudinal/msm.py:24-33`). In
sample and cross-fitted. The walk targets the score of the coefficient vector directly.

**(c) A modified treatment policy at the baseline decision with `survival_model="hazard"`.** On a
held design: a categorical baseline treatment (closes H7), a continuous baseline dose (closes H11,
"is continuous") and a vector with a dose under a `JointPolicy` (closes H11, "is a vector with a
dose"). Both density-ratio routes the iterated-mean fit offers (density and classifier). Each such
regimen is targeted by its own weighted walk (section 2.3). Static arms, rules and known policies
on a categorical treatment keep the shipped shared walk.

**(a) A treatment at several nodes** (closes H1). Designs with a treatment decision at every node
and baseline covariates only. Regimens: static plans, known rules (which read `[W]` only on such a
design, `src/cleverly/longitudinal/regimen.py:22-27`), and known stochastic policies at any node
(path enumeration, section 2.4). Categorical treatment at every node. Competing causes, `node_bounds=`,
observation weights, clusters, cross-fitting, the stopping rules and `iterate=` carry over (section
2.4.5).

**(b) Covariates after baseline** (closes H2). Provisional: discrete (finite-level) time-varying
covariates, a model and a fluctuation of each covariate factor, on held and multi-node designs.
Section 2.5 is an outline until the reading lands; rev 2 replaces it.

### 1.2 What is refused, with the text

Each refusal is raised before any learner, has a test pinning type and message with learners that
raise if fitted (`tests/unit/test_hazard_refusals.py` pattern), and gets a row in the hazard
refusal table of `scope-and-refusals.md`. Ids continue the H-series. A refusal that X70 replaces
keeps its id with the new trigger, so links stay valid.

| id | trigger | type | message |
| --- | --- | --- | --- |
| H5 (narrowed) | `msm=` with `isotonic=True` | `CapabilityError`, `implementation_gap`, no roadmap | "msm= with isotonic=True is not built. The isotonic projection moves the levels of one curve and leaves their influence curves as they were, and a working model fitted to projected levels has no influence curve this package derives. survival_model='hazard' with targeting='one_step' reports a monotone curve and takes msm=." |
| H14 (new) | `msm=` with `survival_model="hazard"` and `targeting="iterative"` | `MethodConfigurationError`, `api_redirection` | "msm= with survival_model='hazard' needs targeting='one_step'. A working model's cells span the horizons, and the per-horizon algorithm restarts from the initial hazards at each horizon, so no one set of hazards solves the coefficient scores. The one-step walk targets the coefficient scores over every horizon together." |
| H15 (new) | a modified treatment policy at a node after the first, with `survival_model="hazard"` | `CapabilityError`, `implementation_gap`, no roadmap | "regimen {label!r} holds a modified treatment policy at node {k}, after the first decision. The policy reads the treatment each unit would have received at that node under the earlier intervention, so the hazard plug-in needs the law of that natural treatment as a targeted factor, and that construction is not built. survival_model='iterated_mean' supports a modified treatment policy at every node (Díaz, Williams, Hoffman and Schenck 2023)." |
| H16 (new) | a tuned cap (`DoseQuantile`, `SupportBoundary`) with `survival_model="hazard"` | `CapabilityError`, `implementation_gap`, no roadmap | "regimen {label!r} tunes its cap from the treatment law, and survival_model='hazard' does not build the tuner's term in the influence curve. Use survival_model='iterated_mean', which builds it." |
| H17 (new) | path enumeration over the declared cap (section 2.4.3) | `CapabilityError`, `implementation_gap`, no roadmap | "regimen {label!r} draws its treatment from a known policy at {m} nodes, which gives {u} treatment paths with positive probability. The hazard fit holds the hazards of every path for every unit, and {u} paths over {n} units and {T} nodes exceed the limit of {limit} values. Use survival_model='iterated_mean', which needs no path enumeration." |
| H18 (new) | separable regimens, `SurvivalCTMLE` or `hazard_pooling="pooled"` on a multi-node design, or `msm=` beside a separable regimen | as the shipped refusals of each feature, extended | each names the feature, that it is built for one baseline treatment, and `survival_model='iterated_mean'` where it applies. `refuse_pooled_designs` already refuses the pooled case (`src/cleverly/longitudinal/pooled_hazards.py:68-94`); the test adds the multi-node hazard trigger |
| H2 (narrowed, until PR (b)) | unchanged | unchanged | unchanged |

H1, H7 and H11 leave the table in the PRs that deliver them (H1 in (a), H7 and H11 in (c)), and
their tests in `tests/unit/test_hazard_refusals.py` become acceptance tests that the same designs
now fit. H5's `msm=` with hazard leg leaves in (d).

### 1.3 Out of scope

- A modified treatment policy after the first node (H15): it needs the natural treatment density as
  a Q factor, outside every part's source. `iterated_mean` covers it.
- Odds tilts: only `IPSI` fits them; unchanged.
- Continuous time: X91 part G and X6.
- The isotonic projection with `msm=` (H5): the hazard walk is the monotone route.

## 2. Theory

Notation as in `src/cleverly/longitudinal/hazard.py:1-60`: nodes $k = 1..T$, causes $l, j$, horizon
$t$, at-risk indicator $R_k$, events $dN_l(k)$, retention $G_k = \prod_{s \le k} c_s$, softmax
logits $\eta_l = \log(\lambda_l / \lambda_0)$, survival $S$, incidence $F_j$. Observation weights $w$
(mean one) tilt the law as everywhere in the package.

### 2.1 The shipped engine, restated as slots

The shipped state holds hazards on an `(n, T, L, J)` array, one *slot* per treatment level
(`HazardState`, `hazard.py:534-663`). Regimen $r$ is a mixture $q_r(a \mid W)$ over the slots
(`regimen_weights`, `hazard.py:788-814`). The clever covariate of target $(r, j, t)$ at slot $a$ is
$q_r(a \mid W) / (g(a \mid W) G_k(a, W))$ times the factor
$\phi_{j,t}(k, a) = 1\{l = j\} - (F_j(t \mid a) - F_j(k \mid a)) / S(k \mid a)$ (`hazard.py:21-27`,
`direction` at 1224-1275). The score reads the residual at each unit's observed slot
(`_observed`, 1115-1124; `_score_terms`, 1127-1166).

All three new designs keep this algebra and change one of three ingredients: the per-unit
combination of primitive targets that the walk solves ((d)), the weighting of the loss ((c)), or the
slot set and the map from an observed history to its slot ((a)). Section 3 builds each as an
option of the one engine, so the shipped path stays bit-identical.

### 2.2 Part (d): a working model over the hazard curve

**Estimand.** Cells $c = (r, t)$ over the declared regimens and horizons, cause $j$. With
$\Psi_{c,j}(W) = \sum_a q_r(a \mid W) F_j(t \mid a, W)$ (after PR (a), the path-slot plug-in of
2.4), the coefficient $\beta_j$ solves

$$U(\beta) = E\Big[\sum_c h(c, V)\,\varphi(c, V)\,\{\Psi_{c,j}(W) - m(c, V; \beta)\}\Big] = 0,$$

the projection of `src/cleverly/longitudinal/msm.py:9-21` and `cleverly.msm.solve_projection`
(`src/cleverly/msm.py:1258-1300`), with $h$ and $\varphi$ known functions of the cell and $V \subset W$.
It is the Rosenblum and van der Laan (2010) parameter, (14), for every link the package registers.
It is well defined whether or not $m$ is right.

**Identification.** That of each cell's $\psi_{c,j} = E\Psi_{c,j}(W)$, which is the shipped one on a
held design (Moore and van der Laan 2009, Section 2) and that of 2.3 and 2.4 elsewhere.

**EIF.** $\beta$ is a fixed-dimension smooth function of the cell functionals and the law of $W$
(through $V$). By the chain rule (Rosenblum and van der Laan 2010, (17)),

$$D^*_\beta = M^{-1} \sum_c h(c, V)\varphi(c, V)\Big[D^{(1)}_{c,j}(O) + \Psi_{c,j}(W) - m(c, V; \beta)\Big],
\qquad M = E\Big[\sum_c h\,\tfrac{dm}{d\eta}\,\varphi\varphi^\top\Big],$$

where $D^{(1)}_{c,j} = \sum_{k \le t}\sum_l h^{r,j,t}_l(k, A, W) R_k (dN_l(k) - \lambda_l(k))$ is the
hazard part of the cell's shipped EIF (`hazard.py:21-27`). This is the shipped iterated-mean MSM curve
(`msm.py:997-1048`) with the cell residual replaced by $D^{(1)}_{c,j}$: same $M$, same bracket.

**TMLE.** A substitution estimator solves $P_n D^*_\beta = 0$ when the targeted hazards solve the
$p$ equations $P_n \sum_c h\varphi D^{(1)}_{c,j} = 0$ and $\hat\beta$ solves the empirical projection of
the targeted $\Psi^*_{c,j}(W_i)$. The second is `solve_projection(design, h, Psi*, w, link)` as on the
iterated-mean MSM (`msm.py:951-969`). For the first, the walk's targets are the $p \cdot J$
coefficient scores, not the $C \cdot J$ cell scores. Each is a per-unit linear combination of the
primitive score terms,

$$s_{j,m} = P_n\, w \sum_c C_{i,c,m}\, \mathrm{term}_{c,j}(O_i), \qquad C_{i,c,m} = h(c, V_i)\varphi_m(c, V_i),$$

so the universal-submodel direction is $\sum_{j,m} \gamma_{j,m} \sum_c C_{i,c,m} h^{c,j}$: the shipped
`direction` with per-unit coefficients $\gamma^\top C_i$ in place of global ones. Targeting the cells
instead would solve the coefficient scores only when $\varphi$ and $h$ do not vary with $V$; with a
modifier they collapse to one equation per cell (`msm.py:36-47` states the same fact for the
recursion). So the coefficient-score targets are necessary, and the mutation control in 4.1 shows it.

**Metric.** $\Sigma = \mathrm{diag}(\max(P_n \tilde D_m^2, 10^{-12}))$ at the initial fit, with
$\tilde D_m = \sum_c C_{i,c,m}(D^{(1)}_{c,j} + \Psi_{c,j} - \bar\Psi_{c,j})$ (the walked target's
cell-centred curve; the centring does not change the solution, only the path, Rytgaard and van der Laan
2024, Remark 2).

**Per-horizon algorithm.** Refused (H14): it restarts at each horizon, and the coefficient score sums
cells of every horizon.

**Remainder.** The hazard TMLE remainder of each cell is a sum over nodes of products of the hazard
error and the error of $q/(gG)$ (Moore and van der Laan 2009, 4.1.2), and $\beta$ adds the
second-order delta-method term. **Linear-remainder verdict: no.** No reduced regression or mechanism
is fitted on an estimated index; the hazards, $g$ and $G$ are fitted on observed covariates.

**Inference.** The influence-curve variance of $D^*_\beta$, with clusters and weights as on every
hazard fit. The band over coefficients is the shipped MSM band.

### 2.3 Part (c): a modified treatment policy at the baseline decision

**Estimand.** At one decision with policy $d$ (deterministic, or a randomizer over branches $b$
with probabilities $p_b$, `Plan.policy_targets`/`mtp_assignments`, `regimen.py:720-760`),

$$\psi_{d,j}(t) = E\Big[\sum_b p_b\, F_j\big(t \mid d_b(A, W), W\big)\Big].$$

**Identification.** Díaz et al. (2023), Theorem 1 at one decision: no unmeasured confounding of
$A$ given $W$, censoring at random given $(A, W)$, and positivity of the policy:
$g^d(a \mid W) > 0 \Rightarrow g(a \mid W) > 0$, with $G_k(A, W) > 0$. The shipped MTP support checks
of the iterated-mean path apply unchanged (they run in `resolve_plans`, before the survival model is
read).

**EIF.** Two standard steps. First, at one decision the EIF of $E[Q(d(A, W), W)]$ for a smooth
functional $Q(a, W)$ of the conditional law of the later data given $(A = a, W)$ is
$r(A, W)\,\mathrm{IF}_{Q(\cdot, W)}(O)\big|_{a = A} + Q(d(A, W), W) - \psi$ with
$r = g^d(A \mid W)/g(A \mid W)$ (Díaz et al. 2023, Theorem 1; Díaz Muñoz and van der Laan 2012,
Result 1, (5), for the additive shift; the point-survival studies' bound,
`tests/studies/point_survival_common.py:9-19`). Second, $Q = F_j(t \mid a, W)$ is a smooth functional of
the hazards, whose conditional IF given $(A = a, W)$ is the shipped hazard term without the treatment
factor (Moore and van der Laan 2009, (15)-(16)). So

$$D_{d,j,t} = \sum_{k \le t}\sum_l \frac{r(A, W)}{G_k(A, W)}\,\phi^{l}_{j,t}(k, A, W)\,R_k\,(dN_l(k) - \lambda_l(k \mid A, W))
+ \sum_b p_b F_j(t \mid d_b(A, W), W) - \psi_{d,j}(t).$$

With a randomizer, $g^d$ is the mixture density over branches (as `node_ratios` already reads it,
`src/cleverly/longitudinal/sequential.py:4040-4065`).

**Weighted submodel.** The hazards are needed at each unit's observed dose (for the residual) and at
its shifted doses (for the plug-in). The shipped engine puts $q/(gG)$ inside the covariate, which at a
shifted dose $a^* = d(A, W)$ needs $r(a^*, W)$ and $G_k(a^*, W)$. The classifier ratio
(`ratio="classifier"`, Díaz et al. 2023, Section 5.4) gives $r$ only at the observed dose, and the
density route would need the policy's inverse map at $a^*$. So part (c) moves the weight into the loss:
the covariate is $\phi_{j,t}(k, a, W)$, computable at every dose from the state, and the loss of node
$k$ for unit $i$ is weighted by $\omega_{ik} = w_i\, r(A_i, W_i) / G_k(A_i, W_i)$ at the observed dose.
The derivative of the weighted log-likelihood along $\eta + \epsilon\phi$ is the weighted score
$P_n \sum_k \omega_k \phi_{j,t}(k, A) R_k (dN - \lambda)$, which is the hazard part of $P_n D_{d,j,t}$. So a
walk that solves the weighted scores solves the EIF, and the result is a substitution estimator
$P_n \sum_b p_b F^*_j(t \mid d_b(A, W), W)$. This is the weighted fluctuation Díaz et al. (2023)
use for the iterated-mean MTP and that `ltmle::UpdateQ` uses for its loss weights
(`msm.py:285-296` names the same split).

The weights differ between two policies, so one weighted loss cannot carry two of them. **Each MTP
regimen is targeted by its own walk** on its own state: slots = {observed dose} ∪ {shifted dose of
each branch}, all of one unit's own values. Every horizon and cause of that regimen share the walk, so
its curve stays monotone (the shipped argument, `hazard.py:62-68`, holds slot by slot). Static arms,
rules and known policies of the same fit keep the shared unweighted walk. A contrast between regimens
of different walks takes the difference of two substitution estimators and of their influence
curves, which is valid for each parameter separately; the band and contrasts read the stacked curves
as they do now.

`targeting="iterative"` runs the per-horizon Newton solve on the weighted scores; the same weighted
loss replaces the shipped one in its fallback (`solve_per_horizon`, `hazard.py:1372-1527`).

**Bounds.** $r$ is the iterated-mean fit's ratio (`node_ratios`) and $1/G_k$ its retention at the
observed dose; `g_bounds` bounds the cumulative product $g G_k$ as on the shipped hazard path, with
the MTP numerator in the numerator, exactly as the iterated-mean MTP bounds its weight. The
implementation reads the iterated-mean MTP weight from the same function rather than rebuilding it,
and a unit test checks the two weights are equal on a fixture.

**Remainder.** A sum over nodes of products of the hazard error and the error of $r/G$, plus the
product of the hazard error and the error of the law of $(A, W)$ under the plug-in at the shifted
dose, which is exactly zero because the plug-in averages over the empirical $(A, W)$. Second order.
Díaz Muñoz and van der Laan (2012), Section 4.3: the variance estimate is consistent only when both
the mechanism and the hazards are; the study's double-robustness cells read point estimates and
report coverage only in the both-correct cells. **Linear-remainder verdict: no.** The classifier
ratio is fitted on the observed $(A, W)$ and the stacked shifted copies, not on an estimated index.

**Continuous dose and the design.** The hazard learner reads the dose as a numeric column
(`history_design(1, treatment=..., include_current=True)` builds the design at any assigned dose,
`src/cleverly/longitudinal/data.py:3387-3420`). Predictions at the shifted doses are cross-fitted
with `cross_fit_predictions(..., predict_designs=...)` as the level predictions are now
(`hazard.py:900-918`).

### 2.4 Part (a): a treatment at several nodes

**Data and estimand.** $O = (W, A_1, C_1, Y_1, \ldots, A_T, C_T, Y_T)$ with no $L_k$
(`data.py:9-29`), categorical $A_k$. A regimen fixes a known density $q_{r,k}(a_k \mid \bar a_{k-1}, W)$
at each node: one-hot for a static arm and a rule (rules read `[W]` only here, `regimen.py:22-27`),
a known policy density otherwise. With $\lambda_l(k \mid \bar a_k, W)$ the cause-specific hazard given
the treatment history through node $k$ (the node order puts $A_k$ before $Y_k$, `data.py:21-24`), and
a treatment path $u = (u_1, \ldots, u_T)$,

$$\psi_{r,j}(t) = E \sum_u q_r(u \mid W)\, F_j(t \mid u, W), \qquad q_r(u \mid W) = \prod_{k} q_{r,k}(u_k \mid \bar u_{k-1}, W),$$

with $F_j(t \mid u, W)$ built from $\lambda(\cdot \mid \bar u_k, W)$ as in the held case.

**Identification.** Sequential randomization of $A_k$ given $(W, \bar A_{k-1})$ among those at risk,
censoring at random given $(W, \bar A_k)$, and positivity of the regimen along every path it puts mass
on. This is the g-formula of a longitudinal design without time-varying covariates, the composite
reduction that `scope-and-refusals.md:612-616` already names.

**EIF.** The likelihood factorizes into $p(W)$, the hazards $\lambda(k \mid \bar a_k, W)$ (Q factors) and
the treatment and censoring factors (g factors). The plug-in depends on the Q factors only. The
gradient along the hazard factor at node $k$ is the IPW-weighted hazard score times the derivative of
$\psi$ in that factor:

$$D_{r,j,t} = \sum_{k \le t} \sum_l \Big[\sum_{u:\, \bar u_k = \bar A_k} \frac{q_r(u \mid W)}{\prod_{s \le k} g_s(u_s \mid \bar u_{s-1}, W)\, c_s(\bar u_s, W)}\, \phi^{l}_{j,t}(k, u, W)\Big] R_k (dN_l(k) - \lambda_l(k \mid \bar A_k, W))
+ \sum_u q_r(u \mid W) F_j(t \mid u, W) - \psi_{r,j}(t).$$

The inner sum runs over the paths that agree with the observed treatment history through node $k$.
For a deterministic regimen it has one term, with the indicator of following the regimen through $k$;
for a policy it is $q_r(\bar A_k \mid W)/(\bar g \bar c)$ times the policy-weighted mean of $\phi$ over the
continuations, which is the clever covariate of a known stochastic intervention. On a held design
(every path constant) it is the shipped covariate. This derivation uses only the factorization and the
chain rule. Section 0: Stitelman et al. (2012) is the published source for it and the reading is
requested; rev 2 records its locators and any difference.

**Slots, prefixes and the fluctuation.** The state holds hazards on `(n, T, U, J)` over slots $u$
(paths). One hazard *function* $\lambda(k \mid \bar a_k, W)$ appears in every slot whose prefix through
$k$ equals $\bar a_k$. A fluctuation of that function must move every such copy by the same amount, or
the state is no longer one law and the plug-in is not a substitution estimator. So the direction at
slot $s$, node $k$, unit $i$ is

$$\Delta\eta(i, k, s) = \sum_{u:\ \bar u_k = \bar s_k} \sum_r \gamma_r\, \frac{q_r(u \mid W_i)}{\overline{gc}_k(u, W_i)}\, \phi_{r}(k, u, W_i),$$

where $\phi_r(k, u)$ is evaluated on slot $u$'s own curve (its future differs from $s$'s). Copies of one
prefix receive identical updates because the sum is the same set; a test asserts bit-equality of the
copies after a walk. The score of target $r$ reads, at each node, the observed residual times the inner
sum of the EIF. A unit whose observed prefix matches no slot has a zero covariate there and its hazard
never moves; its loss term is constant along the walk.

**2.4.1 Slot set.** Deterministic regimens contribute one slot each, whose values are the plan's
`(n, T)` codes (`Plan.values`; a rule's codes per unit). Slots of different regimens that coincide for
a unit stay separate rows of the array; their copies agree by the argument above. A policy regimen
contributes every path with positive probability for some unit, enumerated node by node with pruning
of zero-mass prefixes.

**2.4.2 Policy densities on counterfactual prefixes.** A policy density reads
`policy_frame` (`data.py:3310-3340`), which holds the observed earlier treatments. Enumeration needs
$q_{r,k}(\cdot \mid \bar u_{k-1}, W)$ on every enumerated prefix, so `resolve_plans` gains a private
evaluation of the declared density with the earlier treatment columns set to the prefix's labels. It
is called once per prefix before any learner, as now. The covariate history passed is `[W]`
(no $L$), so no counterfactual covariate is needed.

**2.4.3 Cap.** The array holds $n \cdot T \cdot U \cdot J$ floats several times. The fit refuses (H17)
when $n T U J$ exceeds a fixed limit, $5 \times 10^7$ (about 400 MB per array), computed before any
learner. Static and rule regimens never reach it at practical $R$.

**2.4.4 Mechanism along a slot.** `Mechanism.cumulative_with_unbounded` evaluates
$\prod_{s \le k} g_s c_s$ along any plan (`sequential.py:444-489`), with the treatment factor at the
plan's codes and the censoring factor after it. Each slot is passed as an internal static plan with
the slot's values (the held engine does the same with `level_plans`, `hazard.py:757-786`). `g_bounds`
apply to the cumulative product as now.

**2.4.5 Carry-over.** Empty and full cells are defined per (node, slot) over the units whose observed
prefix matches the slot (the held definition with "received the level" replaced by "followed the slot
through the node", `longitudinal-tmle.md:1230-1268`); the `constant_node_plugin` status follows per
regimen. `node_bounds=`, competing causes, weights, clusters, stopping rules, `iterate=`,
cross-fitting and `truncation_curve()` act on the walk unchanged. `hazard_pooling="pooled"`,
separable regimens and `SurvivalCTMLE` stay held-only (H18).

**Remainder.** A sum over nodes of products of the hazard error and the error of the cumulative path
weight $q/\overline{gc}$. Second order; consistent if either all hazards or all treatment and censoring
factors are consistent. **Linear-remainder verdict: no.**

### 2.5 Part (b): covariates after baseline (provisional, not for review)

Expected shape, to be confirmed or replaced from the reading: discrete $L_k$ with finitely many
levels, a multinomial model $p(L_k \mid \text{past})$ per node as a further Q factor with its own
multinomial-logistic fluctuation, and slots that extend to joint $(L, A)$ paths, with rules and
policies evaluated on each enumerated covariate prefix. The clever covariate of the $L_k$ factor is
the weighted difference of the conditional future incidence across levels of $L_k$. The same prefix
argument applies to both factors. A continuous $L_k$ would need a conditional density and a
numerical integral inside the walk; whether to refuse it, and the cap on joint paths (or a Markov
dynamic program under `markov_order=`), wait on the reading. Rev 2 writes this section in full and
opens its review.

## 3. Code

All changes are in `src/cleverly/longitudinal/hazard.py` and `estimator.py` unless named. The
shipped held path keeps its code and its floats: each new behaviour is a branch taken only by a
design or setting that is refused today, and each PR has a test that a held fit is bit-identical to
`main` on the `point-survival-hazard` fixtures.

### 3.1 PR (d)

- `direction` (`hazard.py:1224-1275`): accept `coefficients` of shape `(R, J, H)` (shipped) or
  `(n, R, J, H)` (per unit). The per-unit branch builds `by_node` as `(n, R, J, T)`; the shipped branch
  is untouched.
- New `MSMTargets` (frozen dataclass in `hazard.py`): the `(n, C, p)` weighted design
  $C = h\varphi$ from `RegimenMSM.weighted_design` (`msm.py:295-303`), the cell → `(regimen index, horizon
  index)` map, and the causes. Methods: `scores(terms)` → `(J, p)`, `curves(terms, plug)` → `(J, p, n)`,
  `coefficients(gamma)` → `(n, R, J, H)`.
- `walk_curve` (`hazard.py:1730-1873`): optional `combination: MSMTargets | None`. With it, score,
  scale, metric and direction go through the combination; the record's `targets` are
  `(cause, term)` pairs. Without it, the shipped body.
- `target_regimens` gains `msm=`; a new `project_hazard_msm(data, model, state, inputs)` reads the
  targeted plug-ins $\Psi^*_{c,j}(W_i)$ and terms, calls `solve_projection` and builds $D^*_\beta$ as 2.2
  writes it. It returns `MSMRegimenFit` (`msm.py:513-563`) with `nodes=()` and a new optional
  `hazard: HazardFit | None` field, so the result, summary, band and `diagnostics()` code read it as
  they read an iterated-mean MSM. Each cell's `RegimenFit` is filed as now for the positivity
  diagnostics.
- `refuse_hazard_settings` (`hazard.py:2135-2222`): H5 narrows to `isotonic=True`; H14 added.
  `estimator.py` routes `msm=` + hazard to the hazard block (today it is refused before the block,
  `estimator.py:4504-4512`).
- Replays: `_HazardReplay` (`estimator.py:1227-1260`) carries the evaluated `RegimenMSM`;
  `truncation_curve()` re-targets the MSM walk from the stored initial hazards.
- Support rows: two `G` rows (in sample, cross-fitted) with `msm` set, ids reserved in 3.5.

### 3.2 PR (c)

- `HazardInputs` (`hazard.py:357-455`) gains `loss_weight: FloatArray | None` (`(n, T)` $\omega$) and a
  `weighted` flag. When set, `_score_terms`, `scores`, `influence`, `direction`, `walk_loss` and
  `solve_per_horizon` use $\phi$ (no `q/(gG)` factor) as the covariate and $\omega$ as the per-node
  weight on the residual and the loss; `q` (`(1, n, U)`) carries the branch probabilities over the
  shifted slots for the plug-in only; `observed` points at slot 0.
- New `mtp_slots(data, plan)` → the slot plans: slot 0 the observed dose, slot $b$ the branch doses
  (`Plan.carry_targets(1)` at a continuous or mixed node, the level map of `mtp_assignments` at a
  categorical one).
- `fit_hazards` (`hazard.py:845-948`) accepts these slot plans (it already predicts at any plan's
  values); the observed slot reuses the observed design.
- `target_regimens` splits the plans: MTP plans each run their own walk (or per-horizon solve) on
  their own inputs and state; the rest run the shipped shared walk. The returned dict is unchanged in
  shape.
- `refuse_hazard_design` (`hazard.py:2225-2318`): H7 and H11 removed; H15 and H16 added.
- `_run_hazard` and `_hazard_block` (`estimator.py:3497-3611`, 5368-5481): the mechanism is fitted at
  the slot plans as well; the MTP weight is read from the iterated-mean weight function (2.3).
- Support rows: `G` rows for the categorical MTP, the continuous MTP (density and classifier routes)
  and the cross-fitted continuous MTP.

### 3.3 PR (a)

- `HazardInputs` gains `prefix: IntArray | None` (`(n, T, U)` prefix-class id per unit, node and slot)
  and `observed_match: BoolArray | None` (`(n, T, U)`), and `inverse` becomes `(n, T, U)` along each
  slot. `q` is `(R, n, U)` path probabilities. On a held design `prefix` is `None` and every array
  is the shipped one.
- `direction` sums the per-slot contributions within each prefix class at each node
  (`np.add.at` over the class ids, then a gather), as 2.4 writes it. `_score_terms` sums the
  observed-matching slots' terms. Both keep the shipped branch when `prefix is None`.
- New `path_slots(data, plans)` → slot plans, `q`, `prefix`, `observed_match`, with the cap check
  (H17) and the counterfactual policy evaluation of 2.4.2 (`regimen.py`).
- `hazard_inputs` builds empty and full cells per (node, slot) over observed-matching units.
- `refuse_hazard_design`: H1 removed; H18 triggers added; `refuse_pooled_designs` unchanged.
- `estimator.py:5593` (`levels = level_plans(prepared) if hazard else ()`) becomes the slot builder.
- Support rows: `G` rows for static, rule and policy regimens on a three-node design, in sample and
  cross-fitted.

### 3.4 PR (b)

Rev 2.

### 3.5 Support-row ids and shared files

Fix-8 reserved T52-T54, C12 and G55-G57; X91 part G picks its own above G51. X70 takes **G60 to G63**
(G60 (d), G61 (c), G62 (a), G63 (b)), told to the X91 thread when PR (d) opens. Shared files
(`_support_rows.py`, `docs/references.md`, `scope-and-refusals.md`, `longitudinal-tmle.md`,
`docs/user-guide/survival.md`, `docs/roadmap.md`, the prose ledger) get X70's text in its own
section or table rows, never at a spot another open PR appends to.

## 4. Tests

Unit tests in new files `tests/unit/test_hazard_msm.py`, `test_hazard_mtp.py`,
`test_hazard_multinode.py` (and `test_hazard_time_varying.py` in (b)). Exact-law witnesses fit a
finite-support law passed as weighted data (every support point once, weight = its probability), so
an estimate that is right equals the truth to floating tolerance.

### 4.1 (d)

- **Law-as-data witness.** Held binary $A$, binary $V = W_1$, $T = 4$, one cause; logit MSM
  $m = \operatorname{expit}(\beta_0 + \beta_1 a + \beta_2 t + \beta_3 aV)$ on misspecified purpose (the
  true curve is not in the model). Saturated mechanism, a wrong hazard learner (intercept per node):
  the targeted $\hat\beta$ equals the exact projection, computed by enumerating the law, within
  `1e-9`.
- **Mutation: cell targets with a modifier.** The walk targets the cells instead of the coefficient
  scores (`combination=None`, cells as targets). On the same law with $\beta_3 \ne 0$ the coefficient
  score stays nonzero and $\hat\beta_3$ misses the projection by more than `1e-3`. On a $V$-free model
  the two agree within `1e-9` (the collapse of 2.2), which is the control that the mutation fails for
  the right reason.
- **Mutation: drop $M^{-1}$.** The curve without $M^{-1}$ gives an SE that differs from the exact EIF
  SD by more than 10%; the right curve matches the exact SD within `1e-9`.
- **Saturated equivalence.** A design saturated in regimen × horizon reproduces the per-cell
  one-step estimates within `1e-12`.
- **Refusals.** H5 narrowed, H14.
- **Bit-identity.** A held fit without `msm=` equals `main`.

### 4.2 (c)

- **Law-as-data witness, categorical.** Three-level ordinal $A$, policy "one level up, top stays",
  saturated mechanism, wrong hazard: the estimate equals the exact $E F(t \mid d(A, W), W)$.
- **Mutation: drop the ratio** ($\omega = w/G$) gives a bias above `1e-3` on the same law; drop
  $1/G$ ($\omega = w r$) gives a bias above `1e-3` on a law with dose-dependent dropout. Each control is
  zero-bias on a law where the dropped factor is one, so the mutation measures that factor.
- **Continuous witness.** A Gaussian-location dose with a known density passed as a fixed density
  learner, additive shift $\delta$: the targeted estimate on $n = 20{,}000$ draws lies within 4 SE of the
  quadrature truth, and the weighted score is solved to `tol`. (A continuous law cannot be passed
  as data, so this witness is statistical; the categorical one is the exact control.)
- **Weight agreement.** The MTP weight equals the iterated-mean fit's weight for the same plan.
- **Monotone curve.** Each MTP walk's curve is non-decreasing in floating point
  (`tests/unit/test_survival_monotone.py` pattern).
- **Refusals.** H15, H16; H7 and H11 tests turn into fit tests.

### 4.3 (a)

- **Law-as-data witness.** Binary $A$ at three nodes depending on $(W, A_{k-1})$, dropout on
  $(W, \bar A_k)$, hazard on $(W, A_k, A_{k-1})$; regimens always, never, rule $d(W)$ and a known policy
  with $q(1 \mid a_{k-1}, W)$ depending on the previous arm. Correct mechanism, wrong hazard: every
  estimate equals the enumerated truth within `1e-9`.
- **Mutation: copies updated apart.** Each slot updated by its own regimen's term only (no prefix
  sum): copies of one prefix diverge (asserted) and the always-treat and the policy estimates miss the
  truth by more than `1e-3` on a law where they share prefixes.
- **Mutation: node-1 weight only.** $\overline{gc}_k$ replaced by $g_1 c_1 \cdots c_k$ (later treatment
  factors dropped): bias above `1e-3`; zero on a law whose later treatment is randomized at 1/2 for
  every unit, the control.
- **Mutation: observed residual at a non-matching slot.** A unit that deviated contributes its
  residual: bias above `1e-3`.
- **Held reduction.** A multi-node design whose treatment never changes after node 1 (data generated
  held, declared multi-node) gives the held fit's estimates within `1e-10`.
- **Cap.** H17 fires before any learner at the computed size.
- **Refusals.** H18 triggers; H1's test turns into a fit test.

## 5. Studies

One registered study per part, gated (not `reporting`), declared before its first run, with the
families of `point-survival-hazard` (`tests/studies/point_survival_hazard_properties.py:1-36`):
interval calibration with the shrunken-SE and noise controls, double robustness (four nuisance
configurations), targeting necessity, root-n and efficiency ladder, power, and simultaneous coverage.
Exact truths and exact efficiency bounds on finite laws, computed by code that shares nothing with the
estimator (`point_survival_common.py:1-20` pattern). Correct learners are parametric and correctly
specified; the hazard learner is additive-logistic and not saturated, so targeting moves the fit and
the per-horizon iterated-mean fit differs from the hazard fit (the roadmap's acceptance). Each study
adds a `reporting` cell that fits the same law with `survival_model="iterated_mean"` (with and without
`isotonic=True`) and records the paired difference, so the evidence page can say where the two fits
differ.

Replication counts below are provisional. Each design test computes the calibration pass
probability from the SE-ratio rule (at least 0.90 per cell, arm-pooled family-wise 0.95, smallest
multiple of 400), the exact-law power of each power cell, and the control power, and the declaration
fixes them. Nothing is copied from a sibling. CPU budgets are rough (a held hazard fit at n = 2,000 with
parametric learners takes about a second on one core; to be timed in the smoke).

| study | law | primary cells | provisional R and n | rough budget |
| --- | --- | --- | --- | --- |
| `hazard-msm` (d) | held binary $A$, $W = (W_1, W_2)$ finite, $V = W_1$, $T = 5$, one cause; and a competing-risk variant at $T = 4$ | the coefficients of a logit MSM with an $a \times V$ term and a linear horizon trend; identity-link control cell | calibration 4,000 at n = 2,000; DR 1,200 per configuration; ladder 800 at 1,000/2,000/8,000 | about 15 core-hours |
| `hazard-mtp` (c) | (i) the `dose` scenario of `point_survival_common` (dose on 0..5) with "one level up"; (ii) a new finite-$W$ Gaussian-dose law, additive shift, both ratio routes; (iii) cross-fitted (ii) | the survival difference at the last node and the curve | calibration 4,000 per law at n = 2,000; DR 1,200; ladder 800 | about 30 core-hours |
| `hazard-multinode` (a) | the law of 4.3 at three nodes (and one at five nodes for the cap-free policy check) | always vs never, the rule, the policy, at each horizon | calibration 4,000 at n = 2,000; DR 1,200; ladder 800 | about 25 core-hours |
| `hazard-time-varying` (b) | the `three_arm` scenario's binary Markov $L_k$ (`survival_point.py:14-16`), held $A$; and a two-node treatment variant | rev 2 | rev 2 | rev 2 |

Controls and the failure each targets: the shrunken-SE control (SE × 0.8) must fail calibration; the
noise control must fail; in the DR family the both-wrong configuration must show bias above the
declared margin (its power is computed); in targeting necessity the plug-in of a wrong hazard must
miss (the law is chosen so that the wrong learner's plug-in contrast is not zero by construction,
unlike `point-survival-hazard`'s intercept-only learner, `point_survival_hazard_properties.py:30-34`).

Red-cell reading, declared now: a red calibration row is a finite-sample red only when the 99% interval
of its SE ratio contains 1, its coverage is consistent with 0.95 and the diagnosis finds no defect
(`guide/studies.md`, Red cells). Any other red row is a defect suspect and blocks the PR.

No comparator. R `ltmle` fits iterated means, `survtmle` a baseline treatment only, `lmtp` iterated
means; none fits these hazard targets, so the evidence is labelled Python property evidence with no
comparator, which never blocks (`guide/science.md`, Theory and comparators). Rev 2 checks whether
the Stitelman et al. (2012) software is a usable comparator for (a) and (b).

Runs: cloud runner threads (each study is under 24 hours on 4 cores), unless the local queue is idle
and faster. Fix-row studies keep priority.

## 6. Docs

Per PR, in the same PR:

- `docs/technical-reference/longitudinal-tmle.md`, "Hazard-based survival targeting": the design
  and regimen rows of the contract table, a subsection per part (the EIF, the submodel, the walk, the
  cap), the outputs table.
- `docs/technical-reference/scope-and-refusals.md`: the H-table rows of 1.2; the paragraph on H1 and
  H2 (lines 612-618) rewritten; the X70 tracking sentence (line 620) removed after PR (b).
- `docs/user-guide/survival.md`: one section per part (the survival guide's X91 sections are added
  by that thread; X70 adds its own sections below them).
- `docs/technical-reference/evidence.md` and `docs/technical-reference/index.md`: the new study
  rows.
- `docs/references.md`: Stitelman et al. (2012) and Rytgaard et al. (2022) locators once read.
- `docs/roadmap.md`: each PR edits the X70 table to drop its part; PR (b) removes X70 and adds it to
  the delivered page. The tier table row (line 85) and the tier sentence (line 71) are updated.
- Refusal messages that name X70 (`hazard.py:140`, `HAZARD_ROADMAP`) drop the roadmap id in PR (b),
  when nothing tracked remains; H15 to H18 carry none.
- Prose procedure: `python -m tests.prose`, judge, `--update`, `accepted:` reasons;
  `nox -s docs` before each handoff.

## 7. Order and dependencies

1. PR (d): needs nothing new; smallest. Study `hazard-msm`.
2. PR (c): builds on (d)'s branch only where `hazard.py` overlaps (the `HazardInputs` fields); study
   `hazard-mtp`.
3. PR (a): builds on (c); the generalized slot arrays. Study `hazard-multinode`. Its MSM cells over
   multi-node regimens enter `hazard-msm`'s next regeneration, not a rerun now.
4. PR (b): after the reading and rev 2; builds on (a).

Each PR: implementation, Opus-medium implementation review, remediation, study declaration and design
review, smoke, runner brief, run, register, PR, green CI, admin merge. X91 part G touches different
modules; docs edits stay in separate sections.

## 8. Open questions

1. *Per-horizon algorithm with `msm=`.* Recommend refusing (H14), as above: the per-horizon restart
   cannot solve scores that span horizons, and building a joint Newton solve of the coefficient scores
   would duplicate the walk.
2. *One walk per MTP regimen.* Recommend it (2.3): the weighted loss cannot hold two policies' weights,
   and the unweighted alternative needs the ratio at the shifted dose, which the classifier route
   cannot give. Cost: contrasts against an MTP regimen come from two substitution estimators; both are
   TMLEs of their own parameters.
3. *Policies at later nodes.* Recommend enumerating paths with the cap (H17), not refusing: the target
   is well posed, and the enumeration is the one (b) needs for discrete covariates.
4. *Cap value.* $5 \times 10^7$ floats per array. Recommend fixing it in code with the refusal text
   giving the numbers, not exposing it as a keyword.
5. *PR split.* One PR per part, as X91 did, rather than one PR for the row: each part has its own
   study and merges when it passes.
