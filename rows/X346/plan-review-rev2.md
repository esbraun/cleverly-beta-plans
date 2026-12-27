**Verdict: amend then implement.** The blocker is closed. No new blocker. Two routes still move silently (N1, N2, major) and one refusal changed (N3). Part A can start now, with N4. Part B needs N1 to N3 in the plan first.

# X346 plan review, rev 2 (the fix only)

"Main" is `/home/user/scratch/x346/main`, "prototype" is `/home/user/scratch/x346/wt`. Scripts and outputs (`<script>.<checkout>.txt`) are in `/home/user/scratch/x346-review2/`.

## Findings of the first review

| finding | closed? | how checked |
| --- | --- | --- |
| 1 blocker | yes | `operations_after_fit.py`: all eight numbers equal main (.57789, .57289, .59444, .58431; .6018, .54747, .60463, .56407). `b5.py`: the same live and after save and load, and for a rule regime and an MSM. Test 8 covers it and has a control |
| 2 major | yes for the reported cases | `caller_edits_2.py`: second estimate and refit stay at .6757/.4431 and .5779; main moves to .7965/.6348 and .6276. Test 6 covers it. A pandas Series regimen is still open: N2 |
| 3 major | yes for the reported arrays | the write is refused for `from_frame`, `from_arrays` and a prepared container. Arrays one level deeper stay writable: N4. Test 5 covers the top level |
| 4 major | yes for arrays, dict and list subclasses, named tuples, a list that contains itself | `caller_edits.py`: refit stays at .6757 (main .7965). `c.py` for the other kinds; mapping proxies by reading only. Test 4 covers it. Series: N2 |
| 5 major | yes | `fit_data_edits.py`: .0951 stays (main .0908). Tests 2 and 3 cover it |
| 6 major | mostly | tests 1, 2, 6 and 8 now fail for findings 1 to 5. No test uses a method class of the user's, a Series, or a nested container array, so N1, N2 and N4 would pass |
| 7 minor | yes | the plan asserts the refusal |
| 8 minor | **no** | the narrower `except` changes a refusal: N3 |
| 9 minor | in the plan | the prototype still copies twice in `from_arrays` and in the `np.array(...to_numpy())` reads. By reading |
| 10, 11 minor | yes | by reading |

## New findings

### N1. Major: a method class of the user's leaves the caller's learner in the result

`EstimationMethod` is a public protocol. `own_copy` copies only objects whose class lives in `cleverly`, so it returns a user's method, or a user's subclass of `TMLEMethod`, as it is. `estimate` then runs inside `already_settled()`, so the fit does not copy either. Rev 1's design, which copied at every fit, would have covered this.

`b1.py`, `Ridge(1.)` passed through the method, then `set_params(alpha=1e5)`, then `result.estimator.refit(result.data)`:

| method | main | prototype |
| --- | --- | --- |
| `TMLEMethod` | 1.4807 to 1.4918 | 1.4807, does not move |
| `class MyMethod(TMLEMethod)` | 1.4807 to 1.4918 | **1.4807 to 1.4918** |
| a class that implements the protocol | 1.4807 to 1.4918 | **1.4807 to 1.4918** |

`result.estimator.outcome_learner` is the caller's object. The same gap, with less harm: when a custom provider returns its own subclass of the functional, two results of one effect share the rule's learner. Section 1 lists only a user's policy class or function as out of scope.

**Remediation.** Do not skip the copy; make it safe to repeat. `keep` also records each copy as its own image (`memo[id(out)] = (out, out)`), the context variable carries the memo in place of `True`, and the decorated method always runs on `settled(self, memo)`. What `estimate` copied stays the same object, and anything it missed is copied at the fit. Tried in `settle_twice.patch`: both rows stay at 1.4807, two results share nothing, and `operations_after_fit.py` and `b5.py` equal main. With a provider's own functional class, the estimator and the effect then hold different copies; `simulated_confounding` accepts neither such a functional nor another provider. Add both method classes to test 3.

### N2. Major: a regimen given as a pandas Series still moves the estimate

`LTMLE` and `RegimeMean` accept `{"always": pd.Series([1, 1]), ...}`. `own_copy` returns a Series as it is. After `rg["always"].iloc[1] = 0`, on main and with the prototype alike:

- the kept result's refit: **.6757 becomes .7965** (`b1.py`)
- the second estimate from the same `effect`: **.6757 becomes .7965** (`b2.py`)

This is finding 4 in another type, and the plan's out-of-scope list does not name it.

**Remediation.** Copy pandas Series and DataFrames. For the other kinds that `own_copy` returns as they are (`UserDict`, `SimpleNamespace`, and the items of an object array, `b4.py`), copy them or name them in section 1 and in the docs, not only in the module's docstring. Add a Series regimen to tests 4 and 6.

### N3. Minor: a learner whose clone raises another error gets a raw error, and stops fits that run today

