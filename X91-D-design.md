# X91 part D: separable effects with baseline covariates (design, rev 2.1)

Owner: the X91 thread (`claude/project-thread-9h4v0k`). Plan: `X91-plan.md` section 7. Source:
Stensrud, Young, Didelez, Robins and Hernán (2022), read in `X91-sources.md` section 3 (arXiv v3
numbering). This note is the PR-D design section that the plan asks for. Opus medium reviews it
before any code is written.

**Rev 2** answers `X91-D-design-review.md` (verdict: revise). The changes:

- **Robustness (finding 1).** Rev 1 reused the shipped softmax fluctuation. That solves the score
  but is not robust to a wrong outcome hazard, even with a known mechanism. Rev 2 targets in the
  factor parametrization ($\operatorname{logit}\lambda_D$, then $\operatorname{logit} h_Y$ among
  the $D$-free), with one fluctuation coefficient per factor and per target, so that each factor's
  score equation is solved on its own (section 3a). This recovers the three-way robustness of
  section 2a. Eric's choice between this and a weaker first version is pending, and section 3b
  records the fallback.
- **Sources (finding 2).** Martinussen and Stensrud (2023) give the continuous-time influence
  function and a robust one-step estimator. The 2024 illness-death paper extends it. Neither is
  discrete-time or a TMLE.
- **Fixes.** The API names which cause comes first (finding 3), positivity is restated with
  refusals (finding 4), the engine is a separate module so the shipped path is untouched
  (findings 5 and 6), the targeting checks start from a non-oracle fit (finding 7), the study
  cells match the claim (finding 8), and minor findings 9 to 14 are fixed in place.

**Rev 2.1** answers the re-review of rev 2 (approve with changes): the initial fit follows the
declared order (R1), the controls avoid saturation (R2), the record shape is chosen (R3), the
`RegimenFit` fields are spelled out (R4), stale rev 1 text is gone (R5), held cells are defined
(R6), section 4 gains its missing rows (R7), the study gates the static levels (R8), and the
score scale reads each factor's rows (R9).

## 1. Estimand and identification

The data are a `TimeToEvent` (held) design: baseline covariates $W$, a baseline treatment $A$
with levels $\mathcal A$, nodes $k = 1, \dots, T$, censoring, and exactly two causes: the event
of interest $Y$ and the competing event $D$. The user declares a decomposition of $A$ into a
component $A_Y$ that acts on $Y$ only through its own paths and a component $A_D$ that acts on
$D$ only through its own paths. In the observed data $A \equiv A_Y \equiv A_D$.

The target is the risk of each cause by $t$ under the joint intervention
$(A_Y, A_D) = (a_Y, a_D)$, Stensrud et al. (2022) estimand (5). Under exchangeability,
consistency, positivity (6) and (7), and the dismissible-component conditions $\Delta 1$ and
$\Delta 2$ (Section 5.1), identification (8) (Section 5.2), with censoring (10) (Section 5.4),
reads, with order $D_k$ before $Y_k$ within a node:

$$\psi_Y(t; a_Y, a_D) = E_W \sum_{k \le t} \tilde\lambda_Y(k)\,\tilde S(k-1),\qquad
\psi_D(t; a_Y, a_D) = E_W \sum_{k \le t} \tilde\lambda_D(k)\,\tilde S(k-1),$$

where, for each $W$ (suppressed),

- $\lambda_l(k \mid a)$ is the shipped cause-specific discrete hazard of the hazard engine
  (`hazard.py` docstring): the probability of cause $l$ at $k$ among units uncensored through $k$
  and event-free before $k$, at $A = a$;
- $h_Y(k \mid a) = \lambda_Y(k \mid a) / (1 - \lambda_D(k \mid a))$ is the hazard of $Y$ among
  those also free of $D$ at node $k$ (the node order $D$ then $Y$);
- the composed hazards are $\tilde\lambda_D(k) = \lambda_D(k \mid a_D)$ and
  $\tilde\lambda_Y(k) = h_Y(k \mid a_Y)\,(1 - \lambda_D(k \mid a_D))$;
- $\tilde S(k) = \prod_{s \le k} (1 - \tilde\lambda_Y(s) - \tilde\lambda_D(s))
  = \prod_{s \le k}(1 - h_Y(s \mid a_Y))(1 - \lambda_D(s \mid a_D))$.

So $\psi_Y$ is (8) term by term. Stensrud et al. identify the $Y$ risk; the same argument,
node by node, identifies the joint law of $(\bar D, \bar Y)$ under $(a_Y, a_D)$ as the law with
the composed hazards, so $\psi_D$, the $D$ incidence of that law, is identified too.

**The order within a node changes the estimand.** With $a_Y \ne a_D$, counting $Y$ before $D$
gives a different functional. The data cannot settle it, because cause codes are labels, so the
user declares which cause comes first (section 3). In plain words: when a time step is short
the order barely matters, and when it is coarse the declared order is part of the question. At $a_Y = a_D = a$ the
composed hazards are $\lambda_l(k \mid a)$, and both reduce to the shipped cumulative incidence
of the static arm $a$.

