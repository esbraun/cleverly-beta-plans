**Verdict: merge after fixes.** Counts: 0 blocker, 2 major, 7 minor.

Reviewed part B at `002977eb0`. Python 3.13, scikit-learn 1.9.1, one thread. Python 3.11 and 3.12 were not run. Scripts are in [evidence-review-b/](evidence-review-b/).

## Verified, no finding

- **Plan.** Part B steps 1 to 4 and part A step 7 are built, and nothing outside them changed. `fits_a_copy` is on every entry that the plan lists.
- **No number moves.** All 253 sweep kinds were fitted with the copy and with sharing restored, in one process. The estimates, variances and influence curves
  of the kinds that have them, and the summaries of the others, are equal bit for bit (`p9.py`).
- **The three differences from the plan are right.**
  - The `self is _RUNNING.get()` shortcut lets no object of the caller's through: a caller cannot hold the running copy before the fit starts. A subclass of
    `TMLE` that calls `super().fit` twice gets two copies. The one way to share is minor 4.
  - A fit that never extends the memo loses no identity. `estimate` puts the method and the question in the memo before the fit, and the result's estimator and method hold one learner.
  - A learner without `get_params` is refused only where it is used, with the same message as with sharing. The plan's "used or not" would have added a refusal.
- **Copier.** These work: a list that holds itself, a generator shared by two roles (same estimate as with sharing), frozen learners in pipelines, stacking, voting and
  `SuperLearner`, an object array as `hazard_library`, pandas, polars and Arrow frames and series, masked and structured arrays. Eight fits in four threads
  gave eight copies and one estimate. An exception in a learner leaves both context variables at `None`.
- **Sibling entry points.** `rank_exposures`, `LTMLE`, `TMLE.fit`, `CausalData.from_frame` and `from_arrays` keep none of the lists or learners tried. `StudyProtocol` turns its lists into tuples.
  Trials with external data go through `estimate`. An assessment cache key reads the content of an argument, not its identity.
- **Mutations that the tests catch:** no copy in `identify` (5 fail), `_thawed` disabled (2 fail), `_INSTALLED` emptied (1 fails).
- **Tests run.** `test_settings_ownership.py`: 341 passed. `test_crowded_fits_registry.py` and `test_continuous_longitudinal.py`: 179 passed. Ruff passes. The example in `results-assessment.md` runs.
- **Cost.** The copy is 0.31% to 0.34% of a refit at n = 600 in sample, with linear regression and logistic regression. The limit is 1%.
- **Waivers.** A search of 14 waived pages for text on kept, cloned or shared learners found nothing that the change makes false. Those of `refutation.md`, `longitudinal-tmle.md` and
  `nuisance-learners.md` were read against the text found. `docs_impact` against main's merge base misses three pages, all waived in part A's body.
- `co_qualname` exists from Python 3.11, the oldest supported version.

## Findings

### 1. Major: a frozen learner in a dict inside a learner is still the caller's

`src/cleverly/learners/_settled.py:180`. `_thawed` looks into lists, tuples, sets and learners, but not dicts. scikit-learn clones a dict item by item and returns a `FrozenEstimator` as it is.

Input: a user's learner that averages a dict of learners, `ByName({"prior": FrozenEstimator(model), "ridge": Ridge()})`. Then `model.fit(...)` on other rows.
Run `evidence-review-b/p2.py`:

```
dict of learners, one frozen -> fit -1.4194, refit before the change -1.4194, refit after it -2.0282
```

`GridSearchCV(..., {"regressor": [FrozenEstimator(model), Ridge()]})` keeps the caller's model the same way (`p8.py`). This makes three statements false: the docstring of `_thawed`, the plan's "at any depth", and
`collaborative-tmle.md:433`, "This holds for every learner argument".

The same gap holds for a user's prefitted wrapper whose `__sklearn_clone__` returns `self`, which is scikit-learn's own hook for this: the refit moves from -1.5343 to -2.0949.
No page lists it as shared.

**Fix:** add a dict branch to `_thawed`. Tried by patching, it stops the first movement (`p12.py`). Also deep-copy any part whose class defines `__sklearn_clone__`, or list that case
as shared in the docstring and in `results-assessment.md`. Add a dict case to `test_a_frozen_model_fitted_again_moves_no_refit`.

### 2. Major: two behaviors have a test that cannot fail

- **The study's design.** `test_a_design_edited_after_the_study_is_built_leaves_the_study_alone` calls `own_copy(design, {})` and builds no study. With the copy taken out of
  `CausalStudy.__init__` (`src/cleverly/study.py:7204`), all 341 tests still pass, the sweep included. The behavior is then broken: after `out.pop()`, `study.design.outcome` is `['E1']`
  and not `['E1', 'E2']` (`MUT=nodesign`, `p6.py`).
- **A fit inside a fit.** `test_a_fit_inside_a_fit_copies_its_own_settings` says that the copies handed to a fit are not those of a fit that a learner starts. Its outer fit is handed no copies.
  When the wrapper does not clear `_HELD`, all 341 tests pass, yet two nested fits inside one `estimate` then share one learner (`MUT=leakheld`, `p4.py`: 1 distinct learner, against 2 as built).

