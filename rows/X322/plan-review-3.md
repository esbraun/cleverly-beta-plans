**Verdict: amend then implement.** Implementation cannot start until findings 1 and 2 are in the plan. Both are short text changes, and neither
moves the design of rev 3. Finding 1 is a false claim that would leave wrong verdicts behind a green T11.

- Plan read: rev 3 at plans `339199d8`. Code: cleverly-tmle `ceddc6a3`.
- Counts: 1 blocker, 1 major, 5 minor, 0 nit.
- The draft of T11's table is [settings.md](settings.md). It holds 12 gap entries, G1 to G12, and a fix for each.
- All numbers come from scratch scripts run with `.venv/bin/python` from the cleverly-tmle root, deleted afterwards. The fits are the studies'
  own, with one constructor or `fit` argument changed: draws `draw_law(family, 2000, 5)` or `draw_from_seed(cell, 2000, 5)`, fit seed 3.
  "L2" is `resolve(...)` on main for the fit's configuration. No test suite was run.

## The findings of review 2

| finding | status | note |
| --- | --- | --- |
| 1 major, `procedures` unset on 11 rows | resolved | the two refuter rows record solver settings, and the exemption of the nine others is true (check 4). T4 and T5 do not repeat the exemption: finding 7 |
| 2 major, other settings of a point fit | partly | every setting that review 2 named has an axis. The class of defect is still open: findings 1, 2 and 3 |
| 3 convergence of a point fit | resolved, two readers wrong | finding 4 |
| 4 labels of a two-level node | resolved | holds on six methods (check 2) |
| 5 mutation of the record; E4 | resolved | |
| 6 T2's list | resolved | |
| 7 O5's route | resolved | item 10 and T4 |
| 8 structural reader | resolved | item 6 names the call site and `static_regimens` |
| 9 docs | resolved | |

## Findings

**1. Blocker. Section 1 keeps propensity bounds off the axes because "a bound that binds changes the inference status". That is false.**
The status of a point fit and of a continuous-time fit does not react to the bound. `LTMLE` and `SDR` change it only when more than 5% of a scored node's
rows are clipped (`_cumulative_truncation`). Output, change in units of the measured SE:

    T2    g_bounds=(.3,.7)   dpsi -0.104  SE x0.971   influence_curve   L2    13.5% of the propensities clipped
    T1    g_bounds=(.3,.7)   dpsi +0.021  SE x0.988   influence_curve   L2
    D2    g_bounds=(.3,.7)   dpsi -0.039  SE x0.993   influence_curve   L2
    C1    g_bounds=(.3,.7)   dpsi -0.023  SE x0.998   working_mechanism_plugin   L2
    O1    g_bounds=(.3,.7)   ey1 SE 0.01919 -> 0.018613   influence_curve   L2
    S1    g_bounds=(.1,1)    dpsi -0.050  SE x0.995   influence_curve   L2      (.15,1): truncated_cumulative_plugin
    L1    g_bounds=(.05,1)   dpsi -0.016  SE x0.996   influence_curve   L2      (.1,1): truncated_cumulative_plugin
    ContinuousSurvivalTMLE   g_bounds=.2   dpsi +0.009  SE x0.783   influence_curve   L2    (n = 1,000, cause1 @ t=1.12)

`refute(..., tests=("placebo",), n_replicates=20)` returns `L2`, `passed=True` on the T2 fit and on the continuous-time fit.
`nuisance_bound` has the same defect. On O2, `nuisance_bound=.45` moves the SE at `Z=0` from 0.032234 to 0.029336 and keeps `L2`. At `Z=1` it turns
the status from `sparse_arm_plugin` to `influence_curve`, so a limit that main withholds reads `L2`.

T11 would not catch this. It accepts "read through the inference status" with any reason, and its two mutation controls only add or delete an entry. An
implementer who copies the plan's sentence gets a green test.
Fix:
- Delete the sentence. Put the bounds on `procedures` by the rule of G1 and G2: a declared bound is recorded when it clips a fitted probability to
  another value than the default does. A rule on "numeric" alone would be wrong: O1 to O5 and E3 ran `(0.01, 0.99)`. They give
  the same estimates and SEs under `"auto"`, so they record `None`, and a default fit keeps those rows.
- T11: every entry that claims "inference status" or "no effect" names a fit that changes the parameter to a value that binds. The test asserts that the status
  changes, that the constructor or fit refuses it, or that the estimate and SE are equal. The control replaces G1's axis by "inference status" and must fail.
