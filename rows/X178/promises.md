# X178 promise inventory (C1)

Surface: `DiagnosticsFacade` (`support`, `nuisance_models`, `influence`, `tuning`, `score_equations`,
`corrections`, `run_all`), `score_check`, `correction_check`, `nuisance_diagnostics`, `assess()`,
`validate()`, the assessment cache (`AssessmentCache`, `CacheEntry`), `CoverageStudy`,
`StudyResult`, `summarize_replications` and the checkpoints, `assessment.py`. Pinned
cleverly-tmle `main` 4e57880a. Sources: `docs/user-guide/assessment.md` (DG),
`docs/technical-reference/validation-methods.md` (TR), `docs/user-guide/results-assessment.md`
(RA), `docs/api/sensitivity-validation.md` (API), docstrings (doc). Checks name a probe in
`probes/` or an existing cleverly-tmle test (T:). Verdicts are in [coverage.md](coverage.md).

## The combined report

| id | promise | source | check |
| --- | --- | --- | --- |
| P1 | `assess()` with no flags "reads what the fit stored and fits no new model, so it is fast" | DG "Run the slower checks" | `p03_surface_sweep.py` (learner fit calls during each call, every harness composition) |
| P2 | `run_all()` excludes refits and moderate retargets; cheap retargets (an E-value derivation) run by default; each deferred row names the flag that runs it | TR "The status contract"; `run_all` doc | `p03_surface_sweep.py`, `p06_drtmle_evalue.py` |
| P3 | each row carries one of seven statuses with their stated meanings; `Need attention` counts failed and warning | TR, DG | `p03_surface_sweep.py`; T: `test_post_fit_assessment_battery.py` |
| P4 | `summary()` tables, order and notes as the status contract states | TR | T: `test_post_fit_assessment_battery.py`, `_battery_reader.py`; read on every composition (`p03`) |
| P5 | "`report.report(name)` on any combined report retrieves that object" (the summary note of every report says so) | DG "More on the combined report"; summary note | `p03_surface_sweep.py` |
| P6 | `assess()` refuses `arguments` for `score_equations`; an empty mapping is accepted | DG | T: `test_post_fit_assessment_battery.py` |
| P7 | `random_state` reaches `refute`, `benchmark`, `simulated_confounding` only; a seeded fit supplies its seed; both places is an error | TR | `p07_facade_arguments.py` |
| P8 | a refusal after invocation becomes `unavailable`, keeps its arguments; structural errors propagate | DG, TR | `p07_facade_arguments.py` |
| P9 | the capability table of each family (which operations run, by method) | TR "Which operations each result family runs" | T: `test_assessment_coverage_table.py` (rebuilds the table); `p03_surface_sweep.py` |
| P10 | `capability(name).execution` names the cost class of the operation on this fit | DG "Checks that cost more on some fits" | `p06_drtmle_evalue.py` |

## Single checks

| id | promise | source | check |
| --- | --- | --- | --- |
| P11 | `score_equations()` compares the score "in the outcome's own units" against `tolerance * se / sqrt(n)`; a failure means the solver did not converge | TR "Score equations", `score.py` doc, `Fluctuation.score_norm` doc | `p01_score_units.py`, `p02_score_units_witness.py` |
| P12 | the influence-curve row's score is the mean of the reported curve | `score_check` doc | `p08_exact_checks.py` |
| P13 | `corrections()` separates identity residuals from correction scores on a `DRTMLE` fit, `not_applicable` on ordinary TMLE | TR "Correction identities" | `p03` (statuses); T: `test_drtmle_fit.py` |
| P14 | `influence()`: Kish effective rows, skewness, SE uncertainty, flag above 0.125 | DG | `p08_exact_checks.py` |
| P15 | `nuisance_models()` calibration slope: logistic regression of the outcome on the out-of-fold logit with one intercept per fold; warns only when the Bonferroni interval lies above 0 and excludes 1; in-sample fits get no finding | DG "Read a calibration-slope finding" | `p08_exact_checks.py` |
| P16 | checks report a fail or nothing for the X130 tools; non-TMLE fits refuse the inverse-weight test with the redirection (decisions 2026-11-30, 2026-12-02) | decisions | `p03` (adaptive IPTW probe in the log) |
| P17 | `tuning()` returns the data-tuned cap records, refuses `invalid_declaration` with none | `tuning` doc | `p07_facade_arguments.py` |
| P18 | `validate()` runs the three quick checks | DG | `p03_surface_sweep.py` |

## The assessment cache

| id | promise | source | check |
| --- | --- | --- | --- |
| P19 | "An assessment operation is a pure function of the fitted artifacts and the arguments it was given, so the answer is filed under a key built from the operation name and the normalized arguments" | `_assessment_cache` doc | `p04_cache_key_collision.py` |
| P20 | an evictable answer is computed again bit for bit; an answer that refits or fits a learner is pinned | `AssessmentCache` doc | `p06_drtmle_evalue.py` |
| P21 | a derived result (`dataclasses.replace`) starts with an empty cache; the cache saves with the result | RA "What a loaded result can redo" | T: `test_assessment_cache*.py` |

## Coverage studies

| id | promise | source | check |
| --- | --- | --- | --- |
| P22 | coverage, root-n bias, SE ratio (inference scale), Monte Carlo SE, rejection rate as defined | TR "Coverage studies", `EstimandSummary` docs | `p05_coverage_study.py` (exact against the records) |
| P23 | a failed draw is retained as a `ReplicationFailure`; the summary says how many of the replications failed | TR; summary note | `p05_coverage_study.py` |
| P24 | `DirectoryCheckpoint` resumes; refuses a seed mismatch; compares nothing else (documented) | `DirectoryCheckpoint` doc | `p05_coverage_study.py` |
| P25 | saved artifacts record the writing version and warn `VersionMismatchWarning` on another version (CLAUDE.md "Compatibility") | CLAUDE.md | `p05_coverage_study.py` (handed from X148) |
| P26 | the verdict names undercoverage beyond 3 MC SE and bias beyond 3 bias SE | `StudyResult.verdict` doc | read in `p05` |
| P27 | a selector-path collaborative estimator's study measures the plug-in diagnostic and says so | TR | T: `test_simulation_summary.py` |

## Scale

| id | promise | source | check |
| --- | --- | --- | --- |
| P28 | the no-flag diagnostics are fast ("They read what the fit stored, so most of them are fast") | DG | R0 and R1 cells (`assess_route.py`), plan section 4 threshold for a diagnostic with no refit |
