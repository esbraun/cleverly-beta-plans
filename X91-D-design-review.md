# Review of X91 part D design (rev 1): separable effects with baseline covariates

Reviewer: Opus medium design review. Note under review: `X91-D-design.md` rev 1. Also read:
`X91-plan.md` sections 7 and 11b, `X91-sources.md` section 3, `src/cleverly/longitudinal/hazard.py`
(the module docstring through `target_regimens`), how `estimator.py` calls the engine
(`_run_hazard`, `_refit_bound`, `_support_of`), `regimen.py:resolve_regimens`,
`_support.py:regimen_kinds`, `sequential.py:RegimenFit` (the hazard fields),
`validation/longitudinal.py` (the diagnostics reader), `CLAUDE.md`,
`docs/architecture-invariants.md`, `docs/development/method-benchmarking.md`,
`tests/unit/test_eliminated_competing_law.py`, `tests/discrete_law_point_survival.py`,
`tests/unit/test_hazard_node_bounds.py` and `tests/unit/test_hazard_survival_mutations.py`.

## Verdict: revise

The estimand, the identification and the step-3 clever covariates are correct (I re-derived
them and checked them numerically; see "Verified"). The note is not ready to implement for one
reason. The separable functional is **not** doubly robust in the shipped sense, and the shipped
softmax fluctuation also loses the partial robustness that its influence curve supports. That
changes the claims in sections 2 and 7 and the study gate (finding 1). Four major gaps also need
fixing before code: the API cannot say which cause comes first in a node, the held-cell
positivity claim is wrong, the list of readers in the refactor is incomplete, and the exact-law
plan has no check of targeting from a non-oracle start. Once those are fixed I expect a quick
re-review.

## Findings

### 1. [blocker] The separable TMLE is not doubly robust, and the softmax fluctuation is not robust to a wrong λ_Y either

Static hazard TMLE has an exact remainder of zero whenever g and G are correct, whatever the
hazards. The separable functional does not. Write R2(Q) = Φ(Q) − Φ(P0) + P0 D(Q, g0). On one
W with g and G correct, I found:

| hazards Q | R2 (ψ_Y, t = 4) |
| --- | --- |
| all correct | 0 |
| λ_Y wrong at both levels, λ_D correct at both levels | 0 (4.7e-11) |
| h_Y correct at both levels, λ_D wrong | 0 (9.6e-11) |
| λ_Y correct, λ_D wrong (so h_Y wrong) | −1.6e-3 |
| λ_D correct at a_D only, or at a_Y only | ≈ 2e-2 |
| all wrong | −6.1e-3 |
| static ψ at a = 1, all wrong (control) | 0 (1e-10) |

So the influence curve gives this robustness: consistency when (λ_Y, λ_D) are both consistent, or
when (g, G, λ_D at both levels) are, or when (g, G, h_Y at both levels) are. These are the
discrete-time counterparts of Stensrud's IPW forms (11) and (12). The design's DR cell, "outcome
hazard misspecified with a correct mechanism", has nonzero limiting bias in general, so section 7
as written would either fail its gate or certify a false claim.

The engine makes it worse. Even when λ_D starts correct, the one ε per target shared across the
softmax logits moves λ_D through the softmax denominator. A population-level targeting run (exact
law, g correct, initial λ_Y wrong, λ_D right) gives:

- the one-step estimator Φ(Q0) + P0 D: bias 0;
- the shipped softmax TMLE: bias 1.0e-3, with the score solved to 6e-14;
- a factor-wise TMLE: bias 1e-16. Here the logits are logit λ_D and logit h_Y (the node order D
  then Y), and each factor has its own ε solving its own part of the score.

With all hazards wrong, every variant is biased (about −0.02).

**Fix.** Pick one option and write it into section 2.

- (a) **Claim less.** Claim consistency and efficiency only when the cause-specific hazards are
  consistent, with the product-rate conditions. State in the technical reference that the
  estimator is not robust to hazard misspecification even with a known mechanism. Drop the
  correct-mechanism DR cell from section 7. Replace it with a hazards-wrong control that shows
  the miss, and keep the converse cell (hazards right, mechanism wrong).