The separable direct effect is $\psi_Y(t; a_Y, a_D) - \psi_Y(t; a_Y', a_D)$ (the $A_Y$ arm varied
at a fixed $A_D$ arm), the separable indirect effect is $\psi_Y(t; a_Y, a_D) - \psi_Y(t; a_Y, a_D')$,
and with a binary $A$ the two sum to the total effect (Section 4). With three or more levels the
algebra holds for any two chosen levels; $\Delta 1$ and $\Delta 2$ are then statements about the
components of those two levels, and the sum holds along the chosen pair only.

**Conditions that no data check verifies.** $\Delta 1$ and $\Delta 2$ fail when an unmeasured
common cause of $D$ and $Y$ exists, and they are untestable unless $A_Y$ and $A_D$ are randomized
separately. The docs and the result summary say so in plain words. The estimator itself only
needs the statistical functional above.

## 2. Efficient influence curve (chain rule, natural extension)

No source gives the discrete-time influence curve or a TMLE for (8). Martinussen and Stensrud
(2023, Biometrics 79(1):127-139; arXiv:2008.13126) derive the nonparametric influence function
of the separable effects in continuous time and build a robust one-step estimator, and a 2024
Lifetime Data Analysis paper (doi:10.1007/s10985-023-09601-y) extends it to an illness-death model.
PR-D sends both to the local paper thread, records their robustness theorem in `X91-sources.md`,
and checks section 2a against it. The discrete functional is a smooth map of the
cause-specific hazards at two levels, so its curve follows from the shipped one by the chain
rule. Each step is standard; the plan classes this as a natural extension, and the exact-law
test of section 6 checks it (influence curve equal to the Gateaux derivative).

**Step 1: the shipped curve as a sum over hazard derivatives.** For any functional
$\Phi(W) = \Phi(\{\lambda_l(k \mid a, W)\})$ of the conditional hazards, with $\psi = E_W \Phi$,
the efficient influence curve in the nonparametric model is

$$D = \sum_{a} \sum_{k} \sum_{l} \frac{1\{A = a\}\,R_k}{g(a \mid W)\,G_k(a, W)\,S(k - 1 \mid a, W)}
\frac{\partial \Phi}{\partial \lambda_l(k \mid a)}\,\bigl(dN_l(k) - \lambda_l(k \mid A, W)\bigr)
+ \Phi(W) - \psi,$$

because the at-risk probability of $(k, a)$ given $W$ is $g\,G_k\,S(k-1)$ and the multinomial
score of node $k$ is $dN_l - \lambda_l$ on the rows at risk. For a static arm, with
$\partial F_j(t)/\partial \lambda_l(k) = S(k - 1)\,[1\{l = j\} - (F_j(t) - F_j(k))/S(k)]$, this is
the shipped curve (`hazard.py` docstring, Moore and van der Laan 2009 (11)-(16)).

**Step 2: derivatives through the composed hazards.** Write
$c_l(k) = 1\{l = j\} - (\tilde F_j(t) - \tilde F_j(k))/\tilde S(k)$ for target cause $j$, so that
$\partial \tilde F_j(t)/\partial \tilde\lambda_l(k) = \tilde S(k - 1)\, c_l(k)$ for $k \le t$
and zero after. The Jacobian of the composed hazards at node $k$, with
$\rho(k) = (1 - \lambda_D(k \mid a_D))/(1 - \lambda_D(k \mid a_Y))$, is

| raw hazard | $\partial \tilde\lambda_Y(k)$ | $\partial \tilde\lambda_D(k)$ |
| --- | --- | --- |
| $\lambda_Y(k \mid a_Y)$ | $\rho(k)$ | 0 |
| $\lambda_D(k \mid a_Y)$ | $\tilde\lambda_Y(k)/(1 - \lambda_D(k \mid a_Y))$ | 0 |
| $\lambda_D(k \mid a_D)$ | $-h_Y(k \mid a_Y)$ | 1 |
| $\lambda_Y(k \mid a_D)$ | 0 | 0 |

When $a_Y = a_D$ the rows of $\lambda_D(k \mid a_Y)$ and $\lambda_D(k \mid a_D)$ are one hazard
and add: $\tilde\lambda_Y/(1-\lambda_D) - h_Y = 0$, so the curve reduces to the static one.

**Step 3: the clever covariates.** Combining the two steps, the separable target
$(a_Y, a_D, j, t)$ has clever covariates at the two levels (zero at every other level):

$$H_Y(k, a_Y) = \frac{\tilde S(k-1)}{g(a_Y) G_k(a_Y) S(k-1 \mid a_Y)}\,\rho(k)\,c_Y(k),$$
$$H_D(k, a_Y) = \frac{\tilde S(k-1)}{g(a_Y) G_k(a_Y) S(k-1 \mid a_Y)}\,
\frac{\tilde\lambda_Y(k)}{1 - \lambda_D(k \mid a_Y)}\,c_Y(k),$$
$$H_D(k, a_D) = \frac{\tilde S(k-1)}{g(a_D) G_k(a_D) S(k-1 \mid a_D)}\,
\bigl(c_D(k) - h_Y(k \mid a_Y)\,c_Y(k)\bigr),$$

for $k \le t$, summed when $a_Y = a_D$, and
$D = \sum_k \sum_l H_l(k, A)\,R_k\,(dN_l(k) - \lambda_l(k \mid A)) + \tilde F_j(t) - \psi$.
Unlike the static case, $\tilde S(k-1)/S(k-1 \mid a)$ does not cancel: it is the composed
survival over the factual survival at that level, and a held full cell can make the
denominator zero while the numerator is not (positivity, below).

**Positivity.** The separable target reads the factual hazards at both $a_Y$ and $a_D$.
Wherever $\tilde S(k-1 \mid W) > 0$ it needs $g(a \mid W)\,G_k(a, W)\,S(k - 1 \mid a, W) > 0$
for $a \in \{a_Y, a_D\}$ (positivity (6) and (7)), and, because (7) conditions on $D_k = 0$,
also $1 - \lambda_D(k \mid a_Y, W) > 0$. A held full cell breaks this even where $g\,G$ does not:
a full cell at $a_D$ with both causes present makes $S(s \mid a_D) = 0$ while $\tilde S(s) > 0$,
and a full cell at $a_Y$ where every event is $D$ makes $h_Y = 0/0$. The fit refuses both before
targeting (section 4), rather than let learner extrapolation at nodes with nobody at risk enter
the estimate. The separable weight $\tilde S(k-1)/(g\,G_k\,S(k-1 \mid a))$ can be large even
when $g\,G$ is not, and `g_bounds=` does not bound it, so the diagnostics report it per node and
the docs say so.

## 2a. Robustness

Write $R_2(Q) = \Phi(Q) - \Phi(P_0) + P_0 D(Q, g_0)$ for the exact remainder at the true
mechanism. Unlike a static cumulative incidence, $R_2$ is not zero for every wrong hazard
(review finding 1, checked on one $W$). It is zero when

- both cause-specific hazards are right at both levels (any mechanism error enters only through
  products with hazard errors), or
- $g$, $G$ and $\lambda_D$ at both levels are right (the counterpart of Stensrud's IPW form
  (11)), or
- $g$, $G$ and $h_Y$ at both levels are right (the counterpart of (12)).

The second-order remainder in general is a sum of products of mechanism errors with hazard
errors, plus the cross term $(\lambda_D - \lambda_{D,0})(h_Y - h_{Y,0})$ through the Jacobian's
curvature. A TMLE keeps this robustness only if its fluctuation leaves a correct factor where it
is. The shipped softmax submodel does not: its one coefficient per target moves a correct
$\lambda_D$ through the softmax denominator (review: bias 1.0e-3 with the score solved to
6e-14). A factor-wise fluctuation was exact in the same population-level run. Section 3a builds
that one. The claim the docs make is the three-way robustness above, under the product-rate
conditions, and nothing more.

## 3. Engine design

### 3a. A factor-wise hazard TMLE in its own module (recommended, option (b))

**Parametrization.** Each node's multinomial draw (no event, $D$, $Y$) under the declared order
is the product of two binary factors: $D$ with probability $\lambda_D(k \mid a)$, then, among the
$D$-free, $Y$ with probability $h_Y(k \mid a)$. The new module
`cleverly/longitudinal/separable.py` holds the state as $\beta_D = \operatorname{logit}\lambda_D$
and $\beta_Y = \operatorname{logit} h_Y$, shape `(n, T, L)` each, clipped into
$[\operatorname{logit}(1-\alpha), \operatorname{logit}\alpha]$. The initial values come from the
shipped `fit_hazards` (the cause-specific hazards at every level), converted once.

**Initial fit in the declared order (R1).** `fit_hazards` is already sequential: cause $j$ is
regressed on the rows at risk with no event of an earlier cause, giving $\rho_j$, in cause-code
order. A fit holding a `Separable` fits the causes in the declared order instead, the `first`
cause first, so $\rho_{\text{first}} = \lambda_D$ and $\rho_{\text{second}} = h_Y$, and fills
$\beta_D$ and $\beta_Y$ straight from the two fitted pieces. Otherwise a wrong learner for the
second cause would make both factors wrong and lose the robustness. Every `Separable` in one fit
must declare the same `first`; a mix is refused. Per-factor learners: `outcome_learner=` accepts
a mapping from cause label to learner on a separable fit, so the tests and the study can make one
factor wrong (the shipped single learner is the default for both).

**Clever covariates per factor.** For target $m$ (a regimen, a cause $j$, a horizon $t$), the
chain rule of section 2 in factor coordinates gives $H^f_Y = H_Y$ and
$H^f_D = H_D - h_Y H_Y$ level by level. Because $\Phi$ reads only $h_Y(\cdot \mid a_Y)$ and
$\lambda_D(\cdot \mid a_D)$, there is one covariate per level when $a_Y \ne a_D$:

$$H^f_Y(k, a_Y) = \frac{\tilde S(k-1)\,(1 - \lambda_D(k \mid a_D))\,c_Y(k)}
{g(a_Y)\,G_k(a_Y)\,S(k-1 \mid a_Y)\,(1 - \lambda_D(k \mid a_Y))},\qquad
H^f_D(k, a_D) = \frac{\tilde S(k-1)\,\bigl(c_D(k) - h_Y(k \mid a_Y)\,c_Y(k)\bigr)}
{g(a_D)\,G_k(a_D)\,S(k-1 \mid a_D)},$$

and $H^f_D(\cdot, a_Y) = H^f_Y(\cdot, a_D) = 0$ (the reviewer checked both numerically). At equal
levels both apply at the one level. So a separable target never moves $\lambda_D(\cdot \mid a_Y)$
or $h_Y(\cdot \mid a_D)$; those enter only through $S(k-1 \mid a)$, the $Y$-factor risk set and
$\rho$. The two factor scores sum exactly to the raw hazard score.
The influence curve is unchanged (it does not depend on the coordinates); its hazard part splits
as $\sum_k H^m_D R_k (dN_D - \lambda_D) + \sum_k H^m_Y R_k (1 - dN_D)(dN_Y - h_Y)$, the two
factor scores.

**Fluctuation.** $\beta_D \mathrel{+}= \sum_m \epsilon_{mD} H^m_D$ and
$\beta_Y \mathrel{+}= \sum_m \epsilon_{mY} H^m_Y$: each factor is a logistic submodel with its own
coefficient vector, and its loss is that factor's binomial log-likelihood on its own rows (the rows
at risk, $R_k$, for $D$; the rows at risk and $D$-free, $R_k(1 - dN_D(k))$, for $Y$). Solving both score sets on their own leaves a correct
factor where it is to first order and gives the robustness of section 2a. The one-step walk
(Rytgaard and van der Laan 2024, Section 3.4, the algorithm `walk_curve` implements) runs over
the $2M$ components with $\Sigma = \operatorname{diag}(P_n D_{mD}^2, P_n D_{mY}^2)$ from the
initial fit, and stops when every component's relative score reaches `tol`. Each score's scale
is the mean of $|w\,H^f_D|$ over the rows at risk, or of $|w\,H^f_Y|$ over the rows at risk and
$D$-free (R9).

