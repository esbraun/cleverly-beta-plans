# X33 addendum: bounded hazards and the targeting rules on the hazard walk

Status: design, 2026-10-17. Scope set by Eric on the X33 thread card ("Everything"): node bounds on
every hazard fit, competing causes included, and the R-abc4 refusal lifted.

Sources read (research session, code only, no R run; write-up `cleverly-references/X33/answers.md`):
survtmle CRAN 1.1.1 and master f973bcab; Benkeser, Carone and Gilbert (2018), PMC5735003. The Web
Supplement with the bounded-hazard derivation was not obtained.

## 1. What survtmle does, and what this design keeps

| item | survtmle `method="hazard"` | this design |
| --- | --- | --- |
| bound shape | `l_j(t)`, `u_j(t)` per time and cause, not by covariates (`makeDataList.R:53-85`) | the same: `node_bounds` per grid time, one mapping per cause |
| scale | `s_j = min(u_j, 1 - sum_{i != j} lambda_i) - l_j`, recomputed per cause update (`hazards_fluctuate.R:66-76`) | `s_j = u_j - l_j`, fixed. A bounded node needs `sum_j u_j < 1` (R-i2), so the sum constraint never binds and each cause's loss is fixed |
| loss | quasi-binomial on `(N_j - l_j)/s_j` with offset `qlogis((lambda_j - l_j)/s_j)` | the same loss, with the fixed scale |
| update order | one fit per (level, cause), coordinate-wise, outer loop to `abs(mean IC) <= 1/n` (`tmle_hazard.R:332-366`) | the shipped joint solvers: `per_horizon` Newton and the `one_step` walk, over the summed loss |
| score | `sum H (N_j - lambda_j*) = 0`, the scale cancels | the same identity: `d/d theta` of the quasi-loss is `(N_j - lambda_j)/s_j`, and the submodel step is `s_j h_j` |

Why the fixed scale: with `s_j` depending on the other causes, a joint step moves `s_j` too, and
the path derivative of the loss is then no longer the EIF score. survtmle avoids that by updating
one cause at a time. A fixed scale keeps each cause's loss fixed, so the joint solvers of X14 apply
unchanged. The expected loss of cause `j` at node `k` is minimised at `p = (lambda_j - l_j)/s_j`,
because `E[N_j | at risk] = lambda_j`. So the summed loss is a valid loss for the hazards when every
true hazard lies in its bound. That is the model (Benkeser et al. 2018, Section 3, eq. (3)).

## 2. Parametrisation

- A node `k` is **bounded** when `node_bounds` names it (for a competing-risk fit, for every cause;
  naming some causes of a node and not others is refused, R-i3). Every other node keeps the shipped
  softmax logits, so `node_bounds=None` is bit-identical and an unnamed node is unchanged.
- At a bounded node, cause `j` holds `theta_j = logit((lambda_j - l_j)/s_j)`, clipped into
  `[logit(1 - alpha), logit(alpha)]` as the softmax logits are.
- The fluctuation adds `s_j * sum_m eps_m h^m_j(k, A, W)` to `theta_j` (per-horizon) or moves it
  along `s_j * h . d` (one-step). At an unbounded node the shipped multinomial submodel applies.
- With one cause and a bound `(0, 1)`, `theta = logit(lambda) = eta`: the bounded node equals the
  shipped node bit for bit. A test pins this.
- The loss the walk monitors is the sum over nodes of the shipped log-likelihood term at unbounded
  nodes and the quasi-binomial term at bounded nodes.

## 3. Initial hazards

The initial learner fits the shipped pseudo-hazards. At a bounded node each `lambda_j` is clipped
into `[l_j + (1 - alpha) s_j, u_j - (1 - alpha) s_j]`. The fit records the share of clipped
(unit, level) cells per bounded node and cause, as `share_bounded` in the nuisance report. survtmle
fits a bounded GLM where the learner is a GLM; its SuperLearner path ignores the bounds in the
initial fit and clips only by the offset guard. Clipping is the learner-agnostic form of that.

## 4. Refusals added

| id | trigger | type, code |
| --- | --- | --- |
| R-i2 | a bounded node of a hazard fit whose upper bounds sum to 1 or more | ValueError: `node_bounds at {t!r} has upper bounds summing to {s:g}; a hazard fit needs them below 1 so that every bounded hazard leaves room for no event` |
| R-i3 | a competing-risk hazard fit that bounds some causes of a node and not others | ValueError: `node_bounds bounds cause(s) {named} at {t!r} and not {missing}; a hazard fit bounds every cause of a node or none` |

The R-i1 checks apply as on the iterated mean. On a hazard fit the bounds are on the hazard scale,
not the iterated-mean scale. The docs say so in one table, and the summary prints the scale.

There is no root pre-check on a hazard fit: its fluctuation is joint over the nodes up to the
horizon, so no per-node mean condition decides existence. A walk that does not solve the score
reports `max_iter_reached` (per-horizon) or the walk's shipped failure, as now.

## 5. The targeting rules on the hazard walk (R-abc4 lifted)

