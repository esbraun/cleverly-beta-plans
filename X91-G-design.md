# X91 part G: continuous-time survival and competing-risks TMLE (design, PR-G1)

Rev 1, 2026-11-11. Thread 9h4v0k. Plan: `X91-plan.md` section 8a (rev 2.3). Sources:
`X91-sources.md` section 8 (items 9, 10, 12, 13, 14, 15) and `X91-external-code-review.md`
(pytmle findings p1-p7). Item numbers below are the sources' item numbers. "Item 10" is Rytgaard
and van der Laan, Biometrika 111(1) (2024), read in its arXiv v2 form. **[derivation]** marks this
note's own reasoning. **[confirm]** marks a code fact the implementation must check before relying
on it.

PR-G1 ships the engine, its own Cox hazard learner and a cross-validated selector over a finite
Cox library, the curve and band, and one registered study. PR-G2 (the joint survival super
learner, item 13) and the X94 hazard network follow and are out of scope here.

## 1. What ships and what is refused

**Estimand.** Binary baseline treatment $A$, baseline covariates $L$, follow-up time $\tilde T$ and
event code $\Delta \in \{0, 1, \dots, J\}$ ($0$ censored). For each static arm $a^* \in \{0, 1\}$,
each cause $j$ and each target time $t_k$, $k = 1..K$:

$$\Psi_{a^*, j, k} = E\, F_j(t_k \mid a^*, L), \qquad
F_j(t \mid a, L) = \int_0^t S(s^- \mid a, L)\, \Lambda_j(ds \mid a, L),$$

with $S(t \mid a, L) = \prod_{(0, t]} (1 - \sum_l \Lambda_l(ds \mid a, L))$, the product integral
(item 10 (3), item 9 (8)). One cause gives the risk $1 - E\,S(t_k \mid a^*, L)$. Contrasts: the
risk difference and the risk ratio of the two arms at each $(j, t_k)$, with influence curves by the
delta method. Identification as item 9 Assumptions 1-4: consistency, $T \perp C \mid A, L$, no
unmeasured confounding, positivity $\pi(a \mid L)\, S_c(t_K^- \mid a, L) > \kappa$, plus item 10's
$S(t_K \mid A, L) > \kappa$.

**Ships in PR-G1:**

- the risk (one cause) or cause-specific absolute risks (several causes) of both arms at a declared
  set of target times, and the RD and RR;
- one-step targeting of all $(a^*, j, k)$ together along the universal least favourable submodel
  (item 10 Def 1), with norms `"covariance"` (default), `"variance"` and `"euclidean"`;
- two nuisance modes, `"selected"` (default) and `"cross_fitted"` (section 5);
- the pointwise Wald interval and a sup-t band over all targets of an arm and cause (section 7);
- the off-grid check of item 10 Table 4, reported as a diagnostic, not a gate (section 7.3).

**Refused before any learner, each naming the roadmap row** (X6 rewritten to hold them, section 10):

| request | why |
| --- | --- |
| more than two treatment levels, a continuous dose | every source has binary $A$ |
| a stochastic or dynamic intervention | item 9 has stochastic $\pi^*$ and `concrete` has dynamic rules, but the study covers static arms only; a later part adds them with their own cells |
| `eliminate=` | no source gives the continuous-time elimination EIF (plan 11.3) |
| `cluster=`, observation `weights=` | no source treats either; the influence curve would need the cluster sum and the weighted empirical process |
| known `treatment_probabilities=` or `censoring_probabilities=` | the continuous-time form of a known censoring mechanism is a known $S_c(t \mid a, L)$ function, which a column per grid time does not declare. A known propensity is easy, but it is left for the same later part so one study covers both **[derivation]** |
| `rmst()`, `rmtl()` | the restricted mean is $\int_0^\tau S$, whose EIF is the integral of the risk EIFs over every $t \le \tau$. Targeting the grid solves it only on the grid. Item 10 Theorem 1 would support it with a fine grid, but no cell measures it |
| a bootstrap, `repeats > 1` | the full bootstrap refits the selector on each resample. It is sound but slow, and nothing measures it yet. A second-stage-only bootstrap (PyTMLE) is never offered: it holds the nuisance fits fixed (sources 8.8) |
| `msm=`, `isotonic=`, `node_bounds=`, `ratio_trim=`, `simulated_confounding`, `truncation_curve()` | grid-node concepts with no continuous-time counterpart here |
| delayed entry, interval censoring, time-varying covariates | out of every source's scope |

