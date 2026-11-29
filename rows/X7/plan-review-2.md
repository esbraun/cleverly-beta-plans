# X7 plan review 2 (rev 3)

**Verdict: amend then implement.**

Plan read at plans `origin/main` 0914ff78 (`rows/X7/plan.md` rev 3). The diff read was
`git diff 968b8abe 0914ff78 -- rows/X7/plan.md`. The previous review is `rows/X7/plan-review.md`,
with its "Remediation (plan rev 3)" table. Code read at cleverly-tmle 305c37c. This review is
narrow: it checks each fix and the sections the fix touched. Accepted items were not reopened.

Counts: **2 blockers, 2 majors, 7 minors, 2 nits.**

Scratch scripts are in `/tmp/claude-0/x7review2/` (`fill.py`, `learners.py`, `basis.py`, `shift.py`,
`cc2.py`). Each was run as `/home/user/cleverly-tmle/.venv/bin/python <script>`. They are kept
because the findings cite them.

## Previous findings

| finding | status | note |
| --- | --- | --- |
| B1 admitted configurations | resolved | §1 has the admitted list and the refusal rows. T-A4 is parametrised per family, with a move to the refusals on failure. Rule fields are carried (§3) |
| B2 n-row curves with n2-row data | **not resolved** | Option (a) is adopted, but its premise is false: zero-weight rows do not contribute nothing to the nuisance fits (N1), and T-A7 cannot see every reader (N3) |
| B3 stale bands, `n_bootstrap` | resolved | The bands are rebuilt and `n_bootstrap` is refused (§1, §3, T-A10) |
| M1 two fold partitions | resolved | There is now one cohort partition, passed as frozen folds (`tmle.py:1491`, `refit` at 2999-3070). The stratification on the treatment reads fill values (minor 2) |
| M2 certainty stratum | resolved | It has a stratum, a mixture model, a refusal and T-A8. Gaps are in minor 3 |
| M3 rank-deficient tilt | **not resolved** | The curve basis is right and exact. The tilt matrix $(1, G_{basis})/\pi$ can still be rank-deficient, and the plan does not say what the rank check does (N4) |
| M4 Section 6 vs entry points | **not resolved** | The rows now match `PLOTS`, the sweep rows and the refuters. But every "whole fit rerun" row goes through `refit`/`retarget`, which bypass `fit_two_phase` (N2) |
| M5 S1 controls and shares | resolved | Shares are corrected, the arms are relabelled and the duplicate is dropped. Residual gaps are in minors 4 and 5 |
| M6 S2 witness | resolved | The arm means are the witnesses. Predicted i.i.d./true SE ratios on the review law: ey1 1.52 (J=1), 1.62 (J=3); ey0 1.23, 1.22 (`cc2.py`). Both are outside [0.93, 1.07]. The design II predicted term is missing (minor 6) |
| M7 Part B scope, design II prevalence | resolved | |
| M8 docs pages | resolved | |
| minor 1 (T-A1 on the code path) | resolved | |
| minor 2 (T-B2 identities) | resolved | |
| minor 3 (locators, txshift rule) | resolved | The rule is σ̂/(√n max(10, log n)), and "Figure 1" is gone |
| minor 4 (`with_weights`) | resolved | |
| minor 5 (support key learners) | resolved | |
| minor 6 (known mechanism, Q4) | resolved | |
| minor 7 (one n per record) | resolved | |
| nits 1-3 | resolved | |

## Checks that pass (no finding)

- **Fluctuation and plug-in with zero weights.** With GLM learners, a refill of the C = 0 rows
  (A 0 to 1, W2 0 to 7) changes nothing, in sample or cross-fitted. `fill.py` printed
  `GLM in-sample: |d ate|=0.000e+00 |d se|=0.000e+00` and `GLM cross-fit: ... 0.000e+00`. The
  pass-1 curve is exactly 0 on C = 0 rows (`basis.py`: `max|IC| on C=0: 0.0`).
- **`g_bounds="auto"`.** It resolves at Kish $n_{\text{eff}}=(\sum w)^2/\sum w^2$
  (`data/weighting.py:163-175`). Zero weights enter neither sum, and $\pi$ constant gives $n_2$.
- **Arm fractions and treated fraction.** Both are weighted: `causal_data.py:1164-1177`
  (`np.average(..., weights=self.weights)`) and `arm_share` (`causal_data.py:184`,
  `tmle.py:7180`).
- **Curve basis (M3).** On a weighted binary fit with zero weights, the pivoted QR keeps
  `['or', 'ey1', 'atc', 'att']`. Every reported curve is in that span, with a maximum relative
  residual of `1.24e-15` in sample and `2.48e-16` cross-fitted. The rr curve is exactly
  `IC_ey1/ey1 - IC_ey0/ey0` (`max 0.0`), so ratio curves are linear combinations with
  coefficients that depend on the estimate, and the combination is exact within each fit
  (`basis.py`). The same coefficients hold for $D^F = \mathrm{IC}/\tilde w$, because dividing every
  row by $\tilde w$ keeps the column relations.
