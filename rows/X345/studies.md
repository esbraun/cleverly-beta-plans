# X345 study screen at the section 5 stop

## Gated property lost

The registered **longitudinal-repeated-sdr** study gates correction_necessity. Its 10 committed cells all pass with zero failures. Rev 5 would withhold the rule mean and its contrast at visit 3 on 16 of the 1,000 draws. The control asks for the corrected estimate's public standard error, so the registered reader cannot produce that verdict.

Run evidence/gate.py from base with base/src and base first on PYTHONPATH. It draws the unchanged property seeds and reads only that property's committed rows. The first witness is replicate 8, seed 608841307. Of 2,000 rows, keep observed Y3 with A1 = 1, A2 = 1{Y1 > 0} and A3 = 1{Y2 > 0}. Missing visits cannot qualify. The deterministic rule has numerator one and a positive bounded denominator, so these are exactly the nonzero clever rows (longitudinal/sequential.py 4629–4662 and longitudinal/sdr.py 375–395).

| A3 | Y3 = 0 | Y3 = 1 |
| --- | --- | --- |
| 0 | 210 | 86 |
| 1 | 30 | 0 |

The pooled node varies. Its treated level does not. SDR is outside supplement reach regardless of count. The same pattern occurs on draws 8, 94, 217, 460, 493, 554, 585, 648, 712, 774, 778, 783, 815, 844, 964 and 965. The affected visit has **16 withheld draws, 0 widened**. The study records no support labels. The label change on the live results was not measured.

The witness substitutes committed estimates and control values for fitting, with synthetic centred curves for the accessor check. The original reader returns ten rows on each witness before the status substitution. With constant_node_plugin on just those two estimates it raises CapabilityError at tests/studies/sdr_repeated_properties.py 731 in all 16 cases. This is fatal under validation/_failures.py 31–35 and evidence/replication.py 407–409. The positive row reads a plug-in diagnostic, but the control reads .std_error directly. Even a hypothetical recorded loss costs the whole group (896–908) and exceeds the bound (989, 10 per 1,000). The actual projected outcome is a stopped run, not a recomputed red p-value. No study was run.

## Other observations before stopping

Counts below refer to draws, not numbers of estimates. Primary dynamic survival and repeated means each have one affected contrast. Only the six widened draws were refitted, to read the coefficient and existing label. wide.py applies h(1−h) sum(C²)/n² with h = 1−.025^(1/m) to committed variances. The mean SE divided by empirical SD stays within the primary sanity band [0.8, 1.2].

| Primary stream | Withheld | Widened | Label changes | Mean SE / SD before → after, level then contrast |
| --- | --- | --- | --- | --- |
| canonical-ltmle-survival, 1,600 | 0 | 2 | 2 | 1.010448 → 1.010528, .992257 → .992288 |
| canonical-ltmle-survival-crossfit, 1,600 | 0 | 2 | 2 | .986981 → .987062, .987668 → .987698 |
| longitudinal-repeated-outcome, 2,400 | 0 | 2 | 0 | t2 1.008926 → 1.008934, 1.026636 → 1.026639. t3 .964678 → .964700, .962521 → .962530 |
| longitudinal-sdr, survival, 1,000 | 2 | 0 | unknown | draws 436 and 574, 46 and 50 units. result_rows reads .ci directly at line 630. This study is reporting. |
| longitudinal-sdr, end of study, both folds settings, 2,000 total | 0 | 0 | 0 | no hit |
| canonical_ltmle and canonical_ltmle_crossfit, 1,600 each | 0 | 0 | 0 | no hit |
| canonical_longitudinal_msm, 800 | 0 | 0 | 0 | no hit |

The exploratory sdr.py treats those two primary losses as recordable to test worst-case accounting. Both tables have no red rows under that assumption. The actual harness treats CapabilityError as fatal, so that calculation cannot clear a gate.

## Repeated property screens

The table counts draws with a constant level in the ordinary rule or its reversed control, before selection of the reported horizons and before status precedence. These are candidate draws, not extra lost replicates. The paired correction stream includes 10 draws at visit 2 only, which the gate does not read. The 38,000-draw calibration streams are outside this partial scan.

