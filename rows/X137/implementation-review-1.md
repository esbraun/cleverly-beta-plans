# X137 part 1, implementation review 3 (3b9fc051 against b8768726)

**Verdict: fix then merge.** Every number I could reach is bit-for-bit equal to b8768726 across 29 public-API configurations, and the saved artifacts are byte-identical apart from `created_utc`. All eight mutations I applied are caught. One finding breaks the plan's "nothing newly refused" claim (F1). The other findings are small.

## Findings

**F1 (major): the shared read-only history now reaches learners, so a learner that writes to its input fails where it used to fit.**
- Evidence: `longitudinal/data.py:3450` returns the cached array, which `_fit_cache.frozen` makes read-only inside `_fit_draw` (`estimator.py:8999`). `sequential.py:3507-3509` (`outcome_design`) hands that same object to the outcome learner.
- Failure: `/tmp/x137/review3/ro.py` uses a classifier that centres `X` in place (`X -= mu`). LTMLE with `survival_model="iterated_mean"` fits on b8768726 (psi 0.1527 on 1 fold, 0.1548 on 3 folds). On 3b9fc051 both fold counts fail with `ValueError: output array is read-only`. The hazard model is unaffected.
- This contradicts plan section 1 ("Nothing is refused that was accepted"). Section 4 of the plan admits it ("a learner that wrote to its input would raise rather than corrupt"). On the baseline, though, nothing was corrupted, because each call got a fresh array. The new error is also opaque, where CLAUDE.md asks for an explicit, explained refusal.
- Remediation (choose one and record it in the plan and PR):
  - (a) At the learner boundary (`fit_learner`, `predict_mean` and `predict_probabilities`), pass `np.array(X)` only when `not X.flags.writeable`. The copy lasts one call, so the peak saving at the fit's records stays.
  - (b) Catch the read-only `ValueError` around learner calls and raise a `CapabilityError` that says the learner must not modify its input.
  - (c) Drop the claim, and document the contract in `covariate_history`'s docstring, the learner docs and the changelog.

  Option (a) keeps the analysis-preserving claim true.

**F2 (minor): plan section 4 promises a dead-cell witness inside `direction` that the tests do not have.**
- Plan section 4 says: "A `full` cell at the last node drives `survival` to 0 inside `direction`; the result equals `_old_direction`."
- `test_a_ratio_past_the_last_survivor_is_zero` (`test_survival_memory.py:503`) tests only `_per_survivor_into` on a contiguous array. Inside `direction`, `out` is a negative-stride `np.flip` view (`hazard.py:2908-2912`).
- It does fail when the zeroing is dropped (mutation M1). However, no end-to-end witness catches M1, because the walk fixtures have no dead cells.
- Remediation: add the `direction` against `_old_direction` witness on a state with a `full` cell, as the plan says. Otherwise, amend the plan.

**F3 (minor): two docstrings went stale.**
- `_nuisance.py:1671-1674` (`_design_rows`) still says "of a matrix or of a RowDesign". It now dispatches on "not an ndarray", which covers any `RowSource`, including `StackedRows`.
- `covariate_history` (`data.py:3432-3442`) does not say that inside a fit the result is shared and read-only. Callers need that fact (see F1).
- Remediation: one sentence in each.

**F4 (nit): `StackedRows.rows` takes a boolean mask silently and returns wrong rows.**
- At `pooled_hazards.py:243-247`, `index % n` on a bool array gives 0 and 1.
- No current caller passes a mask: `cross_fit_predictions` passes `flatnonzero`, `train[mask[train]]` or `test` (`_nuisance.py:1488`, `1515`). `RowDesign` takes masks, though, so a later caller could assume `StackedRows` does too.
- Remediation: `if index.dtype == bool: index = np.flatnonzero(index)`, or an assertion.

**F5 (nit): the cross-fitted memory bounds leave some slack.**
- The bounds are 0.4 and 0.6 stacks against measured 0.005 and 0.22, so a regression of about 0.35 stack would pass.
- They are not tuned to a regression: the controls breach them by 5 to 10 times. My M7 (gather through `self.rows()[index]`) breaches all four.
- Remediation (optional): tighten the bounds to 0.25 and 0.45.

**Checked with no finding:**
- **Aliasing:** `HazardState.__post_init__` (`hazard.py:1048-1086`) writes only arrays it allocated. `direction` writes only `inner`, `weighted`, `expected` and `out`, and the read-only state witness plus my M6 (writing into `incidence`) confirm it.
- **History writers:** no reader in `src/` writes to the history or to views of it. I checked `sequential.py:3507`, `data.py:3517`, `3559` and `3654`, `riesz/longitudinal.py:236` and `852`, and `refute.py:1448`. Frames built from it are copied by pandas through narwhals; I checked this directly.
- **Memory layout:**
  - Fancy and boolean indexing of an F-ordered stack return C order, which matches `rows(index)`.
  - `history_design` always returns a contiguous `hstack`, so the F/C rule in `rows(None)` is complete.
  - The in-place quotient is guarded on C-contiguous logits.
  - `1.0 + x` and `x + 1.0` give the same IEEE result.
