# X84 audit review (Opus medium, 2026-10-22, code at cleverly-tmle cc213462)

Verdict: the audit holds, with corrections. No class-L site outside DR-TMLE and AdaptiveIPTW.
No estimator change and no study rerun.

Checked: all 38 call sites of `cross_fit_predictions`, `cross_fit_companion`, `fit_on_rows`,
`_fit_arm_models`, `_fit_outcome_by_arm`; every direct fit outside `learners/` and every
`_fit_node_regression` caller; OAT (ctmle.py:3370-3560, :5127), CTMLE derivative (:3075-3200),
both preorders (:4546-4577, a permutation), candidate `g_S` (:3951-4005), learned rule
(learned.py:281), structural.py:682-725, joint_density.py:1443/1574, hazard.py:818/874; LTMLE,
SDR, IPSI cross-fitted paths (sequential.py:3816, 4281, 4040-4100; msm.py:798-850; sdr.py:480-540;
estimator.py:5588, 8766; estimated tilt refused at estimator.py:4858); tuners (nonparametric
`SupportBoundary` with population target refused, policy.py:1060, tuning.py:537); sensitivity
(simulated_confounding.py:887 calibration only; `_mechanism_stack`, `_second_order` use recorded
fold fits); isotonic projection (hazard.py:1751) projects estimates only; validation/nuisance.py
recalibration is diagnostic only. DR-TMLE side: every caller of `refits_reduced_regressions`
(positivity.py:1460, assessment.py:693) is inside X83 section 4. Nothing missing from X83.

BLOCKER: none. MAJOR: none.

MINOR (all fixed in audit rev 2):
1. Bin edges are not a fixed finite set (n_bins grows with n; min/max outer edges). Exact probe:
   moving one fold-0 dose moved fold 0's density at other fold-0 rows by up to 0.184. The
   harmlessness rests on the conditionally mean-zero residual, not finiteness; add the SDR path.
2. Name the refused outcome scaler under q_bounds=None as the contrast case (tmle.py:2471, :2874;
   estimator.py:6501); test_fold_policy_rules.py:388/:402 pin only this scaler.
3. Composite missing treatment is unreachable under cross-fitting (composite.py:557-575).
4. CTMLE derivative: each outer fold picks its pair by inner CV; only the glmnet grid is pooled
   (ctmle.py:3087, :3108-3112).
5. Wrong witnesses: test_reduction_alternation.py does not pin TMLE(msm=);
   test_crossfit_leakage.py is a cluster-grouping witness. Cite "by construction".
6. Section 3.4: intervals come from the stacked Z-estimator with the generated-design term
   (per_arm_parametric_support, ctmle.py:869); shared OAT always takes generated_design_plugin
   (ctmle.py:2001-2050).