| Study | Property | Configuration | Draws | Any visit | Visit 3 |
| --- | --- | --- | --- | --- | --- |
| longitudinal-repeated-sdr | double_robustness | mechanism_correct | 1000 | 25 | 11 |
| longitudinal-repeated-sdr | double_robustness | outcome_correct | 1000 | 26 | 15 |
| longitudinal-repeated-sdr | double_robustness | both_wrong | 1000 | 29 | 11 |
| longitudinal-repeated-sdr | correction_necessity | paired | 1000 | 26 | 16 |
| longitudinal-repeated-sdr | rule_necessity | paired | 1000 | 23 | 12 |
| longitudinal-repeated-sdr | repeated_outcome_necessity | paired | 1000 | 0 | 0 |
| longitudinal-repeated-sdr | outcome_history_necessity | paired | 1000 | 25 | 14 |
| longitudinal-repeated-sdr | full_history_necessity | paired | 1000 | 0 | 0 |
| longitudinal-repeated-sdr | small_sample_calibration | in_sample | 2000 | 56 | 28 |
| longitudinal-repeated-sdr | small_sample_calibration | continuous | 2000 | 0 | 0 |
| longitudinal-repeated-outcome | outcome_history_necessity | paired | 1200 | 32 | 18 |
| longitudinal-repeated-outcome | full_history_necessity | paired | 1200 | 0 | 0 |
| longitudinal-repeated-outcome | double_robustness | mechanism_correct | 1400 | 43 | 28 |
| longitudinal-repeated-outcome | double_robustness | outcome_correct | 1400 | 40 | 25 |
| longitudinal-repeated-outcome | double_robustness | both_wrong | 1400 | 38 | 16 |
| longitudinal-repeated-outcome | targeting_necessity | targeted | 1600 | 28 | 11 |
| longitudinal-repeated-outcome | small_sample_calibration | estimated_mechanisms | 2000 | 47 | 17 |
| longitudinal-repeated-outcome | small_sample_calibration | continuous_gaussian | 2000 | 0 | 0 |
| longitudinal-repeated-outcome | rule_necessity | paired | 2000 | 59 | 30 |
| longitudinal-repeated-outcome | repeated_outcome_necessity | paired | 2800 | 0 | 0 |
| longitudinal-repeated-outcome | interval_calibration | estimated_mechanisms | 8000 | 0 | 0 |
| longitudinal-repeated-outcome | interval_calibration | crossfit_glm | 8000 | 0 | 0 |

## Registry index at the stop

catalog.py enumerates every registration, including routes outside X345. A dash means this screen makes no finding. It never means zero. The arms.py column counts primary scenario draws with zero constant whole-arm hits in the completed scan. It conditions on Delta, fixed Z or trial S as applicable and stratifies st_ pairing draws by V. This does not clear other strata, modifier or score cells, refits, labels or property streams. Five categorical pairing scenarios could not use the numeric finite-value mask. The register is included to distinguish unfinished counts from studies found unaffected. Section 5 stopped the build before a full route classification, exact law audit or the remaining verdict checks.