**Held cells (R6).** Per factor and level: $\beta_D = -\infty$ for an empty $D$ cell;
$\beta_D = +\infty$ where every event is $D$ (refused at $a_Y$; at $a_D$ it zeroes $\tilde S$ after
the node, which is fine); $\beta_Y = -\infty$ for an empty $Y$ cell among the $D$-free;
$\beta_Y = +\infty$ for a full $Y$ cell. None moves under the fluctuation. Every other logit is
clipped so that $\lambda_D \le \alpha$ and $h_Y \le \alpha$.

**Saturation (R2).** One coefficient per target and factor means that when the targets reading a
factor at a level reach that factor's $(W, k)$ cells, and their covariates have full rank,
solving the scores forces the factor to the truth from any start. That is harmless for an
estimate but would let a robustness check pass for the wrong reason, so the checks of section 6
and the study's robustness cells use few targets (section 6).

**Scope of the module.** When a fit holds any `Separable`, every regimen of that fit goes through
this module, static arms as `Separable` with equal levels. So the shipped hazard path is not
touched: no refactor, and the A/B replay (`tests.canonical.replay_committed replay --all ...
compare --rtol 0`, single-threaded BLAS) stays bit for bit by construction. A fit without a
`Separable` never enters the module. A separable fit's static estimates differ from the same
regimens fitted without the separable ones, because the walk is joint, as adding any regimen
already does today.

