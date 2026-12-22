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
  because the degrees of freedom fall to 1. On the treated mean the median width rises from 1.76 to
  11.23 times the uncorrected one across the floor (7 and 11 fits). The uncorrected intervals of the
  labelled fits clearly run short on the arm means and the ATT. For the ATE, 0.934 (99% interval
  0.853 to 0.978) does not settle it. The other fits there cover 0.952 to 0.955.
- **Next.** A softer rule for the degrees of freedom needs its own fresh draws (roadmap F45). The
  ATT floor was selected on a share that left this label out.

## What changes for a user

- **Intervals run less short when few treated rows sit in a large low-probability group.** At
  n = 8,000 on a law with 120 sparse strata, supported intervals of the shipped release covered
  0.913 to 0.919. `TMLE` now reads the standard error at a calibrated treatment probability. The
  estimate does not move. The setting is `calibrate_propensity`, on by default.
- **Some `TMLE` intervals get narrower, and can run a little short.** With noisy propensity fits the
  old standard error was far too long. See [Where intervals get narrower](#where-intervals-get-narrower).
- **`DRTMLE` does not calibrate.** Its mechanism correction already repairs the propensity's level.
  It takes the new leverage factor and labels only, and still runs short on a law like the one
  above, almost always without a label. In 800 unregistered draws its interval covered 0.929 for the
  ATE and 0.944 for the treated mean. Without the factor it covers 0.915 and 0.938. Roadmap F44 (f) holds this.
- **`marginal_bounds()` refuses some fits it used to answer.** The calibration can lower an arm's
  effective count under the floor. The estimate then carries the `sparse_arm_plugin` label, and the
  marginal sensitivity bounds stop with an error on a labelled estimate. Two existing tests met this
  and now fit without the calibration (`test_marginal_reference_and_default`, and `brr_point_raw`
  in `test_replicate_weights`).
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
- **One reported cell does not describe what ships.** `DRTMLE_scale` ran while `DRTMLE` still
  calibrated. It gates nothing. The record's `provenance.json` and the inference page say so.
- **Reproduced.** On this machine the run commit's study code and the present one give the same
  declared readings from the saved units, bit for bit. Another CPU moves 94 of them in the last bits
  (at most 2e-14 relative), so the committed declared part is the run's own file.

The constants are those of the run. `src/` changed after it, through five merges of `main` and the
fixes below, so the registered cells were fitted again at both commits. On 142
fits of 50 cells, every estimate, standard error, interval and count is exactly equal. `DRTMLE_scale`
is the expected exception: its standard errors, intervals and counts differ, because `DRTMLE` no
longer calibrates, and its estimates do not. Its 3 fits equal the run commit's exactly when the
calibration is switched off there.

The constants were chosen on development draws, under a rule that was corrected after the draws
were read. Six departures are disclosed in the plans repository
(`rows/X151/fixes/F5/v0212/diagnosis-5c.md`), and the inference page says so.

### Where intervals get narrower

The registered cells do not cover these.

- **Noisy propensities, `TMLE`.** On an unregistered law with n = 600 and 30 covariates, 28 of them
  noise, the SE over the SD goes from 1.22 to 0.95 with a logistic propensity and from 2.01 to 0.93
  with boosting. Coverage goes from 0.975 to 0.934 and from 1.000 to 0.921.
- **The learner-choice tutorial's probe.** Two boosted fits with 20 noise covariates hold the truth
  in 187 of 200 draws, from 192 and 193. Their mean standard error is about 8% smaller, at 0.92 and
  0.93 of the spread of the estimates. The page's declared ensemble stays at 190.

So a shortfall of about 2% to 8% remains on such designs. No registered study measures it.

### Fixes after the run

- **`DRTMLE` no longer calibrates.** Review found that the calibration repairs the level of a wrong
  propensity a second time. On an exact law with a wrong propensity and a right outcome model, the
  SD of the curve over that of the efficient influence function is 1.000 without the calibration. It
  was 1.010, 0.884 and 0.956 with it (treated mean, control mean, ATE). On another law with a wrong
  propensity, at n = 2,000, the treated mean's coverage was 0.914 with it and 0.945 without. `test_influence_gateaux_drtmle` now runs at the
  library default, so it fails if the calibration returns.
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
- The plain text of the `sparse_arm_plugin` label said that every labelled interval is widened. It
  now says which estimates are widened and that most others only take the mark. It also covers an
  arm that rests on one row or cluster.
- The summary of a fold-evaluated fit says that its standard errors leave out the leverage factor.

## Registered studies

study moved: `sparse-arm-support` (new record at revision F18, verdict FAIL). It is the only study
this change regenerates now. No other committed artifact changes. The command was
`python -m tests.studies.sparse_arm_support run`, on four machines at `0d99f070`
(`rows/X151/fixes/F18/step7` in the plans repository).

**Rerun, later: 18 studies.** The code merges first, as the owner decided, and
`tests/canonical/reruns-pending.md` lists each study. Fix 6 of the roadmap owns the runs. Each
command is `python -m tests.canonical.<directory>.regenerate --output <empty directory>`.

| directory | reason |
| --- | --- |
| `few_cluster_point_estimands`, `few_cluster_arm_means`, `few_cluster_floor_tmle`, `few_cluster_floor_stacked`, `few_cluster_fold_variance`, `clustered_unequal_cvtmle` | published red for the over-wide correction that this change replaces |
| `case_control_known_prevalence`, `case_control_known_prevalence_small`, `ctmle_oat_per_arm_parametric`, `tmle_mar_arm_indexed_cvtmle`, `learner_assessment_point`, `learner_assessment_reassignment` | the same |
| `drtmle_stratified` | its red standard error comparison in stratum 2 rests on the replaced correction. The new factor moves that standard error by 0.5% only, so the rerun may stay red |
| `multi_arm_tmle3` | 300 paired draws put one standard error comparison just over its bound |
| `omitted_variable_bound_plugin` | 399 paired draws put the calibration of the ATC upper bound in the unbalanced law just past its bound |
| `two_phase_tmle`, `ltmle_few_cluster`, `adaptive_iptw_pairing` | already pending before this change |

**Stands: 56 studies,** each with a row in `tests/canonical/recorded-before.md`. The change moves
their standard errors, and nothing says that a passing result is now false. For 55 of them a paired
probe of the old and the new code, 1 to 25 draws a study, gives the factors, and no passing verdict
turns red when the committed rows are rescaled by them. The last, `few-cluster-adaptive-learners`,
licenses no label. A one-draw probe is weak evidence for a verdict near its bound, so each row states
its draws. The 11 `DRTMLE` rows now name the leverage factor alone. Seven of them were probed again
without the calibration. Six move by less than 0.15%, and the stratified foldwise study by at most
0.5%.

**Unaffected.** Every other registered study.

| study | why |
| --- | --- |
| `adaptive-tmle-selective` | `AdaptiveTMLE` is outside both changes. The registered fit is too slow to probe. Six fits on its law with its control learners are bit-identical |
| `riesz-direct` | a Riesz fit reads its own representer. 2 primary draws and 58 property rows are bit-identical |
| `parametric-gformula` | longitudinal engines only. 1 primary draw and 117 property rows are bit-identical |
| `ep-assessment`, `ep-cate` | every fit targets a `ConditionalContrast`, which takes neither change. 2 primary draws of each are bit-identical. **Their property cells were not probed to the end.** `recorded-before.md` says so, and X151-F18 owns them |
| the rest | longitudinal, survival, dose and policy studies. The changed code can only add a label there |

## Shared tests edited

One bound of an existing test is loosened, in the row marked **looser bound**. No other coverage
bar, tolerance or floor is. One release guard now states an accepted failure, marked **exception**.
Two rows hold expected failures, marked **expected failure**.

| test | change | why |
| --- | --- | --- |
| `test_arm_indexed_stacked_mar`, `test_cluster_jackknife`, `test_cluster_ratio_variance`, `test_ctmle`, `test_ctmle_candidate_sequences`, `test_known_treatment_mechanism`, `test_marginal_reference_and_default`, `test_regimes`, `test_registry`, `test_replicate_weights`, `test_riesz_parity`, `test_stopping_rule_report`, `test_stratified_influence_exact`, `test_stratified_targets` | the calibration is off in the named checks | each compares a curve with a hand rebuild, a recorded number or an engine that reads the fitted propensity; the reason stands beside each |
| `tests/conftest.py` | the fixture `without_propensity_calibration` | used by the checks above |
| `tests/studies/canonical_stratified_tmle.py` | a `calibrate_propensity` argument, default on | the exact stratum check needs the fitted curve |
| `test_support_rows` | the clustered class reads the fitted mechanism | its calibrated count falls under a floor that the class does not test |
| `test_composite_missing_data`, `test_support_label` | the old check runs with the floors lifted; a new test reads the shipped label | the new composition label hides the status under test |
| `test_longitudinal_msm` | the class fixture sets the floor to 0 | the 120-row panel's histories fall under it |
| `test_rule_and_intervention_declarations` | reads the plug-in standard error against its pins, and bounds the corrected one | a deterministic regime now takes the arm factor |
| `test_learned_rule_contrast`, `test_learned_rule_in_sample`, `test_learned_rule_arms`, `test_learned_rule_compositions` | variances compare with the regime's factor divided out | a regime is corrected, a learned rule only labelled |
| the label checks of `test_learned_rule_in_sample` and `test_learned_rule_arms` | 1,200 rows in sample, 480 with strata | the counts must clear the floors of 160 and 20 |
| `test_few_cluster_arm_means_design`, `test_few_cluster_floor_stacked_design` **(expected failure)** | the declared-bounds half runs live (2.32 SD, under 3); the exact-bounds half is a strict expected failure owned by X151-F5 | with the calibration the draw no longer shows the exact bounds losing the interval (1.48 SD, not above 10); fix 6's rerun chooses a new draw |
| `test_arm_leverage` | the shipped constants and the derived factor; the test of the removed cluster label is gone | the constants changed |
| `test_sparse_arm_support`, `tests/studies/sparse_arm_support.py`, `_laws.py`, `_inputs.json` | revision F18 of the study: cells, sizes, controls and forecasts, fixed before the run. The per-reading sizing target is 0.95 (was 0.98, and 0.97 for four readings) | the registered declaration (`rows/X151/fixes/F18/step6/declaration.md`) |
| `test_sparse_arm_support`, the record test **(exception)** | `test_the_committed_record_passes_every_gate_at_the_library_pins` becomes `test_the_committed_record_fails_only_as_the_stated_exception` | Eric accepted the FAIL on 2026-12-22; `X313` owns it. The test pins that failure: only the safety check, exactly 488 fits, 0 on both rules, the label share missed by exactly the ATE and the ATT, the constants equal to the library's, all replicates present. It goes red if anything else fails or if the exception stops being needed |
| `tests/studies/sparse_arm_support.py`, after the run | a post hoc block outside the gates; later runs also save whether a fit is at the count floor | no declared gate, bar, cell or check changes. Two tests show that dropping the count-floor label fails the two-rule check |
| `test_drtmle_fit`, `test_drtmle_missing_multi_arm` | the `guard=()` check compares with a plain `TMLE` fitted without the calibration | `DRTMLE` never calibrates, whatever its guard |
| `test_drtmle_projection` | one check runs with the floors lifted | the sparse-arm label hides the status under test |
| `test_learned_rule_strata` | one check runs with the floors lifted | the sparse-arm label hides the unlabelled average under test |
| `test_option_support`, one check each in `test_adaptive_iptw_refute`, `test_adaptive_iptw_status` and `test_plotting_diagnostics` | run with the floors lifted | the sparse-arm label hides the option's own reason, or the status under test, on their small fits |
| `test_few_cluster_fold_variance_design` | two checks fit without the calibration | they compare the estimate's curve with the pooled record of the same fit, and a declared mechanism with a fitted one |
| `test_omitted_variable_bound_harness` **(expected failure)** | the refit of the committed rows is split: the estimates are still asserted, and the standard errors, limits and coverage are a non-strict expected failure while the ledger dates the study | the committed standard errors predate this change. X151-F18 owns it |
| `test_rm18_boundary_diagnostic`, `test_rm19_one_sided_increment_diagnostic` **(expected failure)** | the refits of committed DR-TMLE rows are split: the estimates and the R rows are still asserted to 1e-9, and the `cleverly` standard errors are a non-strict expected failure while the ledger dates the studies. RM18 also holds every standard error within 1e-3, and holds the one undated study in full | the committed standard errors predate the smaller leverage factor, and move by at most 8e-5. X151-F5 owns it |
| `test_sensitivity_limit_coverage_design`, `test_x26_crossfit_bias_reading` **(expected failure)** | the refits of committed rows are split: the estimates (and the `nu2` errors) are still asserted, and the exact standard errors are an expected failure while the ledger lists the study | the committed standard errors predate this change. X151-F18 owns the first, and roadmap fix 6 the second. The rerun of `omitted_variable_bound_plugin` must rerun the diagnostic too |
| `test_weighted_tmle_method_study` | divides the committed standard errors by the factor they were recorded under, and checks that against a refit to 1e-9 | the factor changed; the exact bounds are asserted at the same tolerance |
| `test_msm`, `test_cde_projection`, `test_longitudinal_msm`, `test_learned_rule_optimal_compositions_harness` | the arm report of a saturated model is fitted without the calibration; the small fits run with the floors lifted | a working-model coefficient reads the fitted propensity; the sparse-arm label hides the row under test. At the study's 2,000 rows the learned-rule fits keep their label |
| `canonical_hazard_time_varying`, `canonical_hazard_multinode`, `canonical_survival_node_bounds` (study code) | admit the sparse-arm label, which keeps the curve and the interval | their exact samples have few rows. In the draws checked at the registered sizes the smallest count is 36, over the floor of 20 |
| `test_support_reason_text` | the case of the cluster label is gone, and one for the uncorrected note is new | that label was removed. Both notes print a count just under the floor as #1252 asks |
| `test_replay_committed` | replays `shift-policies`, not `weighted-tmle` | the standard errors of `weighted-tmle` moved; the test is about the tool |
| `test_outcome_tail`, `test_bootstrap_intervals` | four recorded intervals follow the new standard errors, by at most 4e-4; the estimates are unchanged | they pin the shipped default |
| `test_riesz_mar` | two parity checks leave out the calibration | `RieszTMLE` reads the fitted propensity |
| `test_refutation_gate`, `test_capability_row_sweep` | one check in each runs with the floors lifted | the first fit's label withholds the verdict under test; the second replays fits that were cached with the floors lifted |
| `test_missingness_tilt_targeted`, `test_two_phase`, `test_longitudinal_truncation_refit` | new tests only | each fails without its fix above |
| `tests/unit/tutorial_semantics/` (13 modules) | recorded numbers, labels and one hand rebuild follow the new standard errors | the pages were executed again; `cross_fitting` rebuilds the curve at the calibrated propensity, and `msm_projections` compares a saturated model with a fit without the calibration |
| `tutorial_semantics/msm_projections.py` **(looser bound)** | each arm interval may be up to 1.2 times as wide as the matching coefficient's, up from 1.1. It must now be strictly wider | the arm intervals take the calibration and the leverage factor, and the working-model coefficients take neither |
| `test_arm_leverage_compositions`, `test_arm_leverage_derived`, `test_propensity_calibration` | new modules | the two changes and the review findings |
| `test_method_engine_options` | a longitudinal fit refuses `calibrate_propensity` | new setting |
| `test_documentation_settings`, `test_dose_response_study`, `tests/docs_map.py` | the new field and module are listed | new names |

## Checks

Targeted runs only. The full suite was not run; CI runs it.

- After the last merge of `main`, which brought tooling only: 7 modules, 8,337 checks, all passed.
- After the merge before it, which touched the longitudinal engine: 34 modules (longitudinal labels, truncation curves, restricted
  means, support rows, arm leverage, both ledgers, prose, links, provenance, tiers and study
  designs), all passed.
- After DR-TMLE stopped calibrating: 30 modules that fit it or read a label, 14,313 checks, all
  passed. A further 109 modules that name DR-TMLE then ran. The refits in two of them
  (`test_rm18_boundary_diagnostic`, `test_rm19_one_sided_increment_diagnostic`) failed on the committed
  standard errors, and are now the expected failures in the table above.
- `test_band_rerun` could not be checked in full here: 117 checks passed, and 55 need commits that a
  shallow clone does not hold.
- `test_interval_audit` ran in part, because it did not finish in 25 minutes. None of the checks that
  ran failed.
- `test_method_evidence` ran in part: about 2,600 of its 16,418 checks, none failed.
- The first CI run failed 4 notebook refits and 11 modules, all on recorded standard errors, labels or test set-ups that this
  change moves. They are fixed as the table says, and each passes here.
- `ruff`, `mypy`, `sphinx -W` and `tests.docs_impact` are clean.

## Docs

Docs-waiver: docs/technical-reference/adaptive-iptw.md: AdaptiveIPTW targets its own mechanism and keeps the fitted one, so its intervals and labels read as the page says
Docs-waiver: docs/technical-reference/dr-tmle/index.md: DRTMLE keeps its curve, and theorem.md and inference.md say why it does not calibrate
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
