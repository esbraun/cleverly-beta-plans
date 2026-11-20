# P1 PR 2 implementation review

Verdict: **FIX THEN RE-REVIEW.** No blocker. The CDE projection estimator, its influence curve,
the log-ratio learner seam and the refusals match plan rev 3. Each witness and mutation control I
probed fails when its component is wrong. Six should-fix items remain. Two are in the code paths:
compositions the deletion of R7-int opens that 1.6 does not list, and a silent-approximation path
in the seam's refusal. One is a false sentence in the fit summary. Three are test gaps on what the
study declarations rely on. None needs a redesign, and all of them should land before the pilot.

Counts: blocking 0, should-fix 6, nit 12.

Reviewed: `git diff origin/main...HEAD` on `p1-pr2` (8 commits, `0959389c..e871a3d4`), against
`rows/P1/plan-pr2.md` rev 3, `plan-pr2-review.md` (reviews 1 and 2), `CLAUDE.md` and the docs it
routes to. Scratch scripts are in
`/tmp/claude-0/-home-user/f9635f3d-2d15-5643-88e8-7d8ff09fe129/scratchpad/ir2/`.

## Runs

- `test_cde_projection.py`, `test_ep_ratio_learner.py`, `test_projection_band_support.py`, both
  design tests, `test_score_assessment_tmle.py`, `test_projection_composition_operations.py`,
  `test_conditional_contrast.py`, `test_ep_contract.py`, `test_projection_compositions.py`:
  537 passed, 2 skipped (the pilot-CSV checks, which skip until the pilot runs).
- `test_documentation_prose.py`, `test_plotting_result_matrix.py`, `test_study_provenance.py`:
  864 passed. `test_documentation_runtime.py -k conditional`: 7 passed, which includes the new
  user-guide CDE example.
- Probes (scratch scripts, no code edited):
  - `comp.py`, `comp2.py`: the cross-fitted oracle fit, complete outcomes, gives the exact
    `beta_z` on both scales (`[0.05647, -0.23717]`; log ratio `[0.10800, -0.45675]`). A declared
    treatment probability and `randomized=True` are also exact. Fold-wise targeting
    (`targeting_scheme="fold"`) runs but is not exact at the oracle: it is off by 0.008 to 0.09,
    within about 1 SE and growing with the fold count (`fold.py`). `cv_evaluation=True` refuses
    with X61. Every one of these reads `experimental`.
  - `eq.py`: the engine fit `fit_cde` and the study route
    `identify(ControlledDirectEffect(z, ConditionalContrast(...))).estimate(**learners)` agree to
    0.0 on point and SE, at both levels and on both scales, with the `cde_4k` learners.
  - `rows.py`: each band group's coefficients read the intended row: `band_obs_4k` T49,
    `band_crr_4k` T50, `band_clustered_4k` T49.clustered, `band_rep3_4k` T49.repeats.
    `pooled_*` read experimental (row `None`), and `cde_total_4k` reads T49.
  - `ps.py`: the `plugin_stratum` control applied to the exact discrete fit equals
    `law.plugin_stratum(z)` at both levels.
  - `dr.py`: `DeclaredDirectOutcome` returns `expit(logit Qbar + declared_error)` exactly, at both
    arms and levels.
  - `comp3.py`: `model=None` inside a CDE refuses before any learner (`tmle` unavailable). A CDE on
    a design without an intermediate refuses. `heterogeneity_test`, `covariance` and the
    curve band run.
  - `summ.py`: the summary of a CDE projection, used for S3.

## Verified, no finding

- **Estimand and IC (plan 2.1).** `closed_form_curve` in `test_cde_projection.py` writes the plan's
  formula independently, with `H_a = 1{A=a}1{Z=z}Delta/(g q_z pi)`, `c_t = phi(expit - 1)` and
  `c_r = phi expit`, and the Jacobian `J_z`. The fit matches it row by row to 1e-9 on both scales
  at both levels. The comparison is row-wise, so a curve without the selection or `q_z` would fail
  it even at the oracle, where the mean residual vanishes. `effect_modification_coefficients`
  needed no change, as plan 3.1 step 7 said.
