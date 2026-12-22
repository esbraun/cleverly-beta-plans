<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886)_

**The registered study behind this change has the verdict FAIL.** Eric chose to ship 0.2.12 with that
as a stated exception (2026-12-22). `X313` owns the exception. The verdict stays in the record and in
the docs.

- **Why it failed.** The study's safety check states one of the library's two label rules. It
  leaves out the count floor, which labels an estimate when one row or cluster holds more than half
  of an arm's variance share. The check read 488 of 710,000 labels as wrong, all on one law that
  assigns the treatment by cluster. Every other gate passed as declared.
- **The corrected reading is not a pass.** On both rules every label matches. But the study also asks
  that 99% of control fits carry no label. Read on the shipped label, that share is 98.3% for the ATE
  and 96.5% for the ATT.
- **What a user sees there.** On that law 3.0% of ATE, 1.4% of treated-mean, 1.8% of control-mean and
  6.2% of ATT estimates are labelled. Their intervals are 7 to 11 times the uncorrected width,
  because the degrees of freedom fall from about 38 to 1. The other fits there cover 0.952 to 0.955.
- **Next.** A softer rule for the degrees of freedom needs its own fresh draws (roadmap F45). The
  ATT floor was selected on a share that left this label out.

## What changes for a user

- **Intervals run less short when few treated rows sit in a large low-probability group.** At
  n = 8,000 on a law with 120 sparse strata, supported intervals of the shipped release covered
  0.913 to 0.919. `TMLE` and `DRTMLE` now read the standard error at a calibrated treatment
  probability. The estimate does not move. The setting is `calibrate_propensity`, on by default.
- **The widening for a sparse arm is smaller and exact.** It is now the factor derived from each
  arm's own weights, not a first-order upper bound. The extra clustered term is gone.
- **More estimands say when an arm is too thin.** Learned rules, policies, incremental effects,
  working models, effect modifiers and longitudinal histories take the `sparse_arm_plugin` label
  below the floor. A baseline stratum is read on its own rows. A deterministic regime's mean is
  corrected as an arm mean is.