Rev 1 trims the plan's compositions (8a "Compositions"): the plan listed `rmst()` and the full
bootstrap for PR-G1. This note moves both to the X6 row so the first study stays one size and one
interval type. The E-value for the risk ratio ships, because it reads the RR interval only.

## 2. Where it lives in the API

**Design.** `TimeToEvent(..., grid="continuous")`. Today `grid=None` bins integer times and any
grid refuses a censoring time between two grid times [confirm: `from_time_to_event` raises
`DataError` there]. A string value is the switch the plan asked PR-G1 to name. `CausalStudy`
then builds a new container, `ContinuousSurvivalData` (section 8), and never bins. The causes,
labels and refusals of `TimeToEvent` (positive finite times, integer codes, at least one event per
cause) are reused [confirm: they are factored so a second container can call them].

**Targets.** `horizons=` on `identify(...)` names the target times, as on a binned design
[confirm: `RegimeMean`/`RiskDifference` carry `horizons` through to the engine]. On a continuous
design `horizons` is required (no default grid: pytmle defaults to the last event time, which is
where $S$ is smallest). Each target time must be at most the largest observed event time of every
arm, and refused otherwise.

**Method.** `TMLEMethod` (the default method) on a continuous design routes to the new engine,
`ContinuousSurvivalTMLE`. Every other method class refuses on a continuous design with one text
naming X6 and the binned alternative ("declare a grid, or use `TMLEMethod`"). `TMLEMethod`
settings that have no meaning here (`survival_model`, `targeting="iterated"` and similar) are
refused by name [confirm: list them from `TMLEMethod.estimator_kwargs(longitudinal=True)`].

New `TMLEMethod`-level keywords, passed through `estimator_kwargs`:

| keyword | values | default |
| --- | --- | --- |
| `nuisance_mode` | `"selected"`, `"cross_fitted"` | `"selected"` |
| `norm` | `"covariance"`, `"variance"`, `"euclidean"` | `"covariance"` |
| `hazard_library` | a sequence of hazard learners (section 5) | the default Cox library |
| `censoring_library` | the same | the default Cox library |

`n_folds`, `g_bounds`, `max_iter` (the update cap) and the treatment learner reuse the existing
`TMLEMethod` fields [confirm names]. The engine is also importable for array input,
`cleverly.survival.ContinuousSurvivalTMLE(...).fit(frame, time=, event=, treatment=, baseline=)`,
as `LTMLE` is beside `CausalStudy`.

## 3. Data structures

Let $n$ units, the sorted distinct observed times $u_1 < \dots < u_M$ of any event or censoring up
to $t_K$, and $J$ causes. All nuisances are step functions on that grid (Breslow-type jumps), so
every integral is a finite sum over $m \le M$.

| array | shape | meaning |
| --- | --- | --- |
| `dLambda[j]` | $(2, n, M)$ | cause-$j$ hazard jump at $u_m$ for unit $i$ under arm $a$ |
| `dGamma` | $(2, n, M)$ | censoring hazard jump |
| `S` | $(2, n, M)$ | all-cause survival just after $u_m$, product limit (p1) |
| `Sc_minus` | $(2, n, M)$ | censoring survival just before $u_m$ |
| `F[j]` | $(2, n, M)$ | cumulative incidence at $u_m$ |
| `pi` | $(2, n)$ | propensity of each arm, bounded (section 6) |
| `atrisk` | $(n, M)$ | $1\{\tilde T_i \ge u_m\}$ |
| `dN[l]` | $(n, M)$ | $1\{\tilde T_i = u_m, \Delta_i = l\}$ |

At $n = 4{,}000$ with $M \approx 4{,}000$, one $(2, n, M)$ float64 array is 256 MB. With
$J = 2$ the engine holds about eight of them, near 2 GB. **[derivation]** Two reductions keep it
inside the 4-core, 16 GB runner: only the factual-arm slice enters the score, so the update needs
`dLambda[j][A_i, i, :]`, an $(n, M)$ array, while the counterfactual arm is needed only for the
plug-in $F_j(t_k \mid a^*, L_i)$ at $K$ times; and both can be computed in blocks of units. The
implementation computes the counterfactual-arm arrays on demand per arm and stores the factual
arm only. [confirm by measuring peak memory at $n = 4{,}000$ in the pilot.]

