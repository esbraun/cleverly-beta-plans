# X114 plan: new user-guide pages

Scope: `rows/X114/scope.md`. Re-checked against cleverly-tmle main `86e18339` on 2026-11-26. Reviewed by Opus the same day; its blocking findings (support column, multi-level candidates, input conditions, the UG-P2 re-check) and should-fix findings are applied below.

## Re-check

| finding | state on main | action |
| --- | --- | --- |
| UG-P1 / W-16 / TR-EV-11 (variable importance) | Still no guide page. Mentions: one row in `capabilities.md:101` (links the API page and `validation-methods.md#variable-importance`) and one paragraph in `methods-learners.md:403`. No example. No registered study (X125 open). | Part (a). |
| UG-P2 (run time and memory) | Still scattered. The X112 settings page (`settings.md:144-154`) now lists `n_jobs` and `max_memory_bytes` and points to `set_thread_limit` in the API page. `methods-learners.md:297, 367-403` covers `planned_fits` and the memory limit. `refutation.md:292, 476` covers `planned_refits` and `sample_limit`. `results-assessment.md:559` covers `assessment_cache`. No guide page names `get_thread_limit`, `refresh_thread_pools` or `thread_limit`. The refutation `checkpoint=` is covered at `refutation.md:461-468`, `longitudinal.md:1586-1588`; `CoverageStudy(checkpoint=, n_jobs=)` at `results-assessment.md:274-275`; `planned_refits` also at `survival.md:326`. | Part (b): a decision page that links these owners rather than copying them. |
| UG-P3 (plots) | Still no guide page. `docs/api/plotting.md` holds the shared keywords, the `plot()` mapping, the display limits ("Large data") and the over-time notes; `docs/examples/plots.ipynb` is the tutorial. X92 is done apart from on-demand requests, so there is no open plots work to wait for. | Part (c): a guide page keyed by the question and result family, linking the API page for keywords and limits. |

## Parts and PRs

Each part is one PR in cleverly-tmle with a new page under `docs/user-guide/`, a toctree entry
in `docs/user-guide/index.md`, a `PRELUDES` entry in `tests/unit/test_documentation_runtime.py`
(shared test file, listed in the PR body), a link from `capabilities.md`, and the prose and docs
checks. Every fence uses explicit small learners so it runs in the fast tier.

1. **PR (a): "Rank candidate exposures" (`docs/user-guide/variable-importance.md`).**
   - Lead with the call: a small simulated frame with three candidate exposures, explicit
     `covariates=`, an estimator with small learners, `variable_importance_plan` first (the fit
     count), then `variable_importance` and `to_frame()`.
   - What each number means: each candidate is fitted as a discrete treatment in its own TMLE
     fit; each non-reference level gets its own row (a 3-level candidate gives two rows), and
     `estimand=` (default `"ate"`) picks the effect; ratios are tested against 1. The p-values are
     two-sided and adjusted together over all rows with Benjamini and Hochberg. Rows are sorted by
     adjusted p-value, not by effect size; reword `capabilities.md:101` ("moves the outcome most")
     to match. Not a predictive feature-importance score (owner:
     `validation-methods.md#variable-importance`).
   - Each row needs its own no-unmeasured-confounding and overlap conditions and is not the
     candidate's share of one effect (summary note [3]); adjusting for correlated candidates can
     weaken overlap.
   - Input conditions, stated in plain words and added to the owner section
     `validation-methods.md#variable-importance` in the same PR: candidates must be discrete (at
     most 20 levels; a continuous candidate is refused), complete (no missing values), not the
     outcome, the data a dataframe, and each candidate needs at least one adjustment column. A
     continuous outcome under the default cross-fitting needs `q_bounds` (link `cv-tmle.md`); the
     example uses a binary outcome.
   - Adjustment sets: `adjust_for_other_candidates=True` adds the other candidates as covariates;
     set it to `False` when one candidate can cause another or is affected by the outcome. Each
     entry records its adjustment set.
   - The multiplicity statement, matching summary note [2]: Benjamini and Hochberg control the
     false discovery rate when the tests are independent or positively dependent; the candidate
     fits share data and nothing guarantees that condition, and no registered study has measured
     the rate, so that claim is experimental (link `roadmap.md` X125). A `support` column appears
     in `to_frame()` only when a candidate's own estimate is experimental (link
     `reading-output.md#labels-warnings-and-notes`); it says nothing about the false-discovery
     claim. Define false discovery rate and Benjamini and Hochberg in plain words.
   - Memory: `keep_fits=False` keeps the estimates, adjusted p-values and summary; `result.fits`,
     `diagnostics`, `sensitivity`, `validate()`, `assess()` and the nuisance plots refuse (link
     the owner).
   - Checks: `result.diagnostics`, `result.sensitivity`, `result.validate()`, `result.assess()`
     run on each candidate's own fit; bounds and refutations read that candidate's unadjusted
     estimate. Nuisance plots take `result.fits[candidate]`.
   - Refusals: an estimator whose status supplies no interval is refused before the first fit;
     link the owner rather than listing cases.
   - Link from `capabilities.md:101` and from `methods-learners.md:403`.
   - Example: binary candidates, binary outcome, logistic learners, `cross_fit=False` or the
     default if fast enough (about 7 s at 1,000 rows with the default).