**Monotone curves.** $\tilde F_j$ is built per unit as a running sum of the non-negative
products $h_Y(1-\lambda_D)\tilde S$ and $\lambda_D \tilde S$, reduced in one order shared by
every horizon, so a curve is non-decreasing in floating point (a case is added to
`test_survival_monotone.py`).

**What the module provides to the shipped plumbing (R4).** `target_separable(...)` returns the
same `dict[(label, cause, t), RegimenFit]` as `target_regimens`. Each `RegimenFit` gets:

- `regimen` = the `SeparablePlan` (its `label` is read by the diagnostics; `_node_kind` falls
  back to `"label"` for a plan without `is_mtp`, `is_tilt` or `is_rule`);
- `cumulative` and `cumulative_unbounded` = the observed level's $g\,G_k$, as today;
- `obs_weights`, `steps=()`, `policy=()`;
- `assignment` = the observed level code on every row. The diagnostics read it only where
  `hazard_clever` is nonzero, so on a categorical treatment the assigned column shows the shares
  of $a_Y$ and $a_D$ among the followers; the docs say so;
- `hazard_clever` = the separable weight $\tilde S(k-1)/(g\,G_k\,S(k-1 \mid A))$ on the rows at
  risk with $A \in \{a_Y, a_D\}$ and $\tilde S(k-1) > 0$, zero elsewhere, so `scored_nodes`,
  `leverage`, `max_weight` and `effective_n` read a weight as they do today;
- `hazard_constant_nodes` = the nodes with an empty or full cell the target reads ($h_Y$ at
  $a_Y$, $\lambda_D$ at $a_D$, and full cells at both levels);
- `hazard` = a `HazardFit` with `algorithm="one_step"`.

