<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqDAo3neWwJsXbMqT5tp8V3t)_

## What this changes

A coefficient of a working model or projection had a short interval when the rows that decide it all share one outcome value, such as a small group without an event. Its residuals there vanish, so the variance left the group out.

- An estimate loses its interval (`few_deciding_units_plugin`) when more than 10% of its variance would lie in such rows, and takes `sparse_arm_plugin` from 1% to 10%. No estimate, influence curve or standard error changes.
- The rule holds for `LTMLE`, `SDR`, `IPSI`, hazard and blip fits, point working models with a discrete or continuous dose, effect-modification projections, and the calibration coefficients of a score.
- A group with its own column and no event has no finite logistic targeting step. There `separated_score_plugin` (#1359) comes first, and this rule covers doses, hazards and the other fits.

Read `src/cleverly/inference/_silent_outcomes.py` first, then "Rows of one outcome value" in `docs/technical-reference/inference.md`.

Row: X343

## Evidence

- New study `working-model-few-events`: all 142 gates pass. The intervals that remain cover .980 to .999. The same fits without the rule cover .795 to .921.
- `projection-thin-cells`, two hazard cells rerun: **six coefficients turn red**, as declared before the run, and none covers too little. With 60 rare rows over four visits the rule withholds 8.5% and 22.3% of the samples, where the gate allows 1%. The study is now `reporting`, and the roadmap has the owner `X343-event-free-visits`. The gates of the other cells are unchanged.
- Good intervals are lost too, most in hazard fits over several visits: 40.8% for one coefficient with 60 rare rows, under 0.1% with 140. The docs state these numbers.
- Both runs predate #1359. The first 100 draws of each cell of the new study were fitted again after it: only samples without variation in the deciding rows lose an interval, so the result stands (`recorded-before.md`).

Shared files edited: `tests/tiers.py`, two expectations in `tests/unit/test_score_silent_cells.py`, `tests/memory_budget.py` (three checks of the two studies need 1.6 to 1.9 GB), one label in `tests/diagnostics/x337_outcome_floor/studies.csv`, and the study registry, descriptions, audits, red-cell owners and support dispositions under `tests/studies/evidence/`.

## Docs

Updated: inference, conditional effects, working models, the evidence pages of both studies, the validation grid, the red-cell ledger and the roadmap.

Docs-waiver: docs/development/pull-requests.md: the change to `tests/tiers.py` adds one module to a list. The page describes the tiers and not their members.
Docs-waiver: docs/development/testing-strategy.md: the change to `tests/tiers.py` adds one module to a list. The page describes the tiers and not their members.
Docs-waiver: docs/user-guide/results-assessment.md: the page lists the operations of a result, and none was added or changed.
Docs-waiver: docs/user-guide/run-time-and-memory.md: the page names the coefficients of a working model among what the check counts, and it still does.
Docs-waiver: docs/user-guide/survival-competing-events.md: the page fits no working model.
Docs-waiver: docs/user-guide/survival-fitting.md: the page lists fit settings, and none was added or changed.
Docs-waiver: msm_received: an internal field that carries the received dose from the estimator to the report. No user sets or reads it.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] the `static` tier, the rule's tests and the tests of both studies pass; CI runs the full suite
- [x] `python -m tests.docs_impact` passes
- [x] `nox -s docs` passes
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings
- [x] `docs/roadmap.md` is updated

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YsC9XkiuoU8aDxihF
