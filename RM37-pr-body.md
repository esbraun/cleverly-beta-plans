## What this changes

This change delivers roadmap row RM37 and corrects refusal texts and labels that misstate their reason. Read `src/cleverly/longitudinal/estimator.py` first.

- The longitudinal `shifts=` refusal said that LTMLE takes a binary treatment. LTMLE accepts categorical nodes up to 20 levels. The new text names the density that every node needs, Díaz et al. (2023) Theorem 3, and X12. The module docstring, the `longitudinal/data.py` level messages, and `datasets/longitudinal.py` `_check_step_rule` now make the same claim.
- The longitudinal continuous-dose rows moved from "a different question" to "not written yet". The thresholds on the page now match the code: a warning at 10 or more numeric values, and `DataError` above 20.
- The DR-TMLE missing-treatment row named `treatment_delta=`, which no code accepts. The row now states the real behaviour: a `DataError` before any learner, from `validate.py` (numeric column) or `causal_data.py` (other columns). X18(b) tracks the extension.
- The refusal ledger in `tests/unit/test_refusals.py` now matches the pages. It moves `shifts` and `incremental` to "not written yet", moves `delta` to "wrong by construction", and makes `interventions` a redirection to `regimens=`.
- RM37 leaves `docs/roadmap.md`. The record of the row is in the roadmap at `8ec68865`.

## Evidence

- New tests pin the `shifts` text and reject the old text. They pin both missing-treatment `DataError` paths with a `NeverFit` control, and they fit a categorical third-label regimen as a nonzero witness.
- Mutation proofs: (a) the old `shifts` text fails the new text test. (b) Without the missing value, both refusal cases fail and both controls pass. (c) When label 2 collapses into label 1, the witness fit raises `DataError`.
- pytest: 13538 passed, 171 skipped. No validation study moves, because the change is text only.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings (none regenerated)

🤖 Generated with [Claude Code](https://claude.com/claude-code)
