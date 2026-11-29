# X7 plan review 3 (rev 4)

**Verdict: amend then implement.**

Plan read at plans `origin/main` dbc01375 (`rows/X7/plan.md` rev 4). The diff read was
`git diff 0914ff78 dbc01375 -- rows/X7/plan.md`, against `rows/X7/plan-review-2.md` and its
"Remediation (plan rev 4)" table. Code read at cleverly-tmle 305c37c. This review is narrow. It
checks each review-2 fix and the text each fix touched. The settled decisions were not reopened.

Counts: **0 blockers, 2 majors, 5 minors, 1 nit.**

The scratch script is `/tmp/claude-0/x7review3/restrict.py`. It was run as
`/home/user/cleverly-tmle/.venv/bin/python restrict.py {binary|shift}`, and its outputs are
`bin.out` and `shift.out` in the same folder. They are kept because the findings cite them. The
script monkeypatches `_nuisance.fit_on_rows` to drop rows whose weight is zero, which is the
rev 4 implementation site. It then refits with two fills of the C = 0 rows. The law is the one
from review 2's `fill.py`, plus a continuous dose with `Shift(0.5, None)`.

## Review-2 findings

| finding | status | note |
| --- | --- | --- |
| N1 zero-weight rows move learners | **not resolved** (partly) | Restricting in `fit_on_rows` removes the fill dependence on binary fits (in sample, cross-fitted, and in SuperLearner inner folds). The continuous-dose density does not go through `fit_on_rows`, so the S1 shift primary still depends on the fill (M1) |
| N2 refits bypass the design | resolved | The dispatch in `_fit_single` reaches `fit`, `refit` and every refuter. The `retarget` route is sound. The residuals are in M2 (placebo with A in V), minor 1 (planner) and minor 2 (retarget's inputs) |
| N3 row-counting readers | resolved | T-A7b is added and T-A7's diagnostics are listed. The anchors are right (`tmle.py:5345-5380`, `positivity.py:683-700`) |
| N4 tilt rank | resolved | Pivoted QR runs on the evaluated columns. The rank is invariant to the row scaling by 1/π*, so selecting once is enough. The tilt rank is not recorded (nit 1) |
| minor 1 (ratio map on pass 2) | resolved | T-A2 checks that `rr` equals `ratio`. The retarget case is in minor 2 |
| minor 2 (fold strata) | resolved in §2.1 | §3 still says "stratified by $C$ and the treatment" (minor 3) |
| minor 3 (certainty stratum) | resolved | The interaction between the bounded iterates and T-A2 is in minor 5 |
| minor 4 (S1 shift form) | resolved | α = −2.63 matches review 2's `shift.py` (α = −2.629, minimum 0.0408, on the same law: W₁ ~ N(3, 1)) |
| minor 5 (S1 control rules) | resolved | |
| minor 6 (S2 design II control) | resolved | |
| minor 7 (stratum codes) | resolved, with gaps | The codes reach `covariance()`. The intermediate consumers are not named (minor 4) |
| nit 1 (`future_treatment`) | resolved | |
| nit 2 (constant V columns) | resolved | |

## Checks that pass (no finding)

- **Restriction at `fit_on_rows` on binary fits.** `cross_fit_companion` sends every fold fit
  through `fit_on_rows` (`_nuisance.py:1349`), and the arm models are fitted there too (`1764`).
  `fit_on_rows` slices `design[rows]` before `fit_learner`, so a SuperLearner draws its inner
  folds only from the rows it is handed. With zero-weight rows dropped there, `bin.out` shows:
  `binary default SL in-sample, restricted: |d psi|=0.000e+00 |d se|=0.000e+00` and
  `binary default SL cross-fit, restricted: |d psi|=0.000e+00 |d se|=0.000e+00`. As shipped, the
  same fits give 6.29e-4 and 4.58e-4. The screened learner's support already reads only
  positive-weight rows (`learners/screeners.py:310`).
- **Dispatch reach.** `fit` goes through `_fit_prepared` to `_fit_single` (`tmle.py:2147`).
  `refit` calls `estimator._fit_single` (`3070`) and `_planned_refit` calls
  `_planned_fit_single` (`3095`). The refuter lines cited (`refute.py:3608, 5934, 6207, 6227,
  6420, 6466`) are all `refit` calls or `refit` definitions. `_point_engine` fits through
  `estimator.fit` (`study.py:7889, 8209`), so it is covered too.
- **`retarget` soundness.** `truncation_curve` calls `estimator.retarget(result.data,
  repeat.nuisance, g_bounds=pair, ...)` for each repeat (`positivity.py:1654-1665`).
  `result.data` carries the weights $C/\pi^*$, so retargeting pass 2 solves the pass-2 equation
  at the new bound. The sampling equation $\sum (C/\pi^* - 1) G_{n,k} = 0$ reads only $\pi^*$
  and the held $G_n$, so it stays solved. Any $G$ that is a function of $V$ gives a valid
  augmentation, and the held $G_n$ costs only efficiency. Both equations hold, as the plan
  states.
- **Refute adapter anchors.** `_permuted_treatment` is at `refute.py:888-905` and permutes the
  whole column unless the treatment is missing. `_subset_draw` is at `5322-5340`. The
  `future_treatment` refusal is at `1370-1382`.
- **Frozen folds for T-A11.** Each repeat holds its folds (`refute.py:5399`, `repeat.folds`),
  so `frozen_folds=<the fit's folds>` can be written.
- **Other anchors.** `tmle.py:7075` (`stratify_folds == "none"`), `tmle.py:1491`
  (`_frozen_folds`) and `base.py:910` (`cluster=self.data.cluster`) are all where the plan says.

## New findings

### M1 (major). The continuous-dose density bypasses `fit_on_rows`, so the S1 shift primary still depends on the fill

**Evidence.**

- On a continuous treatment, `fit_nuisances` fits the density with
  `fit_conditional_density(treatment_model, data.mechanism_covariates, data.treatment,
  data.weights, folds, ...)` or `fit_mixed_density` (`_nuisance.py:2665-2687`), with no
  `fit_mask`.
- That function's fold loop calls `fit_learner` directly (`learners/density.py:2102-2113`). It
  reads the bin edges from every row unless a mask is passed (`density.py:2023-2026`).
- The S1 shift family has a continuous A that is phase-2 only, so the fill values on C = 0 rows
  set the bin grid and enter the hazard fits.
- With `fit_on_rows` restricted, `shift.out` shows:

  ```
  shift default SL in-sample, restricted (A and W2 refilled): |d psi|=1.346e-04 |d se|=4.119e-05
  shift default SL in-sample, restricted (A refilled only):   |d psi|=1.695e-04 |d se|=3.605e-05
  shift default SL in-sample, restricted (W2 refilled only):  |d psi|=3.051e-05 |d se|=2.267e-05
  ```

- A preflight reader of fill values also showed up. A constant fill of 0 for A was refused by
  `_refuse_undeclared_atoms` (`interventions/policy.py:3062`, "records the dose 0 on 797 of 1500
  rows"), and `check_declared_atoms` passes `np.ones(data.n)` (`_nuisance.py:2657-2663`).
- The plan names `fit_on_rows` as the single place for the restriction (§2.1). Implemented that
  way, the gated S1 primary would carry the fill. T-A7 would catch it only after the code is
  written.

`fit_on_rows` also gives no way to tell a two-phase call from an ordinary one. It takes no data
argument, and six other estimators call it (`reduced.py:1208, 1345`, `ctmle.py:3976, 3999, 4516,
5649`, `datasets/treatment_rules.py:366`). Zero user weights are legal on ordinary fits
(`data/weighting.py:151`). An unconditional filter would therefore change ordinary fits, which
breaks the plan's "ordinary weighted fits do not change".

**Remediation.**

- Restrict through the existing `fit_mask` rather than inside `fit_on_rows`. Both helpers already
  take it: `cross_fit_companion` intersects it with each training fold (`_nuisance.py:1311,
  1423`), and in the density it restricts the training rows and the edge rows.
- On a two-phase fit only, `fit_nuisances` should pass `fit_mask = existing mask & (weights > 0)`
  to every cross-fit call and to `fit_conditional_density`, `fit_mixed_density` and the
  classifier ratio route.
- Name the dose preflights (`check_declared_atoms`, `_refuse_undeclared_atoms`,
  `declared_support_bounds`) among the readers to restrict.
- Make the S1 shift family, with A phase-2 only, a required case of T-A7 and T-A7b.

### M2 (major). The placebo with A in V refits the sampling model on a V that no longer explains C

**Evidence.**

- §3 "Refute adapters" and §6 permute the treatment "among all rows when it is [in V]" and rerun
  the whole two-phase fit. The random common cause, by contrast, adds its column to V.
- In the data, C was drawn from the original A. On the fitted-π routes, the refit regresses C on
  $V' = (W, Y, A_{\text{perm}})$.
- MAR given $V'$ fails whenever A carries information about C, or about the phase-2-only
  variables, beyond (W, Y). So the refit's weights are wrong, and the placebo can read nonzero
  under a true null.
- The declared-π route is unaffected, because π stays attached to each row.
- §6 refuses dummy_outcome and the other generated-outcome refuters for exactly this reason when
  $Y \in V$: "needs the original Y kept as a sampling variable; no adapter does that". The
  placebo with $A \in V$ is the same composition, but the plan supports it.

**Remediation.** Choose one of these:

- Keep the original A in the record's V as a sampling variable. `sampling_learner` and
  `phase_one_learner` read the original A, and the outcome analysis reads the permuted A.
- Refuse the placebo with `implementation_gap` X7 when $A \in V$, as dummy_outcome is refused.

Either way, add a T-A11 case: a fitted-π placebo with $A \in V$ on a law where A drives C.

### Minor

1. **The planner dispatch misses `fit()`'s preview.**
   - `_planned_fit_single` is reached only from `_planned_refit` (`tmle.py:3095`).
   - `TMLE._planned_fits` goes through `_plan_prepared` to `_plan_single` (`tmle.py:2227, 2284`)
     and never meets it.
   - `assert_refused_before_any_call` replays every refusal test through the preview
     (`tests/unit/_declaration_support.py:77-93`). The X7 refusals at `fit_two_phase` entry would
     therefore fail preview parity, and `planned_fits` would count one pass.
   - Put the planner dispatch in `_plan_single`, which both previews reach. Count both passes,
     `sampling_learner` and `phase_one_learner`.
2. **`retarget`'s inputs are not stated.**
   - `retarget(data, nuisance, ...)` receives no result (`tmle.py:6520`), and the record (§3)
     does not hold $G_n$, π* or the map $c_{kj}$. State where the held $G_n$ and π* of each
     repeat live (on `NuisanceEstimates`, or on the record per repeat).
   - "Overridden on a two-phase result" is imprecise, because `retarget` is an estimator method.
     The dispatch has to be inside `TMLE.retarget` / `_retarget_detailed`, keyed on
     `data.two_phase`.
   - At a new bound, ψ* changes, so $c_{kj}$ has to be recomputed from the retargeted pass-2
     curves for the ratio augmentation (review-2 minor 1).
   - The other caller is `sensitivity/_derived.py:50`: the derived risk ratio of `evalue`, a
     supported §6 row. Name it.
   - Extend T-A11 to a second bound: `truncation_curve` at another bound must equal a refit
     whose pass 2 uses that bound with $G_n$ and π* held. Also check the `evalue` derived rr.
3. **Stale text in §3.**
   - "Engine" still says the partition is "stratified by $C$ and the treatment" (plan line
     320), against §2.1's "by C alone".
   - "Data" still says zero-weight rows are "contributing nothing" (line 294), against §2.1's
     new paragraph.
   - Fix both, so the implementer reads one rule.
4. **The stratum codes' consumers are not named (minor 7 residual).**
   - `contrast()` and `ratio()` go through `smooth_contrast` / `ratio_contrast`, which call
     `make_estimate(..., cluster=cluster)` (`inference/results.py:463, 534`;
     `base.py:961, 1049-1134`).
   - The joint matrix goes through `influence_covariance` (`inference/cluster.py:360`), not
     `influence_variance`.
   - The bands take `cluster` through `band_options` into `simultaneous_bands` /
     `median_bands` (`tmle.py:3933-3945`). Their multiplier draws need curves centred within
     each stratum.
   - Name these, or take the simpler route: centre each case-control curve within its outcome
     stratum before stamping. The i.i.d. variance, covariance and multiplier bands of the
     centred curve are then the stratified ones (up to ddof), with no `strata=` argument.
5. **The bounded iterates against T-A2's 1e-8 sum.**
   - Rev 4 bounds every iterate π* to [`sampling_bounds`, 1 − 1e-6].
   - At a row clipped to the lower bound, the logistic step's fitted value is not the π* used,
     so the constant-direction score $\sum C/\pi^* - n$ is not solved exactly.
   - T-A2 nevertheless requires $\sum C/\pi^* = n$ to $10^{-8}$, while the stopping rule is
     $\hat\sigma/(\sqrt n \log n)$.
   - State that the stopping rule is evaluated at the bounded π*. Either give T-A2 a law with no
     clipped row, or apply the 1e-8 check only when the bound share is zero.

### Nit

1. Review-2 N4 asked for the tilt rank in `extra["two_phase"]`. The §3 "Result" list records the
   basis rank only. Add the tilt rank.

## Remediation (plan rev 5)

| finding | plan rev 5 |
| --- | --- |
| M1 densities bypass the restriction | §2.1 "Learners see phase-2 rows only": on two-phase fits only, `fit_nuisances` passes `fit_mask` to every cross-fit call and to `fit_conditional_density` / `fit_mixed_density`; the dose-atom preflights read the same rows; ordinary fits unchanged. T-A7 also runs on the shift family's density route. |
| M2 placebo with $A \in V$ | §6 placebo row and the §3 adapter text: refused, `implementation_gap` X7, when $A \in V$; supported when $A \notin V$. |
| minor 1 planner dispatch | §3 dispatch names `_plan_single` (`tmle.py:2227, 2284`); new T-A12 preview parity (refusals and `planned_fits`). |
| minor 2 retarget inputs | §3: dispatch inside `TMLE.retarget` / `_retarget_detailed` keyed on `data.two_phase`; held $G_{n,j}$ and $\pi^*$ on pass-2 `NuisanceEstimates`; $c_{kj}$ recomputed; `sensitivity/_derived.py:50` named; T-A11 extended to a second bound and the `evalue` derived rr. |
| minor 3 stale §3 text | "stratified by $C$ alone"; Data bullet now says the learners never see zero-weight rows. |
| minor 4 stratum consumers | Simpler route adopted: each design I curve is centred within its outcome stratum (scaled to the ddof-1 convention) before stamping, so variance, `influence_covariance`, `smooth_contrast` / `ratio_contrast` and the bands need no new argument. The prevalence term enters the curves as one shared component orthogonal to them (new text; please check). |
| minor 5 clipping vs T-A2 | §2.1: stopping rule evaluated at the bounded $\pi^*$, exact score only when the bound share is zero; T-A2's 1e-8 check on a law with no clipped row. |
| nit tilt rank | recorded in `extra["two_phase"]`. |