| setting | `per_horizon` | `one_step` |
| --- | --- | --- |
| `stopping=` | the Newton loop stops by X22's rule on the per-horizon score vector, with the same `n_u` and `sd` definitions as the point fit | the walk stops by the rule on the vector of every target's score |
| `iterate="best"` | reports the Newton iterate `k >= 1` with the smallest score 2-norm | reports the walk step `k >= 1` with the smallest score 2-norm. A monotone curve needs every horizon read at one state, which holds because the walk has one state per step |
| `step_bound=` | the tmle3 constrained step along `s / ||s||`, with `step_search` as X22 defines it | refused, `invalid_declaration`: the walk's step is `step_size=` |

Reuse X22's rule functions (`stopping`, `StopContext`, the step-bound line search) rather than
copying them. A default fit (`stopping="relative"`, `iterate="last"`, `step_bound=None`) stays
bit-identical.

## 6. Evidence

- Exact tests: bounded hazards lie in their bounds after targeting; the score is solved; the J = 1
  bound (0, 1) equals the shipped fit bit for bit; an exact law with bounds holding the truth
  returns the truth.
- Witness: on a rare-event law, the bounded and unbounded fits differ by more than 1e-4.
- Mutations: drop the scale from the step; let the scale follow the other causes; skip the clip.
- Rules: each rule changes the stop on a fixture where it binds, and a default fit is unchanged.
- The `survival-node-bounds` study's hazard cells (P2, the K hazard cells) measure the bounded
  hazard fit.

## 7. Comparator notes

survtmle CRAN 1.1.1 is the comparator for the bounded paths. master f973bcab drops `-l_j` from the
scale (`hazards_fluctuate.R:67-68`), so it is not a reference. Both versions ignore a user GLM on the
bounded path (`class("glm.ftime") != "list"`), so the P2 pairing uses survtmle's default bounded GLM
formula. With `J > 1`, survtmle's stopping influence curve divides out `(1 - sum_{i != k} lambda_i)`
and its update does not, and its fixed scale differs from this design's. The P2 pairing therefore
uses `J = 1` only; the competing-risk bounded fit is Python property evidence.

## 8. Review disposition (Opus medium review, 2026-10-17). Every finding is adopted.

| finding | change |
| --- | --- |
| B1 R-i2 refuses `(0, 1)` at J = 1 | R-i2 refuses only `sum_j u_j > 1`. The alpha clip keeps `sum lambda < sum u <= 1` |
| M2 softmax-only functions | `HazardState` carries a per-node `bounded` mask and the `(l, s)` arrays. `__post_init__`, `from_hazards`, `moved`, `loglik`, `_newton.evaluate` (hazards, loss, gradient, information `sum_j (s_j h_j)^2 p_j (1 - p_j)` with no cross-cause term at a bounded node) and `direction()` (times `s_j` at a bounded node) all branch on it |
| M3 held cells | at a bounded node an empty cell is held only when `l_j = 0`. With `l_j > 0`, or a full cell, the cell is ordinary, pinned at the clip, and recorded as `bound_excludes_data`. `constant_nodes` leaves those cells out. Tests cover both |
| M4 rule contributions | the contribution of a target is its curve from `influence()`: the full curve, or its score part under weights, as X22's D4. Span is 1. The inner Newton tolerance is `min(tol, 1e-12)` under a declared rule, and the shipped `tol * 1e-2` otherwise. Only `rule_thresholds` and `rule_ratio_at` are reused |
| M5 best iterate on one_step | rank by the walk's Sigma-norm with `last_on_ties=True`, so best equals last on an accepted walk; `converged`, `failure` and the rule ratio are recomputed at the reported iterate. per_horizon ranks by the raw score 2-norm, as X22 |
| M6 step bound scope | lifting `step_bound=` on `per_horizon` is deviation 14 (Eric chose "Everything" on the card). On `one_step` the refusal reuses X22's `STEP_BOUND_ONE_STEP_REFUSAL` code `api_redirection`, with hazard wording. `step_search` minimises the mixed loss with `h` held fixed |
| m7 bit identity | the gate is `node_bounds=None` (bit-identical). The J = 1 `(0, 1)` bounded node is checked at `rtol=1e-12` with equal `n_iter` and `converged` |
| m8 clipping | kept; the share is called `share_clipped`. The iterated-mean path bounds through `pseudo_learner` on the scaled outcome, and the hazard path clips; the docs say why (the hazard learner is the shipped classifier, which has no scaled-outcome fit) |
| m9 loss monitor | named "walk loss" in the record and docs. A bounded case joins `test_hazard_survival_law.py`'s non-decreasing check |
| m10 small scale, range | warn when `s_j < 1e-4`. On a hazard fit the R-i1 range check reads `[0, 1]` and not the outcome scaler |
| m11 monotone curve | a bounded fixture joins `test_survival_monotone.py` |
| m12 docs | the docs table states that the bound is on the conditional hazard for every `(a, W)`, that validity needs the truth inside it, and that a truth on the boundary changes the tangent space |