- **Threading.** `solve_with_projection` and `_projection_submodel` (`targeting.py:812-960`) and
  `tmle.py:6116-6126` / `:6855-6883` pass `intermediate_value`. The fold-wise branch threads it
  through `alternate(rows=test)`. The log-ratio exact test is the "raised `DataError`" witness.
  `_stratified_ratio_submodel` is not threaded, and strata with an intermediate refuse on both
  routes (`study.py:4528`, `tmle.py:3714`).
- **Vanishing components.** The plug-in stratum and observed-`Z` witnesses assert the plan's
  vectors. The selection, `q_z` and `1/pi` mutants run through production code
  (`targeting.clever_covariate_inputs`, `NuisanceEstimates.bounded_missingness`) and reproduce
  the independently computed `disc_mut.py` displacements to 5e-5. The full covariate is exact at
  the same wrong `Qbar`.
- **`isinstance` sites and pseudo-outcome callers (3.1 steps 4, 5).** `_unwrapped_contrast` is
  used at `:6213` and `:6727`, and `assess_score` / `targeting_curve` refuse a CDE first
  (`study.py:5710`, `:5885`). `curve.diagnostics`, `score_assessment` and `solve_pooled` refuse
  through `refuse_cde_curve_tools`. t19 covers the direct `score_assessment` call (with a
  switched-off-guard witness), the direct `solve_pooled` call and `python -O`. Removing either
  engine guard fails a test.
- **Seam (3.2).** The weights `w Q*_t` and `w Q*_r`, labels `1...1, 0...0`, and groups
  `arange(n)` twice (`ep.py:503-520`). The bridge is a tight `LogisticRegression` on `Linear(W)`
  at unequal weights to 1e-8. Both mutations run through the production `fit_learner` seam. The
  witnesses check that `T` varies by a factor of at least 2 and that `p` is fractional. The tests
  also cover the reversed `classes_`, `GroupSpy`, Super Learner inner folds holding each pair, the
  refusal before any learner with a sentinel `fit`, and a clip with its recorded share. The
  refusal sits at `study.py:6735-6738`, where the ratio branch was. `_planned_fits` counts the
  doubled fit.
- **Score labels (3.4).** `few_clusters` reuses `FEW_CLUSTER_THRESHOLD`, and the 39/40 boundary
  is tested both on flags and on fitted clustered data. The table is keyed
  `((scale, outcome, mechanism), code)`. The design test checks that each group lifts only its
  own code.
- **Study numbers.** Every plan 5.1 number is recomputed by quadrature. `mutant_tmle("full")`
  equals the production pooled TMLE to 1e-8, which makes the mutant controls credible. Seeds are
  unique against the registry. `repeated_sizing.py` is unchanged. The cost figures come from a
  committed smoke. `cde_4k,19` in the smoke CSV is the harness's deliberate first-replicate
  failure (`regenerate.py:90`), not a defect.
- **Compatibility.** No migration code, no aliases. `EP_FINAL_LEARNER_RATIO_REFUSAL`, the R7-int
  key, branch and alternative, and `clustered=` on the score support API are removed with their
  callers, tests and docs (grep finds no leftovers).
- **Numpydoc.** `RatioLearner` fields sit under Parameters. `CurveBand.support` and
  `EffectCurveResult.ep_clipped_share` sit under Parameters. New public functions have
  Parameters/Returns/Raises, and `score_assessment_support`'s example is updated.

## Deviations reported by the implementer

