# X345: which registered studies the rule touches

Rev 6, 2026-12-29, at cleverly-tmle `3447345d` with its 248 registered studies. The probes and their numbers are in [probes/rev6/results.md](probes/rev6/results.md). No study was run and no artifact changed. The build confirms the rows marked "refit" with its own code.

**Result.** No gated verdict changes and no study reruns. One reporting study may raise some of its few-cluster floors (section 3). Two study readers need a small change (section 4).

## 1. What a status changes in a study

- Every row reads its standard error and interval through `reported_inference` (`tests/studies/evidence/schema.py:54`), which gives the plug-in numbers under any status. So a withheld status or a label moves no committed row.
- Two things move a row or stop a run: the supplement for a constant level, which widens an interval of an in-reach `LTMLE`, and a reader that asks for `.std_error`, `.ci` or `.pvalue` directly, which raises when the interval is withheld.
- `few-cluster-longitudinal-designs` counts a withheld interval as a miss. There a status matters.

## 2. Studies with a constant level in some registered draw

"Refit" means that the flagged registered draws were made again and fitted with the prototype.

| study | policy | registered draws with a constant level | withheld | what moves |
| --- | --- | --- | --- | --- |
| `longitudinal-repeated-sdr` | gated | 29, 25, 26, 26, 23 and 25 of 1,000 in its robustness (three), correction, rule and history streams, 56 of 2,000 in `small_sample_calibration` (refit) | 1, 6, 3, 3, 12, 14 and 27 draws, a mean at visit 3 each time (in the last stream also a contrast at the largest share, .119) | labels, and one reader (section 4). No number |
| `longitudinal-repeated-outcome` | gated | primary 2 of 2,400; properties 28 to 59 of 1,200 to 2,000 (refit) | none | the rule mean and its contrast are wider on those draws, by 15% at most. The mean standard error of a cell moves by .2% at most. The robustness and necessity cells gate on bias. `small_sample_calibration` is reported, not gated. The gated calibration streams have none in 16,000 draws |
| `canonical-ltmle-survival-crossfit` | gated | primary 2 of 1,600; rate stream at n = 1,000: 3 of 800 (refit) | none; largest $s_2$ .065 | 8% wider at most on 5 draws. The primary `se_ratio` moves in the fifth decimal ([rev 5 count](evidence/wide.py)) |
| `canonical-ltmle-competing-crossfit` | gated | primary 2 of 1,600; robustness 3 of 2,400; null 9 of 1,600 (refit) | none | 6% wider at most. A rejection in the null cell can only be lost |
| `canonical-ltmle-survival` | reporting | primary 4 of 1,600; rate stream at n = 1,000: 3 of 800 (refit) | none | 13% wider at most |
| `longitudinal-sdr` | reporting | survival primary 2 of 1,000; competing-risk calibration 91 of 4,000 (refit) | 2 and 25 draws, mean and contrast | labels, and one reader (section 4). The calibration rows read the plug-in |
| `canonical-ltmle-competing` | gated | less than 1 expected of 1,600 | none | as its cross-fitted twin |
| `learned-regimen-ltmle-three-node` | gated | 2 expected of 7,200 | the build refits | the rows read the plug-in. For the direct reader see section 4 |
| `few-cluster-longitudinal-designs` | reporting | section 3 | section 3 | floors |
| `few-cluster-floor-cross-fitted-ltmle`, `few-cluster-arm-means-cross-fitted-ltmle`, `few-cluster-cross-fitted-ltmle`, `clustered-cross-fitted-ltmle` | reporting | up to 5 expected of 1,000 for the rule mean of the primary cell | the build refits | the property cells read only "always" and "never", which are static |

The other longitudinal registrations have less than .5 expected draws in every fit set (section 5).

Draws counted by the first build, for one visit or before the shares, differ from these: rev 5 withheld every constant level.

## 3. The few-cluster floors

The study counts a withheld interval as a miss, and its floors ship in `LONGITUDINAL_ESTIMAND_FLOORS`. [floors_replay.py](probes/rev6/floors_replay.py) drew its property draws again on the 24 designs with two or three visits, for both fit families: 25 draws for each size law and mechanism, at the shipped floors of the rule and stochastic kinds and at 10, 15, 20 and 30 clusters, under a time limit. The table gives the largest share, over the cells of a kind, of draws whose interval the rule newly withholds. Shares up to .05 are left out. With 25 draws a share of .08 is two draws, so the table finds the entries to look at and does not set them.