- **S1 shift-law share (item 4).** It is attainable. For $\beta \in [-1, 1]$, $\alpha$ solving a
  0.30 share gives a 2·10⁶-draw minimum π of 0.037 to 0.063, and a median n = 4,000 sample minimum
  of 0.056 to 0.095. For example, β = −1 gives α = −2.629, a minimum of 0.0408 and
  P(C | Y=1) = 0.41 (`shift.py`). The default `sampling_bounds` at n = 4,000 is
  5/(√4000 · ln 4000) = 0.0095, so nothing is clipped. Practical positivity holds. Minor 4 covers
  the form.
- **S2 control witnesses (item 5).** They pass for design I. See M6 above.
- **Section 6 row names.** They match `PLOTS` (`test_plotting_result_matrix.py:79-90`), the sweep
  rows (`_capability_sweep_support.py:3158-3171`) and `_KNOWN_TESTS` (`refute.py:851-861`).
  `future_treatment` is the one exception (nit 1).

## New findings

### N1 (blocker). Zero-weight rows with filled values move the nuisance fits of the default library

**Evidence.** Plan §3 "Data" says that rows off phase 2 "carry weight zero, which the library
already keeps, counting toward n and contributing nothing". That holds for the estimating equations.
It does not hold for the learners:

- `fit_learner` passes every row with `sample_weight` to the final step
  (`learners/_fitting.py:266-279`). It never drops zero-weight rows.
- The default library puts `StandardScaler` before `LogisticRegressionCV` and `LassoCV`
  (`learners/library.py:76-79, 104-105`). The scaler receives no weights, so the fill values set
  the scaling and therefore the penalty.
- `HistGradientBoosting*` bins features on unweighted rows.
- `SuperLearner` draws its inner folds on all n rows, stratified on the target
  (`super_learner.py:346-352`). For the treatment model on C = 0 rows that target is the filled
  treatment.

`learners.py` fits each default-library learner of the treatment model with weights C/0.4 and
two fills of the C = 0 rows. It printed the maximum change in predicted probability on phase-2
rows:

```
hist_gradient_boosting       max|dp| on phase-2 rows = 1.904e-01
random_forest                max|dp| on phase-2 rows = 0.000e+00
lasso                        max|dp| on phase-2 rows = 2.580e-03
SL                           max|dp| on phase-2 rows = 3.990e-02
```

On the full default-learner TMLE, `fill.py` printed
`default SL in-sample: |d ate|=6.293e-04 |d se|=3.275e-04 |d att|=6.162e-04`.

So the estimate depends on an arbitrary fill. The S1 primary and its controls fit the default
library or a booster in both passes, so their results would carry the fill. T-A7 passes only if it
is run with GLM learners, which would be a pass for the wrong reason.

**Remediation.**

- Fit every nuisance learner of both passes on the positive-weight rows of each training fold
  only, and predict on all rows. This is a two-phase-only path in the nuisance fit, not a change to
  ordinary weighted fits. Equivalently, `fit_two_phase` hands the passes a phase-2 view for
  fitting and the cohort data for prediction and for the equations.
- Define the fill as a documented constant whose value cannot matter once the learners never see
  those rows.
- Run T-A7 on the default library and on the S1 booster, not only on GLM.

### N2 (blocker). Refits and retargets bypass `fit_two_phase`, so the "whole fit rerun" rows would run a fixed-weight TMLE

**Evidence.** Plan §3 "Engine" calls `fit_two_phase` "from `TMLE.fit` when `data.two_phase` is set,
and from `_point_engine`". None of the refutation paths and none of the truncation paths call
`TMLE.fit`:

- `TMLE.refit` calls `estimator._fit_single(data, ...)` directly (`tmle.py:3066-3070`), and so does
  `_planned_refit` (`tmle.py:3092-3095`).
- The refuters call `estimator.refit(...)` on `result.data`. The placebo and the random common
  cause go through `refute.py:6207-6227` and 6420. The subset goes through `refute.py:6466` (with
  `data.subset(index)`) and 5934. The empirical draws go through `refute.py:3608`.
- `truncation_curve` re-runs only the targeting step on the cached nuisances, through
  `estimator.retarget(...)` (`sensitivity/positivity.py:1474-1476, 1654`).

