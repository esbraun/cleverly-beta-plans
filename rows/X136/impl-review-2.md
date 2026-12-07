# X136 Part A implementation review 2

Verdict: **ready**. The two minors below are small, and the PR can fix them in passing.

Commit reviewed: cleverly-tmle `30cca33d` ("X136: fix the review findings"), diff
`a1c7f039..30cca33d`. First review: `rows/X136/impl-review.md`. Plan: `rows/X136/plan.md` rev 2.
Scope: each finding of review 1 checked against the fix, plus the sections the fix touched. Code
the fix did not change was not reviewed again.

Counts: 0 blockers, 0 majors, 2 minors, 5 nits.

## Prior findings

| # | severity | finding | status |
| --- | --- | --- | --- |
| 1 | blocker | E11 fill witness bypassed by `observed_rows` | **fixed.** `_observed_filled_with` patches `observed_rows(missing_as=...)` beside `treatment_design`. The `> 1e-6` guard is kept, and `test_composite_missing_data.py` passes (part of 210 passed) |
| 2 | blocker | docs example raised `NameError` | **fixed.** It now uses `effect.estimate(outcome_learner=..., treatment_learner=..., n_jobs=4)`, the page's convention. `test_documentation_runtime.py -k run-time` gives 1 passed |
| 3 | major | chunked gather unwitnessed | **fixed.** `test_rows_are_gathered_in_chunks_without_a_seam[1, 7, 64]` and `test_gathering_rows_holds_no_second_copy` were added. Mutation controls rerun here: the seam mutation (`step - 1`) fails all 3 chunk cases, and `rows(index)` reverted to `np.hstack` of gathered blocks fails the memory bound. The new tests take 0.1 s in all |
| 4 | major | docs claims without conditions | **fixed.** The page now gives 191 s against 184 s, 0.6 GB against 3.0 GB above the data on 4 cores, and the slowdown's condition: 4 jobs, 4 cores, 5,000 rows, 20 covariates. The figures match X150-F8 (`audit-evidence-X150.md:16`) and the plan section 1 table (`plan.md:35-36`), which is the committed record of the probe. New nit N2 covers the wording. CatBoost's 500 iterations are still unnamed (also in N2) |
| 5 | minor | "one shared copy of the covariates" false with `[A, W]` mechanism steps | **fixed (docs route).** The page now says "a shared copy of the data the jobs read", which is true. The `observed_rows` docstring already scopes the single-copy claim to the outcome regression |
| 6 | minor | `rows()` mis-shaped a one-row boolean mask; contract narrowed | **mostly fixed.** A boolean index goes through `np.flatnonzero`, with `test_a_boolean_index_selects_its_rows` (dropping the conversion fails it). Residual nit R6: `[]` and a scalar still raise `IndexError` where `full[index]` did not, and there is no `TypeError` refusal. New minor N1: the conversion accepts a mask of the wrong length |
| 7 | minor | vector-treatment cases missing | **partly fixed.** `test_a_vector_treatment_gets_its_whole_observed_design` covers the dosed vector, which returns the ndarray. An all-categorical vector (`treatment_kind == "discrete"`, `component_names` set), which takes the `RowDesign` route, still has no case. It stays minor; see R7 below |
| 8 | minor | cold-start margin of the observed-design memory bound | **fixed by an alternative.** The threshold went from 0.6 to 0.5 design, with no warm-up. Re-measured in 3 fresh processes: (full - lazy)/design is 0.791 cold and 1.000 warm, so the cold margin is now 0.29 design (about 2.4 MB). The mutation (full route) reads about 0, so the witness keeps its power |
| 9 | minor | docs_impact MISSING pages need waivers | **open, waiver true** (see below) |
| 10 | nit | dead `self.level[index]` branch in `rows(None)` | **not fixed** (`causal_data.py:330`) |
| 11 | nit | stale "counterfactual" wording | **not fixed.** The class docstring still opens "A counterfactual design matrix" and says only `counterfactual_rows` makes one. The `Design` alias comment is unchanged |
| 12 | nit | thread advice measured for CatBoost only; GIL mechanism overstated | **not fixed.** LightGBM and XGBoost are still named without a measurement. "Learners written in Python hold that lock, so on threads they run one at a time" still states the mechanism outright. The plan's own wording is "holds the GIL for much of its work" (`plan.md:65`) |

