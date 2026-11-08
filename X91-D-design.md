# X91 part D: separable effects with baseline covariates (design, rev 1)

Owner: the X91 thread (`claude/project-thread-9h4v0k`). Plan: `X91-plan.md` section 7. Source:
Stensrud, Young, Didelez, Robins and Hernán (2022), read in `X91-sources.md` section 3 (arXiv v3
numbering). This note is the PR-D design section that the plan asks for. Opus medium reviews it
before any code is written.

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

So $\psi_Y$ is (8) term by term, and $\psi_D$ is the competing-event risk under the same joint
intervention, (8) with the roles of the hazard factors exchanged. At $a_Y = a_D = a$ the
composed hazards are $\lambda_l(k \mid a)$, and both reduce to the shipped cumulative incidence
of the static arm $a$.

The separable direct effect is $\psi_Y(t; a_Y, a_D) - \psi_Y(t; a_Y', a_D)$ (the $A_Y$ arm varied
at a fixed $A_D$ arm), the separable indirect effect is $\psi_Y(t; a_Y, a_D) - \psi_Y(t; a_Y, a_D')$,
and with a binary $A$ the two sum to the total effect (Section 4).

**Conditions that no data check verifies.** $\Delta 1$ and $\Delta 2$ fail when an unmeasured
common cause of $D$ and $Y$ exists, and they are untestable unless $A_Y$ and $A_D$ are randomized
separately. The docs and the result summary say so in plain words. The estimator itself only
needs the statistical functional above.

## 2. Efficient influence curve (chain rule, natural extension)

No source gives a TMLE or an influence curve for (8). The functional is a smooth map of the
cause-specific hazards at two levels, so the curve follows from the shipped one by the chain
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
survival over the factual survival at that level, and is zero where a held full cell leaves
no factual survivor (as `_per_survivor` already handles).

**The fluctuation.** The shipped submodel adds $\sum_m \epsilon_m H^m_l(k, a, W)$ to each
softmax logit $\eta_l(k, a, W)$; its score is $\sum_l H^m_l R_k (dN_l - \lambda_l)$, the
hazard part of $D^m$. So both shipped algorithms (per-horizon Newton and the one-step walk)
solve the separable targets' score equations unchanged, once the clever covariates are
supplied. At a bounded node (`node_bounds=`) the score is the same with the fixed scale, as the
module docstring states.

**Positivity.** The separable target reads the factual hazards at both $a_Y$ and $a_D$, so it
needs positivity (6) and (7) at both levels: $g(a \mid W) G_k(a, W) S(k - 1 \mid a, W) > 0$ for
$a \in \{a_Y, a_D\}$. Weights $1/(g G)$ are the shipped bounded ones (`g_bounds=`).

## 3. Engine design

**A target family behind the four hazard readers.** `hazard.py` reads the targets through four
module functions: `scores`, `direction`, `influence` and `HazardState.levels`. Both algorithms
(`solve_per_horizon`, `walk_curve`) call only these. PR-D moves them behind a small family
interface, `HazardTargets`, with two implementations:

- `MixtureTargets`: today's code, regimens as arm mixtures $q_r(a \mid W)$. A pure refactor: the
  static path must stay bit for bit (the golden records in `tests/unit/test_survival_*` and the
  repeat goldens pin it).
- `SeparableTargets`: the separable regimens. For each regimen it builds the composed hazards
  $(\tilde\lambda_Y, \tilde\lambda_D)$ of shape `(n, T, J)` from the current state, reads
  $\tilde S$, $\tilde F$, and applies the shipped tail-sum formula of `direction` to the composed
  state with the weight $\tilde S(k-1)$ in place of $q / (g G)$. It then maps the result through
  the Jacobian of section 2 to the two levels and divides by $g\,G_k\,S(k-1)$ at each. The
  score terms read the same covariates at the observed level. No per-target covariate is
  materialised, as today.

A fit with both static and separable regimens targets them jointly: the family is the
concatenation, the one-step walk's $\Sigma$ covers every target, and each per-horizon solve covers
every target at its horizon. So one set of hazards carries the static and the separable curves,
and a one-step separable curve is monotone for the same reason a static one is (running sums of
non-negative terms reduced in one order).

**API.** A new regimen value `Separable(arms={"relapse": 1, "death": 0})`, exported from
`cleverly.longitudinal` and accepted in `regimens=` of `LTMLE(survival_model="hazard")` and of a
`TimeToEvent` study design. `arms` maps each of the two causes to the treatment level whose
component acts on it. The label reads as any regimen's: `risk_regimen[label, relapse @ t=3]` and
`risk_regimen[label, death @ t=3]`, parsed by the shared name parsers (no new parameter family).
Contrasts use the shipped `reference=` and `result.contrast`: with `reference="a0"` the fit
reports `ate_regimen[sep vs a0, relapse @ t]`, the separable direct effect when `sep` changes
only the $Y$ arm. A `Separable` whose two arms agree is resolved as the static regimen of that
arm (the reduction is exact), so its numbers equal the static fit's.

The setup summary names the decomposition in words ("risk of relapse by time 3 if treatment's
effect on relapse were that of arm 1 and its effect on death that of arm 0"), and the result
summary carries one sentence on the dismissible-component conditions.

**Support key.** A separable fit adds the regimen kind `"separable"` to the support key, so no
static row covers it. It reads experimental until the study of section 7 registers rows.

## 4. Compositions and refusals

Each row gets a test.

| composition | outcome |
| --- | --- |
| `per_horizon` and `one_step` targeting | supported by the family |
| censoring, `g_bounds=`, `node_bounds=`, `hazard_pooling="pooled"` | compose: they act on the factual hazards and the weights |
| observation weights, clusters, `repeats=`, bootstrap | compose through the shipped influence-curve plumbing |
| RMST and ratio contrasts, the curve readers, the truncation replay | compose: they read the reported curve |
| static regimens in the same fit | targeted jointly |
| more than two causes | refused: (8) is stated for one competing event; an order for three causes is a new identification |
| `eliminate=` | refused: elimination removes $D$, so no $A_D$ remains to act on |
| time-varying covariates (part E) | refused before the fit: no source gives an efficient influence curve (Stensrud et al. 2021 names it as future work) |
| `survival_model="iterated_mean"`, `SDR`, `SequentialIPW`, `SequentialGComputation`, `ParametricGFormula`, `IPSI` | refused: separable targets need the hazard factorisation; the IPW estimators (11), (12) are non-TMLE and not built |
| dynamic, stochastic, MTP or tilt arms inside `Separable` | refused: `arms` holds levels of the one baseline treatment |
| a non-held design | refused, as the hazard path refuses it today |
| the E-value, simulated confounding, generated outcomes, plasmode, SNMs | refused with the reason (the dismissible conditions, not exchangeability alone, carry identification) |
| `CausalStudy` `TimeToEvent` design | composes, through the design's `regimens=` |

## 5. Learners

No new nuisance. The hazards at every level come from the shipped `fit_hazards`, which already
fits each cause's hazard with $A$ as a covariate and predicts at every level.

## 6. Exact-law checks and controls (`tests/unit/test_separable_effects_law.py`)

On the two-cause point survival law (`tests/discrete_law_point_survival.py`, `causes=2`, a
binary or three-level held $A$), with saturated cell learners and no truncation:

- **Estimate.** The fit equals (8) computed from the law's probabilities, for every
  $(a_Y, a_D)$, both causes and every horizon, under both algorithms. The law gains a
  `functional(..., arms={cause: arm})` path that composes the node hazards in the order $D$ then
  $Y$.
- **Influence curve equals the Gateaux derivative.** The empirical influence curve equals the
  derivative of the functional along point-mass contaminations of the law (the device of
  `test_eliminated_competing_law.py`).
- **Reduction.** At $a_Y = a_D$ the curve and the estimate equal the static fit's exactly.
- **Nonzero witness.** At $a_Y \ne a_D$ the cross-arm terms ($H_D(k, a_Y)$ and the
  $-h_Y c_Y$ part of $H_D(k, a_D)$) are nonzero on the law, and the separable risk differs from
  both static risks by more than the mutation floor.
- **Mutations, each of which must fail the Gateaux check by more than the floor:** (i) swap the
  arms of the $D$ hazard; (ii) use $\lambda_Y(k \mid a_Y)$ in place of $h_Y(k \mid a_Y)$ (the
  rev 1 error of the plan); (iii) drop the $\rho(k)$ factor; (iv) cancel
  $\tilde S(k-1)/S(k-1 \mid a)$ as in the static case; (v) use the order $Y$ then $D$.
- **Monotone curve** under `one_step` in floating point, as `test_survival_monotone.py` pins it.
- **Refusal tests** for each refused row of section 4, with the text matched.
- **Bit for bit.** The static path is unchanged: the existing golden and law tests pass with no
  tolerance change.

## 7. Study `separable-effects` (Python gate; comparator none)

No package implements a separable-effects TMLE. The R comparators of (8) are the authors'
g-formula and IPW scripts with a bootstrap, which are non-TMLE; a later PR may add them as an
auxiliary comparator. The gate is the Python study.

- **Law.** The two-cause point survival law with a binary $A$ and baseline $W$, with hazards
  chosen so that the separable risks differ from both static risks by several standard errors,
  censoring present, and the truth computed exactly by (8). The dismissible conditions are not
  needed for the statistical truth; the docs say the law is built so that they hold.
- **Arms.** $\psi_Y$ and $\psi_D$ at $(1,0)$ and $(0,1)$ at three horizons, with the separable
  direct and indirect effects against the static arms, under `one_step` (primary) and
  `per_horizon`, in-sample and cross-fitted.
- **Gates.** Bias, coverage and SE calibration by the shared rules (`primary_replicates` at
  `PRIMARY_CLAUSE_SHARE`, the pooled calibration rule on an 8,000-draw pilot), with a
  shrunken-SE control and a noise control, as `eliminated-competing-events` did. Double
  robustness cells: the outcome hazard misspecified with a correct mechanism, and the converse,
  with an untargeted control to show the targeting step moves the estimate.
- **Size.** n and replicates follow the pilot under the design review (Opus) before the run,
  sized at the same rule (smallest multiple of 400 reaching the pass share).
- **Run.** A Sonnet-medium runner thread; registration in the evidence registry, the grid row and
  support rows `G49.*`.

## 8. Docs

- `docs/technical-reference/longitudinal-tmle.md`: a "Separable effects" section with the
  estimand, conditions, the curve and the refusal of part E.
- A user-guide paragraph in the survival tutorial's competing-risks section, in plain words: what
  the decomposition means, the condition that no unmeasured common cause of the two events
  exists, and one example.
- `evidence.md`, `technical-reference/index.md`, `validation-grid.md`, the method-evidence page,
  `roadmap.md` X56 (b) removed and (c) kept as refused, `references.md` Stensrud et al. (2022).
- Prose ledger and `nox -s docs` per CLAUDE.md.

## 9. Order

1. The `HazardTargets` refactor alone, with the goldens unchanged (one commit, reviewable on
   its own).
2. `SeparableTargets`, `Separable`, the law path and the exact-law tests.
3. Refusals, summaries, the design path, docs.
4. Implementation review (Opus medium), then the study design and pilot, the design review,
   the runner brief, registration and merge on green.

## 10. Open questions (recommendations)

1. **API shape.** `Separable(arms=...)` as a regimen value (recommended) or a separate
   `separable=` keyword. The regimen value keeps the labels, `reference=` and contrasts working
   with no new parameter family.
2. **Report $\psi_D$.** Recommended: the shipped hazard path reports every cause's incidence, and
   $\psi_D$ is the quantity that shows the $A_D$ component at work.
3. **Three-level $A$.** Supported by the derivation; recommended to allow it with any two levels,
   since the hazard engine already fits every level.
