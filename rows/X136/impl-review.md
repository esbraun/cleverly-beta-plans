# X136 Part A implementation review

Verdict: **fix then ready**.

Commit reviewed: cleverly-tmle `a1c7f039` (branch `x136-a`, pushed as
`claude/project-thread-8jhxx3`), diff `b6eec15a..a1c7f039`. Plan: `rows/X136/plan.md` rev 2.
Environment: numpy 2.5.4, joblib 1.6.0, `cleverly.__file__` in `/home/user/x136-wt/src`.

Counts: 2 blockers, 2 majors, 5 minors, 3 nits.

The library change itself is result-neutral as far as this review could find. Every consumer
of the outcome design gets the same bytes, dtype and memory order (see "What was checked"). Both
blockers are fast-suite failures that the implementation did not run. One is a witness the
change bypassed. The other is a docs example that does not run.

## Findings

### 1. Blocker: the E11 fill witness no longer reaches the outcome design, and the fast suite fails

`tests/unit/test_composite_missing_data.py::test_e11_the_fill_value_of_an_unrecorded_row_changes_nothing`
fails in all 4 parametrizations:

```
PYTHONPATH=src pytest -q -n 4 tests/unit/test_composite_missing_data.py
4 failed ... test_composite_missing_data.py:566: AssertionError: assert 0.0 > 1e-06
```

The test varies the fill by patching `CausalData.treatment_design` (`_filled_with`, `:505-513`).
After A1 the outcome step calls `observed_rows(..., missing_as=fill)` (`_nuisance.py:3162`), so
the patch reaches only the missingness design. The outcome predictions at unrecorded rows no
longer move with the fill, and the nonzero guard at `:566` fails. The guard is working as
designed. The cause is confirmed by a mutated copy where `observed_rows` returns
`treatment_design`: there the 4 cases pass.

Remediation: in `_filled_with`, patch `observed_rows` the same way as `treatment_design`, or patch
both. Keep the `> 1e-6` guard. Deleting or loosening it would let the test pass for the wrong
reason. Then run the fast suite (`pytest -q -n 4 --dist loadgroup`, in parts if needed), which
the handoff gate requires.

### 2. Blocker: the new docs example raises `NameError` in the fast tier, and it departs from the page's API convention

```
pytest -q tests/unit/test_documentation_runtime.py -k run-time-and-memory
Failed: docs/user-guide/run-time-and-memory.md:131 raised NameError: name 'method' is not defined
```

`run-time-and-memory.md` is registered with the `_EFFECT` prelude
(`test_documentation_runtime.py:323`), so every fence runs. `method` is defined nowhere. The page
says "Pass it [`n_jobs=`] to `estimate`" (`:94-95`), and `settings.md:157` lists `n_jobs` as an
`estimate` keyword. So "a method whose Runtime sets n_jobs=4" is also not how the page sets it.

Remediation: use the page's convention with explicit learners. The default library costs
minutes in the fast tier. This version runs against the prelude in 0.3 s and gives the serial
psi bit for bit (checked):

```python
import joblib
from sklearn.linear_model import LogisticRegression

with joblib.parallel_config(backend="threading"):
    result = effect.estimate(
        outcome_learner=LogisticRegression(max_iter=1000),
        treatment_learner=LogisticRegression(max_iter=1000),
        n_jobs=4,
    )
```

### 3. Major: the chunked gather has no witness, and two mutations of it survive the whole module

`RowDesign._gather` (`causal_data.py:335-365`) is this row's code. Two parts of it are not
witnessed:

- **Chunk boundaries are never exercised.** `step = 8 MiB // (p * 8)` rows. In every test the
  step is larger than the rows gathered. In the memory fit, n = 20,000 and p = 50, so the step
  is 20,971 rows against 13,333 training rows. The row tests use p = 3. So the loop always runs
  once. Mutation `chunk = index[start : start + step - 1]` survived:
  `tests/unit/test_counterfactual_row_designs.py`, 60 passed. In production the loop runs more
  than once whenever a fold's covariate rows exceed 8 MiB, which is every fit the change is for.
  Run directly with `_GATHER_BYTES` at 1 byte, 7 rows, n-1, n and n+1 rows of covariates, the
  current code is correct (0 mismatches over 6 index kinds, including reversed and negative
  indices, for the observed and counterfactual designs). The gap is the missing witness, not a
  bug.
- **The no-stacked-transient claim is unwitnessed.** Plan section 2 and the `_gather` docstring
  justify the chunking: A1 without it read worse than main at R0 `n_jobs=4`. Reverting `_gather`
  to `np.hstack` of gathered blocks leaves the memory witness unchanged. Peak lazy is 35.0 MB and
  full is 43.2 MB, with (full - lazy)/design = 1.000 in both builds, 3 warm repeats each. The
  learner's own copy (`LinearRegression` centering) sets the peak at this size, so the test
  cannot see the transient.

Remediation:

