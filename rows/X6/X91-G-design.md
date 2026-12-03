# X91 part G: continuous-time survival and competing-risks TMLE (design, PR-G1)

Rev 2, 2026-11-11. Thread 9h4v0k. Plan: `X91-plan.md` section 8a (rev 2.3). Sources:
`X91-sources.md` section 8 (items 9, 10, 12, 13, 14, 15) and `X91-external-code-review.md`
(pytmle findings p1-p7). Review: `X91-G-design-review.md` (rev 1, verdict not ready); section 13
maps each finding to this revision. Prototypes the review ran: `X91-G-proto/eif_ties.py`,
`X91-G-proto/tilt_reading.py`. "Item 10" is Rytgaard and van der Laan, Biometrika 111(1) (2024),
read in its arXiv v2 form; no PDFs are in the cloud container, so statements about items 9 and 10
rest on the summary in sources 8.2-8.3. **[derivation]** marks this note's own reasoning. Code
citations are to cleverly-tmle `f22208d8`.

PR-G1 ships the engine, its own Cox hazard learner with a cross-validated selector over a finite
unstratified Cox library, the curve and band, and one registered study. PR-G2 (the joint survival
super learner, item 13) and the X94 hazard network follow and are out of scope.

## 1. What ships and what is refused

**Estimand.** Binary baseline treatment $A$, baseline covariates $L$, follow-up time $\tilde T$ and
event code $\Delta \in \{0, 1, \dots, J\}$ ($0$ censored). For each static arm $a^* \in \{0, 1\}$,
each cause $j$ and each target time $t_k$, $k = 1..K$:

$$\Psi_{a^*, j, k} = E\, F_j(t_k \mid a^*, L), \qquad
F_j(t \mid a, L) = \sum_{u \le t} S(u^- \mid a, L)\, d\Lambda_j(u \mid a, L),$$

with $S(t \mid a, L) = \prod_{u \le t} (1 - \sum_l d\Lambda_l(u \mid a, L))$, the product limit
(item 10 (3), item 9 (8); p1). One cause gives the risk $1 - E\,S(t_k \mid a^*, L)$. Contrasts: the
risk difference and the risk ratio of the two arms at each $(j, t_k)$, with influence curves by the
delta method. Identification as item 9 Assumptions 1-4: consistency, $T \perp C \mid A, L$, no
unmeasured confounding, positivity $\pi(a \mid L)\, S_c(t_K^- \mid a, L) > \kappa$, plus item 10's
$S(t_K \mid A, L) > \kappa$.

**Ships in PR-G1:**

- the risk (one cause) or the cause-specific absolute risks (several causes) of both arms at a
  declared set of target times, the RD and RR, and the E-value of the RR;
- one-step targeting of all $(a^*, j, k)$ together along the universal least favourable submodel
  (item 10 Def 1), norms `"covariance"` (default), `"variance"` and `"euclidean"`, with $\Sigma_n$
  held at the initial fit (section 4.3);
- two nuisance modes: full-sample fits of a finite parametric library (default) and cross-fitted
  (section 5);
- the pointwise Wald interval and a sup-t band (section 7);
- the off-grid check of item 10 Table 4 as a diagnostic (section 7.3).

**Refused before any learner, each naming roadmap X6** (rewritten to hold them, section 12):

| request | why |
| --- | --- |
| more than two treatment levels, a continuous dose | every source has binary $A$ |
| a stochastic or dynamic intervention | item 9 has stochastic $\pi^*$ and `concrete` has dynamic rules, but the study covers static arms only |
| `eliminate=` | no source gives the continuous-time elimination EIF (plan 11.3) |
| `cluster=`, observation `weights=` | no source treats either |
| known `treatment_probabilities=` or `censoring_probabilities=` | a known continuous-time censoring mechanism is a function $S_c(t \mid a, L)$, which a column per grid time does not declare; a known propensity is left for the same later part so one study covers both **[derivation]** |
| `rmst()`, `rmtl()` | the restricted mean's EIF is the risk EIF integrated over every $t \le \tau$; targeting the grid solves it only on the grid, and no cell measures it |
| a bootstrap, `repeats > 1` | the full bootstrap refits the selector per resample and is unmeasured. A second-stage-only bootstrap (PyTMLE) is never offered: it holds the nuisance fits fixed (sources 8.8) |
| `msm=`, `isotonic=`, `node_bounds=`, `ratio_trim=`, `simulated_confounding`, `truncation_curve()` | grid-node concepts with no continuous-time counterpart here |
| delayed entry, interval censoring, time-varying covariates | out of every source's scope |
| a target time with no event of some cause in some arm before it | $D^* \equiv 0$ there, so $\hat\sigma = 0$ and $\Sigma_n$ is singular (review M5); the text names an earlier-free time or a later target |

**Departure from the plan (scope).** Plan 8a listed `rmst()` and the full bootstrap among PR-G1's
compositions. This note moves both to X6 so the first study has one interval type. Review open
question 3 agrees.

## 2. Where it lives in the API

