merge after fixes

# X287 implementation review

Blocker 0 · Major 0 · Minor 0 · Nit 0

No fixes required by this review. Static review of cleverly-tmle `29ac96dbf48..8cbae45021a` against scope, plan revision 1 and plan review. Targeted GCP checks and CI remain separate gates. No execution of tests, mutations, docs impact, prose checks or studies in this review.

## Verified, no finding

- **Evidence.** The T01.binary cell in `_support_rows.py:379–387` joins ATE truth, an ATE request and the attached ATE limits in `full_refit_bootstrap_properties.py:187,232–253,290,326–334`. The T31 cell at `_support_rows.py:2029–2037` scores the raw ATE interval against ATE truth in `known_mechanism_properties.py:179–202,355`. A common shift in the arms cancels in the difference. Neither score measures either marginal interval. No new numerical or study claim.
- **Public paths.** The point estimator passes one classification into attachment. At `inference/results.py:2236–2264` the output key resolves the distinction within P1. With 200 successful finite refits and alpha .05, ey0 and ey1 lose evidence and each gets its own reason while ate remains eligible, also for expanded ey levels. RR alone or with ate retains the T01.binary P1 exclusion. On T31 the same mixed request leaves ate eligible and withholds RR. The branch preserves limits, row, outcome and applicable rate conditions. It cannot replace a prior experimental reason.
- **Other gates.** The finalizer still requires the measured count and level for eligible ATE. An ineligible arm carries no measured setting and incomplete draws still add selection warnings. Derived summaries combine parent records at `results.py:1924–1947`, so calling a contrast ate cannot clear the arm reasons. Raw intervals, estimates, resampling, analytic inference and BCa are untouched. Checked sibling attachment routes in longitudinal and survival and the registered percentile rows. No additional instance of this point-row defect found.
- **Presentation.** Point summary groups by reason (`estimators/_point_summary.py:549–563,613–626`). Estimate and bootstrap summaries, short repr and exports use the attached record (`inference/_summaries.py:160–168,525–576,603–615` and `inference/influence.py:3074–3086`). All three edited pages distinguish the measured target and applicable request scope consistently with code and scorers. The settings link resolves. No docs mapping change.
- **Shared tests.** Generalizing the binary helper in `test_bootstrap_intervals.py` preserves the original ATE defaults and direct/study assertions. The public cases compare against no-bootstrap fits, raw draws and empirical quantiles, check exports and reasons, and force distinct labels in one fit. Omitting either row restriction would fail its arm assertions. A fit-wide veto would fail the joint ATE positive. The expanded ey case detects a two-name denylist. In `test_bootstrap_percentile_support.py` a real point ATE carrier is necessary because the old longitudinal key would now always be ineligible. The matching ratio carrier, registered cell and target checks and shortened arrays for failed refits exercise the intended paths. The settings matrix, missing-row and missing-setting checks and other carriers remain. No lowered threshold, exemption, accepted red cell or validation bypass. List both files in the PR body.
- **Project checks.** No new learner, learner-dependent support decision, certification or learner recommendation. CellMeans and LogisticRegression remain fixtures. No public signature, compatibility, provenance, plot, assessment, capability or sweep changes. No new Python-version dependency or platform-specific numerical pin identified.

## Findings

No finding.

## Integration review

Library #1269 changed the helper imported by results.py. The automatic merge would have left the new target restriction calling the old name. At b9cbcc29210 the restriction uses support_conditions like the count gate. A fresh review against both parents found no issues. The helper retains outcome and cluster conditions and the rate condition remains separate. Both documentation changes survive. Docs impact and prose passed after the sync. GCP checks remain pending.

## Validation log

The #1276 sync at 47650222b09 combined both paragraphs in the inference reference. Fresh review of both parents found no regression in derived reasons, draw diagnostics or the restriction on custom contrasts.

GCP at c855db30b3b gave 12 failures and 4 passes in the target matrix. The first fixed run passed 501 cases and exposed two incorrect alias expectations, one missing canonical fixture in the lean checkout and unsorted imports. The validation set covers test_bootstrap_intervals, test_bootstrap_percentile_support, test_bootstrap_resolved_estimands, test_support_review_fixes, test_derived_scale_and_bootstrap, test_ltmle_bootstrap, test_full_refit_bootstrap_cell_design and test_point_contrast_support.

| Finding | Decision | Evidence |
| --- | --- | --- |
| Alias keys | Adopted | 9a8e882c81d checks ey[0] and ey[1]. Fresh review verified data/validate.py:197�199 and targets/builtin.py:625 through targets/base.py:147. Exact estimate and draw key equality remains. |
| I001 | Adopted | Same commit sorts the three imports. |
| Missing longitudinal fixture | Adopted | Restore canonical data on the VM without editing the fixture. |

### Final branch verification

At 9a8e882c81d the eight targeted files passed on GCP (549 passed, 84 warnings). Repository Ruff check and format check passed, as did mypy (369 source files). At 29ac96dbf48 with the corrected alias witness both alias requests passed key equality then failed on the unsupported attribution as intended. Docs impact passed without waivers. The prose check reported no new finding. No evidence changed. The optional Sphinx command lacked myst_nb on the VM and requires a green CI docs build.
