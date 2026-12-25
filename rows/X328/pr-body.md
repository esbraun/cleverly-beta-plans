<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq3QggjdAajKgrU2fEQTEUH6)_

## What this changes

Some readings carry a bias of second order in the nuisance errors, which their standard error leaves out: the ends of an omitted-variable bound, the value of the optimal rule, a tilted interval for missing outcomes, and a global calibration test. For a model with d columns that bias is of order d / sqrt(n) standard errors, so the old caps on covariates per row let it grow with n. In simulations with 50 covariates at 50,000 rows, inside the old cap, the one-sided 95% upper limit of `ey_optimal_rule` covered 0.88.

The rows of the calibration registry behind these readings now also cap the square of the covariates over n, and the square of the columns a nuisance model builds over n, at the values of the cells that measured them. A fit past a cap keeps its numbers and reads descriptive, with the cause named. No estimate, standard error or interval changes. Only licenses are withdrawn.

Read `src/cleverly/validation/_interpretation.py` first.

Row: X328

## Evidence

- No validation study is regenerated, and no artifact moves. Every registered cell stays inside the caps of its own row, which `tests/unit/test_crowded_fits_registry.py` checks.
- pytest, targeted modules: RESULTS

Shared test edits:

- `tests/tiers.py`: the new module joins the `ONCE` list, because its subject is the registry declaration.
- `tests/unit/test_missingness_tilt_interval_registry.py`: a cross-fitted fit whose outcome model builds 83 columns was asserted to stay licensed. It now reads descriptive. This is the change itself.
- `tests/unit/test_censored_pit.py`: the row of a rejected calibration test now ends "rejected; see its scope_sentence", because that sentence states when a correct model fails the test.

## Docs

Updated: `validation-methods.md` (new section "Covariates and columns against the rows"), `continuous-time-longitudinal.md`, `continuous-time-survival.md`, six method evidence pages, and the user guide's `sensitivity.md`.

Docs-waiver: docs/development/pull-requests.md: the change adds one module to a tier list, and the procedure is the same
Docs-waiver: docs/development/testing-strategy.md: the change adds one module to a tier list, and the tier rules are the same
Docs-waiver: docs/technical-reference/index.md: its method and source table names no registry cap, and no method is added
Docs-waiver: docs/user-guide/assessment.md: its account of the tipping row states no reason for a descriptive interval, so it stays right
Docs-waiver: docs/user-guide/refutation.md: no refutation check changes; the new caps are on sensitivity limits and calibration tests
Docs-waiver: uncounted: an internal value of a private module, which the summaries print as a sentence

## Checks

- [ ] `ruff check .` and `ruff format --check .` pass
- [ ] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes
- [ ] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [ ] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [ ] `nox -s docs` passes, if a document or a docstring changed
- [ ] `docs/roadmap.md` is updated: a delivered item leaves it with a row in `docs/roadmap-delivered.md`, and a new item takes a topic row and a tier

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4aoYvXaJSGRaS4VgFp