- **The different-designs `RuntimeError`:** `refuse_pooled_designs` runs first on both routes (`estimator.py:7939`, `hazard.py:1711`). A time-varying panel with pooling raises the same `CapabilityError` on both trees, for both models.
- **Handoff:** I tracked the start state with a weakref. On `one_step` it is alive at the first `direction` call and dead from the second call on (222 calls). The per-horizon algorithm keeps it, as it must. No caller reads `start` after the handoff (`hazard.py:4208`, `4389`).
- **loky:** `StackedRows` pickles through its `__slots__`. The `n_jobs=2` A/B results are equal.

## Tests, mutations, lint

- **Targeted tests on the candidate:** 60 passed (`test_survival_memory`, `test_hazard_pooled`, `test_longitudinal_pooled_censoring`). 411 passed (riesz-longitudinal, `sdr_e2e`, `longitudinal_data`, `sequential_design`, `hazard_time_varying`, `keep_learners_longitudinal`).
- **Mutations** (copied tree at `/tmp/x137/review3/mut`; each run of `test_survival_memory.py`):

| mutation | caught by |
| --- | --- |
| M1: drop `out[~alive] = 0` | `test_a_ratio_past_the_last_survivor_is_zero` only |
| M2: `rows(None)` always in C order | stacked-rows test with the F-ordered `(37, 4)` design |
| M3: history made writable again | shared/read-only test |
| M4: `exp` written into writable logits | all 4 walk witnesses |
| M5: wrong time column | 13 tests |
| M6: `direction` writes into `incidence` | all 4 walk witnesses |
| M7: gather through the whole stack | all 4 pooled memory bounds |
| M8: history built as two copies | `test_the_history_is_built_once` |

- **Edits to existing tests:** `test_keep_learners_longitudinal.py:358` and `test_longitudinal_pooled_censoring.py:159` only add `.rows()`. Nothing is weakened.
- **Lint and typing:** `ruff check` and `ruff format --check` are clean on the 7 changed files. Project `mypy` reports no issues in 341 files. The tests are outside mypy's `files`.

## A/B (one venv; baseline at b8768726 against the candidate; n = 1,500, 5 nodes, 5 covariates)

The script is `/tmp/x137/review3/ab.py`. It walks every numeric array and scalar reachable from the result (`estimates`, `repeats`, `fits`, `steps`, hazard records, `simultaneous`, `config`) and compares with `np.array_equal(equal_nan=True)`.

| configuration (LTMLE; hazard runs use `targeting="one_step"`) | fields | result |
| --- | --- | --- |
| iterated_mean, node-wise, folds 1 and 3 | 1019 / 1053 | equal |
| iterated_mean, pooled, folds 1 and 3, n_jobs 1 and 2 | 1018 / 1052 | equal (all 4) |
| iterated_mean, node-wise and pooled, 2 causes | 2001 / 2002 | equal |
| iterated_mean, node-wise and pooled, weights | 1054 / 1053 | equal |
| iterated_mean, node-wise and pooled, clusters (`id`) | 1143 / 1142 | equal |
| iterated_mean, time-varying, folds 3 and 1 | 1053 / 1020 | equal |
| hazard, node-wise, folds 1 and 3 | 1036 / 964 | equal |
| hazard, pooled, folds 1 and 3, n_jobs 1 and 2 | 1056 / 1059 | equal (all 4) |
| hazard, node-wise and pooled, 2 causes | 1361 / 1360 | equal |
| hazard, node-wise and pooled, weights | 893 / 1060 | equal |
| hazard, node-wise and pooled, clusters | 989 / 1150 | equal |
| hazard, time-varying, folds 3 and 1 | 4564 / 3799 | equal |
| hazard, pooled, 2 causes, 1 fold, n_jobs 2, weights | 1357 | equal |
| pooled with a time-varying panel, both models | n/a | same `CapabilityError` on both trees |

`serialize.dumps` bytes differ in every configuration. With the default hash seed, b8768726 itself is not byte-stable from run to run, because a frozenset in `SupportKey` is pickled in hash order. With `PYTHONHASHSEED=0` I compared the decompressed artifacts for iterated_mean node-wise on 3 folds and for pooled hazard with 2 causes. Each differs from the baseline in one field only, `provenance.created_utc`. The pickle structure and its object sharing are identical.

## Remediation (038e4660, 2026-12-07)

| finding | done |
| --- | --- |
| F1 major: read-only history reaches learners | Option (a): `learners._fitting.owned` gives `fit_learner`, `predict_mean` and `predict_probabilities` a copy (memory order kept) of a read-only array for the call. Witness `test_a_learner_may_write_to_the_shared_history` (1 and 3 folds) compares an in-place centring learner with one that centres a copy; dropping `owned` fails both. Measurement cells restarted on 038e4660, since the copy lasts each learner call. |
| F2 minor: direction dead-cell witness | `test_the_direction_past_a_full_cell_is_the_old_direction` (q and weight paths) runs `direction` on a state with a full cell against `_old_direction`, read-only. The numerator vanishes at dead cells, so dropping the zeroing passes it; the unit witness on `_per_survivor_into` stays the mutation control, and the test says so. |
| F3 minor: docstrings | `_design_rows` names any `RowSource`; `covariate_history` says the matrix is shared and read-only inside a fit and that learners get a copy. |
| F4 nit: boolean masks | `StackedRows.rows` takes a boolean mask (`flatnonzero`); the stacked-rows witness has a mask case. |
| F5 nit: bounds | Cross-fitted pooled bounds tightened to 0.25 (iterated mean) and 0.45 (hazard). |