- (b) **Keep the robustness.** Make `SeparableTargets` fluctuate in the sequential
  parametrization (logit λ_D, then logit h_Y among D-free), with a separate ε per factor and
  per target, so that each factor's score is solved on its own. Then claim the
  three-way robustness above, with DR cells "λ_Y wrong, g right" and "λ_D wrong with h_Y right,
  g right", plus a both-wrong control. This is no longer "the shipped fluctuation unchanged":
  the bounded-node and held-cell handling must be redone for that parametrization, and the
  note must say how the one-step walk's Σ covers two components per target.

I recommend (a) for PR-D and recording (b) as a roadmap item. Either way, section 2's sentence
"both shipped algorithms ... solve the separable targets' score equations unchanged" is true
about solving the score, but it must not be read as a robustness claim. Derive and state the
second-order remainder: products of (g, G) errors with hazard errors, plus the
(λ_D − λ_D0) × (h_Y − h_Y0) cross term and the Jacobian's curvature.

### 2. [major] A source does give an influence curve, so check the derivation against it

Section 2 says "No source gives a TMLE or an influence curve for (8)." Martinussen and Stensrud
(2023, *Biometrics* 79(1):127–139; arXiv 2008.13126) derive the nonparametric influence function
of the separable effects in continuous time and build a robust one-step estimator from it. A
later paper (Lifetime Data Analysis 30(1), 2024, doi:10.1007/s10985-023-09601-y) extends this to
an illness-death model with multiply robust, efficient estimators. Neither is discrete-time or a
TMLE, so "natural extension" still holds. But they are the theory to cite, and their robustness
statement should match finding 1.

**Fix.** Add both to `X91-sources.md` (read the robustness theorem and record its exact
conditions). Cite them in section 2 and in `references.md`. Change "no source gives an influence
curve" to "no source gives the discrete-time curve or a TMLE".

### 3. [major] The API does not say which cause comes first in a node, and that order changes the estimand

The composed hazards are asymmetric: λ̃_D = λ_D(a_D) and λ̃_Y = h_Y(a_Y)(1 − λ_D(a_D)). Swapping
the roles of the two causes gives a different number whenever a_Y ≠ a_D. Mutation (v) in the note
exists because of this. But `Separable(arms={"relapse": 1, "death": 0})` is a symmetric mapping:
nothing tells the engine that death is D (first in the node) and relapse is Y. Data coding
cannot settle it either, because `LongitudinalData` cause codes are labels, not an order. Part A's
precedent puts the prevented cause first, but separable effects prevent nothing.

**Fix.** Make the order explicit. Either add a required `first="death"` (or
`competing="death"`) field on `Separable`, or take `arms` as an ordered pair
`(("death", 0), ("relapse", 1))` and document the order. Echo it in the setup summary ("within a
time step, death is counted before relapse"). Add a test that the reversed declaration gives the
order-Y-then-D functional of the law. Section 1 should say in plain words that the order matters
mostly when time steps are coarse.

The engine's data convention does match Stensrud's otherwise. Censoring at node k is seen before
any event there (docstring and `event_indicators`), and each node is a single multinomial draw:
no event, cause 1 or cause 2. That is the observable law of (D_{k+1}, Y_{k+1}) under the order D
then Y, because D_{k+1} = 1 forces Y_{k+1} = 0, so λ_D = P(D) and h_Y = P(Y | D-free). This holds
only once the D cause is named.

### 4. [major] Positivity and held cells: the `_per_survivor` claim is false

Section 2 says S̃(k−1)/S(k−1 | a) "is zero where a held full cell leaves no factual survivor (as
`_per_survivor` already handles)". It is not. Take a full cell at level a_D, node s, where both
causes occur (λ_Y + λ_D = 1 and λ_D < 1). Then S(s | a_D) = 0, but S̃(s) = (1 − h_Y(s | a_Y))(1 −
λ_D(s | a_D)) > 0. So H_D(k, a_D) for k > s has a zero denominator and a nonzero numerator. The
functional then needs λ_D(k | a_D) at nodes where no units at level a_D are at risk.
`hazard_inputs` flags no cell there (`present` is false), so the learner's extrapolation would
enter the estimate silently.

