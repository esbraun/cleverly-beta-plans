# X91 part F: the drift-corrected survival TMLE of Díaz (2019) (design)

Rev 2.1, 2026-11-09. Cloud thread 9h4v0k. Code read at cleverly-tmle `57024984` (main after #586;
read through `git show HEAD:`, since part B is being implemented in that checkout).

- Rev 2.1 answers the review's "Rev 2 re-check" (ready after fixes): $D_R$ over estimated nodes
  only, check 4, 5 and 9 witnesses, product floors, the must-fail tolerance (section 13, second
  table).
- Rev 2 answers `X91-F-design-review.md` (Opus: "ready after fixes", 1 HIGH, 5 MEDIUM, 7 LOW;
  section 13 maps each) and folds in eq. (9) (`X91-sources.md` 6a.2, plans #513) and the product
  functions $U$, $V$, $B$, $D$ (6a.3, plans #514). The eq. (9) blocker of rev 1 is lifted. Main
  changes: declared factors are held fixed and the curve drops their scores (4.5a); the eq. (9)
  covariates and node ranges are written out (4.3); denominators are bounded (4.4); `guard=()`
  calls the shipped solver (check 1); the smoother is repaired (5); only the L-S cells gate (10).
- Plan: `X91-plan.md` section 8; audit `X91-F-audit.md` (3, 4, the paper check in 8, Eric's
  option A in 9).
- Source: Díaz (2019), arXiv:1709.00401v3, as read in `X91-sources.md` 6a, 6a.1, 6a.2, 6a.3
  (`origin/main`). Equation and condition numbers are the PDF's.

Markers. **[derivation]** marks this note's reasoning. **Departure** marks a stated choice that
differs from the source or from point `DRTMLE`, with its reason. **[confirm]** marks what the reads
do not record (section 12).

Notation (arm 1; arm 0 swaps $A$ for $1 - A$ and $g_A$ for $1 - g_A$). $S(t, w) = \prod_{m \le t}
\{1 - h(m, w)\}$, $G(t, w) = \prod_{m=0}^{t-1}\{1 - g_R(m, w)\}$, $G_g(t, w) = g_A(w) G(t, w)$,
$C_g(t) = G_g(t)$, $C_h(k, w) = S(\tau, w)/S(k, w)$, $M(w) = \sum_{t \le \tau} S(t, w)$. $I_t$ is
the paper's at-risk indicator for the event at $t$, $J_t$ for censoring at $t$ (6a.1 item 1).
The score $D_\cdot$ and the product $D_k(t)$ share a letter in the source; this note writes the
product $D_k(t)$ always with its subscript and argument.

## 1. What ships and what is refused

**Ships.** `method="drtmle"` on a `TimeToEvent` design with one binary baseline treatment, one
event type and right censoring. For each requested horizon $\tau$ and each arm $a$ it runs the
Section 5 algorithm of Díaz (2019) and reports $F_a(\tau) = 1 - \theta_a(\tau)$ under hazard
`LTMLE`'s names (`risk_regimen[...]`), the risk difference (`risk_difference[...]`), `ratio()`
and `curve()` over the requested horizons. The interval is the Wald interval from the corrected
curve of section 4.5 (Theorem 2, with the declared-factor rule of 4.5a), status `influence_curve`
(option A).

**Contrasts.** The paper targets one arm. In the rows of the audit's case table where the interval
holds, both arm estimators are asymptotically linear on the same rows, so the risk difference has
curve $D_{F_1} - D_{F_0}$ and `ratio()` applies the delta method: the stacking argument of point
`DRTMLE` (`theorem.md` "steps" rows), a natural extension. Outside those rows neither the arms nor
the contrast carry an established interval, as for point `DRTMLE`.

**`curve()`.** Runs over the requested horizons only; it says "each horizon is targeted
separately; the curve is not projected to be monotone".

**Refused, each with a test.** All pre-fit except the rows marked "on call".

| request | code | roadmap | reason in the message |
| --- | --- | --- | --- |
| a `LongitudinalTreatment` or long panel: covariates after baseline or a treatment at several nodes | `implementation_gap` | F5 | the source has baseline covariates and one decision; its Discussion names time-dependent confounding of censoring as future work |
| two or more causes; `competing_learner=` | `implementation_gap` | X62 (new part) | the source has one event type; no drift terms for cause-specific hazards are derived |
| more than two treatment levels, a continuous treatment; `density_bins=`, `ratio=` | `implementation_gap`; `invalid_declaration` for the two settings | X62 | the source defines $g_A$ for a binary $A$; the settings belong to continuous nodes |
| a rule, a known stochastic policy, a modified treatment policy | `implementation_gap` | F5 | static arms only; each changes the clever covariates |
| `eliminate=` | `implementation_gap` | X62 | an eliminated cause adds a coarsening factor the drift terms do not include |
| a `Separable` regimen | `implementation_gap` | X62 | part D's factor-wise engine; no source gives its drift terms |
| `targeting="one_step"` | `implementation_gap` | X62 | Díaz gives a per-horizon iteration of three logistic submodels, no universal submodel |
| `survival_model="iterated_mean"`; `pseudo_learner=` | `api_redirection` | none | the source is hazard based; names `survival_model="hazard"` |
| `q_bounds=` | `invalid_declaration` | none | the outcome is an event indicator; hazards are bounded by `alpha` |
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
`LTMLE`), `g_bounds` (default `DEFAULT_LTMLE_G_BOUNDS` = (0.01, 1.0), `utils/bounds.py:38`),
`hazard_pooling` (the shared censoring and hazard pooling), `outcome_learner`,
`treatment_learner`, `censoring_learner`, `id=` (clusters: the rowwise curve is summed by cluster
as for every longitudinal fit, with the few-cluster status), `guard=()` (hazard `LTMLE`, check 1),
`treatment_probabilities=` and the new `censoring_probabilities=` (section 6).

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
  g_bounds=DEFAULT_LTMLE_G_BOUNDS, guard=("Q", "g"), max_iter=200, hazard_pooling="node",
  random_state=None)`, with `survival_model="hazard"`, `targeting="iterative"` (the public value;
  per horizon, `estimator.py:1457`) and `simultaneous=False` fixed. Class attributes
  `_estimator = "tmle"` and `_support_engine = ("drtmle", "univariate")` (part B's L1 device).
- **Hook.** Part B adds `LTMLE._hazard_block(prepared, plans, levels, folds, learners, bounds,
  targeting) -> (mechanism, fits, initial, replay_recipe)`, spanning `_fit_mechanism`
  (`estimator.py:5378`) through `_run_hazard` (`:5481`). `SurvivalDRTMLE` overrides it: it calls
  the inherited `_fit_mechanism` and `fit_hazards` unchanged (the initial $\hat g_A$, $\hat g_R$,
  $\hat h$ are the out-of-fold fits every hazard fit uses), then `target_drift` (section 8) in place
  of `_run_hazard`. It returns the `RegimenFit`s keyed by `_fit_key` with the corrected curve in
  `influence_curve_scaled`, and the inherited `replay_recipe` unchanged (every replay consumer is
  refused on call, so the recipe is carried, never read). Everything after the hook is shared.
- **`RegimenFit.cumulative` and `cumulative_unbounded`** hold the **initial** $\hat g_A \hat G$
  (bounded and raw), so the positivity rows and `result.mechanism` describe one fitted mechanism.
  The targeted $\tilde g_A$, $\tilde g_R$ go only in the record (section 7).
- **Method layer.** `DRTMLEMethod.estimator_kwargs(longitudinal=True)` returns `guard` and the
  shared translation, refusing point-only settings; the F5 raise moves into `SurvivalDRTMLE`'s
  pre-fit refusals, so a panel still gets the F5 text.
- **Study layer.** `_estimate_longitudinal` (`study.py:5731`) picks `SurvivalDRTMLE` for a
  `DRTMLEMethod`. `available_methods()` reports `drtmle` available on a held survival design with
  one cause, two static arms, no `eliminate=` and no `Separable`; `_variant_roadmap`
  (`study.py:3685`) returns F5 or X62 for the rest, by section 1. These are one branch each in
  functions part B also edits; nothing else is shared with part B's branches.

## 3. The order within a time step

**Source (6a.1 item 1).** $R_t = 1$ means censored at $t$. The order is $R_0, L_1, R_1, L_2,
\ldots$: the event at $t$ precedes censoring at $t$. $G(t) = \prod_{m=0}^{t-1}\{1 - g_R(m)\}$,
$I_t = 1\{\bar R_{t-1} = 0, \bar L_{t-1} = 0\}$, $J_t = 1\{\bar R_{t-1} = 0, \bar L_t = 0\}$.

**Container.** At node $k$ the order is $C_k$ (retention $c_k$), then the event
(`event_indicators`, `hazard.py:725-750`); $G_k = \prod_{s \le k} c_s$; `at_risk[:, k-1]` is
uncensored through $k$ and event-free before $k$.

**The map [derivation; the review verified it against `from_time_to_event`].** Censoring after the
event check at $t$ is censoring before the event check at node $t + 1$, and the source's $R_0$ is
the container's $C_1$.

| source | container |
| --- | --- |
| $1 - g_R(m, w)$, $m = 0, \ldots, K - 1$ | $c_{m+1}(a, w)$ |
| $G(t, w)$ | $G_t(a, w)$ (same product, no shift) |
| $I_t = 1$ | `at_risk[:, t-1]` |
| $J_m = 1$ (at risk of censoring at $m$) | eligible for $C_{m+1}$: uncensored through $m$, event-free through $m$ |
| $R_m$ | $1 - C_{m+1}$ on those rows |
| $L_t$ | the event at node $t$ on `at_risk[:, t-1]` |

On `TimeToEvent` times are positive, so $C_1 \equiv 1$ (node 1 in `Mechanism.no_censoring_nodes`)
and $g_R(0) \equiv 0$ is a held factor (4.5a). $\tau \le K$. One function `_paper_view(data,
mechanism, level)` relabels once; every later formula uses the source's indexing (check 2).

## 4. The algorithm (Sec 5, Steps 1 to 5)

### 4.1 Step 1: initial nuisances and indices

$\hat g_A$, $\hat g_R(m, \cdot)$ and $\hat h(t, \cdot)$ are the inherited out-of-fold fits at level
$a$ (`Mechanism.treatment[0][label]`, `censoring[m][label]`, `InitialHazards.hazards`). The
cumulative $\hat G_g(t)$ is bounded by `g_bounds` (product first, as
`Mechanism.cumulative_with_unbounded`). The indices, per row: $\hat C_g(t)$ for $t = 1, \ldots,
\tau + 1$; $\hat C_h(k) = \hat S(\tau)/\hat S(k)$ for $k = 0, \ldots, \tau$; $\hat M$; $\hat S(\tau)$.
$\hat C_h(0) = \hat S(\tau)$, the index of $q$, and $\hat C_h(\tau) \equiv 1$ (6a.3). They are
computed once from the initial fits and **held fixed** through the loop (6a.1 item 7).

### 4.2 The auxiliary regressions (eqs. (7), (8); 6a.1 item 4 and 6a.3)

| name | outcome | index | rows | fitted for |
| --- | --- | --- | --- | --- |
| $e_R(k)$ | $\{R_k - \hat g_R(k, W)\}/\hat G_g(k+1, W)$ | $\hat C_h(k)$ | $J_k = 1$, $A = 1$ | $k = 0, \ldots, \tau - 1$ |
| $e_L(t)$ | $\hat C_h(t)\{L_t - \hat h(t, W)\}$ | $\hat C_g(t)$ | $I_t = 1$, $A = 1$ | $t = 1, \ldots, \tau$ |
| $e_A$ | $\{A - \hat g_A(W)\}/\hat g_A(W)$ | $\hat M$ | all rows | once |
| $u_t(m)$ | $R_m$ | $\hat C_g(t)$ | $J_m = 1$, $A = 1$ | $t = 1, \ldots, \tau$; $m = 0, \ldots, t - 1$ |
| $v_t(m)$ | $L_m$ | $\hat C_g(t)$ | $I_m = 1$, $A = 1$ | $t = 1, \ldots, \tau$; $m = 1, \ldots, t - 1$ |
| $b_k(m)$ | $L_m$ | $\hat C_h(k)$ | $I_m = 1$, $A = 1$ | $k = 0, \ldots, \tau$; $m$ in $\{k+1, \ldots, \tau - 1\}$ (first sum) and $\{1, \ldots, k - 1\}$ (second term, $k = t$) |
| $d_k(m)$ | $R_m$ | $\hat C_h(k)$ | $J_m = 1$, $A = 1$ | $k = 0, \ldots, \tau$; $m$ in $\{k, \ldots, \tau - 1\}$ (first sum) and $\{0, \ldots, k - 1\}$ (second term) |
| $q$ | $A$ | $\hat S(\tau)$ | all rows | once |

The first subscript of $u$, $v$, $b$, $d$ fixes the index; the argument is the event or censoring
time (6a.3). The ranges are those eq. (9) reads, including $b_t(m)$ and $d_t(m)$ for $m < t$ in
$H_L$'s second term. Each regression is univariate, fitted separately per index
and per $m$, unweighted, never pooled (6a.1 note (a); 6a.3). A cache keyed by (family, index, $m$)
fits each once. Count per arm and horizon: at most $3\tau^2 + 3\tau + 2$. At $k = \tau$ the index
is constant, so $b_\tau$, $d_\tau$ are the subpopulation means (the degenerate branch of section
5, by design). With cross-fitting, indices and outcomes read the out-of-fold values and each
regression is fitted once on all rows (Step 1; Sec 5.1 cross-fits only $\hat\eta$).

The product functions (6a.3, verbatim):

```text
D_k(t) = prod_{m=0}^{t-1} {1 - d_k(m)}      B_k(t) = prod_{m=1}^{t} {1 - b_k(m)}
U_k(t) = prod_{m=0}^{t-1} {1 - u_k(m)}      V_k(t) = prod_{m=1}^{t} {1 - v_k(m)}
```

Empty products are 1 (for example $B_0(0)$, $V_t(0)$).

### 4.3 Step 2: the clever covariates (eq. (9), 6a.2 (a))

With $\tilde g_A$, $\tilde G$, $\tilde S$ the current state in place of the paper's $g_{A,0}$, $G_0$,
$S_0$, and the Step 1 reductions:

```text
H_A(w)    = sum_{t=1}^{tau} U_t(t) V_t(t-1) e_L(t) / { G(t) g_A }

