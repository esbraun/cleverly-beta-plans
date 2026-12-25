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

**Later fixes, after three independent reviews.** An estimate that reads a cell without data is withheld however small the part it reads; before, it kept its interval under 1% of the variance. Cells of zeros under a log link count too. A working model also finds the empty cell when its modifier lies far from 0, such as a temperature of 36.6 or 36.7, where rounding hid it. Many equal rows in a cell add up their rounding error in the sums of squares, so a weak direction is read from the scored rows themselves. A level that both arms hold keeps its interval. No study reruns: 1,680 fresh samples, and 1,260 more after the last fix, from the study's 42 cells gave identical numbers, and a refit of two samples a cell in 33 phases of other studies found no estimate that reads such a cell. After the last fix, 3,411 tests of the projection, working-model, hazard, bootstrap and serialization modules pass.

**Two defects that CI found.** The truncation curve of a longitudinal working model refused when few rows decide a coefficient, and `BlipProjection.blip()` raised when one coefficient has no interval. Both are fixed, each with a test that fails without the fix.

**Order.** Merges after #1319. The branch contains #1317 and #1319; the conflicts were in the ledger, the study descriptions and the two leverage rules, which apply to different estimates (arm means there, projection coefficients here).

**Two gaps that the last check found.** A calibration coefficient of a two-valued score kept its interval when everyone at one value got the same treatment; it is now withheld. A blip projection withheld every node when few rows decided one node's stage-A coefficients; now each blip coefficient reads its own rows. Both have mutation controls.

## Docs

Updated: the technical reference on inference, conditional effects, longitudinal and blip projections, the user guide pages on inference and conditional effects, the validation grid, the new study page, and the testing and benchmarking pages.

Docs-waiver: docs/user-guide/survival-competing-events.md: the page fits named plans without `msm=` or a blip projection, and only those coefficients changed
Docs-waiver: docs/user-guide/survival-fitting.md: the page covers `isotonic=` and hazard settings of named-plan fits, whose estimates did not change
Docs-waiver: few_deciding: an internal argument of the score-check support code; the reader meets its effect as the support label, which the user guide describes
Docs-waiver: docs/development/pull-requests.md: one test module joined a tier list, and the page describes the tiers and not their members

This branch holds the head of #1319, which merges first. The next waivers are that pull request's own.

Docs-waiver: docs/technical-reference/riesz-tmle.md: the page states the Riesz estimator, whose memory hook only gained an unused argument
Docs-waiver: docs/user-guide/capabilities.md: no capability was added or removed, only a memory guard
Docs-waiver: docs/user-guide/longitudinal-estimators.md: the choice between estimators and their results did not change
Docs-waiver: docs/user-guide/longitudinal-plans.md: how a plan is declared did not change
Docs-waiver: docs/user-guide/methods-learners.md: the learners offered and their settings did not change
Docs-waiver: docs/user-guide/survival.md: the hazard walk computes the same score scale faster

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