The same happens at a_Y with a full cell where every event is D. There λ_Y(a_Y) = 0 and λ_D(a_Y) =
1, so h_Y = 0/0 and ρ has a zero denominator. Stensrud's positivity (7) conditions on
D_{k+1} = 0, so it also requires 1 − λ_D(k | a_Y, W) > 0. The note's positivity sentence reduces
(7) to g G_k S(k−1) > 0, which drops that factor.

**Fix.** Restate the positivity condition as g(a | W) G_k(a, W) S(k−1 | a, W) > 0 for both levels,
plus 1 − λ_D(k | a_Y, W) > 0, wherever S̃(k−1 | W) > 0. Add a pre-targeting refusal, or a
constant-node-style status, for a full cell at a ∈ {a_Y, a_D} at a node s < t with S̃(s) > 0, and
for λ_D(k | a_Y) = 1. Give each a refusal test. Note that the separable weight
S̃(k−1)/(g G S(k−1 | a)) can be large even when g G is not. Report it in the diagnostics (finding
5, `hazard_clever`), and say in the docs that `g_bounds=` does not bound it.

### 5. [major] The refactor misses several readers of `q` and of the mixture shape

"Both algorithms call only these four" is not accurate. Other places read `q`, a `Plan`, or the
static clever covariate's shape:

- `_clever_observed`, which builds the per-target clever covariate from `q` for the `_newton`
  fallback in `solve_per_horizon`. It must join the family, or the per-horizon fallback will
  silently fluctuate a separable target along the static covariate.
- `_score_terms`'s **score scale** `|1 − c| + (J − 1)|c|` times q/(gG). For a separable target the
  scale is the mean of Σ_l |H_l| at the observed level (both levels, different covariates), and
  it drives `relative_score`, the `tol` stop and `trace`.
- `solve_per_horizon`'s `state.levels(inputs.q, ...)` for `initial_levels`, and the
  `(R, J, 1)` shape built from `inputs.n_regimens`.
- `HazardInputs.constant_nodes(r, t)`, which flags every empty or full cell at any level the
  regimen reads. For a separable target only these cells count: λ_Y and λ_D at a_Y, λ_D at a_D,
  and full cells at both levels. An empty λ_Y cell at a_D has zero Jacobian and must not give
  the constant-node status.
- `regimen_weights` and `hazard_inputs`, which build `q` from `Plan`s. A `Separable` has no
  `Plan`.
- `target_regimens`, which writes `RegimenFit(regimen=plan.regimen, assignment=plan.values,
  policy=plan.policy, hazard_clever=q[r] * inverse, ...)`. `RegimenFit.scored_nodes`,
  `leverage` and `validation/longitudinal.py` (`fit.assignment[node.at_risk, ...]`,
  `_node_kind`) read these fields. A separable fit needs defined values: no single assignment,
  and a clever weight of S̃(k−1)/(g G S(k−1 | A)) on the rows at a_Y or a_D that differs by cause.
- `_rule_state`, which reads `influence` and `_score_terms` (fine once those go through the
  family).
- `estimator.py`: `_run_hazard` and `_refit_bound` pass `recipe.plans`. `_refit_bound` calls
  `refuse_regimen_rules(result.config.regimens)`. `regimen_kinds(plans)` reads `has_mtp`,
  `has_tilt` and `has_policy`, `describe_plan` writes the setup summary, and the ratio/mechanism
  plumbing is keyed by plan label.

