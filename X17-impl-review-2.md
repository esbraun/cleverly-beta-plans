# X17 implementation review 2 (Opus high, PR #279 at 171cb36, 2026-10-11)

No blocker. No inference leak: per-arm and shared oat fits refuse ci, pvalue, std_error, wald_test,
contrast/ratio ci, E-value and ci after serialize/pickle; simultaneous builds no band; bootstrap
is a labelled diagnostic. Page numbers verified against every committed artifact.

| id | severity | finding | remediation |
| --- | --- | --- | --- |
| M1 | major | page said a flexible learner has fast-tier evidence only; the registered `crossfit_overfitting/cross_fitted_oat` tree cell has standardized bias 0.946 and coverage 0.8275, hidden because the pair gates only the SE rule | new limitation row and two measured values quoting the bias and coverage; grid row qualified; limits now eight |
| m1 | minor | design-table "g0 outside the bounds" counts (0.025, 0.975), not G_BOUNDS | row relabelled |
| m2 | minor | study_harness.R revision row (RM39) cites determinism.csv, which has no row for run_drtmle_oat_per_arm.R | page Reproduction names the gap; runner calls no RNG itself. FOLLOW-UP for the local thread: `python -m tests.canonical.harness_fixture.determinism probe --studies ctmle-oat-per-arm` (needs Docker) |
| m3 | minor | TestNegativeControls fixture read only the first scenario, so 5 controls skipped for this study | fixture now takes the first subject-valid (scenario, estimand) of any scenario |
| m4 | minor, pre-existing | `result.bootstrap.summary("ate")` on a non-inferential fit returns inferential=True (estimate.bootstrap is correct) | not X17-specific; candidate follow-up for the end-of-beta triage |
| nits | nit | relative 1e-8 SE check wording; shared-fit cause; "mean absolute shift"; design test `derived <= declared`; STE (passive, "and still", 29-word sentence) | all fixed |
