# X346 part A: check of the independent review

Checked: the [review](independent-review.md) of `d28908bc0`, judged at the branch's present head `d88c3254`, merge base `581e1a3a`.
Environment: the locked one, Python 3.13, NumPy 2.5.4, pandas 3.1.1, polars 2.1.0, pyarrow 26.0.1, scikit-learn 1.9.1, one BLAS thread.
Scripts are the `change_*.py` files in [evidence-review/](evidence-review/). [change-fix.patch](evidence-review/change-fix.patch) was tried on a scratch copy and is not reviewed code.

**0 blockers, 0 majors, 4 minors, 1 not a defect. One minor is closed at `d88c3254`. The hold is lifted.**

| finding | their rating | verdict | checked severity | new or older | must close before the merge |
| --- | --- | --- | --- | --- | --- |
| 1 a prepared container follows the caller's array | blocker | partly confirmed: only for a container built by hand | minor | older | the sentence, yes; no code |
| 2 metadata that cannot be pickled stops a study | major | confirmed | minor | **new** | yes, one line |
| 3 a small Arrow slice copies its whole buffer | major | confirmed at `d28908bc0`, closed at `d88c3254` | minor | new | closed |
| 4 the writing-learner test passes without the fix | minor | confirmed | minor | new | yes, the test |
| 5 an object treatment holds mutable labels | minor | behaviour confirmed, no fit accepts it | not a defect | older | no |

## 1. A prepared container

The review swaps an array into a container with `dataclasses.replace`. The next estimate then follows an edit of that array, on main and on the branch alike:

| how the container was built, ATE before and after the edit | main | branch |
| --- | --- | --- |
| `CausalData.from_arrays` | 1.1962, 0.3000 | 1.1962, 1.1962 |
| `with_outcome` | 1.1962, 1.1962 | 1.1962, 1.1962 |
| `dataclasses.replace(data, outcome=y)` | 1.1962, 0.3000 | 1.1962, 0.3000 |

It is not a blocker. Every documented way to build a container copies. The class says "Build one with `from_frame` or `from_arrays`", and the user guide never
builds or edits a container by hand. The one route left needs a caller who fills in a dataclass field, keeps the array, and then edits it. The branch makes no such case worse than main.
The plan chose a view in step 5 because the library itself replaces fields in its refit loops.

What is wrong is the sentence in `docs/architecture-invariants.md`: "An edit of the caller's frame or arrays after a container is built must not move a later estimate" has no exception. **Fix:** add

> `freeze_arrays` takes a view, not a copy. A container or record made by its constructor or by `dataclasses.replace` therefore shares the arrays it was given, and library code that does so hands over arrays of its own.

A copy where a study takes a prepared container would also close it, at the price of one copy of the data for each study. I do not recommend it: `TMLE.fit(data)` would stay open.

## 2. Metadata that cannot be pickled

Confirmed at `d88c3254`: main builds the study, the branch raises `PicklingError`. It needs three things together: an Arrow-backed pandas column, that no role uses, in a frame whose `attrs` hold
something that pickle refuses, such as a lambda. Ordinary `attrs` (text, numbers, dicts) work, and an `attrs` that holds a lock fails on main too, because pandas copies it. The failure is loud and no number is wrong, so it is minor.
It is a new failure on valid data, and one line closes it, so it closes before the merge.

**Fix tried:** pickle the column's array instead of the Series, which carries the metadata: `_through_pickle(native.iloc[:, index].array)`. With the new test in the patch:
fails on `d88c3254`, passes with the fix. An Arrow extension type defined inside a function still cannot be pickled in a pandas column. That is left alone.

## 3. A small slice of a large Arrow table

Confirmed at `d28908bc0`: 200 rows cut from 2,000,000 cost 56 MB for a moment and 16 MB kept. Three things lower the rating. Main's study keeps the same 16 MB alive through the caller's buffer, and main's saved study is the same 16 MB.
Polars and Arrow-backed pandas slices were compact already. No number moves.

`d88c3254` sends an Arrow table through an IPC stream. The peak is now 0.5 MB and the saved study falls from 16.0 MB to 12 kB, smaller than main's. Its test, `test_the_copy_of_an_arrow_slice_holds_only_its_rows`, covers it. Nothing is left to do.

## 4. The writing-learner test

Confirmed: `test_a_learner_that_writes_to_its_input_leaves_the_covariates` passes on main, because the outcome learner gets a design of its own. The plan asks that every new test fail on main.

The defect it should witness is real, and is worth more than the review says. On main a treatment learner that writes to its prediction input shifts the study's covariates, and **a later estimate by another learner moves**, from 1.1961680 to 1.1961694
(`change_later_estimate.py`). On the branch it does not. **Fix:** the patch uses a treatment learner that shifts its input in `predict_proba`. That test fails on main and passes on the branch.

## 5. Mutable treatment labels

A column of zero-dimensional arrays does stay mutable inside the container. No fit gets that far: `ContinuousSurvivalTMLE.fit` stops with `TypeError: unhashable type`, on main and on the branch. No change.

## What the review did not try

| check | result |
| --- | --- |
| estimate, variance, standard error and influence curve of all 253 sweep kinds (850 estimates), main, `d88c3254` and the tried fix (`change_kind_values.py`) | equal bit for bit |
| memory shared between any container array of the 253 kinds and any frame or array handed to a public entry (`change_shared_with_caller.py`). In five kinds the probe saw no input | none; the same probe finds sharing on main |
| unused columns of 9 polars and 7 Arrow types, the Arrow ones in a table and in pandas (`change_column_types.py`) | all build, but for the type defined inside a function |
| replicate weights with an `rscales` array, both forms, edited afterwards (`change_replicates.py`) | nothing moves; on main the outcome and treatment do |
| a treatment rule that writes to the covariates it is given | refused on main and on the branch alike |
| time and peak memory of a `TMLE` fit at n = 100,000 with 20 covariates, in sample and cross-fitted | 82.6 MB peak on both; times within the noise of a shared machine |
| the five test modules that the change edits besides its own | 220 passed |

I did not run the fast suite. CI does.

## Recommendation

Part A is sound. Apply the patch (one line of code, two tests) and the sentence of finding 1, then open the pull request.

**No repeat is due.** No blocker or major is left. The fix changes no estimate, label or refusal of the library: it restores a study that main builds, and its test fails without it.