**Fix.** List these in section 3. Specify a `SeparablePlan` (or equivalent) carrying the label,
the two level codes, the declared cause order, and what `RegimenFit` gets for `assignment`,
`policy` and `hazard_clever`. Put the score scale and `clever_observed` in the `HazardTargets`
interface.

### 6. [major] Prove the bit-for-bit claim with the A/B replay, not the goldens

`docs/architecture-invariants.md` ("Option defaults keep the shipped code path") requires the
shipped body unchanged on the default path, proved by `tests.canonical.replay_committed replay
--all ... compare --rtol 0`, with single-threaded BLAS. The goldens are not the gate.

**Fix.** Make step 1 of section 9 name that replay, and keep the static path's arithmetic in the
same order (for example `mixture` summed in level order, `levels` one reduction per regimen and
cause).

Also say plainly that adding a separable regimen to a fit changes that fit's static estimates
(joint walk, joint Newton), as adding any regimen does today. The sentence "its numbers equal the
static fit's" holds only for the same regimen set.

### 7. [major] The exact-law plan never tests targeting from a non-oracle start

With saturated cell learners on the exact law, the initial hazards are the truth, the score is
zero at the start, and neither algorithm moves. The "Estimate" check is then the plug-in, and
`SeparableTargets.direction` and the per-factor score never run. A `direction` that disagrees
with the score would pass all of section 6. The shipped hazard tests use two devices the note
omits: the wrong-hazard-learner witness with the exact mechanism
(`test_hazard_survival_mutations.py`, `ArmOnly`), and the loss-derivative check
(`test_hazard_node_bounds.py::check_loss_derivative`: the central difference of `walk_loss` along
`direction(c)` equals −n c·score at an unsolved state).