| Registration | Primary arm draws screened with zero hits | Scope of other checks |
| --- | --- | --- |
| adaptive-iptw | 4400 | — |
| adaptive-iptw-pairing | 19000 | partial numeric screen only |
| adaptive-iptw-regime-missing-crossfit | 1000 | — |
| adaptive-iptw-repeats | 1000 | — |
| adaptive-tmle-selective | 4800 | — |
| adaptive-tmle-trial | 47600 | — |
| asymmetric-wald | — | — |
| band-t-reference | — | — |
| band-t-reference-held-out | — | — |
| band-t-reference-stochastic | — | — |
| blip-projection | — | — |
| blip-projection-ladder | — | — |
| boundary-node-ltmle | — | 0 withheld, 0 widened, 0 label changes. Static or hazard only |
| calibration-columns | — | — |
| calibration-slope-warning | — | — |
| case-control-known-prevalence | — | — |
| case-control-known-prevalence-small | — | — |
| categorical-incremental | — | — |
| canonical-categorical-ltmle | — | — |
| canonical-categorical-ltmle-crossfit | — | — |
| clustered-arm-reference | — | — |
| clustered-in-sample-tmle | — | — |
| clustered-site-composition | — | — |
| clustered-unequal-cvtmle | — | — |
| composite-tmle-targets | — | — |
| conditional-projection | — | — |
| continuous-time-survival | — | — |
| continuous-survival-bootstrap | — | — |
| continuous-survival-bootstrap-cross-fitted | — | — |
| continuous-survival-causes | — | — |
| continuous-survival-early-interval | — | — |
| continuous-survival-functionals | — | — |
| continuous-survival-variance | — | — |
| continuous-time-longitudinal | — | — |
| canonical-ctmle-oat | — | — |
| ctmle-derivative | — | — |
| ctmle-oat-per-arm-parametric | — | — |
| ctmle-oat-per-arm-parametric-crossfit | — | — |
| ctmle-oat-per-arm-parametric-extensions | — | — |
| canonical-ctmle-selector | — | — |
| canonical-ctmle-sequences | — | — |
| cumulative-bound-omission | — | — |
| cumulative-bound-rate | — | — |
| fold-evaluated-cvtmle | — | — |
| deep-ltmle-stack | — | — |
| default-simultaneous-bands | — | — |
| dose-response | — | — |
| dose-response-near-floor | — | — |
| dose-response-npcausal | — | — |
| canonical-drtmle | — | — |
| composite-missing-drtmle | — | — |
| drtmle-foldwise | — | — |
| drtmle-foldwise-n1500 | — | — |
| mar-drtmle | — | — |
| multi-arm-mar-drtmle | — | — |
| ctmle-oat-per-arm | — | — |
| ctmle-oat-per-arm-strata-missing | — | — |
| drtmle-one-wrong | — | — |
| canonical-stratified-drtmle | — | — |
| eliminated-competing-events | — | — |
| ep-assessment | — | — |
| ep-cate | — | — |
| ep-crr | — | — |
| ep-outcome-types | — | — |
| evalue-limit-coverage | — | — |
| few-cluster-adaptive-learners | — | — |
| few-cluster-arm-means | — | — |
| few-cluster-arm-means-cross-fitted-ltmle | — | — |
| few-cluster-cross-fitted-ltmle | — | — |
| few-cluster-floor-cross-fitted-ltmle | — | — |
| few-cluster-floor-stacked | — | — |
| few-cluster-floor-tmle | — | — |
| few-cluster-fold-variance | — | — |
| few-cluster-longitudinal-designs | — | — |
| few-cluster-longitudinal-msm | — | — |
| few-cluster-point-estimands | — | — |
| fold-evaluated-strata | — | — |
| full-refit-bootstrap-and-derived-contrasts | — | — |
| hazard-msm | — | Hazard route excluded. 0 withheld, 0 widened, 0 label changes on that route |
| hazard-mtp | — | Hazard route excluded. 0 withheld, 0 widened, 0 label changes on that route |
| hazard-multinode | — | Hazard route excluded. 0 withheld, 0 widened, 0 label changes on that route |
| hazard-time-varying | — | Hazard route excluded. 0 withheld, 0 widened, 0 label changes on that route |
| hazard-time-varying-multinode | — | Hazard route excluded. 0 withheld, 0 widened, 0 label changes on that route |
| in-sample-design-width | — | — |
| in-sample-design-width-clusters | — | — |
| in-sample-design-width-events | — | — |
| in-sample-design-width-longitudinal | — | — |
| inverse-weight-calibration | — | — |
| inverse-weight-calibration-families | — | — |
| inverse-weight-calibration-longitudinal | — | — |
| longitudinal-repeated-ipsi | — | — |
| isotonic-binding | — | — |
| known-treatment-mechanism | — | — |
| known-treatment-mechanism-drtmle | — | — |
| known-node-mechanisms | — | — |
| known-mechanism-sample-weights | — | — |
| known-score-att | — | — |
| learned-regimen-ltmle | — | — |
| learned-regimen-ltmle-three-node | — | — |
| learned-regimen-ltmle-three-node-adaptive | — | — |
| learned-rule-arms | — | — |
| learned-rule-compositions | — | — |
| learned-rule-contrast | — | — |
| learned-rule-contrast-comparators | — | — |
| learned-rule-cvtmle | — | — |
| learned-rule-cvtmle-boundary | — | — |
| learned-rule-ep | — | — |
| learned-rule-ep-declared | — | — |
| learned-rule-fold-covariance | — | — |
| learned-rule-in-sample | — | — |
| learned-rule-intermediate | — | — |
| learned-rule-learners | — | — |
| learned-rule-optimal-compositions | — | — |
| learned-rule-optimal-regret | — | — |
| learned-rule-optimal-value | — | — |
| learned-rule-ovb-limits | — | — |
| learned-rule-split-mean | — | — |
| learned-rule-stacked | — | — |
| learned-rule-strata | — | — |
| learner-assessment-dose | — | — |
| learner-assessment-families | — | — |
| learner-assessment-longitudinal | — | — |
| learner-assessment-point | — | — |
| learner-assessment-reassignment | — | — |
| clustered-cross-fitted-ltmle | — | — |
| clustered-tmle | — | — |
| canonical-ltmle-crossfit | — | primary above |
| canonical-ltmle-competing | — | — |
| canonical-ltmle-competing-crossfit | — | — |
| cross-fitted-longitudinal-msm | — | — |
| canonical-ltmle-survival-crossfit | — | primary above |
| deterministic-regimes | — | — |
| shift-policies | — | — |
| long-horizon-categorical-ltmle | — | — |
| long-horizon-ltmle | — | — |
| long-horizon-sdr | — | — |
| longitudinal-calibration | — | — |
| longitudinal-incremental-dropout | — | — |
| longitudinal-mtp | — | — |
| longitudinal-repeated-crossfit | — | — |
| longitudinal-sdr | — | three primary streams above |
| canonical-ltmle | — | primary above |
| clustered-few-cluster-tmle | — | — |
| longitudinal-msm | — | primary above |
| longitudinal-repeated-outcome | — | primary and partial properties above |
| canonical-ltmle-survival | — | primary above |
| marginal-bound-limit-coverage | — | — |
| mediation-incremental | 2400 | — |
| mediation-incremental-slow-g | 400 | — |
| mediation-static | 2400 | — |
| missingness-tilt-inference | — | — |
| mtp-boundaries | — | — |
| mtp-density-tails | — | — |
| mtp-policy-variance | — | — |
| mtp-pricing | — | — |
| mtp-pricing-censored | — | — |
| mtp-tuning | — | — |
| mtp-tuning-extensions | — | — |
| canonical-multi-arm-ctmle-oat | — | — |
| canonical-multi-arm-ctmle-selector | — | — |
| canonical-multi-arm-drtmle | — | — |
| multi-arm-drtmle-foldwise | — | — |
| canonical-multi-arm-tmle | — | — |
| incremental-interventions | — | — |
| longitudinal-incremental | — | — |
| canonical-stratified-incremental-msm | — | — |
| omitted-variable-bound-se | — | — |
| omitted-variable-bound-plugin-se | — | — |
| option-markov-order | — | — |
| option-outcome-by-arm | — | — |
| option-patience | — | — |
| option-ratio-trim | — | — |
| option-ratio-trim-hazard | — | — |
| option-stopping-ltmle | — | — |
| option-stopping-point | — | — |
| option-treatment-adjustment | — | — |
| outcome-floor-targeting | — | — |
| ovb-limit-coverage | — | — |
| ovb-limit-default-level | — | — |
| ovb-limit-plain | — | — |
| parametric-gformula | — | — |
| point-mtp-tuning | — | — |
| point-shift-learned-density | — | — |
| point-treatment-survival | — | — |
| point-treatment-survival-crossfit | — | — |
| point-survival-curve | — | — |
| point-survival-curve-crossfit | — | — |
| point-survival-hazard | — | Hazard route excluded. 0 withheld, 0 widened, 0 label changes on that route |
| point-treatment-survival-policies | — | — |
| policy-point-mtp | — | — |
| projection-compositions | — | — |
| projection-evidence | — | — |
| projection-methods | — | — |
| projection-thin-cells | — | — |
| refuter-calibration-band | — | — |
| refuter-calibration-continuous-survival | — | — |
| refuter-calibration-longitudinal | — | — |
| refuter-calibration-point | — | — |
| refuter-sampled | — | — |
| repeated-crossfit-tmle | — | — |
| replicate-thin-projections | — | — |
| replicate-weight-ltmle | — | — |
| replicate-weight-tmle | — | — |
| riesz-direct | — | — |
| riesz-point | — | — |
| riesz-regimen | — | — |
| riesz-weak-overlap | — | — |
| score-assessment | 2000 | — |
| score-assessment-compositions | 2400 | — |
| longitudinal-repeated-sdr | — | gated stop above |
| separable-effects | — | — |
| sequential-baselines | — | — |
| small-sample-wald | — | — |
| snmm-clustered-thin | — | — |
| snmm-few-rows | — | — |
| snmm-near-floor | — | — |
| stochastic-categorical-ltmle | — | — |
| stochastic-regimes | — | — |
| stratified-drtmle-foldwise | — | — |
| structural-nested-mean-repeated | — | — |
| structural-nested-mean | — | — |
| survival-calibration-continuous | — | — |
| survival-calibration-local | — | — |
| survival-ctmle | — | — |
| survival-dr-tmle | — | — |
| survival-node-bounds | — | — |
| targeting-curves | — | — |
| canonical-tmle | — | — |
| canonical-cvtmle | — | — |
| point-msm | — | — |
| canonical-stratified-tmle | — | — |
| canonical-stratified-msm-identity | — | — |
| cde-tmle | 6400 | — |
| learned-weighted-tmle | — | — |
| mar-tmle | — | — |
| stacked-mar-arm-indexed-cvtmle | — | — |
| mar-attributable-tmle | — | — |
| mar-natural-course-tmle | — | — |
| stacked-mar-natural-course-cvtmle | — | — |
| weighted-tmle | — | — |
| two-phase-tmle | — | — |
| two-phase-tmle-small | — | — |
| variable-importance | — | — |
| vector-mtp | — | — |
| weighted-ltmle-crossfit | — | — |
| weighted-ltmle | — | — |
| fold-targeted-cvtmle | — | — |
