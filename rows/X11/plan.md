# X11 parts (j3), (k2), (f3): plan (rev 2)

Rev 2 adopts every finding of `plan-review.md` (1 blocker, 6 major, 9 minor, 2 nit); section 9
maps each finding to its fix.

Row 63. Roadmap X11 in cleverly-tmle `docs/roadmap.md` ("X11. Learned-policy follow-ups", the
parts table and the table after the omitted-variable paragraph). Base: cleverly-tmle main
`709e220`. Code anchors are `file:line` at that commit. Part (b2) stays blocked and is not
touched.

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| van der Laan and Luedtke (2015), *J. Causal Inference* 3(1):61-95 ("JCI") | Sec 6 Thm 5; Sec 7 and App B, Thm 6, Cor 3; Sec 7.2 last paragraph; Lemma 1, moment condition (6), Table 1 | the in-sample TMLE of the full-sample rule's value (Donsker); the CV-TMLE of the fold-average value; the CV-TMLE as an estimator of the optimal value $\Psi_{d_0}$ when $d_1 = d_0$, the law is non-exceptional (5) and the fold-average regret $(1/J)\sum_j R_2 = o_P(n^{-1/2})$; Lemma 1 bounds the regret of any rule estimate by the margin and the $L^2$ rate of the blip |
| Luedtke and van der Laan (2016), *Ann. Statist.* 44(2), with the 2021 correction | Sec 5.1 warning; Thm 8 (margin) | no claim at an exceptional law; the margin condition bounds the regret |
| Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis, "Long story short" (the omitted-variable bound the library ships) | as cited by `docs/technical-reference/validation-methods.md` ("Omitted-variable bounds") | the bound $\lvert\theta_s - \theta\rvert^2 \le \rho^2 C_Y^2 C_D^2\,\sigma^2\nu^2$ for one linear functional with representer $\alpha$ |

These were read first-hand for X11 wave 2 (archived `reviews/x11/X11-source-reads.md`, plans
commit `329f5d8`, read 2026-10-30 by the local research session). No new paper is needed: every
step below is a composition of a shipped claim with the regret decomposition JCI Sec 7.2 already
uses, or an elementary inequality. If a reviewer finds a step that needs a new source, it goes to
the local research thread before implementation.

## 1. Scope

Three parts in three PRs, in this order.

**PR 1, parts (j3) and (k2). No study.**

- (j3) A study estimand for the learned rule at a level of the intermediate. Spelling:
  `LearnedRuleValue(rule=..., intermediate=z)` with a new keyword field
  `intermediate: float | None = None`, `z` in `{0.0, 1.0}` as for `ControlledDirectEffect`. A
  design with `PointTreatment(intermediate=...)` requires it; a design without one refuses it
  (`INVALID_DECLARATION`). The method layer runs the shipped engine fit of part (j)
  (`TMLE(learned_rule=LearnedRule()).fit(..., intermediate=...)`) and picks the level's result.
  The estimand's `definition` names the level. No statistical claim is added: the fit and its
  support key are the engine's, so the T47 row covers it by construction. The identified
  record must say what the engine's level fit assumes: `_point_functional` sets
  `functional.intermediate` from the estimand's field (today only `ControlledDirectEffect` does,
  `study.py:4147-4149`), so `_point_identification` (`study.py:3709-3806`) binds consistency in
  $Z$, no unmeasured confounding of $Z$ and positivity at $z$ for the learned-rule targets too
  (the positivity-at-$z$ sentence today sits inside the two-arm positivity branch,
  `study.py:3796-3804`, and needs its own branch for the learned-rule records). C6 of
  `_LEARNED_RULE_ID` (`targets/builtin.py:205-208`) stops saying "no ... intermediate variable"
  and says what holds at a level. Rule learners with
  `intermediate` keep the (j2) refusal; `OptimalRuleValue(intermediate=z)` arrives in PR 2.
  Why this spelling: `ControlledDirectEffect` is a contrast of two arms at a fixed level, and
  wrapping a value of a learned rule in it would name a mean as a direct effect. A field on the
  estimand matches how `PointTreatment(intermediate=)` already declares the column, and
  `OptimalRuleValue` takes the same field in PR 2.
- (k2) Estimated observation weights on a learned-rule fit. The refusal at
  `src/cleverly/interventions/learned.py:2253` goes. The fit takes the library's one reading of
  `weights_estimated=True` (`src/cleverly/data/weighting.py:206-246`): the
  estimand is $\Psi(P_{\hat w})$ on the tilt the supplied weights define, the interval
  conditions on the weights, and no number changes. This is what the shipped TMLE, the regime
  mean and the fixed rule (`Rule(..., rule_kind="known")`) already do with estimated weights.
  The support key's weighting axis reads `"estimated"` (`src/cleverly/_support.py:485-488`),
  which no row covers anywhere in the library, so the fit reads experimental and the summary
  names the conditioning, as every other estimated-weight fit does. C6 of `_LEARNED_RULE_ID`
  ("known, fixed and bounded observation weights") gains the estimated-weight reading: the
  target is the value on the tilt the supplied weights define, and the interval conditions on
  them.
  A variance that credits the estimation of the weights against the population target needs
  the weight model, which the package never sees; the two-phase efficient influence function in
  `weighting.py:212-230` is the job of X7 (two-phase sampling). So (k2) delivers the conditional
  reading and points to X7 for the full-population variance; it does not open a new item.

