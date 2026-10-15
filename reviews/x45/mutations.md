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