Finding 1 also means the shipped witness ("every targeted estimate is the truth for any initial
hazard") is **false** for separable targets.

**Fix.** Add these checks:

- (i) The loss-derivative check for `SeparableTargets`, at unbounded and bounded nodes, at both
  levels.
- (ii) An exact-mechanism, wrong-λ_Y fit whose targeted estimate is checked against the
  **computed** law limit of the chosen fluctuation. Under option 1(a) that limit is not the
  truth: compute it with a population-level targeting solve, as in this review's script. Under
  1(b) it is the truth.
- (iii) A both-hazards-wrong control that misses the truth by more than the floor.
- (iv) The `_newton` fallback path, forced on a separable target.
- (v) The reduction check run through `SeparableTargets` with a_Y = a_D directly, bypassing the
  resolve-to-static shortcut. Otherwise it tests only the shortcut.

Also add mutations for (vi) the score scale and (vii) the separable `constant_nodes` rule.

### 8. [major] The study is missing the both-wrong control, and its robustness cells must match the corrected claim

`method-benchmarking.md` requires a both-wrong control for a double-robustness claim, and the
precedent study had one (`eliminated_competing_events_properties.py`,
`outcome_wrong_competing_wrong`). That study's design test also reads each robustness cell's
exact-law limit.

**Fix.** Rewrite the robustness cells to match finding 1 and give each one its exact-law limit,
computed independently of the engine. Add the both-wrong control. Under 1(a), the hazards-right,
mechanism-wrong cell is the only positive robustness cell. Keep the shrunken-SE and noise
controls. Size the robustness cells against the bias margin at the binding confidence bound.

### 9. [minor] Parameter names

A two-cause fit names its levels `cif_regimen[label, relapse @ t=3]`, not
`risk_regimen[...]` (`estimator.py` around line 940, `datasets/survival_point.py`). Fix the
examples in section 3. Contrasts read `ate_regimen[sep vs a0, relapse @ t=3]`.

### 10. [minor] Resolution and refusal plumbing for a regimen value

`resolve_regimens` returns `Regimen | DynamicRegimen`, and `_nodes` raises `DataError` on any
other object. It has four callers (`estimator.py`, `structural.py`, `validation/refute.py`,
`regimen.py`), and many helpers iterate regimens (`declares_policy`, `declares_tilt`,
`tilt_nodes`, `refuse_regimen_rules`, `describe_plan`, `regimen_kinds`).

**Fix.** Recommend `resolve_regimens(..., allow_separable=False)`. Every other estimator then
refuses a `Separable` in one place, with one text naming LTMLE with `survival_model="hazard"`.
LTMLE passes `True`, and refuses after data load when the fit is not hazard-based or the data do
not hold exactly the two declared causes. The regimen value (open question 1) is the right
choice: it keeps labels, `reference=` and contrasts. Add refusals for:

- one cause (no competing event);
- `arms` keys that are not exactly the fit's two cause labels;
- an arm level the data do not hold;
- `LearnedRegimen` beside `Separable`;
- `with_events` and `to_long_panel` on a separable result, if those reread regimens.

### 11. [minor] The ψ_D identification needs one sentence of argument

ψ_D is not "(8) with the roles of the hazard factors exchanged". It is the D-incidence of the same
composed law. Stensrud et al. identify the Y risk. The same argument identifies the composed
joint law of (D̄, Ȳ) node by node, and so ψ_D. Say that, and drop "exchanged".

### 12. [minor] Three-level A

The algebra holds for any two levels. Say that Δ1 and Δ2 are then statements about the
components of those two levels, and that the total-effect sum holds only along the chosen pair.

### 13. [minor] Comparator labelling

The authors' g-formula and IPW scripts are a related comparator. Under "Theory and comparators"
their absence blocks nothing. If a later PR plans them, label the evidence "comparator runs
pending"; otherwise record the absence and name the independent evidence. A cheap independent
check inside the Python study would also help: Stensrud's IPW (11) with the true hazards and
mechanism, on a few cells.

### 14. [minor] Monotonicity

The claim holds only if F̃_j is built per unit as a running sum of the non-negative products
h_Y(1 − λ_D)S̃ and λ_D S̃, reduced in one order. Say so in section 3, and add a separable case to
`test_survival_monotone.py`.

## Verified

- **Step 3 clever covariates.** H_Y(k, a_Y), H_D(k, a_Y) and H_D(k, a_D) = (c_D − h_Y c_Y)
  ·S̃/(gGS) match central differences of F̃_j(t) in the raw hazards. On one W with random
  hazards, T = 4, j ∈ {Y, D} and t ∈ {1, 3, 4}, the largest error was 6e-10. The
  ∂Φ/∂λ = H·g·G·S(k−1 | a) form was checked. The reduction at a_Y = a_D holds algebraically.
- **Step 1 formula.** The at-risk probability of (k, a) given W is g G_k S(k−1) under the
  engine's convention that censoring at k comes before events at k (`event_indicators`,
  docstring). The multinomial score Σ_l ∂Φ/∂λ_l (dN_l − λ_l) is the influence function of a
  free (λ_1, …, λ_J) multinomial. g and G carry no projection term, because Φ does not depend on
  them. Correct.
- **Node order.** One cause per node, with censoring first, is Stensrud's (C, D, Y) order once D
  is named (finding 3).
- **The fluctuation solves the score equations** (question 2). The softmax submodel's ε-derivative
  is Σ_l H_l (dN_l − λ_l) for any H. At held full cells the residuals sum to zero, so the score is
  (H_Y − H_D)(dN_Y − λ_Y), the correct restricted score. Held empty cells contribute zero. At
  bounded nodes the derivative of the quasi-binomial loss is H_j (dN_j − λ_j), provided
  `SeparableTargets.direction` keeps the final `* bounds.scale` step that the shipped `direction`
  applies. So yes, it solves them, but finding 1 shows that solving them is not enough for
  robustness.
- **Robustness.** The remainder table and the population-level TMLE comparison in finding 1. The
  scripts are in the scratchpad (`dr.py`, `tmle.py`), not committed.
- **Support key.** `regimen_kinds` and `REGIMEN_KINDS` take a new `"separable"` kind easily.
- **RMST** on a competing fit sums the incidences, so for a separable regimen it reads 1 − S̃.
  That is meaningful and composes. `curve()` and `ratio()` are already refused on competing fits.