## New findings

### N1. Minor: a boolean mask of the wrong length now selects rows silently

`rows()` passes any boolean index through `np.flatnonzero` without checking its length.
Probe on a 300-row design:

```
r.rows(np.ones(10, bool))            -> shape (10, 3)
d.treatment_design()[np.ones(10, bool)] -> IndexError
```

So a mask from another sample, or from a subset, returns the first rows it happens to name instead
of failing. No caller passes a boolean index today, so nothing produces a wrong result now. But
this is the silent substitution that CLAUDE.md asks to refuse.

Remediation: raise `IndexError` when `positions.shape[0] != self.shape[0]` for a boolean index.
Add the short-mask case to `test_a_boolean_index_selects_its_rows`.

### R7. Minor (carried over from 7): no witness for the all-categorical vector

A probe confirms that `observed_rows()` of `treatment=["A", "B"]` (both discrete) is a `RowDesign`
whose `rows()` and `rows(index)` equal `treatment_design()` byte for byte. So the code is right.
Plan-review finding 10 asked for this case, and `_observed_cases` still lacks it. Add it there, so
the chunk test and the row tests cover it too.

### N2. Nit: the CatBoost sentence reads as one configuration whose memory grew

"CatBoost on one thread with `n_jobs=4` took 184 s while its memory above the data grew from
0.6 GB to 3.0 GB" (`run-time-and-memory.md:122-124`). The 0.6 GB is the `n_jobs=1`
configuration. Suggested wording: "...took 184 s but held 3.0 GB above the data against 0.6 GB,
with CatBoost at 500 iterations on 4 cores (2026)."

### Residual nits

- R6: `rows([])` and `rows(3)` raise `IndexError`, and a float index is not refused with a
  `TypeError`. No caller does either.
- R10, R11, R12: as in the table.

## Docs waiver for `cv-tmle.md` and `data-design.md`

The proposed reason is "result-neutral change to where the outcome design's bytes live; neither
page describes memory or the design's storage". It is **true**.

- `PYTHONPATH=src python -m tests.docs_impact --worktree` still lists exactly these two pages as
  MISSING, through `_nuisance.py` (cross-fitting) and `causal_data.py` (data containers).
- A grep of both pages for memory, `n_jobs`, copy, `RowDesign`, `observed_rows`,
  `treatment_design`, `counterfactual_design`, `/dev/shm`, design matrix and `[A, W]` finds no
  storage claim. `cv-tmle.md:881-883` says serial and parallel runs agree exactly. That still holds:
  the backend test gives identical fingerprints, and review 1 checked the bytes of all 14 `FITS`.
  The "copy" hits in `data-design.md` are about user-made columns and `dataclasses.replace`.
- The boolean-index change does not touch either page: `RowDesign` is internal and appears in
  neither.

"Result-neutral" is accurate. Every fit-identity and row-identity test passes, and the only new
behavior (boolean index) has no caller.

## Run here

- `tests/unit/test_counterfactual_row_designs.py` + `test_composite_missing_data.py`
  (`-n 4 --dist loadgroup`): 210 passed.
- `test_documentation_runtime.py -k run-time`: 1 passed.
- `test_documentation_prose.py` + `test_documentation_links.py`: 7117 passed.
- `test_test_tiers.py`: 3 passed.
- `ruff check src tests docs`: clean. `ruff format --check .`: 3358 files already formatted.
- `mypy src/cleverly/data/causal_data.py src/cleverly/estimators/_nuisance.py`: clean.
- Mutation controls, run on a scratch copy of the package: chunk seam (3 failed), `np.hstack`
  gather (1 failed), boolean conversion removed (1 failed).
- Not run: the full fast suite and `nox -s docs`. The implementer must run both before the PR.
  Review 1's blockers were exactly the failures a fast-suite run would have caught.