**Design.** `TimeToEvent(..., grid="continuous")`, with the field typed
`Sequence[float] | Literal["continuous"] | None` and a `continuous` property. Today a string grid
raises `ValueError` in `tuple(float(g) for g in self.grid)` (`study.py:1585-1586`), and every grid
refuses a censoring time strictly between grid times (`data.py:1603-1615`). At construction the
continuous form refuses `cluster`, `weights` (and `weights_type`, `weights_estimated` when not
default), `continuous_treatment`, `treatment_support`, `dose_atoms`, `eliminate`,
`treatment_probabilities` and `censoring_probabilities`, each naming X6. `CausalStudy` builds a new
container, `ContinuousSurvivalData` (section 8), and never bins. It reuses `_event_causes`
(`data.py:3665`) as is, and a positive-finite-time check factored out of `_time_grid`
(`data.py:3619`); the per-cause event check (`data.py:1596-1602`) moves into a shared helper.

**Targets.** `horizons=` on `identify(...)` names the target times as values. `horizons` is typed
`Sequence[int]` on `RegimeMean`, `RegimeContrast` and their siblings (`study.py:2354, 2394, 2710,
2756, 2777`); PR-G1 widens it to `Sequence[float]`, and a binned design still refuses a non-grid
value. On a continuous design `horizons` is required, every target is positive and at most the
largest observed event time of each arm, and a target with no event of a cause in an arm before it
is refused (section 1).

**Method.** `TMLEMethod` on a continuous design routes to `ContinuousSurvivalTMLE` through a new
`_estimate_continuous` branch beside `_estimate_longitudinal` (`study.py:6311`). Every other method
class refuses on a continuous design with one text naming X6 and the alternatives ("declare a grid,
or use `TMLEMethod`"). The 22 container-type branches of `study.py` (among them the asserts at
`:4704` and `:6311`, and the collaborative and drift refusals at `:5553` and `:5580`, which answer
F5 today and answer X6 on a continuous design) each get the continuous case; section 8 lists them.

**Keywords.** One mode switch, the existing `cross_fit` (`CrossFitting.enabled`, default `True`,
`methods.py:595`), read through a default sentinel as `DRTMLEMethod` reads `max_iter`
(`methods.py:1862-1864`):

