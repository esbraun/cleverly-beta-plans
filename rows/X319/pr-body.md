<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq89dhLkKVjtAMKrSGzAgyDN)_

## What this changes

An interval of a projection or working-model coefficient was too narrow where a few rows or clusters decide it. In simulations with 200 clusters, five to eight of them holding the rare feature, nominal 95% intervals covered 83% to 89%. This change corrects `TMLE` and `LTMLE` working models, projections of a conditional contrast, `effect_modification=`, `SDR(msm=)`, `IPSI(msm=)`, `BlipProjection`, and the curve points and joint tests they give.

- The influence curve carries a leverage correction for the rows each score equation pulls on. No point estimate changes.
- An estimate that fewer than 40 rows or clusters decide reads a Student t on its own degrees of freedom. The joint test reads a simulated reference that allows for the same leverage.
- An estimate that fewer than 3 units decide is withheld. So is one that reads a treatment cell with no row, or a working-model cell that holds a single outcome value, however small the part it reads. That error is a bias, so no share of the variance bounds it.
- Below 24 deciding rows (a count that rounds below 40 without cross-fitting) the interval is shown and labelled `experimental`.

Read `src/cleverly/inference/_projection_leverage.py` first, beside "Leverage of a projection coefficient" in `docs/technical-reference/inference.md`.

Row: X319

## Evidence

**New study, `projection-thin-cells`** (`tests/canonical/projection_thin_cells/regenerate.py`, run once at `b5268477` in four shards). All 261 gates pass.

| reading | result |
| --- | --- |
| thin estimates, 95% intervals | cover 0.946 to 0.961 |
| dense estimates | cover 0.941 to 0.950, and widen by less than 0.5% |
| the clustered fits without the correction | cover 0.834 to 0.893, so every control fails as declared |
| joint tests at 5% | reject 4.9% to 5.2%; the chi-square test rejects 10.1% to 17.8% |

Coverage given a low count can be far below 95%: 0.79 on the 6% of the binary-outcome fits below 24 deciding rows, and 0.30 for one coefficient of the two-cause hazard model on 0.3% of its fits. The study's page states these.

**Registered studies on the changed path: none reruns, and 22 stand.** Each was refitted in pairs on its committed draws before and after the change. The largest median shift of a standard error is 2.4%, no interval is lost, and no gate limit is crossed. `tests/canonical/recorded-before.md` has a row for each. The other studies do not read a projection or working-model coefficient. No committed artifact of another study changed, apart from one new row in each audit screen and in the clause bindings.

**Tests.** After the last merge of `main`: 17,550 passed, 2 skipped and 1 failed over the affected modules. The failure was one paragraph-length finding in the user guide. That is fixed, and the 11,442 tests of the support, documentation, grid and study-design modules pass. The whole suite is left to CI, and this pull request asks for the `full` profile, because library code that study summaries call and shared evidence code both changed.

**A later fix, `1652ab22`.** An independent review found that a coefficient reading a cell without data kept its interval when the cell carried under 1% of its variance. Such an estimate is now always withheld, and so is one that reads cells of zeros under a log link. No study reruns: 358 study samples refitted with the fix are identical, and a refit of two samples a cell in 33 study phases found no estimate that reads such a cell. After it, 246 tests of the six modules nearest to the fix pass.

## Docs

Updated: the technical reference on inference, conditional effects, longitudinal and blip projections, the user guide pages on inference and conditional effects, the validation grid, the new study page, and the testing and benchmarking pages.

Docs-waiver: docs/user-guide/survival-competing-events.md: the page fits named plans without `msm=` or a blip projection, and only those coefficients changed
Docs-waiver: docs/user-guide/survival-fitting.md: the page covers `isotonic=` and hazard settings of named-plan fits, whose estimates did not change
Docs-waiver: few_deciding: an internal argument of the score-check support code; the reader meets its effect as the support label, which the user guide describes
Docs-waiver: docs/development/pull-requests.md: one test module joined a tier list, and the page describes the tiers and not their members

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (affected modules ran locally; CI runs the suite)
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (left to CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings
- [x] `docs/roadmap.md` is updated: a delivered item leaves it with a row in `docs/roadmap-delivered.md`, and a new item takes a topic row and a tier

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XeMCewjNLghWodDXS
