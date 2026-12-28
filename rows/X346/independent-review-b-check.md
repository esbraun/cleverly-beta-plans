# X346 part B: check of the independent review

Checked: the [review](independent-review-b.md) of `002977eb0`, judged at `d2798f32` and at the branch's present head `16edcbdd`, merge base `23f9b92d`, which holds part A and is "main" below.
Environment: Python 3.13, NumPy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0, one BLAS thread.
Scripts are the `part_b_*.py` files in [evidence-review/](evidence-review/). [part-b-fix.patch](evidence-review/part-b-fix.patch) applies to `16edcbdd`.

**0 blockers, 2 majors, 6 minors. One major is closed at `d2798f32`, the patch closes the other. The hold is lifted: no blocker is left. No repeat if the patch is taken unchanged.**

| finding | their rating | verdict | checked severity | new or older | must close before the merge |
| --- | --- | --- | --- | --- | --- |
| 1a a prefitted model in a dict stays shared | blocker | confirmed at `002977eb0`, closed at `d2798f32` | major | older: main does the same | closed |
| 1b a prefitted model that cannot be deep-copied stays shared, silently | blocker | confirmed, and a little wider than reported | minor | older | yes, the text; the patch has it |
| 2 items of an object array, an object Series, a `bytearray` | major | confirmed; arrays and `array.array` closed, the other two open | minor | older | no |
| 3 the learner label holds the address of a `RandomState` | major | confirmed | minor | **new** between two fits, older after a load | no |
| 4 the refute parity test cannot see a changed number | major | confirmed; the design test beside it is closed | major | **new** | yes, in the patch |
| 5 `Series.attrs` that cannot be copied stop a regimen | minor | confirmed, closed at `16edcbdd` | minor | **new** | closed |
| 6 a longitudinal bootstrap copies a prefitted model per draw | minor | confirmed, closed at `16edcbdd` | minor | **new** | closed |
| 7 compatibility notes | minor | partly: the notes are in [pr-body.md](pr-body.md), the guide's list was not complete; closed at `16edcbdd` | minor | new | closed |

## 1. Prefitted models

The outcome regression is fitted again on 60 rows with doubled outcomes. The fit gave −1.5343. The refit then gives:

| where the prefitted model sits | main | `002977eb0` | `d2798f32` |
| --- | --- | --- | --- |
| alone, or in a `TransformedTargetRegressor` | −2.0949 | −1.5343 | −1.5343 |
| in the grid of a search, as a dict or a list of dicts | −2.0949 | −2.0949 | −1.5343 |
| in the grid, as an object array | −2.0949 | −1.5343 | −1.5343 |
| alone or in a grid, its model holding a lock | −2.0949 | −2.0949 | −2.0949 |

**1a is not a blocker.** Main is wrong in every row, so part B made none of them worse. A user meets it only by searching over models fitted beforehand,
fitting one of them again in place, and then refitting the old result. The stored estimate never moves. It is a major because the change claims this case.
`d2798f32` closes it, and its new test covers the dict.

**1b.** The deep copy fails, and the fallback keeps the caller's *whole* learner. So an ordinary edit moves the refit too: with a vote of such a model
and a `Ridge`, `set_params(ridge__alpha=1e4)` moves it from −1.4194 to −1.6268. With a copyable model it stays. Such a result cannot be saved either, on main or here.
It takes a fitted model that holds a lock or a handle, so it is minor, but `collaborative-tmle.md` says the copy holds "for every learner argument", and the guide names only learners that `clone` refuses. `clone` accepts this one.

The patch shares only the model that cannot be copied, keeps the clone of the rest, and says so in both pages and the docstring. No warning: the model is harmless until its
owner fits it again, and a warning would reach every user of one, at every refit.

## 2. Object items

Numbers of the regimen `[1, 1]` after its second entry is set to 0. Before, 0.7900.

| given as | main | `d2798f32` |
| --- | --- | --- |
| list, integer or object array, integer Series, polars Series, `array.array` | 0.7777 | 0.7900 |
| object Series whose items are 0-d arrays | 0.7777 | 0.7777 |
| `bytearray`, `memoryview` | 0.7777 | 0.7777 |

Nobody declares treatments in the last two rows' forms. The guide lists an object in a cell of a frame as shared, which covers the first. `bytearray` needs one word beside `array.array` in `own_copy`, if the builder wants it.

## 3. The learner label

Two fits with one `RandomState(7)` give equal configurations on main and unequal ones here. The address is in the text on main too, and there a save and a load already change it.
`FitConfiguration.learners` is "a record of the fit, not a scope axis", so no calibration row, verdict or printed report reads it. In a refutation report of such a fit the address does not appear.
A later fix: write the algorithm and a digest of the state.

## 4. The parity test

Confirmed. The test compares `str(answer)`, which is `RefutationResult(ate, 3 tests, no pass or fail)`. Adding 1 to each placebo draw leaves it equal.
The claim itself holds: all 32 fields of the three tests are equal between one shared copy and one copy per refit.
The patch compares `answer.tests`. As a control, the shared copy's `RandomState` was advanced by one draw: the old test passes, the new one fails.

The design test now builds a real study. With the copy in `CausalStudy.__init__` taken out it fails, as it should.

## 5 to 7

- **5.** Main fits, `d2798f32` raises `TypeError: cannot pickle '_thread.lock' object`. `16edcbdd` builds the column from its array, and fits.
- **6.** Four draws with a 32 MiB prefitted model: 0 copies on main, 5 at `d2798f32`, 1 at `16edcbdd`. The peak is 0.5, 64.5 and 32.5 MiB. The one copy is the result's own.
- **7.** `identified_effect == effect` raises `ValueError` for an array regimen, as the notes in the pull request body say. This project has no changelog file, so that is their place. The guide's list now has the missing entry.

## Beyond the review

- `16edcbdd` makes the refits inside a fit read the copies of that fit, code that the review did not see. Forests that share a `RandomState`, point fits in sample and cross-fitted and a longitudinal fit,
  four draws, one and two workers: estimates and every draw equal main's bit for bit. A fit that a learner starts on an object of the caller's still makes its own copy. No finding.
- Taking `frozen_seeds`, `_frozen_folds` or `_frozen_plan` out of `_INSTALLED` still fails no fold-label test, as the review's table says. Each is copied again further in, or private. No finding.
- Object arrays of lists, arrays, pipelines and of no dimension copy correctly at `d2798f32`.

## The patch, on `16edcbdd`

| check | result |
| --- | --- |
| all 253 sweep kinds, 850 estimates, against `58e878ae1`, main before part A | equal bit for bit, no error |
| `test_settings_ownership.py` | 355 passed |
| `static` tier | 11,836 passed |
| ruff, mypy on the changed module | clean |
| source change taken out | the new prefitted-model test fails |

## Recommendation

Apply the patch, then merge once CI is green. No repeat is due: neither open fix changes a scope, a study, or any number or label of a fit whose inputs were not edited,
and each is closed by a test that fails without it. A different fix than the patch needs only its own test. Findings 2 and 3 may be closed in the same pull request or left.
