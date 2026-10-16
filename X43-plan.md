# X43 plan: categorical incremental policies

## Rev 2 (2026-10-16; binding; supersedes conflicting text in sections 1-8)

Resolves `reviews/x43/X43-plan-review.md` (1 blocker, 4 majors, 9 minors, 4 nits). All adopted,
none rejected. Rev 1 is kept as `_x43_plan_rev1.md`.

| finding | disposition | sections superseded |
| --- | --- | --- |
| 1 blocker: no fast test moves the softmax fluctuation | adopted: witness C1t (below); M5, M6 reassigned to C1t; C4 also run with non-saturated learners; design test asserts nonzero median $\lvert\epsilon_g\rvert$ in the cross-fitted point cells, which the evidence page names as the softmax evidence | 4.1, 4.2, 5.3 |
| 2 major: `dropout_ignored` cannot fail | adopted: replaced by X19's complete-case control (`censoring_complete_case`, `tests/studies/longitudinal_incremental_dropout_properties.py:18-19, :182-190`): fit the never-dropout rows without a censoring model; the design test computes the exact complete-case limit and sizes n so the bias exceeds 2 SE with pass probability at least 0.90. The 4.1 rule becomes "the complete-case functional differs from $\psi$ by more than 0.01" and "dropping the censoring factor changes the IC by more than 1e-2 at some support point" (M8) | 4.1, 5.2 |
| 3 major: all-categorical vector treatments open silently | adopted, option (a): ship. An all-categorical vector is one categorical treatment over its observed tuples (`data/causal_data.py:293-297`; node kind `"categorical"`, `longitudinal/data.py:1695-1708`), so the tilt over tuples is the same estimand under a relabelling. Mapping keys are the tuples. Witness C13: the vector fit equals the fit on the combined categorical column, estimate and IC to 1e-12, point (pattern of `tests/unit/test_point_vector_treatment.py:1035-1042`) and one node variant. Mixed and continuous vectors keep their refusals. Docs state tuple keys | 1.3, 1.4, 4.1, 6 |
| 4 major: default name "natural course" on an all-equal mapping | adopted: `"natural course"` only when every declared factor is 1 (scalar 1.0 or a mapping of 1s). Otherwise the `"odds a x2, b x2"` form. Scale equivalence is tested on resolved factors only (`natural_incremental_means`, references) | 1.2 |
| 5 major: binary mapping naming level 0 untested | adopted: on two levels the binary branch uses $\delta = f_1/f_0$ from the resolved factors (a division; `Incremental(d)` and `{level1: d}` resolve to $(1, d)$ and stay bit-identical). C5 adds `{level0: 0.5}` and `{level0: 2.0, level1: 4.0}`, each equal to `Incremental(2.0)` and to the general formulas called directly, to 1e-12, point and node. Mutation M11: binary branch ignores factor 0 | 3.1, 4.1, 4.2 |
| 6 minor: mechanism share for the dropped-term control | adopted: law P is designed so the contrast's mechanism share is at least 0.35 (design test asserts; coverage limit then below 0.90). Same for law L if a longitudinal dropped-term cell is declared | 5.1 |
| 7 minor: one-fold L is biased | adopted: one fold is a reported family `in_sample_fit`, as X19 | 5.2 |
| 8 minor: strata cells promised | adopted: add a stratified cross-fitted K = 3 cell to study P (exercises the stratified softmax). `delta=`, weights, clusters: evidence is "fast-tier exact laws and C1t" | 1.3, 5.2 |
| 9 minor: docs list | adopted: add `scope-and-refusals.md:551` (incremental estimands on multi-arm), `:99` (intermediate with multi-valued incremental), `:459` (variance formula); `technical-reference/evidence.md:62-63, :389`; `architecture-invariants.md:595-604`; `references.md:1864`; `method-evidence/index.md`. The rev-1 `:545` is `:551`. `release-notes-0.1.3.md` stays | 6 |
| 10 minor: `intermediate=` alternative text | adopted: text names `Incremental(delta)` or `Incremental({level: factor})`; K > 2 case added to the e2e refusal test | 1.4, 4.1 C9 |
| 11 minor: `test_longitudinal_mixed_node.py:535` | adopted: it is the AST registry `_LEVEL_READERS`. Remove the `refuse_multi_arm_tilt_node` entry; register the factor resolution in `_resolve_plan` and `_ipsi_node_row` with reasons; confirm the mixed-node refusal (`regimen.py:1207-1209`) runs before the new read | 4.1 C9 |
| 12 minor: test-spec errors | adopted: `discrete_law_multi` labels are `("low", "mid", "high")`; tilts there are `T_a = {"mid": 4.0, "high": 0.25}` and `T_b = {"low": 3.0}` (T_b's positional and label resolutions differ on every key, which M10 needs). The law module computes the C6 and C7 thresholds and picks factors that meet them (C6 gap 0.0201 at (4.0, 0.25); C7 uses a g error large enough that the closed form exceeds 1e-3) | 4.1 |
| 13 minor: dropout products in the remainder | adopted: 2.3's rate condition adds the $\lVert\hat\omega_s-\omega_s\rVert\,\lVert\hat m_t - m_t\rVert$ products (Kim et al. Theorem 5.1 condition 4, as X19-plan line 76). Still products; verdict unchanged | 2.3 |
| 14 minor: `mechanism_score` shared with DR-TMLE | adopted: new `multinomial_mechanism_score`; `mechanism_score` untouched | 3.1 |
| 15 nit: C10 "attained" | adopted: assert the bound holds, and equals the binary pair at K = 2 | 4.1 |
| 16 nit: per-node resolution in `CausalStudy` | adopted: one `Incremental` applies to every node; a key absent at some node meets R2 there. Stated in 1.3 and the user guide; case added to C11 | 1.3, 4.1 |
| 17 nit: `IncrementalSupport.delta` type | adopted: `tuple[tuple[Hashable, float], ...]` | 1.5 |
| 18 nit: citation drift | adopted: the `.delta` readers are `_simulated_confounding_incremental.py:55`, `regimen.py:1017`, `validation/longitudinal.py:707`, `incremental.py:333`; the shape check is `_simulated_confounding_incremental.py:111` | 1.2, 3.1 |

### Rev 2.1 (re-review `reviews/x43/X43-plan-review-rev2.md`: implement; 2 minors adopted)

- Tilts on `discrete_law_multi`: `T_a = {"mid": 2.0, "low": 0.5}` (mechanism share 0.124) and
  `T_b = {"low": 0.25}` (0.131), meeting the 0.10 rule; M10 still fails with them. The factors
  (4.0, 0.25) are used for C6 only. Supersedes the finding-12 row's tilt choice.
- C1t item 3 on the missing-outcome law: the closed form adds
  $\sum_a \delta_a g_{0a}/D^* \cdot (\pi_{0a} - \hat\pi_a)/\hat\pi_a \cdot (\bar Q_{0a} - \bar Q^*_a)$
  under an estimated $\hat\pi$ (or the test passes the oracle $\pi$ and omits it).

### Rev 2.2 (RM42b merged as cleverly-tmle #344, 2026-10-16)

Categorical tilt fits are implemented code, so before their study registers they return results
labelled `experimental` (collected as Refusal conditions in the estimator's Preflight), not a
refusal. The study `categorical-incremental` adds a SupportRow in `src/cleverly/_support_rows.py`
for each cell it covers, plus a case in `tests/studies/support_cases.py`. Uncovered compositions
(for example `delta=`, weights, clusters with K > 2) stay `experimental`. R1 and R2 remain
`CapabilityError`/`DataError` (invalid declarations). Binary support rows are unchanged.

### Rev 2.3 (pre-queue design review `reviews/x43/X43-study-design-review.md`, 2026-10-16)

Study departures from section 5, accepted by the design review:
- Primary n is 8,000, not the rung rule's 2,000: the rule ignored the bias gate's 99% half-width and
  the joint pass probability of the 20 bias-gated primary rows (0.33 at 2,000; at least 0.95 at
  8,000 under every bias model the review tried). A larger n makes an inconsistent estimator easier
  to see, so this is not buying a pass.
- Longitudinal calibration n is 16,000; calibration R is 3,600 (arm-pooled family pass 0.966).
- `mechanism_term_dropped` and `binary_blip` carry a necessity verdict (pass when the 99% SE-ratio
  interval lies wholly below 0.93), the shared `score_necessity_rule` convention, in place of
  "no verdict".
- New family `mechanism_targeting` (review major): the law's frequencies are tilted along the T_a
  mechanism score by 2/sqrt(n), so the plug-in and an outcome-only-targeted estimate carry
  first-order bias and only the softmax mechanism fluctuation removes it. This is the gated cell
  that depends on the K > 2 mechanism update.

### New witness C1t (finding 1)

On `discrete_law_multi` (unstratified), its stratified variant and `discrete_law_mar_multi`
(`delta=`): main-terms multinomial logistic $\hat g$ and main-terms $\hat{\bar Q}$ (deliberately
non-saturated), tilts T_a and T_b. Assert:
1. both score equations solved below `tol` at the returned pair;
2. $\max\lvert\epsilon_g\rvert > 10^{-3}$ unstratified and stratified;
3. since $P_n = P_0$ and $P_n\varphi^* = 0$ at the solution, $\hat\psi^* - \psi_0$ equals the closed
   form $E_0[(m^* - m_0)(D^* - D_0)/D^*]$ at the targeted pair to the solver tolerance, and that
   value exceeds 1e-3;
4. rows of $g^*$ sum to one to 1e-12.
The stratified mechanism covariate is $(n, K, R)$ and stratifies along $R$; `stratify_columns`
is 2-D only (`submodel.py:1548-1564`), so a 3-D variant is added and C1t covers it.

Mutations reassigned: M5 (one-vs-rest unnormalised update) and M6 (uncentred covariate) must each
fail C1t by more than 1e-4. New M11 (binary branch ignores factor 0) fails C5.

---


Rev 1 (2026-10-16). Planner: cloud session k08mub (Opus, medium). Base: cleverly-tmle main
`cc34e6b7` (X19 merged as #342). Code inventory: `reviews/x43/inventory.md` (file:line at
`cc34e6b7`). Branch `claude/project-thread-k08mub` in both repos.

## 0. Sources

| source | locator | what it gives |
| --- | --- | --- |
| Kennedy (2019), *JASA* 114(526):645-656, DOI 10.1080/01621459.2017.1422737 | as read for X19 (arXiv:1704.00211v3; X19-plan section 0): Eq. (1); Theorem 1 (identification without positivity); Theorem 2 (EIF); Appendix Lemmas 2-4; Section 4.2 Algorithm 1; Theorem 3 | the binary odds tilt, its EIF, the remainder product form, the one-step estimator. The **published base** of the extension. Lemma 3 is stated for a general `Q` that depends on `P`; Lemma 4 computes the EIF of the binary `dQ_t`. |
| Kim, Kennedy and Naimi (2021), *J Causal Inference* 9(1), DOI 10.1515/jci-2020-0031 | as read for X19: Theorem 4.1, Appendix F Lemmas F.3-F.5 ("intervention distribution completely general") | the dropout weights; the general-`Q` lemmas carry over |
| code at `cc34e6b7` | `reviews/x43/inventory.md` | every binary assumption on an incremental path |

No new paper is needed. Each changed step is a standard step (finite partition, chain rule; see
section 2.4). The published-locator rule applies to the Kennedy locators X19 already cites; the
X19 plan records that the published version was not read and the arXiv numbering was used. This
row reuses those citations unchanged and adds no new locator.

## 1. Scope

### 1.1 The intervention

A categorical tilt multiplies the odds of each level against a baseline by a declared factor:

$$q_\delta(a \mid W) = \frac{\delta_a\, g(a \mid W)}{D_\delta(W)}, \qquad D_\delta(W) = \sum_b \delta_b\, g(b \mid W),$$

with $\delta_a > 0$ for every level. The family is scale-free (multiplying every $\delta_a$ by
$c$ changes nothing), so it has $K-1$ free parameters: the odds of level $a$ against level $b$
are multiplied by $\delta_a/\delta_b$. With $K=2$ and $(\delta_0, \delta_1) = (1, \delta)$ it is
Kennedy's Eq. (1) exactly. This is the exponential tilt of the categorical mechanism.

Rejected alternatives (best-option rule):
- one scalar $\delta$ applied to "treatment versus not" on a $K>2$ treatment: a special case
  ($\delta_a = \delta$ for every non-baseline level); expressible in the mapping form below.
- a risk-ratio tilt (`lmtp`): a different intervention; the roadmap forbids substituting it.
- cost-based reference policies: need a declared cost and an optimisation; not a natural
  extension of Kennedy's target.

### 1.2 Public API

`Incremental(delta=...)` keeps its scalar form and gains a mapping form:

| declaration | meaning | binary | categorical |
| --- | --- | --- | --- |
| `Incremental(2.0)` | odds of the second sorted level times 2 | unchanged | **refused**: `INVALID_DECLARATION` (text 1.4 R1) |
| `Incremental({"high": 2.0, "low": 0.5})` | $\delta_a$ for each named level; unnamed levels keep 1 | allowed; `{level1: d}` equals `Incremental(d)` | ships |

- Keys are the user's treatment labels (the encoding `CausalData.treatment_levels` and
  `LongitudinalData.treatment_levels[t-1]` report), resolved to arm codes at fit time.
- `__post_init__` stores the mapping as a tuple of `(label, factor)` pairs in insertion order, so
  the frozen dataclass stays hashable; each factor finite and $>0$; at least one pair; duplicate
  keys impossible (mapping). A new method `factors(levels) -> ndarray (K,)` resolves it: scalar
  on two levels gives `(1, delta)`; scalar on more than two raises R1; a mapping key that is not a
  level raises R2.
- Default name: scalar keeps `"odds x2"` / `"natural course"`; mapping gives
  `"odds high x2, low x0.5"` (pairs in declaration order, `:g` format) and `"natural course"`
  when every factor equals 1. A mapping whose factors are all equal but not 1 is the natural
  course too (scale-free); its default name is `"natural course"`.
- `delta` keeps its name: `float | tuple[tuple[Hashable, float], ...]` after normalisation.
  Every reader of `.delta` (inventory 10, 11, 13, 15) moves to `factors(levels)`; a scalar-only
  reader (`natural_incremental_means`, the default-name code) tests the resolved factors.

### 1.3 What ships

| surface | ships | evidence |
| --- | --- | --- |
| point `TMLE(incremental=[...])` on a $K$-level treatment, estimated mechanism | `ey_ipsi[...]`, `ate_ipsi[...]`, `influence_curve` intervals | study family P |
| same with `delta=` (missing outcome), strata, clusters, weights, cross-fitted nuisances, retarget/bootstrap | as the binary path ships each today | fast-tier exact laws; study cells where the binary study has them (section 5) |
| same with a declared known mechanism | no mechanism term (projection off the mechanism tangent space) | exact law |
| longitudinal `IPSI` with a tilt node of $K_t$ levels, beside label, rule and known-policy nodes | as X19 ships it at binary nodes, including dropout, survival, competing risks, cross-fitting, bands, MSM over cells | study family L |
| `LTMLE` with tilt nodes and a declared known mechanism (`_SequentialEstimator._resolve_tilts`) | reads the full declared matrix | exact law (T14 pattern) |
| `CausalStudy` `IncrementalMean` / `IncrementalEffect` on categorical point and longitudinal data | routes as today | T15-style test |
| diagnostics: `IncrementalSupport`, `IPSINodeRow` | generalised fields (1.5) | unit tests |

### 1.4 Refusals (exact texts finalised in implementation; each pre-fit, with a learner that raises if fitted)

| id | when | reason | text gist |
| --- | --- | --- | --- |
| R1 | scalar `delta` on a treatment or node with more than two levels | `INVALID_DECLARATION` | "a scalar odds multiplier names two arms; {subject} has {K} levels ({levels}). Declare one factor per level, for example Incremental({'{l1}': 2.0}), which multiplies the odds of {l1} against every unnamed level." No roadmap. |
| R2 | mapping key not a level | `INVALID_DECLARATION` (DataError) | names the key and the levels |
| R3 | mapping on a continuous or mixed node | existing `tilt_continuous_refusal` / `tilt_mixed_refusal`, unchanged | |
| R4 | simulated-confounding replay of a categorical incremental fit | whatever the categorical arm estimands get today (inventory 11: `treatment_family` has no categorical family), via the same refusal path; no new text | |

`multi_arm_tilt_refusal`, `refuse_multi_arm_tilt` and `refuse_multi_arm_tilt_node` are deleted
(CLAUDE.md compatibility rule); R1 replaces them. Unchanged refusals: `g_bounds` on incremental,
`targeting_scheme="fold"` (X61), `msm=` with point incremental, CTMLE/DRTMLE/composite
incremental, SDR tilts, baselines tilts.

### 1.5 Diagnostics

- `IncrementalSupport.guaranteed = (min δ / max δ, max δ / min δ)` over the resolved factors (with
  the implicit 1s). For binary this is today's `(min(δ, 1/δ), max(δ, 1/δ))`.
  `min_propensity` becomes the smallest entry of the $(n, K)$ mechanism; summary text "min g".
  `delta` field becomes the resolved factor tuple, keyed by level label (`tuple[tuple[str, float], ...]`).
- `IPSINodeRow` (validation/longitudinal.py:697-722): recover $\pi$ from $q$ by
  $\pi_a \propto q_a/\delta_a$ and the tilt factor $\delta_{A}/D$ with $D = 1/\sum_b (q_b/\delta_b)$.
  `propensity_degenerate` = share of at-risk rows with some $q_a \in \{0, 1\}$.

### 1.6 Out of scope

A risk-ratio categorical tilt (X12 owns `RiskRatioTilt`), a continuous exponential tilt
(Schindl, Shen and Kennedy), a data-tuned $\delta$, and new examples (X68 reviews examples last).

## 2. Theory

### 2.1 Point treatment

$\Psi(\delta) = E[m(W)]$, $m = \sum_a q_\delta(a \mid W)\bar Q(a, W)$. Identification is Kennedy's
Theorem 1 with the finite partition of $A$: consistency and exchangeability; no positivity,
because $q_\delta(a \mid W) = 0$ wherever $g(a \mid W) = 0$.

EIF (chain rule through $g$; the mechanism score of level $b$ is $1\{A=b\} - g_b$):

$$\frac{\partial m}{\partial g_b} = \frac{\delta_b\{\bar Q_b - m\}}{D}, \qquad
\sum_b \frac{\partial m}{\partial g_b}\,(1\{A=b\} - g_b) = \frac{\delta_A}{D}(\bar Q_A - m),$$

since $\sum_b \delta_b g_b(\bar Q_b - m)/D = m - m = 0$. Hence

$$\varphi = \underbrace{\frac{\delta_A}{D}(Y - \bar Q_A)}_{\bar Q\text{ score}}
         + \underbrace{\frac{\delta_A}{D}(\bar Q_A - m)}_{\text{mechanism term}} + m - \Psi
       = \frac{\delta_A}{D}(Y - m) + m - \Psi.$$

$K=2$ check: at $A=1$, $\frac{\delta}{D}(\bar Q_1 - m) = \frac{\delta(1-g)(\bar Q_1 - \bar Q_0)}{D^2}$;
at $A=0$, $\frac1D(\bar Q_0 - m) = -\frac{\delta g(\bar Q_1-\bar Q_0)}{D^2}$; together
$\delta(\bar Q_1-\bar Q_0)(A-g)/D^2$, today's term (incremental.py docstring). The clever
covariate is $h(a) = \delta_a/D \in [\min\delta/\max\delta, \max\delta/\min\delta]$: still no
division by $g$.

Missing outcome (`delta=`): the $\bar Q$ score gains $1\{\Delta=1\}/\pi(A,W)$; the tilt and the
mechanism term are unchanged (the tilt reads $P(A\mid W)$, observed for every row). Known
mechanism: the mechanism term drops (projection off the mechanism tangent space), and the curve
equals the known `Stochastic` regime curve at $q_\delta(g_0)$.

### 2.2 Remainder (exact)

$R = \Psi(\hat P) - \Psi(P_0) + P_0\hat\varphi$. Using $\hat\varphi = \frac{\delta_A}{\hat D}(Y - \hat m) + \hat m - \hat\Psi$:
$E_0[\frac{\delta_A}{\hat D}(Y - \hat m)\mid W] = \frac{D_0}{\hat D}(m_0 - \hat m)$ with $m_0$ the
tilted mean at $(g_0, \bar Q_0)$ and $D_0 = \sum\delta_b g_{0b}$. So

$$R = E_0\!\left[(\hat m - m_0)\,\frac{\hat D - D_0}{\hat D}\right]
    = E_0\!\left[(\hat m - m_0)\,\frac{\sum_b \delta_b(\hat g_b - g_{0b})}{\hat D}\right],$$

and $|\hat m - m_0| \lesssim \|\hat g - g_0\| + \|\hat{\bar Q} - \bar Q_0\|$ ($\hat D$ is bounded below
by $\min\delta$). The remainder is $O(\|\hat g-g_0\|^2 + \|\hat g-g_0\|\,\|\hat{\bar Q}-\bar Q_0\|)$:
second order, zero whenever $\hat g = g_0$, not doubly robust. With missing outcomes the second
factor gains the error of $\hat g\hat\pi$ against $\bar Q$, as in the binary
`test_remainder_ipsi_mar.py`.

**Linear-remainder verdict: not exposed.** No step fits a reduced regression or mechanism on an
estimated index, and $R$ has $(\hat g - g_0)$ as a factor of every term (LINEAR-REMAINDER-AUDIT.md
test: the remainder is a product with no term linear in one nuisance's error). Intervals ship under
the binary rate condition, now stated as
$\|\hat g - g_0\|(\|\hat g - g_0\| + \|\hat{\bar Q} - \bar Q_0\|) = o_P(n^{-1/2})$ with the
$L_2(P_0)$ norm over levels, and $\hat g$ bounded on the simplex (no lower bound needed).

### 2.3 Longitudinal

At tilt node $t$, $q_t(a\mid H_t) = \delta_{t,a}\pi_t(a\mid H_t)/D_t$. Kennedy's Lemma 3 holds for a
general $P$-dependent $Q$; only Lemma 4 changes. The EIF of $q_t(a\mid h)$ is (chain rule as 2.1)

$$\frac{1\{H_t=h\}}{p(h)}\cdot\frac{\delta_{t,A_t}}{D_t}\,(1\{A_t=a\} - q_t(a\mid h)),$$

which for $K=2$ is Lemma 4's $\delta(2a-1)(A-\pi)/D^2$ (checked: at $a=1$,
$\frac{\delta_A}{D}(A - q) = \delta(A-\pi)/D^2$ since $1-q = (1-\pi)/D$ and $q = \delta\pi/D$).
Summed against $m_t(H_t, a)$ and weighted by $W_{t-1}$ (Kim et al. Theorem 4.1 for dropout):

$$\text{mechanism term}_t = W_{t-1}\,\frac{\delta_{t,A_t}}{D_t}\{m_t(H_t, A_t) - \bar m_t(H_t)\},
\qquad \bar m_t = \sum_a q_t(a\mid H_t)\, m_t(H_t, a).$$

The tilt factor in $W_t$ becomes $\delta_{t,A_t}/D_t$ (cancelled form; never $q/\pi$). The
recursion, cross-fitting, dropout factor and `g_bounds` placement are unchanged. The remainder is
Kennedy's telescoped sum of per-node products, each carrying $(\hat\pi_t - \pi_t)$ through
$\hat D_t - D_t$ exactly as 2.2: second order; not the linear-remainder pattern.

### 2.4 Natural-extension record

| condition | how it is met |
| --- | --- |
| published base | Kennedy (2019) Eq. (1), Theorem 2, Lemmas 2-4 (binary); Kim et al. (2021) Theorem 4.1 for dropout |
| established argument | finite partition of $A$ into $K$ levels; the chain rule of a pathwise derivative through $g$ (the same argument as Lemma 4); Lemma 3 unchanged ("completely general" $Q$, Kim Appendix F) |
| no new fundamental argument | identification, the one-step and TMLE constructions, and Theorem 3's rate conditions are unchanged in form; the tilt stays bounded ($D \ge \min\delta$) |
| inherited conditions | the rate condition of 2.2, stated in the contract |
| written record | section 2 moves into `docs/technical-reference/point-treatment-tmle.md` and `longitudinal-tmle.md`, plus a verdict row in `natural-extension-verdicts.md` |
| own evidence | witnesses 4.1, study 5 |

## 3. Code

Inventory line numbers at `cc34e6b7`.

### 3.1 Point treatment

1. `interventions/incremental.py`
   - `Incremental`: mapping form, `factors(levels)`, default names (1.2).
   - `IPSISet`: `deltas` becomes `factors: tuple[tuple[float, ...], ...]` (one $(K,)$ tuple per
     tilt, arm-code order); `propensity` becomes $(n, K)$; `derivative` is removed (it was the
     binary $\delta/D^2$). New field `normaliser` $(n, R)$ = $D_r$. `values`, `weights` unchanged
     in shape. `evaluate` resolves factors with `factors(data.treatment_levels)` and reads the
     whole mechanism; `at(propensity)` takes $(n, K)$; `_tilt` computes
     $D = g\,\delta$ (matrix product), $q = g\,\delta/D$, $h = \delta/D$.
   - **Binary surface rule.** For $K=2$, `_tilt` keeps today's arithmetic on $g_1$ with $g_0 = 1 - g_1$
     (the complement, `evaluate` :341-346) so the binary arrays are bit-identical; the general
     branch runs only for $K>2$. Same rule in every dispatch below. Witness T16 checks it.
   - `blip_weight` is removed; callers use the general mechanism covariate.
   - `IncrementalSupport`, `check_incremental_support`: 1.5.
2. `fluctuation/mechanism.py`
   - `ipsi_mechanism_covariate` returns $(n, K, R)$: $H_{g,r}(a, W) = h_r(a)\{\bar Q^*_a - m_r\}$.
     For $K=2$ the solver below reduces it to today's $(n, R)$ difference column
     $H(1) - H(0) = \delta(\bar Q_1 - \bar Q_0)/D^2$.
   - New `solve_multinomial_mechanism(treatment_codes, g (n,K), H (n,K,R), weights, tol)`: the
     softmax submodel $g_\epsilon(a) \propto g(a)\exp(\epsilon^\top H(a))$, weighted MLE by damped
     Newton (gradient $\sum_i w_i[H(A_i) - E_{g_\epsilon}H]$, Hessian $-\sum_i w_i \mathrm{Cov}_{g_\epsilon}(H)$,
     concave), same `MechanismFluctuation` record, `TargetingFailure` vocabulary and convergence
     test as `solve_mechanism`. Rows stay on the simplex. Score at the solution equals the
     mechanism term because $\sum_a g_a H(a) = 0$ when $H$ is evaluated at the current $g$.
     `mechanism_score` gets the matching $(n,K)$ form. $K=2$ keeps `solve_mechanism` (logistic).
     Not `solve_armwise_bounded_mechanism`: one-vs-rest, unnormalised, DR-TMLE only.
3. `estimators/targeting.py:787-897` `solve_with_mechanism`: dispatch on $K$; pass arm codes and
   the $(n,K)$ mechanism.
4. `estimators/tmle.py`: drop `refuse_multi_arm_tilt` (:177, :3211); `_solve_mechanism`
   (:4500-4547) stratifies the $(n, K, R)$ covariate along $R$ (`stratify_columns` on the last
   axis). Check `_strata.refuse_absent_tilt_arms` (:159-187): the softmax score for level $a$ has
   no finite root when level $a$ is absent from a stratum, the same separation argument; rewrite the
   docstring, keep the loop.
5. `inference/influence.py:1912-2005` `ipsi_means`: mechanism term
   $h_r(A)\{\bar Q^*_A - m_r\}$ read from `observed` weights and the targeted predictions, for all
   $K$; for $K=2$ keep today's expression (binary surface rule). Docstring and variance
   decomposition generalised.
6. `estimators/_nuisance.py:593-603` `retilted`: $(n, K)$ mechanism.
7. `targets/builtin.py:746, :760`: drop `requires_binary_treatment` on `ey_ipsi`/`ate_ipsi`;
   `_IPSI_ID` assumption text generalised.
8. `sensitivity/_simulated_confounding_incremental.py`: compare `factors`/`normaliser` instead of
   `derivative`; `natural_incremental_means` tests resolved factors all equal; :108 shape check
   reads `(n, data.n_arms)` (still only reached for binary, R4).
9. Docs strings in `fluctuation/submodel.py` (:55-66, :102-122, :683) generalised; no code change.

### 3.2 Longitudinal

1. `longitudinal/regimen.py`: `Plan.tilt_deltas` per node becomes the resolved factor tuple or
   `None`; `tilt_delta(time)` becomes `tilt_factors(time) -> ndarray (K_t,)`; `with_tilts` takes
   $(n, K_t)$ mechanisms and attaches $(n, K_t)$ densities; `_resolve_plan` (:1010-1019) resolves
   factors against `data.treatment_levels[time-1]` (R1, R2); delete `refuse_multi_arm_tilt_node`.
   The binary surface rule applies to `with_tilts`.
2. `longitudinal/ipsi.py`: `tilt_propensities` returns $(n, K_t)$ (:131-132); `_weights` tilt
   factor $\delta_{A_t}/D_t$ (:191-193); `_recursion` mechanism term per 2.3 using
   `regression.initial_by_arm` $(n, K_t)$ and the attached density (:288-296). Binary branch kept
   bit-identical. Module docstring generalised.
3. `longitudinal/estimator.py:3965-3969`: read the whole declared matrix, not column 1.
4. `validation/longitudinal.py:697-722`: 1.5.
5. `study.py`: no logic change expected; the `_longitudinal_tilts` and axis code are name-based.

## 4. Tests (fast tier)

### 4.1 Exact-law witnesses

Laws: `tests/discrete_law_multi.py` (point, $K=3$, non-semantic labels) and
`tests/discrete_law_longitudinal_multivalue.py` (two nodes, three levels). Add
`tests/discrete_law_categorical_incremental.py` holding the tilted functionals by finite sums
(the tilt reads $g$ from the perturbed law, so complex-step Gateaux derivatives contain the
mechanism term without being told), and a censored variant of the longitudinal law (dropout after
each node, $\omega_t$ depending on history, quarter grid). Tilts: `T_a = {"high": 2.0, "low": 0.5}`,
`T_b = {"standard": 3.0}`, natural course, and per-node `(T_a, T_b)`.

Nonzero requirements, asserted in the law module (so a vanishing term cannot hide):
- each level's mechanism score coefficient $\delta_b(\bar Q_b - m)/D$ has absolute value $\ge 0.02$ on
  some positive-mass cell for every $b$ (point and every node);
- the mechanism term's share of EIF variance $\ge 0.10$ for `T_a` and `T_b`;
- $|\Psi(T_a) - \Psi(\text{natural})| > 0.01$, and `T_a` differs from the binary-collapsed tilt
  on the third level by more than 0.01 (so a "two columns only" implementation fails);
- dropping the censoring factor moves $\psi$ by more than 0.01.

| id | test | assertion |
| --- | --- | --- |
| C1 | point TMLE with oracle nuisances, each tilt | estimate equals the functional to 1e-12; IC equals the Gateaux derivative at every support point to 1e-10; mechanism score equation solved |
| C1m | point, `delta=` on `discrete_law_mar_multi.py` | as C1 |
| C1k | point, known mechanism | IC equals the known-`Stochastic` regime curve at $q_\delta(g_0)$ to 1e-12 (no mechanism term) |
| C1s | point, strata | as C1 per stratum, and an absent-level stratum refuses as today |
| C2 | longitudinal `IPSI` in sample with `CellMeans`, each tilt, uncensored and censored | estimate and IC as C1 |
| C2s | survival and competing variants (one three-level node law per family, quarter grid) | as C2 per horizon |
| C3 | cross-fitted longhand: numpy transcription of the training-fold recursion with an estimated **non-saturated** multinomial logistic $\hat\pi$ and linear $\hat m$, 5 folds | estimate, IC, pseudo-outcomes to 1e-12; $P_n$ of the mechanism term above 1e-3 (estimate-side witness) |
| C4 | identity: all factors equal | point and longitudinal (uncensored): estimate equals $\bar Y$ and IC equals $Y - \bar Y$ to 1e-12 |
| C5 | binary reduction: on binary data, `Incremental({level1: d})` and `Incremental(d)` | identical results (arrays equal); and the general $K$-ary formulas evaluated on a binary input (called directly) equal the binary branch to 1e-12 |
| C6 | collapsing identity: on the $K=3$ law, factors `{"high": d, "standard": d}` against baseline `low`, versus a binary fit on $1\{A \ne \text{low}\}$ | estimate and IC equal to 1e-12 in sample with saturated learners (the functional depends on the collapsed law only, so the nonparametric EIFs agree). Nonzero: with unequal factors the two differ by more than 0.01 |
| C7 | remainder: exact $R$ of 2.2 | $\hat g = g_0$ exact, $\hat{\bar Q}$ wrong: $P_0\hat\varphi + \hat\Psi = \Psi$ to 1e-12; $\hat{\bar Q}$ exact, $\hat g$ wrong: error equals the closed form $E[(\hat m - m_0)(\hat D - D_0)/\hat D]$ to 1e-12 and exceeds 1e-3 |
| C8 | softmax solver | brute-force grid of the weighted log-likelihood agrees with the Newton $\epsilon$; rows sum to one; for $K=2$ the softmax solver equals `solve_mechanism` to 1e-10 |
| C9 | refusals R1, R2 | exact strings, pre-fit, point and node; the deleted refusal tests (`test_incremental.py:194`, `test_ipsi_fit.py:143`, `test_ipsi_e2e.py:196-217`, `test_longitudinal_mixed_node.py:535`) are replaced |
| C10 | diagnostics | `IncrementalSupport.guaranteed` bound holds and is attained on the law; `IPSINodeRow` recovers $\pi$ and the factor on the exact law |
| C11 | `CausalStudy` | `IncrementalEffect` on categorical point and longitudinal data routes and matches the direct fit |
| C12 | known-mechanism `LTMLE` with a three-level tilt node | equals the hand-built `Stochastic(density_kind="known")` fit to 1e-12 |
| T16 | binary surface | replay the first 5 replicates of `npcausal-incremental`, `npcausal-stratified-incremental`, `longitudinal-incremental` and `longitudinal-incremental-dropout` (Python side): max abs diff 0.0 locally, `rtol=1e-12` in CI |

### 4.2 Mutation controls (monkeypatch; hash-verified backup first; each must fail its test by more than 1e-4)

| id | mutation | fails |
| --- | --- | --- |
| M1 | drop the mechanism term (point and node) | C1/C2 IC |
| M2 | binary blip on $K>2$: mechanism term built from columns 0 and 1 only | C1/C2 IC |
| M3 | $\delta_A$ replaced by the largest factor for every row | C1/C2 |
| M4 | $D$ without the factor on one level | C1 estimate |
| M5 | one-vs-rest unnormalised mechanism update (armwise) instead of softmax | C1 (scores or rows off the simplex) |
| M6 | mechanism covariate not centred: $h(a)\bar Q_a$ in place of $h(a)(\bar Q_a - m)$ | C1 IC and C8 |
| M7 | node 2 reads node 1's factors | C2 per-node tilt |
| M8 | censoring factor dropped from $W_t$ | C2 censored (the dropout control) |
| M9 | known-mechanism path keeps the mechanism term | C1k, C12 |
| M10 | factor keys resolved by position instead of label | C1 on the non-semantic-label law |

## 5. Registered study `categorical-incremental` (Python only, cloud)

No comparator: `npcausal::ipsi` is binary only (it covers the $K=2$ reduction, already X19's
evidence), and `imtp` 0.1.0 omits the derivative term (roadmap). A missing comparator never
blocks (architecture-invariants "Theory and comparators"). The page says so.

### 5.1 Laws (exact enumeration; truths by finite sums; asserted in the design test to 1e-12)

- **Law P** (point): $W$ with 4 values, $A$ with 3 levels, $Y = \mu(A, W) + N(0,1)$; $g$ in
  $[0.08, 0.7]$, every level's mechanism coefficient nonzero (4.1 rule).
- **Law P0** (sharp null): $\mu$ free of $A$, so every tilt contrast is zero and the mechanism term
  vanishes; used for `type_i_error`.
- **Law L** (longitudinal): two nodes of three levels, binary $L_2$, $W$ binary; continuous $Y$ as
  law P; dropout after each node with $\omega_t \in [0.85, 0.97]$ depending on history.
- **Law L0**: law L with no dropout (uncensored primary).

Tilts: `T_a = {"b": 2.0, "c": 0.5}`, `T_b = {"b": 0.5, "c": 2.0}`, natural course; contrasts
against natural course. Learners: saturated cell means (consistent on the laws), the
categorical analogue of the X19 learner.

### 5.2 Cells

| family | rows | gate |
| --- | --- | --- |
| P primary | `ey_ipsi[...]`, `ate_ipsi[...]` on law P, nuisances in sample and cross-fitted (5 folds) | default truth gates (bias, coverage) |
| L primary | `ey_regimen[...]`, `ate_regimen[...]` on law L (dropout) and L0, `n_folds` 1 and 5 | as X19 S1/S2 |
| `interval_calibration` | P and L (5 folds); SE-ratio rule | $R$ sized so the pass probability under perfect calibration is at least 0.90 (brief: about 2,400) |
| `type_i_error` | law P0, `ate_ipsi[T_a vs natural]` | default |
| `power` | law P scaled so exact power of `ate_ipsi[T_a vs natural]` at the declared $n$ is in [0.80, 0.90] (computed in the design test) | default |
| `known_mechanism` | law P with $g$ declared | calibration |
| `single_robustness` | correct $\hat g$, constant $\hat m$ (bias gated at two sizes, X4/X19 rule) | gated |
| controls, no verdict | `mechanism_term_dropped` (IC without the mechanism term; exact-law coverage limit computed in the design test and asserted below 0.90), `binary_blip` (M2 at study scale; exact-law bias or coverage limit computed), `dropout_ignored` (law L fitted without the censoring factor; exact bias limit in SE units asserted above 2 at the declared $n$), `no_double_robustness` (constant $\hat g$, correct $\hat m$; bias limit reported) | |

### 5.3 Sizing and budget

The design test computes, before declaration: truths, EIF SDs, every pass probability, control
limits and power. Sample size per cell follows X19's measured rule: a pilot of 400 draws per
cross-fitted primary measures standardized bias; the primary $n$ is the smallest rung with
standardized bias at most 0.25 on every contrast (X19 needed 24,000 for $K=2$, $T=3$; law L has
$T=2$ and fewer history cells, so the pilot decides). Replicates: 1,000 for truth rows; 2,400 for
calibration cells. Pre-queue design review (Opus) before any run. Budget: run the pilots first
and declare the CPU-hours with the record; rough prior estimate 20-60 CPU-hours, cloud-run in
saved parts as X19 did. If it exceeds what the cloud can finish, the Python phase goes to the
local Study queue (Python only, no Docker).

Red-cell reading (declared in the record commit before any run): AGENT-BRIEF "Reading a red
calibration row". A red primary truth row blocks the merge and gets a diagnosis; a finite-sample
red with no defect is re-registered `reporting` with an owner before any re-run.

Publication: `gated`.

## 6. Docs

| page | change |
| --- | --- |
| `docs/roadmap.md` | remove X43 (section and B4 table row); fix cross-references |
| `docs/technical-reference/point-treatment-tmle.md` (:1134-1187) | categorical tilt, EIF, remainder (2.1-2.2), softmax mechanism fluctuation |
| `docs/technical-reference/longitudinal-tmle.md` (:1393-1415) | categorical tilt nodes (2.3); drop "binary treatment at each node" |
| `docs/technical-reference/natural-extension-verdicts.md` | verdict row (2.4) |
| `docs/technical-reference/scope-and-refusals.md` (:545, :552, :559) | replace the X43 row with R1/R2 |
| `docs/technical-reference/method-evidence/categorical-incremental.md` | new evidence page ("Python property evidence"; no comparator, reason) |
| implementation validation grid / `docs/technical-reference/index.md` | new row |
| `docs/api/interventions.md`, `docs/user-guide/estimands.md` (:171-175, :306-317), `docs/user-guide/longitudinal.md` (:680-737), `capabilities.md` | mapping form, examples |
| `docs/architecture-invariants.md` | binary surface rule extended to the mechanism fluctuation |
| `Incremental` docstring `Examples` (task spine if listed) | a three-level example with explicit learners |

Prose ledger and `nox -s docs` per CLAUDE.md.

## 7. Order of work

1. Point layer: `Incremental`, `IPSISet`, softmax solver, `ipsi_means`, targets, refusals; C1, C1m,
   C1k, C1s, C4-C9, M1-M6, M9-M10, T16 point.
2. Longitudinal layer: regimen, ipsi, estimator, validation; C2, C2s, C3, C12, M7-M8, T16 longitudinal.
3. Diagnostics, `CausalStudy`, docs.
4. Implementation review (Opus medium); remediation.
5. Study modules, design test, pilots, pre-queue design review, declaration, run (cloud parts),
   post-run review, evidence page, PR, CI, merge.

Dependencies: none open (X19 merged). Concurrent rows touching the same files: X22 (targeting
options), X58/X46 (longitudinal), RM42b (refusal labels). Merge main often.

## 8. Open questions (with recommendations)

1. Declaration shape: mapping on `delta` (recommended) versus a separate `factors=` field. A
   separate field leaves two ways to say the binary tilt. Recommend the mapping.
2. Scalar `delta` on $K>2$: refuse (recommended) versus "every non-baseline level" with the
   first sorted level as baseline. The baseline would be an arbitrary sort order; refuse.
3. Binary surface rule by dispatch (recommended) versus one general code path with ULP-level
   differences. Dispatch keeps every registered binary study byte-stable without re-runs.
4. A notebook example: none in this row (X68 reviews examples last); the API docstring example and
   the user-guide section carry the workflow.
5. Point `msm=` with incremental stays refused (unchanged; not part of X43).
