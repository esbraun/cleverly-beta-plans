# X101 PR 3: simulated common cause on continuous-time survival fits

- Rev 2, 2026-11-15. It adopts every finding of `rows/X101/pr3-design-review.md` (amend then
  implement: 2 majors, 10 minors, 4 nits); none was rejected. The table below maps each finding
  to the section that answers it.
- Rev 1, 2026-11-15: the design note that `plan.md` sections 3.5 and 8 ask for before code. The
  plan names it `rows/X101/design-simulated.md`; it lives here instead, and the plan's pointer
  moves with the PR.
- Plan: `rows/X101/plan.md` (rev 2) sections 1, 2 ("Simulated common cause (PR 3)"), 3.5, T14, 6,
  7 and 8.
- Base design: `X91-C-design.md` rev 2.1 sections 3 to 8 (the coupled replay of a held survival
  panel). This note carries that design into continuous time and says where it changes.
- Code read at cleverly-tmle `origin/main` `b2cc2573` (after #691). Line numbers below are at that
  commit.

## Rev 2 changes

| finding | change | where |
| --- | --- | --- |
| M1 shared Breslow atoms break the posterior | exact posterior over which other causes tied at the observed atom, a set-draw stream $R_S$, $R_X$ conditioned on the observed cause; the tie law is stated as a convention; T14d gains a shared atom with rev 1's conditioning as the mutation; Q3's claim corrected | 4.3, 4.4, 5, 10, T14d, Q3 |
| M2 panel defect mis-cited and wider than the plot | citation corrected to `_simulated_confounding_longitudinal.py:825-826`; `_summaries.py:_surface_laws` and `_summary/vocabulary.py` gain survival-panel and continuous-time outcome laws; plot label and unit word branch; panel `outcome_family` becomes `"survival"`/`"competing_risks"`; T14i asserts label and summary sentence on both surfaces | 6, 7, T14i |
| m1 censoring formula reads as kept censoring | $C' = \Lambda_{0c}^{-1}(E_c e^{-\eta_c(A', L)})$, with $E_c$ on the unit scale conditioned at $A$ | 4.2 |
| m2 misspecification sentence overreaches | rewritten: zero error at the zero cell; event-model error in proportion to $\gamma$ plus wherever follow-up extends; the first-order statement called a heuristic | 5 |
| m3 `extended_share` contradictory, denominators unstated | `extended_share` = units with $T' > T$; each denominator stated; X91-C's shares named as per person-node | 5 |
| m4 fold plan matters in sample; reshuffle understated | the plan applies to every fit, in sample included, with `refit_folds="original"`; a changed code shifts every later draw; the sweep fit selects its treatment model | 4.7, 8 |
| m5 T14b fails past $\tau$; seam underspecified | T14b asserts $\min(Te^{-\gamma U}, \tau)$; the seam exposes $\Lambda_0(t^-)$; on a continuous baseline the level is $\Lambda_0(T)$ and `nextafter` applies only at atoms | 2, 4.3, T14b |
| m6 T14e mutations vacuous without flips | treatment strength 0.3; cause hazards fitted on the observed $A$, censoring on $A'$ | T14e |
| m7 three components unwitnessed | T14a adds a fit with times rounded to 0.1 (mutation $S_c(T)$ for $S_c(T^-)$), a plain $V_c$ mutation for event units, and a treatment-only-cell witness | T14a |
| m8 identity needs a numerical form and a runtime check | levels computed additively in hazard units; a model with a non-finite or zero observed unit jump is failed; a preflight replay at $(0, 0)$ before any cell | 2, 4.3, 4.7 |
| m9 grouped gap not confined to strength | the late-atom gap is stated for treatment-only cells too; the cloglog-of-product-limit variant is recorded and declined | 3, Q2 |
| m10 survival-floor failures | named in 4.7 and the docs with the X6 PR A dependency; T14h confirms the sweep grid stays clear | 4.7, 9, T14h |
| n1 "cause unchanged" holds only for proportional baselines | the claim is the law (shares unchanged at each time); T14b's cause equality is scoped to its proportional baselines | 4.4, Q3 |
| n2 "nothing is ever off grid" | dropped | 4.6 |
| n3 T14f mutation changes the test | the mutation is the code reading the raw covariate, on a covariate with SD far from 1 | T14f |
| n4 `family` literal and docstring | both named in section 7 | 7 |

The reviewer's answers to the open questions are adopted. Section 11 records them as decisions.

## 1. What ships and what stays refused

`sensitivity.simulated_confounding(result, estimand, grid=...)` on a `ContinuousSurvivalResult`
draws one latent $U_i \sim N(0, 1)$ per unit. It flips the binary treatment in the latent's upper
tail, shifts the cause-specific log-hazards by $\gamma U_i$, and redraws event and censoring times
by an inverse-transform coupling on the replay's own Cox fits. Each non-anchor cell then refits the
stored estimator on the replayed data. The surface is descriptive. It has no verdict, no registry
row and no bound.

Today the call raises the X101 record `_SIMULATED` (`_continuous_survival_family.py:37-45`,
`105-106`) through `refuse_continuous_survival` at `simulated_confounding.py:1891`, and the row is
refused in `_continuous_survival_sensitivity_rows` (`assessment.py:5091-5111`).

| case | PR 3 | why |
| --- | --- | --- |
| one cause or competing causes, censored or not, any $J$ the engine fits | covered | sections 3 to 5 |
| `outcome_cause="j"` on a fit with two or more causes | covered: only cause $j$'s hazard is shifted | section 4.4 |
| any reported estimand: `risk_regimen`, `cif_regimen`, `ate_regimen`, `rr_regimen`, and `rmtl_regimen` and `rmst_regimen` levels and differences | covered | every cell is a full refit, and the replay runs to the data's last time, which is at or past every target time and restricted horizon (the engine's follow-up guard, `engine.py:709-718`). `rr_regimen` exists only when both risks are positive (`survival/result.py:545`), so a cell without it is a recorded failure |
| a result with no stored estimator or data (built by hand) | refused, invalid declaration | the same sentence as refute: "simulated_confounding needs the fitted estimator and the data that produced the result" |
| `arm_pair`, `latent_level` other than `"row"`, `latent_rho`, `observation_reads`, `bounded_outcome_law`, a nonzero intermediate axis | `ValueError` (malformed argument) | the longitudinal precedent (`_simulated_confounding_longitudinal.py:411-430`); `simulated_confounding_refusal` treats a malformed argument as no refusal (`_simulated_confounding_request.py:1162-1165`). This departs from plan section 3.5, which called them invalid declarations; the PR body records the deviation |
| `outcome_cause` on a one-cause fit, or a label that is not a cause | `ValueError` | X91-C rev 2.1 implementation review M1 (`_simulated_confounding_longitudinal.py:439-455`) |
| declared mechanisms, separable effects, eliminated causes, clusters, weights | no rule needed | `ContinuousSurvivalData` holds none of them (`survival/data.py:30-58`), and the engine fits two static arms (`engine.py:449-477`) |