On a two-phase result, each of these would fit or retarget an ordinary weighted TMLE at the stored
weights $C/\pi^*$. There would be no sampling refit, no tilt and no augmentation, and the curve would
be zero on C = 0 rows. The Section 6 rows marked "supported" for the placebo, the random common
cause, the subset, `truncation_curve` and the `validate()` fold items would run and return numbers,
so their must-run sweep rows pass for the wrong reason.

The adapters that Section 6 assumes do not exist either:

- `_permuted_treatment` permutes the whole column unless the treatment is missing
  (`refute.py:888-905`). On cohort data that moves fill values onto phase-2 rows, where Section 6
  says "among phase-2 rows".
- `_subset_draw` draws rows or whole clusters at random (`refute.py:5322-5340`). Case-control's
  "cases and controls at the same rate" has no code path.
- No stratum-wise placebo exists for case-control.
- The random-common-cause column must also enter the `TwoPhaseRecord`'s V.
- The record (§3) holds C, V, π, the certainty column and the fill mask, but not the user
  `weights=`. A refit from `result.data`, whose weights are the final ones, cannot rebuild $w/\pi$.

**Remediation.**

- Put the two-phase dispatch where every path meets it: in `_fit_single` and
  `_planned_fit_single` (with an internal flag so the passes do not recurse), or in overrides of
  `refit`, `_planned_refit` and `retarget`.
- For `truncation_curve`, state the route. Either retarget pass 2 at each bound and re-augment with
  the held $G_n$ and $\pi^*$ (and say so), or refuse with X7.
- Name each adapter in §3: the phase-2 placebo permutation, the case-control stratum and set
  permutation, the stratified subset, and the noise column added to the record's V.
- Store the user weights in the record.
- Add a test that `result.estimator.refit(result.data, frozen_folds=<the fit's folds>)` reproduces
  the reported estimates and curves. Add a check to each supported refute row that the refit's
  curve is nonzero on C = 0 rows. A fixed-weight refit fails both.

### N3 (major). T-A7 cannot catch a reader that counts zero-weight rows without reading their values

**Evidence.** T-A7 compares two fills. A reader that counts C = 0 rows as data without reading
their values is invariant to the fill and still wrong. Two examples:

- `_check_training_support` counts units per arm and per outcome class with no weights
  (`tmle.py:5345-5380`). A filled C = 0 row can therefore meet the "two units per arm" rule when
  phase 2 has fewer.
- The positivity report takes unweighted quantiles and tail masses over all n rows, and splits arms
  by `data.treatment` (`positivity.py:683-700`). When only A is phase-2 (S1 shift family), the
  propensity on C = 0 rows is evaluated at real W, so the quantiles do not depend on the fill, but
  they still count rows the fit gave weight zero.

T-A7 also says "diagnostics" without listing them.

**Remediation.**

- Add T-A7b, a deletion equivalence test. For each pass, run the nuisance fits, fluctuation,
  plug-in, support checks and diagnostics on the cohort data. Then run them on the phase-2 rows
  alone, with the same weights and folds restricted. They must agree, except for the documented
  cohort-n items (the curve length, `sampling_bounds` and the G term).
- List the diagnostics T-A7 covers: `positivity_report`, `nuisance_models`, `score_equations`, the
  influence outliers, balance, calibration, the learner risks and the fit warnings.

### N4 (major). The tilt matrix can be rank-deficient after the curve basis, and the plan does not say what the rank check does

**Evidence.** Step 2 makes the basis curves linearly independent on phase 2 (rank 4 on the binary
report, `basis.py`). The tilt (step 3) regresses $C$ on $(1, G_{n,1..J})/\pi_n$. Independence of
the curves does not make the $G_{n,j}$ independent as functions of V:

- A main-terms linear `phase_one_learner` on $V = (W_1, Y)$, the S1 case-cohort family, puts every
  $G_{n,j}$ in span{1, W1, Y}. That is at most 3 directions for 5 columns.
- The discrete V of T-A1 and T-A8 has as many distinct G values as V cells.

§3 says only "with a rank check on its covariate matrix". If the check refuses, these fits refuse.
If it does nothing, the logistic Newton Hessian is singular, which is the M3 failure again.

**Remediation.** Evaluate $(1, G_{n,basis})/\pi$ on the rows that are not certain. Select its
columns by pivoted QR (the same relative tolerance). Tilt on those columns only. Every dropped
equation then holds by linearity, as step 3 already argues. Record the tilt rank in
`extra["two_phase"]`. Extend T-A2 with a law whose G has a lower rank than the basis.

### Minor

1. **Ratio G coefficients come from pass 1.** The map $c_{kj}$ is computed on pass-1 curves, and
   for ratios it holds $1/\psi^{(1)}$ (the rr curve is `IC_ey1/ey1 - IC_ey0/ey0`, `basis.py`). The
   reported rr augmentation therefore differs from the one that `ratio("ey1", "ey0")` builds from
   the reported arm curves at $\psi^*$, by $O_P(n^{-1/2})$ relative. So the reported rr and the
   ratio method disagree in SE. Recompute $c_{kj}$ on pass-2 curves and apply it to the same
   fitted $G_{n,j}$. The span, and so the solved equations, do not change. Test that reported
   `rr` equals `ratio("ey1","ey0")`.
