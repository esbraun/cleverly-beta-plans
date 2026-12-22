# X221 plan, Part B: end-of-study rows

Rev 2, 2026-12-22

Code read at cleverly-tmle `bd9cb302`. [plan.md](plan.md) section 2 is the rule and stays as it is.
This page holds what Part B adds: the inventory's result and the cases that rule left open.

## 1. Inventory

Every primary scenario and calibration cell of the 43 studies that the 98 undeclared regimen rows cite
was mapped to the row its fit reaches, and each plan was read by `plan_descriptors`. 91 rows declare
their targets. The seven `G42.*` rows stay undeclared (section 3).

"All" below means each study plan's level and its difference from the reference, at the last visit.
Tuples are plans that change by node.

The six rows of `POLICY_CELLS` also declare the level of mtp and the difference mtp vs natural with the
interval kind `policy` (case 10).

| rows | targets (Wald unless named) |
| --- | --- |
| G01 | all of 0, 1, rule; risk and odds ratio 1 vs 0; percentile level of 1 and difference 1 vs 0 |
| G02, G03, G04, G05.cross_fitted, G07, G23.* | all of 0, 1, rule |
| G44.law_d.* | all of 0, 1, rule; risk ratio 1 vs 0 |
| G05.in_sample | percentile level of 1 (its difference cell is red) |
| G06, G21, G44.law_c, G57, G67.linearized_in_sample_brr | all of 0, 1 |
| G25, G26.*, G55.*.end_of_study, G64, G67 (the other three) | difference 1 vs 0 |
| G08.in_sample | all of 1 (reference), 0, 2, rule, (0, 2), stochastic, (0, stochastic) |
| G08.cross_fitted | the same static and rule targets; of the policies, only the difference stochastic vs 1 |
| G10.continuous, G10.continuous_cross_fitted, G10.categorical, G24.mtp.in_sample | all of natural, mtp, (natural, mtp) |
| G10.continuous_atoms, G24.mtp.in_sample_atoms | all of natural, (natural, mtp) |
| G10.rr_tilt | all of natural, rr0.25 |
| G24.mtp.cross_fitted, G35.classifier, G36.density | difference mtp vs natural |
| G24.policy.in_sample | all of 1 (reference), stochastic, (0, stochastic) |
| G24.policy.cross_fitted | difference stochastic vs 1 |
| G28.d2.* | levels of 0, (1, 2), rule, (1, stochastic); difference (1, 2) vs 0 |
| G28.g.* | levels of 0, 1, rule; difference 1 vs 0 |
| G29.g1 | levels of 0, 1, rule, x2; difference 1 vs 0 |
| G29.g2_g5 | levels of 0, 1, rule, stochastic, x2; difference 1 vs 0 |
| G29.g4 | levels of mtp, dose, dose_rule; difference mtp vs natural |
| G33.cross_fitted | all of natural, x0.5, x2; levels of (x2, x0.5, x1.5) and (x2, x2, 1) |
| G34.in_sample, G34.cross_fitted, G44.law_i | all of natural, x0.5, x2 |
| G33.in_sample, G33.two_nodes | difference x2 vs natural |
| G33.known, G34.clustered | level of x2 |
| G34.weighted | difference x0.5 vs natural |
| G35.density, G36.classifier, G39.*.tau2, G39.*.tau3, G39.*.tau5 | all of natural, mtp |
| G39.*.tau3_cross_fitted, `_censored`, `_revenue`, G40.* | level of mtp |
| G41.* | level of the tuned plan (section 2) |
| G43.* | all of natural, x2,0.5, x0.5,2 |
| G46.* | the gated rows of `tests/long_horizon_design.GATED_ROWS` and the gated calibration cells, each with its own interval kind |
| G46.*.categorical_k5_learned | none (section 2, case 7) |
| G47, G47.three_node | level of the learned regimen |
| G56.* | point level of 1 |
| RZ04, RZ05 | levels of 1 and rule, difference 1 vs 0; level of 0 where the primary scored it, else its point |

The artifacts win over this table, through the inventory test. Differences are listed in the
implementation review.

## 2. Cases the rule left open

1. **Learned regimens.** Part A gave them a descriptor that matches nothing. G47 measured exactly that
   target, the value of the fit's own fold rules, and its key holds no other regimen. New descriptor
   `learned`, read from the regimen's own marker. Leaving it out would call a measured target unmeasured.
2. **Tuned and fitted caps (G41).** Two parameters exist and are named apart in the report: the value
   at the population tuner and the fold average. New node descriptors `tuned`, `tuned_fold_average` and
   `fitted_fold_average`, from `Plan.tuning` and `Plan.fold_average`. They are classes, as `mtp` is, and
   each row's limit names only the tuners its own cells fitted. A cross-fitted row
   declares the fold average only where a cell scored it, so it is experimental on
   `G41.ltmle_cross_fitted_classifier`. A difference from the natural course was never scored.
   The tuners have different influence functions, so the class `tuned` must not carry one to another. The
   policy-map check reads a tuned node's declared policy (`NodeTuning.policy`, a `Shift`) in place of the
   resolved cap, and a new condition allows the regression only where a cell fitted it: the population target
   on `G41.ltmle` and `G41.ltmle_atoms`, the fold average on `G41.ltmle_cross_fitted`. The first two read
   experimental before this change although their cells pass (`population_quantile_regression_tau2`,
   `population_regression_atoms`), so their label is corrected upwards. It is the only such change.
3. **Risk-ratio tilts.** `rr0.25`, from `RiskRatioTilt.delta`. It is a number, so it must equal the
   scored one, as an odds factor must. A tilt inside a `JointPolicy` still matches nothing.
