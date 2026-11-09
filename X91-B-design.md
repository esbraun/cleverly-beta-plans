# X91 part B: collaborative TMLE for a time-to-event outcome (design, rev 2)

Rev 2.1, 2026-11-09 (re-check N1, N2 fixed; N3 settled in the PR). Cloud thread 9h4v0k. Code read at cleverly-tmle `57024984` (current main,
after PR-A and PR-D). Plan: `X91-plan.md` section 5 (scope) and 9 (PR-B waits on PR-A, merged).
Source: Stitelman and van der Laan (2010), `X91-sources.md` sections 1 and 1.1 (the second read,
plans #512); equation numbers are the paper's as recorded there. **[derivation]** marks this
note's reasoning. **Departure** marks a stated choice that differs from the source or from point
`CTMLE`, with its reason. **[confirm]** marks what neither read records (section 11).

Rev 2 answers `X91-B-design-review.md` ("ready after fixes": H1, H2, M1 to M7, L1 to L3; section
12 maps each) and folds in the second read. The main changes: one selection per arm (the source's
only described case), the printed penalty (24) as shipped, $\hat Q_2$ fitted once on the full data
and not refit per fold, the strict-increase greedy rule, the hook spanning the mechanism fit, a
per-level hand-built `Mechanism` for the full-set check, and a rewritten refusal table and study.

Notation. The source targets survival, $\psi_a(t_k) = P(T_a > t_k) = E_W S_0(t_k \mid a, W)$ (4),
with event hazard $Q_2$, treatment mechanism $g_1$ and censoring hazard $g_2$. The hazard engine
reports risk $F = 1 - S$, so its influence curve is the negative of (10). With one cause the
engine's clever covariate $h(k) = q(a)/(g G_k)\, S(t)/S(k)$ (`hazard.py` docstring) is (11) up to
that sign and the censoring product of section 4.

## 1. What ships and what is refused

**Ships.** A new estimator `SurvivalCTMLE` (section 2) on a survival panel with one binary baseline
treatment held over every node, baseline covariates only, one event type and right censoring. For
each horizon $t$ and each static arm $a$ it runs one selection (section 5) and reports $F_a(t) =
1 - \psi_a(t)$ from that arm's selected targeted hazards, under hazard `LTMLE`'s names.

**Contrasts from the per-arm selections.** The source describes selection for one arm only ((24)
fixes $a$; the simulation targets $\psi_1(2)$), so a contrast combines the two arm selections by the
delta method, each arm's curve taken at its own selected state. The ICs are derived from (5) to
(7), not taken from the printed (22) and (23), which the second read found wrong:

- RD: $D_{F_1} - D_{F_0}$, the shipped `ate_regimen[...]` contrast.
- RR (6) is the **survival** ratio $\psi_1/\psi_0$, IC $D_1/\psi_0 - \psi_1 D_0/\psi_0^2$; it is
  `result.ratio(..., view="survival")`. The default `view="risk"` is the risk ratio $F_1/F_0$,
  a different contrast; the docs say which is the source's.
- RH (7), $\log\{\log\psi_1/\log\psi_0\}$ with IC $D_1/(\psi_1\log\psi_1) - D_0/(\psi_0\log\psi_0)$:
  not shipped. No longitudinal fit reports it; it would be a new contrast for every hazard fit, so
  PR-B adds no keyword and needs no refusal (section 10).

The existing `ratio()` applies the delta method to the two level curves itself, so no printed IC
is reused anywhere. A test pins RR (6) against the hand formula above.

**`curve()` and `rmst()`.** Both run. Each (arm, horizon) has its own selection, so the curve need
not be monotone; `curve()` and `summary()` say "each arm and horizon is selected separately; the
curve is not projected to be monotone". `rmst()` sums the reported risks and inherits the plug-in
status.

**Refused, each with a test.** All pre-fit except the two accessors in the last row.

| request | code | roadmap | reason in the message |
| --- | --- | --- | --- |
| two or more causes | `implementation_gap` | X62 (new part) | the source has one event type; a cause-specific penalty is not stated |
| `eliminate=` | `implementation_gap` | X62 | an eliminated cause adds a third mechanism the source's moves do not cover |
| a `Separable` regimen | `implementation_gap` | X62 | part D's factor-wise engine; no source selects its mechanism |
| a rule, a known stochastic policy, or more than two treatment levels | `implementation_gap` | X62 | the source defines static arms of a binary $A$ |
| a modified treatment policy or a tilt | `implementation_gap` | F5 | each candidate $g$ would define a different parameter |
| a treatment at several nodes, or covariates after baseline | `implementation_gap` | F5 | a sequential collaborative score; no read source derives one |
| declared `treatment_probabilities` or `censoring_probabilities` | `api_redirection` | none | nothing to select; mirrors `KNOWN_CTMLE_REFUSAL`, names hazard `LTMLE` |
| `survival_model` other than `"hazard"`, `targeting="one_step"` | `api_redirection`, `implementation_gap` (X62) | | the source's TMLE is the per-horizon fluctuation (16); a walk would make selection joint across horizons |
| `strategy` other than `"greedy"` | `implementation_gap` | X62 | `ordered`, `discrete`, `lasso`, `learners`, `derivative`, `oat` have no survival source |
| `patience`, `candidates`, `ordering`, `preorder`, `lambdas`, `treatment_candidates`, `oat_design` | `invalid_declaration` | none | settings of the refused strategies |
| `selection_inner_folds` other than 2; `selection_estimand` other than its default | `invalid_declaration` | none | no inner split (section 5); selection is per arm and contrasts combine arms |
| `loss="squared"` (`"auto"` and `"loglik"` both mean the hazard log-likelihood) | `invalid_declaration` | none | (24) penalizes the log-likelihood; the source reports MSE did worse |
| `id=` / clusters | `implementation_gap` | X51 | as point `CTMLE` (`ctmle.py:3722`): no clustered result |
| `simultaneous=True` (the subclass default is `False`), non-default `n_multiplier`, `multiplier_kind` | `inference_gap` | F18 | a band is a joint confidence statement, which no result supports |
| `repeats > 1`, `n_bootstrap > 0`, non-default `bootstrap_resampling`, `bootstrap_interval` | `inference_gap` | F18 | no interval claim; the source offers a bootstrap but no evidence |
| `stopping`, `step_bound`, `iterate` other than default | `implementation_gap` | X62 | the selection's targeting solves are measured at the defaults only |
| `q_bounds=` | `invalid_declaration` | none | the outcome is an event indicator |
| `msm=`, `node_bounds=`, `ratio_trim=`, `isotonic=True` | `implementation_gap` | X62 | not in the source; projecting separately selected points has no source |
| `treatment_learner=` or `censoring_learner=` | `api_redirection` | none | the candidates are the source's main-term logistic models; `outcome_learner=` fits $Q_2$ |
| a node at which every eligible row is censored, at or before the last horizon | `invalid_declaration` | none | later nodes hold no one at risk; set `horizons=` before it |
| `truncation_curve()` and `simulated_confounding` on a fitted result (refused when called) | `implementation_gap` | X62 | each replay would rerun the selection; neither is measured |

**Accepted.** `selection_folds` (default 5; the source does not state $V$), `selection_split`
(declared labels, as point `CTMLE`, for paired comparisons), `n_folds` (1, the source's setting,
or $\ge 2$, where $\hat Q_2$ and each full-path candidate are out of fold on the outer split, as
point `_fit_propensity_with`'s `train is None` branch), `g_bounds`, `hazard_pooling` (for
$\hat Q_2$ only), observation weights (experimental: no study cell).

## 2. Where it lives in the API

Point C-TMLE is `CTMLE(TMLE)`, overriding `_nuisances` and recording `CTMLESelection`; the method
layer is `CollaborativeTMLEMethod` (`name="collaborative_tmle"`), whose
`estimator_kwargs(longitudinal=True)` raises F5 today (`methods.py:1664`).

| option | for | against |
| --- | --- | --- |
| an `LTMLE` keyword | no new class | a selector's statuses, folds and record would branch through `LTMLE`'s whole fit; breaks the point pattern |
| a class `SurvivalCTMLE(LTMLE)` plus `method="collaborative_tmle"` on the study layer | mirrors `CTMLE(TMLE)` and `CollaborativeTMLEMethod`; refusals in one class; no new study name | one hook in `LTMLE.fit` |
| the study layer only | smallest surface | no engine-level home or test target |

**Recommendation: the second row.**

- `cleverly.longitudinal.SurvivalCTMLE(regimens, *, reference=None, horizons=None,
  outcome_learner=None, n_folds=10, g_bounds=..., selection_folds=5, selection_split=None,
  penalty=True, hazard_pooling="node", random_state=None, ...)`, with `survival_model="hazard"`,
  `targeting="iterative"` and `simultaneous=False` fixed.
- **Hook (H1).** The hook spans the whole nuisance-and-targeting block of `LTMLE.fit`, from the
  mechanism fit (`estimator.py:5378`) through `_run_hazard`:
  `self._hazard_block(prepared, plans, levels, folds, learners, bounds, targeting) ->
  (mechanism, fits, initial, replay_recipe)`. `LTMLE`'s body is the current code moved verbatim
  (`_fit_mechanism`, `_parametric`, the trims, `fit_hazards`, `_run_hazard`), and the A/B replay
  must stay bit for bit (`tests.canonical.replay_committed replay --all ... compare --rtol 0`).
  `SurvivalCTMLE` overrides it: no Super Learner mechanism is fitted, `_parametric` and
  `_trimmed_status` read nothing (no trim is accepted; the status is set in section 7).
- **`result.mechanism` (H1).** A `Mechanism` assembled from the selections at the
  **diagnostic horizon**, the last reported horizon: `treatment[0][label]` and
  `censoring[t][label]` of plan $a$ come from arm $a$'s selected candidate; the observed arrays
  (`treatment_observed`, `censoring_observed`) read, row by row, the selection of the arm the row
  received; `no_censoring_nodes`, `no_censoring_folds` and the diagnostics fields come from those
  fits (`GLM` diagnostics, or empty). So `validation/longitudinal.py`'s mechanism rows describe a
  $g$ an estimate used, and `summary()` names the diagnostic horizon. Each `RegimenFit` keeps its
  own selection's `cumulative` and `hazard_clever` for the per-horizon positivity rows.
- **Study layer.** `_estimate_longitudinal` (`study.py:5735`) picks `SurvivalCTMLE` for a
  `CollaborativeTMLEMethod`, whose `estimator_kwargs(longitudinal=True)` returns
  `selection_folds`, `selection_split`, `penalty` and the shared translation and refuses the rest
  by section 1. `available_methods()` reports `collaborative_tmle` available on a held survival
  design (chiefly `TimeToEvent`) with one cause, no `eliminate=`, no declared mechanism and static
  arms; otherwise it names the refusal (`_variant_roadmap` returns X62 or F5).

## 3. Candidates and the move

**Pool.** $p$ baseline covariates in data order. The $g_1$ pool is $\{W_j\}$; the $g_2$ pool is
$\{A\} \cup \{W_j\}$. A move adds one term to one mechanism and the term leaves that mechanism's
pool; $J = 2p + 1$ moves after $M_0$, the source's count.

**$g_1$.** Main-term logistic regression of $A$ on the selected $W$, by the package `GLM`
(binomial, IRLS, unpenalized, weighted). $M_0$ is intercept-only (source p 21), fitted by hand as
point `_intercept_propensity` does.

**$g_2$: pooled over nodes with node indicators.** One logistic regression over the stacked
person-node rows at risk of censoring (`fit_mechanism`'s rows: uncensored and event-free through
$k - 1$), an intercept plus one indicator per further node, plus the selected main terms from
$(A, W)$ with coefficients common to every node. $M_0$ is the intercept and time indicators only;
$A$ is a candidate move, not in $M_0$ (second read, pp 21-22, the printed $g_{2M_0}$). Why:

- **Source.** That is the printed $M_0$ and the "main term" moves.
- **Not `hazard_pooling="pooled"`.** Its time enters as one numeric column (`stacked_design`), a
  linear trend, so its $M_0$ would misspecify time. `hazard_pooling=` keeps its meaning for
  $\hat Q_2$ only.
- **Not per-node fits.** $T$ times the parameters, each from a node's few censored rows.

**Edge cases (L2).**
- A node with no censored eligible row (full data) is held at retention one and leaves the fit, as
  `Mechanism.no_censoring_nodes`. On a fold's training rows the same rule applies per fold, as
  `no_censoring_folds`, and the record lists those nodes.
- A node at which every eligible row is censored is refused pre-fit (section 1). On one fold's
  training rows it is held at retention $\epsilon = 10^{-12}$ (`_LOSS_EPS`) and recorded; the
  bounded cumulative then sits at the `g_bounds` floor.
- A term constant, or collinear with the terms already in that mechanism, on a branch's training
  rows (common with tertile-binarized columns) enters that fit with coefficient zero (a QR rank
  check drops it), so every branch keeps $J$ moves; the record counts such drops.
- A non-converged `GLM` warns once per fit with a count, and its bounded product is used.

**Cumulative mechanism for `hazard_inputs`.** For a candidate and each level $a$, every unit gets
$\hat g_1(a \mid W_i)$ and $\hat c_k(a, W_i) = 1 - \hat g_2(k \mid a, W_i)$, $g_2$ evaluated at
$A = a$ for every unit, not at the observed $A$ (H2). Then
$\texttt{cumulative}[a][:, k] = \operatorname{bound}(\hat g_1(a \mid W)\prod_{s \le k}\hat c_s(a, W),
g_\text{bounds})$, product first and the bound on each prefix (`Mechanism._cumulative_with_unbounded`),
handed to `hazard_inputs(data, plans, cumulative, alpha=...)`. Mechanism fits are cached by
`(branch, mechanism, terms)` and shared by every horizon and arm.

**Departure: `g_bounds`.** The source's reported C-TMLE uses no truncation of $g$ (second read).
The default cumulative bound (0.01, 1.0) stays, because every hazard fit applies it and the
full-set check compares to hazard `LTMLE`; the study reports one cell with the bound effectively
off (lower $10^{-8}$) for comparison with the source.

## 4. The within-node order

**Source.** Within interval $t$ the event comes first, then censoring (likelihood (1) has
$P(N_2(t) \mid N_1(t), \dots)$), and (11) and (24) divide by $g_1\prod_{i=1}^{t-1}(1 - g_2(i))$.
**Container.** At node $k$ the order is $A$, $C_k$, event (`event_indicators`: $R_k$ is uncensored
through $k$, event-free before $k$), and the engine divides by $g\,G_k$, $G_k = \prod_{s \le k} c_s$.

**The two agree under one relabelling [derivation; the review verified it].** Censoring after the
event check in interval $t$ is censoring before the event check at node $t + 1$. So container
$c_k$ is the source's $1 - g_2(k - 1)$ for $k \ge 2$, fitted on the same rows with the same
covariates, and $c_1$ is censoring before any event check, which the source does not have. Hence
$G_k = c_1 \prod_{i=1}^{k-1}(1 - g_2(i))$, the source's product when $c_1 \equiv 1$. The node
indicators shift by one node; selection, loss, penalty and targeting are the same procedure.

- **`TimeToEvent`.** Censoring at grid time $g_j$ sits at node $j + 1$, an event and a censoring at
  one grid time are ordered event first, off-grid censoring is refused, and censoring at $g_K$ is
  dropped (`data.py:1433-1449`). Times are positive, so $c_1 \equiv 1$: the source's order, and
  $G_k$ is the product in (11).
- **Wide and long panels.** $C_k = 0$ hides the event at $k$ (`panel.py:572`), so $c_k$ belongs in
  the product for the event at $k$. A user whose data follow the source's order writes the loss
  after interval $k$ as $C_{k+1} = 0$; the docs give a two-row example.

No order switch is added. **Plan substitution (L3).** The plan asked to test the selector "under
both orders". Because the two codings are one law under the relabelling, that test is check 7 of
section 8 (one law encoded both ways gives the same path and estimates) plus the order mutation.

## 5. The per-step TMLE, the loss, the penalty and the cross-validation

**Initial fit.** $\hat Q_2$ = `fit_hazards(prepared, levels, learner=outcome_learner, folds=...,
hazard_pooling=...)`, once on the full data, and held fixed for the whole selection, including
every fold's path (source: step 1, "Estimate Q20 on the full data"; Sec 10, "fit on all the data
and held fixed").

**Per-step TMLE (M3).** For arm $a$, a candidate and the current initial state $Q^{(s)}$ at $t$:
`solve_per_horizon(Q^{(s)}, inputs_a, t, targets=((a, None, t),), warn=False, ...)` with
`inputs_a = hazard_inputs(data, [plan_a], cumulative)`. Only arm $a$ is targeted, the source's
(16): a logistic fluctuation of the event hazard with the clever covariate rebuilt each iteration,
$g$ not updated. The reported $F_a(t)$ is the selected candidate's targeted state.
Non-convergence inside selection is recorded per candidate, not warned (L2); a non-converged
selected candidate warns once.

**Greedy path (source Sec 10).** From $M_0$ targeted from $\hat Q_2$, try every remaining
(mechanism, term) pair from the current initial state and take the best penalized
log-likelihood. **Strict increase:** a move is accepted only if it strictly lowers the risk below
the current candidate's (source p 22, "until none of the possible steps increase"). Otherwise the
current targeted state becomes the new initial state ("a new clever covariate is started") and
the search repeats from it; if that pass also yields no strict improvement, its best addition is
accepted. **Departure:** the source does not say what happens when the restarted search still finds
no improvement; the "retry once, then force the addition" rule is van der Laan and Gruber (2010),
as point `_forward_path` implements it, and it guarantees $J$ moves in every branch. Point uses
`best.risk > current.risk` as its retry trigger; here it is `>=` (the strict rule), so a tie
retries. Ties between pairs are broken by the fixed try order ($g_1$ terms in data order, then
$g_2$: $A$, then $W$), first wins; the source states no tie rule. `n_steps` counts restarts.

**Loss.** The negative weighted binomial log-likelihood of the targeted event hazard on the
at-risk person-nodes $k \le t$ of the scored rows: `walk_loss` on inputs whose weights are
$w_i 1\{i \in \text{rows}\}$, with a new `walk_loss(..., last_node=None)` mask (`None` keeps the
shipped value bit for bit). The fluctuation leaves nodes after $t$ unchanged, so the mask removes
a constant. Hazards are clipped into $[\epsilon, 1 - \epsilon]$, $\epsilon = 10^{-12}$, inside this
loss only (M1), as point `CTMLE.loss` clips with `_LOSS_EPS`, and the record counts clipped
person-nodes per candidate.

**Penalty: the printed (24)-(25), shipped.** With $G_k(a, W)$ the container product (equal to the
source's $\prod_{i<t}(1 - g_2)$ by section 4) and $\hat\lambda$, $\hat S$ the **initial** fit (the
second read: no star in (24); $\hat Q_2$ held fixed):

$$\text{pen}_a(V) = \frac{1}{|V|}\sum_{i \in V}\sum_{k \le t}\frac{1}{\pi_k(a, W_i)}\,
\frac{\hat S(t \mid a, W_i)}{\hat S(k \mid a, W_i)}\,\hat\lambda_k(a, W_i)\bigl(1 - \hat\lambda_k(a, W_i)\bigr),$$

over every row of $V$ (no at-risk or $A = a$ indicator, as printed), with $g_2$ and $\hat S$ read
at $A = a$ (the printed bare $A$ read as $a$, the paper's stated intent "first conditions on A").
Here $\pi_k(a, W) = \operatorname{bound}(\hat g_1(a \mid W) G_k(a, W))$ is the candidate's jointly bounded prefix, the one the TMLE divides by: the code reads `inputs.inverse[i, k, a]` and never multiplies a separate $\hat g_1$ in (re-check N1). Check 5 includes a case where `g_bounds` binds. The original
$\hat Q_2$ stays in the penalty after a restart (the notation fixes it). The penalty depends on the
candidate only through $g$, so it is cheap. `conditional_variance` is renamed `source_penalty`.

**Departure: printed form, not the IC variance.** The second read shows (24) is not the IC
variance: the conditional variance of the EIF's hazard term at $A = a$ has the survival ratio
squared and an at-risk factor $\hat S(k - 1)$ (rev 1's $\sigma^2_a$, which the review verified).
PR-B ships the printed form because the source's simulations, the only evidence for the method,
used it, and the study replicates them. The IC-variance form is rejected for now; section 10 puts
the choice to Eric. The plan's "among $A = a$ per fold" wording is replaced by the printed
average over all rows (L3).

**Departure: how the penalty enters.** The paper says only "the log-likelihood loss function
penalized by equation 24". The code uses point `CTMLE`'s convention (van der Laan and Gruber 2010):
risk = (loss summed over the scored rows) + $\text{pen}_a$ over the same rows, when
`penalty=True`. The record states it.

**Cross-validated number of moves (source Fig 7, steps 1-7).** One selection split per fit
(`make_folds(n, selection_folds, random_state=seed)`, or `selection_split`), shared by every arm and
horizon. For each fold $v$ the moves and the TMLE sequence are rebuilt on the training rows: every
candidate $g$ is fitted on the training rows (in-sample `GLM`, predicting every row), and each
per-step solve uses `replace(inputs, weights=w * train)`. `HazardInputs` is frozen, so `replace`
keeps the **full-data** held empty and full cells; no `hazard_inputs(weights=)` keyword is needed.
The fluctuation moves every row, so validation rows receive the trained $\epsilon$. Position $m$'s
CV risk is $\sum_v[\text{loss}_v(m) + \text{pen}_a(V_v)]$, each fold's penalized loss on its test
rows, summed (step 5). The move count minimizes it, first of ties (the source states none); the
full-data path is cut there (step 7).

**Departure from point `CTMLE`, faithful to the source.** Point `CTMLE` refits the outcome
regression in every selection fold with an inner split (`_nested_folds`). The source does not: its
training-fold sequences start from the full-data $\hat Q_2$, which has seen the test rows. PR-B
follows the source (no inner split, so `fit_hazards` gains no `fit_rows=` keyword and
`selection_inner_folds` is refused). Section 10 records the leakage this accepts.

**Determinism.** `GLM` fits are deterministic; the outer split, the selection split and the outcome
learner derive from `random_state`. No new seed stream. Equal seeds, and `n_jobs=1` against `2`,
give equal paths and estimates (a test).

**Cost.** Per arm and horizon: $(V + 1)$ paths of about $(2p + 1)(p + 1)$ single-arm solves; one
$\hat Q_2$ fit; cached `GLM` fits. The docs advise naming `horizons=`.

## 6. Module layout and reuse

**New module `cleverly/longitudinal/collaborative.py`**: `SurvivalCTMLE`, `SurvivalSelection`, the
candidate builder, `source_penalty` and `_HazardSelector`. Shared-file edits: `walk_loss(last_node=
None)`, the `LTMLE._hazard_block` hook, `methods.py`, `study.py`, `_support.py` (L1) and the
status text. Each keeps the shipped path bit for bit.

**No shared core is factored out of `ctmle._Selector` (recommended).** Its state is point-specific
(`CausalData`, `InitialFit`, `Submodel`, `solve_submodel`, the lasso and learners branches); the
reusable piece is the ~35-line rule of `_forward_path`, and rev 2's rule differs from it on ties
anyway. PR-B writes its own rule, citing `_forward_path`, with a rule test on a scripted risk table
(a tie, a restart, a forced addition) that pins both the shared behaviour and the tie difference.

## 7. Inference, status and the result record

**Status.** Every estimate takes `"working_mechanism_plugin"`: points, with `plugin_std_error` and
`plugin_interval` as diagnostics from the shipped hazard influence curve at each arm's selected
state, and `std_error`, `ci`, `pvalue` refused (F18). Reason: the source states no theorem, and its
simulations show Wald coverage 0.89 to 0.95, below 95% with $Q$ misspecified under strong positivity
violation (Table 7). The status text gains "and censoring". No band (section 1). `ratio()`,
contrasts and `rmst()` inherit the status; the E-value reports unavailable.

**Record.** `LongitudinalResult` gains a keyword-only `selection: dict[tuple[str, int],
SurvivalSelection] | None = None` (precedent: `simulation`), keyed by (arm label, horizon).
`SurvivalSelection` (frozen) holds per path position `moves`, `g1_terms`, `g2_terms`, `n_steps`,
`train_loss`, `train_penalty`, `train_risk`, `cv_risk`, `converged`, `clipped`, `dropped_terms`, and
once `selected`, `arm`, `horizon`, `penalized`, `penalty_form` (`"printed_24"`), `combination`
(`"sum_loss_plus_penalty"`), `folds` (the realized split with its origin), `fold_held_nodes`,
`covariates`, `diagnostic_horizon`; with `to_frame()`, `summary()` and `selected_terms`. It
round-trips through `estimators/serialize.py`.

## 8. Checks and the registered study

All in `tests/unit/test_survival_ctmle.py`, on `tests/discrete_law_point_survival.py`-style laws.

1. **Full-set path equals hazard `LTMLE` (H2).** A private `_path` override builds one candidate,
   $g_1$ on all $W$ and $g_2$ on node indicators, $A$ and all $W$, from $\hat Q_2$, for arm $a$. Its
   estimate equals, at `rtol=0`, `_run_hazard` with `regimens` = that arm alone and a hand-built
   per-level `Mechanism` whose `treatment[0][label]` and `censoring[t][label]` hold the candidate's
   predictions **at $A = a$**. Witness: censoring depends on $A$ with a nonzero coefficient, at nodes
   with events. **Mutation:** evaluating $g_2$ at the observed $A$ fails it.
2. **$g_1$ selection witness.** A law after the source's instrument scenario ($W_4$ moves $A$, not
   the event; confounders $W_1, W_2$; $\hat Q_2$ misspecified, $A$ only). On one fixed sample the
   selected $g_1$ excludes $W_4$ and includes a confounder; the selected position is not 0 and not
   the first pair in try order; the plug-in IC variance is below the full-set fit's.
3. **$g_2$ selection witness (M5).** A law with heavy, $W_3$-dependent censoring (about 25% per
   interval) and $\hat Q_2$ omitting $W_3$: the selected $g_2$ contains $W_3$. **Mutation:** dropping
   the selected $g_2$ term from the final candidate moves the estimate by more than a declared
   amount on that sample.
4. **Untargeted-loss and dropped-penalty mutations.** Scoring candidates by the loss of their initial
   state changes the selected terms on the check 2 sample; so does `penalty=False` (the instrument
   enters, as the point docs predict for the bare loss).
5. **Penalty pins.** `source_penalty` equals a hand loop of (24) on a three-row, three-node example
   with unequal $g_1$, $G_k$ and $\hat S$. **Mutations:** squaring the survival ratio, adding the
   at-risk factor, restricting to $A = a$ rows, or reading the targeted instead of the initial
   $\hat Q_2$ each fail it. A cell with no $A = 1$ row still contributes, and the penalty rises as
   its $\hat g_1(1 \mid W) \to 0$.
6. **Loss pins (M1, M5).** `walk_loss(last_node=t)` equals a hand sum over $k \le t$; an off-by-one
   mutation (`k < t` or `k <= t + 1`) fails it. Held cells come from the full data, so no validation
   event sits in one, and unheld logits are clipped by `alpha`; the clip is a backstop. Its test
   feeds the loss a state with one hazard set to zero at a validation event: the loss is finite, the
   clip is recorded, and a mutation without the clip makes every candidate's risk infinite.
7. **Both orders (L3).** One law encoded through `TimeToEvent` and through a wide panel with each
   censoring moved to node $k + 1$ gives the same path and estimates at `rtol=0`; the `TimeToEvent`
   container holds $c_1 \equiv 1$; the engine's $h$ equals (11) computed with the source's indexing.
   **Order mutation:** replacing $G_k$ by $G_{k-1}$ fails $P_0 D(P_0) = 0$ by more than $10^{-3}$ on a
   wide-path exact law with $W$-dependent censoring at nodes 2 and 3, and fails the (11) comparison.
8. **Fold solves (M5).** With $\hat Q_2$ and the held `empty`/`full` cells injected and held fixed,
   permuting only `events` on the validation rows leaves each fold's fitted $\epsilon$ unchanged at
   `rtol=0` (the weight mask works) and changes the fold's test loss (re-check N2: the full-data
   $\hat Q_2$ and held cells would otherwise move with the permutation). The CV `argmin`
   differs from the training-risk `argmin` on the check 2 sample; selecting on training risk fails.
9. **Contrast ICs.** RR (6) and RD curves equal the hand formulas of section 1 from the two arm curves.
10. **Influence curve, refusals, determinism.** The plugin curve equals `hazard.influence(...)` at the
    selected state (the shipped Gateaux check covers the curve); one parametrized test over
    section 1's table; the seed test; the rule test of section 6.

**Study `survival-ctmle` (Python gate; no comparator: none released, second read).**

- **Law (source Secs 12-14).** $W_1, \dots, W_5$ multivariate normal, mean 0, variance 1,
  covariance 0.2, each set to $\pm 2$ beyond $\pm 2$; $P(A = 1 \mid W) = \operatorname{expit}(0.4 +
  0.4W_1 + 0.4W_2 - 0.5W_3 + \log(\text{OR})W_4)$, OR $\in \{1, 10, 15\}$; event hazard
  $\operatorname{expit}(0.25 - 0.6(W_1 + W_2 + W_3) - A)$; censoring hazard
  $\operatorname{expit}(-3 - 0.1(W_1 + W_2 + W_3 + A))$, after the event; both constant in $t$.
  Follow-up ends at $t = 2$ (only $t = 1, 2$ enter the estimator), through `TimeToEvent` on the
  integer grid $\{1, 2\}$. Scenario 2 sets the $W_1$ odds ratio to 15 instead (source p 29).
- **Truth.** $\psi_1(2) = E_W(1 - \operatorname{expit}(-0.75 - 0.6\Sigma))^2$, $\Sigma = W_1 + W_2 +
  W_3$, by quadrature over the clipped law; the law module asserts it rounds to the source's 0.462
  (Table 1). Reported as $F_1(2)$.
- **Targets and selections (M7).** Arm 1's selection for $F_1(2)$ (the source's target); arm 0's for
  $F_0(2)$; the RD at 2 from both.