**PR 2, part (f3) compositions, with one registered study.** `estimands=["ey_optimal_rule"]`
(and `OptimalRuleValue`) admits:

1. `weights=` (known weights). Target: the optimal value of the weighted population,
   $\Psi^w_{d_0^w}(P_w) = \max_d E_{P_w}\bar Q_w(d(W), W)$, $d_0^w = \arg\max_a \bar Q_w(a, \cdot)$,
   $dP_w = w\,dP/E[w]$. With estimated weights (after PR 1) the same target on the tilt
   $\hat w$, conditional reading, experimental.
2. `strata=` (baseline strata, `S = s(W)`). Target per stratum:
   $\Psi_{d_0}(P_0 \mid S = s) = E_0[\bar Q_0(d_0(W), W) \mid S = s]$, and the marginal value.
   Because $S$ is a function of $W$, $d_0$ restricted to the stratum is the stratum's optimal
   rule, so one learned rule per fold serves every stratum, as the shipped learned-rule strata
   fit does (X28 fold-evaluated stratum construction).
3. Known regimes beside it: `interventions=` and `reference=`. Targets:
   $\Psi_{d_0} - \Psi_{d_k}$ for each known regime $d_k$ (and its value
   `ey_known_regime[...]`, a fixed-rule value that needs no new claim). The parameter name of
   the contrast is new: `ate_optimal_rule[<known regime>]`, so that it never reads as the
   learned-rule contrast `ate_learned_rule`. Spelling: `estimands=["ey_optimal_rule"]` with
   `interventions=` reports `ey_optimal_rule`, `ey_known_regime[...]` and
   `ate_optimal_rule[...]`, as `estimands=None` with `interventions=` reports the three
   learned-rule names today; the caller may also list `ate_optimal_rule` or `ey_known_regime`
   explicitly beside `ey_optimal_rule`. `ate_learned_rule` or `ey_learned_rule` beside
   `ey_optimal_rule` stays a declaration refusal (one fit reports one of the two targets).
   This composition runs on the engine only: the method layer has no comparison spelling for a
   learned rule beside known regimes (`docs/user-guide/estimands.md:390-392`), and none is
   added. `_OPTIMAL_REMEDY` (`learned.py:2094-2097`) is rewritten to the admitted settings.
   `ate_optimal_rule` joins `CONTRAST_TARGETS` (`learned.py:1841`), so the default band skips
   it and `simultaneous_bands()` refuses it with the (c2) text
   (`inference/multiplier.py:234-246`, `:998-1015`); `ey_optimal_rule` and `ate_optimal_rule`
   join `FOLD_EVALUATED_STRATA_TARGETS` (`estimators/_strata.py:436-447`) and the target names
   in `_typing.py:105-116`.
4. `cross_fit=False`. Target $\Psi_{d_0}$, estimated by the in-sample TMLE of the
   full-sample rule's value (shipped part (a), JCI Thm 5).