| # | deviation | judgment |
| --- | --- | --- |
| 1 | seeds 20261511/12, 20261521/22 | accept. `calibration_slope_warning.py:51-52` holds 20261501/02, and the design tests assert uniqueness |
| 2 | X28 unreachable because R-int-strata refuses first | accept. `test_fold_evaluated_strata_meet_the_same_refusal_first` pins the order on the engine route |
| 3 | stratified threading dropped | accept. Plan rev 3 R1 dropped it, and both routes refuse first |
| 4 | clip-and-bridge with `ep_clipped_share` | accept. This is plan 3.2 step 2 (answer 11.4), tested both inside and outside the hull |
| 5 | positivity statements added | accept. The intermediate positivity at `z` and the response positivity "for both compared arms" are correct for a projection. The response line (`study.py:4034`) also changes the total-effect projection's text, which is a true refinement |
| 6 | CDE sweep refusals in `test_projection_composition_operations.py` | accept. That file asserts refusal identity. The sweep kinds exist |
| 7 | no new support rows; the CDE projection reads experimental by key mismatch | accept. Rows come at registration (plan 10 step 8). The probes confirm `experimental` in every composition. See S1 for the compositions that need listing |
| 8 | `clusters: int \| None` replaces `clustered: bool` | accept. No compatibility shim is allowed, and callers, doctest and tests are updated |
| 9 | `SCORE_COMPOSITIONS_MEASURED` ships empty | accept. t14 requires every named group in a committed `properties.csv` |
| 10 | `CurveBand.support` reclassifies the fit | accept. The classifier reads no learner, so it is cheap and keyed like the coefficients. `None` after load reads "unmeasured", which is conservative and documented |
| 11 | one engine fit returns both levels | accept on substance (`eq.py`: identical to the study route). No test pins it (S5) |
| 12 | plug-in-wrong witness as a gated bias control on the slopes | accept. It is stronger than the plan's published reading, and its power is about 1 at -1.06 SD |
| 13 | `point_reading.py`, absorb band [0.97, 1.03] | accept. It implements R5 symmetrically. See S6 for the entry condition |
| 14 | R floors 12,000 and 4,800 | accept. 12,000 is Eric's budget, never lowered. 4,800 is X32a at ratio 1. The pilot replaces both |
| 15 | `row_variance_control`, no score law module | accept. The name does not matter, and the laws are `conditional_projection`'s |
| 16 | evidence pages deferred to registration | accept (plan 10 step 8, PR 1 precedent) |
| 17 | user-guide line fixed | accept. See nit N9 on its wording |
| 18 | sphinx-build instead of nox | accept only if the flags matched `nox -s docs` (`-W`). `CLAUDE.md` asks for `nox -s docs` before handoff, so run it once (N12) |

## Blocking

None.

## Should-fix

### S1. Three compositions R7-int's deletion opens are neither listed nor tested

`targeting_scheme="fold"` (with cross-fitting), a declared treatment law
(`treatment_probabilities=`), and `randomized=True` all reach the CDE projection now. They fit and
read `experimental` (`comp.py`, `comp2.py`), but plan 1.6, the `_support_rows.py:3446-3451`
limit text and `conditional-effects.md` "Controlled direct effects" do not name them. Review 1's S7
asked for every such composition to get a test and a label or a refusal. The declared-law and
randomized fits are exact on the discrete law. The fold-wise fit is not exact at the oracle
(0.008 to 0.09, within noise and growing with the fold count) because each fold's epsilon reads its
own cell imbalance. So a test can assert only that it fits and reads experimental, unless it uses
an in-sample oracle where the folds are exact.

Fix: add three tests to `TestTheCompositions` (`tests/unit/test_cde_projection.py`). Assert exact
`beta_z` for the declared law and `randomized=True` on the complete-outcome variant. For fold-wise
targeting, assert a finite fit labelled `experimental`, or refuse it with a P1
`IMPLEMENTATION_GAP` if the owner prefers. Add them to the limit text, the docs paragraph, and plan
1.6 as experimental with owner P1.

### S2. The measured composition has no exact-law test

Plan 1.6 row 1 says the cross-fitted, stacked, per-arm, complete-outcome fit (the composition
`projection-evidence` registers) has an "exact law, both scales" test. The test at
`tests/unit/test_cde_projection.py:537` checks only that a `LogisticRegression` fit is finite and
experimental, on the log ratio alone. Oracle learners ignore their training rows, so the stacked
CV-TMLE is exact here: `comp.py` reproduces `law.truth(z, scale, law.complete_probs())` exactly on
both scales.