## Re-review (rev 2)

Reviewed `X91-D-design.md` rev 2 (commit 98badcf) against findings 1 to 14, and re-ran the
population-level scripts with a factor-wise TMLE written to match section 3a (`factor.py` in the
reviewer's scratchpad, not committed).

### Verdict: approve with changes

Option (b) as designed gives the three-way robustness, and its clever covariates and risk sets
are right. Rev 1's findings are answered, apart from the stale text in R5. Two new major points
need fixing in the note before code: the initial hazards must be fitted in the declared order
(R1), and the exact-law controls can pass for the wrong reason because the targets saturate the
law's cells (R2). Neither needs another full review. The coordinator can check the fixes against
this list.

### What I verified

1. **Robustness (question 1).** I ran a population-level factor-wise TMLE with logit λ_D and
   logit h_Y, one coefficient per factor per target, solved to a score below 1e-16. The law had
   one W, T = 4, g = (0.4, 0.6), a known censoring retention G_k, and was run with one, two,
   three and four targets.

   | start | targeted bias | plug-in bias |
   | --- | --- | --- |
   | λ_D right, λ_Y wrong | ≤ 1e-16 | up to 1.3e-1 |
   | λ_D wrong, h_Y right | ≤ 3e-16 | up to 7.6e-2 |
   | both wrong, one target | 2.7e-3 | |
   | both wrong, two or three targets | 2e-3 to 1e-2 | |

   So section 2a's claim holds for the construction in 3a. The softmax TMLE in the same
   setting had a bias of 1.0e-3 (rev 1 review).

2. **Factor clever covariates and risk sets (question 2).** The formulas in 3a are right.
   - In factor coordinates, ∂Φ/∂λ_D at fixed h_Y is ∂Φ/∂λ_D − h_Y ∂Φ/∂λ_Y, and ∂Φ/∂h_Y is
     (1 − λ_D) ∂Φ/∂λ_Y. So H^f_Y = H_Y (raw) and H^f_D = H_D − h_Y H_Y (raw), level by level.
   - The two factor scores add up to the raw hazard score exactly. With dN_D dN_Y = 0,
     H^f_D(dN_D − λ_D) + H^f_Y(1 − dN_D)(dN_Y − h_Y) = H_D(dN_D − λ_D) + H_Y(dN_Y − λ_Y).
   - Risk sets: R_k for the D factor, and R_k(1 − dN_D(k)) for the Y factor. The Y factor's
     at-risk probability is g G_k S(k−1)(1 − λ_D(k)). Both are right.
   - One fact the note should state: when a_Y ≠ a_D, **H^f_D is zero at a_Y and H^f_Y is
     zero at a_D** (checked numerically, below 4e-17). Φ reads only h_Y(·|a_Y) and λ_D(·|a_D),
     so the factor covariates collapse to one per level:

     H^f_Y(k, a_Y) = S̃(k−1)(1 − λ_D(k|a_D)) c_Y(k) / (g G_k S(k−1|a_Y)(1 − λ_D(k|a_Y)))

     H^f_D(k, a_D) = S̃(k−1)(c_D(k) − h_Y(k|a_Y) c_Y(k)) / (g G_k S(k−1|a_D))

     At equal levels both apply at the one level.
   - Write these into 3a instead of "two covariates at each level". They also say that a
     separable target never fluctuates λ_D(·|a_Y) or h_Y(·|a_D). Those enter only through
     S(k−1|a), the Y-factor risk set and ρ.

3. **The shipped path.** No shipped hazard code changes, so the A/B replay is bit for bit by
   construction (finding 6 closed). The positivity restatement and its refusals answer
   finding 4, but see R5. `first=` answers finding 3. The names, the plumbing through
   `resolve_regimens(allow_separable=)`, the ψ_D sentence, three-level A, the comparator label
   and monotonicity answer findings 9 to 14.

### Findings on rev 2

**R1. [major] `fit_hazards` fits the factors in cause-code order, not in the declared order.**
`fit_hazards` (and `_fit_pooled_hazards`) is already sequential. Cause j regresses on the rows at
risk with no event of an earlier cause, ρ_j, and λ_j = ρ_j(1 − Σ_{i<j} λ_i). On the point law
relapse is code 1, so the learners fit ρ_relapse = λ_relapse and ρ_death = λ_death/(1 −
λ_relapse). That is the factorization for the order relapse then death.

With `first="death"`, a wrong relapse learner and a right death learner leave **both** λ_D and
h_Y wrong. Section 2a's robustness is then lost in the very cells the study registers, and "λ_D
wrong with h_Y right" cannot be produced by swapping one learner.

**Fix.** In a fit that holds a `Separable`, fit the causes in the declared order: the `first`
cause first, so ρ_first = λ_D and ρ_second = h_Y. Fill β_D and β_Y straight from the two ρ, not
by converting the cause-specific hazards. Every `Separable` in one fit must then declare the same
`first`; refuse a mix, or the fit needs two hazard fits. Section 5 should say this. Also state
how one factor's learner is made wrong in the tests and the study: a per-cause learner mapping if
LTMLE has one, otherwise a test-only learner that is wrong only on the second factor's fit rows.

**R2. [major] Saturation: the robustness witnesses and the both-wrong control can hit the truth for the wrong reason.**
The update for each factor and level is Σ_m ε_m H^m, with one ε per target. When the number of
targets reading a factor at a level reaches the number of (W, k) cells of that factor, and the
covariates have full rank, solving the factor's score equations **forces the factor to the
truth**, whatever the start. In my run, four targets on four nodes made the both-wrong start
exact (bias ≤ 1e-16). One to three targets left it biased.

The point law has 2 W × 3 nodes = 6 cells per factor and level. A fit with both causes, three
horizons and a static arm at the same level has at least 6 targets per factor. So, on that law:
- the both-wrong control of section 6 may not miss;
- the λ_Y-wrong witness may pass by saturation, not by robustness;
- the shared-coefficient mutation may not fail either.

The same risk applies to any discrete-W study law.

**Fix.** Fit the robustness witnesses, the controls and the mutation with `horizons=` restricted
(for example, the last horizon only) and a single `Separable`, so that the targets reading each
factor and level are fewer than its cells. Add an assertion in the test that the stacked factor
covariates have rank below the cell count. Use a law with more W cells than targets for the study's
robustness cells, or say why its W is continuous enough.

**R3. [major] `HazardFit` records M targets but would carry 2M scores.**
`HazardFit.targets` is documented as "every target, in score order", and `relative_score`
pairs `score` with `score_scale`. Section 3a puts 2M scores in it. The reports and tests that
pair `targets` with `score` will misalign.

**Fix.** Either record 2M targets as `(label, cause, horizon, factor)`, with the factor in a new
field or a new `SeparableFit` record, or keep M combined scores in `score` and put the factor
split in new fields (`score_factor`, `sigma` of length 2M). Pick one and say which.

**R4. [minor] The `RegimenFit` fields are nearly enough (question 3).**
`validation/longitudinal.py` and `RegimenFit` read these fields. Here is what each needs:
- `regimen.label`, read by the diagnostics and by `_project_fits`. The note never says what
  `regimen=` holds. Give it the `SeparablePlan`. `_node_kind` uses `hasattr`, so a plan without
  `is_mtp`, `is_tilt` or `is_rule` reads `"label"`, which is fine.
- `cumulative` and `cumulative_unbounded`: the observed level's g G_k, as `target_regimens`
  passes today, for `share_truncated`.
- `obs_weights`, `steps=()`, and `hazard.converged`.
- `assignment[node.at_risk, t]`: read only on rows where `hazard_clever` is nonzero. On a
  categorical treatment the diagnostics show the shares of a_Y and a_D among the followers.
  That is acceptable but must be documented, because the column otherwise means "the arm the
  regimen assigns". Say what the other rows hold; any level code works.
- `hazard_clever`: "the larger of the two causes' factors" is ambiguous. Define it as the
  separable weight S̃(k−1)/(g G_k S(k−1|A)) on the rows at risk with A ∈ {a_Y, a_D} and
  S̃(k−1) > 0, and zero elsewhere. `scored_nodes`, `leverage`, `max_weight` and `effective_n`
  then read a weight, as they do today.
- `hazard_constant_nodes` as given.

With those spelled out, the fields are enough.

**R5. [minor] Section 2 still carries rev 1 text that contradicts 3a and section 4.**
- "is zero where a held full cell leaves no factual survivor (as `_per_survivor` already
  handles)" is the claim finding 4 refuted. It also contradicts the positivity paragraph below
  it.
