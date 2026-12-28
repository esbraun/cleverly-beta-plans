<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq3eWW29D9ucE4m7SekRa3Rz)_

## What this changes

A coefficient of `msm=` or `effect_modification=` could change with how the user codes the basis, such as age in years or centred, whenever the targeting took anything but default Newton steps. The one-step walk, a step bound, a declared stopping rule and `iterate="best"` all read the raw score columns. They now read them in a basis built from the design, so the estimate, standard error, interval and verdict are the same at every coding. Read `src/cleverly/fluctuation/_basis.py` first, then "Columns the user codes" in `docs/technical-reference/point-treatment-tmle.md`.

**Example.** 300 rows, an age-like modifier with mean 50 and SD 10, in sample, truth 1: the one-step slope averaged 0.337 and its interval covered 0 of 160 times. It now equals the default solver's slope, with a mean of 0.992 and coverage of 0.958 in 1,200 draws.

**Fits whose numbers change:**

- `TMLE` and `CTMLE` working models and conditional contrasts under `targeting="one_step"`, `step_bound=`, a declared `stopping=` rule or `iterate="best"`. A solved one-step or searched fit now equals the default one.
- `LTMLE(msm=)` on iterated means under `step_bound=`, a declared rule or `iterate="best"`.
- `LTMLE(msm=, survival_model="hazard")` under a declared rule.
- A projection with `step_bound=` that used to stop unsolved, and read `experimental` for that reason alone, can now read `supported`.

For these fits `step_size` and `step_bound` are lengths in the design's own scale. A declared rule is asked of every combination of the terms, and does not read a loose `tol`.

**New warning:** a log-ratio projection warns once when its alternation did not settle. Such a fit gave no warning before.

**Not changed:** the default solver, arm means and their contrasts, `DRTMLE`, score assessments, targeting curves, and the hazard walk under the default test.

Row: X351

## Evidence

- `tests/unit/test_projection_basis.py` (101 tests) and `tests/unit/test_projection_basis_longitudinal.py` (21): the steps, ratios and thresholds against a `numpy` reference; fits of each axis, scale and targeting scheme at three codings, equal within 1e-6 of a standard error; and mutation controls that break each part and fail.
- No study is rerun. An A/B replay of the committed studies before and after the change is identical bit for bit, and no study reaches the new code. (In progress.)
- Existing tests edited: `test_stopping_rule_engines.py` and `test_stopping_rule_longitudinal.py` expect the `sample_size` threshold of a coded column, computed by hand; `test_rule_widened_interval.py` uses a law on which a joint and a diagonal margin still differ; `test_step_bound.py` and `test_best_iterate.py` follow renamed source lines in their mutation controls.

## Docs

The rules are in "Columns the user codes" in `docs/technical-reference/point-treatment-tmle.md`. The longitudinal, working-model, conditional-effect, C-TMLE, evidence, settings and reference pages link to it.

Docs-waiver: docs/user-guide/survival-competing-events.md: no fit on the page has a working model, the only hazard fits that change
Docs-waiver: docs/user-guide/survival-fitting.md: no fit on the page has a working model with a declared stopping rule, the only hazard fits that change
Docs-waiver: docs/user-guide/survival.md: no fit on the page has a working model with a declared stopping rule, the only hazard fits that change
Docs-waiver: docs/user-guide/methods-learners.md: the page names the options, says nothing on how a step is measured, and links the page that does
Docs-waiver: free_basis: a field of the internal submodel that the estimators set, never a user

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup`: the static tier and the related modules ran locally; CI runs the suite
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks: left to CI
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings: none regenerated
- [x] `docs/roadmap.md` is updated: no public roadmap item covers this

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Xvt7t4sPcDKm6p8c4