4. **Fixed doses at a continuous node (g-formula only).** `dose` for one number, `dose_rule` for a rule.
   They are classes with a limit that names the member studied. Doses carry units, so equality of the
   number across data sets would mean nothing. Doses that differ by node read as a tuple of `dose`
   words that no row declares, because no study changed the dose over time.
5. **Rules on simulated histories (the parametric g-formula).** A callable node is `rule` (or
   `dose_rule`) whatever it assigns on the observed rows, because the simulated histories may differ.
   The estimator class says so (`_simulated_rules`); `reported_targets` takes it from the config's estimator.
6. **Interval kinds.** The `__bca` primaries score `bca`. In the three long-horizon studies most truth
   rows report and do not gate, so only the design's gated rows count. A quantity gated by BCa alone
   gets an experimental Wald record and keeps a supported BCa record. `mtp-policy-variance` rows marked
   `reported` do not count.
7. **`G46.tmle.categorical_k5_learned` and `G46.sdr.sdr_categorical_k5_learned`.** Their one cited
   cell, `third_arm__k5__binary_complement`, is the family's *control*: its bias is 0.0051 and 0.0139
   and it fails bias equivalence, as designed. No positive cell reaches these rows. They declare `()`, and
   the limit says so.
8. **Red cells.** Part A's rule: a red target counts only when the row states the shortfall.
   `G10.categorical` states none, so it gains the limit (efficiency ratios 1.120 and 1.098; coverage 0.943 and
   SE ratio 0.980 pass). The percentile difference of `G05.in_sample` (coverage 0.924) and both percentile
   cells of `G02` (SE ratio 1.27 and 1.23; the row licenses no bootstrap) are not declared.
   The other red targets stay, because their rows state the reading: `G03` and `G04` static, `G24.mtp.in_sample`
   p4_sdr, `G29.g1` treat_all, the price_down difference of `G39.*.tau5`, and `G40.tau2` and `G40.tau3`, where the
   red cell is the only evidence for the declared level.
9. **Bands.** A band needs every member supported. That would turn off bands whose own gated cell passed:
   the six regimens of `G23.cross_fitted` (one plan, (1, 0), has no cell alone) and the five-node
   bands of `G46.tmle.binary_k5` and `categorical_k5` (some members gate by BCa only). New field
   `SupportRow.measured_bands`: the exact set of targets a passing band cell scored. A band whose targets
   equal such a set reads its members' records from before the target check. Any other band keeps the
   Part A rule. A member's own label never reads it: a joint band is no evidence for one member.
   A set holds levels and differences and is compared after equal descriptors collapse. `band_support` gets
   the members' targets from both call sites. The other licensed bands scored only declared targets. The
   nine-tilt band of `G33.cross_fitted` is experimental through `tilt_ratio` already, so it gets no set.
10. **The policy-weighted interval.** `variance="policy_weighted"` reports another variance, and its gated cells
   scored one level and one difference per row. New interval kind `policy`, sent for every estimate that the
   option changes. The natural level keeps `wald`, because the option leaves its variance alone.
11. **Paired differences of G46.** `coin vs coinlast`, `mix vs mixlast` and `taper vs mix` were computed with
   `result.contrast`, which these rows do not license. They are declared, and the limit says that a fit reaches
   them with `reference=`.

## 3. Out of scope

`G42.*` (structural nested means) goes through its own engine, whose regimen means are linear in the
fitted blips. What a coefficient cell says about such a mean is a different question, so a new row takes
it. `UNDECLARED` in the inventory test becomes that list, and the test names the row.

No study, estimate, standard error or interval changes. Case 2 names the only label that rises.

## 4. Tests

- The inventory test covers all 41 studies of the declaring rows in both directions. Plans are resolved per study
  cell, and a label that two cases read differently fails. Cells of families outside
  `CALIBRATION_FAMILIES` that carry a declaration are named in `CELLS`.
- `test_measured_targets.py`: study fits of G05.in_sample, G08.cross_fitted, G24.policy.cross_fitted, G25,
  G29.g1, G29.g4, G33.cross_fitted, G34.weighted, G41.ltmle, G47, G56.ltmle.in_sample and both learned G46 rows,
  each with its supported names; G01, G10.continuous, G23.in_sample, G44.law_c and G39.ltmle.tau2 as controls that
  keep every label. Slow fits go to a smaller sample where the key allows it.
- Descriptors: one case per new word, a tilt of 0.5 against 0.25, the fold average against the population
  target, and a g-formula rule that assigns 1 to every observed row.
- Bands: the studied set keeps its band, and a subset holding (1, 0) loses it.
- Mutations that must fail: fold average read as `tuned`; a simulated rule read as its code; the band
  exemption applied to any set; the band exemption applied to a member; a reporting long-horizon row
  counted as gated; a policy-weighted interval read as Wald; a BCa target read as Wald; `rr0.25` without its
  number; `learned` returned to `unrecognized`; the regression cap allowed on every tuned row. The rule is probed
  through its difference from 0 on G29.g1, and the fold average on `G41.ltmle_cross_fitted_classifier`.

## 5. Docs

`longitudinal-tmle.md` ("Which estimates a support row covers"), `reading-output.md` and every page
`tests.docs_impact` lists. The sentences that say end-of-study fits are not checked by target go.
The G46 limit "a fit on another quantity reads as this row" becomes false and changes.
`ratio()` on `G02`, `G55.*.end_of_study`, `RZ04` and `RZ05` becomes experimental, since only `G01` and `G44.law_d.*` have a
ratio cell. The docs name that, and the sentence on `contrast` is corrected.