- Add T1 cases: T2 and the continuous-time refuter with a binding `g_bounds`, and O2 with a binding `nuisance_bound`.

**2. Major. T11 lists constructor parameters only, and three arguments of `fit` borrow a verdict.**

    T2 with intermediate="Z"     psi 0.046057  se 0.019731 (measured 0.048859, 0.013583)   kind 'ate'   L2
    T2 with strata="S"           psi 0.055729  se 0.013402 (same covariates, no strata: 0.055696, 0.013375)   L2, no field differs
    tilt weighted, n = 4,000, weights_estimated=True   se 0.018414611929481503, equal to the fixed-weight SE   influence_curve   L2

The first is a controlled direct effect: another estimand with the kind `ate`. `refute` returns `L2`, `passed=True` for the first two. `FitConfiguration` records
`intermediate_learner`, and no scope axis reads it. The third ignores that the weights are estimated, and the tilt cells ran known weights.
Nothing in rev 3 records any of them, and T11 as written cannot fail for them. Its claim, "every setting has a home", would be false.
Fix: T11 also lists every argument of `fit`. Add `intermediate held`, `baseline strata` and `estimated weights` to item 8 (G3, G4, G5). O2 and S5 hold the
first, E3 and S4 the second. Add the first two to T1.

**3. Minor. Other constructor parameters have no axis. T11 forces each, and settings.md gives the text.**

    T2  calibrate_propensity=False                 dpsi 0       SE x1.014    L2
    T2  screen_treatment=True, min_retain=1        dpsi +0.171  SE x0.992    L2
    C1  selection_folds=3 / selection_inner_folds=4 / penalty=False   dpsi +0.020 / +0.017 / -0.006    L2
    D2  update_order="benkeser" / max_outer=1      dpsi +0.028 / +0.011      L2
    continuous-time  norm="euclidean" / step_size=1 / tilt="factual"   dpsi +0.037 / +0.035 / +0.038    L2
    continuous-time  horizons=(1.12,) / (1.12, 2.32) / restricted_horizons=(2.32,)   dpsi +0.040 / +0.075 / +0.038    L2

`calibrate_propensity` needs care. The point, E-value, omitted-variable, marginal and tilt cells ran before X151-F18, so they ran the raw curve, and
`recorded-before.md` carries their result to today's default. Their rows cover both values. The reassignment study ran at `4940e26b`, whose
estimator has the setting, so its rows cover the default only. A fresh fit cannot show this, and T4 fills the axis from fresh fits. Say so in item 9.
No default fit loses a row through G1 to G12.

**4. Minor. Convergence is read from the wrong place in two cases.**
- `result.fluctuations` holds one split. On S3 it has one entry, and `result.repeats` has five draws with one each. A walk that fails in another split is
  not seen. Fix: read `result.repeats[*].fluctuations`.
- On D2 with `max_outer=1`, `fluctuation.converged` and `fluctuation.reduction.converged` are both `True`, while `fluctuation.reduction.exit_reason` is
  `"cap"`. Fix: G10. Compare `max_outer` with its default, because a measured cell can also leave at the cap of 50.

**5. Minor. The measured solver of `ContinuousSurvivalTMLE` stops at a loose cutoff, and item 8 does not record a failed walk there.**
`tol=None` stops at `1 / (sqrt(n) log n)`, so two converged walks can differ by about `1 / log n` SE each (0.14 at n = 1,000). A `max_iter` at the default can still
end without convergence on another fit, and then nothing is recorded. `result.record.converged` holds the flag: `False` at `max_iter=1`, `True` on every other
fit above. Fix: record `looser targeting` when it is `False`, and give the reason of G12 for the set of horizons.

**6. Minor. "A converged walk reaches the same solution" should name its estimators.** It holds for the point and longitudinal walks (check 3).
It does not hold for `ContinuousSurvivalTMLE` (`step_size`, finding 3). Say in item 8 that the sentence is about `TargetingSpec` and the longitudinal fluctuation.

**7. Minor. T4 and T5 contradict the exemption of items 8 and 10.** T4 requires `procedures` on "every row that is not exact", and `targeting_schemes` too, which item 10 asks only
of point-treatment rows. T5 requires that a changed `procedure` alone loses the license "from each measured configuration". Both fail on the four PIT and five continuous-time
path rows. Fix: repeat the exemption in both, and assert it from the other side: one PIT and one path fit with changed targeting settings give the same p-values as the default fit.