Fix: parametrize a test over both scales and both levels with
`oracle(law.law(complete=True))`, `cross_fit=True`, `n_folds=4` and `outcome_by_arm=True`. Assert
`beta == truth` to 1e-10, and assert the IC against `closed_form_curve` built on the complete
frame. Keep the finite `LogisticRegression` check for the label.

### S3. The summary says a CDE projection estimates the total conditional effect

On a CDE projection, `fit.summary()`'s "What each row estimates" table reads "coefficients of the
best linear projection of the conditional effect E[Y^t - Y^r | V] onto a declared basis phi(V)"
(`summ.py`). The question line says "with Z held at 0", so the two lines contradict each other.
The meaning comes from the target registry (`src/cleverly/targets/builtin.py:1290-1293`) and does
not know the level. This is a false statement in user-facing output. The scalar CDE prints no
meaning table, so it has no precedent to fall back on.

Fix: when the result carries an `intermediate_value`, render the meaning as "coefficients of the
best linear projection of the controlled direct effect E[Y(t, z) - Y(r, z) | V] with Z held at z
onto phi(V)", with the log-CRR analogue. Pin it in `test_cde_projection.py` beside the
target-sentence test.

### S4. R-ep-learner-api passes a `fit(**kwargs)` that drops the weights, and the curve then is silently wrong

`ratio_learner_refusal` (`src/cleverly/estimators/ep.py:524-542`) uses `supports_sample_weight`,
which accepts any `fit` with `**kwargs` (`learners/_fitting.py:192-196`). `fit_learner` then
passes `sample_weight` without warning. On the doubled data the weights carry the targets: an
unweighted fit sees labels 1 and 0 in equal numbers at every `v`. It returns probability 0.5, and
after the clip the curve is the hull's end point, a different estimand with no refusal and no
warning. On the difference scale an ignored weight only loses efficiency, which is why the shared
check is lenient. Here an ignored weight is a silent approximation, which `CLAUDE.md` forbids.

Fix: on the log ratio, require `sample_weight` named in the final estimator's `fit` signature (a
strict variant of the check), and refuse a `**kwargs`-only `fit` with the same refusal text plus
"name sample_weight in fit". Add a sentinel learner with `fit(self, X, y, **kwargs)` to
`test_a_learner_without_the_weighted_log_loss_refuses_before_any_learner`. Optionally, also check
after the fit that the weighted mean class-1 probability equals `sum w Q*_t / sum w T` within a
tolerance, which catches any dropped weight.

### S5. Three reading paths the study declarations rely on are unpinned

I checked each by probe, and each is right today, but no fast test fails if it drifts:

1. The `cde_4k` and `cde_crr_4k` groups measure the engine fit `fit_cde`
   (`tests/studies/projection_evidence.py:565`). The registered row lifts the study route. Today
   they agree to 0.0 (`eq.py`).
2. The band groups lift band rows only on T49, T50, T49.clustered and T49.repeats. Nothing checks
   that each band group's coefficients read that row (`rows.py`). A learner or setting change would
   make the band evidence describe a key that is not registered.
3. The `plugin_stratum` control (`projection_evidence.py:616`) and `DeclaredDirectOutcome`'s column
   order are untested. If `targeted.arms` held the observed-`Z` prediction, the control would
   still "fail" the bias rule, for the wrong reason (`ps.py`, `dr.py` show both are right today).

Fix: in `test_projection_evidence_design.py`, add (1) one small-`n` draw at a fixed seed comparing
`fit_cde` with the study route at both levels on both scales, (2) a check that each band group's
estimates carry `support.row` equal to the row the plan names, and (3) `plugin_stratum` on the exact
discrete fit equal to `law.plugin_stratum(z)`, with the `cde_dr_4k` initial `Qbar` equal to
`expit(outcome_logit + declared_error)`.

### S6. The fallback path catches every `ValueError` and does not check that `pilot_2` ran

`declared_replicates` (`tests/studies/projection_evidence_pilot.py:203-223`, and the same at
`score_assessment_compositions_pilot.py:197-218`) falls back to point reading on any `ValueError`
from `calibration_replicates`. `checked()` and `heterogeneity_bound` also raise `ValueError` for a
non-finite probability or noise entry (`repeated_sizing.py:160`, `:526`). A NaN pilot correlation
would therefore switch the declaration to the weaker rule instead of stopping. Plan 5.0 rule 4 also
allows the fallback only "after `pilot_2`", and nothing checks that every arm in `pilot_2_arms`
carries the extension's draws.

