# F1 plan: known stochastic categorical policies at a longitudinal node

Revision 2 (2026-10-02). This revision adopts all 21 findings of `F1-plan-review.md` and the
orchestrator's Q4 instruction: MSM over policy cells ships in F1 on the public single-fold path,
R1 is deleted, and X27's contract is extended only for the cross-fitted MSM remainder. The
"Review disposition" section at the end maps each finding to its edit. No finding was rejected.

Worktree: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f1` (branch `agent/beta-f1`, at
`origin/main` 6a55f038 when planned). In flight and merging first: RM36, X20, X18, F4, X23, F20,
X8, X24, X25 (with the X27 row). The implementer starts by merging `origin/main` after X25 lands.
Line numbers below are at 6a55f038 and will move. Search by symbol.

Sources read for this plan: `AGENT-BRIEF.md`; `X18-plan.md` part (c) and `X18-plan-review.md`
finding 2; the X18 worktree's `docs/technical-reference/natural-extension-verdicts.md` row (c) and
`_x18_roadmap_sections.md` (the F1 contract that X18 writes into the roadmap); `_x18_diaz.txt` and
`_x18_diaz2.txt` (Díaz, Williams, Hoffman and Schenck 2023); `src/cleverly/longitudinal/{regimen,
sequential,data,estimator,msm}.py`; `src/cleverly/interventions/base.py` (`Stochastic`,
declarations); `src/cleverly/validation/longitudinal.py`; the categorical and stochastic-regime
studies and R runners; pinned `lmtp` 1.5.4 source at `f04a2b47` (`R/tmle.R`, `R/shift.R`, fetched
with `gh api`); R `ltmle` at `338c029` (`R/ltmle.R`).

---

## 1. Scope, contract, definition of done

### 1.1 The row

After X18 merges, F1 sits in the main grid (priority slot assigned by X18; X18 keeps the ID and
the anchor `#f1-stochastic-categorical-policies-at-a-longitudinal-node`). Its contract section
(written by X18, quoted from `_x18_roadmap_sections.md`):

> The implemented surface assigns one category per unit, because a `DynamicRegimen` node returns one
> label per row. This item adds a node that holds a known policy density $q_t(\cdot \mid h_t)$.
>
> | base result | Díaz, Williams, Hoffman and Schenck (2023), JASA 118(542). Section 2, journal page 849, admits a random regime $d(a_t, h_t, \varepsilon_t)$ when the randomizer is "(i) drawn independently across units and independently of U, and (ii) its distribution does not depend on P". The section places $\varepsilon_t$ in $L_t$ "without loss of generality". Section 4, page 850, keeps the efficiency theory to a $d$ that does not depend on P. Theorem 1, page 849, Section 5.2, page 852, and Theorem 3, page 853 |
> | steps | with $\varepsilon_t$ in $L_t$, the estimator that records the randomizer is Theorem 3 as stated. The package ships the integrated estimator ... $m_t$ reads $\sum_j q_{t+1}(j \mid h)\, m_{t+1}(j, h)$ and $r_t$ becomes $q_t/g_t$. The curve without $\varepsilon$ is $E[D_{aug} \mid O]$ ... The remainder is $E_\varepsilon[\mathrm{Rem}]$ ... The Eligibility row is the chain rule with a known weight |
> | conditions met by construction | (i) no $m_t$ reads a randomizer; (ii) each $r_k$ reads $\varepsilon_k$ only; (iii) the randomizers are mutually independent. $q_t$ reads $h_t$ only |
> | inherited conditions | Theorem 3 rate condition; bounded ratios; positivity of $g_t$ wherever $q_t > 0$; a policy density known and fixed before the fit (`density_kind="known"`). A policy that reads the natural value $A_t$ needs Assumption 3 and is an MTP (X12) |
>
> Acceptance: a node with a known policy density inside `DynamicRegimen` (recursion evaluates
> $\sum_j q\, m(j,\cdot)$, cumulative ratio uses $q/g$); an exact-law Gateaux witness with a
> nonzero non-degenerate $q$; mutation controls (selected column instead of the ratio; a dropped
> node); an exact reduction to the deterministic regimen when $q$ is a point mass; the estimator
> that records the randomizer, as a cross-check on one law; a registered study. "`lmtp` has no
> direct comparator."

Readiness label: "published support; known-weight extension". This plan corrects the last
acceptance line: `lmtp` 1.5.4 is a usable comparator through a new policy adapter that calls its
internals with a proportional replication of each unit (section 3.4). The delivered docs state
that correction and cite the replication pairing and its gate (review finding 21).

### 1.2 The estimand and the estimator (contract the PR ships)

Data $O = (W, L_1, A_1, C_1, L_2, A_2, C_2, \ldots, Y)$ with categorical $A_t$ (levels
$\mathcal{A}_t$, the node's own `treatment_levels`). A **policy** is one entry per node. An entry
is a label, a deterministic rule $d_t(h_t)$, or a **known policy density** $q_t(\cdot \mid h_t)$
over $\mathcal{A}_t$. Write $\pi_t(a \mid h_t)$ for the node's intervention density:
$1\{a = d_t(h_t)\}$ at a label or rule node and $q_t(a \mid h_t)$ at a policy node. The policy
history $h_t$ holds $\bar A_{t-1}$ but never $A_t$, so identification needs Díaz et al.
Assumption 2 and not Assumption 3 (review finding 8).

Parameter: $\Psi_\pi(P) = E[Y^{\bar\pi}]$ (end of study), or the cumulative risk / cause-specific
incidence at horizon $k$ (survival, competing risks), under the intervention that draws $A_t$ from
$\pi_t(\cdot \mid H_t)$ and sets $C_t = 1$. Identification (Theorem 1 with $\varepsilon_t$ in
$L_t$, marginalized): sequential exchangeability, consistency, positivity
$g_t(a \mid h_t) c_t(h_t, a) > 0$ wherever $\pi_t(a \mid h_t) > 0$.

Recursion ($Z_t$ is the existing pseudo-outcome: $\bar m^*_{t+1}$, or $Y_t + (1-Y_t)\bar m^*_{t+1}$
on survival):

$$m_t(a, h_t) = E[Z_t \mid A_t = a, H_t = h_t, C_t = 1],\qquad
\bar m_t(h_t) = \sum_{a \in \mathcal A_t} \pi_t(a \mid h_t)\, m_t(a, h_t),\qquad
\Psi = E[\bar m_1(H_1)].$$

Ratios, at the observed history and observed arm:

$$R_t = \frac{\prod_{s \le t} \pi_s(A_s \mid H_s)}{\operatorname{bound}\big(\prod_{s\le t} g_s(A_s \mid H_s)\, c_s(H_s, A_s)\big)}.$$

The denominator is today's bounded cumulative product (`g_bounds` keeps its `CalcCumG` meaning:
bounds on the cumulative *probability*). The numerator is not bounded; it is at most one. So
$R_t \le 1/\text{lower}$. A known side effect (review finding 13): when $\prod q$ and
$\prod gc$ are both below `lower`, the bound shrinks a moderate ratio (for example
$\prod q = \prod gc = 0.001$ gives $R_t = 1$ unbounded and $0.1$ bounded). The shipped section
states that `g_bounds` bounds the denominator, that a truncated cell does not imply a large ratio,
and that `share_truncated` counts denominator truncation.

Influence curve (integrated, the projection $E[D_{aug} \mid O]$):

$$D^*(O) = \bar m^*_1(H_1) - \Psi + \sum_{t=1}^{k} R_t\,\big(Z_t - m^*_t(A_t, H_t)\big),$$

times the mean-one observation weight, as today.

Targeting: at node $t$, one intercept fluctuation
$\operatorname{logit} m^*_t(a, \cdot) = \operatorname{logit} m_t(a, \cdot) + \epsilon_t$ for **every**
$a$, solved by weighted logistic loss with offset $m_t(A_t, H_t)$, outcome $Z_t$, loss weight
$w R_t$, over the support-consistent rows (1.3). This is the existing `ltmle::UpdateQ` placement and
the `lmtp` `fluc` placement (`R/tmle.R`: offset = natural prediction, weights = cumulative ratio,
then `update(fit, pred_shifted)` with the same coefficient). Each node solves
$\sum_i w_i R_t(i)(Z_t(i) - m^*_t(A_t,H_t)(i)) = 0$, so $P_n D^* = 0$.

### 1.3 Masks: "support-consistent" generalizes "followed"

Today `followed_through(t)` is $\prod_{s \le t} 1\{A_s = d_s(H_s)\}$. F1 replaces it by
$\prod_{s\le t} 1\{\pi_s(A_s \mid H_s) > 0\}$. At a label or rule node the two are the same boolean.
At a policy node with full support every uncensored, event-free row stays. A row whose observed arm
has policy probability zero leaves every later regression, exactly as a deviator leaves a
deterministic plan today. Its term in $D^*$ is zero, because $R_t = 0$ there.

### 1.4 Definition of done (applicable items)