- Parametrize `test_rows_are_the_full_designs_rows` and
  `test_observed_rows_are_the_observed_designs_rows` over a monkeypatched `_GATHER_BYTES`: one
  row per chunk, and a step that does not divide the index length.
- Add a tracemalloc bound on `RowDesign.rows(index)` itself at a size where the covariate rows
  are well above one chunk, for example `_GATHER_BYTES` patched to 64 KiB with n = 20,000 and
  p = 50. The bound: peak ≤ output bytes + one chunk + slack. Run the hstack revert once as its
  mutation control.

### 4. Major: two docs claims lack their conditions and durable evidence, and one compares the wrong quantity

`.claude/rules/documentation.md` asks for "a source, a test or artifact, or the condition it
needs" for each material claim.

- "CatBoost on four threads with `n_jobs=1` ran as fast as CatBoost on one thread with
  `n_jobs=4`, with a fifth of the memory" (`run-time-and-memory.md:121-124`). X150-F8 reads
  191.0 s against 183.5 s, and 0.57 GB against 2.98 GB **above the data** (2.0 against 10.5
  designs). Those figures are from main `7fec4e78`, with CatBoost at 500 iterations on 4 cores.
  "A fifth of the memory" reads as total memory, and the input data is not in that ratio. "As
  fast" is 4% slower.
- "the default learner library took about three times as long this way" (`:138-139`). The only
  source is the plan section 1 probe: n = 5,000, p = 20, `n_jobs=4` on 4 cores, 117-150 s against
  395-405 s, so 2.7 to 3.4 times. Its scratch (`/tmp/x136`) was not kept. The page gives no size,
  core count or job count.

Remediation:

- Write "about as fast (184 s against 191 s) with a fifth of the memory above the data". Name
  the setting: CatBoost at 500 iterations, four cores.
- Give the condition of the slowdown: 5,000 rows, 20 covariates, four jobs on four cores.
- Record both probe specs and outputs in the plans repo, next to `audit-evidence-X150.md`, so the
  claim has an artifact behind it.

### 5. Minor: "one shared copy of the covariates" is false while a mechanism step runs on `[A, W]`

The missingness step (`_nuisance.py:3083-3094`) and the intermediate step (`:3120-3129`) still
pass the `treatment_design` ndarray `[A, W]` with counterfactual `RowDesign`s over `W`. On a
process pool those steps therefore send two covariate copies, as the outcome step did on main.
The docs sentence (`run-time-and-memory.md:117-119`) does not hold for fits with missing
outcomes or an intermediate.

Remediation: either build those designs with `observed_rows(...)` too (same validation, and the
same bytes by the row tests), or say "for the outcome model" in the docstring and docs. The first
option is cheap and would also make the `del` statements unnecessary.

### 6. Minor: `_gather` silently mis-shapes a boolean mask that selects one row

`rows(index)` now calls `_gather(np.asarray(index))` and sizes its output by
`index.shape[0]`. Results against the old `full[index]`:

- A boolean mask selecting exactly 1 row returns `(n, width)` copies of that row, where the old
  code returned `(1, width)`. Probe output: `bool-1 shape (601, 5) expected (1, 5) equal False`.
- A boolean mask selecting more rows raises `ValueError`.
- `[]` and a scalar raise `IndexError`. The old `rows()` accepted all of these.

No current caller passes a boolean or a list. Every index is from `flatnonzero`,
`train[mask[train]]` or `Folds.test_index`. But the method's contract narrowed without a
refusal.

Remediation: convert a boolean index with `np.flatnonzero`, and refuse a non-integer or 0-d index
with a `TypeError`. Add an index-type case to the row test.

### 7. Minor: plan-review finding 10 asked for a vector-treatment case, and none was added

`observed_rows` branches on `treatment_kind == "vector"` correctly (`causal_data.py:1717`). No
test checks that a vector treatment returns `treatment_design(...)` byte for byte, or that an
all-categorical vector, which takes the `RowDesign` route, matches.

Remediation: add both cases to `_observed_cases`.

### 8. Minor: the cold-start margin of the new tracemalloc bound is about 0.19 design

`test_the_observed_design_is_not_held_whole` measures the lazy route first. In a fresh process
the first fit carries first-call allocations. A probe in a new process read (full - lazy)/design
= 0.791 on the first pair and 1.000 on warm pairs, against the 0.6 threshold. That leaves about
1.6 MB of slack against a library's first-call allocations, which can move with sklearn or numpy
releases. The test passed alone 3 of 3 times.

Remediation: run one discarded warm-up fit before the two measured ones, or measure the full
route first.

### 9. Minor: the docs PR needs waivers for two MISSING pages

`PYTHONPATH=src python -m tests.docs_impact --worktree` reports FAIL with
`docs/technical-reference/cv-tmle.md` and `docs/user-guide/data-design.md` MISSING. Neither
page describes design copies or `RowDesign`: a grep of `docs/` for `RowDesign`,
`counterfactual_rows`, "copy of the covariates" and `/dev/shm` hits only the new paragraph. So
both need only a `Docs-waiver:` line in the PR body, with that reason.

