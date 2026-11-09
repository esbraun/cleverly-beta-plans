# X91 part F: the drift-corrected survival TMLE of Díaz (2019) (design)

Rev 1, 2026-11-09. Cloud thread 9h4v0k. Code read at cleverly-tmle `57024984` (main after #586;
read through `git show HEAD:`, since part B is being implemented in that checkout).

- Plan: `X91-plan.md` section 8; audit `X91-F-audit.md` (sections 3 and 4, the paper check in
  section 8, Eric's option A in section 9).
- Source: Díaz (2019), arXiv:1709.00401v3, as read in `X91-sources.md` section 6a and 6a.1
  (`origin/main`, plans #510). Equation and condition numbers are the PDF's.
- Format model: `X91-B-design.md`.

Markers. **[derivation]** marks this note's reasoning. **Departure** marks a stated choice that
differs from the source or from point `DRTMLE`, with its reason. **[confirm]** marks what the 6a
read does not record. Section 12 lists them. One of them, eq. (9), blocks coding of the clever
covariates (section 4.3).

Notation (arm 1; arm 0 swaps $A$ for $1 - A$ and $g_A$ for $1 - g_A$). $S(t, w) = \prod_{m \le t}
\{1 - h(m, w)\}$, $G(t, w) = \prod_{m=0}^{t-1}\{1 - g_R(m, w)\}$, $G_g(t, w) = g_A(w) G(t, w)$,
$C_h(k, w) = S(\tau, w)/S(k, w)$, $M(w) = \sum_{t \le \tau} S(t, w)$. $I_t$ is the paper's
at-risk indicator for the event at $t$, $J_t$ the one for censoring at $t$ (6a.1 item 1).

## 1. What ships and what is refused

**Ships.** `method="drtmle"` on a `TimeToEvent` design with one binary baseline treatment, one
event type and right censoring. For each requested horizon $\tau$ and each arm $a$ it runs the
Section 5 algorithm of Díaz (2019) and reports $F_a(\tau) = 1 - \theta_a(\tau)$ under hazard
`LTMLE`'s names (`risk_regimen[...]`), the risk difference (`risk_difference[...]`) and
`ratio()`. The interval is the Wald interval from the corrected influence curve
$D - D_L - D_R - D_A$ (Theorem 2), status `influence_curve` (option A).

**Contrasts.** The paper targets one arm. Both arm estimators are asymptotically linear on the
same rows, so the risk difference has curve $D_{F_1} - D_{F_0}$ and `ratio()` applies the delta
method: the stacking argument of point `DRTMLE` (`theorem.md` "steps" rows), a natural extension.

**Refused, each with a test.** All pre-fit except the rows marked "on call".

| request | code | roadmap | reason in the message |
| --- | --- | --- | --- |
| a `LongitudinalTreatment` or long panel: covariates after baseline or a treatment at several nodes | `implementation_gap` | F5 | the source has baseline covariates and one decision; its Discussion names time-dependent confounding of censoring as future work |
| two or more causes | `implementation_gap` | X62 (new part) | the source has one event type; no drift terms for cause-specific hazards are derived |
| more than two treatment levels, a continuous treatment | `implementation_gap` | X62 | the source defines $g_A$ for a binary $A$ |
| a rule, a known stochastic policy, a modified treatment policy | `implementation_gap` | F5 | static arms only; each changes the clever covariates |
| `eliminate=` | `implementation_gap` | X62 | an eliminated cause adds a coarsening factor the drift terms do not include |
| a `Separable` regimen | `implementation_gap` | X62 | part D's factor-wise engine; no source gives its drift terms |
| `targeting="one_step"` | `implementation_gap` | X62 | Díaz gives a per-horizon iteration of three logistic submodels, no universal submodel |
| `survival_model="iterated_mean"` | `api_redirection` | none | the source is hazard based; names `survival_model="hazard"` |
| `simultaneous=True` (the default here is `False`), `n_multiplier`, `multiplier_kind` | `inference_gap` | X62 | a band over horizons needs the joint curve of separately targeted horizons; no source treats it |
| `rmst()` on the result (on call) | `inference_gap` | X62 | RMST needs every node up to the horizon targeted with its own drift equations; only the requested horizons are |
| `isotonic=True` | `implementation_gap` | X62 | each horizon is a separate fit; projecting them has no source |
| `node_bounds=`, `ratio_trim=`, `msm=` | `implementation_gap` | X62 | not in the source |
| `stopping`, `step_bound`, `iterate`, `step_size`, `tol` other than default | `invalid_declaration` | none | the stopping rule is the source's (section 4.4) |
| `guard=("Q",)` or `("g",)` | `implementation_gap` | X62 | the source fluctuates all three; one block alone is not described |
| `reduction="bivariate"`, `reduced_*_learner`, `reduced_crossfit`, `update_order`, `evaluation` | `invalid_declaration` | none | settings of the point engine; the survival reductions use the fixed smoother of section 5 |
| `randomized=True` | `api_redirection` | none | declare `treatment_probabilities=` on the design |
| observation weights | `implementation_gap` | X62 | weighted reductions and a weighted stopping rule are not in the source and not measured |
| `n_bootstrap > 0`, `repeats > 1` | `implementation_gap` | X62 | not measured; each draw reruns every reduction |
| `truncation_curve()`, `simulated_confounding`, `retarget` on the result (on call) | `implementation_gap` | X62 | each reruns the reductions and the loop; none is measured |

**Accepted.** `n_folds` (1: Theorem 2, in sample; $\ge 2$: Theorem 3, the default 10 as
`LTMLE`), `g_bounds`, `hazard_pooling` (the shared censoring and hazard pooling), the three learners, `id=` (clusters:
the rowwise curve is summed by cluster as for every longitudinal fit, with the few-cluster status),
`guard=()` (reduces to hazard `LTMLE`, section 9 check 1), `treatment_probabilities=` and the new
`censoring_probabilities=` (section 6).

## 2. Where it lives in the API

Point DR-TMLE is `DRTMLE(TMLE)`; its method layer `DRTMLEMethod.estimator_kwargs(longitudinal=True)`
raises F5 today (`methods.py:1791-1799`).

| option | for | against |
| --- | --- | --- |
| an `LTMLE` keyword `drift=True` | no new class | three fluctuated nuisances, a record and twenty refusals would branch through `LTMLE.fit` |
| a class `SurvivalDRTMLE(LTMLE)` plus `method="drtmle"` on the study layer | mirrors `DRTMLE(TMLE)` and part B's `SurvivalCTMLE(LTMLE)`; refusals in one class; no new method name | needs the part B hook |
| the study layer only | smallest surface | no engine-level home or test target |

**Recommendation: the second row.**

- `cleverly.longitudinal.SurvivalDRTMLE(regimens, *, reference=None, horizons=None,
  outcome_learner=None, treatment_learner=None, censoring_learner=None, n_folds=10,
  g_bounds=DEFAULT_LONGITUDINAL_G_BOUNDS, guard=("Q", "g"), max_iter=200, hazard_pooling="node",
  random_state=None)`, with `survival_model="hazard"`,
  `targeting="per_horizon"` and `simultaneous=False` fixed. Class attributes `_estimator = "tmle"`
  and `_support_engine = ("drtmle", "univariate")` (part B's L1 device for `_support.py`).
- **Hook.** Part B adds `LTMLE._hazard_block(prepared, plans, levels, folds, learners, bounds,
  targeting) -> (mechanism, fits, initial, replay_recipe)`, spanning `_fit_mechanism`
  (`estimator.py:5378`) through `_run_hazard` (`:5481`). `SurvivalDRTMLE` overrides it: it calls
  the inherited `_fit_mechanism` and `fit_hazards` unchanged (so the initial $\hat g_A$, $\hat g_R$,
  $\hat h$ are the out-of-fold fits every hazard fit uses), then calls `target_drift` (section 8) in
  place of `_run_hazard`, and returns `RegimenFit`s keyed by `_fit_key` with the corrected curve in
  the curve slot. Everything after the hook (`_estimates`, contrasts, `summary()`) is shared.
- **`result.mechanism`** is the initial out-of-fold `Mechanism` (positivity rows); the targeted
  $\tilde g_A$, $\tilde g_R$ go in the record (section 7).
- **Method layer.** `DRTMLEMethod.estimator_kwargs(longitudinal=True)` returns `guard` and the
  shared translation, refusing point-only settings; the F5 raise moves into `SurvivalDRTMLE`'s
  pre-fit refusals, so a panel still gets the F5 text.
- **Study layer.** `_estimate_longitudinal` (`study.py:5731`) picks `SurvivalDRTMLE` for a
  `DRTMLEMethod`. `available_methods()` reports `drtmle` available on a held survival design with
  one cause, two static arms, no `eliminate=` and no `Separable`; `_variant_roadmap`
  (`study.py:3685`) returns F5 or X62 for the rest, by section 1.

## 3. The order within a time step

**Source (6a.1 item 1).** $R_t = 1$ means censored at $t$. The order is $R_0, L_1, R_1, L_2,
\ldots$: the event at $t$ precedes censoring at $t$. $G(t) = \prod_{m=0}^{t-1}\{1 - g_R(m)\}$,
$I_t = 1\{\bar R_{t-1} = 0, \bar L_{t-1} = 0\}$, $J_t = 1\{\bar R_{t-1} = 0, \bar L_t = 0\}$.

**Container.** At node $k$ the order is $C_k$ (retention $c_k$), then the event
(`event_indicators`, `hazard.py:725-750`); $G_k = \prod_{s \le k} c_s$; `at_risk[:, k-1]` is
uncensored through $k$ and event-free before $k$.

**The map [derivation].** Censoring after the event check at $t$ is censoring before the event
check at node $t + 1$, and the source's $R_0$ is the container's $C_1$. So

| source | container |
| --- | --- |
| $1 - g_R(m, w)$, $m = 0, \ldots, K - 1$ | $c_{m+1}(a, w)$ |
| $G(t, w)$ | $G_t(a, w)$ (same product, no shift) |
| $I_t = 1$ | `at_risk[:, t-1]` |
| $J_m = 1$ (at risk of censoring at $m$) | eligible for $C_{m+1}$: uncensored through $m$, event-free through $m$ |
| $R_m$ | $1 - C_{m+1}$ on those rows |
| $L_t$ | the event at node $t$ on `at_risk[:, t-1]` |

Díaz has $R_0$, so nothing is dropped. On `TimeToEvent` times are positive, so $C_1 \equiv 1$
(node 1 in `Mechanism.no_censoring_nodes`) and $g_R(0) \equiv 0$ is held. $\tau \le K$. One
function `_paper_view(data, mechanism, level)` relabels once; every later formula uses the source's
indexing (check 2).

## 4. The algorithm (Sec 5, Steps 1 to 5)

### 4.1 Step 1: initial nuisances and indices

$\hat g_A$, $\hat g_R(m, \cdot)$ and $\hat h(t, \cdot)$ are the inherited out-of-fold fits at level
$a$ (`Mechanism.treatment[0][label]`, `censoring[m][label]`, `InitialHazards.hazards`). The
cumulative $\hat G_g(t) = \hat g_A \hat G(t)$ is bounded by `g_bounds` (product first, as
`Mechanism.cumulative_with_unbounded`). The indices, per row: $\hat C_g(t) = \hat G_g(t)$ for
$t = 1, \ldots, \tau + 1$; $\hat C_h(k) = \hat S(\tau)/\hat S(k)$ for $k = 0, \ldots, \tau$;
$\hat M$; $\hat S(\tau)$. They are computed once from the initial fits and **held fixed** through
the loop (the source fits the reductions once, 6a.1 item 7).

### 4.2 The auxiliary regressions (eqs. (7), (8), verbatim in 6a.1 item 4)

| name | outcome | index | rows | count per arm and horizon |
| --- | --- | --- | --- | --- |
| $e_R(k)$ | $\{R_k - \hat g_R(k, W)\}/\hat G_g(k+1, W)$ | $\hat C_h(k)$ | $J_k = 1$, $A = 1$ | $k = 0, \ldots, \tau - 1$ |
| $e_L(t)$ | $\hat C_h(t)\{L_t - \hat h(t, W)\}$ | $\hat C_g(t)$ | $I_t = 1$, $A = 1$ | $t = 1, \ldots, \tau$ |
| $e_A$ | $\{A - \hat g_A(W)\}/\hat g_A(W)$ | $\hat M$ | all rows | 1 |
| $d_k(t)$ | $R_t$ | $\hat C_h(k)$ | $J_t = 1$, $A = 1$ | pairs $(k, t)$ |
| $b_k(t)$ | $L_t$ | $\hat C_h(k)$ | $I_t = 1$, $A = 1$ | pairs $(k, t)$ |
| $u_k(t)$ | $R_t$ | $\hat C_g(k)$ | $J_t = 1$, $A = 1$ | pairs $(k, t)$ |
| $v_k(t)$ | $L_t$ | $\hat C_g(k)$ | $I_t = 1$, $A = 1$ | pairs $(k, t)$ |
| $q$ | $A$ | $\hat S(\tau)$ | all rows | 1 |

Each is one univariate regression, fitted separately per $t$ (and $k$), unweighted, never pooled
over $t$ (6a.1 item 4 note (a)). In the source the regressions condition on the limits; C4 replaces
them by $\hat C_g$, $\hat C_h$, $\hat M$, which is what is fitted. The ranges of $(k, t)$ for $d$,
$b$, $u$, $v$ are fixed by eq. (9) **[confirm]**; the design sizes for $t < k \le \tau$, at most
$4\tau^2 + 2\tau + 2$ smooths per arm and horizon. With cross-fitting, every index and outcome
uses the out-of-fold nuisance values and each regression is fitted once on all rows (Step 1; Sec 5.1
cross-fits only $\hat\eta$). The smoother is section 5.

### 4.3 Step 2: the clever covariates (eq. (9)): blocking [confirm]

The 6a read records the scores and the EIF covariate but not eq. (9) itself:
$\hat Z(t, W) = \hat S(\tau)/\{\hat g_A \hat S(t) \hat G(t)\}$;
$D_{A,\hat g} = -H_A(W)\{A - \hat g_A(W)\}$;
$D_{R,\hat g} = -\sum_{k=0}^{\tau-1} A J_k H_R(k, W)\{R_k - \hat g_R(k, W)\}$;
$D_{L,\hat h} = -\sum_{t=1}^{\tau} A I_t H_L(t, W)\{L_t - \hat h(t, W)\}$.
**PR-F does not code $H_A$, $H_R$, $H_L$ until eq. (9) is transcribed verbatim** (with the $(k, t)$
ranges and the sums), a short item for the local paper thread (section 12, item 1).

**A pairing to check against eq. (9) [derivation].** In the branch $h_1 \ne h_0$ the drift that
Theorem 1's proof keeps is $-\sum_t E_0[A I_t e_L(t)\{1/\hat G_g(t) - 1/G_{g,0}(t)\}]$ (6a.1 item 5).
It is linear in $\hat g - g_0$, so it is represented by scores of the mechanism, $D_A$ and $D_R$.
Linearizing $1/\hat G_g(t)$ in $\hat g_A$ and $\hat g_R(m)$, $m < t$, gives coefficients built from
$e_L$ and from the at-risk probability $E_0[A I_t \mid C_g]$, which with $h$ wrong must come from
the true hazards projected on the mechanism index, that is from $u$ and $v$. Symmetrically the
branch $g_1 \ne g_0$ needs an $h$-score $D_L$ with coefficient from $e_R$, $e_A$, $d$, $b$, $q$.
This is the pairing of Benkeser et al. (2017), where the Q-residual regression enters the
g-score, and of 6a.1 item 4 note (e). It implies $D_A = D_R = 0$ when $h_1 = h_0$ (because $e_L =
0$) and $D_L = 0$ when $g_1 = g_0$. The Theorem 2 text quoted in 6a.1 item 8 states the opposite
assignment ("(i) if $(g_{A,1}, g_{R,1}) = (g_{A,0}, g_{R,0})$ then $D_{R,g_1} = D_{A,g_1} = 0$").
Either the quote, the paper or this derivation has the pair swapped. The transcription of eq. (9)
settles which reduction enters which $H$, and check 4 pins whichever pattern eq. (9) gives against
a population computation, so a swap cannot pass silently.

### 4.4 Steps 3 and 4: the submodels and the loop

Each iteration, with $H$ and $\hat Z$ recomputed from the current $(\tilde g_A, \tilde g_R, \tilde h)$
and the Step 1 reductions held fixed (6a.1 item 7):

| submodel | rows | outcome | offset | covariates |
| --- | --- | --- | --- | --- |
| (14) $g_A$ | all $n$ (short form) | $A$ | $\operatorname{logit} \tilde g_A$ | $\varepsilon_A H_A$ |
| (15) $g_R$ | long form, $J_m = 1$, $A = 1$, $m = 0, \ldots, \tau - 1$ | $R_m$ | $\operatorname{logit} \tilde g_R(m)$ | $\varepsilon_R H_R(m)$, one $\varepsilon_R$ over $m$ |
| (16) $h$ | long form, $I_t = 1$, $A = 1$, $t = 1, \ldots, \tau$ | $L_t$ | $\operatorname{logit} \tilde h(t)$ | $\varepsilon_{L,1} H_L(t) + \varepsilon_{L,2} \hat Z(t)$ |

Each is an unpenalized logistic maximum-likelihood fit of its $\varepsilon$ (Newton on one or two
parameters), all three fitted from the same current state, then applied.
Rows with $g_R(0) \equiv 0$ held (node 1 on `TimeToEvent`) and cells held at zero or one by
`HazardInputs.empty` and `full` are left out of (15) and (16) and keep their values. After each
update the hazard logits are clipped by `alpha` as in `hazard.py`, and $\tilde G_g$ is re-bounded
by `g_bounds`.

**Stopping.** Stop when $\max\{|\hat\varepsilon_A|, |\hat\varepsilon_R|, |\hat\varepsilon_{L,1}|,
|\hat\varepsilon_{L,2}|\} < 10^{-4} n^{-3/5}$ (the source's rule, with both $h$ coefficients),
$n$ the number of rows with positive weight. **Departure:** the source states no iteration cap;
`max_iter=200`, and a fit that hits it warns (`ConvergenceWarning`), keeps its last iterate and
records `converged=False`, as hazard `LTMLE` does. The record also reports the four score means
$P_n \hat D$, $P_n \hat D_A$, $P_n \hat D_R$, $P_n \hat D_L$ at the stop.

**Step 5.** $\tilde\theta = n^{-1}\sum_i \prod_{m \le \tau}\{1 - \tilde h(m, W_i)\}$; the reported
risk is $1 - \tilde\theta$ and its curve is the negative of the survival curve below.

### 4.5 The influence curve (Theorem 2)

$\hat{\mathcal D} = D_{\tilde\eta, \tilde\theta} - D_{L,\tilde h} - D_{R,\tilde g} - D_{A,\tilde g}$,
rowwise, with $D$ the EIF (5) (6a.1 item 2) at the targeted state and the three scores at the
targeted state with the Step 1 reductions. $\hat\sigma^2$ is its empirical variance (cluster sums
under `id=`); the interval is Wald. The arm-0 curve uses $1 - A$ and $1 - \tilde g_A$; the risk
difference is the rowwise difference of the two arm curves.

### 4.6 Cross-fitting (Theorem 3, Sec 5.1)

With `n_folds >= 2` the first iteration's $\hat\eta$ are `LTMLE`'s out-of-fold fits; indices and
reductions read them, and later iterations fit full-sample $\varepsilon$ on those offsets. That is
the source's construction (C3 and C4, no C2). `n_folds=1` is Theorem 2 and needs C2, which no fit
can check; the default stays cross-fitted, since in-sample is the worst measured DR-TMLE case
(`theorem.md`, "A data-adaptive mechanism").

### 4.7 Arms and horizons

Each (arm, horizon) is one run of Steps 1 to 5 with its own reductions ($C_h$, $M$, $S(\tau)$
depend on $\tau$) and targeted state; arms share no $\varepsilon$. `horizons=None` means grid
times where both arms have events; the docs advise few horizons (cost grows as $\tau^2$). An arm
with no event before a horizon takes `constant_node_plugin`.

## 5. The smoother

The source's example (10) is a kernel regression on the index among the subpopulation rows,
unweighted. PR-F fixes one deterministic univariate smoother for all eight families:

- **Estimator.** Nadaraya-Watson with a Gaussian kernel (local constant), on the index values of
  the subpopulation rows, evaluated at every row's index.
- **Binning.** Linear binning onto $B = 401$ equally spaced points spanning the subpopulation's
  index range, kernel sums by direct convolution on the grid, linear interpolation back to rows.
  Bin weights are accumulated after a stable sort on the index, so the result does not depend on
  row order in the last bit.
- **Bandwidth.** Leave-one-out cross-validated squared error over the fixed grid $h_j = c_j h_0$,
  $c_j = 2^{(j-10)/5}$, $j = 0, \ldots, 20$, with $h_0 = 0.9 \min(\mathrm{sd}, \mathrm{IQR}/1.34)
  m^{-1/5}$ on the $m$ subpopulation rows. The LOO fit removes each row's own binned weight;
  ties go to the larger bandwidth.
- **Degenerate cases.** Fewer than 20 subpopulation rows, a constant outcome, or an index with zero
  spread (for example $\hat C_h(\tau) \equiv 1$): the regression is the subpopulation mean, and the
  record counts it.

Why this one:

| property | reason |
| --- | --- |
| it is the source's | (10) is a kernel smoother on the scalar index; the study then replicates the paper's construction |
| outputs stay in range | local constant is a convex combination of outcomes, so $d$, $b$, $u$, $v$, $q$ lie in $[0, 1]$ and the $e$'s within their outcomes' range; a local-linear or spline fit can leave $[0, 1]$ in a denominator |
| rate for C4 | for a twice-differentiable target the interior $L_2$ error is $O_P(n^{-2/5})$ at $h \asymp n^{-1/5}$, and the boundary layer contributes $O(h^{3/2})$; both are $o_P(n^{-1/4})$ **[derivation; standard kernel theory, no source read here]** |
| deterministic and cheap | no random split, no learner seed; $O(m + B^2)$ per regression, so $4\tau^2$ regressions per arm and horizon cost little beside the nuisance fits |
| not the point engine's learners | `DRTMLE`'s reduced regressions use learners (`reduced.py:442`); with hundreds of reductions per fit, their folds and seeds would dominate cost and reproducibility |

C4 is a condition against the estimated-index target, which the smoother can meet. It does not
touch the linear term of the audit, which is about the estimated versus the true index.

## 6. `censoring_probabilities=` on `TimeToEvent`

Case 2 of the audit (both $g_A$ and $G$ declared known) is unreachable today: `TimeToEvent`
accepts `treatment_probabilities=` only, while `LongitudinalData` and `LTMLE.fit` take both
(`data.py:542-543`, `sequential.py:1497-1502`).

- **API.** `TimeToEvent(..., censoring_probabilities: Mapping[float, str] | None = None)`: grid time
  $g_j$ ($0 < g_j < g_K$) to the column of $P(\text{still observed after } g_j \mid A, W,
  \text{event-free and observed through } g_j)$, the unit's own retention at its received arm.
  `from_time_to_event` maps $g_j$ to container node $j + 1$ (section 3) and passes the columns as
  the container's `censoring_probabilities`; node 1 stays the no-censoring node. Grid times left out
  are estimated; the docs say that case 2 needs every node declared.
- **Read at the observed arm only [derivation].** `fit_mechanism` hands one declared retention array
  to every plan (`sequential.py:1497-1499`). Every term that divides by $G$ here carries $1\{A = a\}$
  (the EIF, $e_R$, $d$, $u$, (15)), so a retention at the received arm is all the arm-$a$ estimate
  reads. A test pins it: changing a declared column on rows with $A \ne a$ leaves arm $a$ unchanged.
- **Validation.** The container's checks apply; a key that is not a grid time is refused
  (`invalid_declaration`).
- **Scope.** Every hazard fit reads it; part B refuses declared mechanisms, and part C's
  `known_censoring` rule covers the replay.

## 7. Status, record and docs

**Status.** `influence_curve` (Eric, option A), plus the shared `constant_node_plugin` and cluster
statuses through the existing precedence. No new status record.

**Record.** `LongitudinalResult.drift: dict[tuple[str, int], DriftRecord] | None` (keyword-only,
precedent part B's `selection`), keyed by (arm, horizon). `DriftRecord` (frozen): `guard`,
`n_iter`, `converged`, `threshold`, the $\varepsilon$ path, the four score means at the stop,
`bandwidths` and `degenerate` per reduction, `n_folds`; `to_frame()`, `summary()`, serialized.

**Docs.**

- `docs/technical-reference/dr-tmle/theorem.md` gains a section "Time-to-event outcomes": the
  estimand and data (section 3's map), the eight regressions (4.2), the algorithm table (paper step,
  invariant, test), the corrected curve, and the audit's case table (`X91-F-audit.md` 3.3, rows 1 to
  12 with the verdicts updated by the paper check: row 12, the at-risk tilt, is resolved as absorbed
  exactly, 6a.1 item 4 note (d)). The release claim mirrors the point one: valid when both nuisance
  sets are consistent at the product rates, valid for declared known $g_A$ and $G$, valid where H1
  or level-set-preserving estimates hold at every node, which no fit can check.
- **Source defect.** `docs/references.md` records the Theorem 1 proof step (6a.1 item 5: the dropped
  sum is asserted zero by iterated expectation while the regression is on the estimated index),
  beside the Benkeser et al. (2017) and Díaz and van der Laan (2017) records.
- **Added value, stated correctly.** Hazard `LTMLE` is already doubly robust consistent; the drift
  correction adds √n-normality in the H1 and level-set rows and removes the part of the first-order
  bias that is a function of the estimated index (audit 4.1).
- Also: `longitudinal-tmle.md` (pointer), new `method-evidence/survival-dr-tmle.md`, `evidence.md`,
  `validation-grid.md`, `index.md`, `scope-and-refusals.md`, `methods-learners.md` (one sentence),
  the `TimeToEvent` docstring; roadmap X91 (f) shipped, F5 narrowed to panels, X62 new rows.

## 8. Module layout and part B

**New module `cleverly/longitudinal/drift.py`**: `SurvivalDRTMLE`, `DriftRecord`, `_paper_view`,
`fit_reductions`, `clever_covariates` (eq. (9)), `fluctuate_once`, `target_drift`,
`corrected_curve`. **New module `cleverly/longitudinal/_kernel.py`**: the smoother of section 5
and its bandwidth search (no other caller yet; kept apart so the point engine can adopt it later).
PR-F adds no function to `hazard.py` and carries its own two-parameter Newton.

| shared file | part B edits | part F edits |
| --- | --- | --- |
| `longitudinal/estimator.py` | adds `LTMLE._hazard_block`; `LongitudinalResult.selection` | overrides the hook in `drift.py` (no edit); adds `LongitudinalResult.drift` next to `selection`; `rmst()`, `truncation_curve()`, `retarget` refusals read a class attribute, not a type check |
| `longitudinal/hazard.py` | `walk_loss(last_node=)` | none |
| `methods.py` | `CollaborativeTMLEMethod.estimator_kwargs(longitudinal=True)` | `DRTMLEMethod.estimator_kwargs(longitudinal=True)` (a different method) |
| `study.py` | `_estimate_longitudinal`, `available_methods`, `_variant_roadmap` | the same three functions, one branch each; `TimeToEvent.censoring_probabilities` |
| `longitudinal/data.py` | none | `from_time_to_event(censoring_probabilities=)` |
| `_support.py`, `support_cases.py` | `_support_engine` attribute | reads the same attribute; new rows |
| `estimators/serialize.py`, `_summary/vocabulary.py`, `tests/prose-report.md` | record and terms | record and terms |

**Order.** PR-F starts after PR-B merges. If it must go first, it adds `_hazard_block` with part
B's signature and the A/B replay check (`compare --rtol 0`), and part B rebases onto it.

## 9. Checks

All in `tests/unit/test_survival_drtmle.py` and `tests/unit/test_kernel_smoother.py`, on
`tests/discrete_law_point_survival.py`-style laws.

1. **Reduction.** `guard=()` fixes $\varepsilon_A = \varepsilon_R = \varepsilon_{L,1} = 0$; the
   estimate and curve equal `per_horizon` hazard `LTMLE` with one regimen per arm to `rtol=1e-8`
   (two solvers converge to one fixed point; not `rtol=0`).
2. **Order map.** One law encoded through `TimeToEvent` and through a wide panel with each censoring
   moved to node $m + 1$ gives the same estimates; `_paper_view` returns $G(t) = G_t$, the $J_m$ rows
   and $R_m$ as section 3 states. **Mutation:** $G(t) \to G_{t-1}$ fails $P_0 D(P_0) = 0$ by more than
   $10^{-3}$ on an exact law with $W$-dependent censoring at nodes 2 and 3.
3. **Exact law.** All three nuisances at the truth on a finite law, with population reductions:
   every $e$ is zero, every $H$ is zero, the first iteration's $\varepsilon$ are zero, and the
   estimate equals the plug-in of the truth. Exact-law blind by construction; checks 4 and 5 carry
   the content.
4. **Vanishing pattern (Theorem 2 (i), (ii), and the section 4.3 pairing).** On a finite law with
   population reductions computed by enumeration (no smoother): exact $g$ and a wrong $h$ table give
   the scores that eq. (9) says vanish identically zero and the others nonzero at some node; exact
   $h$ and a wrong $g$ (constant censoring hazard) give the mirror. **Nonzero witnesses:** each live
   block has $|P_0 D_\cdot| > 10^{-3}$. **Mutation:** swapping $H_A$ and $H_L$'s reduction inputs
   fails it.
5. **Drift identity (Theorem 1) and the linear term (the audit's witness).** A declared law with
   $W$ on 200 support points and two coordinates. At $\hat\eta_\delta = \eta_1 + \delta\Delta$,
   $\delta \in \{0.1, 0.05, 0.025\}$, compute $r(\delta) = \beta(\hat\eta_\delta) - P_0\{D_A + D_R +
   D_L\}(\hat\eta_\delta)$ exactly, with the reductions fitted on the **estimated** index by
   enumeration.
   - (a) $\Delta$ preserves the level sets of the true index ($\hat C_g = \varphi(C_g)$): the ratio
     $r(\delta)/r(\delta/2)$ is within $[3.5, 4.5]$ (second order).
   - (b) $\Delta$ breaks them (an error along $W_2$ at fixed $C_g$), with $h$ wrong: the ratio is
     within $[1.7, 2.3]$ (first order) and $|r(0.1)|$ exceeds a declared floor. **This is the nonzero
     drift witness under a misspecified index on a declared law**; it pins the defect at 6a.1 item 5.
   - The same pair in the $h$ branch ($\hat C_h$ preserved versus broken, $g$ wrong).
   - **Mutation:** an $H$ built with $C_h(k-1)$ in place of $C_h(k)$, or $u$ in place of $v$, turns
     (a) first order.
6. **Independent reference.** A test-local implementation of Steps 1 to 5 written from section 4
   (plain loops over $t$ and $k$, its own Newton, the smoother of section 5 imported) equals the
   engine's estimate and curve to `1e-10` on one sample with live drift in every block. **Mutation:**
   a sign flip in $\hat{\mathcal D}$'s $D_R$ term fails it.
7. **Scores and stopping.** At the stop each $|P_n \hat D_\cdot| < \hat\sigma/(10\sqrt n)$, and the
   stop is the first iteration with $\max|\varepsilon| < 10^{-4}n^{-3/5}$. **Mutation:** refitting
   the reductions inside the loop changes the estimate (the record counts one reduction fit).
8. **Curve.** `influence(...)` of the EIF part equals the Gateaux derivative (shipped check
   extended to the arm states); the reported curve equals $D - D_L - D_R - D_A$ rowwise; the risk
   difference curve is the arm difference.
9. **Known mechanism.** `TimeToEvent(censoring_probabilities=...)` builds a container with every
   node in `known_censoring_nodes`; with `treatment_probabilities` too, the record shows $\tilde g$
   fluctuated from the declared values; the observed-arm test of section 6.
10. **Smoother.** Constant in, constant out; row permutation invariant (`rtol=0`); binned LOO equals
    brute force on 60 rows to `1e-6`; probabilities in $[0, 1]$; degenerate branch below 20 rows;
    $L_2$ error on a smooth target falls by a factor 1.5 per quadrupling of $m$ from 500.
11. **Refusals and records.** One parametrized test over section 1's table, including the on-call
    rows; the F5 text for a panel through the study layer; `DriftRecord` round-trip; determinism
    under a fixed seed.

## 10. Registered study `survival-dr-tmle`

Python gate; no comparator (Díaz released no code that the 6a read found **[confirm]**).

**Law P (the paper's Sec 6, 6a.1 item 9).** $d = 10$, $W$ multivariate normal truncated to
$(-1.5, 1.5)$ per margin, Toeplitz $\Sigma$ with first row $(10, \ldots, 1)/10$; scores $U_1$,
$U_2$ as recorded; $g_{A,0}(u) = \operatorname{expit}(-2u)$, $g_{R,0}(t, a, u) =
\operatorname{expit}\{-4 + a + a\cos t - a u t^{1/2}\}$, $h_0(t, a, u) = \operatorname{expit}\{-3 + a
- 2u\log t + 0.5au - 0.6(a + 1)u \sin t\}$. Which of $U_1$, $U_2$ enters which nuisance, and $K$
and $\tau$, are not in the text **[confirm]**; the design uses $U_1$ for $g_A$ and $g_R$, $U_2$ for
$h$, $K = 10$ and $\tau \in \{5, 10\}$, and says so. Truth by Monte Carlo over $W$ with $10^7$
draws on a fixed seed.

**Law L-S (the audit's witness law).** $W_1, W_2 \sim N(0, 1)$, $K = 5$, $\tau = 5$, event hazard
$\operatorname{expit}(-2 + 0.5A - W_1 + 2W_2 + 0.1t)$, censoring hazard $\operatorname{expit}(-2.5 +
0.4W_1 + 0.6W_2)$, $A \sim \operatorname{Bern}(0.5)$ declared or $\operatorname{Bern}(\operatorname{expit}(0.6W_1 + 0.3W_2))$.
Non-H1 in both branches at every node, pinned by a unit test as `test_drtmle_h1_symmetry.py`
does. Truth by quadrature.

**Learners.** Consistent: $\ell_1$ logistic on the paper's dictionary (square roots, cosines, two-way
interactions; time categorical crossed with $A$ for $g_R$, $h$), penalty by inner CV. Inconsistent:
main-terms logistic. Slow: correct GLM plus logit offset $2 n^{-1/3} W_2$ (RM40). Plain hazard
`LTMLE` runs on the same draws in every cell.

| cell | law | $h$ | $g_A$ | censoring | audit row | policy |
| --- | --- | --- | --- | --- | --- | --- |
| P-a all consistent | P | $\ell_1$ | $\ell_1$ | $\ell_1$ | 1 | **gate** |
| P-b only $h$ consistent | P | $\ell_1$ | main terms | main terms | 9 or 10 | reported |
| P-c only $g$ consistent | P | main terms | $\ell_1$ | $\ell_1$ | 5 or 6 | reported |
| L-both | L-S | correct GLM | correct GLM | correct GLM | 1 | **gate** |
| L-known | L-S | GLM on $(A, W_1)$ | declared | declared | 2 | **gate** |
| L-trial-slow | L-S | GLM on $(A, W_1)$ | declared | GLM + offset | 3 | reported, predicted to fail |
| L-param | L-S | GLM on $(A, W_1)$ | correct GLM | correct GLM | 4 | reported, predicted conservative |
| L-hslow | L-S | correct + offset | GLM on $W_1$ | constant | 9 | reported, predicted to fail |
| L-insample | L-S | GLM on $(A, W_1)$ | gradient boosting, `n_folds=1` | gradient boosting | 7 | reported |

- **Sizes.** P cells at $n = 1{,}000$, $2{,}500$, $4{,}900$ (the paper's range from 1,000); L cells at
  $n = 1{,}000$, $4{,}000$, $16{,}000$. Cross-fitted (`n_folds=10`) except L-insample.
- **Gate.** In the three gated cells, for each arm risk and the risk difference at each $\tau$:
  bias within a declared margin at the binding confidence bound, SE ratio in $[0.8, 1.2]$, coverage
  floor 0.90; fit-failure share under `failure_bound`.
- **Reported.** Bias/SD with MC SE, SE ratio, coverage, the predicted term/SD computed before the run
  (a `_predict.py` module, as `_lra_mar_predict.py`), and the paired difference to plain `LTMLE`.
  The arm risks are the witnesses (contrasts can cancel, RM40 law M). Verdicts under the `reporting`
  policy fill the docs' case table; L-trial-slow and L-hslow must show bias growing with $n$, or the
  study page says the term was not detected.
- **Seeds.** A new `SEED` and `RESAMPLING_SEED` named `survival-dr-tmle`, used by no other study;
  `replicate_seed(STUDY, cell, r)`; implementation `cleverly-survival-dr-tmle`. Replicates from a
  pilot (smallest multiple of 400 reaching the pass share), declared after the Opus design review.
  Sonnet runner, registration, grid and support rows (`G51.cross_fitted` gated, in-sample reported).

## 11. Open questions for Eric and review

1. **Eq. (9) first.** Implementation waits on the verbatim transcription (section 12 item 1). If
   eq. (9) contradicts the pairing of 4.3, the check 4 pattern follows eq. (9) and the docs record
   the Theorem 2 (i), (ii) wording as the source's.
2. **Partial guards.** Refused in PR-F. Allowing `("Q",)` or `("g",)` would fix one block's
   $\varepsilon$ at zero, a natural extension with no measurement. Recommended: keep refused.
3. **Smoother.** The fixed kernel of section 5 (recommended) or user learners as in point `DRTMLE`.
   A `reduced_learner=` keyword can follow if a study compares them.
4. **`censoring_probabilities=` on `TimeToEvent` in PR-F or its own small PR.** Recommended: in
   PR-F, since the gated L-known cell needs it.
5. **Horizon default.** Grid times where both arms have events (recommended) or the last grid
   time only, to bound the $\tau^2$ cost.
6. **Arm-0 `g_A` fluctuation.** Separate per arm (recommended); a shared one is not in the source.

## 12. [confirm] items for the local paper thread

1. **Eq. (9) verbatim**: $H_A$, $H_R(k)$, $H_L(t)$, the ranges of $(k, t)$ for $d$, $b$, $u$, $v$,
   and which reductions enter which covariate (section 4.3's pairing against Theorem 2 (i), (ii)).
2. Whether the $g_R$ submodel (15) and the $h$ submodel (16) each use one $\varepsilon$ pooled over
   time (the 6a.1 item 7 text suggests yes).
3. The simulation's $K$, $\tau$, and which of $U_1$, $U_2$ enters each nuisance; any truncation of
   $g$.
4. Whether the paper or its supplement links code.