- **Arms.** `SurvivalCTMLE`; hazard `LTMLE` with main-term logistic $g$ on all $W$ (the source's
  "TMLE given the true $g$ model"); hazard `LTMLE` without $W_4$. $Q$ correct (`GLM` on $A$, $W$,
  `hazard_pooling="pooled"`) and misspecified ($A$ and $W_5$ only).
- **Cells.** Primary: three ORs by two $Q$ specifications, scenario 1, $n = 1{,}000$, in sample.
  Secondary: scenario 2 at OR 10 and 15; $n = 2{,}000$ at OR 15; one cross-fitted cell (`n_folds=2`)
  at OR 10 with $Q$ correct. Reported for the source comparison: $n = 500$ at each OR; OR 15 with
  tertile-binarized covariates passed as columns (the source's C-TMLE used them, with an FDR step
  this estimator does not build, section 10); OR 15 with `g_bounds` lower $10^{-8}$.
- **Gated.** (a) Bias of $F_1(2)$ and the RD within a declared margin at the binding confidence bound
  in every $Q$-correct cell. (b) RMSE of `SurvivalCTMLE` at most the full-$g$ hazard `LTMLE`'s at the
  binding bound, **$Q$ correct, OR 15 only** (M7). (c) The fit-failure share under `failure_bound`.
  Scenario 2 with $Q$ misspecified is reported unless the pilot supports a bias gate (M7).