Fix: catch only the no-budget case, by matching the message or by computing `R` with a
`MAXIMUM_REPLICATES` sentinel. Before the fallback, assert that every arm in
`pilot_2_arms(summary)` has `replicates >= PILOT_DRAWS + PILOT_2_DRAWS`. Add a test for each.

## Nits

- **N1.** `EPEstimator` docstrings are stale: `final_learner : A declared final regressor`
  (`ep.py:1439`, also `:1260`), and `check`'s Raises omits R-ep-int (`ep.py:1540-1543`). Also
  call `ratio_learner_refusal` in `EPEstimator.check` so the engine route refuses as the study route
  does.
- **N2.** `hasattr(learner, "predict_proba")` passes a gaussian `GLM` and a regression
  `SuperLearner`, whose `predict_proba` raises. This is an error after the fit, not a silent
  result. Calling `getattr(..., "_estimator_type", None) == "classifier"` or checking the task
  would refuse them before any learner.
- **N3.** `score_assessment_support`'s `departures` (`effect_curves.py:1201-1207`) adds the
  clusters study to the evidence when there are fewer than 40 clusters, where the row is
  experimental for `few_clusters`. Use `clusters is not None and clusters >= FEW_CLUSTER_THRESHOLD`.
- **N4.** The `_support_rows.py:3446-3451` limit text omits the missing-treatment refusal (F33)
  beside an intermediate.
- **N5.** `test_projection_composition_operations.py:158` uses `pytest.raises(Exception, match=...)`.
  The text is specific, but asserting `CapabilityError` and `refusal == CDE_CURVE_TOOLS_REFUSAL`
  matches the file's other checks.
- **N6.** The hull `[min p, max p]` (`ep.py:520`) includes rows with weight 0, which do not enter
  the loss. Take it over `w > 0`.
- **N7.** `EPCurve.raw` says "unclipped" (`ep.py:330`). With a log-ratio learner the value is
  already clipped to the hull. Say so.
- **N8.** `projection_evidence_law.pointwise_joint_coverage` defaults to `seed=20261501`, which is
  another study's record seed. It is harmless (a Monte Carlo of a design number), but derive it
  from `SEED` or name it as a local constant.
- **N9.** User guide `conditional-effects.md:41`: "the same kind of random weights and number of
  draws". A data scientist reads "weights" as row weights. Say "the same kind of random
  multipliers and number of draws", or "the same band settings".
- **N10.** The study sizes on pilot error correlations, not the quadrature
  `influence_correlations` that plan 5.0 rule 2 names. This follows PR 1's
  `projection_compositions_pilot.py:137`, so record it as a plan deviation.
- **N11.** `SCORE_LIMITS` (plan 3.4 step 3: 800 clusters of 5, the weight and response laws, the
  pair (2, 0), in-sample n = 2,000) is unchanged. Do it at registration with the table entries.
- **N12.** Run `nox -s docs` once before handoff (deviation 18), as `CLAUDE.md` and
  `pull-requests.md` require.

## Verdict

**FIX THEN RE-REVIEW.** S1 to S4 change code or user-facing output, and S5 and S6 harden what the
declarations rest on. All of them should land before the pilot runs, because the pilot reads the
`fit_cde` route, the band keys and the fallback logic. None changes a declared number. Re-review
can be limited to the diff for S1 to S6. After that, MERGE-READY AFTER STUDIES.

## Re-review (commits `42da2572`, `9e26213f`, `cd874799`, `e5271f0d` on `e871a3d4`)

Verdict: **MERGE-READY AFTER STUDIES**, with one small should-fix (R1). It needs no re-review if it
lands as described.

Runs: `test_cde_projection.py`, `test_ep_ratio_learner.py`, both design tests,
`test_score_assessment_tmle.py`, `test_projection_composition_operations.py`,
`test_ep_contract.py` and `test_documentation_prose.py` give 445 passed and 2 skipped (the
pilot-CSV checks, as before). Probes `perarm.py` and `mc.py` are in the scratch directory.

