<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqFypUTcKwxBLo8oa8ZB6EC1)_

## What this changes

`submodel_alpha` (and `alpha` on the engines) now defaults to `"auto"`. The limit on predicted outcomes follows the observed outcomes instead of a fixed 0.0005 of the declared range. The fixed limit moved a correct prediction when an event is rarer than that, or when `q_bounds` is wide, and with a wrong propensity model nothing removed the bias. Read `src/cleverly/estimators/_outcome_floor.py` first, then [the outcome floor](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/point-treatment-tmle.md#the-outcome-floor).

**Estimates and intervals can change** where an outcome is rare or `q_bounds` is wide. Where no prediction reaches the old limit, they do not change. `submodel_alpha=0.9995` gives the old fit, which now reads experimental.

- An estimate whose own correction step has no finite solution withholds its interval (`separated_score_plugin`). Other estimates of that fit read experimental, unless the cause is a treatment group whose yes/no outcome takes one value.
- An estimate that rests on fewer than 10 effective events, with a prediction near an end of the range, reads experimental.
- The hazard walks refuse a step that takes the likelihood clearly below that of the initial fit. Before, a tree learner could end at a risk of one.
- A clustered working-model coefficient without a solution no longer shows a plug-in interval.

Row: X337

## Evidence

- **New study `outcome-floor-targeting`** (reporting): 106 of 108 gates pass, and all 23 controls fail as declared. The two red gates are one cell, a risk on about 13 effective events, owned by `X337-few-events`.
- **Rerun `ctmle-derivative`**, whose property cells changed their setting. All its verdicts pass.
- **Rerun `longitudinal-mtp`.** Its in-sample overfitting control lost its power, because the old limit alone made it fail. The pair is red, owned by `X337-overfitting-control`, with the margins unchanged. No support row cites it.
- **Every other registered study** was screened on its committed draws with both versions. Those that move stand, each with a row in `tests/canonical/recorded-before.md` and a note on its page.
- **Fits that meet no limit** are bit for bit the fits of main.
- The change, the hazard check and the merge with X351 were each reviewed twice, once independently.

**Edits to shared tests and lists:** the lists of studies and families in `test_method_evidence.py`, `asymmetric_audit.py` and `support_dispositions.py`, two red-cell owners, the tier of the new modules, and a new pin in `test_study_seed_roots.py` for the seed that `ctmle-derivative` kept. Two tests that compare with a fit at the old limit now fit at that limit (`test_drtmle_foldwise_fix6_design.py`, `test_outcome_adaptive_per_arm_extensions.py`).

## Docs

Updated: the outcome floor in `point-treatment-tmle.md`, the pages that name the setting, the settings and assessment guides, and the note on each moved study's page.

Docs-waiver: docs/development/pull-requests.md: one test module joined a tier list; the procedure is the same
Docs-waiver: docs/development/testing-strategy.md: one test module joined a tier list; the tiers are the same
Docs-waiver: docs/user-guide/capabilities.md: no method, estimand or setting was added or removed
Docs-waiver: docs/user-guide/conditional-effects.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/estimands.md: tells the user to declare the known range, which stays the advice
Docs-waiver: docs/user-guide/learned-rules.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/longitudinal-estimators.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/longitudinal-plans.md: tells the user to declare the known range, which stays the advice
Docs-waiver: docs/user-guide/longitudinal.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/mediation.md: tells the user to declare the known range, which stays the advice
Docs-waiver: docs/user-guide/policies.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/results-assessment.md: the new score-equation columns are described in assessment.md
Docs-waiver: docs/user-guide/survival-competing-events.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/survival-fitting.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/survival.md: names neither the setting nor its value
Docs-waiver: drawn_probability: a helper of the engine that no user calls
Docs-waiver: floor_outcome: a helper of the engine that no user calls
Docs-waiver: outcome_floor: a field of an engine record; its values are documented as the score-equation columns
Docs-waiver: rooted: a field of an engine record; the pages describe what it causes, `converged=False` and `separated_score_plugin`
Docs-waiver: start_from: a helper of the engine that no user calls

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes: the static tier and targeted modules ran locally, and CI runs the suite
- [x] `python -m tests.docs_impact` passes
- [x] the docs build with `-W` passes
- [x] regenerated artifacts carry matching manifest hashes
- [x] `docs/roadmap.md` is updated

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YFYXvAGgDYsT9a5mb