**Record shape (R3).** `HazardFit.targets` gains a factor entry: the $2M$ targets are recorded
as `(label, cause, horizon, factor)` with `factor` in `{"competing", "event"}`, in score order,
so `targets`, `score`, `score_scale` and `sigma` stay aligned. The shipped records keep their
three-entry tuples; the readers that unpack targets accept both.

**Plan objects.** `resolve_regimens(..., allow_separable=False)` refuses a `Separable` in one
place for every other estimator, with one text naming `LTMLE(survival_model="hazard")`. LTMLE
passes `True` and resolves each `Separable` to a `SeparablePlan(label, first, levels)` carrying
the two level codes and the declared order. `regimen_kinds` gains `"separable"`,
`describe_plan` gains its sentence, and `refuse_regimen_rules`, `declares_policy`,
`declares_tilt` and `tilt_nodes` skip it.

**API.** `Separable(arms={"death": 0, "relapse": 1}, first="death")`, exported from
`cleverly.longitudinal`, in `regimens=` of `LTMLE(survival_model="hazard")` and of a
`TimeToEvent` study design. `arms` maps each of the two cause labels to a treatment level;
`first` names the cause counted first within a time step, and is required. The parameters read
as any two-cause fit's: `cif_regimen[label, relapse @ t=3]` and `cif_regimen[label, death @ t=3]`;
contrasts through `reference=` read `ate_regimen[sep vs a0, relapse @ t=3]`. The setup summary
says: "risk of relapse by time 3 if treatment's effect on relapse were that of arm 1 and its
effect on death that of arm 0; within a time step, death is counted before relapse". The result
summary carries one sentence on the dismissible-component conditions.

**Algorithms.** One-step only. Because `targeting="iterative"` is the default, a separable fit
with default settings would meet that refusal, so it is an API redirection whose text says to
set `targeting="one_step"`: the per-horizon solve restarts from the initial hazards at each
horizon, and its factor-wise form is not built. `node_bounds=` is refused for now (the bounded
parametrization of `hazard.py` is for the softmax logits).

**Truncation replay.** `_refit_bound` calls `_run_hazard`; when the recipe holds a
`SeparablePlan`, `_run_hazard` dispatches to `target_separable`, and a test checks that the
replay at the fitted bound reproduces the fit.

**Support key.** The regimen kind `"separable"` enters the support key, so no static row covers a
separable fit. It reads experimental until the study of section 7 registers rows `G49.*`.

### 3b. Fallback (option (a)), if Eric chooses the simpler version

