# X45 mutation controls

Method: copy the source outside the repo (`/home/claude/mutwork/backup`), record sha256, apply one
string replacement, run the named witness with `pytest -x`, restore, and assert the hash is
unchanged (`/home/claude/mutwork/mutate.py`). One probe at a time. All mutations hit
`src/cleverly/longitudinal/gformula.py`. Verdict KILLED means the witness failed.

Deviations from the R2.5 list:
- "pathwise derivative through the inverse CDF added to the score term" has no production code to
  mutate (the engine takes no such term). M07 doubles the pathwise outcome derivative instead.
- "use the exact Phi_i in the curve" cannot run in production. M04 averages the stream-0 and
  stream-1 unit means in the curve, which shrinks the Monte Carlo term, and W4 kills it.
- M10 and M17, M18 first SURVIVED (rows 1 of each below, from the first pass). The cluster Monte
  Carlo share, the within-node order and the observed node-1 covariates had no witness. The
  second pass adds `TestClusterMonteCarloShare` and `TestOrderAndNodeOne` (law O) and kills them.
- R2.5 rows with no row above, now recorded (review S5):
  - "covariates simulated in the wrong order (fit order kept)" is M20 below. It is killed by
    `TestOrderAndNodeOne`. M17 reverses the order in fit and draw together, which is the other
    R2.5 row ("within-node order swapped in fit and draw").
  - "simulated censoring" has no row. The estimator has no code path that simulates censoring,
    because the plan intervenes on it, so there is nothing to mutate. A censoring model is fitted
    for the diagnostics only, and `TestExactLaws` (censored law) would fail if the simulated
    paths dropped units.
  - Binary and categorical draws share one score line (`FittedModel.draw_score`), so M01 and M02
    cover both. The natural-treatment draws of an MTP node and of a tilt node go through the same
    line, and the tilt has its own mutation (M12, M28).
- The rows M20 to M30 run on a copy of the tree (`/home/claude/mutwork/tree`), one replacement at a
  time, with a sha256-verified restore (`/home/claude/mutwork/run_x45r.py`), so a concurrent run in
  the working tree never reads a mutated file.
- The W3a mutations of the score term (M01, M02) are killed by W3b because the exact hook bypasses
  the production score. W3a kills the projection and weight mutations (M03a, M08, M09).

