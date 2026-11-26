<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_01SGEzGjUnRawkmyRzYxJfL9?thread=cmsg_01SGEzGjUnRawkmyRzYxJfL98VwUfujF8dniUuNPjTvDvS)_

## What this changes

Brings `docs/examples/trial-with-external-data.ipynb` up to `docs/development/example-notebooks.md`, runs every option of the trial guide against the known answer, and fixes two small code gaps the notebook would otherwise print. Read the notebook first.

- **Simulation.** The records' offset becomes a constant 3. Under the old offset (3 + 2 × prior utilization) the page's narrower interval was a lucky draw: over 60 draws of that law the borrowed-to-pilot standard-error ratio had a median of 0.89 and was below 1 in only 72% of draws. The study shows the same pattern, with no gain on its laws whose difference varies with the covariates. A constant offset is the condition under which the method's exact-law gain holds. Over 60 draws its ratio has a median of 0.66 and is below 1 in 98% of draws. The seed is unchanged, and every number on the page was re-executed.
- **Main path.** It adds a protocol step (`replace(navigation_protocol(), ...)`, with the hypothetical death strategy because the score has no worst value). It prints the fit's own `summary()` and says which lines matter, and states the in-sample reason for the pilot-alone fit (`q_bounds`). It adds `assess()`, score-equation, correction and per-fold bias-column checks, and an overlap figure with its values and a reading that names the trial-membership model and its limits. The mechanism of the pooled gap is corrected, comments mark the lines a reader changes, and the method-evidence section is now a table with one row per fit and its gaps. The main path is 1,887 of 2,000 words.
- **Go deeper.** "Each option against the known answer" runs `form="pooled"`, `force_arm=True`, a custom `working_basis=`, controls-only records, missing scores and a binary outcome against the truth, with a forest figure. "Flexible learners" refits with a boosted outcome model.
- **`docs/technical-reference/adaptive-tmle.md`.** Adds the "Validation issues special to this method" section that the notebook links.
- **`docs/user-guide/trial-with-external-data.md`.** One sentence under Options links the worked example, and the new assessment row names are given.
- **Code (C1).** `assess()` called an adaptive fit's updates "DR-TMLE corrections" and its three or four models "outcome and treatment models". `AdaptiveTMLECorrections` and `AdaptiveTMLENuisanceReport` now set the battery's `check_label`: "targeting updates", and "the three prediction models" (four with a missingness model).
- **Code (C2).** `AdaptiveTMLEResult.summary(detail="full")` now prints the Study section, as the point-treatment, dose-response and longitudinal TMLE summaries do.

The code changes are fixed in this docs part per the fix-within-the-row rule; the code-messages row is closed.

## Evidence

- `scripts/execute_notebook.py` from a clean commit, then `--check`: exit 0. Every non-refit cell runs in under 7 s, and the notebook has no refit cell.
- `pytest tests/unit/test_documentation_runtime.py -k "trial-with-external-data or narrated or refit_cells or current_version or repository_context"` with `tests/unit/test_atmle_workflow.py`: 96 passed. Link and prose tests for the touched pages: 275 passed. `mypy` on the changed modules: clean.
- Two new tests in `tests/unit/test_atmle_workflow.py` (battery labels, including the missingness case; Study section recorded and absent). Each fails under a mutation of its fix.
- The sweeps behind the simulation change are kept with the part's review records. They are not shipped, and the notebook quotes no sweep number.
- No validation study moves: the code changes touch only labels and summary text.

## Docs

`tests.docs_impact` passes with no waiver. Updated `docs/examples/trial-with-external-data.ipynb`, `docs/examples/index.md` (the corrected mechanism and numbers), `docs/user-guide/trial-with-external-data.md`, `docs/user-guide/assessment.md` (an adaptive fit also answers `corrections()`) and `docs/technical-reference/adaptive-tmle.md`. `tests/prose-report.md` was refreshed.


## Checks

- [x] `ruff check .` and `ruff format --check .`
- [x] `mypy` on the changed modules (full run in CI)
- [ ] `pytest -q -n auto --dist loadgroup` (CI; targeted tests above pass)
- [x] `python -m tests.docs_impact` passes
- [x] `python -m tests.prose` findings fixed; the ledger is refreshed
- [x] `nox -s docs`
- [ ] `python -m build` (CI)
- [x] the notebook has line-feed endings and a fresh stamp
- [ ] `docs/roadmap.md`: no roadmap item changes (X121 is a docs-review row)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CmhwrDy8rMCq1qF1ee
