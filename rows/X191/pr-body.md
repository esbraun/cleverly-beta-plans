<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq8qZj7v1J2vqfs18KtY9e47)_

## What this changes

Eight fixes to what the refuters, the learner checks and the sensitivity analyses report. Rows X191, X195, X262, X263, X265, X283, X291 and X304, one commit each. No estimate, standard error, draw, seed, licence or verdict changes. Read `src/cleverly/validation/refute.py` first, then `src/cleverly/sensitivity/evalue.py`.

- **X262.** The refuter calibration page gave 11 rejections where the committed artifact holds 12.
- **X263.** The band-rank placebo study measured one classifier for the density ratio. The page, the technical reference and the printed evidence sentence now name it and say what the extension to others rests on.
- **X191.** A negative control with a rounding-scale standard error was said to be determined by the adjustment set, with a contrast of 0. A control such as `2W + 3A` meets the same guard with an estimate of +3. The report now says what the standard error shows, and reads the estimate's distance from the no-effect value.
- **X265.** A placebo on a declared band that is a function was called independent of the covariates. Its dose can still depend on them through the band. The report now describes the draw that ran.
- **X283.** With `noise_nodes=True` the report described one added column. It now names the columns added at baseline and at each visit.
- **X195.** A survival E-value called with no estimand listed names that no pair could use. The prompt and each refusal now name pairs of that fit, and a contrast-only fit is told to request `RegimeMean`.
- **X304.** Gamma 1.5 and 1.500001 printed alike, one licensed and one not. Distinct values, and a value above the studied limit, now print apart.
- **X291.** The refits of `diagnostics.learners()` showed each warning once per refit. The call now shows one per distinct issue, with its count, and each check keeps the records. `refute()` with `n_jobs=2` also stops printing its refits' warnings from the workers, and the time warning of the history test is shown but not recorded. The Cox jump warning prints `pair(s)`, so its count makes no second issue.

New public fields: `RefutationTest.perturbation`, `MarginalSensitivityBounds.studied_gamma` and `LearnerCheck.refit_warnings`.

## Evidence

| row | witness | control |
| --- | --- | --- |
| X262 | `test_the_study_page_quotes_the_recorded_rejections` recomputes the counts from the committed artifact | |
| X263 | the evidence sentence names the measured classifier for a fit that used another | the same fit with four refits stays unlicensed |
| X191 | `2W + 3A` in sample withholds z and prints +3, on point and panel fits | a control the covariates determine, fitted exactly, keeps the reading at the no-effect value |
| X265 | six draws: shuffle, random draw, two doses, panel, mixed panel, clustered panel | an unbanded placebo keeps its sentence |
| X283 | SDR and MSM fits, both settings | the default summary is unchanged |
| X195 | every offered pair runs, on discrete and continuous-time fits | cross-cause, cross-horizon, contrast, dynamic, refused-ratio and withheld-inference requests stay refused |
| X304 | the pair, reversed, alone, at the limit, within the tolerance | grid 1, 1.5, 2, 3 prints as before |
| X291 | one uncapped policy shows 1 warning in place of 6 (swaps) and 20 (drift) | a capped policy and a preview show none |

Compared with the base commit `4b1b2f40`, on seven placebo fits, a five-value gamma grid at n = 8,000 and nine learner-check calls: every value, flag, breakdown and refit count is identical.

**Validation studies.** None is affected or rerun. The changes reach report text, warnings and records only.

**Shared tests edited.** `tests/unit/test_evalue_part_g.py`, `tests/unit/test_continuous_survival_assessment.py`, `tests/unit/test_continuous_survival_jump_bound.py`, `tests/unit/test_marginal_sensitivity.py`, `tests/unit/test_sensitivity_summaries.py`, `tests/unit/test_plotting_core.py`, `tests/unit/test_band_placebo.py`, `tests/unit/test_longitudinal_refutation.py`, `tests/unit/test_negative_control_degenerate.py` and `tests/unit/test_refuter_calibration_band_registry.py`. Four pins moved with the text they check: one refusal message on the continuous-time E-value, the wording of the gamma note in two files, and `pair(s)` in the Cox jump warning. The rest are new tests.

## Docs

Updated: `docs/user-guide/refutation.md`, `docs/user-guide/sensitivity.md`, `docs/user-guide/methods-learners.md`, `docs/technical-reference/validation-methods.md`, `docs/technical-reference/method-evidence/refuter-calibration-band.md`.

Docs-waiver: docs/api/plotting.md: the plot's subtitle raises its digits only for gammas that would print alike
Docs-waiver: docs/user-guide/plots.md: the plot's subtitle raises its digits only for gammas that would print alike
Docs-waiver: docs/technical-reference/continuous-time-survival.md: the continuous-time refuter passes one new argument and prints the same text
Docs-waiver: docs/user-guide/survival-exact-times.md: the page already says that the E-value waits for the two risks to be named
Docs-waiver: docs/user-guide/assessment.md: the page sends the reader to the learner checks section, which holds the new text
Docs-waiver: docs/user-guide/results-assessment.md: the change to the warnings module alters no saved result and no fit warning
Docs-waiver: docs/user-guide/run-time-and-memory.md: a worker now follows its caller's muted warnings, with no change to time or memory

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes on `src`
- [ ] `pytest -q -n auto --dist loadgroup` passes: only the targeted modules ran locally, and CI runs the suite
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [ ] `nox -s docs` passes, if a document or a docstring changed: it passed before the last wording edits, and CI builds the final text
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass: left to CI
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings: none was regenerated
- [x] `docs/roadmap.md` is updated: no roadmap item covers these rows

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YMBrnpzuFu9HyRhqt