`clone_learner` turns every `Exception` into a `MethodConfigurationError` that names the learner. `own_copy` catches `TypeError` and `RuntimeError` only and runs first. `d.py`, a learner whose constructor raises `ValueError` on a bad parameter:

| | main | prototype |
| --- | --- | --- |
| used as `outcome_learner` | `MethodConfigurationError: V cannot be cloned, so it cannot be used as a nuisance learner ...` | `ValueError: alpha must be a number` |
| passed as `missingness_learner`, complete data | fits, 1.4807 | `ValueError: alpha must be a number` |

So the statement in part B, step 1, that the catch "only keeps today's error and its text" is false.

**Remediation.** Catch `Exception` there, as `clone_learner` does, and say in the docstring that the fit reports the error. Add both rows to test 4.

### N4. Minor: arrays one level down in a container stay writable

Step 5 says that each array of a container becomes read-only. `freeze_arrays` reads arrays and tuples of arrays, not the records a container holds. `w.py`, over 119 sweep kinds, finds writable arrays in `known_treatment.values`, in the replicate design (`multipliers`, `rscales`, `indicator`, `positive`, `groups`, `strata`) and in the `treatment` and `censoring` arrays of `known_mechanisms`. `d.known_treatment.values[:300] = [.2, .8]` on a prepared container moves the next fit from **1.4735 to 1.4591** (`b2.py`). Main does the same.

**Remediation.** Freeze these records too (the same call in their `__post_init__`). Test 5 walks the container instead of reading its top level.

### N5. Minor: equality between a result's question and the caller's question changes

`b4.py`. With a learner in the question, `result.identified_effect == effect` and `effect.estimand == question` go from `True` to `False`. With array regimens, `effect.estimand == question` goes from `True` to `ValueError`. The comparisons in `src/` that I read stay inside one result, so they are safe.

**Remediation.** Say so in the release notes.

### N6. Minor: two statements on the context are not true

- "Is not copied again": `IPSI.fit` calls the decorated `fit` of its base class, which copies again. On the study route `result.estimator.outcome_learner is result.method.models.outcome_learner` is `False` for IPSI and `True` for LTMLE (`b1.py`). I found no operation that breaks.
- "A fit nested inside a fit copies as usual": the trial route has no decorated fit, so the flag stays set. A TMLE fitted inside a learner of a trial fit keeps the caller's learner (`b4.py`: shared `True`; `False` when the outer fit is a TMLE).

**Remediation.** The change in N1 closes the second. For the first, correct the sentence, or let the inner call run on the same object.

## Tried and found sound

- An exception inside a fit resets the flag, and the next fit copies.
- The flag is a context variable with default off, so a new thread or a process worker copies (by reading).
- `planned_fits` builds its engines outside the context and fits nothing (by reading).
- Learners that write to `y`, to the weights or to `X`, and six scikit-learn regressors, weighted, from a frame and from arrays: equal to main.
- A rule that writes to its covariate frame: same numbers or same refusal as main.
- The files and categories of the warnings from one direct, one study and one longitudinal fit: equal to main.
- The effect-curve registry is keyed by the data, so a copied effect still records in it (by reading).
- `test_assessment_contract`, `test_study_protocol` and `test_continuous_survival_refute`: 229 pass. The one failure is the one that test 7 rewrites.

## Not checked

- The other half of the sweep kinds in `w.py`; the 7,600-test claim; peak memory and the memory guards; the 2.5 ms cost.
- Torch, xgboost and lightgbm learners on read-only input; sparse input; real thread and process pools.
- Every `validation/` operation. After the fit I ran only `simulated_confounding` and refits.
- pandas below 3, and polars beyond the edit probe.
- `settle_twice.patch` against the sweep or the test suite.

## Remediation, plan rev 3

Every fix was tried on the scratch copy, and the reproductions above rerun on it.

| finding | decision | section changed | after the fix |
| --- | --- | --- | --- |
| N1 major | adopted as proposed | 2a, 3 (part B, steps 1 and 4), 4 (test 3) | 1.4807 stays, both method classes; the eight `simulated_confounding` numbers equal main |
| N2 major | adopted | 1, 2a, 3 (part B, step 1), 4 (tests 4 and 6), 7 | .6757 stays, refit and second estimate |
| N3 minor | adopted; reverses the answer to finding 8 | 2a, 3 (part B, step 1), 4 (test 4) | both cases as on main |
| N4 minor | adopted | 3 (part A, step 5), 4 (test 5) | the write is refused; no writable array in 119 kinds |
| N5 minor | adopted | 7 | |
| N6 minor | adopted: both sentences corrected | 3 (part B) | |

N1 and N2 are each closed by a test that fails without the fix, so no further repeat is due.
The estimates, labels and summaries of the 253 sweep kinds, checked again after these fixes, equal main bit for bit.