Reuse the shipped softmax fluctuation behind a `HazardTargets` family (rev 1, with review
finding 5's full reader list). The docs then claim consistency only when both cause-specific
hazards are consistent and say the estimator is not robust to a wrong hazard even with a known
mechanism. The study keeps only the hazards-right, mechanism-wrong robustness cell, adds a
hazards-wrong control, and section 3a becomes a roadmap item.

## 4. Compositions and refusals

Each row gets a test.

| composition | outcome |
| --- | --- |
| `targeting="one_step"` | the algorithm (section 3a) |
| `targeting="iterative"` (per-horizon, the default) | API redirection to `targeting="one_step"`: its factor-wise form is not built |
| `step_size=`, `max_iter=`, `tol=` | compose |
| `stopping=` other than `"relative"`, `iterate="best"` | refused in PR-D: their factor-wise rule state is not built |
| `isotonic=True` | composes as a no-op: a one-step curve is already monotone (stated in the docs) |
| a declared or known treatment mechanism (`treatment_probabilities=`) | composes: it enters only $g$ |
| a known rule or stochastic policy beside a `Separable` | refused in PR-D (a mixture form follows the same chain rule but is not built) |
| `Separable`s with different `first` in one fit | refused: one fit holds one factor order |
| censoring, `g_bounds=`, `hazard_pooling="pooled"` | compose: they act on the initial hazards and the weights |
| `node_bounds=` | refused: the bounded parametrization is for the softmax logits |
| observation weights, clusters, `repeats=`, bootstrap | compose through the shipped influence-curve plumbing (each gets a test on a separable fit) |
| RMST, the readers of the reported values, the truncation replay | compose: RMST reads $1 - \tilde S$; `curve()` and `ratio()` stay refused on competing fits as today |
| static regimens in the same fit | targeted jointly in the factor engine |
| one cause (no competing event) | refused |
| more than two causes | refused: (8) is stated for one competing event; an order for three causes is a new identification |
| `arms` keys that are not exactly the fit's two cause labels, a level the data do not hold, `first` not one of the two causes | refused before the fit |
| a full cell at $a_Y$ where every event is $D$ | refused before targeting (section 2, positivity) |
| a full cell at $a_D$ at node $s$ with $\tilde S(s) > 0$ | the horizons after $s$ are dropped from that regimen with a warning naming them; earlier horizons are reported (late full cells are common in finite samples) |
| `eliminate=` | refused: elimination removes $D$, so no $A_D$ remains to act on |
| time-varying covariates (part E) | refused before the fit: no source gives an efficient influence curve for (19) of Stensrud et al. (2021), which names it as future work |
| `survival_model="iterated_mean"`, `SDR`, `SequentialIPW`, `SequentialGComputation`, `ParametricGFormula`, `IPSI`, `StructuralNestedMean`, `LearnedRegimen` | refused in `resolve_regimens(allow_separable=False)`: separable targets need the hazard factorization; the IPW estimators (11), (12) are non-TMLE and not built |
| dynamic, stochastic, MTP or tilt arms inside `Separable` | refused: `arms` holds levels of the one baseline treatment |
| a non-held design | refused, as the hazard path refuses it today |
| the E-value, simulated confounding, generated outcomes, plasmode, `with_events`, `to_long_panel` | refused with the reason (the dismissible conditions, not exchangeability alone, carry identification; the regimen does not reread) |
| `CausalStudy` `TimeToEvent` design | composes, through the design's `regimens=` |

## 5. Learners

No new nuisance. The hazards at every level come from the shipped `fit_hazards`, which already
fits each cause's hazard with $A$ as a covariate and predicts at every level.

## 6. Exact-law checks and controls (`tests/unit/test_separable_effects_law.py`)

On the two-cause point survival law (`tests/discrete_law_point_survival.py`, `causes=2`, a
binary or three-level held $A$), with no truncation. The law gains a
`functional(..., arms={cause: level}, first=cause)` path that composes the node hazards in the
declared order, computed independently of the engine.

**Identities at the oracle start** (saturated cell learners, so the initial hazards are the
truth and targeting barely moves):

- **Estimate.** The fit equals (8) on the law for every $(a_Y, a_D)$, both causes and every
  horizon.
- **Influence curve equals the Gateaux derivative** along point-mass contaminations of the law
  (the device of `test_eliminated_competing_law.py`).
- **Reduction through the module.** `Separable` with equal levels, run through the factor engine,
  gives the static estimate and curve to rounding. This holds at the oracle start only: from a
  non-oracle start the factor engine's static estimate is a different TMLE from the shipped one
  (R8).
- **Order.** The reversed `first=` gives the order-$Y$-then-$D$ functional of the law, and differs
  from the declared one by more than the floor.
- **Nonzero witness.** At $a_Y \ne a_D$ the cross-level covariates are nonzero on the law, and the
  separable risk differs from both static risks by more than the floor.
- **Mutations of the curve**, each failing the Gateaux check by more than the floor: (i) swap the
  levels of the $D$ factor; (ii) use $\lambda_Y(k \mid a_Y)$ in place of $h_Y(k \mid a_Y)$;
  (iii) drop $\rho(k)$; (iv) cancel $\tilde S(k-1)/S(k-1 \mid a)$ as in the static case; (v) the
  other order.

**Targeting from a non-oracle start** (review finding 7). Every check here uses a single
`Separable`, the last horizon only and per-factor learners, and asserts that the stacked factor
covariates at each level have rank below that factor's $(W, k)$ cell count, so no check passes by
saturation (R2):

- **Loss derivative.** At an unsolved state, the central difference of each factor's loss along
  the walk direction of a coefficient vector $c$ equals $-n\,c \cdot s$ for that factor's scores
  $s$, at both levels (the device of `test_hazard_node_bounds.py::check_loss_derivative`).
- **Robustness witnesses with the exact mechanism**, each checked against the truth:
  (a) $\lambda_Y$ wrong at both levels (an `ArmOnly`-style learner, as in
  `test_hazard_survival_mutations.py`), $\lambda_D$ right: the targeted estimate is the truth;
  (b) $\lambda_D$ wrong with $h_Y$ right: the truth. Each is also run with a shared coefficient
  across the two factors (the softmax-like mutation), which must miss by more than the floor.
- **Both-wrong control.** $\lambda_D$ and $h_Y$ both wrong with the exact mechanism: misses the
  truth by more than the floor, as section 2a predicts.
- **Score-scale and constant-node mutations.** A scale built from the static formula, and a
  constant-node rule that flags every cell at both levels, each change a recorded output.
- **Monotone curve** in floating point (`test_survival_monotone.py` gains a separable case).
- **Refusal tests** for each refused row of section 4, with the text matched, and a test of the
  dropped-horizon warning.
- **Truncation replay** at the fitted bound reproduces the fit.

**The shipped path.** No shipped hazard code changes, so the A/B replay
(`tests.canonical.replay_committed replay --all ... compare --rtol 0`, single-threaded BLAS) is
run once before the PR and must be bit for bit.

## 7. Study `separable-effects` (Python gate; comparator runs pending)

No package implements a separable-effects TMLE. The authors' g-formula and IPW scripts with a
bootstrap are a related, non-TMLE comparator. Under "Theory and comparators" their absence
blocks nothing; the evidence page records "comparator runs pending" and names the independent
evidence (the exact-law truth, and Stensrud's IPW (11) with the true hazards and mechanism on a
few cells as a cheap cross-check inside the study).

- **Law.** The two-cause point survival law with a binary $A$ and baseline $W$, hazards chosen so
  the separable risks differ from both static risks by several standard errors, censoring
  present, and the truth computed exactly by (8) in the declared order. The docs say the law is
  built so that $\Delta 1$ and $\Delta 2$ hold; the statistical truth does not need them.
- **Arms.** $\psi_Y$ and $\psi_D$ at $(1,0)$ and $(0,1)$ at three horizons, the static levels
  $a_0$ and $a_1$ of the same fit (estimated by the factor engine, so the shipped static evidence
  does not cover them, R8), and the separable direct and indirect effects, in-sample and
  cross-fitted.
- **Gates.** Bias, coverage and SE calibration by the shared rules (`primary_replicates` at
  `PRIMARY_CLAUSE_SHARE`, the pooled calibration rule on an 8,000-draw pilot), with the
  shrunken-SE and noise controls.
- **Robustness cells** matching section 2a, each with its exact-law limit computed independently
  of the engine and read by the design test: (a) $\lambda_Y$ wrong, mechanism right; (b)
  $\lambda_D$ wrong with $h_Y$ right, mechanism right; (c) hazards right, mechanism wrong. An
  untargeted control in (a) shows the targeting step moves the estimate, and a both-wrong control
  ($\lambda_D$ and $h_Y$ wrong) shows the miss. Each cell is sized against its bias margin at the
  binding confidence bound. The robustness cells fit a single `Separable` at the last horizon on
  a law whose $W$ has more cells than those cells' targets, and the design test asserts the rank
  condition (R2).
- **Size.** n and replicates follow the pilot under the design review (Opus) before the run, at
  the same rule (smallest multiple of 400 reaching the pass share). Seed streams distinct from
  every other study.
- **Run.** A Sonnet-medium runner thread; registration in the evidence registry, the grid row and
  support rows `G49.*`.

## 8. Docs

- `docs/technical-reference/longitudinal-tmle.md`: a "Separable effects" section with the
  estimand, conditions, the curve and the refusal of part E.
- A user-guide paragraph in the survival tutorial's competing-risks section, in plain words: what
  the decomposition means, the condition that no unmeasured common cause of the two events
  exists, and one example.
- `evidence.md`, `technical-reference/index.md`, `validation-grid.md`, the method-evidence page,
  `roadmap.md` X56 (b) removed and (c) kept as refused, `references.md` Stensrud et al. (2022),
  Martinussen and Stensrud (2023) and the 2024 illness-death paper.
- The technical reference states the robustness of section 2a exactly, says the declared order
  matters, and says `g_bounds=` does not bound the separable weight.
- Prose ledger and `nox -s docs` per CLAUDE.md.

## 9. Order

1. The law's separable functional and the engine-independent truths (tests first).
2. `separable.py`: the factor state, the covariates, the one-step walk, `target_separable`.
3. `Separable`, `SeparablePlan`, `resolve_regimens(allow_separable=)`, the estimator wiring,
   refusals, summaries, the design path.
4. The exact-law and targeting checks of section 6, and the A/B replay.
5. Docs, then the implementation review (Opus medium), then the study design and pilot, the
   design review, the runner brief, registration and merge on green.

## 10. Open questions (recommendations)

1. **Robustness (pending Eric).** Option (b), the factor-wise TMLE of section 3a, is
   recommended over option (a) of section 3b: the published one-step estimator is robust in this
   sense, so a TMLE without it would be weaker than the literature.
2. **API shape.** Resolved by the review: `Separable(arms=..., first=...)` as a regimen value.
3. **Report $\psi_D$.** Recommended: the shipped hazard path reports every cause's incidence, and
   $\psi_D$ is the quantity that shows the $A_D$ component at work.
4. **Three-level $A$.** Supported by the derivation; recommended to allow it with any two levels,
   since the hazard engine already fits every level.

## 11. Implementation record (2026-11-08)

Branch `claude/project-thread-9h4v0k` of cleverly-tmle. Deviations from sections 3 to 8, each
judged by the Opus implementation review (verdict: approve with changes; fixes applied):

- **Newton handover.** The one-step walk stalled near a relative score of 1e-4 on cross-fitted
  starts and ran for over ten minutes. When its relative score has not halved over 50 accepted
  steps, the walk continues with Newton steps on the same factor-wise logistic submodel at the
  current covariates (the classical iterative TMLE) and reports the state with the smallest
  relative score; the record ends at that state and a stall reads `newton_stalled`. Both phases
  solve the same factor scores, so section 2a is unchanged. Robustness witnesses run through
  both phases.
- `n_bootstrap=` is refused rather than composed. The positivity refusal and the dropped
  horizons happen inside `target_separable`, after the learners.
- A `separable` regimen kind on the support key keeps every static-arm row off these fits,
  whose static arms come from the factor engine (R8).
- Time-varying covariates are refused with `inference_gap` before the fit (section 4, part E).
- Docs state section 2a as sufficient conditions (Martinussen and Stensrud 2023, Sec 3.1; Breum
  et al. 2024, Lemma 3; `X91-sources.md` section 9), not as a claim that both-wrong is
  inconsistent.

## 12. Study declaration (before the pilot)

Code: `tests/studies/separable_effects{,_law,_properties,_pilot}.py`,
`tests/unit/test_separable_effects_design.py`. Seeds 20261194 and 2026119401, distinct from
every registered study.

- **Law.** `survival_law(causes=2)`: binary `W`, three-level held `A`, three nodes, censoring,
  relapse and death; truths by identification (8) with death first, computed by the law.
  Every separable incidence at `t = 3` sits more than three efficient SEs at n = 16,000 from
  both static incidences.
- **Primary.** `a0`, `a1`, `sep10` (relapse 1, death 0), `sep01` (relapse 0, death 1); both
  causes at `t = 1, 2, 3` and the contrasts against `a0` (41 estimands; `sep10` vs `a0` for death
  at `t = 1` is identically zero and left out). Scenarios `in_sample` (one fold) and
  `cross_fitted` (two folds, which reaches the Newton phase), n = 16,000, saturated learners.
  Smoke: 0.8 s and 5.7 s per fit.
- **Robustness** (n = 16,000, R = 1,000), all on `cif_regimen[sep10, relapse @ t=3]`:
  `event_hazard_wrong` and `competing_hazard_wrong` (positive; exact-law limit = truth to
  8e-11), `both_hazards_wrong` (control; limit 0.036 off, 2.9 efficient SEs), and
  `mechanism_wrong` (positive; cross-fitted `LTMLE` with a prior-only treatment model; in
  sample the saturated hazards already solve every score, so the estimate equals the
  correct-mechanism one, and the design test pins that identity). The first three run
  the factor engine with the exact mechanism and one target, because `LTMLE` takes one hazard
  learner for both causes and so cannot declare one wrong factor; the primary scenarios
  measure the wiring. The declared shifts (`SHIFT_D = (1.5, -1.0, 0.5)`, `SHIFT_Y = (0.8, 2.0,
  -1.0)` by level, scaled by `W`) put each one-factor start 2.2 efficient SEs from the truth, so
  the targeting step has to move it. They were enlarged before any pilot draw, when the design
  test found the first relapse shift only 0.58 SE off.
- **Exactness.** The in-sample fit on the exact sample returns every truth to 1e-10. Its
  cross-fitted fit misses by at most 0.13 efficient SEs, because a fold of the exact sample is
  not exact.
- **Failures.** A fit whose targeting record is not converged (`newton_stalled`,
  `line_search_exhausted`, `max_iter_reached`) raises a recordable error in the study and counts
  against the 1% failure bound, although the shipped fit only warns. The pilot writes
  convergence into every row. A dropped horizon raises `KeyError` and stops the run; it cannot
  happen at n = 16,000 on this law.
- **Design review** (Opus, before the pilot): ready after fixes; the three pre-pilot fixes
  (empty mechanism cell, invisible convergence, module list) and the text fixes landed in
  cleverly-tmle 5cae531b. Deferred to the sizing change: the control's discrimination check
  by `bias_discriminated_probability`, the post-pilot size tests, and no calibration claim for
  the positive robustness cells (their IC understates the spread a little).
- **Calibration** (n = 16,000): the separable direct effect `ate_regimen[sep10 vs a0, relapse
  @ t=3]` in sample, and `cif_regimen[sep01, death @ t=3]` cross-fitted.
- **Sizes.** `PRIMARY_REPLICATES` and `CALIBRATION_REPLICATES` are placeholders (2,800 and
  4,800) until the pilot (`separable_effects_pilot.py`, about 17 core-hours) sets them by the
  shared rules; the design review reads the pilot first.

## 13. Pilot and sizing (after the pilot, before any declared draw)

Pilot: cleverly-tmle a734b24e (runner, 4h15m on 4 cores). No refusal in any label. Coverage
0.951 in sample and 0.949 cross-fitted over 41 estimands × 1,000 draws; calibration cells
SE ratio 0.995 and 1.012 at 8,000 draws.

- **Unconverged fits.** None in sample; 2.6% of cross-fitted fits (26/1,000 primary, 177/8,000
  calibration) and 10/300 of the cross-fitted wrong-mechanism cell stop short of `tol = 1e-10` at
  relative scores near 1e-3, covering at 0.953. At such a state the Jacobian of the 48 factor
  scores has rank 42 (four identically zero event-factor scores for death at t = 1, two
  duplicated targets) and singular values down to 1e-6, with the residual along those
  directions; a root needs coefficients of order 10^2. Damped Newton, a finite-difference
  Jacobian Newton with backtracking, and walks of 20,000 steps did not reach `tol` on the worst
  draws (two of six reached it by walking alone). Reading: 12 targets per factor and level
  against 6 saturated cells, with fold-specific starts, leave a second-order residual.
  Decision: the study keeps these fits (the shipped estimator returns them with a
  `ConvergenceWarning`) instead of counting them as failures, declared in the study docstring
  and the red-cell readings; the technical reference states the behaviour. The engine is
  unchanged.
- **Sizes.** Primary 8,400 (`primary_replicates`, PRIMARY_CLAUSE_SHARE; the cross-fitted lowest
  coverage 0.924 sets it), calibration 4,400 (pooled rule at SIZED_SHARE), robustness 2,000 (the
  event-hazard cell's 80% upper pilot bias 0.144 needs it). cleverly-tmle 1756a124.