| design | family | kind, shipped floor | newly withheld |
| --- | --- | --- | --- |
| `k2_l2_none_survival` | cross-fitted | rule mean and contrast, 7 | .16 at 7, 0 at 10 |
| | in sample | rule mean and contrast, 7 | .12 at 7, 0 at 10 |
| `k2_l2_censored_survival` | cross-fitted | rule mean 7, contrast 8 | .16 at 7, .17 at 8, 0 at 10 |
| | in sample | rule mean and contrast, 7 | .11 at 7, 0 at 10 |
| `k2_l3_none_survival` | cross-fitted | rule contrast, 17 | .09 at 17 |
| | in sample | rule contrast 17, mean 20 | .09 at 17, .08 at 20, 0 at 30 |
| `k2_l2_none_competing` | cross-fitted | rule contrast, 11 | .05 at 11, 0 at 12 |
| `k3_l2_censored_end` | cross-fitted | rule contrast, 9 | .16 at 9, 0 at 10 |
| `k3_l2_none_survival` | cross-fitted | rule mean and contrast, 10 | .33 at 10, .14 at 15 |
| | in sample | rule contrast, 9 | .29 at 9, .10 at 10, .05 at 15, 0 at 20 |
| `k3_l2_censored_survival` | in sample | rule contrast, 18 | .10 at 18, .04 at 20, 0 at 30 |
| `k3_l2_censored_competing` | in sample | rule contrast, 14 | .43 at 15, 0 at 20 |
| `k3_l3_none_survival` | cross-fitted, in sample | rule mean, 30 | .59 and .21 at 30 |
| `k3_l3_censored_end` | cross-fitted | rule mean, 30 | .16 at 30 |
| `k3_l3_none_end` | cross-fitted, in sample | rule mean, 20 and 39 | .16 at 20, .08 at 30; .08 at 39 |

So about 20 of the 448 entries may rise, all for a dynamic rule. The stochastic kinds lose at most .02 at any count read. The run stopped before the rule floors of six cross-fitted designs (`k2_l3_censored_survival`, `k2_l3_censored_competing`, `k3_l2_censored_survival`, `k3_l2_none_competing`, `k3_l2_censored_competing`, and the contrast of `k2_l3_none_competing`) and of `k3_l2_none_competing` in sample. The build reads those, and it sets the raises by the procedure of plan section 5.

**Is the rule right to withhold there?** [floors_cover.py](probes/rev6/floors_cover.py) reads today's interval on those draws, cross-fitted with the known mechanism. "Unflagged" draws have no constant level.

| design, clusters | estimate at the last visit | withheld | labelled | unflagged |
| --- | --- | --- | --- | --- |
| `k2_l2_none_survival`, 8 | mean | .868 (38) | .949 (99) | .937 (762) |
| | contrast | .950 (40) | .967 (91) | .947 (749) |
| `k3_l2_none_survival`, 15 | mean | .909 (22) | .936 (109) | .932 (457) |
| | contrast | .955 (22) | .945 (109) | .950 (457) |
| `k3_l3_none_survival`, 30 | mean | .846 (91) | .839 (56) | .955 (245) |
| | contrast | .902 (92) | .891 (55) | .914 (245) |

The means that the rule withholds cover less than the others in all three designs. For the contrasts the difference is within noise, so there the rule costs intervals that cover.

## 4. Readers that ask for the interval directly

| reader | draws it meets | change |
| --- | --- | --- |
| `sdr_repeated_properties.py:731`, the control `uncorrected` of `correction_necessity` | 3 of 1,000 | read `reported_inference(result[estimand])[0]` |
| `canonical_longitudinal_sdr.py:630`, `:642` | draws 436 and 574 of the survival primary, by the share | read `reported_inference` for the three numbers |
| `ltmle_repeated_properties.py:986`, `ltmle_survival_properties.py:356`, `ltmle_survival_crossfit_properties.py:449`, `ltmle_competing_properties.py:372` | none withheld in any registered draw | none |
| `_learned_regimen_k3_law.py:876`, `:929` | less than 2 expected of 7,200, with levels of about 8 units, which the supplement serves | the build refits those draws. If one is withheld, the same change |

Both changed reads return the committed number bit for bit when the interval is shown, and the retained plug-in when it is not. No gate, threshold, seed or count changes.

## 5. Every registration