H_R(k, w) = 1/{ g_A G(k+1) } * sum_{t=k+1}^{tau} [V_t(t-1)/V_t(k)] [U_t(t)/U_t(k)] [G(k)/G(t)] e_L(t)

H_L(t, w) = S(tau)/S(t) * { sum_{k=0}^{t-1} [S(t-1)/S(k)] [B_k(k)/B_k(t-1)] [D_k(k)/D_k(t)] e_R(k)
                            + e_A S(t-1) / { q D_t(t) B_t(t-1) } }

Z(t, w)   = S(tau) / { g_A S(t) G(t) }
```

with scores $D_A = -H_A\{A - \tilde g_A\}$, $D_R = -\sum_{k=0}^{\tau-1} A J_k H_R(k)\{R_k - \tilde
g_R(k)\}$, $D_L = -\sum_{t=1}^{\tau} A I_t H_L(t)\{L_t - \tilde h(t)\}$. Every denominator above is
bounded (4.4).

**The pairing and a second source defect.** $H_A$ and $H_R$ are proportional to $e_L$, which is
zero when $h_1 = h_0$; $H_L$ is built from $e_R$ and $e_A$, which are zero when $(g_{A,1},
g_{R,1}) = (g_{A,0}, g_{R,0})$. So $D_A = D_R = 0$ when $h$ is consistent and $D_L = 0$ when $g$ is
consistent. The paper's Theorem 2 prints the pair swapped ("(i) if $(g_{A,1}, g_{R,1}) = (g_{A,0},
g_{R,0})$ then $D_{R,g_1} = D_{A,g_1} = 0$"); its own Lemma A and the Theorem 1 proof agree with
the corrected statement (6a.2 (b)). The influence function and the efficiency remark are
unaffected. `docs/references.md` records it as a second defect beside the Theorem 1 proof step
(section 7); check 4 pins the corrected statement.

### 4.4 Steps 3 and 4: the submodels and the loop

Each iteration recomputes $H$ and $Z$ from the current state, with the Step 1 reductions held
fixed (6a.1 item 7). A held factor (4.5a) has no submodel.

| submodel | rows | outcome | offset | covariates |
| --- | --- | --- | --- | --- |
| (14) $g_A$ | all $n$ (short form) | $A$ | $\operatorname{logit} \tilde g_A$ | $\varepsilon_A H_A$ |
| (15) $g_R$ | long form, $J_m = 1$, $A = 1$, $m = 0, \ldots, \tau - 1$, estimated nodes only | $R_m$ | $\operatorname{logit} \tilde g_R(m)$ | $\varepsilon_R H_R(m)$, one $\varepsilon_R$ over $m$ |
| (16) $h$ | long form, $I_t = 1$, $A = 1$, $t = 1, \ldots, \tau$ | $L_t$ | $\operatorname{logit} \tilde h(t)$ | $\varepsilon_{L,1} H_L(t) + \varepsilon_{L,2} Z(t)$ |

Each is an unpenalized logistic maximum-likelihood fit of its $\varepsilon$ (Newton on one or two
parameters), all three from the same current state, then applied. Cells held at zero or one by
`HazardInputs.empty` and `full` leave (16) and keep their values. After each update the hazard
logits are clipped by `alpha` as in `hazard.py`, and $\tilde G_g$ is re-bounded by `g_bounds`. A
covariate identically zero (for example $H_L$ when every $g$ factor is held) drops its
$\varepsilon$ from the fit.

**Bounded denominators (Departure).** The source states none. Two floors, applied before division:

- the cumulative $g_A G$ in eq. (9) and $Z$, and $q$, at $\delta =$ `g_bounds[0]` (0.01 by default),
  $q$ also capped at $1 - \delta$: these are positivity quantities, bounded as every hazard fit
  bounds $g G$;
- the products $D_k(t)$, $B_k(t)$, $U_k(t)$, $V_k(t)$ at $10^{-8}$, for underflow only. They are
  survival and retention products that legitimately fall below 0.01 at long horizons (Law P at
  $\tau = 10$), so a 0.01 floor would bind on correct values.

Reason: a Gaussian kernel fit at a small bandwidth can underflow to zero in a sparse index region,
making $H_L$ infinite and Newton fail. `DriftRecord.denominator_hits` counts the floored values per
function and node. The docs say a binding floor makes the drift covariate an approximation.

**Stopping.** Stop when $\max |\hat\varepsilon| < 10^{-4} n^{-3/5}$ over the fitted
$\varepsilon$'s (the source's rule, with both $h$ coefficients), $n$ the number of rows.
**Departure:** the source states no iteration cap; `max_iter=200`, and a fit that hits it warns
(`ConvergenceWarning`), keeps its last iterate and records `converged=False`, as hazard `LTMLE`
does. The record reports the score means $P_n D$, $P_n D_A$, $P_n D_R$, $P_n D_L$ at the stop.

**Step 5.** $\tilde\theta = n^{-1}\sum_i \prod_{m \le \tau}\{1 - \tilde h(m, W_i)\}$; the reported
risk is $1 - \tilde\theta$, with the negative of the survival curve.

### 4.5 The influence curve (Theorem 2)

With every factor estimated, $\hat{\mathcal D} = D_{\tilde\eta, \tilde\theta} - D_{L,\tilde h} -
D_{R,\tilde g} - D_{A,\tilde g}$, rowwise, with $D$ the EIF (5) at the targeted state and the three
scores at the targeted state with the Step 1 reductions. $\hat\sigma^2$ is its empirical variance
(cluster sums under `id=`); the interval is Wald. The arm-0 curve uses $1 - A$ and $1 - \tilde
g_A$; the risk difference is the rowwise difference of the arm curves.

### 4.5a Declared factors are held fixed (Departure; review H1)

The source never treats a known $g_A$ or $g_R$ (6a.1 item 10). Point `DRTMLE` fluctuates a declared
mechanism, which is harmless there because equation (9) moves $g$ along $Q_r/g_0$, a function of
$g_0$ (`theorem.md`, case table). Here $\varepsilon_R H_R(m)$ mixes nodes and is not a function of
$C_g(t)$, so a fluctuated declared factor leaves the truth by $O_P(n^{-1/2})$ and the term dropped
in 6a.1 item 5 becomes $O_P(n^{-1/2})$ and missing from the curve. So:

- a declared factor (`known_treatment_nodes`, `known_censoring_nodes`, and the held
  `no_censoring_nodes`) is **never fluctuated**: no submodel, no $\varepsilon$, rows left out of (15);
- its residual regressions on the $h$ side are **set to their population value, zero**:
  $e_A \equiv 0$ when $g_A$ is declared, $e_R(k) \equiv 0$ at each declared node $k$. This is exact,
  because the outcome $(A - g_{A,0})/g_{A,0}$ or $R_k - g_{R,0}(k)$ has conditional mean zero given
  $W$, hence given any index of $W$;
- its score is **not subtracted** from the curve: it is not solved, and the factor has no
  estimation error to linearize. For censoring this holds node by node: $D_R$ in the curve is
  $-\sum_{k \in \mathcal E} A J_k H_R(k)\{R_k - \tilde g_R(k)\}$ over the set $\mathcal E$ of
  **estimated** nodes only. At a declared or held node the term $A J_k H_R(k)\{R_k - g_{R,0}(k)\}$
  has mean zero but is not zero, and (15) leaves it unsolved, so keeping it would inflate
  $\hat\sigma$. $H_R(k)$ itself is still evaluated with the declared $G$ in its products.

**Which terms remain [derivation].** The exact remainder is $R(\tilde\eta) = \sum_{t \le \tau}
P_0[(\tilde\pi_t - \pi_{0,t})/\tilde\pi_t \cdot S_0(t-1) \tilde S(\tau)/\tilde S(t) \cdot (h_0 -
\tilde h)(t)]$ with $\pi_t = g_A G(t)$ (audit section 2; 6a.1 item 3). A held factor contributes no
error to $\tilde\pi_t - \pi_{0,t}$.

| $g_A$ | censoring at nodes $0, \ldots, \tau - 1$ | fluctuated | set to zero | reported curve | remainder with $h$ wrong | audit row |
| --- | --- | --- | --- | --- | --- | --- |
| declared | all declared or held | $h$ ($\varepsilon_{L,2}$ only, since $H_L \equiv 0$) | $e_A$, every $e_R$ | $D$ (the $D_L$ block is kept and is identically zero) | **exactly zero** | 2 |
| declared | estimated (some or all nodes) | $g_R$ at estimated nodes, $h$ | $e_A$; $e_R$ at held nodes | $D - D_L - D_R$, $D_R$ over estimated nodes | linear in $\tilde G - G_0$ through the estimated nodes | 3 |
| estimated | all declared or held | $g_A$, $h$ | every $e_R$ | $D - D_L - D_A$ | linear in $\tilde g_A - g_{A,0}$, index $g_A G_0$ | 6 or 5 |
| estimated | estimated (some or all nodes) | $g_A$, $g_R$ at estimated nodes, $h$ | $e_R$ at held nodes | $D - D_L - D_R - D_A$, $D_R$ over estimated nodes | the full case table | 1, 4 to 10 |

**Row 2 is exact [derivation].** With $\tilde\pi = \pi_0$ at every iteration, $R(\tilde\eta) = 0$
for any $\tilde h$, so $\tilde\theta - \theta_0 = -P_0 D(\tilde\eta) = (P_n - P_0) D(\tilde\eta)$ once
$P_n D(\tilde\eta) = 0$, which (16) solves through $Z$. With cross-fitting (or C2) and $\tilde h \to
h_1$ in $L_2$, the curve is $D(\eta_1)$, valid with $h_1 \ne h_0$. Exactness needs the `g_bounds`
floor not to bind on the declared $\pi$; the record counts floor hits, and the docs say a binding
floor breaks row 2. With $g_A$ declared and censoring held (no censoring before $\tau$), row 2
applies without a `censoring_probabilities=` declaration.

### 4.6 Cross-fitting (Theorem 3, Sec 5.1)

With `n_folds >= 2` the first iteration's $\hat\eta$ are `LTMLE`'s out-of-fold fits; indices and
reductions read them, and later iterations fit full-sample $\varepsilon$ on those offsets: the
source's construction (C3 and C4, no C2). `n_folds=1` is Theorem 2 and needs C2, which no fit can
check; the default stays cross-fitted, since in-sample is the worst measured DR-TMLE case
(`theorem.md`, "A data-adaptive mechanism").

### 4.7 Arms and horizons

Each (arm, horizon) is one run of Steps 1 to 5 with its own reductions ($C_h$, $M$, $S(\tau)$
depend on $\tau$) and targeted state; arms share no $\varepsilon$. `horizons=None` means grid
times where both arms have events; the docs advise few horizons (cost grows as $\tau^2$). An arm
with no event before a horizon takes `constant_node_plugin`.

## 5. The smoother

The source's example (10) is a kernel regression on the index among the subpopulation rows,
unweighted. The reads record that example only, not a kernel or a bandwidth rule; the choices below
are this design's. PR-F fixes one deterministic univariate smoother for every family:

- **Estimator.** Nadaraya-Watson with a Gaussian kernel (local constant), on the index values of
  the subpopulation rows, evaluated at every row's index.
- **Binning.** Linear binning onto $B = 401$ equally spaced points spanning the subpopulation's
  index range, kernel sums by direct convolution on the grid, linear interpolation back to rows.
  Rows are ordered by `np.lexsort((y, x))` before bin weights are accumulated, so tied indices sum
  in a value order and the result is invariant to row order at `rtol=0`.
- **Bandwidth.** Leave-one-out cross-validated squared error over the fixed grid $h_j = c_j h_0$,
  $c_j = 2^{(j-10)/5}$, $j = 0, \ldots, 20$, with $h_0 = 0.9\, s\, m^{-1/5}$ on the $m$ subpopulation
  rows, $s = \min(\mathrm{sd}, \mathrm{IQR}/1.34)$ when the IQR is positive and $s = \mathrm{sd}$
  otherwise (mass points), and every $h_j$ floored at the bin width $\Delta$. The LOO fit removes
  each row's own binned weight; ties go to the larger bandwidth.
- **Degenerate cases.** Fewer than 20 subpopulation rows, a constant outcome, or an index with zero
  spread ($\hat C_h(\tau) \equiv 1$ always): the regression is the subpopulation mean, and the
  record counts it.

| property | reason |
| --- | --- |
| a kernel smoother on the scalar index | the kind of estimator the source's example (10) uses |
| outputs stay in range | local constant is a convex combination, so $d$, $b$, $u$, $v$, $q$ lie in $[0, 1]$; a local-linear or spline fit can leave $[0, 1]$ inside a denominator |
| rate for C4 | for a twice-differentiable target the interior $L_2$ error is $O_P(n^{-2/5})$ at $h \asymp n^{-1/5}$ and the boundary layer contributes $O(h^{3/2})$; both are $o_P(n^{-1/4})$ **[derivation; standard kernel theory, no source read here]** |
| deterministic and cheap | no random split, no learner seed; $O(m + B^2)$ per regression |
| not the point engine's learners | `DRTMLE`'s reduced regressions use learners (`reduced.py:442`); with hundreds of reductions per fit, their folds and seeds would dominate cost and reproducibility |

C4 is a condition against the estimated-index target. It does not touch the audit's linear term,
which is about the estimated versus the true index.

## 6. `censoring_probabilities=` on `TimeToEvent`

Row 2 with real censoring is unreachable today: `TimeToEvent` accepts `treatment_probabilities=`
only, while `LongitudinalData` and `LTMLE.fit` take both (`data.py:542-543`,
`sequential.py:1497-1502`).

- **API.** `TimeToEvent(..., censoring_probabilities: Mapping[float, str] | None = None)`: grid time
  $g_j$ ($0 < g_j < g_K$) to the column of $P(\text{still observed after } g_j \mid A, W,
  \text{event-free and observed through } g_j)$, the unit's own retention at its received arm.
  `from_time_to_event` maps $g_j$ to container node $j + 1$ (section 3) and passes the columns as
  the container's `censoring_probabilities`; node 1 stays the no-censoring node. Grid times left out
  are estimated (the second row of the 4.5a table).
- **Read at the observed arm only [derivation].** `fit_mechanism` hands one declared retention array
  to every plan (`sequential.py:1497-1499`). Every term that divides by $G$ here carries $1\{A = a\}$
  (the EIF, $e_R$, $d$, $u$, (15)), so a retention at the received arm is all the arm-$a$ estimate
  reads. A test pins it.
- **Validation.** The container's checks apply; a key that is not a grid time is refused
  (`invalid_declaration`).
- **Scope.** Every hazard fit reads it; part B refuses declared mechanisms, and part C's
  `known_censoring` rule covers the replay.

## 7. Status, record and docs

**Status.** `influence_curve` (Eric, option A), plus the shared `constant_node_plugin` and cluster
statuses through the existing precedence. No new status record.

**Record.** `LongitudinalResult.drift: dict[tuple[str, int], DriftRecord] | None` (keyword-only,
precedent part B's `selection`), keyed by (arm, horizon). `DriftRecord` (frozen): `guard`,
`held_factors`, `curve_terms` (which of $D_L$, $D_R$, $D_A$ the curve subtracts, and for $D_R$ the
tuple of estimated nodes it sums over), `n_iter`,
`converged`, `threshold`, the $\varepsilon$ path, the score means at the stop, `bandwidths` and
`degenerate` per reduction, `denominator_hits`, `g_floor_hits`, `n_folds`; `to_frame()`,
`summary()`, serialized.

**Docs.**

- `docs/technical-reference/dr-tmle/theorem.md` gains "Time-to-event outcomes": section 3's map,
  the regressions and products (4.2), eq. (9), the algorithm table (paper step, invariant, test),
  the declared-factor table of 4.5a, and the audit's case table (`X91-F-audit.md` 3.3) with the
  paper-check updates. Row 12 (the at-risk tilt) reads "absorbed exactly: the regression is used
  only inside $E_0[A I_t \cdot]$ (6a.1 note (d)) **[derivation]**". The release claim mirrors the
  point one: valid when both nuisance sets are consistent at the product rates, valid when $g_A$ and
  every censoring node are declared or held (4.5a row 2), valid where H1 or level-set-preserving
  estimates hold at every node, which no fit can check.
- **Source defects.** `docs/references.md` records two: the Theorem 1 proof step (6a.1 item 5, the
  dropped sum asserted zero by iterated expectation while the regression is on the estimated
  index), and the swapped Theorem 2 items (i), (ii) (6a.2 (b)), beside the Benkeser et al. (2017)
  and Díaz and van der Laan (2017) records.
- **Added value, stated correctly.** Hazard `LTMLE` is already doubly robust consistent; the drift
  correction adds √n-normality in the H1 and level-set rows and removes the part of the first-order
  bias that is a function of the estimated index (audit 4.1).
- Also: `longitudinal-tmle.md` (pointer), new `method-evidence/survival-dr-tmle.md`, `evidence.md`,
  `validation-grid.md`, `index.md`, `scope-and-refusals.md`, `methods-learners.md` (one sentence),
  the `TimeToEvent` docstring; roadmap X91 (f) shipped, F5 narrowed to panels, X62 new rows.

## 8. Module layout and part B

**New module `cleverly/longitudinal/drift.py`**: `SurvivalDRTMLE`, `DriftRecord`, `_paper_view`,
`fit_reductions`, `clever_covariates` (eq. (9)), `fluctuate_once`, `target_drift`,
`corrected_curve`. **New module `cleverly/longitudinal/_kernel.py`**: the smoother of section 5.
PR-F adds no function to `hazard.py` and carries its own two-parameter Newton.

| shared file | part B edits | part F edits |
| --- | --- | --- |
| `longitudinal/estimator.py` | adds `LTMLE._hazard_block`; `LongitudinalResult.selection` | overrides the hook in `drift.py` (no edit); adds `LongitudinalResult.drift` next to `selection`; the on-call refusals read a class attribute, not a type check |
| `longitudinal/hazard.py` | `walk_loss(last_node=)` | none |
| `methods.py` | `CollaborativeTMLEMethod.estimator_kwargs(longitudinal=True)` | `DRTMLEMethod.estimator_kwargs(longitudinal=True)` |
| `study.py` | `_estimate_longitudinal`, `available_methods`, `_variant_roadmap` | one branch in each; `TimeToEvent.censoring_probabilities` |
| `longitudinal/data.py` | none | `from_time_to_event(censoring_probabilities=)` |
| `_support.py`, `support_cases.py` | `_support_engine` attribute | reads the same attribute; new rows |
| `estimators/serialize.py`, `_summary/vocabulary.py`, `tests/prose-report.md` | record and terms | record and terms |

**Order.** PR-F starts after PR-B merges. If it must go first, it adds `_hazard_block` with part
B's signature and the A/B replay check (`compare --rtol 0`), and part B rebases onto it.

## 9. Checks

All in `tests/unit/test_survival_drtmle.py` and `tests/unit/test_kernel_smoother.py`, on
`tests/discrete_law_point_survival.py`-style laws.

1. **Reduction.** Under `guard=()` `target_drift` calls `solve_per_horizon` with one regimen per arm
   (no drift loop), so the estimate and curve equal hazard `LTMLE` per arm at `rtol=0`. A separate
   test runs the drift loop with $H_A, H_R, H_L$ forced to zero and checks it agrees with that fit to
   the $O(1/n)$ root difference (`atol=` $10/n$), so the loop's $Z$ update is exercised.
2. **Order map.** One law encoded through `TimeToEvent` and through a wide panel with each censoring
   moved to node $m + 1$ gives the same estimates; `_paper_view` returns $G(t) = G_t$, the $J_m$ rows
   and $R_m$ as section 3 states. **Mutation:** $G(t) \to G_{t-1}$ fails $P_0 D(P_0) = 0$ by more than
   $10^{-3}$ on an exact law with $W$-dependent censoring at nodes 2 and 3.
3. **Exact law.** All nuisances at the truth on a finite law, with population reductions: every
   $e$ and $H$ is zero, the first iteration's $\varepsilon$ are zero, and the estimate equals the
   plug-in of the truth. Exact-law blind; checks 4, 5 and 9 carry the content.
4. **Vanishing pattern (corrected Theorem 2).** Population reductions by enumeration (no smoother):
   exact $g$ and a wrong $h$ table give $H_L \equiv 0$ and $H_A$, $H_R$ nonzero at some node; exact
   $h$ and a wrong $g$ (constant censoring hazard) give $H_A \equiv H_R \equiv 0$ and $H_L$ nonzero.
   **Nonzero witnesses:** each live covariate has $\lVert H_\cdot \rVert_{L_2(P_0)} > 10^{-2}$, and
   $|P_0 D_\cdot| > 10^{-3}$ at a perturbed nuisance (the exact $g$ or $h$ moved by a declared
   logit shift), since at the exact nuisance $P_0 D_\cdot = 0$ by construction. **Mutations:** the printed
   Theorem 2 assignment (zeroing $D_A$, $D_R$ under exact $g$) fails; reading $B_k$, $D_k$ on
   $\hat C_h(t)$ in place of $\hat C_h(k)$ in $H_L$'s first sum fails; $U_k(t)$ with $m$ from 1 fails.
5. **Drift identity (Theorem 1) and the linear term (the audit's witness).** Law W5: $W = (W_1,
   W_2)$ on a grid with **ties**: 20 levels of $s(W) = W_1 + 0.5 W_2$, each holding 10 points with
   distinct $W_2 - W_1$ (200 points). $g_A$ and $g_R$ depend on $W$ only through $s$, so $C_g(t)$ is a
   function of $s$ at every $t$ and a level-set-preserving $\Delta = \delta\,\phi(s)$ exists at every
   node; $h$ depends on $W_2 - W_1$, so $e_L$ varies inside each level set and the estimated-index
   regressions do not saturate. For the mirror pair the grid is built the same way around the
   level sets of $C_h(k)$ (ties in the $h$ index, distinct values of the $g$ input inside each). At $\hat\eta_\delta = \eta_1 + \delta\Delta$,
   $\delta \in \{0.1, 0.05, 0.025\}$, compute $r(\delta) = \beta(\hat\eta_\delta) - P_0\{D_A + D_R +
   D_L\}(\hat\eta_\delta)$ exactly, with reductions fitted on the **estimated** index by enumeration.
   - (a) $\Delta = \delta\phi(s)$, $h$ wrong: $r(\delta)/r(\delta/2) \in [3.5, 4.5]$ (second order).
   - (b) $\Delta$ along $W_2 - 2W_1$ at fixed $s$, $h$ wrong: the ratio is in $[1.7, 2.3]$ (first
     order) and $|r(0.1)|$ exceeds a declared floor. **This is the nonzero drift witness under a
     misspecified index on a declared law**; it pins the defect at 6a.1 item 5.
   - The mirror pair in the $h$ branch ($\hat C_h$ preserved versus broken, $g$ wrong).
   - **Mutation:** $C_h(k-1)$ in place of $C_h(k)$ in $H_L$, or $u$ in place of $v$ in $H_A$, turns
     (a) first order.
6. **Independent reference.** A test-local implementation of Steps 1 to 5 written from section 4
   (plain loops, its own Newton, the section 5 smoother imported) equals the engine's estimate and
   curve to `1e-10` on one sample with live drift in every block. **Mutation:** a sign flip in the
   curve's $D_R$ term fails it.
7. **Scores and stopping.** At the stop each $|P_n D_\cdot| < \hat\sigma/(10\sqrt n)$, and the stop
   is the first iteration with $\max|\varepsilon| < 10^{-4}n^{-3/5}$. **Mutation:** refitting the
   reductions inside the loop changes the estimate (the record counts one reduction fit).
8. **Curve.** The EIF part equals the Gateaux derivative (shipped check extended to the arm
   states); the curve equals the 4.5a row's formula rowwise; the risk difference is the arm
   difference.
9. **Declared factors (4.5a).** For each of the four rows on a finite law with $h$ wrong: the held
   factor equals its declared values after the loop at `rtol=0`; the zeroed $e$'s are exactly zero;
   `curve_terms` is the row's; in row 2, $P_0 D(\tilde\eta)$ plus the estimation error is zero to
   `1e-12` with population reductions, and $H_L \equiv 0$. **Partial censoring declaration:** with
   nodes 1 and 2 declared and node 3 estimated, `curve_terms` lists node 3 only and the curve's
   $D_R$ equals the hand sum over node 3; **mutation:** summing over every node changes
   $\hat\sigma$ by more than $10^{-6}$ relative. **Fluctuation mutation:** on a finite sample of
   $n = 500$ from that law (the population $\varepsilon_R$ is zero at $g_{R,0}$, so a population
   check is vacuous), the test first asserts that the loop with the declared factor fluctuated
   fits $|\varepsilon_R| > 10^{-6}$, then that the declared values move and row 2's sample identity
   ($\tilde\theta - \theta_0 = (P_n - P_0) D(\tilde\eta)$ with exact $P_0$) fails by more than $10^{-6}$. Plus the observed-arm test
   of section 6 and the `TimeToEvent(censoring_probabilities=)` container test.
10. **Denominators.** A sample with one sparse index region drives a $u$ fit to underflow: $H_A$
    stays finite, `denominator_hits` is positive, Newton converges. **Mutation:** without the floor
    the fit raises or returns a non-finite estimate.
11. **Smoother.** Constant in, constant out; row permutation invariant at `rtol=0` with tied indices;
    the binned LOO equals an exact LOO computed on the same binned representation to `1e-12`;
    probabilities in $[0, 1]$; the IQR-zero fallback gives a positive bandwidth on a two-point index;
    the degenerate branch below 20 rows; $L_2$ error on a smooth target falls by a factor 1.5 per
    quadrupling of $m$ from 500.
12. **Refusals and records.** One parametrized test over section 1's table, including the on-call
    rows; the F5 text for a panel through the study layer; `DriftRecord` round-trip; determinism.

## 10. Registered study `survival-dr-tmle`

Python gate; no comparator (Díaz released no code that the reads found **[confirm]**).

**Law P (the paper's Sec 6, 6a.1 item 9; a reconstruction).** $d = 10$, $W$ multivariate normal
truncated to $(-1.5, 1.5)$ per margin, Toeplitz $\Sigma$ with first row $(10, \ldots, 1)/10$;
scores $U_1$, $U_2$ as recorded; $g_{A,0}(u) = \operatorname{expit}(-2u)$, $g_{R,0}(t, a, u) =
\operatorname{expit}\{-4 + a + a\cos t - a u t^{1/2}\}$, $h_0(t, a, u) = \operatorname{expit}\{-3 + a
- 2u\log t + 0.5au - 0.6(a + 1)u \sin t\}$. Which score enters which nuisance, $K$ and $\tau$ are
not in the text **[confirm]**; the design uses $U_1$ for $g_A$ and $g_R$, $U_2$ for $h$, $K = 10$,
$\tau \in \{5, 10\}$. Truth by Monte Carlo over $W$ with $10^7$ draws.

**Law L-S (the audit's witness law).** $W_1, W_2 \sim N(0, 1)$, $K = 5$, $\tau = 5$, event hazard
$\operatorname{expit}(-2 + 0.5A - W_1 + 2W_2 + 0.1t)$, censoring hazard $\operatorname{expit}(-2.5 +
0.4W_1 + 0.6W_2)$ from node 1 of the source's indexing, $A \sim \operatorname{Bern}(0.5)$ declared
or $\operatorname{Bern}(\operatorname{expit}(0.6W_1 + 0.3W_2))$. Non-H1 in both branches at every
node, pinned by a unit test as `test_drtmle_h1_symmetry.py` does. Truth by quadrature.

**Learners.** Consistent: $\ell_1$ logistic on the paper's dictionary (square roots, cosines, two-way
interactions; time categorical crossed with $A$ for $g_R$, $h$), penalty by inner CV. Inconsistent:
main-terms logistic. Slow: correct GLM plus logit offset $c\, n^{-1/3} W_2$ (RM40), with $c$ set
before the run so that the predicted term/SD is at least 2 at $n = 16{,}000$. Plain hazard `LTMLE`
runs on the same draws in every cell.

| cell | law | $h$ | $g_A$ | censoring | audit / 4.5a row | policy |
| --- | --- | --- | --- | --- | --- | --- |
| P-a all consistent | P | $\ell_1$ | $\ell_1$ | $\ell_1$ | 1 | reported |
| P-b only $h$ consistent | P | $\ell_1$ | main terms | main terms | 9 or 10 | reported |
| P-c only $g$ consistent | P | main terms | $\ell_1$ | $\ell_1$ | 5 or 6 | reported |
| L-both | L-S | correct GLM | correct GLM | correct GLM | 1 | **gate** |
| L-known | L-S | GLM on $(A, W_1)$ | declared | declared | 2 | **gate** |
| L-trial-slow | L-S | GLM on $(A, W_1)$ | declared | GLM + offset | 3 | reported, must fail |
| L-param | L-S | GLM on $(A, W_1)$ | correct GLM | correct GLM | 4 | reported, predicted conservative |
| L-hslow | L-S | correct + offset | GLM on $W_1$ | constant | 9 | reported, must fail |
| L-insample | L-S | GLM on $(A, W_1)$ | gradient boosting, `n_folds=1` | gradient boosting | 7 | reported |

- **Sizes.** P cells at $n = 1{,}000$, $2{,}500$, $4{,}900$; L cells at $n = 1{,}000$, $4{,}000$,
  $16{,}000$. Cross-fitted (`n_folds=10`) except L-insample.
- **Gate (L-both, L-known).** For each arm risk and the risk difference at $\tau = 5$: the 95%
  Monte Carlo upper bound of $|\text{bias}|/\text{SD}$ at most 0.2, SE ratio in $[0.8, 1.2]$,
  coverage floor 0.90; fit-failure share under `failure_bound`.
- **Reported.** Bias/SD with MC SE, SE ratio, coverage, the predicted term/SD computed before the run
  (a `_predict.py` module, as `_lra_mar_predict.py`), and the paired difference to plain `LTMLE`.
  The arm risks are the witnesses (contrasts can cancel, RM40 law M). L-trial-slow and L-hslow are
  must-fail controls: their verdict passes only if the arm-risk bias/SD grows from 1,000 to 16,000
  and its 16,000 value lies within the pilot-derived tolerance of the predicted term/SD: twice
  the Monte Carlo SE of bias/SD at the declared replicate count, computed from the pilot and
  declared with the replicate counts. No "not detected" outcome is
  allowed; a control that does not fail is a study failure to diagnose before registration.
- **Seeds.** `SEED = 2026911901`, `RESAMPLING_SEED = 2026911902` (unused in `tests/` at
  `57024984`; re-check at the PR), study name `survival-dr-tmle`; `replicate_seed(STUDY, cell, r)`;
  implementation `cleverly-survival-dr-tmle`. Replicates from a pilot (smallest multiple of 400
  reaching the pass share), declared after the Opus design review. Sonnet runner, registration,
  grid and support rows (`G51.cross_fitted` gated; the in-sample row reported).

## 11. Open questions for Eric and review

1. **Partial guards.** Refused in PR-F. Allowing `("Q",)` or `("g",)` would fix one block's
   $\varepsilon$ at zero, a natural extension with no measurement. Recommended: keep refused.
2. **Smoother.** The fixed kernel of section 5 (recommended) or user learners as in point `DRTMLE`.
3. **`censoring_probabilities=` on `TimeToEvent` in PR-F or its own small PR.** Recommended: in
   PR-F, since the gated L-known cell needs it.
4. **Horizon default.** Grid times where both arms have events (recommended) or the last grid
   time only, to bound the $\tau^2$ cost.
5. **Arm-0 `g_A` fluctuation.** Separate per arm (recommended); a shared one is not in the source.
6. **Point `DRTMLE` and held factors.** 4.5a holds declared factors fixed here while point `DRTMLE`
   fluctuates them. Recommended: leave the point engine as is (its fluctuation is along a function
   of $g_0$) and say so in `theorem.md`.

## 12. [confirm] items left

1. The simulation's $K$, $\tau$, which of $U_1$, $U_2$ enters each nuisance, and any truncation of
   $g$ (Law P is labelled a reconstruction until then).
2. Whether (15) and (16) each use one $\varepsilon$ pooled over time (6a.1 item 7 suggests yes).
3. Whether the paper or its supplement links code.

Eq. (9) (6a.2) and the products $U$, $V$, $B$, $D$ with their ranges (6a.3) are recorded; their
rev 1 marks are lifted.

## 13. Rev 1 review map

| finding | resolution |
| --- | --- |
| H1 declared mechanisms fluctuated, row 2 not exact | 4.5a: declared and held factors never fluctuated, their $h$-side residual regressions set to zero, their scores not subtracted; table of the curve per combination; row 2 shown exact; checks 9 and its mutation |
| M1 eq. (9) details, $d$, $b$ ranges, $U$, $V$, $B$, $D$, open question 11.1 | 4.2 writes the ranges per regression ($k \le t \le \tau$ in eq. (9)'s pairs) and the 6a.3 products; 4.3 writes eq. (9); 11.1 replaced: check 4 pins the corrected Theorem 2 and `references.md` records the swap as a second defect (4.3, 7) |
| M2 unbounded denominators | 4.4: floor at `g_bounds[0]`, $q$ capped, `denominator_hits` recorded (Departure); check 10 |
| M3 check 1 fails at `rtol=1e-8` | check 1: `guard=()` calls `solve_per_horizon`, asserted at `rtol=0`; the loop with zero $H$ checked to $O(1/n)$ separately |
| M4 smoother defects | 5: sd fallback and bin-width floor; `lexsort((y, x))`; check 11 compares against exact binned LOO; "it is the source's" replaced by "the kind the source's example uses" |
| M5 P-a gate | 10: P cells reported (Law P labelled a reconstruction); L-both and L-known gate with a numeric bias margin (0.2 SD at the 95% MC bound) |
| L1 `targeting` value, default bounds | 2: `targeting="iterative"`, `DEFAULT_LTMLE_G_BOUNDS` |
| L2 refusals omit `curve()` and settings | 1: `curve()` runs over requested horizons with its note; `q_bounds`, `density_bins`, `ratio`, `pseudo_learner`, `competing_learner` refused |
| L3 contrasts claim | 1: asymptotic linearity stated for the holding rows only |
| L4 row 12 | 7: marked as 6a.1 note (d) [derivation] |
| L5 check 5a law | check 5: law W5 with $g_A$, $g_R$ through one scalar $s(W)$ |
| L6 seeds; must-fail escape | 10: integer seeds 2026911901 and 2026911902; offset constant set so the predicted term/SD is at least 2 at 16,000; the "not detected" outcome removed |
| L7 `cumulative`, `replay_recipe`, part B branches | 2: `cumulative` holds the initial $\hat g$; the hook returns the inherited `replay_recipe`; the part B overlap is one branch per shared function (8) |

**Rev 2 re-check (rev 2.1).**

| finding | resolution |
| --- | --- |
| row 3: $D_R$ over estimated nodes only | 4.5a states it node by node with the reason ($\hat\sigma$ inflation); the table's estimated-censoring rows say so; `curve_terms` lists the summed nodes (7); check 9 tests a partial declaration with a mutation |
| check 4 witnesses vacuous | check 4: $\lVert H_\cdot \rVert_{L_2}$ witness, and $P_0 D_\cdot$ at a perturbed nuisance |
| check 9 mutation vacuous at the population | check 9: finite sample of 500, asserts $\lvert\varepsilon_R\rvert > 10^{-6}$ before the mutation's assertion |
| check 5 needs ties in $s(W)$ | check 5: 20 tied $s$ levels with 10 distinct $W_2 - W_1$ each; the mirror pair tied in $C_h(k)$ |
| 0.01 floor binds on products | 4.4: $B$, $D$, $U$, $V$ floored at $10^{-8}$ for underflow only; 0.01 kept for $g_A G$ and $q$ |
| must-fail tolerance | 10: twice the pilot's MC SE of bias/SD at the declared replicate count |
| drop "the review's M1 range" | 4.2: the ranges are stated as those eq. (9) reads |