No refusal names X101 after this PR. The roadmap item stays open until part (d) ships (section 9).

## 2. The data and the replay models

A unit has baseline covariates $L$, a binary treatment $A$ (coded 0/1 by `_arms`,
`engine.py:449-477`), a follow-up time $T$ and a code $D \in \{0, 1, \dots, J\}$, with 0 censored.
Let $\tau = \max_i T_i$, the data's last time.

**Tie convention.** The engine orders an event before a censoring at the same time. It fits the
censoring hazard with each event unit's time moved back by half the smallest gap
(`engine.py:764-766`). No observed time lies in $(T - \text{shift}, T)$, so
$\hat\Lambda_c(T - \text{shift}) = \hat\Lambda_c(T^-)$: a unit with an event at $t$ is not at risk
of censoring at $t$. The replay keeps this rule both in its fits and in its draws.

**Fits.** Once per surface, on the observed rows, the replay fits $J + 1$ Cox models with the
Breslow baseline (`CoxHazard("main")`, `cox.py:117-272`):

- one per cause $k$: time $T$, indicator $1\{D = k\}$;
- one for censoring: time $T - \text{shift}$ for event units and $T$ otherwise, indicator
  $1\{D = 0\}$, with the engine's shift. It is skipped when no unit is censored.

**Design.** Each design is $X = [A, \tilde L]$, where $\tilde L$ is $L$ standardized at the unit
level with `StandardScaler` (no weights; the container has none). So the coefficient of a column
of $\tilde L$ is a log-hazard ratio per standard deviation (section 6).

Each fit is $\hat\Lambda_k(t \mid x) = e^{\eta_k(x)} \hat\Lambda_{0k}(t)$, with
$\hat\Lambda_{0k}$ a right-continuous step function. It jumps only at the observed times of its
own indicator (`cox.py:231-235`, `270-272`). The baseline sits on `CoxHazard`'s centred,
standardized scale, so the replay reads $\eta_k(x)$ through `linear_predictor` (`cox.py:239-252`),
never through `coef_`. The censoring fit $\hat\Lambda_c$ has the same form.

**Settings.** Penalty 0, the engine's Newton settings (`cox.py:48-53`). A fit on a
monotone-likelihood boundary keeps its last finite coefficients, as `CoxHazard` does
(`cox.py:207-227`). The replay records it as not converged and sets its calibration to NaN
(section 6). `CoxHazard` warns `ConvergenceWarning` there; the surface catches that warning and
records it in `replay_models` instead.

**Numerical failure.** `CoxHazard.fit` builds its baseline from an unshifted `np.exp(Zs @ beta)`
(`cox.py:231`). On a boundary a large $\eta$ can overflow, giving zero or non-finite jumps. The
replay therefore marks a model failed when the unit-level jump $h = e^{\eta(x_i)}\Delta\Lambda_0(T_i)$
of any observed unit at its own atom is zero or non-finite, or any $\eta(x_i)$ is non-finite. A
failed model makes every non-anchor cell a recorded failure with that message, as X91-C does for a
replay model that raises.

**What is recorded.** `replay_models` holds one line per fit: the indicator, the design, "Breslow
baseline", and whether it converged or failed.

**Why not the estimator's own hazards.** They are fitted out of fold on cross-fitted fits. They
are selected per fold, and may be a stratified Nelson-Aalen or a user learner with no
proportional form. The jumps are also freed after the walk (`engine.py:876-878`). The replay's own
in-sample Cox fits also give the calibration scale. This is the X91-C section 4.2 argument.

**Model seam.** The replay reads a model only through $\eta(x)$, $\Lambda_0(t)$, the left limit
$\Lambda_0(t^-)$, its atoms (empty for a continuous baseline), and the generalized inverse
$\Lambda_0^{-1}(e) = \inf\{t : \Lambda_0(t) > e\}$. The Breslow step model and a test model with
a continuous baseline, such as $\Lambda_0(t) = \lambda t$, both implement it. The known-hazard
checks of section 8 pass the true models through a private argument.

## 3. Representation: grouped proportional hazards

The engine's survival is the product limit $\prod_{u \le t}(1 - d\Lambda(u))$ (`engine.py:819`).
The replay instead reads each fitted model as a law with survival $\exp\{-\Lambda(t \mid x)\}$.
So at an atom $u$ of $\Lambda_0$, the conditional probability of the event given survival to
$u^-$ is $1 - \exp\{-h(u)\}$, with $h(u) = e^{\eta(x)}\Delta\Lambda_0(u)$.

This is the grouped-time form of the proportional-hazards model (Prentice and Gloeckler 1978; not
reread for this note). It is chosen for two reasons:

- A log-hazard shift $h \mapsto e^{\gamma U} h$ gives a probability for every $\gamma$ and $U$.
  The product-limit form $1 - e^{\gamma U} h$ turns negative for large $\gamma U$.
- When the baseline is continuous it is exactly the continuous proportional-hazards law, with its
  log-hazard shifted by $\gamma U$. The known-hazard checks run there.

**Where the gap bites.** The two forms agree at the zero cell, which keeps the data (section 5).
Everywhere the replay draws from the fitted law, the grouped form gives the event probability
$1 - e^{-h}$ where the engine's own reading of the same fit gives $h$. That is not confined to
nonzero $\gamma$. A treatment-only cell redraws the follow-up of flipped units past their observed
records, and a cell with $\gamma \ne 0$ does so for every unit. The difference is
$h^2/2 + O(h^3)$ per atom: negligible where many are at risk, and large at late atoms with small
risk sets (0.39 against 0.5 at $h = 0.5$). It lowers late risk relative to the engine's product
limit, and the surface reports that difference as movement. The docs say so.

