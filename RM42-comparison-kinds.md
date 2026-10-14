# RM42 (e): comparison kind per study

This file gives one comparison kind to each of the 55 registered studies that name a reference
(the study registry under `tests/studies/`, where the `reference` field is not `None`). RM42 part (e) uses the kind for
the comparator-backed label on the evidence pages. Facts were checked at cleverly-tmle commit
`bb7a0ce`.

## Decision rule

`docs/roadmap.md` "Comparisons" (lines 407-423) defines three kinds:

| kind | appropriate use (roadmap) | claim it supports (roadmap) |
| --- | --- | --- |
| matching implementation | the same target, and an aligned algorithm and settings | numerical parity within declared tolerances |
| different estimator | a shared target, estimated by another construction under aligned causal assumptions | target recovery, and comparative bias, coverage, efficiency, or stability |
| related target | an overlapping case, a reduction, a component, or a projection | evidence for the shared component or reduction |

This file applies the rule as follows:

| kind | test applied to the runner and the page |
| --- | --- |
| matching implementation | The reference runs the same estimator construction natively on the identical rows. A declared difference in learners, bounds, conventions, or stopping is allowed. A contrast or a log ratio that the runner forms from the reference's own joint estimates and influence curves counts as the reference's own (for example `tmle3` delta parameters, an `ltmle` influence-curve difference, a `drtmle` `ci` contrast). An affine relabel `1 - x` with an influence-curve sign flip is the same target. |
| different estimator | The target is shared, and the construction differs. Examples: a fluctuation on each fold's training rows against one pooled fluctuation, an intercept fluctuation against a covariate submodel, a joint mechanism against separate mechanisms, a one-step estimator, a different density representation. |
| related target | The reference does not report this target for this design. The runner composes it: per-subset calls, a mixture of subsets, a coefficient basis transform, a projection of per-regimen fits, or a nonlinear transform that is not an affine relabel. |

A row takes the default kind of its study unless an override names it. An override key is
`scenario:estimand`, with the scenario and estimand columns of the study's `equivalence.csv`.
`scenario:*` covers every estimand of that scenario. "page" is the study's page under
`docs/technical-reference/method-evidence/`; a line number cites that page. A runner path is under
`tests/canonical/`.

## Studies

