<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqSfJ6N9rhnBzSq8a2V8DrF3)_

## What this changes

A fold-targeted, fold-evaluated CV-TMLE fit (`targeting_scheme="fold"`, `cv_evaluation=True`) marked its two arm means `supported`. The study behind that label scored only the difference between the arms. A bias that both arms share cancels in the difference and stays in each mean, so the evidence does not carry over. This is finding EFA-091 of the external follow-up audit (X274).

- **Row `T04` declares its one measured target**, the difference. The ATE stays `supported`. Both arm means read `experimental`, under every name, request and arm label. The row also states its measured conditions: two equal folds, one binary law for the zEpid comparison, and bounded laws for the property cells.
- **`cv_targeting` no longer lends the result's label to the other report.** It holds two estimators, and the fit's row speaks for the one the result carries. The new field `CVTargeting.headline` names it. The other report reads `experimental` on every fit.
- **No draw or fold-level copy stays `supported` when the result is `experimental`.** The sparse-arm rule reached the result alone, so the draws in `repeats` and the matching fold-level report kept a label the fit had withdrawn. The longitudinal engine had the same defect in its draws. One helper, `carry_support`, now serves both.
- `cv_targeting.summary()` says which report the label covers, and `cv_targeting.to_frame()` gains `fold_evaluated_support` and `pooled_support`.
- The advice on a custom contrast names a ratio only where the row's study scored one.

Read `CVTargeting.stamped` and `_other_report` in `src/cleverly/estimators/base.py` first, then `carry_support` in `src/cleverly/inference/influence.py`.

## Evidence

Only labels, reasons, one note and two columns move. On point fits, `test_no_number_moves` compares every estimate, variance, interval, status and curve with a fit that has the three rules turned off, bit for bit. On a longitudinal fit, the test compares each draw's estimate and status. No study is run or rerun, because no number that a study reads changes.

- New module `tests/unit/test_fold_targeted_support.py`: 37 passed. Each test checks a supported estimate beside each experimental one.
- `test_measured_target_inventory.py` compares the new declaration with the committed artifacts: 639 passed.
- The support, cross-fitting, arm-leverage, learned-rule, cluster, summary, longitudinal repeat and truncation-replay modules pass locally. A replay starts from the draw's own records (`LongitudinalRepeat.replaced_support`), because each bound decides the sparse-history label from its own row counts. CI runs the full suite.

Shared test edits: `POINT_SCORED` gains `T04`. `test_the_reports_of_a_cross_validated_fit` now expects no supported estimate in the pooled report. `test_a_contrast_that_rebuilds_the_measured_difference_is_experimental` reads the advice from the row. `test_longitudinal_truncation_refit.py` gains a test and changes none. No threshold or exemption changes.

## Docs

Updated: the fold-targeted study page, `cv-tmle.md`, `point-treatment-tmle.md` (the table of measured functionals now lists every row that declares them, under the heading "Which estimates a study scored"), `inference.md`, `methods-learners.md`, `reading-output.md` and `longitudinal-estimators.md`.

Docs-waiver: docs/technical-reference/index.md: the page names neither row T04 nor the label of an arm mean of a fold-targeted fit
Docs-waiver: docs/user-guide/results-assessment.md: the page covers the result's own table and saved checks and never mentions cv_targeting or its columns
Docs-waiver: replaced_support: internal record that only the truncation replay reads, and no page describes it
Docs-waiver: docs/user-guide/longitudinal.md: the page prints labels of reported estimates only and those do not change
Docs-waiver: docs/user-guide/longitudinal-plans.md: the page prints labels of reported estimates only and those do not change

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (CI runs it; targeted modules pass locally)
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [ ] `nox -s docs` passes, if a document or a docstring changed (the site built with `-W` before the last wording edits; CI builds it again)
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings (none regenerated)
- [x] `docs/roadmap.md` is updated (no roadmap item changes)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4ZqBs3qekR2ANEAM4k