| Definition-of-done item | how F1 meets it |
| --- | --- |
| estimand registered and covered in both directions, with an evidence row | `LTMLE` parameters are outside the target registry. Add a row to `docs/technical-reference/evidence.md` "Longitudinal estimands outside the target registry": "known stochastic categorical policies", naming the law module, the Gateaux test, the mutation tests, the study, and what no instrument sees (a false `"known"` declaration; a policy evaluated once at fit time). Extend the "working model over regimen/horizon cells" row with policy cells |
| every well-posed composition still refused has a pre-fit test pinning refusal and message | section 2.8 table; one pinned test per row, each with a learner that raises if fitted |
| vanishing signs, masks, guards, counterfactual blocks have a nonzero witness or mutation control | section 3.2 and 3.3: ratio numerator in the curve and in the loss weight, cumulative numerator, policy-weighted marginal from targeted (not initial) per-arm predictions, observed-arm residual, earlier-treatment columns in the policy frame and in the design, level order, support mask (partial-support plan), numerator arm, censoring factor, MSM carry |
| cross-module changes satisfy the architecture invariants | update `docs/architecture-invariants.md` "Longitudinal" paragraph and the declaration table (2.9) |
| reader-facing docs updated without presenting a proposal as a release claim | section 4 phase F |
| every relevant check has run locally and CI green | section 4 phase H |

Plus the X18 acceptance list (1.1) and the user policy: delivered row leaves `docs/roadmap.md`.

### 1.5 Out of scope, and the boundary with X12 and X19

| request | owner | why it is not F1 |
| --- | --- | --- |
| a policy that reads the natural value $A_t$ (categorical MTP, $d(a_t, h_t)$) | X12(b) | needs Díaz et al. Assumption 3 and the MTP ratio; the F1 frame never contains $A_t$ |
| a policy density that depends on $P$ (incremental odds tilt, `lmtp` `ipsi()` risk-ratio tilt) | X19 | page 850: multiply robust estimation "is not generally possible for random regimes d that depend on P"; the curve needs a mechanism-derivative term |
| a continuous dose | X12(b) | needs a conditional dose density at every node |
| cross-fitted `msm=` with policy cells | X27 (contract extended, phase F) | `LTMLE` refuses every `msm=` above one fold today; X27 owns cross-fitted MSM, and its acceptance gains "policy cells" |
| a learned or sample-derived policy | refused (declaration) | data-adaptive target |

`msm=` over policy cells on the public single-fold path is **in scope** (section 2.11).