### 10. Nit: dead branch in `rows(None)`

In `causal_data.py:330-331`, `column = self.level if index is None else self.level[index]` sits
after the `index is not None` return, so `index` is always `None` there. Write
`self.level.reshape(-1, 1)`.

### 11. Nit: stale "counterfactual" wording

The `RowDesign` class docstring ("A counterfactual design matrix", "`counterfactual_rows` makes
one"), the `rows` Returns text, and the `Design` alias comment (`_nuisance.py:102-103`) still
describe only counterfactual designs. Name `observed_rows` too.

### 12. Nit: the thread-setting advice is measured for CatBoost only

The page says just above that `cleverly` limits gradient-boosting threads to one per fit. The new
paragraph advises LightGBM or XGBoost `n_jobs`. An explicit learner thread count overrides the
OpenMP limit for those libraries as far as their sources go, but this review could not check it
because neither is installed. "Learners written in Python ... run one at a time" also states a
mechanism the probe did not isolate. The default library's random forests are Cython and partly
release the GIL.

Remediation: say "an explicit thread setting on the learner is not capped by the thread limit"
only where measured, and soften the mechanism to "do much of their work while holding that lock".

## What was checked, and holds

- **Consumers of the outcome design and of `RowDesign`.** These were grepped across
  `src/cleverly` for `RowDesign`, `_design_rows`, `observed_rows`, `.rows(`, `design.shape` and
  `design[`. The only consumers are in `_nuisance.py`: `cross_fit_companion` (`design.shape`,
  `learner_for_rows(..., design.shape[1])`, `fit_on_rows`), `predict_all` (per-key and stacked
  `np.vstack`), the single-fold path (`rows(None)`), the fold plug-in rules (`_design_rows(...,
  None)` of counterfactual keys, unchanged), and the DR-TMLE foldwise companions
  (`_design_rows(matrix, own)`).
- **Memory order.** A fancy index of an ndarray returns C order, even for an F-ordered `[A, W]`,
  and `from_frame` covariates are F-ordered here. `_gather` returns C order. `rows(None)` calls
  the same `np.hstack` on the same blocks as `treatment_design`, so an F-ordered whole design
  stays F (probe, and the `_layout` asserts).
- **dtype.** The empty-parts `np.hstack` dtype equals the full `np.hstack` dtype for float64,
  float32, int64, int8 and bool covariates, crossed with no level, a float level and a float32
  array level. The bytes are equal in each case.
- **Index types and chunk boundaries** (production code): correct for int32, uint64, lists,
  negative and reversed indices, an empty integer index, and 6 chunk sizes. The broadcast
  treatment block, `missing_as` fill, NaN left, the intermediate column, the pickle round trip
  with an array level, and a vector treatment returning the ndarray were also checked.
- **Fit-level identity against the materialized route.** The 14 `FITS` cases now also
  materialize the observed design: single fold, process pool, dose response stacked and single
  fold, learned rule with an intermediate, foldwise DR-TMLE, AdaptiveIPTW and the others. The
  backend test gives identical fingerprints at serial, loky 2 and threading 2.
- **Mutation controls.** With `observed_rows` returning `treatment_design`, the memory witness
  and both routing witnesses fail, as plan section 5 says, and so do the 6 row cases and the
  dropped-Z control.
- **CI tier and budget.** The module is in the `every` tier (not in `ONCE`), and its new tests
  add about 8 s (slowest 3.1 s). The largest memory rise in the module is +65 MiB, far under
  `LIMIT_MIB = 1536`.
- **Tests run:**
  - `tests/unit/test_counterfactual_row_designs.py` + `test_keep_learners.py`: 339 passed.
  - `test_parallel_invariance`, `test_drtmle_crossfit`, `test_drtmle_missing`,
    `test_dose_response`, `test_learned_rule_intermediate`, `test_cde_diagnostics`,
    `test_outcome_screen`, `test_causal_data`, `test_super_learner_refit_and_simplex`: all
    passed. `test_composite_missing_data` had the 4 failures of finding 1.
  - 15 further modules that spy on `cross_fit_companion` or `fit_on_rows` (learned rule arms, in
    sample, optimal and stacked; crossfit leakage; constant target; OAT stack; reduced
    regressions; known mechanism; AdaptiveIPTW cache; strata refusals; summary accuracy; MTP
    joint tuning; OVB refusals; vector density): 635 passed.
  - `test_documentation_prose.py` + `test_documentation_links.py`: 7117 passed.
  - `test_documentation_api.py`, `test_test_tiers.py`, `test_docs_map.py`: 376 passed.
- **Lint and types.** `ruff check` and `ruff format --check` pass on the 3 changed Python files
  and the page. `mypy` on `src/cleverly`'s two changed files is clean. Its 4 errors are in the
  test module at lines 211-213 and 255, which predate the diff, and `tests/` is outside
  `[tool.mypy] files`.
- **Not run:** the full fast suite (per instructions) and `nox -s docs`. The implementer must
  run both before handoff (findings 1 and 2 show the suite was not run).