2. **The fold strata read fill values.** §2.1 and §3 stratify the cohort partition "by C and the
   treatment", and the treatment on C = 0 rows is the fill. The shipped fits do not stratify
   (`tmle.py:7075`, `stratify_folds="none"`). Stratify by C, and by A only among C = 1 (codes
   $C(1+A)$), or by C alone.
3. **Certainty-stratum gaps.**
   - `certain=` must be a function of V. Otherwise $\pi$ is not $\pi(V)$. Require it to be in V,
     or add it there.
   - The refusal "fitted probability at its upper bound" names no threshold, and §2.1 states only a
     lower bound.
   - The plan does not say whether $\pi^*$ is re-bounded inside the tilt iterations.
   - State all three.
4. **S1 shift-law sampling form.** Two constraints (a 0.30 share and min π ≥ 0.04) leave β free.
   Over β ∈ [−1, 1] the cases' sampling rate runs from 0.41 to 0.18 (`shift.py`), and with it the
   size of every control's effect. Declare β (β = −1 oversamples cases: α = −2.63, minimum 0.041).
   Also state "min π ≥ 0.04" as a Monte Carlo minimum or truncate $W_1$. With $W_1$ Gaussian,
   $\inf \pi = 0$, so the §2.1 assumption $\pi_0 \ge \pi_{\min} > 0$ is not literally met. All
   moments of $1/\pi$ are finite.
5. **S1 control decision rules.**
   - The logistic-π reweighted control gets a predicted SE excess but no rule for when that excess
     is inside the band. Make it reporting-only in that case.
   - The booster's |bias|/SE cannot be computed from the exact law. It is a pilot measurement, so
     say so, and keep the pilot's seeds out of the gated record.
6. **S2 design II i.i.d.-row control.** The predicted excess
   $q_0^2 m_1^2/n_1 + (1-q_0)^2 m_0^2/n_0$ is the design I formula. Design II's i.i.d.-row
   variance against the set variance also differs by the within-set covariances. Give that term,
   or restrict the control to design I.
7. **`outcome_stratified` needs stratum codes.** `influence_variance(curve, cluster)`
   (`cluster.py:135-165`) and `covariance()` (`base.py:910`, `cluster=self.data.cluster`) carry no
   outcome stratum. Say where the codes live (an `extra["case_control"]` field or a
   `ParameterEstimate` field) and how `estimate_covariance`, `contrast()`, `ratio()` and the bands
   read them.

### Nits

1. §6 omits the `future_treatment` refuter (`refute.py:861`). It is already refused for point fits
   (`refute.py:1375-1379`). List it as "unchanged".
2. In the case-cohort mixture model, Y is constant among the rows that are not certain, so
   $\beta^\top V$ includes a column collinear with the intercept. Drop constant columns before the
   logistic fit.

## Remediation (plan rev 4)

| finding | adopted or rejected | section changed | note |
| --- | --- | --- | --- |
| N1 | adopted | 2.1 ("Learners see phase-2 rows only"), 4 (T-A7 on the default library, the booster and GLM) | a two-phase path in `fit_on_rows`; ordinary weighted fits unchanged |
| N2 | adopted | 3 ("Engine": dispatch in `_fit_single` / `_planned_fit_single`, `retarget` override; "Refute adapters"; record stores user weights), 4 (T-A11), 6 | truncation by retargeting pass 2 with held G and pi* |
| N3 | adopted | 2.1, 3, 4 (T-A7b; T-A7's diagnostics listed) | |
| N4 | adopted | 2.1 step 3, 4 (T-A2) | pivoted QR on the evaluated tilt columns |
| minor 1 | adopted | 2.1 step 2, 4 (T-A2) | map recomputed on pass-2 curves |
| minor 2 | adopted | 2.1 | folds stratified by C alone |
| minor 3 | adopted | 2.1 (certainty stratum) | `certain` must be in V; upper bound 1 - 1e-6; iterates re-bounded |
| minor 4 | adopted | 5 (S1 shift law) | beta = -1, alpha = -2.63 |
| minor 5 | adopted | 5 (S1 control rules) | |
| minor 6 | adopted | 5 (S2) | i.i.d.-row control restricted to design I |
| minor 7 | adopted | 3 (case-control) | stratum codes on `CausalData.case_control`; `strata=` argument |
| nit 1 | adopted | 6 | |
| nit 2 | adopted | 2.1 | |