2. **PR (b): "Run time and memory" (`docs/user-guide/run-time-and-memory.md`).**
   - Ordered as a decision: preview (`planned_fits`, `planned_refits`, `variable_importance_plan`),
     shrink (`n_folds`, `keep_fits=False`, `sample_limit=` on a refutation, smaller learner
     libraries), parallelize (`n_jobs`; the thread limit `set_thread_limit`, `get_thread_limit`,
     the `thread_limit` context; `refresh_thread_pools` only if added to `api/learners.md`, and its
     docstring's false "the package calls it" goes to X124), limit memory (`max_memory_bytes`, described generally with links to each owner: longitudinal and
     survival memory sections, the dose-response quadrature budget and the conditional-effect band
     blocks; `assessment_cache.max_bytes`), resume (`refute(checkpoint=RefutationCheckpoint(...))`
     for the draw-based tests, one subdirectory per candidate under variable importance;
     `CoverageStudy(checkpoint=, n_jobs=)`). The settings page's narrower "used on" for
     `max_memory_bytes` goes to X124 if confirmed.
   - Examples only for previews and thread-limit calls; no long fit.
   - Each step: what it does, one short example where a call fits, and a link to the owning page
     for details (settings, methods-learners, refutation, results-assessment, the longitudinal
     memory-guard section). It copies no case lists.
   - Every API name is checked against its signature before the text names it.
3. **PR (c): "Which plot answers which question" (`docs/user-guide/plots.md`).**
   - A table keyed by question, with columns question | function | results it draws | `plot()`
     shortcut. The `cleverly.plotting` module docstring (`plotting/__init__.py:15-32`) already
     holds a question-to-function table: borrow it and say which owns it. A test checks that
     every function in `__all__` minus `notes`, `style` and `PALETTE` (14) has a row. Link X92 for
     its open refusals rather than listing them. matplotlib is needed by the fence; check the
     runtime test has it.
   - Display limits on large data: one paragraph naming `max_points`, `max_rug_points`,
     `max_intervals` and `page`, linking `api/plotting.md#large-data`.
   - `notes(fig)` and the experimental label (the figure does not mark it), `style` and `PALETTE`
     (not in the API autosummary; describe without a link or add it), and a link to the plots
     tutorial.
   - (b) and (c) each add a row or section to `capabilities.md`, since none exists to link from.

Order: (a), (b), (c). Each is independent; (b) links (a)'s page once it is merged, or names
`variable_importance_plan` with a link to the API page if (b) merges first.

## Checks for every PR

`python -m tests.prose` (judge, `--update`), the documentation link, prose and runtime tests for
the new page, `nox -s docs` (or the sphinx `-W` build), `python -m tests.docs_impact`, ruff format
over the tree, and the reader review in `writing-for-readers.md` for each new page.

## Out of scope

The variable-importance study (X125). Code changes found on the way go to X123 or X124.