| finding | verdict | evidence |
| --- | --- | --- |
| S1 | resolved | Each of the three compositions gets a test on both scales and both levels, exact to 1e-9 at the oracle and at the arm-specific wrong `Qbar`. Each test also asserts that the fit reads `experimental`. Six copies of the law grouped by cluster into three folds make every fold the law, which is a sound way to make fold-wise targeting exact. The wrong `Qbar` gives a nonzero epsilon in every fold, and a witness shows its plug-in is 0.05 off. The limit text and the docs name all three |
| S2 | partly resolved (R1) | The stacked cross-fit is exact on both scales, and its IC matches the closed form. It runs with the pooled outcome design, though, and the registered composition is per-arm |
| S3 | resolved | `CDE_PROJECTION_MEANINGS` is read in `_point_summary._meaning` when `intermediate_value` is set. The test checks every row on both scales and that the printed summary no longer contains `E[Y^t - Y^r \| V]` |
| S4 | resolved | `names_sample_weight` requires the name and refuses `fit(**kwargs)`. Both routes refuse before any learner: the study route and `EPEstimator.check` (N1). The `KwargsOnly` sentinel counts zero fits. The cleverly `SuperLearner.fit` names `sample_weight`, so it is not refused |
| S5 | resolved | Three new tests: engine route equals study route to 1e-12 at n = 1,000 on both scales; each band group's coefficients read T49, T50, T49.clustered and T49.repeats; `plugin_stratum` on the exact law equals `plugin_stratum(z)` with a 0.02 witness. A fourth checks the declared wrong `Qbar` on both arms and levels |
| S6 | resolved | Only the `NO_BUDGET` message reaches the fallback. A NaN correlation now raises past it (tested), and a `pilot_2` shortfall raises "only after pilot_2" (tested) in both pilot modules |
| N1, N4, N5, N6, N7, N9 | resolved | The docstrings and `check` refusal, the F33 limit text, the hull over `w > 0` with its test, the `raw` docstring and the user-guide wording |
| N3 | resolved; dropping the test is accepted | The guard is in place (`effect_curves.py:1204`). A row under 40 clusters is experimental, so whatever evidence it carries has no visible effect on the label, and I agree there is nothing to observe |
| N8 | resolved | `BAND_DESIGN_SEED = 20261513`. The readings move within Monte Carlo spread. Across five seeds the `proj_obs` grid reads 0.7761 to 0.7781 (critical 2.623 to 2.630), so the plan's 0.779 / 2.63 sat at the top of the spread. The design test's tolerance (0.005) still covers it, and the pointwise control's power is unchanged |
| N12 | accepted | `nox -s docs` passed, per the implementer |

### R1 (should-fix). Add the per-arm stacked cross-fit to S2's exact test

The pooled test does not cover the composition `projection-evidence` registers. With
`outcome_by_arm=True` the per-arm route fits one outcome regression per arm on that arm's rows,
and it assembles each arm's counterfactual prediction at `Z = z` from that arm's fold models. That
is a different nuisance assembly from the pooled design, so the pooled test cannot see an error in
it. The oracle fails here only because a per-arm design drops the `A` column that
`OracleDirectOutcome` reads. A saturated per-arm learner with the copies trick of S1 avoids that.

`perarm.py` checks it: `CellMeans` per arm (with `outcome_by_arm=True`), `SaturatedCategorical`
for `g` and `q`, `cross_fit=True`, `n_folds=3`, and six copies of `law.frame(complete=True)` with
`cluster="C"`. It reproduces `law.truth(z, scale, law.complete_probs())` to 2e-15 on both scales
and both levels, and reads `experimental`.

Fix: add this as a parametrized test beside
`test_the_cross_fitted_stacked_fit_is_exact_and_its_curve_the_closed_form`, asserting `beta` to
1e-10 and the IC against `closed_form_curve` on the copies frame with its oracle law. Then
`projection-evidence` can register on an exact-law check of its own composition.