- **Reported, not gated.** Plug-in SE against the empirical SD and plug-in Wald coverage (F18); the
  $Q$-misspecified cells; the share selecting $W_4$ into $g_1$ and $A$ into $g_2$ (the study's
  censoring is about 4.7% per interval, so $g_2$ moves are rare there; check 3 is the $g_2$
  witness); `n_steps`; clips and dropped terms; run time.
- **Size and seeds.** Replicates from a pilot by the shared rule (smallest multiple of 400 reaching
  the pass share), declared before any declared draw, after the Opus design review. A new `SEED` and
  `RESAMPLING_SEED` used by no other study; replicates by `replicate_seed(STUDY, scenario, r)`;
  implementation `cleverly-survival-ctmle`, `reference=None`. A Sonnet-medium runner, then
  registration, the grid row and support rows.

## 9. Docs, support rows and roadmap

**Docs** (reader rules of `writing-for-readers.md`; prose ledger refreshed):

- `collaborative-tmle.md`: replace "It has no longitudinal derivation" (line 25) with the survival
  scope; a new section "Time-to-event outcomes" with the algorithm table (paper operation,
  invariant, test), the order paragraph, the printed penalty and the three departures, the
  refusals and the evidence.
- `longitudinal-tmle.md`: a pointer under "Hazard-based survival targeting" and the wide-path
  censoring-order example. New `method-evidence/survival-ctmle.md`; `evidence.md`,
  `validation-grid.md`, `index.md`, `scope-and-refusals.md` (section 1's rows; row 135 extended).
- `docs/user-guide/methods-learners.md`: one sentence that `CollaborativeTMLEMethod` fits a
  `TimeToEvent` design, points only. `docs/references.md`: Stitelman and van der Laan (2010) under
  "Collaborative TMLE", with a note that the printed (22) and (23) are not reused.

**Support rows (L1).** The longitudinal key takes its engine from `estimator._estimator`
(`_support.py:879`), which also drives status branching. `SurvivalCTMLE` keeps `_estimator = "tmle"`
and adds a class attribute `_support_engine = ("collaborative_tmle", "greedy")`, which
`_support.py` reads in place of `_estimator` when present, as point `point_key` records
`("collaborative_tmle", strategy, design)`. Rows `G50.in_sample` and, if its cell passes,
`G50.cross_fitted`: `long_row(..., engine=("collaborative_tmle", "greedy"), outcome_kind="survival",
held=True, treatment=("2",) * 2, survival_model="hazard", targeting="iterative", kinds=_POINT)`.
`long_row` accepts the tuple; `support_cases.py` gains the cases. Everything else reads experimental.

**Roadmap.** X91 part (b): shipped, linking the evidence page. F5: the "C-TMLE on a longitudinal
functional" row narrows to "a treatment at several nodes or later covariates". X62 gains a part for
the survival compositions refused above. F18 names `SurvivalCTMLE`.

## 10. Open questions and decisions for Eric

1. **Penalty form (decision).** Printed (24) (shipped, recommended: it is what the source's evidence
   used) or the conditional IC variance (rev 1's $\sigma^2_a$, closer to the stated intent). A
   `penalty_form=` option is not added until a study compares them.
2. **$\hat Q_2$ not refit per fold (decision).** Following the source lets test rows inform
   $\hat Q_2$; point `CTMLE`'s nesting avoids that at $V$ more hazard fits. Recommended: follow the
   source, so the study replicates it; revisit if the study's CV picks long paths.
3. **RH (7).** A later row for every hazard fit, not PR-B.
4. **Binarization and the FDR step.** Not built; the binarized study cell is reported without FDR.
   Build both only if that cell gains a lot.
5. **Joint selection across horizons or arms:** refused until a source gives one.
6. **Categorical treatment:** a multinomial main-term $g_1$, natural extension (X62).

## 11. [confirm] items left

The second read answered every rev 1 item except one:

1. What the source does when a restarted search still finds no strict improvement (section 5
   uses van der Laan and Gruber's forced addition, stated as a departure).

$V$ is not stated (default 5 kept); no tie rule exists (first of ties, stated); RR (6) is the
survival ratio; no code was released.

## 12. Rev 1 review map

| finding | resolution |
| --- | --- |
| H1 mechanism fit runs before the hook | section 2: `_hazard_block` spans `_fit_mechanism` through `_run_hazard`; `result.mechanism` assembled from the selections at the diagnostic horizon |
| H2 declared censoring cannot hold $\hat c_k$ at $A = a$ | section 3 ($g_2$ at $A = a$); check 1 against `_run_hazard` with a per-level `Mechanism`, plus the observed-$A$ mutation |
| M1 held cells give infinite validation loss | section 5: held cells from the full data via `replace`; loss clipped at $10^{-12}$ and recorded; check 6 |
| M2 contrast penalty ignores the covariance | moot: one selection per arm (second read); contrasts by the delta method from (5)-(7), check 9 |
| M3 all-arm solve departs from the source | section 5: each solve targets the selection's arm only; the arm is reported from it |
| M4 retry rule and RR (6) not in the read | RR (6) recorded by the second read (section 1); the retry rule stated as a departure and kept in section 11 |
| M5 no $g_2$ witness; mask and weight mask uncontrolled | checks 3, 6 and 8; the study notes its inert $g_2$ |
| M6 refusal table incomplete; band default | section 1: rows added, `simultaneous=False` default with `True` refused, accessor refusals marked post-fit, `selection_split` accepted |
| M7 study gates and estimands | section 8: gate (b) $Q$ correct at OR 15 only; per-arm selection per target; scenario 2 misspecified reported |
| L1 support engine drives status | section 9: `_support_engine` attribute, `_estimator` unchanged |
| L2 fold edge cases, warnings | section 3 edge cases; section 5 `warn=False` with recorded non-convergence |
| L3 plan substitutions unstated | section 4 (both orders, check 7) and section 5 (printed average over all rows) |
