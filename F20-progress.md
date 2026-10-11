# F20 progress (implementation agent)

Worktree: C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f20, branch agent/beta-f20.
Base: agent/beta-x23 3a1de9b9 (contains agent/beta-f4 68739d13). X20/X18 not merged.
venv: worktree .venv, cleverly.__file__ under the worktree (checked).

## Phase A drift notes
- tmle.py line numbers moved by ~+35 (F4/X23). X23 adds the composite route (`missing_data_route`) in `_retarget_detailed`; it applies to DR-TMLE only.

## Log
- engine edits done; smoke: joint oracle fit on discrete_law_mar gives par/paf curves = EIF to 2e-15
- Seed check (2026-10-03): `git grep 20262021|20262022` is empty in every beta worktree (f1, f4, f20, rm36, rm37, x8, x18, x20, x23, x24, x25) and in the main checkout; in the plans dir only F20-plan.md and F20-plan-review.md name them. Seeds are free.
- Base-branch drift (not F20's): on agent/beta-x23, `ruff format --check` fails on tests/unit/test_composite_missing_data.py and tests/unit/test_refusals_before_the_nuisance_fit.py, and `ruff check` flags SIM300 twice in tests/unit/test_simultaneous_cell_design.py. F20 fixes the SIM300 pair (it edits that file); the two format-only drifts are left to X23 to avoid conflicts.
- Commit 693f3add "Keep bootstrap replicates on the point fit's estimands" (D7). Verified in a scratch worktree at the parent: without the fix the delta= case raises the false "all 3 bootstrap replicates failed" and the intermediate= case publishes draws for unreported names; with it, 3 passed.
- Engine (phase C), refusals (D), CausalStudy (E), post-fit capabilities (F) implemented; unit tests: test_influence_gateaux_attributable_mar.py (29), test_remainder_attributable_mar.py (9), test_attributable_mar_stack.py (20), test_attributable_mar_capabilities.py (27), plus rewritten pins in natural_course_boundary, population_intervention, causal_study, cross_fitted_missing_off_contract, arm_indexed_stacked_mar, stratified_refusals.
- Deviations from plan text: (1) exact targeted limits of the mar_robustness controls differ from the plan's first-order numbers: treatment_wrong -0.1354 (9.0 SD), observation_wrong -0.1968 (13.1 SD), product_only -0.1243 (8.3 SD); verified by a 400,000-row fit within MC error. (2) The R comparator uses the per-arm population-mean path (indicator 1{A=a}Delta) for the binary reference arm too, not the two-arm path; the clever covariates are identical and the logistic fluctuations decouple. (3) Band labels are attributable_binary / attributable_three_arm / attributable_binary_cvtmle (a bare "binary" prefix would shadow other studies' cell keys in descriptions). (4) interval_calibration also carries par__noise_control (calibration_controls derives it with the shrunken control).
- Primary smoke (4 reps, n=2000, --skip-properties, jobs 1): R parity |est diff| <= 4.3e-9 and |SE ratio - 1| <= 1.6e-9 on all 7 scenarios (incl. weighted, clustered, stacked, K=3); scale probe passed on both paths, rebuild difference <= 4.4e-16 (this is the Qstar-rebuild cross-check of the IC access path). One-fit costs: in-sample 0.02-0.04 s, stacked 0.2 s; clustered scenario far below the 1 CPU-hour rule, so it stays.
- Band design (RM36 design(), R=2,400): L1 p0 0.8849, c 2.321, power 1.0 (eigenvalues 0,0,1.079,2.921); L3 p0 0.8148, c 2.515, power 1.0. Stacked binary reads the L1 matrix; stacked K=3 maps to stacked binary.
- Mutation proofs (phase G), run serially by `_f20_mutations.py` with hash-verified backups in `_f20_backup/` (each file restored and its sha256 re-checked; `git status src` clean afterwards). All ten KILLED:
  | id | mutation | first failing test |
  | --- | --- | --- |
  | M1 | par pairs D_obs with a shifted D_0 (cross-covariance lost) | gateaux::TestTheVarianceReadsTheCrossCovariance::test_the_par_variance_is_the_centered_variance_of_the_difference |
  | M2 | D_obs + D_0 | gateaux::test_each_curve_is_the_gateaux_derivative[par] |
  | M3 | complete-case natural course | gateaux::test_each_point_is_the_exact_functional[ey_obs] |
  | M4 | drop 1/pi in the natural course | gateaux::test_each_curve_is_the_gateaux_derivative[ey_obs] |
  | M5 | drop 1/pi in the reference covariate | gateaux::test_w2_the_reference_path_term_is_the_parent_term |
  | M6 | PAF drops psi_0 D_obs/psi_obs^2 | gateaux::test_each_curve_is_the_gateaux_derivative[paf] |
  | M7 | psi_obs read from the mean group's Q* at the realised arm | stack::test_the_joint_ey_obs_is_the_scalar_fit[in-sample] |
  | M8 | par reads the lowest arm, not the declared reference | stack::test_every_arm_mean_of_a_three_arm_fit_is_the_arm_only_fit[in-sample] |
  | M9 | the natural-course iteration also builds mean-group targets | stack::test_the_natural_course_iteration_builds_no_target (the natural-course context cannot evaluate arm means, so the build raises; the dict-order hazard of the plan cannot occur silently) |
  | M10 | stacked joint ey_obs gets second_moment | stack::TestTheStackedCovarianceRule::test_the_joint_fit_declares_one_centered_rule |
  Restored hashes: builtin.py 3d7e06e5..., influence.py 546a4c3f..., submodel.py c3766b9e..., base.py 82ebd7ba..., tmle.py 71d13d79....