Read first: `docs/technical-reference/inference.md` ("Arm leverage correction", "Calibrated
variance propensity"), then `src/cleverly/estimators/_propensity_calibration.py`.

## Evidence

The registered `sparse-arm-support` study, revision F18, ran at `0d99f070`: 51 cells, 194,000
replicates, no errors.

- **Verdict: FAIL**, as declared. Only the `implementation` gate fails, and only on its safety check.
  No gate, bar, cell or check was changed after the run.
- **Supported intervals.** The gated calibration cells cover 0.951 to 0.971, with an SE ratio of
  1.006 to 1.079. On the 120-stratum law that ran short they cover 0.953 to 0.971 (1.011 to 1.055).
- **Post hoc readings.** `summary["post_hoc"]` holds the readings on both label rules, outside the
  gates. The run's own summary and report stay beside it as `registered-summary.json` and
  `registered-report.txt`, and a test holds that only the post hoc block was added. The later study
  code read the saved units and fitted nothing.
- **Reproduced.** On this machine the run commit's study code and the present one give the same
  declared readings from the saved units, bit for bit. Another CPU moves 94 of them in the last bits
  (at most 2e-14 relative), so the committed declared part is the run's own file.

The constants are those of the run. `src/` changed after it, through five merges
of `main` and the fixes below, so the registered cells were fitted again at both commits: on
143 fits over the 51 cells, every estimate, standard error, interval and count is exactly equal.

The constants were chosen on development draws, under a rule that was corrected after the draws
were read. Six departures are disclosed in the plans repository
(`rows/X151/fixes/F5/v0212/diagnosis-5c.md`), and the inference page says so.

### Where intervals get narrower

The registered cells do not cover these. The probes behind the tutorial pages were run again:

- Two cross-fitted booster fits with 20 noise covariates hold the truth in 187 of 200 draws, from
  192 and 193. Their mean standard error is about 8% smaller, at 0.92 and 0.93 of the spread of the
  estimates. The same page's declared ensemble stays at 190.
- `DRTMLE` with a wrong propensity model and a right outcome model: on one exact law, the calibrated
  standard error of the control mean is 0.88 of the efficient one, and 0.96 for the ATE. The
  registered one-wrong study moves by factors of 0.989 to 1.031 and turns no verdict red.

### Fixes after the run

- The calibrated propensity reached the sampling weights of a cross-fitted two-phase fit, and so
  its estimate (by up to 0.04 standard errors on the test's draws). The first pass now reads the
  fitted propensity.
- The sparse-arm label of a stratum read the whole sample for every estimand but the arm means and
  their contrasts. It now reads the stratum's rows.
- The missingness tilt lines up its curve within strata, as the fit does. A stratum estimate and a
  repeated fit record their own calibration shift. `calibrate_propensity` refuses a value that is
  not a bool.
- `truncation_curve()` and the assessment refused every one-draw `LTMLE`, `SDR` and `IPSI` fit with
  a sparse history: the label was added after the recursion, so the replay at the fitted bound no
  longer equalled the fit. The replay now reads the label from the row counts at each bound, so a
  bound that moves a count across the floor adds or removes the label. The run commit `0d99f070` has
  this fault. The registered cells fit `TMLE` and `DRTMLE` only, so none reaches that code, and no
  estimate or standard error changes.
- Closes X228 (EFA-045): `median_bands` divided each draw's curve by a standard error that already
  held the leverage factor, so the simultaneous bands of a repeated fit came out too narrow. It now reads
  the curve's own standard error, as the bands of one draw do. Over two identical draws the two
  bands are equal, and a new test in `test_arm_leverage_derived` holds that.
- The note of a fit whose arm rests on one row or cluster printed a reciprocal that is not a count.
  It now prints the effective count by leverage of the most concentrated arm, and says that the row
  or cluster holds more than half the arm's variance share, which is true at any weights.

## Registered studies

The study above is the only one this change reruns now.

**Rerun, later.** The code merges first, as the owner decided, and `tests/canonical/reruns-pending.md`
lists each study. Fix 6 of the roadmap owns the runs. This change adds 15 rows. Thirteen are
published red, or carry a red-cell owner row, for the over-wide correction that this change
replaces. For the other two, a paired probe of the old and the new code projects a passing verdict
red:

- `few-cluster-point-estimands`, `few-cluster-arm-means`, `few-cluster-floor-tmle`,
  `few-cluster-floor-stacked`, `few-cluster-fold-variance`, `clustered-unequal-cvtmle`
- `canonical-stratified-drtmle`, `case-control-known-prevalence`,
  `case-control-known-prevalence-small`, `ctmle-oat-per-arm-parametric`,
  `stacked-mar-arm-indexed-cvtmle`
- `learner-assessment-point`, `learner-assessment-reassignment`
- by the probe: `canonical-multi-arm-tmle` (300 paired draws put one standard error comparison just
  over its bound) and `omitted-variable-bound-plugin-se` (399 paired draws put the calibration of the
  ATC upper bound in the unbalanced law just past its bound)

`two-phase-tmle`, `clustered-few-cluster-tmle` and `adaptive-iptw-pairing` were already pending and
stay so.

**Kept, with a note.** 56 more registered studies hold a row in `tests/canonical/recorded-before.md`:
the change moves their standard errors, and nothing says that a passing result is now false. For
55 of them a paired probe of the old and the new code, 1 to 25 draws a study, gives the factor per
cell, and no passing verdict turns red when the committed rows are rescaled by it. The last,
`few-cluster-adaptive-learners`, licenses no label. A one-draw probe is weak evidence for a verdict
near its bound, so each row states its draws.

Not probed to the end within the time limit: `adaptive-tmle-selective`, `ep-assessment`, `ep-cate`,
`riesz-direct`, `parametric-gformula` and the property cells of `small-sample-wald`. Nothing says
that they move a verdict.

## Shared tests edited

No coverage bar, tolerance or floor of an existing test is lowered, except in the row marked
**lower floor**. One release guard now states an accepted failure, marked **exception**. One check becomes a strict expected failure, marked **expected failure**.

| test | change | why |
| --- | --- | --- |
| `test_arm_indexed_stacked_mar`, `test_cluster_jackknife`, `test_cluster_ratio_variance`, `test_ctmle`, `test_ctmle_candidate_sequences`, `test_drtmle_missing_multi_arm`, `test_known_treatment_mechanism`, `test_marginal_reference_and_default`, `test_regimes`, `test_registry`, `test_replicate_weights`, `test_riesz_parity`, `test_stopping_rule_report`, `test_stratified_influence_exact`, `test_stratified_targets`, `_stratified_alternating_support` | the calibration is off in the named checks | each compares a curve with a hand rebuild, a recorded number or an engine that reads the fitted propensity; the reason stands beside each |
| `tests/conftest.py` | the fixture `without_propensity_calibration` | used by the checks above |
| `tests/studies/canonical_stratified_tmle.py` | a `calibrate_propensity` argument, default on | the exact stratum check needs the fitted curve |
| `test_support_rows` | the clustered class reads the fitted mechanism | its calibrated count falls under a floor that the class does not test |
| `test_composite_missing_data`, `test_support_label` | the old check runs with the floors lifted; a new test reads the shipped label | the new composition label hides the status under test |
| `test_longitudinal_msm` | the class fixture sets the floor to 0 | the 120-row panel's histories fall under it |
| `test_rule_and_intervention_declarations` | reads the plug-in standard error against its pins, and bounds the corrected one | a deterministic regime now takes the arm factor |
| `test_learned_rule_contrast`, `test_learned_rule_in_sample`, `test_learned_rule_arms`, `test_learned_rule_compositions` | variances compare with the regime's factor divided out | a regime is corrected, a learned rule only labelled |
| the label checks of `test_learned_rule_in_sample` and `test_learned_rule_arms` | 1,200 rows in sample, 480 with strata | the counts must clear the floors of 160 and 20 |
| `test_drtmle_fit` | reads the calibrated curve and its count | the shipped default |
| `test_drtmle_crossfit` **(lower floor)** | the witness that the ordinary and the fold-evaluated variances differ is read relative to the variance, above 1e-3; it was 1e-5 absolute | the calibration narrows the gap: measured 2.0e-2 relative (6.2e-5 absolute) on the treated mean and 1.4e-3 (9.3e-6 absolute, under the old floor) on the control mean |
| `test_few_cluster_arm_means_design`, `test_few_cluster_floor_stacked_design` **(expected failure)** | the declared-bounds half runs live (2.32 SD, under 3); the exact-bounds half is a strict expected failure owned by X151-F5 | with the calibration the draw no longer shows the exact bounds losing the interval (1.48 SD, not above 10); fix 6's rerun chooses a new draw |
| `test_arm_leverage` | the shipped constants and the derived factor; the test of the removed cluster label is gone | the constants changed |
| `test_sparse_arm_support`, `tests/studies/sparse_arm_support.py`, `_laws.py`, `_inputs.json` | revision F18 of the study: cells, sizes, controls and forecasts, fixed before the run. The per-reading sizing target is 0.95 (was 0.98, and 0.97 for four readings) | the registered declaration (`rows/X151/fixes/F18/step6/declaration.md`) |
| `test_sparse_arm_support`, the record test **(exception)** | `test_the_committed_record_passes_every_gate_at_the_library_pins` becomes `test_the_committed_record_fails_only_as_the_stated_exception` | Eric accepted the FAIL on 2026-12-22; `X313` owns it. The test pins that failure: only the safety check, exactly 488 fits, 0 on both rules, the label share missed by exactly the ATE and the ATT, the constants equal to the library's, all replicates present. It goes red if anything else fails or if the exception stops being needed |
| `tests/studies/sparse_arm_support.py`, after the run | a post hoc block outside the gates; later runs also save whether a fit is at the count floor | no declared gate, bar, cell or check changes. Two tests show that dropping the count-floor label fails the two-rule check |
| `test_influence_gateaux_drtmle` | the fits leave out the calibration | with a wrong propensity model the calibrated curve is not the derivative of the estimate, which is what the check compares |
| `test_drtmle_projection`, `test_learned_rule_strata` | one check in each runs with the floors lifted | the sparse-arm label hides the status, or the unlabelled average, under test |
| `test_option_support`, one check each in `test_adaptive_iptw_refute`, `test_adaptive_iptw_status` and `test_plotting_diagnostics` | run with the floors lifted | the sparse-arm label hides the option's own reason, or the status under test, on their small fits |
| `test_few_cluster_fold_variance_design` | two checks fit without the calibration | they compare the estimate's curve with the pooled record of the same fit, and a declared mechanism with a fitted one |
| `test_omitted_variable_bound_harness` | the refit of the committed rows is a non-strict expected failure while the ledger dates the study | the committed standard errors predate this change |
| `test_outcome_tail`, `test_bootstrap_intervals` | four recorded intervals follow the new standard errors, by at most 4e-4; the estimates are unchanged | they pin the shipped default |
| `test_riesz_mar` | two parity checks leave out the calibration | `RieszTMLE` reads the fitted propensity |
| `test_refutation_gate`, `test_capability_row_sweep` | one check in each runs with the floors lifted | the first fit's label withholds the verdict under test; the second replays fits that were cached with the floors lifted |
| `test_missingness_tilt_targeted`, `test_two_phase`, `test_longitudinal_truncation_refit` | new tests only | each fails without its fix above |
| `tests/unit/tutorial_semantics/` (12 modules) | recorded numbers, labels and one hand rebuild follow the new standard errors | the pages were executed again; `cross_fitting` rebuilds the curve at the calibrated propensity, and `msm_projections` compares a saturated model with a fit without the calibration |
| `test_arm_leverage_compositions`, `test_arm_leverage_derived`, `test_propensity_calibration` | new modules | the two changes and the review findings |
| `test_method_engine_options` | a longitudinal fit refuses `calibrate_propensity` | new setting |
| `test_documentation_settings`, `test_dose_response_study`, `tests/docs_map.py` | the new field and module are listed | new names |

## Checks

Targeted runs only. The full suite was not run; CI runs it.

- The record, ledger, prose, link, provenance, tier, docs-map, roadmap and leverage tests: 8,725
  passed.
- 233 further modules that fit a changed path: 15,383 passed and 31 failed. The 31 were recorded
  numbers, parities and small fits that the new standard errors or label move. They are updated in the
  table above, and pass.
- The tests that the last merge of `main` touches: 403 passed.
- `test_method_evidence` was run in part only: about 2,600 of its 16,418 checks, none failed.
- `ruff`, `mypy`, `sphinx -W` and `tests.docs_impact` are clean.

## Docs

Docs-waiver: docs/technical-reference/adaptive-iptw.md: AdaptiveIPTW targets its own mechanism and keeps the fitted one, so its intervals and labels read as the page says
Docs-waiver: docs/technical-reference/riesz-tmle.md: a Riesz fit keeps its curve and its label, and the edit to its engine only opts out of the calibration
Docs-waiver: docs/user-guide/assessment.md: the overlap table and the truncation sweep print the same fields, and the sweep only follows the fit's own interval
Docs-waiver: docs/user-guide/capabilities.md: no estimator, estimand or data type is added or removed by this change
Docs-waiver: docs/user-guide/longitudinal-estimators.md: the page compares estimators and quotes no support label, and longitudinal.md states the new label
Docs-waiver: docs/user-guide/longitudinal-plans.md: plans, histories and regimens are declared as before, and only the label of a sparse history is new
Docs-waiver: docs/user-guide/results-assessment.md: the two new to_frame columns are defined in the inference reference, and no field the page names changed
Docs-waiver: align_groups: a field of the internal target context, filled by the fit and never set by a user
Docs-waiver: raw_submodel: a field of the internal target context, filled by the fit and never set by a user
Docs-waiver: variance_mechanism: an internal record on the fluctuation, which users read through the estimate's calibration record

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XcPsXXdxkEGv7VRog