| setting | on a continuous design |
| --- | --- |
| `cross_fit` | unset resolves to `False` (full-sample fits of the finite library, the sources' setting); `cross_fit=True` explicitly is the cross-fitted mode |
| `n_folds` | the cross-fitting folds (default 10), read only when cross-fitted |
| `learner_folds` | the selector's cross-validation folds (default 5, `methods.py:597`) |
| `max_iter` | default value (20, `methods.py:749`) resolves to 500 accepted steps; rejected halvings are capped at twice that, as `concrete` caps them |
| `step_size` | default value ($10^{-3}$) resolves to $\delta_0 = 0.1$ (`concrete`'s `OneStepEps`); any other value is $\delta_0$ |
| `g_bounds` | `"auto"` gets its own translation branch, $c_n = 5/(\sqrt n \log n)$ on $\pi S_c^-$, before the longitudinal branch maps it to `(0.01, 1.0)` (`methods.py:1296`); a pair bounds $\pi S_c^-$ as the longitudinal contract reads the cumulative product |
| `stopping`, `tol` | `"relative"`/`tol` accepted as on the binned walk (`hazard.py:1801`), so the exact-law checks run at `tol=1e-12`; the default is item 10's rule, $1/(\sqrt n \log n)$ |
| `band_scale` | default `"identity"` (`methods.py:831`) as elsewhere; `"logit"` accepted |
| `treatment_learner` | default resolves to the finite logistic library of section 5 when not cross-fitted |
| new `ModelSpec` fields `hazard_library`, `censoring_library`, and a new `Targeting` field `norm` | in `SHORTCUTS`; refused on point and binned designs as `_LONGITUDINAL_POINT_ONLY` refuses point-only fields |

Refused by name on this design when they differ from their defaults (`_differs_from_default`):
`outcome_learner`, `pseudo_learner`, `competing_learner`, `censoring_learner` (replaced by the
libraries), `survival_model`, `hazard_pooling`, `density_bins`, `ratio`; `q_bounds`,
`submodel_alpha`, `step_bound`, `step_search`, `iterate`, `isotonic`, `node_bounds`, `ratio_trim`,
`algorithm`; `n_bootstrap`, `bootstrap_resampling`, `repeats`. Only a non-default value refuses, so
the default `algorithm="iterative"` does not.

The engine is also importable for frame input,
`cleverly.survival.ContinuousSurvivalTMLE(...).fit(frame, time=, event=, treatment=, baseline=)`.

## 3. Data structures and cost

$n$ units, the sorted distinct observed times $u_1 < \dots < u_M$ of any event or censoring up to
$t_K$, $J$ causes. All nuisances are step functions on that grid, so every integral is a finite
sum over $m \le M$.

**Both arms are held** (review H1). The direction at $(u, a^*, L_i)$ reads $F_j(\cdot \mid a^*, L_i)$
and $S(\cdot \mid a^*, L_i)$ for every unit, $\Sigma_n$ and $\hat\sigma_p$ read the plug-in of
every unit, and each step's direction reads the current curves, so the path cannot be replayed on
demand. Arrays, each $(n, M)$ per arm $a \in \{0, 1\}$: the $J$ cause hazard jumps, $S$, the $J$
incidences $F_j$, and the fixed weight $1/(\pi(a \mid L) S_c(u^- \mid a, L))$, bounded. That is
$2(2J + 2)$ arrays; at $J = 2$, $n = 4{,}000$, $M = 3{,}000$ (the distinct times up to the 75th
event percentile) about 1.2 GB float64. Plus the factual at-risk and counting arrays. Every
per-step scalar ($P_n D^*$, $\Psi$) is a sum over units, so blocks of units work if the pilot's
peak memory needs them.

**Cost per step** $O(JnM)$, not $O(PnM)$: the direction for target $(a^*, j, k)$ is a tail sum in
$u$ of the curves, so the combined direction $\sum_p v_p\, c_p(u, a, L)$ with weight vector
$v = \Sigma^{-1} P_n D^* / \lVert P_n D^* \rVert_\Sigma$ is built from $J$ reverse cumulative sums
per arm, as `hazard.direction` builds the binned one (`hazard.py:1219-1228`). No per-target
$(n, M)$ array is materialised.

**Ties: the engine owns the risk sets** (review H2). Event first: a unit with an event at $u$ is
at risk for every cause at $u$ and is **not** at risk of censoring at $u$. The censoring hazard at
$u$ is $c(u) / (Y(u) - d_\bullet(u))$, the rule the binned container encodes (`data.py:1627`,
`present_censoring`). A standard Cox or Breslow fit of the censoring indicator would use
$\{\tilde T \ge u\}$; in `X91-G-proto/eif_ties.py` that puts the influence curve off the Gateaux
derivative by up to 4.0, against $8.9 \times 10^{-16}$ with the excluding rule. So the engine
passes the censoring learner an ordered time: each event time is moved below the censoring times it
ties with (a `(time, tie_rank)` pair the cleverly learners read, and a time shifted by half the
smallest gap for a duck-typed learner). Check 2 and a mutation witness it (section 9).

## 4. The algorithm

### 4.1 Efficient influence function (item 10 Sec 3.1)

$$D^*_{a^*, j, k}(O) = \sum_{l=1}^J \sum_{m:\, u_m \le t_k}
c_{a^*, j, l, k}(u_m, A, L)\, \bigl(dN_l(u_m) - Y(u_m)\, d\Lambda_l(u_m \mid A, L)\bigr)
\; + \; F_j(t_k \mid a^*, L) - \Psi_{a^*, j, k},$$

$$c_{a^*, j, l, k}(u, a, L) = \frac{1\{a = a^*\}}{\pi(a^* \mid L)\, S_c(u^- \mid a^*, L)}
\Bigl(1\{l = j\} - \frac{F_j(t_k \mid a^*, L) - F_j(u \mid a^*, L)}{S(u \mid a^*, L)}\Bigr),$$

with $Y(u) = 1\{\tilde T \ge u\}$. Every cause $l$ has a term (p2). The form is exact on tied jumps
with $S(u)$ just after $u$ and $S_c(u^-)$ just before: the review's prototype matches the
complex-step Gateaux derivative of the g-formula to $8.9 \times 10^{-16}$ at every support point
of the two-cause exact law, given the censoring risk-set rule of section 3. $S(u^-)$ in $h$ is off
by up to 2.1, $S_c(u)$ by up to 3.8; both are mutations (section 9).

### 4.2 The universal least favourable submodel (item 10 Def 1, Sec 3.4)

Stack the $P = 2JK$ targets. One step of size $\delta$ tilts the hazard **functions** of both arms
for every unit:

$$d\Lambda_l(u \mid a, L_i) \leftarrow d\Lambda_l(u \mid a, L_i)\,
\exp\Bigl(\delta\, \frac{\langle P_n D^*, \; c_{\cdot, \cdot, l, \cdot}(u, a, L_i) \rangle_{\Sigma}}
{\lVert P_n D^* \rVert_{\Sigma}}\Bigr), \qquad a \in \{0, 1\},$$

where $c_{\cdot,\cdot,l,\cdot}(u, a, L_i)$ is the $P$-vector of clever covariates of section 4.1
evaluated at $(a, L_i)$ (zero for targets of the other arm), $P_n D^*$ is the vector of
empirical means of the score parts, and $\langle x, y \rangle_\Sigma = x^\top \Sigma_n^{-1} y$
(`"covariance"`), $x^\top \mathrm{diag}(\Sigma_n)^{-1} y$ (`"variance"`) or $x^\top y$
(`"euclidean"`). So $\lambda_l(\cdot \mid a^*, L_i)$ moves for every unit, treated or not, through
the targets of arm $a^*$ only; the plug-in reads the moved hazards; the score uses each unit's
factual arm. **[derivation]** Item 10's hazards are functions of $(t, a, L)$ and its submodel tilts
the function; the at-risk indicator and counting process belong to the score, not to the
direction. The review verified this reading: with a wrong hazard and the exact $G$, it reaches the
truth to $10^{-13}$ once every score is solved (`X91-G-proto/tilt_reading.py`). cleverly's binned
one-step tilts every unit the same way (`hazard.py:1219`).

**Departure from `concrete`** (review M1). `concrete` 1.0.5 multiplies the direction by
`g.star.obs` $= 1\{A_i = a^*\}$ (`doTmleUpdate.R:75, 185`; `getPropScore.R:87`), so units with
$A_i \ne a^*$ keep their initial arm-$a^*$ hazards and the plug-in reads them. **[derivation]**
With $G$ right and $\lambda$ wrong, the tilted hazards then reach only the units with
$A_i = a^*$, and the plug-in converges to
$E[\pi(a^* \mid L) F_{\lambda^*} + (1 - \pi(a^* \mid L)) F_{\lambda_{\rm init}}]$, which is not
doubly robust; in the prototype it keeps about two thirds of the initial bias
($1.2 \times 10^{-2}$ of $1.9 \times 10^{-2}$). pytmle 0.6.0 tilts every unit (`g_star=np.ones`,
"so that hazards are updated for all instances"). The technical reference and `references.md`
record the departure with this derivation.

### 4.3 Step control and stopping

- $\Sigma_n$ is the empirical covariance of $D^*$ at the initial fit, held fixed through the walk
  (review M4), with each diagonal entry floored as the binned walk floors it (`hazard.py:1784`,
  `SIGMA_FLOOR`) and a ridge $10^{-10} \mathrm{tr}(\Sigma_n)/P$ added before the inverse. So the
  acceptance test compares one norm. (`concrete` has no $\Sigma$ norm: `getNormPnEIC` takes a
  `Sigma` no caller passes, `doConcrete.R:85, 113`.)
- Start at $\delta_0$ (default 0.1). Reject a step and halve $\delta$ when $\lVert P_n D^*
  \rVert_\Sigma$ does not fall, when any $\sum_l d\Lambda_l \ge 1$, or when any $S$ or $F_j$ leaves
  $[0, 1]$; no 1.1 slack (pytmle). After an accepted step $\delta$ is not regrown (as `concrete`).
  A $\delta$ below $10^{-8}$ or the halving cap ends the walk unconverged.
- **Stop** when $\max_p |P_n D^*_p| / \hat\sigma_p \le 1 / (\sqrt n \log n)$, $\hat\sigma_p^2 =
  P_n (D^*_p)^2$ (item 10 Sec 4.3, Lemma 1; `concrete` (12)). The code of `concrete` 1.0.5 divides
  by a further 3 (`getEIC.R:108`) and adds the all-cause target to the rule (`summarizeIC`); this
  engine follows item 10, and the comparator notes record the difference.
- An unconverged fit keeps its estimate, records `converged=False` with the targets and their ratio
  to the cutoff (`concrete` Sec 3.5), and warns.
- **Initial fits.** A Breslow jump $e^{x_i\beta}/\sum_{\rm risk} e^{x\beta}$ can exceed 1. The
  engine refuses an initial fit with $\sum_l d\Lambda_l \ge 1$ at some $u < t_K$ under either arm
  and names the offending learner (review M5). Where $S(u \mid a, L_i)$ reaches $10^{-12}$ before
  $t_K$ the fit is refused as `concrete` stops ("survival probability -> 0"); item 10's
  $S(t_K) > \kappa$ is the condition.
- **Cross-fitted zero jumps.** A validation unit's own event time is not a Breslow jump of its
  fold's fit, so $d\Lambda = 0$ there and the exponential tilt cannot move it. The score is still
  defined on the union grid and the walk stays on the closure of the submodel. The step rule reads
  the score norm only, never the Poisson loss, which is $-\infty$ there (review M7).

### 4.4 Influence curve and variance

The reported influence curve of each target is $D^*$ at the final fit; RD and RR by the delta
method; Wald SE $\sqrt{P_n (D^*)^2 / n}$. Clusters and weights are refused, so no sandwich.

## 5. Nuisances

**Hazard learners.** An object with `fit(X, time, event) -> self` and
`cumulative_hazard(X, times) -> (n, len(times))`, `event` a 0/1 indicator of the modelled cause
(other causes and censoring are censored for it: the cause-specific hazard). `X` holds $A$ and $L$.
The engine differences at the grid. For the censoring fit the engine passes ordered times
(section 3). PR-G1 ships:

- `CoxHazard(terms, penalty=0.0)`: partial likelihood with Breslow ties, Newton with an optional
  ridge, Breslow baseline; terms `"treatment"` ($A$), `"main"` ($A + L$), `"interaction"` ($A$,
  $L$ and $A \cdot L$). Own code, about 150 lines of numpy and scipy (open question 1).
- `StratifiedNelsonAalen(by=columns)`: saturated on discrete covariates; used by the checks and
  available to users, never in the default library.
- A duck-typed adapter for any estimator with `predict_cumulative_hazard_function` (the
  scikit-survival interface), usable only in cross-fitted mode, with no sksurv import in cleverly.

**Default library** (each cause and censoring): `"treatment"`, `"main"`, `"interaction"`, all
unstratified (review M9: partial likelihoods over different risk sets are not comparable, and a
stratified model's smaller risk sets raise its partial likelihood whatever the fit). Selection by
the discrete selector on cross-validated negative log partial likelihood over `learner_folds`
folds stratified by event type (`concrete`), then refit on all rows. A user library that mixes
strata or a nonparametric learner is refused until a comparable loss ships (the item 13 Brier
score in PR-G2).

**Propensity** (review H3). The default treatment learner elsewhere is histogram gradient boosting,
a random forest and an L1 logistic model (`learners/library.py:80-84`); fitted in sample, the
forest pushes propensities to 0 and 1 and is not a Donsker class, and "the sources' setting" covers
the hazards only. So without cross-fitting the default is a finite parametric library, a
main-terms logistic and the L1 logistic, selected by cross-validation over `learner_folds` and
refit on all rows. A user treatment learner outside a declared parametric set is refused without
cross-fitting, naming `cross_fit=True`. With cross-fitting the method's treatment learner is used
out of fold.

**Modes.**

- **Full sample (default).** Every nuisance is the refit of a selection over a finite parametric
  library, a Donsker class, so the interval rests on item 10 conditions (i)-(iii) (sources 8.5
  **[derivation]**).
- **Cross-fitted (`cross_fit=True`).** Seeded, shuffled folds stratified by event type (p4). The
  selector runs **inside each training fold** (nested: `n_folds` outer by `learner_folds` inner), so
  no validation row informs its own fit. The targeting runs on the pooled out-of-fold predictions.
  No source proves this interval (sources 8.9 **[derivation]**). Its rows carry the experimental
  status until the study's cross-fitted cells pass, and those cells lift it for the cross-fitted
  Cox library only: a random survival forest or the X94 network stays experimental until a cell
  runs it (review M7). The docs state the condition: the cross-fitted remainder at
  $o_P(n^{-1/2})$.

## 6. Positivity bound

$\pi(a \mid L)\, S_c(u^- \mid a, L)$ is bounded below at $c_n = 5/(\sqrt n \log n)$ by default
(`concrete`'s code default and the plan), through `g_bounds` (section 2). The share of
(unit, time) weights at the bound is recorded. The docs do not call the bound a coverage repair:
raising it lowered coverage under poor overlap in pytmle's study (sources 8.8).

## 7. Curve, band and diagnostics

### 7.1 Curve

`result.curve()` returns the targeted $\Psi_{a^*, j, k}$ over $k$ with pointwise intervals, one row
per arm, cause and time, plus the RD rows. With a user grid of a few times the curve is a set of
points; item 10 Theorem 1 covers $[0, t_K]$ only for a grid of mesh $O_P(n^{-1/3-\eta})$, and the
docs say so.

### 7.2 Band

`simultaneous=True` reports one sup-t band over every reported parameter jointly (risks of both
arms, every cause and time, and the RDs), as the binned engine bands all reported parameters, by
`simultaneous_bands` (`multiplier.py:519`) on the influence curves. That function takes any
`ParameterEstimate` mapping with `influence_curve`, `std_error`, `n` and `bounds`; the estimates
carry `bounds=(0, 1)` for a risk and `(-1, 1)` for a difference, so `band_scale="logit"` works. The
study gates this joint band. `concrete` simulates the multivariate-normal quantile from $\Sigma_n$;
the multiplier band approximates it.

### 7.3 Off-grid check

Item 10 Table 4: 100 times drawn uniformly on $(0, t_K]$ from the fit's `random_state`; for each,
$P_n D^*_t$ with the final hazards; the record reports the share with
$|P_n D^*_t| / \hat\sigma_t \le 1/(\sqrt n \log n)$. A diagnostic in `summary(detail="full")`, not
a gate.

## 8. Result, record, layout and shared tables

**Module.** `src/cleverly/survival/` (new package): `data.py` (`ContinuousSurvivalData`), `cox.py`
(`CoxHazard`, `StratifiedNelsonAalen`, the selector, the adapter), `engine.py`
(`ContinuousSurvivalTMLE`), `result.py` (`ContinuousSurvivalResult`), `_summary.py`.

**Result.** `ContinuousSurvivalResult(Mapping[str, ParameterEstimate])`, not `LongitudinalResult`
(built on node-indexed `LongitudinalData`). Names carry the time value, not a node index, which the
binned names do (`cif_regimen[arm0, 1 @ t=2]` for grid time 60): `risk_regimen[label @ t=60]`,
`cif_regimen[label, cause @ t=60]`, `ate_regimen[a vs b(, cause) @ t=60]`, `rr_regimen[...]` [the
binned ratio head, to match]. Methods: `contrast()`, `ratio()`, `curve()`, `summary()`,
`to_frame()`, `to_dict()`, `save()`. `ContinuousSurvivalRecord` holds the selected learner and CV
losses per nuisance, the update count, `converged`, the final standardized score against the
cutoff, the bounded-weight share and the off-grid share.

**Sites that change** (review M6, Low):

- `study.py`: `TimeToEvent` typing, construction refusals and `continuous`; `prepare` and
  `_check_prepared`; the 22 container-type branches; `_estimate_continuous` and its parameter keys
  (`_longitudinal_parameter_keys` reads `config.reference`, `config.regimens` and an integer
  horizon, so the continuous branch has its own); the `horizons` type widening.
- `sensitivity/evalue.py:467-534`: `_is_time_to_event` and `_select_time_to_event` read
  `result.data.time_grid`, `treatment_held`, `is_survival`, `parameter_index` and
  `config.regimens`; a continuous branch reads the new result.
- `methods.py`: the translation branch, sentinels, refusals and new fields.
- Shared tables PR #618 touched, each needing Eric's OK before the edit: `_summary/vocabulary.py`
  (`LONGITUDINAL_METHOD_NAMES`, `_SHORT_NAMES`), `_support_rows.py`,
  `tests/unit/test_estimator_contract.py` `BACKEND_ROUTES`, `tests/unit/test_serialization.py`
  field sets, `tests/unit/test_longitudinal_repeats.py` `RESULT_SURFACE` (or a continuous
  equivalent), the summary fixtures (`_record_readers.py` and a new fixture module),
  `tests/canonical/clause-bindings.csv`, `tests/studies/evidence/registry.py`, `descriptions.py`,
  `tests/studies/support_cases.py`, and the docs grid, evidence and index pages; plus the API docs
  page and object index for the new package and the study's module list for
  `test_study_provenance.py`.

## 9. Checks (fast tier)

**Law.** A two-arm variant of `tests/discrete_law_point_survival.PointLaw` (whose `G` has three
arms, line 45), with two causes, three integer times, censoring tied to events (censoring at node
$k$ is time $g_{k-1}$) and masses in multiples of $1/N$, reusing `CellMeans`, `CellProbabilities`,
`ArmOnly`, `long_frame` and `PointLaw.eif` as `test_hazard_survival_law.py` E1-E7 do. The true $G$
enters through learners (`CellProbabilities`, and `StratifiedNelsonAalen` by $(A, W)$ for
censoring), because declared probabilities are refused. The checks run at `stopping="relative"`,
`tol=1e-12`.

1. **Reduction.** Saturated `StratifiedNelsonAalen` by $(A, W)$ for every hazard and a saturated
   propensity: zero accepted steps, the estimate equals `PointLaw.functional` (the binned E1
   already shows the saturated binned fit equals it, `test_hazard_survival_law.py:167`, under
   `n_folds=1`, `survival_model="hazard"`, `CellMeans`, and no hazard cell at the clip), and the
   per-unit influence curves equal the binned LTMLE's at rtol $10^{-10}$ (H2: the estimate alone is
   blind to $S_c$).
2. **IC equals the Gateaux derivative** at every support point, both arms, both causes, every
   target, by complex step, as in `X91-G-proto/eif_ties.py`.
3. **Double robustness.** With the true $G$ and a wrong hazard (`ArmOnly` or the main-terms Cox),
   the targeted estimate equals the truth to $10^{-9}$ after the walk. Each witness target first
   asserts an initial bias above $10^{-3}$ (on `PointLaw` with an arm-only hazard arm 1's initial
   error is exactly zero, review M1). With the true hazards the walk takes zero steps for any $G$.
4. **Universal-submodel identity.** A hand-computed first-step direction, and
   $\tfrac{d}{d\delta} P_n L(\lambda_\delta)|_0 = \lVert P_n D^* \rVert_\Sigma$ (item 10 (7)) by
   finite difference for each norm, with the Poisson log-likelihood
   $\sum [dN \log d\Lambda - Y\, d\Lambda]$ (the binomial one does not satisfy it on tied times).
5. **Monotone and additive.** $\sum_j F_j(t) + S(t) = 1$ and $F_j$ nondecreasing at every
   accepted step (item 10 Tables 1-2).
6. **Cox fitter.** The Newton root solves the score to $10^{-12}$; the Hessian matches finite
   differences; at $\beta = 0$ the Breslow baseline is Nelson-Aalen and the score is the log-rank
   $O - E$; a small hand-computed tied example. (Neither `lifelines` nor `sksurv` is installed.)
7. **Refusals** before any learner, each naming X6; the other methods on a continuous design; the
   `TimeToEvent` construction refusals; the initial-fit refusals of section 4.3.

**Mutations**, each failing the named check with its witness:

| mutation | fails | witness |
| --- | --- | --- |
| freeze a non-reported cause's hazard (p2) | 3 | cause 2's hazard wrong |
| clip $h$ in the update only (p3) | 3 | binds for $l \ne j$, where $h < 0$ |
| $S = \exp(-\Lambda)$ (p1) | 1 and 5 | |
| tilt only units with $A = a^*$ (`concrete`'s form) | 3 | the initial-bias assertion |
| $S(u^-)$ in $h$ | 2 | |
| $S_c(u)$ in place of $S_c(u^-)$ | 2 | |
| censoring risk set includes tied events | 2 (and 1's influence curves) | |
| weight floor applied in the update only | 3 | `g_bounds` raised until it binds, bound share asserted above 0 (the law's minimum $\pi S_c^-$ is 0.125) |

## 10. Registered study `continuous-time-survival`

Design rules from sources 8.7-8.8; sized by a pilot and declared before the run, as parts B and F.

- **Law.** Hage et al. (2025) scenario 1, two causes, constant cause-specific hazards, $X_1, X_2$
  indicators of a 3-level factor and $X_3 \sim N(0, 1)$; truth in closed form integrated over $X$
  (Suppl S1 read as the distribution function, sources 8.7 caution 1). Two changes, both stated as
  departures from Hage: (a) the hazard misspecification is the arm-specific term
  $Z \cdot 1\{X_3 < 1\}$ in the cause-1 log hazard, because the record of Hage scenario 3 does not
  say its $-4 \cdot 1\{X_3 < 1\}$ term is arm-specific and a term common to both arms barely moves
  the RD (FINDINGS 2; review M8); (b) a covariate-dependent censoring hazard (exponential in $X_3$
  and $Z$) for the dependent-censoring cells, since Hage's censoring is independent of $X$ and $Z$.
- **Cells and learners** (each in both modes, full sample and cross-fitted):

  | cell | hazards | censoring | propensity |
  | --- | --- | --- | --- |
  | `both` | default library (contains the truth) | default library | finite logistic library |
  | `hazard_wrong` | `"treatment"` and `"main"` only (miss the arm-specific term) | default | finite logistic library |
  | `propensity_wrong` | default | default | main-terms logistic without $X_3$ (FINDINGS 6) |
  | `censoring_wrong` (dependent censoring) | default | `"treatment"` only | finite logistic library |
  | `positivity` (Hage S2, $\omega = (6, -1, 1)$) | default | default | finite logistic library |

- **Targets.** Both causes, both arms and the RD at three times, the 25th, 50th and 75th
  percentiles of the observed event times under the law, fixed by the truth computation.
- **Gates** (review M8). With one nuisance wrong and the other a correct parametric fit the
  remainder is $O_P(n^{-1/2})$: the estimator stays root-$n$ but its influence curve is not $D^*$,
  so item 10 condition (iii) fails and pytmle saw 0.91-0.92 coverage with a wrong propensity
  (FINDINGS 8). So: coverage, SE ratio, standardized bias and joint band coverage are gated in
  `both`; standardized bias is gated in `hazard_wrong`, `propensity_wrong` and `censoring_wrong`,
  with one-sided coverage reported in `hazard_wrong`; `positivity` is reported, expected to
  undercover. Cross-fitted rows are gated the same way and registered experimental until they pass.
- **Pilot gates.** The initial plug-in RD bias of `hazard_wrong` is at least 2 SE at $n = 4{,}000$;
  $\pi S_c(t_K^-) > c_n$ in the dependent-censoring cell at the 75th-percentile target; the walk's
  time and peak memory are recorded.
- **Size.** Primary $n = 1{,}000$ and $4{,}000$; replicates by the arm-pooled predictive rule from
  the pilot (smallest multiple of 400 with family-wise pass at least 0.95).
- **Cost.** 50-300 accepted steps at $O(JnM)$ each, about 30-120 s per replicate at
  $n = 4{,}000$ single core, plus the Cox fits; cross-fitted cells multiply the fits by
  `n_folds` x `learner_folds`. At about 1,000 replicates the $n = 4{,}000$ cells are several
  CPU-days; the pilot decides between a local `--jobs 16` run and a reduced cell set at 4,000.
- **Comparators** (never blocking, local R): `concrete` pinned by commit and pytmle 0.7.0. Because
  of the section 4.2 departure, TMLE agreement is expected only in `both`, within the pilot's Monte
  Carlo error; the initial plug-in and the initial-fit influence curve are compared in every cell;
  `hazard_wrong` is reported as a known difference. The plan's "about 1e-3" (FINDINGS 7) applies
  only to `both`.

## 11. Open questions for Eric

1. **Own Cox fitter instead of a `scikit-survival` extra** (section 5). The review agrees: the tie
   rule needs control of the risk set, and a survival extra would hold scikit-learn back.
   Recommended.
2. **`TimeToEvent(grid="continuous")`** as the switch (section 2), one design class for one data
   shape. The review finds it acceptable. Recommended.
3. **Scope trim**: `rmst()` and the full bootstrap move to X6 (section 1). Recommended.

## 12. Order of work

1. Container and design switch; Cox fitter and selector; their tests.
2. Engine: risk sets, EIF, one-step walk, stop rule, record; checks 1-5 and the mutations.
3. Result, contrasts, curve, band, E-value, summary, serialization, refusals, method routing,
   shared tables (with Eric's OK).
4. Implementation review (Opus medium).
5. Study law, truth and pilot; declaration; design review; brief to the coordinator.
6. After the run: registration, docs (technical reference page, the survival user-guide section,
   roadmap X6 rewritten as the refusal row), PR.

## 13. Rev 1 review map

| finding | where addressed |
| --- | --- |
| H1 both arms held | section 3, 4.2 formula |
| H2 tie risk sets | section 3, 4.1, 5; checks 1, 2; mutation |
| H3 propensity | section 5 Propensity; section 2 `treatment_learner` |
| M1 `concrete` departure, witness | section 4.2; check 3; section 10 comparators |
| M2 checks | section 9 |
| M3 keywords | section 2 |
| M4 $\Sigma$ fixed | section 4.3 |
| M5 degenerate fits and targets | sections 1, 2, 4.3 |
| M6 study and result surface | sections 2, 8 |
| M7 cross-fitted mode | sections 4.3, 5 |
| M8 study gates, scenario 3, learners, cost | section 10 |
| M9 unstratified library | section 5 |
| Low: `concrete` code facts | sections 4.3, 10 |
| Low: typing and construction refusals | section 2 |
| Low: shared helpers | section 2 |
| Low: off-grid seed | section 7.3 |
| Low: Cox check | check 6 |
| Low: band scope | section 7.2 (joint, as binned) |
| Low: shared tables | section 8 |

## 14. Rev 2.1: changes made during implementation (2026-11-11)

1. **Default mode is cross-fitted.** `cross_fit` keeps its cleverly default (`True`) on the
   continuous design, and `cross_fit=False` gives the full-sample fits. Rev 2 asked for a
   default sentinel that resolves an unset `cross_fit` to `False`, but `CrossFitting.enabled`
   defaults to `True` and an explicit `True` is indistinguishable from it. The study runs both
   modes, so whichever passes carries the supported status; the docs name the condition each
   rests on (section 5).
2. **Libraries and the norm are engine settings in PR-G1.** `hazard_library`,
   `censoring_library` and `norm` are arguments of `cleverly.survival.ContinuousSurvivalTMLE`, not
   new `ModelSpec` or `Targeting` fields, so PR-G1 touches no `TMLEMethod` field set or shortcut
   table. The study path reads only existing `TMLEMethod` fields (`survival/data.py`,
   `continuous_kwargs`) and refuses every other non-default field by name. The study's
   misspecified cells call the engine directly with their restricted libraries.
3. **Tie rule by a time shift for every learner.** Before the censoring fit, each event time is
   moved down by half the smallest gap between distinct observed times. That leaves the unit out
   of the censoring risk set at its own time for any learner, so no `(time, tie_rank)` interface
   is needed.
4. **Refusal of a target before the first event of some cause in some arm** reads the first
   target time only (the later ones follow).

Implementation state at 15:45Z: `src/cleverly/survival/` (cox, _targeting, engine, result,
data), `TimeToEvent(grid="continuous")` and the `CausalStudy` route, and
`tests/unit/test_continuous_survival.py` (26 tests: checks 1-6 and the mutations of section 9).
A 200-replicate run on a Hage-type law at n = 1,000 (`X91-G-proto/mc.py`, full-sample fits, the engine default at the time) gave
bias below 0.004 everywhere, coverage 0.88-0.96 and 91.5% converged walks; two early-time rows
read SE ratios near 0.9. The pilot looks at this before sizing.

## 15. Study as built, before the pilot (2026-11-11)

Implementation review fixes are in cleverly-tmle e0dc4fc2 and b74aec08. The study code is in `tests/studies/continuous_survival{,_law,_properties,_pilot}.py`. It follows part F's layout (a primary record, two property families and a reported cell) rather than the point-only cells of section 10.

- **Law.** Section 10's law with $\beta = 1$ on $Z X_4$, where $X_4 = 1\{X_3 < 1\}$ is a column, so the Cox `"interaction"` model holds the truth. The target times are the observed event-time quartiles (0.46, 1.12, 2.32). The truth is computed by quadrature split at $X_3 = 1$, and it matches Monte Carlo to $10^{-4}$. The efficient spread uses a closed-form martingale term (`efficiency_sd`).
- **Primary (gated).** `both_{fs,cf}_{1k,4k}` covers all 18 rows: risks of 2 arms x 2 causes x 3 times, plus 6 risk differences.
- **double_robustness at n = 4,000, on the dependent-censoring law, cross-fitted.** All three cells read the treated arm's cause-1 risk at t = 1.12.
  - `mechanism_correct`: the hazard is wrong. The wrong hazard is the Cox `"treatment"` model alone, not section 10's `"treatment"` and `"main"` library. On a draw of 20,000, `"main"` reads the treated cause-1 risk at t = 1.12 as 0.2367 against a truth of 0.2354, so that library would be wrong in name only. `"treatment"` alone reads it as 0.288 (about 5 SE at 4,000).
  - `outcome_correct`: the propensity and the censoring are wrong.
  - `both_wrong`: the control.
- **interval_calibration at n = 4,000.** It uses `both_cf_4k` and reads cause-1's risk difference at t = 1.12, with the shared controls.
- **Reported.** `positivity_4k` uses Hage S2 with $\omega = (6, -1, 1)$.
- **Departures from section 10.**
  - The wrong cells are property cells at 4,000 rather than primary point-only rows.
  - Without a user learner, full-sample mode has no wrong-propensity cell, because a user learner needs cross-fitting.
  - The calibration pilot uses 2,000 draws, not the shared 8,000: a fit takes about 60 s and holds about 3.2 GB at 4,000.
- **Memory.** Peak memory per fit at n = 4,000 is 3.2 GB, down from 6.7 GB in b74aec08. The pilot and the run take `--jobs` no more than RAM/3.5 GB.
- **Smoke** (2 draws per cell, old layout): no refusals, every fit converged. The positivity cell had 15% of (unit, arm) pairs below the floor at $t_K$.

## 16. Study as declared and run (2026-11-13)

Section 15 changed after the pilot, by Eric's decisions on 2026-11-12. The declaration is
`tests/canonical/continuous_survival/regenerate.py` (cleverly-tmle cc8a82fa, review fixes
ae62688a).

- **Walk fix before the pilot (38a742bf).** At n = 4,000 with the wrong hazard the walk stalled
  at the survival floor. A trial step that takes a (unit, arm) pair below the floor now holds
  that pair for that step only and retries; if only held pairs read low, the step halves. Cox
  Newton steps that fail every halving are not taken, and the selector never picks a non-finite
  loss. An initial fit whose survival reaches zero, or whose combined jump reaches one, is a
  recordable `DataError`.
- **Early time (Eric, 15:03Z).** t = 0.46 is reported, not gated (`early-time.csv`): the
  influence-curve SE runs low there (pilot SE ratio down to 0.904 at 1,000, 0.947 at 4,000) while
  the estimate is unbiased and efficient. Roadmap X6 (a) carries it.
- **Size and scope (Eric, 23:19Z).** The record gates `both_cf_1k` only; the property cells run at
  n = 1,000. `both_fs_1k`, `both_fs_4k`, `both_cf_4k` and `positivity_4k` are reported cells. At
  4,000 the shared rules asked for about 800 core-hours.
- **Sizes.** 7,600 primary, 3,200 calibration, 4,800 per robustness cell, from the 1,000-draw
  pilot (aa19c6d6).
- **Declared run (9cb653ba, 842b13f0; local, 10 h 57 min on 9 jobs).** 12/12 gated rows pass on
  7,586 fits (14 `DataError`): |standardized bias| ≤ 0.036, coverage 0.923 to 0.949, SE ratio
  0.978 to 1.013. 6/6 property cells pass: `mechanism_correct` 0.041 SD, `outcome_correct`
  -0.038 (19 failed), `both_wrong` 0.822; calibration SE ratio 0.991, coverage 0.944. Early time:
  treated cause 2 SE ratio 0.924, coverage 0.881. Reported: `positivity_4k` covers 0.37 to 0.97.
- **Support.** No support key reads the continuous-time fit, so
  `continuous_survival_support` in `cleverly/survival/result.py` labels an estimate supported
  only when cross-fitted with the default libraries and settings, two causes, a risk or risk
  difference, at a time by which 40% to 85% of the observed events have happened. The study is
  listed in `EXEMPT_STUDIES` with that reason.