| study | reference | default kind | overrides | evidence |
| --- | --- | --- | --- | --- |
| canonical-tmle | tmle3 | matching implementation | `binary:paf` related target; `binary:att`, `binary:atc`, `continuous:att`, `continuous:atc` different estimator | page canonical-point-treatment-tmle.md:17 (ordinary `tmle3` spec); :24 (PAF from a negative-log-complement, transformed by `1 - exp(-x)`); :25 (constrained one-dimensional ATT/ATC updater) |
| weighted-tmle | tmle-r-weighted | matching implementation | none | page weighted-point-treatment-tmle.md:19-23 (ordinary `tmle`, the same weights and five parameters) |
| learned-weighted-tmle | tmle-r-learned-weighted | matching implementation | none | page learned-weighted-point-treatment-tmle.md:23-28 (ordinary `tmle`, linear fluctuation on both sides) |
| canonical-multi-arm-tmle | tmle3-multi-arm | matching implementation | none | `multi_arm_tmle3/run_multi_arm_tmle3.R:68-71` (native `tmle_TSM_all` spec) with `multi_arm_helpers.R` contrasts from its joint estimates |
| canonical-stratified-tmle | tmle3-stratified | matching implementation | none | `tmle3_stratified/run_tmle3_stratified.R:109`, `:122` (native `tmle_stratified`) |
| canonical-stratified-incremental-msm | npcausal-stratified | related target | the five unstratified rows (`stratified_incremental:ey_ipsi[natural course]`, `:ey_ipsi[odds x0.5]`, `:ey_ipsi[odds x2]`, `:ate_ipsi[odds x0.5 vs natural course]`, `:ate_ipsi[odds x2 vs natural course]`) different estimator | `npcausal_stratified_incremental/run_study.R:10-11`, `:48` (one `ipsi` call per subset); page stratified-incremental-msm.md (marginal rows: different regressions, `nsplits = 2`) |
| canonical-stratified-msm-identity | tmle3-msm-stratified | related target | none | `tmle3_stratified_msm/run_study.R:15`, `:33` (per-subset fit, then a basis transform of the coefficients) |
| canonical-stratified-drtmle | drtmle-r-stratified | related target | none | `drtmle_stratified/run_drtmle_stratified.R:31-34` (one `drtmle` call per subset) |
| canonical-cvtmle | tmle3-cvtmle | matching implementation | `binary:paf` related target | page stacked-point-treatment-cv-tmle.md:20 (PAF transformed from the reference's scale) |
| clustered-tmle | lmtp | different estimator | none | page clustered-point-treatment-cv-tmle.md:20 (stacked CV-TMLE against `lmtp_tmle` internals with the supplied folds) |
| clustered-few-cluster-tmle | ltmle | matching implementation | none | page clustered-few-cluster-tmle.md:27 (declared $t$ convention difference, $J-2$ against $J-1$ degrees of freedom) |
| clustered-cross-fitted-ltmle | lmtp | different estimator | none | page clustered-cross-fitted-longitudinal-tmle.md:26, :34 (pooled fluctuation against a fluctuation on each fold's training rows) |
| fold-targeted-cvtmle | zepid-single-crossfit-tmle | matching implementation | none | page fold-targeted-point-treatment-cv-tmle.md:18 (native split with the identical row identities) |
| canonical-ctmle-selector | r-ctmle | matching implementation | none | page selector-based-point-treatment-c-tmle.md:20 (cross-fitting disabled; native selector) |
| canonical-ctmle-oat | tlverse-ctmle3-oat | matching implementation | none | page outcome-adaptive-point-treatment-c-tmle.md:30 (the archived non-cross-fitted OAT construction); :35-38 (declared bound difference, never active) |
| canonical-multi-arm-ctmle-oat | ctmle3-multi-arm-oat | matching implementation | none | `multi_arm_ctmle3_oat/run_multi_arm_ctmle3_oat.R:31` (`tmle_oat_TSM_all`) with `multi_arm_helpers.R` |
| canonical-drtmle | drtmle-r | matching implementation | none | page canonical-dr-tmle.md:23 (the identical fold vector through `cvFolds`) |
| canonical-multi-arm-drtmle | drtmle-r-multi-arm | matching implementation | none | `multi_arm_drtmle/run_multi_arm_drtmle.R:39-55` (native `a_0 = 0:2`, contrasts from `ci`) |
| mar-tmle | tmle-r | matching implementation | none | `tmle_mar/run_study.R:16-23` (native `tmle` with `Delta=`) |
| mar-natural-course-tmle | tmle-r-population-mean | matching implementation | none | `tmle_mar_natural_course/run_study.R:74-81` (native missing-outcome population-mean branch of `tmle`) |
| stacked-mar-natural-course-cvtmle | tmle-r-population-mean | matching implementation | none | `tmle_mar_natural_course_cvtmle/run_study.R:28-30` (the same `tmle` branch on the stitched out-of-fold predictions); page stacked-missing-outcome-natural-course-cvtmle.md:12, :24-31 (one pooled fluctuation on both sides) |
| stacked-mar-arm-indexed-cvtmle | tmle-r-stitched-arm-indexed | matching implementation | `binary_mar_three_arm_stacked:ate[low vs high]`, `:ate[mid vs high]`, `:rr[low vs high]`, `:rr[mid vs high]`, `:or[low vs high]`, `:or[mid vs high]`, `continuous_mar_three_arm_stacked:ate[low vs high]`, `:ate[mid vs high]` related target | `tmle_mar_arm_indexed_cvtmle/run_study.R:124-129`, `:187-206` (three-arm contrasts stitched from separate two-arm `tmle` calls) |
| mar-attributable-tmle | tmle-r-composed-attributable | matching implementation | every `par`, `paf`, `par[low]` and `paf[low]` row of all seven scenarios related target | `tests/studies/canonical_mar_attributable.py:416`; `tmle_mar_attributable/run_study.R:204`, `:209` (PAR and PAF composed from the reference's arm and population means) |
| cde-tmle | tmle-r-cde | matching implementation | none | `tmle_cde/run_study.R:29-33` (native `tmle` with `Z=`) |
| mar-drtmle | drtmle-r-mar | different estimator | none | page randomized-missing-outcome-dr-tmle.md:8-12 (joint treatment-and-missingness mechanism in `drtmle`); `drtmle_mar/run_study.R:14-23` |
| multi-arm-mar-drtmle | drtmle-r-multi-arm-mar | different estimator | none | page randomized-multi-arm-missing-outcome-dr-tmle.md:10-15 (joint mechanism) |
| composite-missing-drtmle | drtmle-r-composite | matching implementation | none | page observational-missing-data-dr-tmle.md:24-29 (oracle composite mechanism; `out$drtmle` and `out$tmle` pairing); `drtmle_composite/run_study.R:19-20`, `:44` |
| point-msm | tmle3 | related target | none | `tmle3_msm/run_study.R:59-64` (`transform_beta` basis transform); page point-treatment-msm-projection.md:14 |
| deterministic-regimes | lmtp | different estimator | none | `lmtp_point_adapter.R:55`, `:71` (`cf_tmle` intercept fluctuation against a covariate submodel); page point-modified-treatment-policies.md:21 |
| stochastic-regimes | lmtp | different estimator | none | as deterministic-regimes (the same adapter) |
| shift-policies | lmtp | different estimator | none | `lmtp_shift/run_study.R:64-68` (density-ratio classifier against the density representation of `cleverly`) |
| policy-point-mtp | lmtp | different estimator | none | page point-modified-treatment-policies.md:21, :24-25 (intercept fluctuation weighted by the ratio) |
| incremental-interventions | npcausal | different estimator | none | `npcausal_incremental/run_study.R:58-66` (one-step `ipsi`, `nsplits = 2`); page incremental-propensity-interventions.md:128 |
| canonical-ltmle | ltmle | matching implementation | none | page ordinary-end-of-study-longitudinal-tmle.md:22 (native `ltmle`, `variance.method="ic"`) |
| weighted-ltmle | ltmle-weighted | matching implementation | none | page ordinary-weighted-end-of-study-longitudinal-tmle.md:21-22 (ordinary fitting, the same intervals) |
| canonical-categorical-ltmle | lmtp | matching implementation | none | page ordinary-categorical-longitudinal-tmle.md:20 (in-sample `lmtp`, the same influence-curve intervals) |
| stochastic-categorical-ltmle | lmtp | matching implementation | none | page stochastic-categorical-longitudinal-tmle.md:19 (one fold on both sides); the regression design differs for `low` and `taper`, and `mix` is exact |
| longitudinal-mtp | lmtp | matching implementation | `mtp_continuous_crossfit:*` different estimator | page longitudinal-modified-treatment-policies.md:17, :28-30 (fold-local fluctuation in the cross-fitted scenario) |
| longitudinal-sdr | lmtp | matching implementation | `sdr_end_of_study_crossfit:*` different estimator | page sequentially-doubly-robust-estimation.md:30-34 (fold-local construction in the cross-fitted scenario) |
| longitudinal-msm | ltmle projected regimen fits | related target | none | `ltmle_msm/run_study.R:45-46` (projection of per-regimen `ltmle` fits) |
| cross-fitted-longitudinal-msm | lmtp projected regimen fits | related target | none | `lmtp_ltmle_msm/run_study.R:11-12` (projection of per-regimen `lmtp` fits) |
| canonical-ltmle-crossfit | lmtp | different estimator | none | page cross-fitted-end-of-study-longitudinal-tmle.md:35 (pooled fluctuation against a fluctuation on each fold's training rows) |
| weighted-ltmle-crossfit | lmtp-weighted | different estimator | none | page cross-fitted-weighted-end-of-study-longitudinal-tmle.md:30 (as canonical-ltmle-crossfit) |
| canonical-categorical-ltmle-crossfit | lmtp | different estimator | none | page cross-fitted-categorical-longitudinal-tmle.md:29 (as canonical-ltmle-crossfit) |
| canonical-ltmle-survival | ltmle | matching implementation | none | page ordinary-survival-curve-longitudinal-tmle.md:23 (native `ltmle`, `variance.method="ic"`) |
| canonical-ltmle-survival-crossfit | lmtp | different estimator | none | page cross-fitted-survival-curve-longitudinal-tmle.md:34 (as canonical-ltmle-crossfit) |
| canonical-ltmle-competing | lmtp | matching implementation | none | page ordinary-competing-risk-longitudinal-tmle.md:21 (incidence as the affine relabel `1 - x` of the reference's survival) |
| canonical-ltmle-competing-crossfit | lmtp | different estimator | none | page cross-fitted-competing-risk-longitudinal-tmle.md:28 (as canonical-ltmle-crossfit) |
| point-treatment-survival | survtmle | different estimator | none | page point-treatment-survival.md:27 (intercept fluctuation per node against one logistic fluctuation per cause); :30 |
| point-treatment-survival-policies | lmtp | different estimator | none | page point-treatment-survival-policies.md:24, :27 (intercept fluctuation against the ratio-weighted intercept fluctuation) |
| known-treatment-mechanism | tmle-r-known-g | matching implementation | `binary_q_correct:att`, `binary_q_correct:atc` different estimator | page known-treatment-mechanism.md:26-29 (the reference's ATT/ATC construction differs) |
| known-treatment-mechanism-drtmle | drtmle-r-known-g | matching implementation | none | page known-mechanism-dr-tmle.md:23 (the same influence-curve intervals; native `drtmle` with the known mechanism) |
| known-node-mechanisms | ltmle-known-gform | matching implementation | none | page known-node-mechanisms-ltmle.md:20 (native `ltmle` with `gform`, `variance.method = "ic"`) |
| ctmle-oat-per-arm | drtmle-r-oat-per-arm | matching implementation | `binary_active:par`, `binary_active:paf` related target | the `drtmle` TMLE stage is configured to the same per-arm algorithm; `drtmle_oat_per_arm/run_drtmle_oat_per_arm.R:147-150` composes PAR and PAF from the arm curves |
| ctmle-oat-per-arm-strata-missing | drtmle-r-oat-per-arm-strata-missing | matching implementation | `strata:*` related target | `drtmle_oat_per_arm_strata_missing/run_drtmle_oat_per_arm_strata_missing.R:16-24` (per-subset calls and their mixture) |

## Tally

| default kind | studies |
| --- | --- |
| matching implementation | 33 |
| different estimator | 16 |
| related target | 6 |
| total | 55 |

Ten studies carry overrides: canonical-tmle, canonical-cvtmle,
canonical-stratified-incremental-msm, stacked-mar-arm-indexed-cvtmle, mar-attributable-tmle,
longitudinal-mtp, longitudinal-sdr, known-treatment-mechanism, ctmle-oat-per-arm and
ctmle-oat-per-arm-strata-missing. Every override moves a row away from matching implementation,
except the five unstratified rows of canonical-stratified-incremental-msm, which move from related
target to different estimator.