**Variant considered and declined.** The complementary log-log of the product-limit unit jump,
$H(u) = -\log(1 - h(u))$, shifted to $e^{\gamma U}H(u)$, matches the engine at $\gamma = 0$ on
disjoint atoms and keeps every shift a probability. It is declined for PR 3: it is undefined where
an in-sample replay fit has $h \ge 1$ (the engine refuses its own fits there, `engine.py:812-818`,
but the replay's in-sample Cox fits are not so guarded), and it moves the inversion from the
one-dimensional baseline to per-unit cumulative sums. Section 11 Q2 records the decision.

## 4. The replay of one cell

### 4.1 Latent, treatment and coupling streams

- **Latent.** It is unchanged: `_latent_child_seed(root_seed)` and `_draw_latent(n, ..., "row")`
  (`simulated_confounding.py:1076-1142`).
- **Treatment.** It is the shipped binary law: $A' = 1 - A$ on $U \ge -\Phi^{-1}(s)$ (`_flip_mask`,
  `simulated_confounding.py:1192-1200`), written back to the data in its original labels. The
  validation `0 <= s <= 0.5` is the longitudinal one. Given $U$ the flip is a deterministic
  involution, so $A$ is a function of $(A', U)$.
- **Coupling.** One stream, seeded by `coupling_seed(root_seed)` with the existing tag
  `COUPLING_SEED_TAG = 0x43504C31` (`_simulated_confounding_survival.py:36-73`). From it the
  surface draws one `(J + 3, n)` array of Uniform(0, 1): $R_1, \dots, R_J$ (causes), $R_C$
  (censoring), $R_S$ (the tied set of section 4.3) and $R_X$ (cause ties, section 4.4). Every cell
  reuses it (common random numbers). The latent and the uniforms are independent of each other
  and of the data.

### 4.2 Latent times

The coupling uses per-cause latent times. Each process (cause $k$, censoring $c$) gets a latent
level $E$ on the unit cumulative-hazard scale, $\mathrm{Exp}(1)$ under the model. Its latent time
is the first time at which the unit's (shifted) cumulative hazard exceeds the level. For a cause,
read at the observed treatment,

$$
T'_k = \Lambda_{0k}^{-1}\!\big(E^0_k\, e^{-\gamma_k U}\big), \qquad E^0_k = E_k\, e^{-\eta_k(A, L)},
$$

where $\gamma_k = \gamma$ for every shifted cause and 0 otherwise. For censoring, conditioned at
$A$ and inverted at $A'$,

$$
C' = \Lambda_{0c}^{-1}\!\big(E_c\, e^{-\eta_c(A', L)}\big), \qquad E_c \text{ conditioned under } \hat\Lambda_c(\cdot \mid A, L).
$$

So $T'_k$ has cumulative hazard $e^{\gamma_k U}\Lambda_k(\cdot \mid A, L)$ and $C'$ has
$\Lambda_c(\cdot \mid A', L)$. Cause levels are stored on the baseline scale $E^0_k$ so that the
zero-strength comparison multiplies by exactly 1.0. The censoring level stays on the unit scale,
because its inversion reads a different $\eta$.

The replayed outcome is

$$
T^{e\prime} = \min_k T'_k, \quad
T' = \min(T^{e\prime}, C', \tau), \quad
D' = \begin{cases} \text{the winning cause} & T^{e\prime} \le \min(C', \tau) \\ 0 & \text{otherwise.} \end{cases}
$$

The event wins a tie with censoring or with $\tau$, as in the engine. Section 4.4 resolves a tie
between causes.

**Why latent times per cause.** For independent latent times, the law of the first time and its
cause depends only on the per-cause jumps and the tie rule. So the device makes no claim about the
joint law of latent failure times, which the data do not identify (Prentice et al. 1978). It needs
no fitted cause-share model, and under `outcome_cause=` every other cause's latent time stays
exactly where it was (section 4.4).

### 4.3 Conditioning on what was observed

Write $S_k(t \mid x) = \exp\{-e^{\eta_k(x)} \Lambda_{0k}(t)\}$ and $h_k(u) = e^{\eta_k(x)}\Delta\Lambda_{0k}(u)$,
all at the observed $(A, L)$. Each level is drawn from its posterior given the unit's observed
outcome under the replay law (independent latents, event-first ties, cause ties resolved as in
4.4). In $V$ terms, $V = S$ at the latent time, and $V$ is uniform under the model.

| unit's observation | cause $k$ = observed cause | other causes $i$ | censoring $c$ |
| --- | --- | --- | --- |
| event of cause $k$ at atom $u = T$ | $V_k$ uniform on $[S_k(u), S_k(u^-))$: on the jump at $u$ | for $i$ in the tied set $S$ (below): $V_i$ uniform on $[S_i(u), S_i(u^-))$; for $i \notin S$: $V_i$ uniform on $(0, S_i(u))$ | $V_c$ uniform on $(0, S_c(u^-))$: censoring at or after $u$ (event-first) |
| censored at $C$ | | $V_i$ uniform on $(0, S_i(C))$ for every cause: no event by $C$, since an event at $C$ would have been recorded | $V_c$ uniform on $[S_c(C), S_c(C^-))$: on the jump at $C$ |

**The tied set (M1).** Let $\mathcal C$ be the other causes with an atom at $u$ (for Breslow fits,
those with an observed event at the same time). Given that no event occurred before $u$, each
$i \in \mathcal C$ has $T_i = u$ with probability $p_i = 1 - e^{-h_i(u)}$, independently, and a
tie among $S \cup \{k\}$ resolves to $k$ with probability $h_k / (h_k + \sum_{i \in S} h_i)$ (4.4).
So the posterior over the tied set is

$$
P(S \mid \text{obs}) \;\propto\; \prod_{i \in S} p_i \prod_{i \in \mathcal C \setminus S}(1 - p_i)\;
\frac{h_k}{h_k + \sum_{i \in S} h_i}, \qquad S \subseteq \mathcal C .
$$

The replay draws $S$ by inverse CDF over the $2^{|\mathcal C|}$ subsets in a fixed order (by
bitmask of cause code) with $R_S$. That is at most $2^{J-1}$ terms, few for the $J$ the engine
fits. For a unit with $|\mathcal C| = 0$, which is every unit on data without shared times,
$S = \varnothing$ and $R_S$ is unused. Given $S$, $R_X$ is conditioned on the sub-interval that the
tie rule of 4.4 assigns to $k$ among $S \cup \{k\}$ at the unshifted jumps:
$R_X = a + (b - a) R_X^{\text{raw}}$ for that sub-interval $[a, b)$.

**Computing the levels (m8).** Levels are computed additively in hazard units, never as
$-\log V / e^{\eta}$:

- on the jump at $u$: $E^0 = \Lambda_0(u^-) + \delta / e^{\eta}$, with
  $\delta = -\log\!\big(1 - R(1 - e^{-h})\big)$, computed with `log1p` and `expm1`. A float sum
  never falls below its first term. The upper end can round onto $\Lambda_0(u)$, so one
  `nextafter` guard pulls it back inside $[\Lambda_0(u^-), \Lambda_0(u))$. The guard applies only
  at an atom. On a continuous baseline the jump interval is empty and the level is $\Lambda_0(T)$
  exactly, so no guard moves the zero-cell time;