Ties: an event and a censoring at one time are ordered event first (as `TimeToEvent` and
`survtmle`): the unit is at risk for both and censored after the event jump.

## 4. The algorithm

### 4.1 Efficient influence function (item 10 Sec 3.1)

For arm $a^*$, cause $j$, time $t_k$:

$$D^*_{a^*, j, k}(O) = \sum_{l=1}^J \sum_{m:\, u_m \le t_k}
w_{a^*}(u_m)\, h_{j, l, k}(u_m)\, \bigl(dN_l(u_m) - 1\{\tilde T \ge u_m\}\, d\Lambda_l(u_m \mid A, L)\bigr)
\; + \; F_j(t_k \mid a^*, L) - \Psi_{a^*, j, k},$$

$$w_{a^*}(u) = \frac{1\{A = a^*\}}{\pi(a^* \mid L)\, S_c(u^- \mid a^*, L)}, \qquad
h_{j, l, k}(u) = 1\{l = j\} - \frac{F_j(t_k \mid A, L) - F_j(u \mid A, L)}{S(u \mid A, L)}.$$

Every cause $l$ has a term, so the update moves every cause's hazard, reported or not (p2).
**[derivation]** On tied (discrete) jumps the formula is exact with $S(u)$ just after $u$ and
$S_c(u^-)$ just before, which is the form of the discrete-time EIF of the Aalen-Johansen
functional; the exact-law check in section 9 is on a discrete law, so it tests this form directly.

### 4.2 The universal least favourable submodel (item 10 Def 1, Sec 3.4)

Stack the targets of both arms, every cause and every time into one vector of length
$P = 2 J K$. Write $P_n D^*$ for the vector of empirical means of the score parts (the first sum),
and $\Sigma_n$ for the empirical covariance of $D^*$. One recursive step with step size
$\delta$:

$$d\Lambda_l(u \mid A, L) \leftarrow d\Lambda_l(u \mid A, L)\,
\exp\!\Bigl(\delta\, \frac{\langle P_n D^*, \; w(u) h_l(u) \rangle_{\Sigma}}{\lVert P_n D^* \rVert_{\Sigma}}\Bigr),$$

where $w(u) h_l(u)$ is the vector over the $P$ targets and $\langle x, y \rangle_\Sigma = x^\top
\Sigma_n^{-1} y$ (`"covariance"`), $x^\top \mathrm{diag}(\Sigma_n)^{-1} y$ (`"variance"`) or
$x^\top y$ (`"euclidean"`).