F1 leaves private helpers that X12(b) and X19 can build on (2.10): the numerator at the observed
arm, the per-arm outcome design, the carried functional, and the support mask. No protocol is
fixed now (review finding 19). An X12(b) categorical MTP has a numerator that reads the fitted
mechanism ($g^d(a \mid h) = \sum_{a': d(a',h)=a} g(a' \mid h)$) and a carried value that reads the
natural $A_t$. X19 makes $q$ a function of $g$ and adds a mechanism-derivative term. Both need the
numerator helper to accept `Mechanism.treatment_observed`, the `(n, K)` matrix that exists today.

---

## 2. Design

### 2.1 Public API

Reuse `cleverly.interventions.Stochastic` as a plan node. It already carries the three-state
`density_kind` declaration and its refusals, and the point-treatment precedent uses the same word.

```python
from cleverly.interventions import Stochastic
from cleverly.longitudinal import DynamicRegimen

def mostly_continue(history):
    # history: [W, L_1, ..., L_t] plus the earlier treatments A_1 .. A_{t-1}, as labels
    ...
    return probabilities  # (n, K_t), columns in result.data.treatment_levels[t - 1] order

mix = DynamicRegimen(
    "mix",
    (Stochastic(first_node, "q1", density_kind="known"),
     Stochastic(mostly_continue, "q2", density_kind="known")),
)
LTMLE({"low": "low", "mix": mix}, ...)
```

Rules for the plan shape (all in `regimen.py`):

| written as | resolves to |
| --- | --- |
| a mapping value `Stochastic(...)` | `DynamicRegimen(label, (node,) * T)`: one node broadcast to every node, as a rule is |
| a sequence mixing labels, rules and `Stochastic` nodes | `DynamicRegimen(label, nodes, rule_kind=...)` |
| `DynamicRegimen` with `Stochastic` nodes and no callable | needs no `rule_kind`; each `Stochastic` carries its own `density_kind` |
| `DynamicRegimen` with callables and `Stochastic` nodes | `rule_kind="known"` covers the callables; `density_kind="known"` covers each policy |
| `Regimen(label, (..., Stochastic(...), ...))` | `DataError` (2.8 row R9) |

Density contract at node $t$:

- `density_fn` receives the **policy frame** (decision Q2): `history_frame(t)` columns
  `[W, L_1, ..., L_t]` followed by one column per earlier treatment `A_1 .. A_{t-1}`, under its
  treatment column name, holding the analyst's labels (decoded from codes). On an unreachable row
  a missing earlier treatment is filled with the node's first sorted level, never `None`, so user
  code such as `h["A1"].str.startswith(...)` cannot raise on rows nobody reads (review finding
  14). Document the fill beside `history_frame`'s zero fill; those rows' densities are still
  overwritten with zero. The frame never holds $A_t$, $C_t$, or any later column. Document why it
  differs from a rule's frame: under a policy the earlier arms vary among the rows still in the
  regression, and they are the arms the policy drew (reweighted by $R$). Rule frames are unchanged.
- A rule that must read a drawn earlier arm ("draw at node 1, then continue the drawn arm") is
  written as a one-hot `Stochastic` node that reads the policy frame. It collapses to a rule
  (2.2). Document this route in `user-guide/longitudinal.md` and in the `DynamicRegimen`
  docstring (review finding 12).
- The `Stochastic` class docstring gains the node use in the same Parameters entries: at a
  longitudinal node `density_fn` receives the policy frame and returns columns in
  `treatment_levels[t - 1]` order (review finding 21). No second class.
- It returns either an `(n, K_t)` array whose columns follow `data.treatment_levels[t - 1]` (the
  node's sorted labels, the order of the drop-first indicator blocks), or a dataframe whose columns
  are exactly those labels, reordered by label. A dataframe with any other column set is refused
  (R5). The label route exists because a column permutation is silent (see the
  `KnownCategoricalMechanism` docstring in `tests/studies/categorical_longitudinal_common.py`).
- It is evaluated **once**, in `resolve_plans`, on every row, like a rule. Validation
  (`check_regime_density`) runs on the reachable rows (uncensored through $t-1$, event-free through
  $t-1$). Unreachable rows are overwritten with a zero row and never read.

### 2.2 Internal representation (`regimen.py`)

- `DynamicRegimen.plan` entries: label, callable, or `Stochastic`. Add `is_policy(time)`.
  `is_rule(time)` stays `callable(node)` (a `Stochastic` is not callable).
- `refuse_regimen_rules` also runs `refuse_regime_densities` on every `Stochastic` node it reads
  (so the raw-`regimens=` check at `LTMLE.fit` and at `longitudinal_truncation_curve` covers
  modified policy objects too). `_plan_nodes` and `_nodes` accept a `Stochastic` as a single entry
  to broadcast. `_resolve_one` returns a `DynamicRegimen` when any node is callable **or** a policy.
- `describe_plan`: a policy node prints `q:<name>`.
- `Plan` gains one field, `policy: tuple[FloatArray | None, ...] = ()`. Entry `t-1` is the
  evaluated `(n, K_t)` density at a policy node and `None` elsewhere. `()` means no policy node, and
  every reader then runs today's code. `Plan.values` at a policy node holds the **observed** code
  (`nan` filled with 0), so `history_design(time, treatment=plan.values)` evaluates the mechanism at
  the observed earlier arms, and `plan.arm(t)` at a policy node is the observed arm. That makes
  `Mechanism.treatment[t][label]` equal to $g_t(A_t \mid H_t)$ at the observed history, and the
  censoring factor $c_t(H_t, A_t)$ likewise, with no change to `fit_mechanism`.
- New `Plan` members: `has_policy` (`bool(self.policy)` with a non-`None` entry);
  `intervention_density(data) -> (n, T)`: $\pi_t(A_t \mid H_t)$ (indicator at label/rule nodes,
  $q_t$ at the observed code at policy nodes, 0 on unreachable rows); `masks(data) -> RegimenMasks`
  built from `intervention_density > 0` at policy nodes and the existing comparison elsewhere.
  Without a policy node `masks(data)` returns `data.regimen_masks(self.values)` itself, so every
  deterministic call site keeps its exact arrays. Replace each `data.regimen_masks(plan.values)` in
  `sequential.py` (four sites, including `preflight_terminal_outcomes`) and in `msm.py`
  (`fit_regimens_msm`, the `masks` dict) with `plan.masks(data)`, and the
  `followed_through(plan.values, ...)` call in `_risk_set_hint` with the plan's mask.
  `_consumed_prefixes` in `estimator.py` does not build masks and needs no change (review
  finding 15).
- **Point-mass collapse** (decision Q3). In `resolve_plans`, a policy node whose evaluated density
  is one-hot on every reachable row, by exact equality (one entry `== 1.0`, every other entry
  `== 0.0`, no tolerance; review finding 10), is resolved as the rule
  $d_t(h) = \arg\max_a q_t(a \mid h)$: its
  `values` column holds the argmax codes and its `policy` entry is `None`. The regimen object and
  its label are unchanged; `LongitudinalConfig` records the collapsed nodes
  (`policy_point_mass_nodes: tuple[tuple[str, tuple[int, ...]], ...]`) and `describe()` says so.
  Rationale: a point mass is the rule. This gives the bit identity that X18 asks for at every
  learner, fold count and outcome kind, because a fully collapsed plan has `policy=()` and runs
  today's code. A private keyword `_collapse_point_masses=True` on `resolve_plans` lets the
  machinery test (3.2 T6b) run the stochastic path on a point mass.
- `_frozen_plans` copies and freezes the policy arrays too.
- `plan_fingerprints` in `LongitudinalConfig`: with a policy present,
  `fingerprint_array(plan.values, *plan.policy)`, which keeps the node position because
  `fingerprint_array` hashes `None` as a marker (`provenance.py` line 60; review finding 17).
  With no policy entry left (a deterministic plan, or a fully collapsed one) it stays exactly
  `fingerprint_array(plan.values)` (finding 10). Without the policy arrays, two policies with the
  same support would share a fingerprint, because `values` holds the observed codes.

### 2.3 Sequential regression at a policy node (`sequential.py`)

**Design columns** (decision Q1, pooled). The outcome design at node $t$ of a plan with a policy
node is `covariate_history(t)`, then one drop-first indicator block (the `arm_indicators` helper
`history_design` uses) for each **policy** node $s < t$ (observed arm), then, at a policy node, the
block of the current arm $A_t$. Label and rule nodes add no column (their arm is a function of the
history on the support-consistent rows, the reasoning in `history_design`'s docstring). A plan
with no policy node keeps `covariate_history(t)` bit for bit (`tests/unit/test_sequential_design.py`
pins that call site). One helper, `outcome_design(data, plan, time, arm=None)`, builds it; `arm=j`
sets the current block to level `j` for prediction.

**Fit and predict.** `_fit_node_regression` at a policy node fits once on `fitted_on`
(support-consistent through $t$, uncensored through $t$, event-free through $t-1$; the outer-fold
intersection under cross-fitting) and predicts with `predict_designs={j: outcome_design(..., arm=j)
for j in levels}` on every row. Output: `initial_by_arm (n, K_t)` (filler 0.5 off `at_risk`),
`initial` = the column at the observed code (the offset and the nuisance-loss diagnostic target),
and `initial_marginal` = $\sum_j q_t(j) m_t(j)$ (what an untargeted fold recursion carries). At a
label or rule node nothing changes.

**Fluctuation.** `_fluctuate_node` gains an optional `arms: dict[float, FloatArray]`. At a policy
node it calls `solve_fluctuation(pseudo, InitialFit(initial_observed, {float(j): m_j}),
Submodel(intercept, {float(j): intercept}, names, "sequential"), loss_weights, fitted_on, ...)`.
`fluctuation.targeted.observed` is $m^*_t(A_t, H_t)$ and `fluctuation.targeted.arms[j]` are the
per-arm targeted predictions. At other nodes the call is today's call with `_REGIMEN_ARM`.

**Carried value.** `carried = np.where(at_risk, marginal, _FILLER)`, with
`marginal = (q_t * targeted_by_arm).sum(axis=1)` at a policy node and `targeted` elsewhere.

**`SequentialStep`** gains `marginal: FloatArray | None = None` and
`targeted_by_arm: FloatArray | None = None`, and a property `value` (marginal if set, else
targeted). `targeted` keeps its meaning "prediction at the arm the row took under the plan" and is
what the residual reads. `_finish_regimen_fit` reads `retained[0].value` for the plug-in and the
first IC term, and `step.targeted` in the residual. With `marginal=None` the arithmetic is the
current one, bit for bit.

**Clever covariate.** `_clever_covariate(at_risk, trained_on, cumulative, time, numerator=None)`.
At a plan with a policy node the caller passes `numerator[:, time-1]`, the running product of
`plan.intervention_density`. `counterfactual = numerator / denominator` on `at_risk`. With
`numerator=None` the expression is today's `1.0 / denominator`. `RegimenFit` gains
`cumulative_numerator: FloatArray | None`, so diagnostics and the replay read the ratio's two
factors separately.

**`prepare_node` and `NodeInputs`** (review finding 15). `prepare_node` computes the numerator
from `plan.intervention_density` and passes it to `_clever_covariate`, so `counterfactual` (the
loss weight) and `clever` (the curve multiplier) both carry it, on the per-regimen path and on the
MSM path. `NodeInputs` gains `initial_by_arm: FloatArray | None` and
`initial_marginal: FloatArray | None`. Docstrings to correct in the same commit: `Mechanism`
("earlier treatments set to what the regimen would have assigned" is false at a policy node:
there they are the observed arms), `RegimenFit.cumulative`, `NodeInputs.counterfactual`/`clever`,
and `_longitudinal_stagewise` (each says `step.clever` is `1 / cumulative` on the followers; with a
policy it is `numerator / cumulative` on the support-consistent rows).

**Arm support at a policy node: refusal R11** (review finding 6). The pooled regression predicts
every level $j$ with policy mass. A level with $q_t(j \mid H_t) > 0$ on some `at_risk` row and no
row of `fitted_on` at $A_t = j$ has an all-zero design column, so a GLM returns the reference-level
prediction and a cell-mean learner its default. The curve's residuals read only observed arms and
cannot see that bias. So refuse it before any outcome learner runs: in
`preflight_terminal_outcomes` at the horizon node and in `_fit_node_regression` at every node, per
outer training fold under cross-fitting (message in 2.8).

**Cross-fitting** (`_fit_regimen_crossfit`, `_pooled_targeting`). Each fold's untargeted recursion
carries `initial_marginal` at policy nodes. The parent stitches `initial_by_arm` per node (held-out
rows of each fold) as it stitches `initial` today. `_pooled_targeting` fluctuates a policy node with
the stitched per-arm predictions, the stitched observed-arm offset, and the out-of-fold ratio, and
carries the policy marginal. The out-of-fold mechanism at the observed history is already the
production `treatment[t][label]` (the plan's values are the observed codes), so no new mechanism
slab is needed.

**Survival and competing risks.** `_pseudo_outcome` is unchanged: it composes $Z_t$ from the
carried value, which is now the policy marginal. Masks read `event_free` as today. One backward pass
per horizon, as today; the policy is evaluated once.

**Observation weights.** Unchanged roles: every regression and the fluctuation's loss weight
($w R_t$); the IC is multiplied by $w$. The weight never enters $R_t$.

**Clusters** (`id=`, and X25's grouped folds). Unchanged: `groups=data.cluster` reaches every new
fit, and the cluster-summed curve and the inference status are target-agnostic (X25 plan 2.7 says
F1 inherits them).

### 2.4 Mechanism, bounds, truncation

- `Mechanism.cumulative_with_unbounded` is unchanged; it multiplies $g c$ at `plan.values`, which
  are the observed codes at policy nodes. The bound applies to the denominator only.
- `_warn_on_truncation`, `share_truncated`, `truncated_score_cells` and the replay read the
  bounded denominator against the raw one, as today.
- `longitudinal_truncation_curve` refits the recursion through the recipe's frozen plans, which
  now carry the policy arrays. `_consumed_prefixes` builds no mask and is unchanged. No refusal.
- The shipped section documents the denominator-only bound and its side effect (1.2, review
  finding 13).

### 2.5 Diagnostics and reporting

- `RegimenFit.assignment` at a policy node: keep the observed codes (needed by
  `fit_mechanism`), and add `RegimenFit.policy` (the tuple). `_longitudinal_stagewise` reports, at a
  policy node, the mean of $q_t$ over `at_risk` rows per level (`assigned_shares`) or the mean of
  $q_t(1)$ (`share_assigned_1`), labelled the same way. Add a column `node_kind` with values
  `label`, `rule`, `policy` (a new column is allowed; no compatibility).
- `max_weight`, `effective_n` read `obs_weights * clever`, which is now the ratio. Unchanged code.
- `LongitudinalConfig.describe` lists policy regimens and collapsed nodes.
- `_rule_hint` / `_require_regimen_followers`: at a policy node the empty-set message is R6.

### 2.6 `CausalStudy` path

`RegimeMean` / `RegimeContrast` pass `regimens` through to `LTMLE` (`study.py`, the longitudinal
`BackdoorMeanContrast` branch). Audit the identification text it writes: it must state positivity
"wherever the policy puts mass" for a policy regimen. Add one e2e test through `CausalStudy`.

### 2.7 Interactions summary

| composition | F1 behaviour | evidence |
| --- | --- | --- |
| end of study, `n_folds=1` | supported | exact law (T1-T7), study primary |
| cross-fitted (`n_folds>1`) | supported | pooled-targeting longhand (T8), study `crossfit_overfitting` cells |
| censoring | supported (denominator factor) | survival exact law (T9), study `survival_calibration` cell |
| survival, any horizon set | supported | T9, study cell |
| competing risks | supported (pseudo-outcome unchanged) | exact law on `discrete_law_competing.py` (T9c), e2e |
| observation weights | supported | weighted exact law (T10) |
| clusters, in sample and cross-fitted (after X25) | supported | e2e (T11); limitation stated on the study page |
| mixed plans (label/rule then policy, policy then rule) | supported | T1-T2 run both orders; study plan `taper` |
| contrasts, `result.contrast()` (X20), simultaneous bands | supported (joint ICs on the same rows) | study `simultaneous_coverage` cell (RM36 harness) |
| `longitudinal_truncation_curve` | supported | T15 |
| `msm=` with policy cells, `n_folds=1` (the public path) | supported (2.11) | T18 Gateaux, T19 saturated reduction, MSM-carry mutation, study cell `msm_policy` |
| engine-only cross-fitted MSM (`_crossfit_msm`) with a policy cell | internal `CapabilityError` naming X27; not reachable from `LTMLE`, which refuses `msm=` above one fold for every plan | one internal test |
| `shifts=`, `incremental=` | refused as today; texts name F1 where they mention node densities | pinned tests already exist; update strings |

### 2.8 Refusals and errors, with exact messages

Each row gets a pre-fit test that passes a learner raising on `fit`, and asserts the exact text.

| id | trigger | class, where | message |
| --- | --- | --- | --- |
| R1 | deleted in revision 2: `msm=` with policy cells ships (2.11) | | |
| R2 | density shape is not `(n, K_t)` | `DataError` from `check_regime_density` | label argument: `"the policy at time {t} of regimen {label!r}"`; that function then writes `"... returned shape {shape}; expected ({n}, {K})"`. Append, in the evaluator: `" One column per level of treatment column {name!r}, in the order {levels!r}."` |
| R3 | non-finite, negative, or row sum off one on a reachable row | `DataError` from `check_regime_density` | its existing texts, with the R2 label |
| R4 | `density_fn` raises | `DataError`, evaluator | `"the policy at time {t} of regimen {label!r} raised {type}: {error}. It is handed [W, L_1, ..., L_t] and the earlier treatments, which at time {t} are {names}. A policy reading a covariate measured later can only be used from that node on, so pass a plan with one entry per node."` |
| R5 | dataframe returned with columns other than the node's levels | `DataError`, evaluator | `"the policy at time {t} of regimen {label!r} returned columns {columns!r}. A frame must have exactly the levels {levels!r} of treatment column {name!r}, or return an array in that column order."` |
| R6 | no row has positive policy probability through node $t$ (fit rows empty) | `LongitudinalError`, `_require_regimen_followers` | `"no unit's observed treatment history through time {t} has positive probability under regimen {label!r} {where}, so the sequential regression there has nothing to fit. The policy is not supported by this sample."` + the existing cross-fit remedy and risk-set hint |
| R7 | `Stochastic(density_kind=None)` | `CapabilityError` (existing) | `_UNDECLARED_DENSITY`, edited to name the node case: replace "when g*(a \| W) is a fixed function of the covariates" with "when g*(a \| W), or q_t(a \| H_t) at a longitudinal node, is a fixed function of the covariates or of the node history" |
| R8 | `Stochastic(density_kind="estimated")` | `CapabilityError` (existing) | `_ESTIMATED_DENSITY`, plus one sentence: `"A tilt of the mechanism at each node of a longitudinal fit is not fitted yet; docs/roadmap.md X19 tracks it."` |
| R9 | a `Stochastic` value inside a static `Regimen` | `DataError`, `Regimen.__post_init__` | `"regimen {label!r} holds a stochastic policy node. Write a plan with a policy node as DynamicRegimen(label, plan), or pass it in regimens= as a mapping value"` |
| R10 | `_REFUSED["interventions"]` (unchanged trigger) | `TypeError` | append: `" A node that draws its arm from a known distribution is a Stochastic node in that plan: DynamicRegimen('mix', (Stochastic(q1, 'q1', density_kind='known'), 'low'))"` |

| R11 | a level $j$ with $q_t(j \mid H_t) > 0$ on some `at_risk` row and no row of `fitted_on` at $A_t = j$ (2.3) | `LongitudinalError`, `preflight_terminal_outcomes` and `_fit_node_regression`, before any outcome learner, per outer training fold | `"regimen {label!r} puts probability on {level!r} at time {t}, but no unit {where} that remains on the policy through time {t} received {level!r} there. The regression at that node would predict {level!r} with no row to fit it on, so the policy is not supported by this sample."` + `" " + _CROSS_FIT_NODE_REMEDY.format(alternative="choose a policy this sample supports")` when `outer_fold` is set. `{where}` is `""` in sample and `"in outer training fold {k}"` under cross-fitting |
| R12 | `_crossfit_msm` (engine-only) given a policy cell | `CapabilityError`, internal | `"the engine-level cross-fitted working model does not take the stochastic policy {label!r}; docs/roadmap.md X27 tracks cross-fitted longitudinal MSM targeting, including policy cells."` |

The point-treatment refusals that read `_UNDECLARED_DENSITY` and `_ESTIMATED_DENSITY` change text.
Update their pinned tests and `docs/technical-reference/scope-and-refusals.md` quotes in the same
commit.

No user-reachable refusal remains for: single-fold `msm=`, survival, censoring, competing risks,
weights, clusters, cross-fitting, mixed plans, contrasts, bands, truncation replay. R11 is a
support refusal of the sample, not of a composition.

### 2.9 Architecture invariants (`docs/architecture-invariants.md`)

- "Longitudinal" paragraph: "Resolve dynamic rules **and policy densities** once ... Outcome
  designs contain covariate history and the arms of earlier **policy** nodes, not past treatment
  columns that are deterministic under the resolved plan. At a policy node the design also holds
  the current arm, and the node carries the policy-weighted mean of its per-arm predictions."
- Declaration table: add a row "the `Stochastic` nodes of a `DynamicRegimen` | each node's
  `density_kind` | construction, and `LTMLE.fit` on the raw `regimens=` | `resolve_plans` and
  `longitudinal_truncation_curve`".

### 2.10 Private helpers that X12(b) and X19 can extend

Do not add a protocol (review finding 19: an X12(b) categorical MTP has a numerator that reads the
fitted mechanism and a carried value that reads the natural $A_t$; X19's $q$ is a function of $g$;
a protocol fixed now would be rewritten by both). Factor four private functions instead:

| helper | F1 meaning | what X12(b) / X19 change |
| --- | --- | --- |
| `_node_numerator(plan, data, time)` | $\pi_t(A_t \mid H_t)$ at the observed arm | accept `Mechanism.treatment_observed` (the `(n, K)` matrix) for $g^d$ or $q(g)$ |
| `outcome_design(data, plan, time, arm=None)` | covariate history + earlier policy arms + current arm | X12(b) passes the natural $A_t$ |
| `_carried(plan, time, by_arm)` | $\sum_j q_t(j)\, m^*_t(j)$ | X12(b): $m^*_t(d(A_t, H_t))$ |
| `Plan.masks(data)` | support-consistent masks | unchanged |

Name these helpers in the X12 and X19 roadmap sentences (phase F).

### 2.11 MSM over policy cells (public single-fold path)

Adopted from review finding 11 and the orchestrator's Q4 instruction. The public `msm=` path is
single-fold (`LTMLE._validate_settings` refuses `msm=` with `n_folds > 1`), so only
`fit_regimens_msm.one_pass` changes for users.

- **Node inputs.** Each cell's node inputs come from `prepare_node`. At a policy node they carry
  `initial` (observed-arm prediction, the offset), `initial_by_arm`, and the numerator-bearing
  `counterfactual` loss weight (2.3). No MSM-specific numerator code.
- **Stacked solve.** The stacked `solve_fluctuation` keeps its offset (the stacked observed-arm
  predictions) and its loss weight `weights * model.weights[:, k] * counterfactual`. For each live
  policy cell `k`, pass one `carry=` item:
  `(InitialFit(initial_k, {float(j): initial_by_arm_k[:, j]}), Submodel(fluctuation_design[:, k, :],
  {float(j): fluctuation_design[:, k, :]}, names, "sequential"))`. `fluctuation.carried` returns the
  per-arm predictions moved by the same steps along the cell's own submodel direction
  (`CarryItem` is `InitialFit | tuple[InitialFit, Submodel]`, `fluctuation/iterative.py`). If the
  solver requires a carried item to have the stacked row count, pass the stacked layout with the
  cell's block in place and the other blocks at the filler, then slice the cell's block back.
  Verify which applies before writing the code.
- **Carry and plug-in.** A policy cell carries `np.where(at_risk, sum_j q_t(j) * carried_by_arm_j,
  _FILLER)`. Its `SequentialStep` gets `marginal` and `targeted_by_arm`; `targeted` stays the
  observed-arm value from the stacked solve. `_raw_first`, `_cell_fit` and `_influence` read
  `step.value` for the plug-in and the first curve term, and `step.targeted` in the residual.
  With no policy cell every value equals today's, bit for bit.
- **Masks.** `masks = {plan.label: plan.masks(data) ...}` (2.2).
- **Design and weights.** `_call` hands the MSM design `(label, horizon, frame)`; it never reads
  the plan, so a policy cell needs no design change. A user indexes a policy by its label.
- **Theory.** The projection is a fixed-dimension stacked estimating equation over cells; the
  curve is $M^{-1}\sum_c h\varphi[\cdot]$ with each policy cell's own integrated bracket. Every step
  is on the Eligibility list (fixed-dimension stack, linearity, chain rule with a known weight).
- **Engine-only cross-fitted path.** `_crossfit_msm` raises R12 for a policy cell. That path is
  not reachable from `LTMLE`. X27's contract gains "policy cells" (phase F).
- **Fallback.** If the implementer finds a step not covered above, stop and report to the
  orchestrator. The fallback is the earlier decision: refuse `msm=` with a policy cell, with a
  message naming X27.

---

## 3. Evidence

### 3.1 Exact law

New module `tests/discrete_law_longitudinal_policy.py`. It imports the masses of
`tests/discrete_law_longitudinal_multivalue.py` (two nodes, three scrambled labels, quarter
probabilities, `N = 512` exact rows; it already has `functional`, complex-step `gateaux_at`,
`CellProbabilities`). That module already uses the name `Q` for the outcome regression, so the
policy tables are `POLICY1` and `POLICY2` (review finding 16). The new module adds:

- `POLICY1[w]` and `POLICY2[w, a1, l2]`: policy densities in `ARM_LABELS` order (the docstring
  names the order), multiples of one quarter, fixed constants (not functions of the cell masses, so
  the complex step does not move them). Requirements, each asserted by a test (the nonzero
  witnesses for the policy itself):
  - non-degenerate: every reachable cell has `max(q) <= 0.5`;
  - differs from the mechanism: `max |q/g - 1| >= 0.5` at each node, and `q != g` in at least half
    the cells (a policy equal to $g$ makes $R_t = 1$ and hides the ratio);
  - reads the earlier arm: some `(w, l2)` has `POLICY2[w, a1, l2] != POLICY2[w, a1', l2]`;
  - not permutation-symmetric: permuting the label order changes $\Psi$ by more than 0.01;
  - $\Psi_q$ differs from every deterministic regimen mean of the law and from the observed mean by
    more than 0.01.
- `POLICY2_PARTIAL[w, a1, l2]`: a node-2 policy with zero cells that are not one-hot, for example
  $(\tfrac12, \tfrac12, 0)$ in some cells, used by plan `partial` (review finding 9).
- `functional_policy(probs, plan)`: $\Psi$ written directly as ratios of finite-support masses,
  with policy and deterministic nodes mixed (`plan` entries: label, rule array, or a policy table).
- `eif_policy`: complex-step Gateaux at every support point.
- `functional_policy_survival(probs, policy, horizon)` and its Gateaux, on the masses of
  `tests/discrete_law_survival.py` (binary node, stochastic $q(1 \mid L_t)$, censoring), so T9 and
  the `survival_calibration` cell read one definition of the truth (review finding 7). Same for
  one cause of `tests/discrete_law_competing.py`.
- An augmented law for T7: $\varepsilon_t \in \{0,1,2,3\}$ uniform and independent, realized
  exactly in `N * 16 = 8192` rows, with `time_varying=[["E1"], ["L2", "E2"]]` (`E1` in $L_1$).
  The recorded rule at node $t$ is the level whose cumulative quarter count first exceeds
  $\varepsilon_t$. Rule frames exclude earlier treatments, so the node-2 rule recomputes $A_1$ from
  `W` and `E1` ($A_1 = d_1(W, E_1)$ on the followers) and reads `L2`, `E2` (review finding 18).

### 3.2 Unit tests (fast tier)

New file `tests/unit/test_influence_gateaux_longitudinal_policy.py` unless noted. Saturated
learner `CellProbabilities` and the exact mechanism, `n_folds=1`, unless noted.

| id | test | assertion |
| --- | --- | --- |
| T1 | point estimate | `psi == functional_policy` to 1e-12 for plans: `mix` (policy, policy), `taper` (label `high`, policy), `policy_then_rule` (policy, rule on `L2`), `partial` (policy, `POLICY2_PARTIAL`) |
| T2 | influence curve | IC equals `eif_policy` at every support point to 1e-10, every plan and every contrast. For `partial`, structural assertions too: `trained_on` at node 2 excludes exactly the rows with $\pi_2(A_2) = 0$; `clever` is zero there; no later `at_risk` holds them |
| T3 | nonzero witnesses | the five policy assertions in 3.1, plus: the ratio term is nonzero (`max |R_t - 1{A=d}/g| > 0.1` on support), the marginal term is nonzero (`max |m-bar - m(A_obs)| > 0.01`) |
| T4 | mutation controls on T1/T2 | each mutation, applied with `monkeypatch` on the internal function, makes T1 or T2 fail by more than 1e-4, and the test asserts the failure size: M1 numerator dropped from the curve (clever is `1/g`, the selected-column control); M2 marginal replaced by the observed-arm prediction at node 2, and separately at node 1 (the plug-in) (dropped node); M3 numerator not cumulative (current node only); M4 residual reads the marginal instead of `m*(A_obs)`; M5 the policy frame without the earlier treatments (A1 set to the reference label); M6 policy columns permuted; M7 (replaces revision 1's "mask ignored", review finding 9) the numerator reads $q_t$ at the wrong arm (the arm of the support mask's reference level, not the residual's arm), which T2 on `partial` must fail |
| T5 | remainder | $\Psi(P_\epsilon) - \Psi(P) - \epsilon P D$ is $O(\epsilon^2)$ with a nonzero coefficient, as in `test_the_second_order_remainder_is_nonzero_and_quadratic` |
| T5b | targeting witness (review finding 5) | exact law with a misspecified initial regression (`DummyRegressor` at intermediate nodes, main-effects `QuasiBinomialGLM` at the last node) and the exact mechanism. Assert $|\epsilon_t| > 0.05$ at each node (nonzero witness); a longhand weighted logistic solve with weight $wR_t$ and offset $m_t(A_t)$ reproduces $\epsilon_t$ to 1e-10; `step.value` equals $\sum_j q_t(j)\,\mathrm{expit}(\mathrm{logit}\, m_t(j) + \epsilon_t)$ to 1e-12; `step.targeted` equals `targeted_by_arm[A_t]` bit for bit; $P_n D^* = 0$ to 1e-10. Mutations that must fail T5b: M8 carried marginal from the initial per-arm predictions; M9 loss weight $w/g$ with the curve unchanged |
| T6a | point-mass bit identity | `DynamicRegimen` of one-hot `Stochastic` nodes vs the equal rule regimen: estimates, ICs, every `SequentialStep` array, `cumulative`, and the plan fingerprint (exactly `fingerprint_array(plan.values)`) are `np.array_equal`; at `n_folds=1`, `n_folds=2`, and on a survival law; `config.policy_point_mass_nodes` names the nodes. A density with an entry `0.9999999` does not collapse |
| T6b | point-mass machinery (review finding 10) | with `_collapse_point_masses=False`: (i) the saturated-learner exact law gives the rule fit to 1e-12 for a constant point mass and for a covariate-dependent one ($1\{L_2 = 1\}$); (ii) under `QuasiBinomialGLM` only the constant point mass is compared (to 1e-8). The test docstring states why: a covariate-dependent arm block is a nonlinear function of the design, so a GLM fit changes (the `history_design` docstring argument) |
| T7 | recorded randomizer | integrated estimator on the 512-row base law; recorded estimator (Theorem 3 as stated) on the 8,192-row augmented law (3.1). `psi` agree with each other and with the truth to 1e-12; the integrated IC at each `O` cell equals the mean of the recorded IC over its 16 $\varepsilon$ cells to 1e-10 (the projection $E[D_{aug} \mid O]$), compared cell by cell; `Var(integrated IC) < Var(recorded IC)` by more than 1 % (the projection gain is nonzero) |
| T8 | pooled cross-fitted targeting | extend `tests/unit/test_pooled_longitudinal_targeting.py`: longhand of the stitched per-arm predictions, the node score $\sum w R (Z - m^*_{obs}) = 0$ over every support row, the carried marginal; mutations: per-fold fluctuation, in-fold carried targeted value, observed-arm stitched column taken from the wrong fold |
| T9 | survival, censoring, competing | exact Gateaux against `functional_policy_survival` at both horizons; drop-censoring-factor mutation fails; same for one cause of the competing law |
| T10 | weights | weighted exact law (pattern of `tests/unit/test_weighted_estimand_longitudinal.py`) with a policy: estimate and IC equal the weighted-law oracle |
| T11 | clusters | `id=` fit with a policy runs in sample and cross-fitted (post-X25), the IC is cluster-summed, the few-cluster status applies; e2e in `tests/e2e/test_ltmle_multivalue.py` |
| T12 | refusals | R2-R12, pre-fit, exact strings. R11 in sample and per outer fold, with a learner that raises when fitted. R12 by a direct `_crossfit_msm` call |
| T13 | plan plumbing | `describe_plan` prints `q:name`; two policies with equal support have different `plan_fingerprints`, and moving a policy to the other node changes the fingerprint (nonzero witnesses of the fingerprint fix); a mapping value `Stochastic` broadcasts to every node; the policy frame columns are `history_names(t) + treatment_names[:t-1]` with label values and the first-level fill on unreachable rows; a one-hot "continue the drawn arm" policy collapses and equals a hand-written equivalent rule on a law where the earlier arm is recomputable (review finding 12) |
| T14 | diagnostics | `assigned_shares` at a policy node equals the mean of $q_t$ over `at_risk`; `node_kind` column |
| T15 | truncation replay | `longitudinal_truncation_curve` on a policy fit reproduces the fitted estimate exactly at the fitted bound and moves at a tighter bound; one cell where the bound binds while the ratio is below one (review finding 13) |
| T16 | deterministic paths unchanged | existing suite green; plus a replay witness: the first 5 replications of every existing longitudinal study's primary and property cells, `canonical_longitudinal_msm` and its properties included, give `max abs diff == 0.0` against the committed rows (`float_precision="round_trip"`). Run after X25 and every study X25 regenerates have merged. If a committed-row replay is nonzero for a reason older than F1, run an A/B replay of `origin/main` against the branch in the same venv and record both (review finding 20) |
| T17 | `CausalStudy` | `RegimeContrast` with a policy regimen fits, and the identification text states positivity where the policy puts mass |
| T18 | MSM Gateaux (review finding 11) | extend `tests/unit/test_influence_gateaux_longitudinal_msm.py`: a non-saturated, nonuniform projection over `low`, `mix`, `taper` on the exact law; coefficients equal the projection of `functional_policy` values, and the curve equals its Gateaux derivative |
| T19 | MSM reduction and carry | a saturated projection over the same cells reproduces the per-policy fits to 1e-12; with a misspecified initial regression (T5b learners), the M8 mutation applied to the MSM carry (marginal from initial per-arm predictions) fails, and the carried per-arm predictions equal a longhand move along the cell's submodel |

T16 is the argument that no registered study moves (section 3.6).

### 3.3 Mutation-proof procedure

Run mutation proofs serially, one process, in this worktree only, after a hash-verified backup of
`src/cleverly/longitudinal/` (`sha256sum` list saved outside the repo). The T4, T5b and T19
mutations are `monkeypatch`-based, so they leave no source edit. If any mutation needs a source
edit, restore from the backup and verify the hashes before the next step.

### 3.4 Comparator: pinned `lmtp` 1.5.4 through a new policy adapter

Facts from the pinned source (`R/tmle.R`, `R/density_ratios.R`, `R/utils.R`, `R/sl.R` at
`f04a2b47`):
- each node regresses on **all** uncensored, outcome-free rows, with the history (all natural past
  arms) and the current arm in the design;
- it predicts the shifted value by replacing **only the current arm** with the shifted column
  (`under_shift_train[, A_t] <- shifted$train[ip, A_t]`), so node $t$ never reads $A^*_{s<t}$;
- its fluctuation uses the natural prediction as offset and `density_ratios * weights` as weights,
  then updates the shifted prediction with the same coefficient;
- `run_ensemble` gets `"continuous"` at every node before the last, which `R/sl.R` maps to
  `gaussian()`. With `SL.glm`, lmtp fits ordinary least squares at the intermediate nodes and a
  binomial GLM at the last node only.

**Why a new adapter file** (review finding 1). The shared `lmtp_crossfit_adapter.R` calls
`cf_density_ratios(..., mtp = FALSE, ...)`. Then lmtp's own ratio is zero wherever the shifted arm
differs from the natural arm (`followed_rule`), and `check_supplied_density_ratios` stops when the
supplied zero pattern disagrees, which a full-support $q/g$ always does. Its first-node screen
counts rows, so replicated copies understate its spread by $\sqrt{R}$. Its sha256 is in
`reference_sha256` of at least five registered studies, so it cannot change. Add
`tests/canonical/lmtp_policy_adapter.R`. It may `source()` the shared adapter for `lmtp_internal`
and `fold_list`, leaving that file's bytes unchanged. It builds `LmtpTask`, calls
`cf_tmle(task, supplied_ratios, ...)` and `theta_dr(..., fits_r = NULL, ...)` directly, and never
calls `cf_density_ratios` (this also removes the stacked classifier fits, the largest R cost). Its
own screen runs on one row per unit:
(i) the supplied ratio is zero exactly where $\pi_t(A_t \mid H_t) = 0$, from the transcribed
tables; (ii) the first-node mean ratio is within 5 unit-level standard errors of one; (iii) every
copy of a unit carries the same ratio row. Keep the internal-locator checks. No existing reference
file changes (3.6).

**Exact integrated pairing by proportional replication** (review finding 4). All study policy
probabilities are multiples of one quarter. Replicate each unit $R = 4$ times, the least common
denominator of the policy tables, independent of $T$. Copy $c$ takes its shifted arm at node $t$
from row $c$ of that node's allocation table, so the 4 copies of a unit hold the arms in proportion
$4 q_t(\cdot \mid H_t)$, with $H_t$ holding the natural earlier arms. Every copy gets the same
per-node ratio $q_t(A_t \mid H_t)/g_t(A_t \mid H_t)$. Because node $t$ replaces only the current
arm, the joint law of copies across nodes never enters. The GLM score and the fluctuation score are
linear in the outcome and the copies share design rows, so the node $t-1$ regression sees
$\tfrac14 \sum_c m^*_t(A^*_t(c)) = \sum_j q_t(j)\, m^*_t(j)$. The same argument gives the final
mean and the unit average of `eif` (`R/eif.R`). The R runner aggregates `eif` by unit with `tapply`
and reports `sd(unit_ic)/sqrt(n)`. Pass `id` = unit: harmless with a single `SL.glm`, and it keeps
the clustered standard error equal to the unit-level one.

**Matched learners** (review finding 2). `LogisticRegression` refuses fractional targets, so it
cannot be the pseudo-outcome learner. For the primary cells and the smoke gate use
`outcome_learner=QuasiBinomialGLM()` (matches the binomial `SL.glm` at the last node) and
`pseudo_learner=LinearRegression()` (matches the gaussian `SL.glm`). cleverly clips to `[0, 1]`,
and lmtp bounds at `1e-5`. The law's outcome probabilities lie in `[0.25, 0.75]`, so neither bound
binds; the smoke run asserts that no prediction reaches either bound.

Pairing details:
- runner `tests/canonical/stochastic_categorical_ltmle_runner.R`, sourcing
  `lmtp_policy_adapter.R`, with exact per-node ratios from the law tables (the categorical runner's
  `lookup_g1`/`lookup_g2` pattern) and the policy tables transcribed;
- cleverly side: `KnownCategoricalMechanism` from `categorical_longitudinal_common.py`, and the
  matched learners above;
- for the plan `mix` both designs span the same columns (`lmtp`: `W, A1, L2, A2` with factor arms;
  cleverly: `W, L2` + drop-first `A1` + drop-first `A2`), and the learners match, so the paired
  difference is an exactness witness. For `taper` cleverly stratifies node 2 on the label node
  (`A1 = high`) and `lmtp` pools over `A1`, as in the registered categorical study (mean absolute
  paired difference 0.006 to 0.015 there), read under the default margins;
- a transcription gate test (pattern of `tests/unit/test_categorical_ltmle_method_study.py`)
  compares the R and Python policy tables by label and checks that each node's allocation table
  reproduces $4q$ exactly for every history cell;
- a smoke gate before declaration: on 3 replicates, `|cleverly - lmtp_replicated| < 1e-6` for
  `mix`, and no prediction at a bound.

**Gate failure route** (review findings 2 and 3), decided now. First diagnose the failure against
learner, bound, and convergence differences, and repair those. Only if the replication identity
itself is shown false does the fallback apply: the native `lmtp` recorded-randomizer run through
the **existing** adapter, unchanged. It uses one shifted draw $A^*_t$ per unit, `mtp = FALSE`, and
the supplied exact ratio $1\{A_t = A^*_t\}/g_t$, whose zero pattern equals lmtp's own
`followed_rule`. That is Theorem 3 as stated with $\varepsilon_t$ in $L_t$. `REFERENCE_METADATA`
then names it "recorded randomizer (Theorem 3 as stated)". Revision 1's "one draw plus the $q/g$
ratio" is neither estimator (it is a consistent hybrid) and is not used.

R `ltmle` 1.3-0 is not a comparator: `abar`/`rule` take deterministic binary regimes only
(`R/ltmle.R` line 331 signature; numeric `gform` sets $g$, not $g^*$).

### 3.5 Registered study

| field | declaration |
| --- | --- |
| name / slug | "ordinary known stochastic categorical longitudinal TMLE" / `stochastic-categorical-ltmle` |
| artifacts | `tests/canonical/stochastic_categorical_ltmle/` |
| document | `docs/technical-reference/method-evidence/stochastic-categorical-longitudinal-tmle.md`, anchor `stochastic-categorical-longitudinal-tmle` |
| runner / properties | `tests/studies/canonical_stochastic_categorical_ltmle.py` / `tests/studies/stochastic_categorical_ltmle_properties.py` |
| law | the two-node three-level law of 3.1 (end of study, no censoring); policies `mix` and `taper` fixed in the law module before any run |
| scenario / estimands | `categorical_policy_end_of_study`: `ey_regimen[low]`, `ey_regimen[mix]`, `ey_regimen[taper]`, `ate_regimen[mix vs low]`, `ate_regimen[taper vs low]` |
| truth | analytic, `functional_policy` on the generating masses; constant across replicates |
| n / replicates | 2,000 / 2,000 (Monte Carlo SE of a 95 % coverage: 0.0049; of a bias: about 0.022 x SD) |
| seeds | two unused seeds, checked against the register before declaration (proposal `20261021`, resampling `2026102101`) |
| learners | outcome `QuasiBinomialGLM()`, pseudo-outcome `LinearRegression()` (3.4); mechanism exact (`KnownCategoricalMechanism`); `n_folds=1`; `learner_folds=2`, which has no effect for these single learners (stated in the record); `g_bounds` as the categorical study |
| reference | `lmtp` 1.5.4 through `lmtp_policy_adapter.R`, proportional replication with $R = 4$ (3.4); `REFERENCE_METADATA` names the replication, the allocation table and the adapter |
| margins | `Margins()` defaults, declared in the record before the run |
| publication policy | `gated` |
| modules | every `tests` module the runner and properties import, including `categorical_longitudinal_common.py`, both law modules, the R runner, `lmtp_policy_adapter.R`, the shared adapter it sources, the Dockerfile (the provenance test enforces the list); the new runner and the new adapter go in the study's `reference_sha256` |

Property cells (families reuse existing verdict machinery; names follow the categorical study):

| family | cells | pass rule (existing verdict function) |
| --- | --- | --- |
| `double_robustness` | `mix__{both_correct, outcome_correct, mechanism_correct, both_wrong}` | as categorical (`_learners`: correct outcome = cell-mean learner; wrong outcome and wrong mechanism = `DummyClassifier(strategy="prior")`, review finding 7) |
| `root_n_and_efficiency` | `mix__n_{500,2000,8000}` | as categorical |
| `root_n_rate` | `mix__{empirical_sd, reported_se}` | as categorical |
| `interval_calibration` | `mix__{correctly_specified, shrunken_se_control, noise_control}` | as categorical |
| `type_i_error` | `mix__sharp_null` (law variant: $Q$ free of both arms, so every policy mean is equal) | as categorical |
| `power` | `mix__alternative` | as categorical |
| `targeting_necessity` | `mix__{targeted, untargeted}` | as categorical |
| `policy_necessity` | `mix__{declared_policy, uniform_control}` (control fits uniform $q$ and is scored against the declared truth) | as the point-treatment `density_necessity` |
| `randomizer_projection` | `mix__{integrated, recorded_randomizer}` (recorded = cleverly rule regimen on the same sample with fresh uniform $\varepsilon$ columns drawn from the replicate seed; the Theorem 3 recorded form) | both pass the bias test; the one-sided 99 % bootstrap upper bound of `sd(integrated)/sd(recorded)` is below 1. New verdict function; unit-tested on synthetic rows |
| `crossfit_overfitting` | `cross_fitted_policy_ltmle`, `in_sample_control` (trees on the noise column, as the cross-fitted categorical study) | as categorical cross-fit |
| `survival_calibration` | `policy_risk_h2__correctly_specified` on the binary survival law with censoring and a stochastic $q(1 \mid L_t)$; truth from `functional_policy_survival` | coverage band and SE-ratio band of `interval_calibration` |
| `msm_policy` | `msm_policy__interval_calibration`: a non-saturated identity-link MSM over `low`, `mix`, `taper`; truth = the projection of the `functional_policy` values (review finding 11) | coverage band and SE-ratio band of `interval_calibration` |
| `simultaneous_coverage` | `primary_band` over the five primary estimands | RM36 shared harness (`simultaneous.py`), its declared rule |

Before declaration, add exact-law separation tests in the pattern of
`test_each_rule_mutation_has_large_exact_law_separation` for the `policy_necessity` uniform control
and for the `both_wrong` cell. Each must clear its margin on the exact law, so that a green control
is evidence and not luck (review finding 7).

Property budgets: 1,000 replicates per cell (2,000 for `type_i_error`, `power`,
`simultaneous_coverage`), matching the categorical study's declared budgets; the implementer copies
the categorical study's numbers into the record before the smoke run and does not change them after.

Red-cell route, declared in the record's commit before the run: a red primary or paired cell blocks
the merge and gets a diagnosis. A red property cell that reads as a finite-sample limit is
re-registered under `publication_policy="reporting"` with an owner row in "Red-cell owners" before
any re-run. No budget, margin, law, or learner moves after a verdict is seen.

Budget: run a disposable smoke (`--replicates 4 --n 500 --skip-properties`), time it, then
declare. Estimate: Python primary about 0.4 s per replicate per plan set; R with 4x replication and
no density-ratio classifier about 1 to 2 s per replicate; properties dominate (about 21 cells x
1,000 to 2,000 replicates). At 14 workers, about 2 to 3 hours in total. Run Python and R phases one
after the other, never beside another heavy run in another worktree (tracker rule), and never
beside the fast suite.

### 3.6 Studies that do not move

F1 changes no deterministic code path: every changed function, the MSM pass included, branches on
`plan.has_policy` (or a `None` numerator/marginal) and runs the current expressions otherwise. T16
proves it on committed rows. So no existing study regenerates. No existing reference file changes:
`lmtp_crossfit_adapter.R` and every runner keep their bytes, and the new adapter is a separate file.
Module hashes of existing studies are not gated; shared modules F1 edits
(`categorical_longitudinal_common.py` if a helper is extracted) are result-neutral for those
studies; declare them in `tests/canonical/provenance-revisions.md` only if
`test_study_provenance.py` asks.

---

## 4. Ordered checklist

### Phase A: start

- [ ] A1 Wait for X25 (and its X27 row) to merge, together with every study X25 regenerates.
      `git fetch && git merge origin/main` into `agent/beta-f1` (fast-forward expected; nothing
      committed yet).
- [ ] A2 Use the worktree venv `.venv/Scripts/python.exe`; assert `cleverly.__file__` is under the
      worktree.
- [ ] A3 Read the merged roadmap F1 and X27 sections, the verdict page row (c), RM36's
      `simultaneous.py` harness, and X25's cluster-fold changes in `sequential.py`. Check that the
      proposed seeds are unused in the register. Check how `solve_fluctuation` sizes a `carry=`
      item (2.11).
- [ ] A4 Run the fast suite once to baseline (`pytest -q -n auto --dist loadgroup`).

### Phase B: plumbing (no estimator change yet)

- [ ] B1 `regimen.py`: `Stochastic` nodes in `DynamicRegimen`, `_plan_nodes`, `_nodes`,
      `_resolve_one`, `refuse_regimen_rules` (+ `refuse_regime_densities`), `is_policy`,
      `describe_plan`, R9, policy frame builder (first-level fill), evaluator with R2-R5,
      exact-equality point-mass collapse, `Plan.policy`, `has_policy`, `intervention_density`,
      `masks`, the `_node_numerator` helper.
- [ ] B2 `data.py`: `policy_frame(time)` (history plus earlier treatment labels); no change to
      `history_frame`.
- [ ] B3 `estimator.py`: `_frozen_plans`; `plan_fingerprints` (2.2); config field
      `policy_point_mass_nodes`; `describe()`; `_REFUSED["interventions"]` text (R10).
- [ ] B4 `interventions/base.py`: R7/R8 text edits and the `Stochastic` docstring node use; update
      their pinned tests and quotes.
- [ ] B5 Tests T12 (R2-R10 part), T13. Commit.

### Phase C: estimator

- [ ] C1 `sequential.py`: `outcome_design`; policy branch of `_fit_node_regression`; R11 there and
      in `preflight_terminal_outcomes`; `prepare_node` (numerator) and `NodeInputs` fields;
      `_clever_covariate(numerator=)`; `_fluctuate_node(arms=)`; `SequentialStep` fields and
      `value`; `_carried`; `_finish_regimen_fit`; `RegimenFit.policy`, `cumulative_numerator`; R6;
      docstring corrections listed in 2.3.
- [ ] C2 Cross-fit: fold carried marginal, stitched per-arm predictions, `_pooled_targeting`.
- [ ] C3 Replace every `data.regimen_masks(plan.values)` with `plan.masks(data)` in
      `sequential.py` and `msm.py`, and the `followed_through` call in `_risk_set_hint`.
- [ ] C4 `msm.py` (2.11): policy cells in `one_pass` via `carry=`; `_raw_first`, `_cell_fit`,
      `_influence` read `step.value`; R12 in `_crossfit_msm`.
- [ ] C5 `validation/longitudinal.py`: policy shares, `node_kind`, docstring correction.
- [ ] C6 `study.py`: identification text audit (2.6).
- [ ] C7 Law module 3.1 and tests T1-T11, T14, T15, T17, T18, T19, and the R11/R12 part of T12.
      Mutation proofs (T4, T5b, T19) serially (3.3).
- [ ] C8 T16 replay witness on committed rows of every longitudinal study, the MSM study included.
      Commit.

### Phase D: comparator and study code

- [ ] D1 `lmtp_policy_adapter.R` (3.4) and the R runner with $R = 4$ replication; transcription
      gate test; register the `StudyRecord`, `REFERENCE_METADATA`, `CONFIGURATION`; property
      module, the `msm_policy` cell, and the `randomizer_projection` verdict function with its unit
      test; exact-law separation tests for `policy_necessity` and `both_wrong`; descriptions entry
      (`tests/studies/evidence/descriptions.py`).
- [ ] D2 Smoke study to a disposable output; check the 1e-6 pairing gate on `mix` and that no
      prediction reaches a bound; time it. On a gate failure follow the route in 3.4.
- [ ] D3 Declaration commit: record budgets, seeds, margins, red-cell route (3.5), and the
      reference actually used. No edits to these after this commit.

### Phase E: the run (once, last, after every input settles)

- [ ] E1 Confirm no other heavy run is active (tracker rule). Run the declared study, Python then R
      then properties, with all cores, nothing in parallel.
- [ ] E2 Verify artifacts are LF and the manifest hashes match (autocrlf trap); refresh the
      document with `python -m tests.studies.evidence.document --slug stochastic-categorical-ltmle`.

### Phase F: documentation and roadmap

- [ ] F1 New method-evidence page (generated sections + written limitations: no weights,
      clusters, competing risks, continuous outcome, or fold repeats in the study; exact-law and e2e
      evidence only for those). State the comparator correction: `lmtp` pairs through the new
      adapter and the replication, with its gate (review finding 21).
- [ ] F2 `validation-grid.md` row; `docs/technical-reference/index.md` and `evidence.md` (the
      longitudinal table row, the MSM row extended with policy cells, and the repeated-sampling
      list); the categorical-node limitation text in `evidence.md` drops "stochastic categorical
      policies".
- [ ] F3 `longitudinal-tmle.md`: new section "Known stochastic policies" (estimand, recursion,
      ratio and the denominator-only `g_bounds` with its side effect, curve, targeting, conditions
      (i)-(iii), Assumption 2, inherited conditions, MSM over policy cells, the one-hot route for a
      rule that reads a drawn arm, the X12 and X19 boundary); delete the refused row at old line
      308; update the categorical-node and dynamic-rule text that says "one label per unit"; list
      `msm=` with policy cells as supported.
- [ ] F4 `scope-and-refusals.md`: delete the "different question" row at old line 401; add R11
      under the support-refusal category; update quotes of R7/R8/R10.
- [ ] F5 `natural-extension-verdicts.md`: row (c) owner column links the shipped section; the
      sentence "Part (j) is the only part that ships now" names (c) too; conditions row (c)
      unchanged.
- [ ] F6 `user-guide/longitudinal.md`: section "Declare a stochastic policy" with the smallest
      working example and the one-hot "continue the drawn arm" route (no refusal showcase);
      `docs/api` entries for `Stochastic` (node use) and `DynamicRegimen`; numpydoc for every new or
      changed public docstring (`Stochastic` Parameters entries, `DynamicRegimen`,
      `LongitudinalConfig` field, `SequentialStep`/`RegimenFit`/`NodeInputs` fields).
- [ ] F7 `references.md`: Díaz et al. (2023) entry gains the Section 2 page 849 and Section 4 page
      850 locators if absent.
- [ ] F8 `architecture-invariants.md` (2.9), plus one sentence on MSM policy cells in the
      longitudinal MSM paragraph.
- [ ] F9 Roadmap: delete the F1 grid row and the F1 contract section (delivered rows leave);
      delete the requests-table row at old `docs/roadmap.md` line 113; rewrite every `#f1-...` link
      (grep `f1-stochastic` across `docs/` and `src/`, including the X18 table at old line 317) to
      the shipped section or the verdict page; X12 and X19 sections: one sentence each naming the
      private helpers of 2.10 and that the numerator helper must accept
      `Mechanism.treatment_observed`; X27 contract: add "policy cells" to its cross-fitted MSM scope
      and acceptance (one clause, nothing else). No X28.
- [ ] F10 `python -m tests.prose`, review each finding, `python -m tests.prose --update`, judge
      every retained finding in `tests/prose-report.md`.

### Phase G: no notebook change

Notebooks are not edited (re-execution and restamp cost; the user guide carries the example).

### Phase H: checks and handoff

- [ ] H1 `ruff format .` and `ruff check .` over the tree; mypy as configured.
- [ ] H2 Fast suite `pytest -q -n auto --dist loadgroup` (not beside a study run).
- [ ] H3 `nox -s docs` (`-W`).
- [ ] H4 PR per `docs/development/pull-requests.md`: list the new study and its regeneration
      command; state that no existing study or reference file moved and cite T16.

---

## 5. Risks and open questions, with decisions

| id | question | decision | why |
| --- | --- | --- | --- |
| Q1 | Regression at a policy node: pooled with the current arm as a column, or one stratified fit per level? | pooled (accepted by review and orchestrator) | `lmtp` parity (same design span on all-policy plans); one fit per node; a saturated learner gives the same fit either way. A main-effects GLM is additive in the arm, as lmtp is; the double-robustness cells measure it |
| Q2 | Does the policy frame include earlier treatments? | yes, as labels, first-level fill on unreachable rows; rule frames unchanged (accepted) | $H_t$ holds $\bar A_{t-1}$; evaluating $q_t$ at the observed earlier arm is evaluating it at the drawn arm in the recursion; Assumption 2 suffices. A rule that reads a drawn arm uses the one-hot route (finding 12) |
| Q3 | Point mass: collapse to a rule at resolution? | collapse on exact equality, recorded on the config; T6a bit identity, T6b machinery test (accepted) | a one-hot $q$ is the rule; T6b compares GLM only for a constant point mass |
| Q4 | `msm=` with a policy regimen | implemented in F1 on the public single-fold path (2.11); R1 deleted; X27 gains policy cells for the cross-fitted remainder | review finding 11 and the orchestrator's instruction; every step is a standard step |
| Q5 | Rows whose observed arm has $q = 0$ | drop (accepted) | generalizes the follower masks; their $R_t = 0$. The `partial` plan checks the branch; the study law uses full-support policies |
| Q6 | `g_bounds` with a ratio | denominator only, side effect documented (finding 13) | keeps the `CalcCumG` meaning |
| Q7 | Comparator | new `lmtp_policy_adapter.R`, $R = 4$ copies, matched learners, unit-level screen; fallback = native recorded randomizer through the existing adapter, only if the identity is shown false | findings 1-4 |
| Q8 | Survival evidence | one unpaired property cell, truth from `functional_policy_survival` | keeps one study |
| Q9 | Weights, clusters, competing risks without a study cell | ship with exact-law and e2e evidence and a stated limitation | categorical-study precedent; no new refusals |
| Q10 | RM36 default-band rule | include `simultaneous_coverage` | a policy fit with two or more regimens ships the default band |
| Q11 | Diagnostics at a policy node | mean policy probability per level plus `node_kind` | observed-code shares would misreport the policy |
| Q12 | Save/load of a result whose policy closes over a lambda | same behaviour as rule lambdas today | checked in an e2e test |
| R1 | Merge conflicts with X25 in `sequential.py` / `estimator.py` / `msm.py` | start after X25 merges (A1) | X25 touches the cross-fitted recursion |
| R2 | Study runtime above estimate | time the smoke, declare after timing | R cost fell with 4 copies and no ratio classifier |
| R3 | A silent level-order error between `q`, `treatment_levels`, and the R tables | label-keyed frame route, M6, transcription gate by label | permutations move numbers without changing shapes |
| R4 | `carry=` row-count contract in the stacked MSM solve | verify in A3, choose the layout in 2.11 | the solver contract is not yet read |
| R5 | An arm with policy mass and no fitted rows | R11 before any learner | finding 6 |

## Orchestrator decisions (2026-10-02)

- Q4 (first instruction): do not open X28; fold MSM over policy regimens into X27; prefer
  implementing in F1 if the reviewer finds it cheap. Second instruction (after the review): implement
  MSM over policy cells in F1 on the public single-fold path, delete R1, and extend X27's contract
  only for the cross-fitted remainder. Revision 2 follows the second instruction.
- Q1, Q2, Q3, Q5: accepted. The review confirmed them with the corrections adopted below.

## Review disposition

Every finding of `F1-plan-review.md` is adopted. None is rejected. Code checks made while
adopting: `CarryItem` is `InitialFit | tuple[InitialFit, Submodel]` (`fluctuation/iterative.py`),
so the MSM carry route exists; `fit_regimens_msm` builds `masks` from `data.regimen_masks`
(`msm.py`), so it needs `plan.masks`; `categorical_longitudinal_common._learners` uses
`DummyClassifier(strategy="prior")` for the wrong mechanism and `QuasiBinomialGLM` for the primary
outcome learners.

| finding | severity | disposition | where |
| --- | --- | --- | --- |
| 1 shared adapter refuses the run and is hash-gated | Major | adopted: new `lmtp_policy_adapter.R`, unit-level screen, no existing reference file changes | 3.4, 3.5, 3.6, D1 |
| 2 learner mismatch; LogisticRegression cannot fit pseudo-outcomes | Major | adopted: `QuasiBinomialGLM` outcome, `LinearRegression` pseudo, bound assertion, diagnose-first gate route | 3.4, 3.5, D2 |
| 3 "one draw plus $q/g$" is not Theorem 3 | Major | adopted: text corrected; fallback is the native recorded randomizer through the existing adapter | 3.4 |
| 4 four copies suffice | Minor | adopted: $R = 4$, runtime estimate reduced | 3.4, 3.5 |
| 5 exact law blind to per-arm update and loss-weight numerator | Major | adopted: T5b, M8, M9, M2 at node 1 | 3.2 |
| 6 extrapolated arm with policy mass and no fitted rows | Major | adopted: R11 with pinned test | 2.3, 2.8, T12 |
| 7 study learners, separation tests, survival truth, `learner_folds` | Minor | adopted | 3.1, 3.5 |
| 8 theory check | none | recorded (Assumption 2) | 1.2 |
| 9 M7 not a control; no partial-support plan | Medium | adopted: `partial` plan, structural assertions, new M7 (wrong numerator arm) | 3.1, 3.2 |
| 10 T6b GLM tolerance; exact-equality collapse; fingerprint under collapse | Medium | adopted | 2.2, 3.2 |
| 11 MSM over policy cells | Medium (decision) | adopted per the orchestrator: implemented, R1 deleted, R12 internal, X27 extended for the cross-fitted remainder | 2.11, 2.7, 2.8, T18, T19, `msm_policy` cell, F9 |
| 12 rules after a policy node cannot read the drawn arm | Minor | adopted: one-hot route documented and tested | 2.1, T13, F3, F6 |
| 13 denominator bound shrinks benign ratios | Minor | adopted: documented, T15 cell | 1.2, 2.4, T15, F3 |
| 14 `None` in the policy frame | Minor | adopted: first-level fill | 2.1, T13 |
| 15 `prepare_node`, `NodeInputs`, docstrings; `_consumed_prefixes` inaccuracy | Minor | adopted | 2.2, 2.3, 2.4, C1 |
| 16 name clash `Q` | Minor | adopted: `POLICY1`, `POLICY2` | 3.1 |
| 17 fingerprint drops node position | Minor | adopted: `fingerprint_array(plan.values, *plan.policy)` | 2.2, T13 |
| 18 T7 details | Minor | adopted | 3.1, T7 |
| 19 protocol shaped wrong | Minor | adopted: private helpers only | 1.5, 2.10, F9 |
| 20 T16 timing and fallback; MSM study coverage | Minor | adopted | T16, C8 |
| 21 docs and roadmap items | Minor | adopted: X28 dropped, line 113 and 317 edits, `Stochastic` docstring, comparator correction | 1.1, 2.1, F1, F9 |

## Orchestrator amendment (from X27 plan, 2026-10-03)
- X27 ships before F1 and deletes `_crossfit_msm` (fold-local path) in favour of the pooled stacked cross-fitted MSM construction. Therefore: DELETE refusal R12; F1 implements cross-fitted MSM over policy cells on X27's pooled construction; run T19 at n_folds 1 and 5. If that proves infeasible, use the fallback refusal message in X27-plan.md and record why.
- (X27 review) F1 must also carry the policy-weighted pseudo-outcome through the per-fold untargeted recursion of X27's pooled construction (policy carry in the fold recursion).