- after a time $t$: $E^0 = \Lambda_0(t) + (-\log(1 - R)) / e^{\eta}$, which is at least
  $\Lambda_0(t)$;
- the censoring level on the unit scale in the same way, with $\eta_c(A, L)$.

With the inverse defined as the first atom where $\Lambda_0 > e$, a zero-strength draw compares the
very floats that define its interval. At $\gamma = 0$ the factor $e^{-\gamma U}$ is exactly 1.0.

**The censored unit's conditioning is the plan's mutation control.** With a plain $V_i$ in place
of $(0, S_i(C))$, a censored unit can draw an event before $C$ at zero strength, and the zero-cell
identity fails (T14a).

### 4.4 Which hazards move, and cause ties

- **Default (all causes).** Every cause gets $\gamma_k = \gamma$. The all-cause log-hazard moves
  by $\gamma U$, and the cause-specific shares $d\Lambda_k / d\Lambda$ at each time are unchanged.
  This is the law X91-C's default intends. It does not keep a unit's cause: Breslow baselines of
  different shapes can reorder the $T'_k$ under a common shift. The cause stays fixed only when
  the baselines are proportional, as T14b's constant hazards are.
- **`outcome_cause="j"`.** Only $\gamma_j = \gamma$. Every other cause-specific hazard is
  unchanged, and the latent time $T'_i$ for $i \ne j$ is bit-identical to its zero-strength value.
  In continuous time the cause-specific hazards add, so X91-C's within-node chain order
  (`X91-C-design.md` section 5) has no counterpart, and neither does its order mutation.
- **Cause ties.** When several $T'_k$ fall on the first atom, the cause is drawn with $R_X$ in
  proportion to the shifted jumps $e^{\gamma_k U}h_k$, by inverse CDF in cause-code order. This is
  the replay's stated tie convention at a shared atom. It is one grouped-time convention among
  several: at unit jumps $(1, 2)$ on one atom, the cause-1 probability is 0.2677 under it against
  0.3167 under an all-cause draw with shares (review, `scripts/tie.py`). The difference is second
  order in the jumps and appears only at shared atoms.
- **Zero strength.** At $\gamma = 0$ the tied set of 4.3 lands on the observed atom, the weights
  are the unshifted ones, and the conditioned $R_X$ picks $k$. Under the default law the shift
  scales every jump by the same factor, so if the same set stays tied, the same $R_X$ still picks
  $k$.

### 4.5 The event and censoring models read different treatments

The event latents are conditioned and inverted at the observed $A$. This is the shipped point
semantics (X91-C section 4.3): a flipped unit keeps the outcome process it had, and the outcome
reaches $U$ only through $\gamma$.

The censoring level is conditioned at $A$, where the observation was generated, and inverted at
$A'$ (4.2):

- **$A' = A$.** A censored unit keeps $C' = C$ exactly. An event unit's latent censoring stays at
  or after $T$, and it matters only when $\gamma U < 0$ moves the event later.
- **$A' \ne A$.** $C'$ is redrawn at $A'$. That is forced, as X91-C section 4.3 argues: the
  observed $C$ was generated under $A$, which depends on $U$ given $A'$. Keeping it would add
  informative censoring that the surface would report as confounding.

### 4.6 Behaviour off the grid and past the last time

- **Off the grid.** A Breslow baseline puts mass only on its observed atoms. So every replayed
  event time is an observed event time of that cause, and every replayed censoring time is an
  observed censoring time or $\tau$. The refit's grid (`engine.py:720`) is therefore a subset of
  the fit's grid, and its memory prediction (`engine.py:745-763`) is at most the fit's; the frozen
  plan of 4.7 keeps `largest_fold`.
- **Past the last time.** Past its last atom a baseline is flat, so a level beyond
  $\Lambda_0(\text{last atom})$ gives $T'_k = \infty$. Every unit with no replayed event or
  censoring by $\tau$ is censored at $\tau$. This is the data's own end of follow-up. It is at or
  after every target time and restricted horizon, and it keeps any follow-up past the last target
  time that the refit's hazard fits read (`engine.py:781-800` fit on every row).
- **Admin censoring under $\exp\{-\Lambda\}$.** The grouped form leaves mass
  $\exp\{-\hat\Lambda(\tau)\} > 0$ past $\tau$ even when the product limit reaches zero. So a cell
  with $\gamma U < 0$ can censor at $\tau$ a unit that had an event in uncensored data.
  `extended_share` counts those units (section 5), and the outcome-law text says so.
- **Continuous test models.** The same rule applies with $\tau$ the data's last time.

### 4.7 Rebuilding, preflight and refitting

The replacement is `dataclasses.replace(data, time=T', event=D', treatment=A')`. The time is
positive, finite and at most $\tau$, and every code lies in the declared set, so the container's
invariants hold by construction.

**Preflight (m8).** Before any cell, the surface runs the general path at $(s, \gamma) = (0, 0)$
and checks that it returns `time`, `event` and `treatment` array for array, as the truncation curve
proves its own replay first (`longitudinal/estimator.py:9756-9786`). A mismatch is a package
defect: every non-anchor cell records it as its failure, and the surface never reports a silent
shift.

**Engine guards.** The refit runs the engine's own guards on every cell:

- an event of each cause in each arm by the first target time;
- each arm followed to the last target time;
- the combined-jump check and the survival floor (`engine.py:698-718`, `812-826`).

A cell that trips one, or raises anything else, is a recorded `ReplicationFailure`, as on every
surface (`_simulated_confounding_longitudinal.py:793-809`). **Survival floor (m10).** A cell with
$\gamma > 0$ adds events and lowers late survival, so the "initial survival reaches zero"
`DataError` (`engine.py:819-826`) grows with $\gamma$. `progress.md` (2026-11-15) records it on 5%
of PR 2's subset refits. X6 PR A removes that `DataError`; until then such cells are recorded
failures, and the docs name the cause.

**Refit seed and folds (m4).** The engine stratifies both its outer folds and its inner selection
folds on the event code (`engine.py:273-279`, `739`, `779`), through one generator. A changed code
changes that code's permutation and every later draw: the later codes' permutations and all inner
folds. The inner draw runs on every fit, in sample included, and the default treatment selection
reads it (`engine.py:803-805`). On the sweep fit, which is in sample, one changed code moved the
selection's CV losses from (166.947, 166.867) to (166.543, 166.537), a near tie (review,
`scripts/offgrid.py`). Without a freeze, movement near the anchor would carry fold and selection
noise on every fit.

So:

- The stored estimator records its fold plan beside `_outer_folds` (`engine.py:646-648`): the outer
  labels, each outer fold's inner labels, and `_Initial.rng_state`. That state is the one needed,
  because no nuisance fit draws from the generator.