- The paragraph "**The fluctuation.** ... both shipped algorithms ... solve the separable
  targets' score equations unchanged ... At a bounded node ..." describes option (a) and
  `node_bounds=`, which 3a refuses.

Move both to 3b, or delete them.

**R6. [minor] Held cells in factor coordinates are not defined.**
Section 3a gives the logits but not the held cells. Define them per factor and level:
- β_D = −∞ for an empty D cell;
- β_D = +∞ for a D cell where every event is D (refused at a_Y; at a_D it zeroes S̃ after it,
  which is fine);
- β_Y = −∞ for an empty Y cell among the D-free;
- β_Y = +∞ for a full Y cell (h_Y = 1).

None of these may move under the fluctuation. Also write the clip of β_Y as h_Y ≤ α. The
positivity refusal for a full cell at a_D with S̃ > 0 after it can be scoped to the horizons after
that node, with a statement of which horizons were dropped, instead of refusing the whole fit.
Late full cells are common in finite samples.

**R7. [minor] Section 4 gaps.**
- **The default `targeting` is `"iterative"`**, so every separable fit with default settings
  hits the per-horizon refusal. Make it an `API_REDIRECTION` whose text says
  "set targeting='one_step'", or default to one-step when a `Separable` is present. The
  explicit refusal is the safer of the two.