## Checks

| check | answer |
| --- | --- |
| 1 review 2 | table above |
| 2 recoding | true on all six methods, see below |
| 3 item 8 | True for `TMLE`, `CTMLE` and `LTMLE`. T1 and T2 with `step_bound` 1, 0.05 and 0.001, `iterate="best"`, and both together: at most 3.3e-9 SE from the measured fit, `converged` true. `step_bound=.05, step_search=False`: `converged` false, 0.149 and 0.248 SE. C1 and L1: 0.0000 SE. On D2 a step bound leaves `converged` false and moves the estimate by under 1e-4 SE at bounds of 0.2 to 1, so the fit loses its verdict, which is the safe side. Measured cells: findings 4 and 5, and the line below |
| 4 exemption | true, see below |
| 5 tests | T1 to T10 can fail for the reason given, except T4 and T5 (finding 7). T11 cannot (findings 1 and 2) |

**Measured cells and item 9.** On draws 5, 6 and 7 every fluctuation of every split converged on T1, T2, D1, D2, PJ1, O1 to O5, SH1, SH2, E3, the six tilt scenarios and
S1 to S7. The settings are `targeting_scheme="pooled"` and `outcome_by_arm=False` everywhere, `repeats=5` on S3 alone, and `cv_evaluation=True` on the tilt scenario `cv_evaluation` and on S1, S3,
S4, S5, S6 and S7. S2 runs `False`. This agrees with item 9. The alternation of D1 and D2 took 5 to 33 of its 50 rounds. T3 and the reassignment fits were not refitted here.

**Check 2 in detail.** The study's frame with node 1, node 2 or both recoded as `1 - A`, and the plans recoded with it. Largest difference of the contrast from the
measured fit, in SE, and of the SE ratio from 1:

    L1 (LTMLE, iterated mean, t = 1)           1.4e-15   0
    S1 (SDR)                                   0         2.2e-16
    B1 (SequentialGComputation)                0         0
    B2 (SequentialIPW, hajek)                  1.7e-14   2.2e-16
    B3 (ParametricGFormula, 10 draws)          2.9e-14   2.2e-16
    SN1 (StructuralNestedMean)                 3.6e-15   2.2e-16

On SN1 the blips change sign and `ey_reference` changes, because the reference level changes. The regimen means and the contrast do not. Those other estimates read target `None`
and no row covers their kinds. No row text has to change. An odds tilt is not invariant: x2 on a node is x0.5 on the recoded node. Its text keeps the size,
so a recoded I1 loses its verdict, which is the safe side.

**Check 4 in detail.** `censored_pit` on the survival study's fit (law C, n = 500), p-values of the survival and censoring runs: 0.9628672220140791 and 0.8986604393572359. They
are equal to the last digit under `max_iter=1`, `tol=.3`, `g_bounds=.4`, `step_size=1`, `norm="euclidean"`, `tilt="factual"` and `variance="influence_curve"`, while the
risks move. On a full `ContinuousLongitudinalTMLE` fit (CF1's law, n = 300) the three p-values are equal with five of these changed at once.
`local_calibration` was not compared: it reads the same arrays (`_curve_arrays`, `record.clocks`).
The other setting that these readings use is the fitted window. A smaller last horizon gives 0.9565 and 0.6973, and a later restricted horizon gives 0.9219 and 0.9845. The observed-share axis
holds it. The continuous-time path rows also read the visit cap, which the regimens set; settings.md states it. `bins=` away from its default already prints no verdict.

## Remediation (rev 4)

| finding | what changed |
| --- | --- |
| 1 | adopted. The false sentence is gone, bounds are on `procedures` with their value (item 8), T1 has the bound cases, T11 needs a witness fit for each such claim |
| 2 | adopted. Item 8 records the three arguments, T11 lists `fit` arguments, T1 has the cases |
| 3 | adopted. G6 to G11 are in item 8. Item 9 gives the rows that hold the raw curve, and T4 reads that from the ledger |
| 4 | adopted. `result.repeats[*].fluctuations`, and `max_outer` |
| 5 | adopted. `record.converged`, and the reason for horizons |
| 6 | adopted. The sentence names its estimators |
| 7 | adopted. T4 and T5 carry the exemption, with the p-value check from the other side |