- A private `_frozen_plan` argument of `refit` uses those labels instead of drawing, and starts the
  off-grid diagnostic from that state. Learners read the seed through `seed_unset`, not the
  generator (`engine.py:767-768`).
- The surface passes the plan whenever the root seed is the fit's own, cross-fitted or in sample,
  and reports `refit_folds="original"`. Otherwise it refits at the root seed with fresh draws and
  reports `"redrawn"`.
- No fit output changes. A refit of the observed data under the plan equals the fit bit for bit
  (T14a), and a nonzero cell then moves only through its data.

## 5. The reading: exact identity, a law on the support, CAR up to the censoring model

**Identity (any models that pass section 2's numerical check).** At $\gamma = 0$ and $A' = A$,
the intervals of 4.3 give $T'_k = T$ for an event unit's cause. Its tied causes land on the same
atom, the conditioned $R_X$ picks $k$, and its untied causes land strictly after $T$. Its
censoring is at or after $T$, an event-first tie. A censored unit gets $C' = C$ and $T'_k > C$ for
every $k$. So the replayed data equal the observed data array for array, whatever the replay
models are. The preflight of 4.7 checks it at run time. The anchor stays the original estimate.

**Law (correct models).** Suppose the cause-specific hazards and the censoring hazard given
$(A, L)$ are the replay's models (grouped at any atoms, with the tie convention of 4.4), and
censoring is independent of the event given $(A, L)$. Then:

- The posterior draws of 4.3, the tied set included, recover latent levels and a tie uniform that,
  given $(L, A)$, have their prior law: iid $\mathrm{Exp}(1)$ levels and an independent uniform
  $R_X$. This is data augmentation: draw the latents from their exact posterior given the
  observation, integrate over the observation's law given $(L, A)$, and the prior returns. Rev 1
  forced every other cause past a shared atom, which is not that posterior (M1).
- The levels are independent of $U$, which is simulated independently of the data. Since $A$ is a
  function of $(A', U)$, conditioning on $(L, A')$ and $(L, A, A', U)$ is well defined.
- Hence, given $(L, A, A', U)$, the replayed event has cause-specific jumps
  $e^{\gamma_k U} h_k(\cdot \mid A, L)$ with ties resolved by the convention of 4.4. The replayed
  censoring has hazard $d\Lambda_c(\cdot \mid A', L)$ and satisfies
  $$
  C' \perp (T^{e\prime}, D', U, A) \mid (L, A') .
  $$
  This is coarsening at random given the replayed past, as in X91-C section 6. Here it holds for
  every unit at once, extended follow-up included.

The inversion step is the standard one for proportional-hazards times (Bender, Augustin and
Blettner 2005). The latent-time step is the cause-specific-hazard result of section 4.2. Both are
established, though neither was reread for this note. T14b and T14d check both exactly, shared
atoms included.

**Misspecified models (m2).** No error enters the zero cell. Elsewhere:

- censoring-model error enters where $A' \ne A$ and where follow-up extends;
- event-model error enters every unit in proportion to $\gamma$, and also wherever follow-up
  extends, at $\gamma = 0$ too. A flipped censored unit whose redrawn $C'$ falls past $C$ reveals
  event latents drawn from the fitted model's posterior beyond $C$.

That the error is first order in strength times fit error is a heuristic carried over from X91-C
section 3, not derived here. No theory here bounds the error. The surface claims no bound, and the
docs say so. Missing theory blocks only a quantitative claim, and none is made.

**A law on the support.** Every replayed unit has one positive time at most $\tau$ and one code.
An event requires $T^{e\prime} \le C'$. The treatment is one of the two arms.

**What each cell reports (m3).** The three shares X91-C added are redefined per unit on a
continuous-time fit. On a survival panel they stay per person-node, and the docstrings say which.

- `censoring_redrawn_share`: units with $A' \ne A$, whose censoring time was drawn at $A'$, over
  all units. `None` without a censoring model.
- `extended_share`: units with $T' > T$, over all units. These are exactly the units whose
  replayed record reads past their observed one: a censored unit followed past $C$, an event unit
  pushed to a later event or to censoring, and a unit censored at $\tau$ that had an event in the
  data.
- `new_event_share`: replayed events whose time or cause differs from the unit's observed event,
  including units that had none, over replayed events. `None` when the cell has no event.

Movement includes the replay models' error at those units. The correct-model control (T14e) shows
that error is zero when the models are right.

## 6. What is estimated, how it is reported, and the calibration scale

**Estimate and movement.** Each cell reports `estimate = psi` of the named estimand, refitted, and
`displacement = refit.inference_value - original.inference_value`
(`_simulated_confounding_longitudinal.py:784-785`), so:

- **Risks, risk differences, restricted means and their differences** move on the estimate's own
  scale (`estimate_difference`). `inference_value` is `psi` there: no transform is set
  (`influence.py:1543-1551`; `survival/result.py:412-462`, `536-543`).
- **`rr_regimen`** moves on `log_ratio` through `log_psi` (`survival/result.py:544-556`).

**Grid and validation.**

- The grid stays required, as on every surface.
- Treatment strengths are flip shares in $[0, 0.5]$.
- Outcome strengths are signed finite log-hazard shifts per unit of $U$, any real. The
  survival-panel branch already skips the binomial $[0, 0.5]$ check
  (`_simulated_confounding_longitudinal.py:456-461`). Here the message names the log-hazard scale.

**Calibration.** "As strong as $X$" reads: shifts the cause-$k$ log-hazard by as much as one
standard deviation of $X$, given the other baseline covariates and the treatment. It is the
coefficient of $\tilde X$ in the replay's own cause-$k$ Cox fit. That is the same design and the
same fit the shift is applied in, as X91-C section 8 does with its pooled logistic model.

- **Rows.** One row per cause on the default law, with the cause label in `component`. One row
  (cause $j$) under `outcome_cause=`. One row on a one-cause fit. Every plot mark carries its
  cause.
- **Treatment rows.** Unchanged: `_binary_calibration` of $A$ on $\tilde L$.
- **Not converged or failed.** A Cox fit that did not converge gives NaN with a Cox-worded method.
  The logistic `SEPARATION_METHOD` and `NONCONVERGENCE_METHOD` texts
  (`simulated_confounding.py:1453-1456`) do not describe a partial likelihood.
- **Family.** The row records `family="hazard"`, a new value of
  `ObservedConfounderCalibration.family` (section 7). Its method text is "coefficient of the
  standardized covariate in the replay's Cox model of cause k (log-hazard ratio per standard
  deviation)", and its role is `"outcome"`.

**Result fields.**

- `treatment_family="binary"`, `treatment_components=()`.
- `outcome_family` is `"survival"` (one cause) or `"competing_risks"`, the values PR 1's
  configuration uses (`validation/_interpretation.py:507`). The survival-panel surface switches to
  the same values (M2, section 7), so no surface reports `"binomial"` for a time to event.
- `held_decision=False`, `refit_folds` as in 4.7, `replay_models`, `coupling_seed`,
  `outcome_cause`.
- `weight_report` is the unweighted report: the container has no weights.
- `n_repeats=1`.
- `treatment_law` is the binary sentence.
- `outcome_law` names the log-hazard shift, which causes it moves, the coupling, the cause-tie
  convention, the redrawn censoring at $A'$, and the censoring at the data's last time.
- Docstrings of `SimulatedConfoundingCell` (`simulated_confounding.py:205-216`) and
  `SimulatedConfoundingResult` (`295`, `379-387`) gain the continuous-time reading of each field,
  share denominators included.

**Summary and plot text (M2).** The summary's law sentence comes from `_surface_laws`
(`sensitivity/_summaries.py:1319-1349`). Its else branch reads `TEXTS["law_outcome_binomial"]`
(`_summary/vocabulary.py:4208-4211`), "the outcome flips for a share of units". Today the
survival-panel surface prints that false sentence, and the continuous surface would print it too.
PR 3 adds two vocabulary entries and branches on them:

- `law_outcome_panel_hazard`: each unit's per-node event log-odds shifts by the outcome strength
  times its value of the simulated cause; censoring is redrawn where the treatment changed;
- `law_outcome_continuous_hazard`: each unit's cause-specific log-hazards (all causes, or the named
  one) shift by the outcome strength times its value of the simulated cause; event and censoring
  times are redrawn from the replay's Cox fits, and censoring is redrawn where the treatment
  changed.

The plot's axis label and the calibration unit word branch the same way (section 7).

**Descriptive only.** No verdict and no registry row. `assess()` reports it with the shipped
`_simulated_item`. No sign or monotonicity claim is made for the estimate. X91-C rev 2.1 dropped its
direction check because a treatment flip alone attenuates a contrast. The sign check of T14c reads
the replayed data, not the estimate.

**Cost.** There is one refit per non-anchor cell: $|\text{treatment}| \times |\text{outcome}| - 1$.
The replay itself is $J + 1$ Cox fits per surface, then $O(n \log M)$ searches per cell. It never
holds an $(n, M)$ array, because each inversion runs on the one-dimensional baseline.

| fit | per refit | 3 x 3 grid (8 refits) |
| --- | --- | --- |
| sweep fit, n = 300, in sample, one Cox per hazard | 0.09 s | under 1 s |
| default, n = 1,000, cross-fitted | about 5 s (`tests/studies/continuous_survival.py:15`) | about 40 s |
| default, n = 4,000, cross-fitted | 60 to 120 s | 8 to 16 min |

Refits run one after another, so peak memory is the fit's (section 4.6).

## 7. Code

- New `sensitivity/_simulated_confounding_continuous.py`:
  - `continuous_survival_simulated_refusal(result) -> Refusal | None` (the stored estimator and
    data);
  - `validate_continuous_request(...)` (section 1);
  - `fit_replay_models(data, coded_treatment) -> ContinuousReplayModels`, with the numerical check
    of section 2;
  - `observed_levels(models, data, uniforms) -> Levels` (section 4.3, the tied-set draw included),
    computed once per surface;
  - `replay_cell(models, levels, data, latent, treatment, strength, cause) -> (data', shares)`;
  - `continuous_surface(result, estimand, grid, request, random_state) -> SimulatedConfoundingResult`,
    with the preflight of 4.7 and a cell loop shaped like `longitudinal_surface`
    (`_simulated_confounding_longitudinal.py:691-854`).
- `simulated_confounding.py:1891`: route a continuous-time fit to `continuous_surface` in place of
  `refuse_continuous_survival`. Update the module and function docstrings.
- `simulated_confounding.py:140`, `152`: `ObservedConfounderCalibration.family` widens from
  `Literal["binomial", "gaussian"]` to add `"hazard"`, and its docstring entry from
  `{"binomial", "gaussian"}` to `{"binomial", "gaussian", "hazard"}` (n4).
- `_simulated_confounding_request.py:206-235` (`_refuse_longitudinal`): a continuous-time result
  returns `continuous_survival_simulated_refusal(result)` and stops the point rules, as a
  longitudinal one does. `simulated_confounding_refusal` (`1182-1195`) returns after the fit-wide
  rules for it.
- `_simulated_confounding_longitudinal.py:825-826` (M2): the survival-panel result reports
  `outcome_family="competing_risks"` on a competing panel and `"survival"` on a survival panel, in
  place of `data.family` (`"binomial"`). Its outcome calibration rows keep `family="binomial"`,
  because they are logistic coefficients. The plot and summary read their method,
  `REPLAY_HAZARD_METHOD` (`_simulated_confounding_survival.py:670-673`).
- `sensitivity/_summaries.py:1319-1349` (`_surface_laws`): before the Gaussian and binomial
  branches, `outcome_family in {"survival", "competing_risks"}` selects
  `law_outcome_panel_hazard` when `treatment_family == "longitudinal"`, and
  `law_outcome_continuous_hazard` otherwise. `_summary/vocabulary.py` (beside `4204-4220`) gains
  the two entries of section 6.
- `survival/engine.py`: the fold plan of 4.7 (`_initial` `730-779`, `_fit_data` `646-648`,
  `refit` `568-601`).
- `_continuous_survival_family.py`: delete `_SIMULATED` and its `_BY_OPERATION` entry. Rewrite the
  module docstring (lines 7-14), the `continuous_survival_refusal` Returns entry (`143-147`) and the
  doctest (`151-155`, which asserts `'X101'`).
- `assessment.py`:
  - `_continuous_survival_sensitivity_rows` (`5091-5111`) skips `simulated_confounding`, and
    `SensitivityFacade._declared` (`5190-5191`) adds a live row: `execution="refit"`,
    `deterministic=False`, `cost="expensive"`, `requires_arguments=("grid", "estimand")`,
    `accepts_random_state=True`, `requires_replay="refit_nuisances"`, available unless the
    fit-wide refusal fires.
  - `_estimand_candidates` (`5663-5672`) returns `tuple(result.estimates)` for a continuous-time
    fit before it reads `_eligible_binary_parameter_names`.
  - `_dispatch` (`5942`) already requires the row for every continuous operation but the E-value.
  - Comments at `681`, `5094` and `5113`.
- `plotting/_confounding.py`:
  - `_outcome_label` and `_outcome_short` (`801-816`) branch on the survival `outcome_family`
    values: "Shift of each cause-specific log-hazard per SD of the simulated cause" (or "of the
    log-hazard of cause j") on a continuous surface, and "Shift of the per-node event log-odds per
    SD of the simulated cause" on a survival panel.
  - `_calibration_marks` (`840-883`) places outcome rows with `family="hazard"` or with method
    `REPLAY_HAZARD_METHOD` on that axis, one mark per cause, labelled with the cause. Its unit
    word reads "log-hazard coefficient" or "log-odds coefficient" for them in place of "share of
    predictions changed" (`856`), and its docstring (`840`) says so.
- `tests/unit/_capability_sweep_support.py:2266-2269`: both continuous kinds add
  `"simulated_confounding"` to `must_run`. The sweep's estimand comes from the row's first
  candidate (`_estimand_choice`, `2309-2320`), a `cif_regimen` risk. The sweep grid `_GRID`
  (treatment `(0, 0.22)`, outcome `(0, 0.17)`, `_simulated_confounding_support.py:56`) gives 3
  refits per kind. The `+restricted` kind exercises a replay to a restricted horizon.
- `tests/unit/test_continuous_survival_assessment.py:55`, `247-250`, and
  `tests/unit/test_continuous_survival_refute.py:544-547` (the X101 refusal tests) turn into
  run-and-agree tests.

## 8. Checks (T14)

Most checks run on the sweep fit (`fit_continuous_survival`, n = 300, in sample, one main-terms Cox
per hazard). There the replay's cause and censoring fits give the estimator's own in-sample
hazards up to rounding: a Cox fit does not change when a column is rescaled, and `CoxHazard`
standardizes internally (`cox.py:178-181`). The sweep fit still selects its treatment model (the
default logistic and lasso library, `engine.py:803-805`), so its refits depend on the inner folds
(4.7). New file `tests/unit/test_simulated_confounding_continuous.py`.

| id | check | witness or mutation control |
| --- | --- | --- |
| T14a identity | on the sweep fit, its restricted kind, a one-cause fit, an uncensored fit, `outcome_cause=`, and a fit with times rounded to 0.1 (event-event and event-censoring ties): the replayed data at $(s, \gamma) = (0, 0)$ through the general path equal `time`, `event` and `treatment` array for array, and the preflight passes. The anchor cell equals the original estimate. A refit of the observed data under the fold plan equals the fit bit for bit (every psi, se and record field, `off_grid_share` included), in sample and cross-fitted. Treatment-only cells $(s > 0, \gamma = 0)$: every non-flipped unit's $(T, D)$ is bit-identical, and a flipped unit's event time is unchanged unless its redrawn censoring comes first | **mutations:** a plain uniform for a censored unit's latent event level draws an event before $C$ at zero strength (the plan's control); a plain $V_c$ for an event unit censors it before $T$; $S_c(T)$ in place of $S_c(T^-)$ for an event unit's censoring breaks the rounded fit at event-censoring ties; a plan without the generator state fails the bit-for-bit refit on `off_grid_share` (0.5177 against 0.435 to 0.508 under other states, review); a redraw applied to every unit fails the treatment-only witness. Each must fail |
| T14b known hazards | true models with constant cause hazards $\lambda_k e^{\beta^\top x}$ (continuous, proportional baselines) and no censoring, supplied through the model seam: at every $(\gamma, U)$, $T' = \min(T e^{-\gamma U}, \tau)$ to relative $10^{-12}$, and $D' = D$ exactly where $T e^{-\gamma U} \le \tau$ (else $D' = 0$). Under `outcome_cause="j"`, $T'_j = T_j e^{-\gamma U}$ and each other cause's latent time is bit-identical | **mutations:** a sign flip of $\gamma$ ($T e^{+\gamma U}$) fails at once. A named-cause law that shifts every cause moves the other causes' latent times |
| T14c sign | on the sweep fit at treatment strength 0, $\gamma = \pm 0.5$: the correlation of $U$ with the replayed any-cause event indicator by the last target time has the sign of $\gamma$, at the fixed seed, with a margin recorded in the test | **mutation:** the $\gamma$ sign flip reverses it |
| T14d exact discrete law | a step law written in the test: 3 atoms per cause, 2 causes, **one atom shared by both causes**, censoring atoms (one shared with an event atom) whose hazard depends on $A$, a binary $L$, flips. At fixed $U$, enumerate every observed outcome with its probability, integrate the conditional uniforms of 4.3 (tied set included) in closed form, and push them through the coded inversion on stratified uniforms. Assert to $10^{-12}$ that $P(T' = u, D' = k \mid L, A, A', U)$ equals the grouped law with jumps $e^{\gamma_k U}h_k(u \mid A, L)$ and the tie convention of 4.4, and that $P(C' = u \mid L, A, A', U, T^{e\prime})$ equals the censoring law at $A'$ and does not depend on $U$, $A$ or $T^{e\prime}$ | **mutations:** rev 1's conditioning (every other cause after the shared atom) fails the event law at the shared atom. Reading the event model at $A'$ fails the event law for flipped units at $\gamma = 0$. Conditioning $V_c$ at $A'$, which keeps the observed censoring when the arm flips, fails the censoring law |
| T14e correct-model control | simulate from proportional hazards with censoring depending on $A$ at n = 2,000, replay with the true continuous models at treatment strength 0.3 and $\gamma = 0.5$, and split by arm. Fit each replayed cause hazard on $(A, L, U)$ with the **observed** $A$, which the event reads; the $\lvert t \rvert$ of $(\hat\beta_U - \gamma)$ stays below 4. Fit the replayed censoring on $(A', L, U)$; the $\lvert t \rvert$ of $\hat\beta_U$ stays below 4. Both are conditionally correct, because $A$ is a function of $(A', U)$. This mirrors X91-C rev 2.1 check 5 | **mutations:** the event model read at $A'$, and $V_c$ conditioned at $A'$, each push their $\lvert t \rvert$ past 8 |
| T14f calibration | each outcome row equals the standardized coefficient from an independent Newton fit of the Breslow partial likelihood written in the test, to $10^{-8}$, on a covariate whose SD is far from 1 (about 5). A covariate that does not enter a cause's hazard reads within 3 SE of 0 on the T14e law | **mutation:** the code reading the raw covariate in place of $\tilde X$ fails the per-SD equality |
| T14g refusals and arguments | the hand-built result without estimator or data is refused, with the same record from the call, the facade and the row. Each malformed argument of section 1 raises its `ValueError`. Outcome strengths may be negative; a treatment strength of 0.6 raises. A replay model with an overflowing $\eta$ is marked failed and every non-anchor cell records it | the sweep's row and call agreement |
| T14h seeds, shares, failures | the same root seed gives identical cells. An explicit other seed reports `refit_folds="redrawn"`; the fit's own seed reports `"original"` on the in-sample sweep fit. The anchor cell reuses the fit and reports `None` for the three shares, as the survival-panel anchor does; the zero-strength replay itself gives each share exactly 0 (implementation deviation 2, accepted in `pr3-impl-review.md`). The shares are positive on the sweep fit at $(0.22, 0.17)$. No cell of the sweep grid fails, the survival floor included | nonzero witness: at least one refit psi differs from the original |
| T14i plot, summary and sweep | `plotting.confounding(surface)` draws with the hazard-scale label and one outcome mark per cause, and the summary prints `law_outcome_continuous_hazard`. On the survival-panel surface (the `_panel` and `_hazard_ltmle` fixtures of `test_simulated_confounding_survival.py`) the plot reads the per-node log-odds label, the calibration unit word is "log-odds coefficient", the summary prints `law_outcome_panel_hazard`, and `outcome_family` is `"survival"`. The sweep's `must_run` gains `simulated_confounding` | **mutation:** the binomial label or the binomial law sentence on either surface fails. The sweep's `must_run` is the row witness |

**Not run.** No registered validation study. No shipped simulated-confounding surface has one, and
this surface claims no coverage or bound (plan section 8: "none (descriptive)"). There is no
comparator: no package runs this replay, and that does not block (architecture invariants, theory
and comparators). CI cost is about 30 refits of the n = 300 fit plus a few cross-fitted ones, a few
seconds in the fast tier.

## 9. Docs and roadmap

- `docs/technical-reference/continuous-time-survival.md:188`: the row runs, descriptive, with the
  cost of section 6, the survival-floor failures until X6 PR A, and a link to the new subsection.
  The witnesses paragraph names the new test.
- `docs/technical-reference/validation-methods.md`: a `#### Continuous-time survival replay`
  subsection after "Survival and competing-risk replay" (`1632`). It covers:
  - the grouped representation and where its gap bites (late atoms, treatment-only cells too);
  - the per-cause latent times, their conditioning table and the tied-set posterior;
  - the cause-tie convention at shared atoms;
  - the identity and law statements of section 5, with the misspecification sentence;
  - the censoring at $\tau$;
  - the calibration scale;
  - the shares and their denominators;
  - the survival-floor failures and the X6 PR A dependency;
  - an item / law / witness table in the shape of the panel one.

  The panel subsection says that its outcome family now reads `"survival"` or `"competing_risks"`,
  and that its plot and summary state the log-odds law.
- `docs/user-guide/survival.md`: one plain-words paragraph where the continuous-time assessment is
  described: what the surface does, that it moves no verdict, and its refit cost. The page is not
  rewritten, so the reader review does not run.
- `docs/api/plotting.md`: the continuous-time surface draws through `plotting.confounding`.
- `docs/roadmap.md` X101 (`863-886`) and summary row (`88`): PR 3 marks part (b) delivered in
  `roadmap-delivered.md`. Whichever of PR 2 (part (d), blocked on X6 PR A, `progress.md`
  2026-11-15) and PR 3 merges last removes X101 and its summary row.
- Docstrings: `simulated_confounding` Parameters (`result`, `estimand`, `outcome_cause`) and Notes;
  `ContinuousSurvivalResult` Notes (`survival/result.py`, the sentence "The simulated common cause
  and every other sensitivity analysis refuse").
- `python -m tests.prose`, judged findings, `--update`, reasons in `tests/prose-report.md`;
  `nox -s docs`.

## 10. Theory ledger

| claim | backing | status |
| --- | --- | --- |
| zero-cell identity | the construction (4.3), any models that pass the numerical check of section 2; preflight at run time | exact; T14a |
| replayed law under correct models: shifted cause-specific jumps with the stated tie convention, CAR given $(L, A')$ | data augmentation with the exact tied-set posterior; inversion of proportional-hazards times (Bender et al. 2005); the cause-specific hazards determine $(T, D)$ (Prentice et al. 1978) | established; T14b, T14d (shared atoms included), T14e |
| grouped form at a Breslow atom | Prentice and Gloeckler (1978) | established. It differs from the engine's product limit by $h^2/2$ per atom wherever the replay draws, which matters at late atoms with small risk sets (section 3) |
| cause-tie convention at a shared atom | a stated convention, proportional to the shifted jumps | definitional. Other grouped-time conventions differ at second order, at shared atoms only |
| calibration "as strong as $X$" | the coefficient in the same fit and design | definitional; T14f |
| size of the error under misspecified replay models | none; "first order in strength times fit error" is a heuristic | missing. It blocks only a bound, and none is claimed |
| direction or monotonicity of the estimate's movement | none | not claimed (X91-C rev 2.1 dropped it) |
| linear-remainder audit | not applicable: no estimator, mechanism or reduced regression changes; every cell is the shipped engine | n/a |

## 11. Decisions on the rev 1 open questions

Each follows the review's answer.

1. **Folds.** Freeze the full plan (outer labels, inner labels per outer fold, `_Initial.rng_state`)
   on every fit, in sample included, when the root seed is the fit's own; report
   `refit_folds="original"` there and `"redrawn"` otherwise (4.7).
2. **Representation.** Grouped $\exp\{-\Lambda\}$, with its late-atom gap stated (section 3). The
   product limit is not capped. The cloglog-of-product-limit variant is recorded and declined for
   PR 3 (section 3).
3. **Competing-risk construction.** Per-cause latent times with the exact tied-set posterior
   (M1 (a)). Rev 1's claim that this gives "the same law" as an all-cause draw with shares was
   false at shared atoms: the two are different tie conventions there (4.4). Its claim that a
   common shift keeps the cause holds only for proportional baselines (4.4).
4. **Calibration rows.** One row per cause with the cause label in `component`,
   `family="hazard"`; only cause $j$'s row under `outcome_cause=`; every mark carries its cause
   (section 6).
5. **Shares.** Redefined per unit, with `extended_share` as $T' > T$ and each denominator stated
   (section 5), and per-family docstrings.
6. **Arguments that do not apply.** `ValueError`, as on the longitudinal surface; the PR body
   records the deviation from plan section 3.5 (section 1).
7. **Survival-panel defect.** Fixed in PR 3: `outcome_family`, plot label, calibration unit word
   and summary law sentence (sections 6, 7, T14i).
8. **Roadmap.** PR 3 marks part (b) delivered. Whichever of PR 2 and PR 3 merges last removes X101
   and its summary row (section 9).

No question is left open. The implementation review checks the tied-set draw (4.3) and the
preflight (4.7).