| mutation | witness run | verdict | first failing test |
| --- | --- | --- | --- |
| M01 drop the binary draw score | tests/unit/test_parametric_gformula.py::TestProductionLawB::test_w3b_the_production_derivatives_are_the_exact_ones | KILLED | tests/unit/test_parametric_gformula.py::TestProductionLawB::test_w3b_the_production_derivatives_are_the_exact_ones[2] |
| M02 flip the sign of the binary draw score | tests/unit/test_parametric_gformula.py::TestProductionLawB::test_w3b_the_production_derivatives_are_the_exact_ones | KILLED | tests/unit/test_parametric_gformula.py::TestProductionLawB::test_w3b_the_production_derivatives_are_the_exact_ones[2] |
| M03a drop the Gaussian variance equation from the curve | tests/unit/test_parametric_gformula.py::TestGenericGateauxCurves | KILLED | tests/unit/test_parametric_gformula.py::TestGenericGateauxCurves::test_law_r[False-static] |
| M03b drop the Gaussian variance score from the derivative | tests/unit/test_parametric_gformula.py::TestProductionLawR | KILLED | tests/unit/test_parametric_gformula.py::TestProductionLawR::test_the_production_terms_are_the_exact_terms |
| M04 curve uses the average of two unit means (halves the Monte Carlo term) | tests/unit/test_parametric_gformula.py::TestProductionLawB::test_w4_the_simulation_variance_term | KILLED | tests/unit/test_parametric_gformula.py::TestProductionLawB::test_w4_the_simulation_variance_term[1] |
| M05 baseline includes the copy's own f | tests/unit/test_parametric_gformula.py::TestProductionLawB::test_w3b_the_production_derivatives_are_the_exact_ones | KILLED | tests/unit/test_parametric_gformula.py::TestProductionLawB::test_w3b_the_production_derivatives_are_the_exact_ones[2] |
| M06 Gaussian score without 1/sigma2 | tests/unit/test_parametric_gformula.py::TestProductionLawR | KILLED | tests/unit/test_parametric_gformula.py::TestProductionLawR::test_the_production_terms_are_the_exact_terms |
| M07 pathwise outcome derivative counted twice | tests/unit/test_parametric_gformula.py::TestProductionLawB::test_w3b_the_production_derivatives_are_the_exact_ones | KILLED | tests/unit/test_parametric_gformula.py::TestProductionLawB::test_w3b_the_production_derivatives_are_the_exact_ones[2] |
| M08 weights dropped from one model's score | tests/unit/test_parametric_gformula.py::TestExactTermsLawB | KILLED | tests/unit/test_parametric_gformula.py::TestExactTermsLawB::test_the_curve_is_the_gateaux_derivative[False-never] |
| M09a weights dropped from the outer mean (estimate) | tests/unit/test_parametric_gformula.py::TestExactTermsLawB | KILLED | tests/unit/test_parametric_gformula.py::TestExactTermsLawB::test_the_curve_is_the_gateaux_derivative[True-never] |
| M09b weights dropped from the outer factor of the curve | tests/unit/test_parametric_gformula.py::TestExactTermsLawB | KILLED | tests/unit/test_parametric_gformula.py::TestExactTermsLawB::test_the_curve_is_the_gateaux_derivative[True-never] |
| M10 unit sums instead of cluster sums in the Monte Carlo share | tests/unit/test_parametric_gformula.py::TestExactTermsClusterLawB | SURVIVED |  |
| M11 survival factor (1 - sum of hazards) drops the competing cause | tests/unit/test_parametric_gformula.py::TestExactLaws::test_w1_the_simulated_estimate_is_the_g_formula | KILLED | tests/unit/test_parametric_gformula.py::TestExactLaws::test_w1_the_simulated_estimate_is_the_g_formula[competing] |
| M12 tilt score ignores the tilt (score of g) | tests/unit/test_parametric_gformula.py::TestOddsTilt | KILLED | tests/unit/test_parametric_gformula.py::TestOddsTilt::test_the_production_terms_are_the_exact_terms |
| M13 covariate models fitted past the event | tests/unit/test_parametric_gformula.py::TestExactLaws::test_w1_the_simulated_estimate_is_the_g_formula tests/unit/test_parametric_gformula.py::TestSurvivalAndCompetingRisks | KILLED | tests/unit/test_parametric_gformula.py::TestExactLaws::test_w1_the_simulated_estimate_is_the_g_formula[survival] |
| M14 covariate models fitted on censored rows | tests/unit/test_parametric_gformula.py::TestExactLaws::test_w1_the_simulated_estimate_is_the_g_formula tests/unit/test_parametric_gformula.py::TestProductionLawB | KILLED | tests/unit/test_parametric_gformula.py::TestExactLaws::test_w1_the_simulated_estimate_is_the_g_formula[binary] |
| M15 MTP node 1 draws the natural dose from a marginal | tests/unit/test_parametric_gformula.py::TestModifiedTreatmentPolicy | KILLED | tests/unit/test_parametric_gformula.py::TestModifiedTreatmentPolicy::test_the_production_terms_are_the_exact_terms |
| M16 per-regimen streams (no common random numbers) | tests/unit/test_parametric_gformula.py::TestProductionLawB | KILLED | tests/unit/test_parametric_gformula.py::TestProductionLawB::test_w6_common_random_numbers_shrink_the_simulation_part_of_a_contrast |
| M17 within-node order reversed in fit and draw | tests/unit/test_parametric_gformula.py::TestProductionLawR tests/unit/test_parametric_gformula.py::TestGenericGateauxCurves | SURVIVED |  |
| M18 node-1 covariates taken from another unit | tests/unit/test_parametric_gformula.py::TestProductionLawR tests/unit/test_parametric_gformula.py::TestGenericGateauxCurves | SURVIVED |  |
| M19 rule read on the observed covariates | tests/unit/test_parametric_gformula.py::TestExactLaws::test_w1_the_simulated_estimate_is_the_g_formula tests/unit/test_parametric_gformula.py::TestProductionLawB | KILLED | tests/unit/test_parametric_gformula.py::TestExactLaws::test_w1_the_simulated_estimate_is_the_g_formula[binary] |
| M10 unit sums instead of cluster sums in the Monte Carlo share | tests/unit/test_parametric_gformula.py::TestClusterMonteCarloShare | KILLED | tests/unit/test_parametric_gformula.py::TestClusterMonteCarloShare::test_the_share_reads_the_cluster_sums |
| M17 within-node order reversed in fit and draw | tests/unit/test_parametric_gformula.py::TestOrderAndNodeOne | KILLED | tests/unit/test_parametric_gformula.py::TestOrderAndNodeOne::test_the_production_terms_are_the_exact_terms |
| M18 node-1 covariates taken from another unit | tests/unit/test_parametric_gformula.py::TestOrderAndNodeOne | KILLED | tests/unit/test_parametric_gformula.py::TestOrderAndNodeOne::test_the_production_terms_are_the_exact_terms |
| M20 simulation order reversed within a node (fit order kept) | tests/unit/test_parametric_gformula.py::TestOrderAndNodeOne | KILLED | tests/unit/test_parametric_gformula.py::TestOrderAndNodeOne::test_the_production_terms_are_the_exact_terms |
| M21 contrast share ignores the reference copies (`FitSimulation.contrast_variance` from the regimen's own copies) | tests/unit/test_parametric_gformula.py::TestShareAgainstTheSeeds tests/unit/test_parametric_gformula.py::TestExactLaws | KILLED | tests/unit/test_parametric_gformula.py::TestExactLaws::test_w1_the_simulated_estimate_is_the_g_formula[competing] |
| M21b the same, with the share test alone (first pass: the two-regimen version of the test) | tests/unit/test_parametric_gformula.py::TestShareAgainstTheSeeds | SURVIVED | the variance ratio of 1.4 in the contrast was inside the 4 SE band |
| M21b the same, after the test gains the "respond" regimen, whose contrast with "always" has a simulation variance about 4000 times below a level | tests/unit/test_parametric_gformula.py::TestShareAgainstTheSeeds | KILLED | tests/unit/test_parametric_gformula.py::TestShareAgainstTheSeeds::test_the_simulation_variance_is_the_one_the_seeds_show |
| M22 Gaussian covariate draw uses sigma2 as the SD | tests/unit/test_parametric_gformula.py::TestProductionLawR | KILLED | tests/unit/test_parametric_gformula.py::TestProductionLawR::test_the_production_terms_are_the_exact_terms |
| M23 categorical covariate written as one ordinal code | tests/unit/test_parametric_gformula.py::TestProductionLawR | KILLED | tests/unit/test_parametric_gformula.py::TestProductionLawR::test_the_production_terms_are_the_exact_terms |
| M24 sign of the survival tail term flipped | tests/unit/test_parametric_gformula.py::TestSurvivalAndCompetingRisks | KILLED | tests/unit/test_parametric_gformula.py::TestSurvivalAndCompetingRisks::test_the_production_terms_are_the_exact_terms[1] |
| M25 off-support share unweighted (first pass: panel with unit weights) | tests/unit/test_parametric_gformula.py::TestFixedDose | SURVIVED | the law F panel had no weights, so the weighted and unweighted shares are equal |
| M25 the same, after `test_the_support_shares_are_weighted` | tests/unit/test_parametric_gformula.py::TestFixedDose | KILLED | tests/unit/test_parametric_gformula.py::TestFixedDose::test_the_support_shares_are_weighted |
| M26 support window uses sigma2 as the SD (first pass: dose SD near 1) | tests/unit/test_parametric_gformula.py::TestFixedDose | SURVIVED | review S3: sigma was near 1, so sigma2 and sigma gave the same window |
| M26 the same, after the dose equations take SD 0.6 and the test recomputes the shares by least squares | tests/unit/test_parametric_gformula.py::TestFixedDose | KILLED | tests/unit/test_parametric_gformula.py::TestFixedDose::test_the_simulated_estimate_and_the_support_diagnostic |
| M27 a declared mechanism is ignored (the treatment model is fitted and drawn, B1) | tests/unit/test_parametric_gformula.py::TestDeclaredNaturalTreatment | KILLED | tests/unit/test_parametric_gformula.py::TestDeclaredNaturalTreatment::test_a_declared_node_of_a_modified_policy_draws_the_declared_law |
| M28 a declared tilt draws the declared law untilted | tests/unit/test_parametric_gformula.py::TestDeclaredNaturalTreatment | KILLED | tests/unit/test_parametric_gformula.py::TestDeclaredNaturalTreatment::test_the_production_draw_of_a_declared_tilt_is_the_exact_law |
| M29 a declared policy node reads the arms in reverse order | tests/unit/test_parametric_gformula.py::TestDeclaredNaturalTreatment | KILLED | tests/unit/test_parametric_gformula.py::TestDeclaredNaturalTreatment::test_a_declared_node_of_a_modified_policy_draws_the_declared_law |
| M30 the derivative stream runs no aliased-span refusal (review N2) | tests/unit/test_parametric_gformula.py::TestRefusals::test_an_aliased_column_the_regimen_leaves_is_refused | SURVIVED | none. Stream 0 refuses every case that departs with probability above about 1/(n m). The mutation changes the outcome only for a history rarer than that, and a test needs a seed search (a trial test took 36 s and did not find one). Recorded as an accepted survivor |

Rows M31 to M35 cover the rule that sets a continuous dose from the simulated history (the X73 part (b) work, shipped in X45). They run on the tree copy as above, with the `TestRuleSetDose` witnesses. M31 is the control the brief names: the rule read on the observed rather than the simulated history. `test_a_rule_read_on_the_observed_history_is_caught` also kills it, by monkeypatching `_Simulator._rule_dose` inside the suite. M33 is killed by the production-terms test because the fit then tries to build mechanism diagnostics for a rule node, so the reliance assertion is not the first failure.

| mutation | witness run | verdict | first failing test |
| --- | --- | --- | --- |
| M31 rule-set dose read on the observed history (the dose of the resolved plan) | tests/unit/test_parametric_gformula.py::TestRuleSetDose | KILLED | tests/unit/test_parametric_gformula.py::TestRuleSetDose::test_the_production_terms_are_the_exact_terms |
| M32 rule-set support window centred at zero instead of at the rule's dose on the observed history | tests/unit/test_parametric_gformula.py::TestRuleSetDose | KILLED | tests/unit/test_parametric_gformula.py::TestRuleSetDose::test_the_simulated_estimate_and_the_support_diagnostic |
| M33 a rule-set dose is not a set dose (no model-reliance statement) | tests/unit/test_parametric_gformula.py::TestRuleSetDose | KILLED | tests/unit/test_parametric_gformula.py::TestRuleSetDose::test_the_production_terms_are_the_exact_terms |
| M34 the rule is handed the observed history frame, rows picked by unit | tests/unit/test_parametric_gformula.py::TestRuleSetDose | KILLED | tests/unit/test_parametric_gformula.py::TestRuleSetDose::test_the_production_terms_are_the_exact_terms |
| M35 no support recorded for a rule-set dose | tests/unit/test_parametric_gformula.py::TestRuleSetDose | KILLED | tests/unit/test_parametric_gformula.py::TestRuleSetDose::test_the_simulated_estimate_and_the_support_diagnostic |