- Commit 6642e65c "Add PAR and PAF with outcomes missing at random" (engine, refusals, CausalStudy, post-fit, unit tests).
- Commit c345e743 "Declare the missing-outcome attributable-effect study" (record, properties, R runner + scale probe, descriptions, registry, band gate, design test). Expected red until the run: manifest/artifact checks of `mar-attributable-tmle` in test_study_provenance, test_canonical_runner_parity (manifest hash), test_method_evidence.
- Commit 4353a76f "Document PAR and PAF with outcomes missing at random". sphinx -E -W clean; prose: no unjudged finding (ledger unchanged after --update).
- Note: the PAR/PAF section is a `###` heading after "Missing outcomes and controlled direct effects" (myst anchors stop at depth 3).

## STATUS: ready for merge/study

Remaining steps, in order:
1. After X20 merges into this branch (`git merge agent/beta-x23` / origin main): add one test that `ratio("ey0", "ey_obs")` on a joint fit gives the log-ratio form of 1 - PAF (plan 2.6 X20 row); one-line doc sentence in point-treatment-tmle.md already points to the ratio of the two means.
2. After X18 lands (phase J): delete the F20 grid row and `### F20` section; add the DR-TMLE PAR/PAF paragraph and four-row table to F5 (plan section J text) and append to F5's "current boundary" cell; fix `#f20-` / `F20` cross-references (F21 row/section, scope page, references.md already clean, X18 verdict page row (e) -> point at point-treatment-tmle.md#par-and-paf-with-missing-outcomes).
3. Full study run, once, last (no other heavy run on the machine): `python -m tests.canonical.tmle_mar_attributable.regenerate --jobs 16 --reference-jobs 16` (image tag cleverly-tmle-mar-attributable:2.1.1 built from tests/canonical/tmle_mar; ~1.5 CPU-hours). Write LF artifacts; apply the declared red-cell policy if a cell is red.
4. After the run: fill the method-evidence page's generated blocks and measured values (document.fill), add the validation-grid row, add a per-replication parity unit test like tests/unit/test_mar_natural_course_method_study.py if wanted, rerun prose (+ --update), sphinx -W, and the full fast suite `pytest -q -n auto --dist loadgroup` (not yet run in full; 2,078 related tests passed at -n 2).
5. Base-branch drift for X23 to fix: ruff format on tests/unit/test_composite_missing_data.py and tests/unit/test_refusals_before_the_nuisance_fit.py.

## Implementation-review remediation (F20-impl-review.md), 2026-10-03
- 6f1678d4 (High #1, Medium #3, Info #11): declared_cells() declares every published cell (DeclaredLaw with truth(); bands via joint_property_cells); pre-run test `test_the_declared_cells_are_the_cells_a_run_publishes` (budget=2 run, sets and truths equal) and a stream-collision test. New band cells attributable_weighted (p0 0.8829, c 2.328) and attributable_clustered (cluster-sum covariance, p0 0.8855, c 2.319) at 2,400; MAPPED table for the stacked K=3 shape (-> L3 design, construction measured by attributable_binary_cvtmle) with tests.
- 5496eac8 (Medium #2, Low #4 #6 #7 #8 #9 #10): tipping_gamma row defers with requires_arguments=("estimand",) and the call raises the same sentence; stacked att refusal offers natural-course names for binary only; observed_mean invariant is RuntimeError; evalue("ey_obs") not_applicable sentence; rule-7 sentence names natural-course targets; sweep kinds par+missing / joint+missing (M1, M3 expectations updated; tilt pointer check accepts the arm pointer); DR condition uses design names; bit identity pinned with weights= and id=.
- 4bdc0bb1 (Low #5 + doc updates): evidence.md names in-repo witnesses; page/validation-methods/scope updated.
- Checks: 37 related test files at -n 2: 2662 passed; ruff/mypy clean (format drift only in X23's two files, left to X23); sphinx -W ok; prose no unjudged finding.
- Remaining steps unchanged (ratio test after X20; phase J after X18; one full study run, now ~10 more in-sample band fits x 4,800; then page fill, grid row, full fast suite).
- Sat Oct  3 07:52:06 PDT 2026 full study run started (jobs 16, reference-jobs 16) from ade3136a
- Sat Oct  3 08:21:57 PDT 2026 study published (all gates green); running full fast suite
- Final (2026-10-03): merged agent/beta-x23 (incl. main f16e5b7d; one references.md conflict resolved); roadmap F20 row/section removed, F5 DR-TMLE follow-up added, F21 and verdict (e) updated (ade3136a); ratio("ey0","ey_obs") test added. Study run once: gated, all gates green (62/62 truth, 31/31 paired, 32/32 properties, probe all pass) -> red-cell policy not needed (1bf8be62). Full fast suite -n auto: 14884 passed, 204 skipped. nox -s docs ok; prose clean; ruff/mypy clean. Branch pushed to origin/agent/beta-f20 (no PR). STATUS: done.
- Post-run review applied (fbd84ced); merged origin/main 9147696d (X23 incl. d964ce76); counts 46/47; pushed. PR body at F20-pr-body.md.
