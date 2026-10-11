## What this changes

This change delivers roadmap row X18, the natural-extension reviews. Read `docs/technical-reference/natural-extension-verdicts.md` first.

- The new verdict page records a verdict for each part (a) to (j) and for X17(d). Each verdict names the base result, its locator, each standard step, and the objection search. Every part qualifies under the Eligibility rule.
- The roadmap is restructured:
  - X18 leaves the roadmap.
  - F1, F4 and F20 move into the beta grid and keep their IDs.
  - New rows X23 (DR-TMLE with an observational missing outcome and a missing treatment), X24 (clustered intervals at unequal sizes and few clusters), X25 (cross-fitted clustered LTMLE) and X26 (plug-in omitted-variable limits with a declared parametric mechanism) join the grid, X26 last.
  - X8 moves into priority 1.
  - F5, F22 and F26 are narrowed.
- Part (j) ships. A `discrete` C-TMLE fit whose one declared candidate is the full adjustment set now takes the ordinary TMLE status and reports intervals.
  - The status keys only on the declared list (`declares_full_adjustment_only()`).
  - Every admitted configuration is identical to `TMLE` within 1e-14.
  - `CausalData.added_covariates` keeps the `random_common_cause` refit identical to the TMLE refit.
- Refusal messages and doc rows now name the rows that own each boundary.

## Evidence

- Identity tests cover ten configurations, including bands and bootstrap draws. They pass at 1e-12.
- Refusal controls keep their refusal: a partial candidate, a path that stops at the full set, and `[full, full]`. A path-keyed mutation fails the stopping control.
- `logistic_plugin` stays a diagnostic on the admitted fit, and a test pins this.
- No registered study moves, because no selector study fits this configuration or runs `random_common_cause`.
- pytest: 14051 passed, 195 skipped.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings (none regenerated)

🤖 Generated with [Claude Code](https://claude.com/claude-code)