**Fix:** in the first, build a `CausalStudy` on a two-period survival frame (`p6.py` has one), pop the list, and read `study.design.outcome`. In the second, run the outer fit through
`CausalStudy.estimate` with the inner learner also as an outer setting, use two folds, and assert that the kept learners differ.

### 3. Minor: some shared inputs are in no user-facing list

- `src/cleverly/learners/_settled.py:124`. A regimen given as `pd.array([1, 1])` or `array.array` is accepted and stays shared. After `regimen[1] = 0` the next estimate of the same effect moves from 0.7900 to 0.7777
  and the refit follows. The module docstring covers this in general terms, but `results-assessment.md` names only "an object of a class of your own", `UserDict` and `SimpleNamespace`.
- `:81`. An object array or object Series is copied, but its items are not: a learner or list in it is the caller's. Dict keys are not copied either. The docstring mentions neither. No public setting that keeps such an array was found.

**Fix:** copy pandas extension arrays and `array.array` with `copy.copy`, run `own_copy` on the items of an object array, and add what remains to both lists.

### 4. Minor: two kept results can share a copy

- `src/cleverly/validation/refute.py:6528`. The memo of `settles_once` is active while the `progress` callback runs. Three `result.estimator.refit(...)` results kept by a callback share one learner.
  Changing it on the first moves a refit of the second from 1.3314 to 1.3566 (`p4.py`). `results-assessment.md` says that such a change reaches "no other result of the study".
- `src/cleverly/learners/_settled.py:291`. A subclass that runs `super().fit` inside a hook of its own fit, and keeps that result, shares the whole estimator with the outer result (`p2.py`, "aux fit in hook").

**Fix:** clear the memo around the callback. For the second, one sentence in the docstring of `fits_a_copy` is enough.

### 5. Minor: a collection with a constructor of its own now stops the fit

`src/cleverly/learners/_settled.py:160` and `:107`. A tuple subclass whose constructor takes two arguments, with a list inside, raises `TypeError: __new__() missing 1 required positional argument` from the copier, before the fit
starts (`p11.py`). A set subclass does the same in `own_copy`. A dataclass that derives from the package's and refers to itself ends in `RecursionError` (`p1.py`), because its copy enters the memo after its attributes.

**Fix:** when rebuilding fails, keep the value, as for a learner that cannot be cloned. Enter the copy of a settings object in the memo before its attributes.

### 6. Minor: the new heading takes over two paragraphs of the results page

`docs/user-guide/results-assessment.md:82`. "What a result keeps" was put in the middle of the section on the results table. The paragraphs on `result.parameter_keys` ("as the `treated` line above does") and `result.estimate`
now stand under it, where they do not belong.

**Fix:** move the new subsection below them, just before "Save and load a result".

### 7. Minor: copying a slice of an Arrow column copies its whole buffer

`src/cleverly/utils/frames.py`, `own_series`. A 10-row slice of a chunked array of 1,000,000 floats gives a copy of 8 MB. Part A fixed this for tables with an IPC stream.
The docstring, "by the rules of `own_frame`", is not true here.

**Fix:** put the column in a one-column table and call `own_frame`.

### 8. Minor: small gaps in the tests

- `test_each_change_would_move_a_refit_that_shares` leaves out "a user's own method class" with no reason. The control works for it: 1.3314 becomes 1.3565 (`p7.py`).
- `architecture-invariants.md` says that `fits_a_copy` is the outermost decorator. No test holds the order: `test_every_fit_entry_copies_its_estimator` passes when `records_fit` is put outside it on `TMLE` or `MediationTMLE`.
- With the `_RUNNING` shortcut removed, all 341 tests pass, so "copies nothing again" has no test. Only time and memory depend on it.

**Fix:** drop the filter, compare the entry's own `co_qualname` for every decorated entry, and count the clones in one fit with a bootstrap.

### 9. Minor: two paragraphs were not wrapped again

`docs/technical-reference/continuous-time-survival.md:615` and `docs/technical-reference/validation-methods.md:5467` have lines of 117 characters.

**Fix:** wrap them.

## Remediation, `d2798f322`

| finding | decision |
| --- | --- |
| 1 | fixed: dicts are searched, and a learner with a `__sklearn_clone__` of its own is deep-copied. Tests: a dict of learners and a prefitted wrapper |
| 2 | fixed: the design test builds a study, and the nested fits run inside `estimate` with the shared learner as a setting |
| 3 | fixed for extension arrays, `array.array` and the items of an object array; dict keys and objects in a frame's cells are listed as shared in the docstring and the user guide |
| 4 | fixed for the callback, with a test; the hook of a subclass is stated in the docstring of `fits_a_copy` |
| 5 | fixed: such a collection is kept, and a settings object enters the memo before its attributes |
| 6, 7, 9 | fixed |
| 8 | fixed: the filter is gone, the decorator must be outermost, and `IPSI` must copy once |

After the fixes all 253 kinds (850 estimates) equal the same code with sharing restored, bit for bit. The copy is 0.32% to 0.34% of a refit at n = 600.