**Both arms' hazards are tilted for every unit.** **[derivation]** Item 10's hazards are functions
$\lambda_l(t \mid a, L)$, and the submodel tilts the whole function. The direction at $(t, a, L)$
is the clever covariate as a function of $(a, L)$,
$c_{a^*, j, l, k}(t, a, L) = 1\{a = a^*\}\, h_{j, l, k}(t \mid a^*, L) / (\pi(a^* \mid L)\,
S_c(t^- \mid a^*, L))$; the at-risk indicator and the counting process belong to the score, not the
direction. So $\lambda_l(\cdot \mid a^*, L_i)$ moves for every unit $i$, treated or not, through
the targets of arm $a^*$ only, and the plug-in $F_j(t_k \mid a^*, L_i)$ reads the moved hazard.
The score $P_n D^*$ uses each unit's factual arm. Moving only the units with $A_i = a^*$ would
leave the plug-in on the initial fit for the others; check 4 mutates exactly this. [Review: check
this reading against item 10 (4)-(7) and `concrete`'s `doTmleUpdate.R`.]

After each step recompute $S$ (product limit), $F_j$ and $D^*$. Step control as `concrete`: start
at $\delta = 0.1$ [`OneStepEps`], halve $\delta$ and reject the step when $\lVert P_n D^*
\rVert_\Sigma$ rises or any $F_j$ or $S$ leaves $[0, 1]$; no 1.1 slack (pytmle). $\Sigma_n$ is
recomputed every step [confirm against `concrete`: it may hold $\Sigma_n$ at the initial fit; item
10 App C uses the current one].

**Stop** when $\max_p |P_n D^*_p| / \hat\sigma_p \le 1 / (\sqrt n \log n)$ with $\hat\sigma_p^2 =
P_n (D^*_p)^2$ (`concrete` (12)). Cap: `max_iter` updates (default 500). An unconverged fit keeps
its estimate, records `converged=False` and the targets with their ratio to the cutoff
(`concrete` Sec 3.5), and warns. A $\delta$ below $10^{-8}$ ends the loop as unconverged.

### 4.3 Influence curve and variance

The reported influence curve of each target is $D^*$ at the final fit. RD and RR curves by the
delta method. Wald SE $\sqrt{P_n (D^*)^2 / n}$. Clusters and weights are refused (section 1), so
no sandwich is needed.

## 5. Nuisances

**Propensity.** The existing point-treatment treatment learner of `TMLEMethod` (default library)
[confirm the default treatment learner and its cost; the fast tests pass a logistic]. In
`"selected"` mode it is fitted on all rows (the sources' setting); in `"cross_fitted"` mode out of
fold.

**Hazard learners.** A hazard learner is an object with
`fit(X, time, event) -> self` and `cumulative_hazard(X, times) -> (n, len(times))` where `event`
is a 0/1 indicator of the modelled cause (other causes and censoring are censoring for that fit,
the cause-specific hazard). `X` holds $A$ and $L$. Jumps come from differencing at the grid.

PR-G1 ships one family, `CoxHazard(formula_terms, penalty=0.0, ties="breslow")`:

- partial-likelihood fit by Newton with a ridge penalty option, Breslow ties, Breslow baseline
  hazard [derivation: about 150 lines of numpy/scipy; exact gradient and Hessian];
- terms: `"treatment"` ($A$ only), `"main"` ($A + L$), `"interaction"` ($A \cdot L$, main and
  interaction terms), and a stratified variant `CoxHazard(..., strata="treatment")` (separate
  baselines per arm);
- a `StratifiedNelsonAalen(by=columns)` learner that is saturated on discrete covariates, used by
  the reduction checks (section 9) and available to users.

**Recommendation: write our own Cox fitter, no `scikit-survival` extra.** The plan named
scikit-survival (extra `survival`). The engine needs only Breslow cumulative hazards on a time
grid, which is short, exact and testable against a closed form; a new extra costs a CI job, a docs
build path and a `[confirm]` on every sksurv release (it pins scikit-learn tightly, 0.28.0 on
cp313). A sksurv estimator still works in `"cross_fitted"` mode through a thin adapter that reads
`predict_cumulative_hazard_function`, without importing sksurv in cleverly [duck typing]. Decision
for Eric (section 11, question 1).

**The default library** (each cause and censoring): `concrete`'s two models, `"treatment"` and
`"main"`, plus `"interaction"` and the stratified `"main"`. **Selection**: the discrete selector by
$V$-fold cross-validated negative log partial likelihood (`concrete`), folds stratified by event
type, then refit on all rows. `n_folds` reuses the method's field (default 10 [confirm]). The
state learner (item 13) replaces the selector in PR-G2.

**Modes.**

- `"selected"` (default): the selected model is refit on all rows, and every nuisance is a full
  sample fit. The interval rests on item 10 conditions (i)-(iii) with a finite Cox library, which
  is a Donsker class (sources 8.5 **[derivation]**). The support status is the study's.
- `"cross_fitted"`: each fold's hazards and propensity are fitted on the other folds and predicted
  on it; the targeting runs on the pooled out-of-fold predictions; seeded, shuffled, stratified
  folds (p4). No source proves this interval (sources 8.9 **[derivation]**), so its rows carry the
  experimental status until the study's cross-fitted cells pass, and the docs say the condition
  (the cross-fitted remainder at $o_P(n^{-1/2})$). A hazard learner here can be anything with the
  interface above.

## 6. Positivity bound

`g_bounds` bounds $\pi(a \mid L)\, S_c(u^- \mid a, L)$ from below at $c_n = 5 / (\sqrt n \log n)$
(`concrete` code default; the plan) [confirm: reuse `g_bounds` or a new `weight_floor`; a point
`g_bounds` is a pair of propensity bounds, so a new keyword may be clearer]. The share of
(unit, time) weights at the bound is reported. The docs do not call the bound a coverage repair:
raising it lowered coverage under poor overlap in pytmle's study (sources 8.8).

## 7. Curve, band and diagnostics

### 7.1 Curve

`result.curve()` returns the targeted $\Psi_{a^*, j, k}$ over $k$ with pointwise intervals, one row
per arm, cause and time, plus the RD rows. Item 10 Theorem 1 supports the curve on $[0, t_K]$ only
when the grid mesh is $O_P(n^{-1/3-\eta})$; with a user grid of a few times, the curve is a set of
points. The docs say so.

### 7.2 Band

`simultaneous=True` reports a sup-t band over the $K$ times of each (arm, cause) and of each RD,
by `cleverly.inference.multiplier.simultaneous_bands` on the influence curves [confirm it takes
estimates built here], `band_scale="logit"` for the risks as elsewhere. `concrete` simulates the
same multivariate-normal quantile from $\Sigma_n$; the multiplier band approximates it.

### 7.3 Off-grid check

Item 10 Table 4: draw 100 times uniformly on $(0, t_K]$, evaluate $P_n D^*_t$ at each with the
final hazards, and report the share with $|P_n D^*_t| / \hat\sigma_t \le 1/(\sqrt n \log n)$. A
diagnostic in `summary(detail="full")` and on the record, not a gate and not a refusal.

## 8. Result, record and module layout

- `src/cleverly/survival/` (new package, plan 9): `data.py` (`ContinuousSurvivalData`), `cox.py`
  (`CoxHazard`, `StratifiedNelsonAalen`, the selector), `engine.py` (`ContinuousSurvivalTMLE`),
  `result.py` (`ContinuousSurvivalResult`), `_summary.py`.
- `ContinuousSurvivalResult(Mapping[str, ParameterEstimate])` with parameter names
  `risk_regimen[a, t]`, `cif_regimen[a, cause @ t]` and `risk_difference[...]` in the binned form
  [confirm the binned names, so `CausalStudy`'s prefixes map without a new table]; `contrast()`,
  `ratio()`, `curve()`, `evalue()`, `summary()`, `to_frame()`, `to_dict()`, `save()`.
  `LongitudinalResult` is not reused: it is built on node-indexed `LongitudinalData`.
- `ContinuousSurvivalRecord`: selected learner per nuisance with CV losses, update count,
  converged, final $\max_p |P_n D^*_p|/\hat\sigma_p$ against the cutoff, bounded-weight share, the
  off-grid share. A summary fixture for each new class with `summary`/`to_frame`/`to_dict`
  (`tests/unit/summary_fixtures`), with a table (the part F lesson).
- `IdentifiedEffect`, the support engine key `("tmle", "continuous")`, refusal registry entries
  and serialization [confirm the registries to touch: `_support_rows`, `serialize`, `vocabulary`,
  the repeat-witness and refusal tables, clause bindings; part F needed edits to five shared
  allow-lists and two witness tables, each needing Eric's OK].

## 9. Checks (fast tier)

Exact laws: a discrete-time two-cause law on integer times with discrete $L$ (as
`make_point_survival`'s competing scenario) treated as continuous data.

1. **Reduction.** With `StratifiedNelsonAalen` by $(A, L)$ for every hazard and a saturated
   propensity, the initial fit is the stratified Aalen-Johansen NPMLE, which already solves every
   score: the update makes zero steps and the estimate equals the hazard `LTMLE` on the same data
   binned at the integers with saturated learners, to 1e-10 (plan 8a "Checks", restated for
   saturated fits). [confirm: hazard `LTMLE` with saturated learners equals the NPMLE.]
2. **IC equals the Gateaux derivative** on the exact law: perturb the law's point masses and
   compare the finite difference of $\Psi$ with $E[D^* \cdot \text{direction}]$, every target.
3. **Exact-law identity with misspecified hazards.** With the true propensity and censoring
   and a wrong (non-saturated Cox) hazard, the targeted estimate solves $P D^* = 0$ under the
   exact law, so it equals the truth up to the update tolerance (double robustness, item 9 Sec 4.2,
   remainder zero when $G$ is right). And the converse with the true hazards and a wrong $G$.
4. **Mutations** each fail a check above: freezing a non-reported cause's hazard in the update
   (p2); clipping $h$ in the update only (p3); $S = \exp(-\Lambda)$ instead of the product limit
   (p1); evaluating the clever covariate at the factual arm only (section 4.2).
5. **Norms.** The three norms reach the same estimate on the exact law to the stop tolerance.
6. **Monotone and additive.** $\sum_j F_j(t) + S(t) = 1$ and $F_j$ nondecreasing in $t$ at every
   step (item 10 Tables 1-2).
7. **Cox fitter** against a closed form (two-group exponential, the log hazard ratio from the
   partial-likelihood score) and against `lifelines` only if it is already in the venv [confirm;
   otherwise a hand-computed Breslow example].
8. **Refusals** before any learner, each naming X6; the `TimeToEvent(grid="continuous")` refusals
   of the other methods.

## 10. Registered study `continuous-time-survival`

Design rules from sources 8.7-8.8; sizing by a pilot, declared before the run, as parts B and F.

- **Law.** Hage et al. (2025) scenario 1 (both correct) and scenario 3 (outcome model wrong), two
  causes, constant cause-specific hazards with $X_1, X_2$ indicators of a 3-level factor and
  $X_3 \sim N(0, 1)$; truth in closed form integrated over $X$ (Suppl S1, read as the distribution
  function, sources 8.7 caution 1). Censoring: Hage's is independent of $X$ and $Z$, so add a
  covariate-dependent censoring law (an exponential censoring hazard in $X_3$ and $Z$) for the
  dependent-censoring cell.
- **Cells**, each in both nuisance modes: both correct; hazard wrong (Hage scenario 3, an
  arm-specific misspecification, FINDINGS 2); propensity wrong (omit $X_3$, FINDINGS 6); censoring
  model wrong under dependent censoring; a positivity-stress cell (Hage S2, $\omega = (6, -1, 1)$),
  reported, expected to undercover, not gated.
- **Targets.** Both causes, both arms and the RD at three times (the 25th, 50th and 75th percentile
  of the observed event times under the law, fixed by the truth computation).
- **Gates** (selected mode): coverage and SE ratio per row in the calibration band, standardized
  bias inside 0.2, band coverage of each (arm, cause) curve. Cross-fitted rows gated the same way
  but registered experimental until they pass.
- **Size.** Primary $n = 1{,}000$ and $4{,}000$ (the plan asks $n \ge 1{,}000$); replicates from the
  pilot by the arm-pooled predictive rule.
- **Cost.** The selector fits 4 Cox models x 3 hazards x 10 folds per replicate; one replicate at
  $n = 4{,}000$ is perhaps 10-30 s single core [confirm in the pilot]. The pilot decides whether
  $n = 4{,}000$ fits a local `--jobs 16` run.
- **Comparators** (never blocking, local R): `concrete` pinned by commit, CIF agreement to about
  1e-3 from its time grid (FINDINGS 7); pytmle 0.7.0 in its own environment.

## 11. Open questions for Eric and review

1. **Own Cox fitter instead of a `scikit-survival` extra** (section 5). Recommended: own fitter in
   core; sksurv learners usable through duck typing in cross-fitted mode.
2. **`TimeToEvent(grid="continuous")`** as the switch (section 2). Alternative: a separate design
   class `ContinuousTimeToEvent`. Recommended: the string value, one design class for one data
   shape.
3. **Scope trim** (section 1): `rmst()` and the full bootstrap move to X6. Recommended.
4. Review: the counterfactual-arm tilt reading of item 10 Def 1 (section 4.2).

## 12. Order of work

1. Container and design switch, Cox fitter and selector, with their tests.
2. Engine: EIF, one-step update, stop rule, record; checks 1-6.
3. Result, contrasts, curve, band, summary, serialization, refusals, method routing.
4. Implementation review (Opus medium).
5. Study law, truth and pilot; declaration; design review; brief to the coordinator.
6. After the run: registration, docs (technical reference page, survival user-guide section,
   roadmap X6 rewrite), PR.