- **Missing rows:** `stopping=` other than `"relative"`, and `iterate="best"`. Each either needs
  a factor-wise `_rule_state` and `BestIterate`, or a refusal. Also add `isotonic=True` (a no-op
  on a one-step curve; say so), `step_size=` and `max_iter=` (compose), and a declared or known
  treatment mechanism.
- **Policies and rules beside a `Separable`.** "Static arms as `Separable` with equal levels"
  says nothing about a stochastic policy or a known rule in the same fit. Either target them as
  q-mixtures in the factor engine (mixtures of F_j(t|a), whose factor covariates follow the same
  chain rule) or refuse them, with a test.
- **Truncation replay.** `_refit_bound` calls `_run_hazard`. Name the dispatch to
  `target_separable` when the recipe holds a `SeparablePlan`, and test that the replay matches
  the fit.

**R8. [minor] Section 7: static arms in a separable fit use a new estimator.**
Every regimen of a separable fit goes through the factor engine. So the static arms in such a fit
are estimated by a different TMLE (different submodel and Σ) from the shipped hazard path, and
the shipped static evidence does not cover them. The support key already separates them. The study
should gate the static levels it reports (bias and coverage at a0 and a1), not only the separable
levels and the contrasts. The "reduction through the module" identity in section 6 holds at the
oracle start only. Say so, since from a non-oracle start the factor engine's static estimate
differs from the shipped one's.

**R9. [minor] The score scale.**
The scale "mean of |H_D| + |H_Y| at the observed level over the rows at risk" should take
|H^f_Y| over the Y factor's rows (at risk and D-free) and |H^f_D| over the rows at risk, to match
each factor's score.

### Not changed by rev 2

The influence curve of section 2 and the step-1 argument remain verified, as in the first
review. Rev 2's section 2a statement of the remainder is consistent with the numbers above.