| class | why it is not affected | registrations |
| --- | --- | --- |
| longitudinal fits, screened (66) | the expected number of constant levels and constant regimens in each fit set, from its own draws. Those above .5 are in section 2. `few-cluster` studies in section 3 | `band-t-reference-stochastic`, `boundary-node-ltmle`, `canonical-categorical-ltmle`, `canonical-categorical-ltmle-crossfit`, `canonical-ltmle`, `canonical-ltmle-competing`, `canonical-ltmle-competing-crossfit`, `canonical-ltmle-crossfit`, `canonical-ltmle-survival`, `canonical-ltmle-survival-crossfit`, `categorical-incremental`, `clustered-cross-fitted-ltmle`, `cross-fitted-longitudinal-msm`, `cumulative-bound-omission`, `cumulative-bound-rate`, `deep-ltmle-stack`, `eliminated-competing-events`, `few-cluster-arm-means-cross-fitted-ltmle`, `few-cluster-cross-fitted-ltmle`, `few-cluster-floor-cross-fitted-ltmle`, `few-cluster-longitudinal-designs`, `few-cluster-longitudinal-msm`, `full-refit-bootstrap-and-derived-contrasts`, `in-sample-design-width-longitudinal`, `inverse-weight-calibration-longitudinal`, `isotonic-binding`, `known-node-mechanisms`, `learned-regimen-ltmle`, `learned-regimen-ltmle-three-node`, `learned-regimen-ltmle-three-node-adaptive`, `learner-assessment-longitudinal`, `long-horizon-categorical-ltmle`, `long-horizon-ltmle`, `long-horizon-sdr`, `longitudinal-calibration`, `longitudinal-incremental`, `longitudinal-incremental-dropout`, `longitudinal-msm`, `longitudinal-mtp`, `longitudinal-repeated-crossfit`, `longitudinal-repeated-ipsi`, `longitudinal-repeated-outcome`, `longitudinal-repeated-sdr`, `longitudinal-sdr`, `mtp-boundaries`, `mtp-policy-variance`, `mtp-pricing`, `mtp-pricing-censored`, `mtp-tuning`, `mtp-tuning-extensions`, `option-markov-order`, `option-ratio-trim`, `option-stopping-ltmle`, `parametric-gformula`, `point-treatment-survival`, `point-treatment-survival-crossfit`, `point-treatment-survival-policies`, `refuter-calibration-longitudinal`, `replicate-weight-ltmle`, `riesz-regimen`, `separable-effects`, `sequential-baselines`, `stochastic-categorical-ltmle`, `vector-mtp`, `weighted-ltmle`, `weighted-ltmle-crossfit` |
| point treatment, screened (59) | the expected number of constant arms, and of arm-by-column cells that an estimate reads. A whole arm is constant in less than .001 expected draws, except in the sparse yes/no laws of `outcome-floor-targeting` (1.6 of 4,000), `asymmetric-wald` (1.7 of 4,000) and `small-sample-wald` (.4 of 4,000), where main already withholds. Constant cells occur in `learned-rule-strata`, `fold-evaluated-strata` (yes/no, withheld on main), `projection-thin-cells` and `working-model-few-events` (X343's rule, unchanged) | `adaptive-iptw`, `adaptive-iptw-pairing`, `adaptive-iptw-regime-missing-crossfit`, `adaptive-iptw-repeats`, `adaptive-tmle-selective`, `adaptive-tmle-trial`, `asymmetric-wald`, `canonical-cvtmle`, `canonical-stratified-msm-identity`, `canonical-stratified-tmle`, `canonical-tmle`, `cde-tmle`, `clustered-arm-reference`, `ep-outcome-types`, `few-cluster-point-estimands`, `fold-evaluated-cvtmle`, `fold-evaluated-strata`, `fold-targeted-cvtmle`, `inverse-weight-calibration-families`, `known-score-att`, `learned-rule-fold-covariance`, `learned-rule-intermediate`, `learned-rule-optimal-compositions`, `learned-rule-optimal-regret`, `learned-rule-ovb-limits`, `learned-rule-strata`, `learned-weighted-tmle`, `learner-assessment-families`, `learner-assessment-point`, `learner-assessment-reassignment`, `mar-attributable-tmle`, `mar-natural-course-tmle`, `mar-tmle`, `marginal-bound-limit-coverage`, `mediation-incremental`, `mediation-incremental-slow-g`, `mediation-static`, `missingness-tilt-inference`, `omitted-variable-bound-plugin-se`, `omitted-variable-bound-se`, `option-stopping-point`, `outcome-floor-targeting`, `ovb-limit-default-level`, `ovb-limit-plain`, `point-msm`, `projection-evidence`, `projection-thin-cells`, `refuter-calibration-point`, `refuter-sampled`, `repeated-crossfit-tmle`, `replicate-thin-projections`, `replicate-weight-tmle`, `score-assessment`, `score-assessment-compositions`, `small-sample-wald`, `stacked-mar-arm-indexed-cvtmle`, `stacked-mar-natural-course-cvtmle`, `targeting-curves`, `working-model-few-events` |
| point treatment, yes/no outcome (82) | main runs the arm check for every arm mean, contrast and ratio of a yes/no outcome, and this row leaves its answer alone. None reports an estimate that the row adds (`att`, `atc`, a direct effect, `AdaptiveIPTW`, mediation, ATMLE, `assess_score`, a targeting curve): those that do are in the class above | `band-t-reference`, `band-t-reference-held-out`, `blip-projection`, `blip-projection-ladder`, `calibration-slope-warning`, `canonical-ctmle-oat`, `canonical-ctmle-selector`, `canonical-ctmle-sequences`, `canonical-drtmle`, `canonical-multi-arm-ctmle-oat`, `canonical-multi-arm-ctmle-selector`, `canonical-multi-arm-drtmle`, `canonical-multi-arm-tmle`, `canonical-stratified-drtmle`, `canonical-stratified-incremental-msm`, `case-control-known-prevalence`, `case-control-known-prevalence-small`, `clustered-few-cluster-tmle`, `clustered-in-sample-tmle`, `clustered-site-composition`, `clustered-tmle`, `clustered-unequal-cvtmle`, `composite-missing-drtmle`, `composite-tmle-targets`, `conditional-projection`, `ctmle-derivative`, `ctmle-oat-per-arm`, `ctmle-oat-per-arm-parametric`, `ctmle-oat-per-arm-parametric-crossfit`, `ctmle-oat-per-arm-parametric-extensions`, `ctmle-oat-per-arm-strata-missing`, `default-simultaneous-bands`, `deterministic-regimes`, `drtmle-foldwise`, `drtmle-foldwise-n1500`, `drtmle-one-wrong`, `ep-assessment`, `ep-cate`, `ep-crr`, `evalue-limit-coverage`, `few-cluster-adaptive-learners`, `few-cluster-arm-means`, `few-cluster-floor-stacked`, `few-cluster-floor-tmle`, `few-cluster-fold-variance`, `in-sample-design-width`, `in-sample-design-width-clusters`, `in-sample-design-width-events`, `incremental-interventions`, `inverse-weight-calibration`, `known-mechanism-sample-weights`, `known-treatment-mechanism`, `known-treatment-mechanism-drtmle`, `learned-rule-arms`, `learned-rule-compositions`, `learned-rule-contrast`, `learned-rule-contrast-comparators`, `learned-rule-cvtmle`, `learned-rule-cvtmle-boundary`, `learned-rule-ep`, `learned-rule-ep-declared`, `learned-rule-in-sample`, `learned-rule-learners`, `learned-rule-optimal-value`, `learned-rule-split-mean`, `learned-rule-stacked`, `mar-drtmle`, `multi-arm-drtmle-foldwise`, `multi-arm-mar-drtmle`, `option-outcome-by-arm`, `option-patience`, `option-treatment-adjustment`, `ovb-limit-coverage`, `projection-compositions`, `projection-methods`, `riesz-direct`, `riesz-point`, `riesz-weak-overlap`, `stochastic-regimes`, `stratified-drtmle-foldwise`, `variable-importance`, `weighted-tmle` |
| continuous dose (12) | no arms. Its outcome model pools the doses | `dose-response`, `dose-response-near-floor`, `dose-response-npcausal`, `learner-assessment-dose`, `mtp-density-tails`, `point-mtp-tuning`, `point-shift-learned-density`, `policy-point-mtp`, `refuter-calibration-band`, `shift-policies`, `two-phase-tmle`, `two-phase-tmle-small` |
| time to event outside the longitudinal recursion (17) | no code of section 3 of the plan is on the route | `calibration-columns`, `continuous-survival-bootstrap`, `continuous-survival-bootstrap-cross-fitted`, `continuous-survival-causes`, `continuous-survival-early-interval`, `continuous-survival-functionals`, `continuous-survival-variance`, `continuous-time-longitudinal`, `continuous-time-survival`, `point-survival-curve`, `point-survival-curve-crossfit`, `refuter-calibration-continuous-survival`, `survival-calibration-continuous`, `survival-calibration-local`, `survival-ctmle`, `survival-dr-tmle`, `survival-node-bounds` |
| hazard (7) | excluded by the plan's scope | `hazard-msm`, `hazard-mtp`, `hazard-multinode`, `hazard-time-varying`, `hazard-time-varying-multinode`, `option-ratio-trim-hazard`, `point-survival-hazard` |
| structural nested means (5) | X327's | `snmm-clustered-thin`, `snmm-few-rows`, `snmm-near-floor`, `structural-nested-mean`, `structural-nested-mean-repeated` |