5. `intermediate=`. Target per level $z$:
   $\Psi^z_{d_0^z} = E_0\bar Q_0(d_0^z(W), z, W)$ with $d_0^z(w) = \arg\max_a \bar Q_0(a, z, w)$,
   the best treatment with $Z$ held at $z$. Also `OptimalRuleValue(intermediate=z)` on the
   method layer (PR 1's field).

Compositions among the five follow the learned-rule fit's own refusal table: what that fit
refuses with the same setting stays refused for the optimal value with the same text (for
example strata with `id=` keeps X28). Support: each gated cell of the new study is direct
evidence for its own exact key (family `P12`, the composition's axes and `known_mechanism`), so
its T row does not rest on a sibling learned-rule row. Every composition no cell measures
(estimated $g$ with any of the five, a rule learner, the stacked report, clusters, two of the
five together, more than two arms) matches no row and reads experimental.

**PR 3, part (f3) sensitivity analyses. No study.**

6. The omitted-variable bound of an optimal-value fit, wherever the learned-rule bound ships
   today (rows, known weights, clusters, fold targeting, in sample, fold-evaluated report, two
   arms, no strata, no intermediate, no known regimes). Compositions that the learned-rule bound
   refuses with (n2) keep (n2) for the optimal value too, with the same reason. Construction in
   section 2.6.
7. `simulated_confounding` of an optimal-value fit: every cell refits the learned-rule
   estimator with the declared `LearnedRule` (not the frozen rules) on the fit's own folds and
   seed, with a declared known mechanism rebuilt for the flipped treatment as the shipped
   replay rebuilds it, so each cell's estimate is the optimal value of the perturbed law, and
   confounding moves the rules. Admitted: rows, known weights, clusters, fold targeting, the
   in-sample fit, known or estimated $g$, two arms and more, `repeats` above 1 (one relearning
   refit per stored split, since relearning needs no single rule per row). Refused with their
   own reason, each pinned by a test: beside known regimes (the replay would need the known
   regimes rebuilt beside a relearned rule, and the shipped replay validates one regime name),
   with strata and with an intermediate (the shipped replay refuses those axes for every fit,
   `simulated_confounding.py:1782-1785`). The optimal-value replay branches before
   `validate_learned_rule_replay`, and `LEARNED_RULE_TARGETS` (which routes to the frozen
   replay) does not gain `ey_optimal_rule`. Section 2.7.

**Out of scope.** (b2), (c2), (d2), (f2b), (i2), (j2), (j4), (n2) and the online estimator.
More than two arms with the optimal value keeps its present status (admitted, experimental).

**Refusals that remain, with text** (implementation copies these into `_gap(...)` calls):

- Optimal value with a rule learner and `intermediate=`: the (j2) refusal fires first, unchanged.
- Optimal value with strata and `id=`: the X28 refusal, unchanged.
- Omitted-variable bound of an optimal-value fit with strata, under the stacked report, over
  more than two arms, with an intermediate or beside known regimes: "the omitted-variable bound
  of the value of the optimal rule {with ...} is not built. Its lower limit is the bound of the
  learned-rule value with the same setting, which is not built for the reason below, and its
  upper limit adds the bound over every rule (X11 (n2) in docs/roadmap.md)." followed by the
  learned-rule (n2) reason for that setting.
- `simulated_confounding` of an optimal-value fit beside known regimes: "simulated_confounding
  of the value of the optimal rule beside known regimes (interventions=) is not built. Each cell
  relearns the rule, and the replay would also rebuild every known regime and its contrast with
  the relearned rule on the perturbed table, which no witness checks (X11 (f3) in
  docs/roadmap.md)." With strata or an intermediate: the shipped axis refusals.
- The optimal-value in-sample bound refuses its limits (one-sided confidence limits), unlike the
  learned-rule in-sample bound, which publishes them (`validation-methods.md:1060-1068`): the
  upper side needs a curve for $\hat\nu^2_{\sup}$, whose max functional is not differentiable
  at ties of $g$.

## 2. Theory

Common notation: $\hat\psi$ the shipped estimator of the learned-rule value (fold-average
$\tilde\psi_{0n} = V^{-1}\sum_v \Psi_{d_{nv}}(P_0)$, or $\Psi_{d_n}(P_0)$ in sample). For every
composition,

$$\hat\psi - \Psi_{\rm opt} = (\hat\psi - \tilde\psi_{0n}) + (\tilde\psi_{0n} - \Psi_{\rm opt}).$$

The first term is the learned-rule claim with that setting: asymptotically linear with the
fixed-rule influence curve at the limit rule, by JCI Thm 6 and Cor 3 (cross-fitted) or Thm 5 (in
sample), applied under the setting's law (the tilt $P_w$, the stratum, the level $z$). It does
not rest on a sibling study row; the new study measures each gated composition directly. The
second is minus the regret, at most 0, and $o_P(n^{-1/2})$ under the margin and rate conditions
of JCI Lemma 1 and Table 1, which hold for any rule estimate (fold or full-sample) and involve
neither $g$ nor the fold structure. The plan does not restate Lemma 1's exponent, whose norm the
archived reads do not record; the study laws avoid needing it: with a correctly specified
parametric outcome model the blip error is $O_P(n^{-1/2})$ uniformly in $w$, and with margin
exponent 1 the regret is $O_P(1/n)$, as T46 measured (mean 0.00138 at n = 2,000). The contract
text quotes Lemma 1 at the locator only, and the docs claim nothing about other rates. So the optimal
value inherits the learned-rule interval exactly where the regret term is negligible, and the
point is the learned-rule point. This is the argument JCI Sec 7.2 states for the CV-TMLE; each
composition below names what changes.

**Linear-remainder check.** No composition fits a reduced regression on an estimated index. The
learned-rule remainder is the shipped double-robust product remainder of the fixed-rule TMLE,
plus the regret, which is second order in the blip error by Lemma 1 (quadratic under margin
exponent 1). Not of the linear-remainder form.

### 2.1 Weights

Known weights define a law $P_w$. The shipped weighted learned-rule claim (row of the
`learned-rule-compositions` study, `weighted` cell) is the first term under $P_w$. The rule is
learned by weighted loss, so its limit is $d_0^w$, the optimum under $P_w$; Lemma 1 holds under
$P_w$ with $L^2(P_w)$ rates. The target is $\Psi^w_{d_0^w}(P_w)$. When the weight depends on $W$
only, $\bar Q_w = \bar Q_0$ and $d_0^w = d_0$, but the value still differs from $\Psi_{d_0}(P_0)$;
when the weight depends on $Y$ or $A$, $d_0^w$ can differ from $d_0$. The summary says which
population and which optimum. Which weights move the optimum: a weight in $A$ alone leaves
$\bar Q_w = \bar Q_0$; a weight in $(W, Y)$ with a binary $Y$ maps $\bar Q_0$ by the same
increasing map in both arms and keeps the blip's sign; the optimum moves with a weight that
depends jointly on $A$ and $Y$ (or a non-binary $Y$), for example $1 + c\,AY$. Estimated weights: same algebra on $P_{\hat w}$, conditional
reading (PR 1), experimental.

### 2.2 Strata

$S = s(W)$, so for any rule $d$, $\Psi_{d_0}(P_0 \mid S = s) \ge \Psi_d(P_0 \mid S = s)$ and the
stratum regret satisfies $R_s \le R / P(S = s)$. The first term is the shipped fold-evaluated
stratum learned-rule claim (`learned-rule-strata` study). The marginal value is the shipped share
mixture, whose target becomes $\Psi_{d_0}$. Margin per stratum: the blip's density at 0 within the
stratum; a stratum with no units near the boundary has zero regret eventually.

### 2.3 Known regimes

Contrast estimator: the shipped learned-rule contrast (difference of curves, T44). Target
$\Psi_{d_0} - \Psi_{d_k}$; error = learned contrast error minus regret. The known regime's value
carries no regret. Nothing else changes; the T44 joint-normality step is reused.

### 2.4 In sample

JCI Thm 5 gives $\hat\psi - \Psi_{d_n} = (P_n - P_0)D^*(d_1) + o_P(n^{-1/2})$ under Donsker
(C5a). Lemma 1 applies to $d_n$ trained on all rows: regret $o_P(n^{-1/2})$ under its margin and
rate conditions (with the parametric learner of the study, $O_P(1/n)$). The in-sample fit's
optimistic lean (T43: +0.16 to +0.21 error SDs at n = 2,000) and the regret (negative) act in
opposite directions; the study reads both columns. An adaptive learner keeps the shipped
in-sample warning and experimental status.

### 2.5 Intermediate

Per level: the shipped part (j) fit learns $d^z_{nv}$ from $\bar Q_{nv}(a, z, w)$ with clever
covariate $1\{A = d^z\}1\{Z = z\}/(g\,q)$. Its limit is $d_0^z$ when the outcome regression is
consistent. Target $\Psi^z_{d_0^z}$; regret per level, margin of the level's blip
$\bar Q_0(1, z, w) - \bar Q_0(0, z, w)$ at 0. Positivity at $z$ as shipped.

### 2.6 Omitted-variable bound of the optimal value

Short (observed) and long (with the omitted confounder) values of a regime $\pi$ measurable in
$W$, deterministic or stochastic: $\tilde\Psi_\pi$, $\Psi_\pi$. Its representer is
$\alpha_\pi = \pi(A \mid W)/g(A \mid W)$ and $\nu_\pi^2 = E[\alpha_\pi^2]$. The shipped bound for
one regime is $\lvert\tilde\Psi_\pi - \Psi_\pi\rvert \le B_u(\pi) = \lvert\rho\rvert C_Y C_D\,
\sigma\,\nu_\pi$, $\sigma^2 = E(Y - \bar Q(A, W))^2$, where the shipped $c_D$ is the share of the
second moment of that regime's representer that only the confounder adds
(`validation-methods.md:1012-1014`, `:1144`), so the parameters belong to one representer.

**Reading of the parameters.** For the optimal value the user's $(\rho, c_Y, c_D)$ are upper
bounds that hold uniformly over every regime measurable in $W$, deterministic or stochastic.
A bound for every deterministic rule does not bound a stochastic regime, because
$E\sum_a \pi^2/g_L$ is quadratic in $\pi$ (review finding 4: two cells, every deterministic rule
has gain 0.5, a mixed regime 0.667), and the lower side below reads the stochastic fold
average. The docstring, the summary and `validation-methods.md` state this reading, and the
robustness value of each side is the smallest such uniform strength that moves that side to the
null value.

Let $\theta_s = \max_\pi \tilde\Psi_\pi$ (the deterministic optimum is a maximizer) and
$\theta = \max_\pi \Psi_\pi$.

- Lower: $\theta \ge \Psi_{\bar d} \ge \tilde\Psi_{\bar d} - B_u(\bar d)$ for the stochastic
  regime $\bar d = V^{-1}\sum_v 1\{a = d_v(w)\}$ that averages the fold rules. $\tilde\Psi_{\bar
  d}$ is the learned-rule target ($= \theta_s -$ regret), which $\hat\psi$ estimates, and
  $B_u(\bar d)$ is the shipped learned-rule point bound (combined representer). So the lower
  limit is the shipped learned-rule lower point bound, and it holds with no regret condition.
- Upper: $\theta = \Psi_{d_L} \le \tilde\Psi_{d_L} + B_u(d_L) \le \theta_s + \sup_\pi B_u(\pi)$,
  with $d_L$ the long-optimal rule, unknown. $\nu_\pi^2 = E\sum_a \pi(a \mid W)^2/g(a \mid W)$ is
  convex in $\pi$ and maximized at a vertex, so $\sup_\pi \nu_\pi^2 = E[\max_a 1/g(a \mid W)]$
  over all regimes. $B_{\sup} = \lvert\rho\rvert C_Y C_D\,\sigma\,\nu_{\sup}$, and
  $\theta_s = \hat\psi +$ regret, the regret negligible under the fit's own conditions (the
  same condition the point estimate needs).

The point bound is $[\hat\psi - B_u(\bar d), \hat\psi + B_{\sup}]$, asymmetric. Estimation:
$\hat\nu^2_{\sup} = \sum_i w_i \max_a 1/g_n(a \mid W_i) / \sum_i w_i$ with the known $g$ when
supplied; under weights $g$ is the weighted-population mechanism the fit already uses, so the
formula is $E_w[\max_a 1/g_w(a \mid W)]$. Only the plug-in is offered for $\nu^2_{\sup}$:
`nu2_estimator="doubly_robust"` needs the influence function of a max functional, not
differentiable at ties of $g$, and refuses for the optimal value with that reason; `"auto"`
resolves to the plug-in for the upper side and to the shipped estimator for the lower side.
One-sided confidence limits refuse for every optimal-value fit, the in-sample one included
(section 1, refusals). `benchmark()` keeps (n2).

The steps are the shipped per-regime bound, the one-sided inequalities above, and the convexity
of $\nu^2_\pi$ in $\pi$. No new limit theorem. The upper side is conservative by construction.

### 2.7 Simulated confounding of the optimal value

The shipped replay freezes each row's realized rule (`_simulated_confounding_learned.py:1-8`),
which reads the value of the fixed rules. For the optimal value each cell refits with the
declared `LearnedRule` on the fit's own outer folds and seed, on the perturbed table, with the
declared known mechanism rebuilt for the flipped treatment, $(1 - s)g + s(1 - g)$
(`validation-methods.md:1516`), exactly as the shipped replay rebuilds it. Each cell then learns
the rules of the perturbed law and estimates its optimal value, so the movement includes the
change of the optimal rule. With `repeats` above 1 each stored split gets its own relearning
refit and the cell reports their mean, as the fit does. A fit with a `FrozenLearnedRule` cannot
be an optimal-value fit (it refuses `ey_optimal_rule` today). No interval claim is made for a
cell, as for every replay.

## 3. Code

PR 1:

- `src/cleverly/study.py:2461-2514` `LearnedRuleValue`: field `intermediate: float | None = None`,
  validation (`None`, `0.0` or `1.0`), `definition` names the level. `study.py:2517-2566`
  `OptimalRuleValue`: the same field, validated, but refused at identification until PR 2.
- `study.py:4812-4827`: the (j3) refusal goes; a learned-rule estimand with a design
  intermediate needs `intermediate=` set (refusal `INVALID_DECLARATION` naming the field), and
  `intermediate=` on a design without one refuses. The provider passes the level to the engine
  and selects that level's result from the `TMLEResultSet`. Find the CDE path's level selection
  and reuse it.
- Identification (review finding 2): `_point_functional` (`study.py:4147-4149`) sets
  `functional.intermediate` from a learned-rule estimand's field; `_point_identification`
  (`study.py:3709-3806`) binds the intermediate consistency, confounding and positivity-at-$z$
  sentences for learned-rule targets (a branch outside the two-arm positivity branch at
  `:3796-3804`); C6 of `_LEARNED_RULE_ID` (`targets/builtin.py:205-208`) is rewritten for the
  estimated-weight reading and the level of an intermediate.
- `src/cleverly/interventions/learned.py:2253-2262`: the (k2) refusal goes. Row 7 of the
  refusal table docstring (`learned.py:2691`) and the contract table in
  `docs/technical-reference/point-treatment-tmle.md:2254` drop the row.
- Summary: the learned-rule summary names the conditional reading when
  `data.declares_estimated_weights` (reuse the shared estimated-weight sentence the TMLE summary
  uses; find it via `_summary/vocabulary.py`).
- Check the learned-rule paths that read `weight_spec` (OVB point bound, simulated confounding,
  `_weighted_learner_refusal`) and confirm each treats estimated weights as the plain TMLE does.

PR 2:

- `learned.py:2100-2141` `_optimal_configuration_refusal`: admit `interventions=`, `reference=`
  and contrast names; keep the "beside another estimand" declaration refusal.
- `learned.py:2243-2252` (intermediate), `:2275-2296` (weights, strata) and `:2536-2547`
  (in sample): remove the optimal-value rows.
- The contrast parameter `ate_optimal_rule[...]`: register in the target registry where
  `ate_learned_rule` is registered, with the regret-aware definition; the key family of the
  contrast is `P12` with qualifier `known_regimes`.
- `src/cleverly/_support.py:719-790` `point_key`: nothing new in the key beyond what the
  learned-rule key already carries (weighting, `strata`, `known_regimes`, `in_sample`
  splitting, `intermediate` missing axis), with family `P12`.
- `_support_rows.py`: T55 rows from the new study (T49 is taken, `_support_rows.py:3345`; the
  highest used id is T54), one per gated cell (section 5), each keyed `known_mechanism`.
- Identification: `_OPTIMAL_RULE_ID` (`targets/builtin.py:216-300`) target sentence and C6
  rewritten per composition (the weighted population's optimum $d_0^w$ on $P_w$; the stratum's
  optimal value; the level-$z$ optimum $d_0^z$ with the intermediate assumptions; the in-sample
  estimator and its Donsker condition); a new `_OPTIMAL_RULE_CONTRAST_ID` registered for
  `ate_optimal_rule`, built from `_LEARNED_RULE_CONTRAST_ID` with the regret item.
- Wiring (review finding 7): `CONTRAST_TARGETS` (`learned.py:1841`) gains `ate_optimal_rule`;
  `FOLD_EVALUATED_STRATA_TARGETS` (`estimators/_strata.py:436-447`) gains `ey_optimal_rule` and
  `ate_optimal_rule`; `_typing.py:105-116` gains the names; the band skip and
  `simultaneous_bands()` refusal (`inference/multiplier.py:234-246`, `:998-1015`) read the
  extended tuple.
- Summary lines of each composition (`learned.py:1262` `_describe_optimal`) name the target:
  the weighted population's optimum, the stratum's optimal value, the contrast, the in-sample
  estimator, the level of the intermediate.
- `study.py` `OptimalRuleValue(intermediate=z)` admitted; docstring's refusal sentence updated.

PR 3:

- `src/cleverly/sensitivity/omitted_variable.py:461-469` and `:3150`: the optimal-value
  refusal goes for the settings in 1.6; new code computes $\nu_{\sup}^2$ and reports the
  asymmetric point bound (lower from the shipped learned-rule elements, upper from
  $\nu_{\sup}$). Result fields carry both sides' $\nu^2$; the summary states the reading.
- `learned.py:286-300` `OPTIMAL_RULE_SENSITIVITY_REFUSAL`: split into the (n2) settings text.
- `src/cleverly/sensitivity/_simulated_confounding_request.py:311-318`: the refusal becomes the
  known-regime refusal of section 1; `learned_rule_splits_refusal` is not applied to an
  optimal-value fit (its reason, one frozen rule per row, does not hold for a relearning
  replay). A new `validate_optimal_rule_replay` in `_simulated_confounding_learned.py` branches
  before `validate_learned_rule_replay`, returns the stored estimator with the declared
  `LearnedRule`, the stored splits and the seed, and the cell builder rebuilds a declared known
  mechanism for the perturbed treatment as the frozen replay does. `LEARNED_RULE_TARGETS` stays
  as it is.

## 4. Tests (exact-law witnesses)

PR 1:

- W-j3a: `CausalStudy(... PointTreatment(intermediate="Z") ..., LearnedRuleValue(intermediate=0.0))`
  equals the engine fit's level-0 result bit for bit (point, SE, key); same at level 1. Nonzero
  check: the two levels' estimates differ on the intermediate study's law.
- W-j3b: refusals (no field with a design intermediate; field without one; rule learner).
- W-j3c: the identified record of `LearnedRuleValue(intermediate=0.0)` holds the three
  intermediate sentences and no "no ... intermediate variable" clause; the record of
  `LearnedRuleValue()` without an intermediate is unchanged.
- W-k2a: estimated weights and known weights give identical point, SE and fold rules; the key's
  weighting reads `estimated` and the status reads experimental; the summary carries the
  conditioning sentence. Mutation control: a fit that silently drops the weights differs (the
  weighted law of the compositions study moves the value by a declared margin).

PR 2 (each against quadrature truth on the study laws, at one large n, plus identities):

- W-f3-id: every composition's point and SE equal the learned-rule fit's with the same setting,
  bit for bit, and only the parameter name, target and family change.
- W-f3w (nonzero): on the weighted law, $\Psi^w_{d_0^w} - \Psi_{d_0}$ by quadrature exceeds a
  declared floor (0.0537 on the study law, 3.40 SE at n = 2,000, `rows/X11/scripts/gap.py`); and on a law
  with weight $1 + c\,AY$, $d_0^w \ne d_0$ on a declared share of $W$ and
  $\Psi^w_{d_0^w} - \Psi^w_{d_0}$ exceeds a declared floor, so a target computed under the
  unweighted optimum fails.
- W-f3s (nonzero): the two strata's optimal values differ by a declared margin, and the share
  mixture of stratum truths equals the marginal truth (exact).
- W-f3c: contrast truth = optimal truth minus known-regime truth; mutation: a contrast built with
  the learned-rule name or with the sign flipped fails.
- W-f3z (nonzero value gap): at each level, $\Psi^z_{d_0^z} - \Psi^z_{d_{\rm blind}}$ exceeds a
  declared floor by quadrature, where
  $d_{\rm blind}(w) = \arg\max_a \sum_z q_0(z \mid a, w)\bar Q_0(a, z, w)$ is the optimal rule
  of the total effect, so a target that ignores $z$ fails.
- W-f3n (names and wiring): `simultaneous_bands()` refuses `ate_optimal_rule` and
  `ey_optimal_rule` beside known regimes with the (c2) text, and the fit skips its default band;
  a stratified optimal fit runs (no X28 gap); `ate_learned_rule` beside `ey_optimal_rule`
  refuses as a declaration.
- W-f3i: the in-sample optimal fit equals the in-sample learned-rule fit; refusals of an
  adaptive learner keep the in-sample warning.

PR 3:

- W-ovb1 (exact): a discrete law with a known omitted binary $U$, known $g$, and fold rules
  that differ from $d_s$ at one level of $W$ (as `tests/unit/test_learned_rule_bound.py` builds
  them). By enumeration: $\theta$, $\theta_s$, $\tilde\Psi_{\bar d}$, and the uniform
  parameters as maxima over the regime class (deterministic vertices and the fold-average
  regime). Assert $\theta \ge \tilde\Psi_{\bar d} - B_u(\bar d)$ and
  $\theta \le \theta_s + B_{u,\sup}$. Upper mutation: the law has $d_L \ne d_s$ and
  $\theta > \theta_s + B_u(d_s)$, so a symmetric bound with the learned-rule $\nu$ fails. Lower
  mutation: reading $\theta_s$ in place of $\tilde\Psi_{\bar d}$ violates the lower side on
  that law.
- W-ovb4: each side's robustness value returns its side to the null value, and the two values
  differ on a nonconstant $g$ ($\nu_{\sup} > \nu_{\bar d}$).
- W-ovb2: $\nu_{\sup}^2 = E[\max_a 1/g]$ by enumeration; mutation: $\max$ replaced by the
  value at the fitted rule fails on the same law.
- W-ovb3: lower side equals the shipped learned-rule bound bit for bit.
- W-sc1: the optimal-value replay at the anchor cell (no perturbation) reproduces the fit bit
  for bit; a perturbed cell's fold rules differ from the frozen rules on a declared share
  (nonzero), so a replay that froze them fails.
- W-sc2: a nonzero treatment-strength cell equals a manual relearning refit of its perturbed
  table with the rebuilt known mechanism, the stored folds and the seed; mutation: the same
  refit with the original mechanism differs by a declared margin. Same for one `repeats=2` fit.
- Refusal pins for the replay beside known regimes, with strata and with an intermediate.

Every refusal kept or changed gets a test that pins its text fragment and roadmap id. Tests
that pin removed refusals and change with them: `tests/unit/test_learned_rule_refusals.py:179`
and `:928`, `test_learned_rule_compositions.py:292`, `test_learned_rule_optimal.py:563-660`,
`test_simulated_confounding_attributable.py:315`.

## 5. Studies

One registered gated study in PR 2: `learned-rule-optimal-compositions`. PR 1 and PR 3 add no
statistical claim and have no study (PR 1 reuses T47 and the estimated-weight reading; PR 3 is a
point bound and a replay, each checked by exact witnesses, as the shipped learned-rule bound and
replay are).

**Law.** The `non_exceptional` law of `tests/studies/_learned_rule_optimal_law.py` (RM30
covariates, blip $0.1 + W_1$, correct logistic interaction learner, known $g$), whose margin
exponent is 1 and limit rule is $d_0$. Intermediate cell: the law of
`tests/studies/_learned_rule_intermediate_law.py` (logit $q_0(1 \mid A, W) = 0.2 + 0.6A - 1.2W_1$,
level blips $0.1 + W_1 - 0.6z$, correct logistic learner), with the per-level optimal value as
truth by quadrature; its level blips are linear in $W_1$ with nonzero slope, so no tie set and a
bounded density at 0 (margin exponent 1), checked in the design test.

**Cells.** One n for the record: n = 2,000. Ten folds, fold-evaluated report, plug-in rule,
known $g$ (`treatment_probabilities=`), `repeats=1`, rows; truth $\Psi_{\rm opt}$ by quadrature;
regret column by refit (rule L4). Each cell has its own named seed stream.

| cell | setting | labels | gate |
| --- | --- | --- | --- |
| `weighted` | known weight $1 + 1.5\cdot 1\{W_1 > 0\}$ | 1 | calibration |
| `strata` | `strata=W2` (binary, share 0.5), ten folds | 3 (two strata, marginal) | calibration |
| `known_regimes` | beside `Static(1)` and `Static(0)` | 2 contrasts (`ate_optimal_rule[...]`), plus `ey_optimal_rule` read for the identity | calibration |
| `in_sample` | `cross_fit=False`, the declared parametric learner | 1 | calibration |
| `intermediate` | each level $z \in \{0, 1\}$ | 2 | calibration |
| `weighted_target_control` | own draws of the `weighted` setting, read against the unweighted $\Psi_{d_0}$ | 1 | must fail: gap 0.0537, 3.40 SE at n = 2,000 (`rows/X11/scripts/gap.py`), per-draw miss 0.926; power computed in the design test, at least 0.90 |
| `*_shrunken_se`, `*_noise` | per calibration label, SE $\times 0.8$ and the noise control of the sibling studies | 9 each | must fail |
| `in_sample_lean` | the `in_sample` draws' bias against $\Psi_{d_n}$ | 1 | reporting (the T43 lean) |

No intermediate target control (review finding 1). The value gap between the level optimum and
the total-effect rule is 0.27 and 0.22 SE at n = 2,000 on this law, and a scan of the level-blip
interaction ($0.1 \le b_0 \le 0.6$, $0.6 \le c \le 2$ in $a(b_0 + W_1 - cz)$) reaches at most 2.68
and 1.66 SE at the two levels, so no law in this family gives a powered control at both levels
on a binary outcome at n = 2,000. The distinction between the two targets is a property of the
truth, so W-f3z carries it as an exact witness with a declared value-gap floor, which cannot
pass by chance. The calibration cell then measures the interval against the level-specific
truth.

Strata cell feasibility (review finding 10): about 100 rows per stratum-fold and, with
$g_0 \in [0.38, 0.57]$, at least about 38 per arm; the design test computes the probability of an
empty stratum-fold arm (which refuses with a `DataError`) and requires it below $10^{-6}$ per
draw.

**Sizing.** Nine calibration labels. R per cell from the arm-pooled predictive rule on a pilot of
at least 2,000 draws per cell (family-wise pass probability at least 0.95, each label at least
0.90), a multiple of 400; under the guide's rule, an extended pilot for any label whose plug-in
pass probability is below 0.90. The siblings needed 5,600 to 20,000 calibration draws, and T46
13,200 against the same regret-biased target at a pilot SE ratio of 0.971 (`rows/X11/scripts/sizing.py`:
nine labels at SE ratio 0.971 pass family-wise 0.90 at R = 8,000 and 0.999 at 13,200). Budget
for 10,000 to 13,200 draws per fit cell. Primaries: at least 1,000 replications per cell. The
control power is computed from the quadrature gap, efficiency SD and n in the design test. The
regret mean per cell sets the expected bias against $\Psi_{\rm opt}$; the bias margin is T46's,
and a cell whose quadrature regret at n = 2,000 exceeds it is a design finding before the run.

**Red-cell reading, declared before the run.** A calibration row that misses is a finite-sample
red only when the 99% interval of its SE ratio contains 1, its coverage is consistent with 0.95,
and diagnosis finds no defect; it then goes to `reporting` with an owner. Otherwise it is a
defect suspect. A control that passes is a design defect.

**Comparator.** None; no R package estimates the optimal value with these compositions, and a
missing comparator blocks nothing. Docs label the evidence "Python property evidence".

**Budget.** Pilot: 5 fit cells x 2,000 draws plus the control cell. Full: about 5 x 10,000 to
13,200 fits plus the control cell (the shrunken-SE and noise controls reuse the draws). T46 fits
at this n take about 1 to 2 s each: 30 to 45 CPU-hours. That is about 10 h on 4 cloud cores or
3 h on the 16 local cores, so the run goes to the local queue when it is free and the machine is
awake, otherwise a cloud runner.

## 6. Docs

- `docs/technical-reference/point-treatment-tmle.md` "Learned rules": the refusal table loses
  rows 7, 9, 10, 13 and the (f3) entries of rows 2 and 6; new subsections for the compositions
  and the sensitivity analyses of the optimal value; the estimated-weight sentence.
- `docs/technical-reference/validation-methods.md`: the optimal-value point bound, with its
  asymmetric construction.
- `docs/technical-reference/method-evidence/learned-rule-optimal-compositions.md`, `index.md`
  row 27, `evidence.md`, `method-evidence/validation-grid.md` (new rows), the prose ledger.
- `docs/technical-reference/scope-and-refusals.md:102-103` and `hard-stop-review.md:179`, which
  cite the parts.
- `docs/user-guide/estimands.md:386-388` (the refusal sentence) and `:412-414` (the engine-only
  intermediate path that (j3) replaces).
- User guide: the learned-rule section gains `LearnedRuleValue(intermediate=)` (method layer)
  and one paragraph on the optimal value with weights and strata; reader review per CLAUDE.md
  only if a page is rewritten.
- `docs/roadmap.md`: X11 loses (j3), (k2) and (f3); the X11 summary row (line 106) and the
  paragraphs that cite them (`roadmap.md:1031-1033` for (j3) and the (f3) intermediate sentence,
  the (f) paragraph ending at `:1055`, and (k2) at `:1063` and the table at `:1102`) are rewritten;
  the delivered-items page gains them. If X11 then holds only blocked or source-audit parts, the
  summary row says so.

## 7. Order of work

PR 1 (j3, k2) first: small, no study, merge on green. PR 2 builds on PR 1's branch for the
`OptimalRuleValue(intermediate=)` field; its study declaration, design review, pilot and run
happen while PR 1 is in CI. PR 3 after PR 2 merges (its refusals depend on PR 2's admitted
settings). No dependency on other open rows; X54 and X61 touch neighbouring refusal rows but not
these.

## 8. Open questions (with recommendations; the review agreed with all five)

1. (k2) reading: conditional on the weights and experimental (recommended; it is the library's
   one reading of estimated weights, and a population-target variance needs the weight model,
   X7), or add a gated cell showing conservative coverage of the population value under a
   correctly specified ML logistic selection model so the fit reads supported with that limit.
   The second would be the library's first `weighting="estimated"` row and would certify a
   condition the package cannot check. Recommend the first.
2. (j3) spelling: `LearnedRuleValue(intermediate=z)` (recommended) versus
   `ControlledDirectEffect(intermediate=z, contrast=LearnedRuleValue())`. The CDE name would call
   a mean a direct effect.
3. Contrast name for the optimal value beside known regimes: `ate_optimal_rule[...]`
   (recommended), so the regret-bearing contrast never shares a name with the learned-rule
   contrast.
4. OVB upper side over all rules (recommended, conservative and valid) versus over the rule
   class of the learner (tighter, but the long-optimal rule need not be in the class, so it can
   undercover the bias).
5. Simulated confounding refits with relearned rules (recommended; the target moves with the
   rule) versus holding rules fixed with a note (reads another target, refused today for that
   reason).

## 9. Review findings (plan-review.md) and their fixes

| # | severity | fix in rev 2 |
| ---: | --- | --- |
| 1 | blocker | intermediate target control dropped; W-f3z is an exact value-gap witness; scan of the law family recorded (section 5) |
| 2 | major | identification records: intermediate binding for learned-rule targets, C6 rewrites, `_OPTIMAL_RULE_CONTRAST_ID` (sections 1, 3), witness W-j3c |
| 3 | major | each gated cell is direct evidence for its own key with `known_mechanism`; the "stays experimental" rule covers unmeasured compositions only; first term cites Thm 6, Cor 3, Thm 5 (sections 1, 2, 3) |
| 4 | major | sensitivity parameters read uniformly over regimes measurable in W, stochastic included; per-side robustness values (section 2.6), W-ovb4 |
| 5 | major | W-ovb1 lower side against $\tilde\Psi_{\bar d}$, with fold rules differing from $d_s$, enumerated uniform parameters and a lower-side mutation |
| 6 | major | replay scope, rebuilt known mechanism, `repeats` admitted with one relearning refit per split, known-regime refusal, W-sc2, branch before the frozen validator (sections 1, 2.7, 3, 4) |
| 7 | major | `ate_optimal_rule` and `ey_optimal_rule` wired into `CONTRAST_TARGETS`, strata targets, `_typing.py`; W-f3n |
| 8 | minor | budget 10,000 to 13,200 draws per fit cell, 30 to 45 CPU-hours; primaries declared |
| 9 | minor | T55 |
| 10 | minor | strata cell: ten folds, `S = W2`, empty-arm probability in the design test |
| 11 | minor | weighted optimum moves only with a weight joint in A and Y; W-f3w second law uses $1 + c\,AY$ |
| 12 | minor | Lemma 1 exponent not restated; the laws give $O_P(1/n)$ regret by a correct parametric model |
| 13 | minor | optimal in-sample bound refuses limits; weighted $\nu^2_{\sup}$ formula |
| 14 | minor | known-regime spelling, `ate_learned_rule` refusal, engine only, `_OPTIMAL_REMEDY` |
| 15 | minor | docs and tests lists completed |
| 16 | minor | each control its own cell and seed; shrunken-SE and noise controls per label |
| 17 | nit | roadmap line cites corrected |
| 18 | nit | `weighting.py:206-246` alone |
