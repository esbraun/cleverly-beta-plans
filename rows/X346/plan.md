# X346 plan: a result owns its data and its settings

Rev 4, 2026-12-28; part A corrected as built

Code is cited at cleverly-tmle `45645f68` (`longitudinal/structural.py` lines at `7a92b8cf`), paths under `src/cleverly/`. Probes are in [evidence/](evidence/) and
[evidence-review/](evidence-review/), which also holds the tried fix, [fix.patch](evidence-review/fix.patch).

## 0. Sources

None. No statistical method is added or changed.

## 1. Scope

**The rule.** After a fit, no change to an object that the caller handed in changes what the result, or the study, says or refits.
Two parts, one PR each.

| part | the caller changes | what moves today | severity |
| --- | --- | --- | --- |
| **A. data** | the data frame, in place, such as `df.loc[df.A == 1, "Y"] = 0` | **the next estimate from the same study: 1.48 becomes -1.94, with no warning.** A refit of a kept result moves the same way, and so does every refutation | S1: a silent wrong estimate from ordinary pandas code |
| **B. settings and question** | a learner, in place or replaced on the estimator; any other setting of a point estimator | the license of an in-sample tilt, the learner names, notes and summary, every refit | S2, as opened |
| | the declared question: a regimen dict, array or pandas Series, the learner inside a learned rule | **the next estimate from the same `effect`: 0.676 becomes 0.797, and 0.578 becomes 0.628, with no warning** | S1, the same symptom as A |

Part A was found while triaging the row. It is the same defect in another object, so it is fixed here (`guide/science.md`, "Defects found along the way").

**Why the data moves.** `utils/frames.py:223-224` returns `np.asarray(series.to_numpy())`, a view of the frame's memory. pandas 3 marks the
view read-only but does not track it, so a later `.loc` or `.iloc` write goes through to the container. `df["Y"] = ...` and
`df["Y"] += ...` make a new column and are safe. The shared arrays, from [data_share.py](evidence/data_share.py):

| container | shares with the caller |
| --- | --- |
| `CausalData.from_frame` | the treatment always; the outcome when no `delta` is given |
| `CausalData.from_arrays` | the outcome and the treatment |
| `LongitudinalData.from_frame` | the outcome |
| `ContinuousSurvivalData.from_frame` | the treatment |

**Why the settings move.** A result keeps the estimator, and every estimator keeps the caller's learner objects.

- A point fit stores `self` (`estimators/tmle.py:5225`): 118 of the 253 kinds of the capability sweep hold the caller's own estimator.
- Every other family stores a shallow copy (`longitudinal/estimator.py:11167`, `structural.py:2198`, `blip.py:1859`, `mediation.py:1527`,
  `survival/engine.py:1239`, `survival/longitudinal.py:1081`), which shares the learners.
- 233 of the 253 kinds reach a learner of the caller's ([alias_probe.py](evidence/alias_probe.py)), in all 12 result classes. The probe did not count
  hazard libraries, which seven of the other 20 hold. The remaining 13 keep no fit, have a rebuilt estimator, were given no learner, or could not be walked (2).

The paths, all of which the fix must close:

| path from the result | who reads it after the fit |
| --- | --- |
| `.estimator.<role>_learner`, the reduced regressions, `treatment_candidates`, `hazard_library`, `censoring_library`, `learned_rule.learner` | `fit_configuration` (`validation/_interpretation.py:463`), the summaries (`estimators/_point_summary.py:102`), every refit in `validation/` and `sensitivity/` |
| `.method.models.*` | the summary of a result without an estimator; a trial result's preview (`_planned_fits.py:2101`) |
| `.learners[...]` of a trial with external data | its refits (`validation/_learner_families.py:1744`, `estimators/atmle_result.py:1258`) |
| `.fit.estimator`, `.fit.method`, `.fit.nuisance_fit.estimator`, `.fit.estimator.tmle_kwargs` of an effect curve | curve refits (`_curve_assessment.py:717`) |
| `.kept_fits[...]` of an exposure ranking; `.node_fits.slim[]` of a blip projection; `.nuisance.learners` of a mediation fit | their assessments |

One path is safe already: the longitudinal replay recipe clones its learners (`longitudinal/estimator.py:1974`). The fix makes that the rule.

**What "an unchanged fit" means.** Its learners follow scikit-learn's rule that a constructor only stores its arguments. A learner whose constructor draws from NumPy's
global generator gets other numbers after one more clone. Main gives it no stable number either: a refit of its own result differs.

**Out of scope.**

- A caller who edits the settings on the result, such as `result.estimator.outcome_learner = x`. `result.estimator` is the result's own, so this is
  the way to change a refit on purpose, and it reaches no other result of the study. The docs say so.
- A caller who forces a write into a container, through `.base` or `setflags`. An ordinary write into its arrays is refused.
- State inside an object that cleverly cannot copy: a user's own policy class or function, the values a function reads, a `UserDict` or `SimpleNamespace`,
  mutable attributes that a user's subclass adds to a hazard learner, and a learner that cannot be cloned. A user's own method class is not copied, but the fit copies what it takes from it.
  Section 7 lists these in the docs.

## 2. Theory

No estimand, influence curve, remainder or variance changes. The linear-remainder question does not arise.

## 2a. Early challenge

The row follows the statistical path, because after a changed learner a license and every refit read differently.

**1. Can it work at all?** Yes. The fix was tried on a scratch copy, both parts ([fix.patch](evidence-review/fix.patch), a prototype and not reviewed code).
Rows whose script is in `evidence/`, and the row of 7,500 tests, were run on rev 3's prototype, [tried-fix.patch](evidence/tried-fix.patch), which this one extends. Two
small savings of section 3 are in neither: a tuple of integers returned whole, and the one copy of `IPSI`.

| check | result |
| --- | --- |
| estimates, variances, influence curves, statuses, labels and summaries of all 253 sweep kinds (850 estimates), against main `45645f68`, with every missing value and error named ([strict_sweep.py](evidence-review/strict_sweep.py)) | equal bit for bit; no error, no missing variance |
| kinds that still reach a learner or an estimator of the caller's, hazard libraries counted | 0 of the 251 the probe can walk |
| readings after the caller's change ([readers.py](evidence/readers.py)) | none move; on main 7 of 11 do |
| `simulated_confounding` on a learned rule and on a tuned policy cap that hold a learner ([operations_after_fit.py](evidence/operations_after_fit.py)) | equal to main. Rev 1's design refused both |
| a second estimate and a refit after edits of the declared question, array regimens included ([caller_edits.py](evidence/caller_edits.py), [caller_edits_2.py](evidence/caller_edits_2.py)) | do not move |
| a refit after `fit_data` and an edited hazard learner ([fit_data_edits.py](evidence/fit_data_edits.py)) | does not move; on main .0951 becomes .0908 |
| `study.data.outcome[:300] = 0` | refused, as on main |
| a user's subclass of `TMLEMethod`, and a user's class that implements the method protocol ([user_methods.py](evidence/user_methods.py)) | the refit does not move; on main 1.4807 becomes 1.4918 |
| a regimen given as a pandas Series, second estimate and refit (same script and [series_and_records.py](evidence/series_and_records.py)) | do not move |
| writable arrays in a result's data, all 253 kinds (same script) | none; on main in 238 kinds |
| fold labels given to `TMLE.refit`, a frozen learner whose model is fitted again, a read-only array with a writable view, replacement arrays, censoring probabilities ([findings.py](evidence-review/findings.py)) | none moves the kept refit or the second estimate; on main each does |
| a polars or Arrow frame built from NumPy arrays that are then edited ([data_backends.py](evidence-review/data_backends.py)) | the study's score column does not move |
| reports of `refute` and cells of `simulated_confounding` ([loops_equal.py](evidence-review/loops_equal.py)) | identical to main |
| a learner whose clone raises `ValueError`, used or not ([clone_errors.py](evidence/clone_errors.py)) | as on main: refused by name when used, no effect when not |
| two results of one `effect` ([own_each.py](evidence/own_each.py)) | share no learner with each other or with the study's question; the estimator and the effect of one result hold the same one |
| data after an in-place edit ([data_edit.py](evidence/data_edit.py), [study_edit.py](evidence/study_edit.py)) | does not move |
| cost of the copy in a refutation loop ([stop_rule.py](evidence-review/stop_rule.py)) | question 4 below |
| 1,275 tests in 19 related modules | the same three failures as the next row, and no other |
| about 7,500 tests in 147 modules, the memory guards and all of `test_simulated_confounding*` included | three fail for a reason: they assert the old sharing or write into a container (section 4, test 7). Every other failure is a committed study file that the lean checkout lacks |

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| folds, repeats, weights, clusters, strata, replicate weights, two-phase and case-control data | covered: sweep kinds, tests 1 and 6 |
| `refit()` on every engine | covered. `TMLE.refit` and `ContinuousSurvivalTMLE.refit` do not pass through `fit`, so each takes the copy itself, and of the fold and seed arguments it is given: test 3 |
| `fit_data` of the two exact-time engines | covered: decorated, test 2 |
| operations after the fit that compare the estimator with the declared question | covered: both hold the same copies, test 8 |
| bootstrap, jackknife and replicate refits inside a fit | covered: they call the decorated `refit`, so each copies again, 2 to 10 ms in total, about 1% of those fits |
| two levels of an intermediate | covered: both results hold the one copy the fit made |
| saved and loaded results | covered: test 3. A learner changed before the save used to be saved |
| retarget, truncation and targeting curves, derived contrasts | covered: they read `result.estimator` or the recipe |
| effect curves, exposure rankings, trials with external data, blips, structural models, mediation, exact times | covered: sweep kinds |
| a fit that raises | untouched: no result |
| the preview (`planned_fits`) | untouched: it keeps nothing |

**3. Which input would break the rule?** Tried in [hard.py](evidence/hard.py):

| input | main | tried fix |
| --- | --- | --- |
| a learner seeded by a `RandomState` that the caller later draws from: refit equals the fit | no | yes |
| a grid search whose splitter holds a `RandomState` | 1.493784 | 1.493784 |
| a prefitted learner in `FrozenEstimator` | shared; fitting the wrapped model again moves the refit from 1.6093 to 1.5379 | copied with its fitted state, at any depth; does not move |
| a learner without working `get_params` | refused | refused, same error |
| `CoxHazard`, which `sklearn.clone` cannot copy | refit moves | does not move, through `survival/cox.py:1116` |
| a learned rule, a tuned policy or a dict of settings that holds a learner | shared | copied, one level at a time |
| a regimen given as arrays; a dict or list subclass; a mapping proxy; a named tuple | shared | copied by kind; the arrays read-only |
| a list or dict that contains itself | runs | runs: the memo is filled before the items |

**4. What ends the row?** For either part: a number of an unchanged fit moves and the cause is the copy, or the copy costs too much time.

- **Rev 3's rule was met.** It said "more than 1% of the cheapest fit in the refutation loops" and named no fit, size or repeat count. Rev 3 reported that this had not happened. The independent
  challenge measured the copy at 2.0% to 2.8% of a refit with linear learners at n = 200 and 600: 0.24 ms of 9 to 12 ms.
- **The copy is cheaper now.** Plain values return at once, and `refute`, which drops its refits, shares one copy among them. The same benchmark gives 0.3% to 0.4% at n = 600 and 0.4% to 0.6% at n = 200.
- **The proposed rule**, written after that result: part B ends when the median copy is above 1% of the median refit in `refute` with placebo, random common cause and subset, 40 refits each,
  five batches, n = 600, in-sample `Ridge` and `LogisticRegression`, one thread. The limit of 1% stays. Ten of 223 kinds would still be above 1% on their own refit, the highest 2.4% (0.04 ms of 1.6 ms).
- **A rule reworded after its result is a decision for the owner.** Part B does not start before the row's log holds it. Part A is not affected: it costs about 0.01 ms per container.

## 3. Code

### Part A

1. `utils/frames.py`, `column_array`: always copy. `owndata` cannot decide it: a nullable pandas column (`Float64`) returns the array it stores, which owns its memory. `matrix_from_columns` builds a new matrix and reads without the copy.
2. The reads that skip it: `data/causal_data.py:842-886` (treatment, cluster, intermediate, replicate columns), `longitudinal/data.py:1043` and `:1922`,
   `survival/data.py:127`, `survival/_longitudinal_data.py:287-291`, `survival/engine.py:1100`, and the confounder in `data/mediation_data.py`. The same rule there.
3. `CausalData.from_arrays` and the array forms of `treatment_probabilities` and `censoring_probabilities`: copy on entry, with `np.shares_memory` for the covariate matrix.
4. The `with_*` methods that take a caller's array (`with_outcome`, `with_treatment`, `with_weights`, `with_extra_covariate`, and the longitudinal
   ones, `with_known_mechanisms` and `with_events` included): copy when the stored array would share memory. The mapping form of `censoring_probabilities` counts too. Internal callers hand over fresh arrays, so test with `np.shares_memory` which need it.
5. **The containers refuse writes.** `freeze_arrays(self)` in `__post_init__` of `CausalData` (and so `MediationData`), `LongitudinalData`,
   `ContinuousSurvivalData` and `ContinuousLongitudinalData` stores a read-only view of each array, and of each array in a tuple. A view costs no memory and
   leaves the flags of the array that was passed in alone. `KnownMechanism`, `KnownNodeMechanisms`,
   `ReplicateWeights`, `TwoPhaseRecord` and `CaseControlRecord` (`estimators/two_phase.py`), the records a container holds, do the same. Main refuses such a write only for the columns that pandas happened to share, so without this step
   part A would turn a refusal into a silent wrong estimate.

6. **The study's other columns.** `study.py`, `_unused_columns`, keeps the score columns that `assess_score` and `targeting_curve` read. It copies them for pandas only.
   Polars and Arrow columns can be views of NumPy arrays that the caller holds, so copy them too. Neither library copies its buffers on request; a pickle round trip does. A polars object column cannot be pickled, holds no view of numbers, and is kept.
7. **The study's design.** `CausalStudy.__init__` copies `design`, whose repeated outcome is a list the caller can still edit. This uses `own_copy`, so it goes with part B.

**What step 5 costs.** `learners/_fitting.py:729`, `owned`, copies read-only learner input, because a learner may write to it. The covariate matrix is now read-only, so a
learner call on it makes one short-lived copy: 2.5 ms for 100,000 rows by 20 columns. In return, a learner that writes to its input can no longer
corrupt the study's covariates. The longitudinal designs work this way already. The implementation measures peak memory at the largest cell of the point
memory guard and updates its model if a learner's copy is missing from it.

A saved result may load with writable arrays. They are that result's own.

### Part B

1. **New module `learners/_settled.py`**, in the learners area of `tests/docs_map.py`:
   - `own_copy(value, memo)`, by kind:

     | value | result |
     | --- | --- |
     | a learner | an unfitted clone (`survival.cox._clone`, which handles the hazard learners and calls `sklearn.clone` for the rest). Each `FrozenEstimator` inside, at any depth, becomes a deep copy, because `clone` returns it as it is |
     | None, a bool, a number, a string | itself, before any other check |
     | a `RandomState` or `Generator` | a deep copy |
     | a pandas Series, or a dataframe of any backend, such as `DRTMLE(evaluation=)` | a copy; a dataframe through `utils.frames.own_frame` |
     | a NumPy array | a read-only copy, always: an array that owns its memory and is read-only can still have a writable view |
     | a dict, list, deque or set, or a subclass | a copy of the same type, item by item; the memo is filled first |
     | a mapping proxy, a tuple, a named tuple | rebuilt; a tuple only when something inside it changed |
     | an object of a cleverly class, or a dataclass that derives from one | copied only when something inside it changed |
     | a data container or a `CausalStudy` | itself: part A makes it safe |
     | anything else | itself; the module's docstring lists what this leaves shared |

   - The memo keeps two roles that shared one learner sharing one copy. It does not reach inside a learner: two learners that share one `RandomState` get one each. No number moves, because every fit clones its learners anyway.
   - The memo also records each copy as its own image, so copying twice with one memo changes nothing.
   - A learner whose clone raises any `Exception` is kept as it is, as `clone_learner` treats it: the fit refuses it by name when it uses it, and a fit that never uses it still runs.
   - `settled(estimator, memo)`: a shallow copy with `own_copy` applied to each attribute.
   - `fits_a_copy`: a decorator that runs a method on `settled(self, memo)`, and `already_settled(memo)`, a context that hands it the memo of an earlier copy. Without
     the context the memo is new.
   - The decorator also copies the arguments that a refit installs on the estimator it keeps: `frozen_folds`, `frozen_seeds`, `_frozen_folds` and `_frozen_plan`. Outside any shared memo, or a loop would keep the
     labels of every replicate. A tuple of integers is returned whole, without a look at each label.
   - `settles_once`: a decorator for a loop that drops its refits, so that they share one copy. On `refute`.
2. **`@fits_a_copy`, outermost**, on `fit` of `TMLE`, `_SequentialEstimator`, the parametric g-formula (`longitudinal/estimator.py:13353`),
   `BlipProjection`, `StructuralNestedMean`, `MediationTMLE`, `EPEstimator`, `DoseResponseTMLE`, `ContinuousSurvivalTMLE` and
   `ContinuousLongitudinalTMLE`; on `fit_data` of the last two; on `TMLE._fit_levels`; on `refit` of `TMLE` and `ContinuousSurvivalTMLE`. Outermost, so that the
   cost check, the kept-learner frame (which knows its owner by `id`) and the fit all see one object.
3. **`CausalStudy.identify`** copies the estimand before the provider reads it, so the estimand and the functional built from it hold one set of copies, and the study's
   question no longer follows the caller's objects.
4. **`IdentifiedEffect.estimate`** copies the checked method and the effect with one memo, and runs the copy of the effect inside `already_settled(memo)`. The fit keeps the
   objects that were copied and copies whatever was missed, such as the learners of a user's own method class. So the estimator, `result.method` and
   `result.identified_effect` of one result hold the same objects, and two results of one effect share none.

The helper that step 4 adds must not be named `_estimate_*`: `test_planned_fits_parity.py:315` counts those as routes.

**Why the fit reuses the memo.** `simulated_confounding` refuses a result whose estimator and declared question differ
(`sensitivity/_simulated_confounding_learned.py:181`, `_simulated_confounding_request.py:981`), and two scikit-learn learners are equal only when they are one object. An independent
second copy inside the fit would make it refuse fits that work today. The checks stay as strict as they are.

**How the context stays narrow.** It is a context variable. The decorated method clears it while it runs, so a fit nested inside a fit starts a new memo. A plain thread or a
spawned process starts a new memo. A copied context or a fork reuses the memo, which holds only the library's copies. A trial fit has no decorated method, so a fit nested in one of its learners reuses the memo, which is still a copy. `IPSI.fit` calls the
decorated `fit` of its base class. It hands on the memo of its own copy, so the inner call copies nothing again.

**Why at the start of the fit, not where the result is built.** The result reaches the learners by many paths (section 1). One copy at entry
closes all of them, and what the fit ran is what the result holds. Copying at each construction site would leave the next path open.

**Why a copy, not a record of each reading.** X328 records one number. Refits need the learner itself, so records cannot settle them.
`config.fitted_columns` stays: it is counted once per fit and costs nothing.

**What a user who changes a learner on purpose sees.** `estimator.outcome_learner = x` affects the next `fit`, never an earlier result. This is what
the longitudinal docs promise already. A subclass that records on `self` during a fit now finds its record on `result.estimator`, not on the object it called.

## 4. Tests

Every new test fails on main, except test 8, the unclonable learner of test 4 and the columns of test 5 that main already guards. Those fail on rev 1's design or without part A's step 5.
Part A: 5, and the frame edits of 6. Part B: the rest.

1. **The sweep.** For each kind in `KINDS`, record every learner, estimator, array, list, dict and set handed in, walk the result, `identified_effect` included, and find none
   of them, by identity or by shared memory. The only thing that may be shared is a container the caller prepared, which refuses writes.
   The test states how many kinds it walks and fails on a kind that it cannot walk.
   **Control:** with `settled` and `own_copy` replaced by `copy.copy` the test fails on at least one kind per result class, by its ownership
   assertion and not by an error.
2. **The list of engines.** For every class in `engine_classes()` and `standalone_engines()`, every name in `ENGINE_ENTRIES` that builds a result, `_fit_levels`, and each `refit`
   that does not call `fit` carries the mark `fits_a_copy` or is reached only through one that does. A new engine cannot forget it.
3. **What a user sees**, one fit per family: the license of an in-sample forest after the learner is replaced; the refit after an in-place change, equal bit for
   bit; the same after a save and a load; the same after `fit_data`, and for a user's subclass of `TMLEMethod` and a user's class that implements the method protocol; `cross_fit` and `g_bounds` set on a point estimator after the fit;
   the fold labels edited after `refit(frozen_folds=...)`, on a point and an exact-time engine.
4. The copy itself: one object in two roles stays one; the caller's estimator and learners are unchanged by the fit; a `RandomState` that advances later; an array regimen,
   an `OrderedDict`, a `defaultdict`, a named tuple and a mapping proxy; a list that contains itself. A pandas Series regimen, and a read-only array with a writable view.
   A frozen learner whose model is fitted again, alone and in a pipeline. A set that holds a learner. A memo reused in a copied context reaches no learner of the caller's. A learner without `get_params` is refused with main's error, used or not;
   one whose clone raises `ValueError` is refused by name when used and has no effect when not.
5. **The data**, per container and frame layout (mixed, one float block, one covariate, continuous dose, known probabilities, polars): no array shares memory with
   the caller's, and a write to each stored array raises, found by a walk of the container and the records in it, over every kind in `KINDS`. A polars and an Arrow frame with a score column. `from_arrays` and `with_*` too. The array a caller passes in stays writable. A learner that centres its input in
   place leaves `study.data.covariates` unchanged.
6. **The estimate**: the second estimate of a study equals the first after `.loc` on the frame, after an edit of a regimen dict, of an array regimen and of a Series regimen, and after `set_params` on the
   learner of a learned rule; `result.identified_effect` still names what was fitted; a kept result's refit equals the fit, point and longitudinal.
   Two results of one effect share no learner. An edit of the declared outcome list leaves the kept result's design as it was.
7. Rewritten, because they assert the old sharing: `test_crowded_fits_registry.py:459` (assert that the result's learner is *not* the caller's, and set the
   copy's degree to show that the recorded count still answers) and `test_continuous_longitudinal.py:953` (compare type and parameters).
   `test_continuous_survival_refute.py:387` writes into a container: write into the array that was passed in, and assert that the container refuses.
8. **Operations after the fit.** Every operation of `validation/` and `sensitivity/` that main runs on it, on two fits through a study whose question holds a learner:
   `LearnedRule(loss="blip", learner=<forest>)` and `Shift(cap=SupportBoundary(<boosting>))`. Each returns, and equals the same operation on a fit whose learners are shared
   as on main (`own_copy` patched to return its input). Once more on a saved and loaded result. **Control:** a second copy inside the fit makes `simulated_confounding` refuse.
   `refute` with one shared copy gives the same report as with a copy per refit.
9. **The cost**, by hand and not in CI: `stop_rule.py` before part B's pull request and after each merge of main into it. The result goes in the row's log.

## 5. Studies

None. No fit moves, so no study has a reason to rerun and none needs a **Recorded before** row.

## 6. Plots and assessment

No estimator, engine, target, option, result class or support-key value is added. Every plot and every operation reads the same values for a fit whose inputs were not
changed. Test 8 holds this for the operations that compare the estimator with the declared question, the one place where rev 1 broke it. `KINDS` and the plot matrix stay as they are.

## 7. Docs

- `docs/user-guide/results-assessment.md`, "Result structure": what a result owns, and how to change a refit on purpose.
- `docs/user-guide/methods-learners.md:456`: the sentence on cloned candidates, extended to the result.
- `docs/user-guide/data-design.md`: the study copies the columns it reads. Edit the frame, then build a new study.
- `docs/technical-reference/validation-methods.md:5282`: true for every family, and for the learners inside.
- `docs/technical-reference/continuous-time-survival.md:615` and `docs/technical-reference/validation-methods.md:5366`: what a result stores of its estimator.
- The release notes: `result.identified_effect == effect` is now `False` when the question holds a learner, and comparing questions that hold arrays can raise, as NumPy does.
- What stays shared (section 1, "Out of scope") and where a subclass finds its record: in the first page above and in the release notes.
- `docs/technical-reference/collaborative-tmle.md:432`: it says that a clone returns a frozen learner unchanged; a fit now copies it.
- Beside "an unchanged fit" (section 1): keep state out of a learner's constructor.
- `docs/architecture-invariants.md`, "Public causal workflow": the rule, its two mechanisms and tests 1, 2 and 5.
- The release notes: both changes, the data one first.

The row has no roadmap item.

## 8. Order and dependencies

1. **Part A first, as its own PR, now** (steps 1 to 6). It waits for nothing. On 2026-12-27 no open pull request and no branch of X332 or X337 touched `utils/frames.py`, `data/`, `longitudinal/data.py` or `survival/`.
   X336 (#1333) edits `study.py` far from `_unused_columns`.
2. **Part B after X341 merges and the decision of section 2a.4 is logged.** Both change what `fit_configuration` reads of a learner, and both edit `test_crowded_fits_registry.py`.
3. **Part B does not wait for X332, X336, X337, X340 or X342.** They change bodies in `tmle.py`, `longitudinal/estimator.py`, `study.py` and others, and part B adds one line above a
   `def` there, and a few lines in `identify` and `estimate`. Whoever merges second merges main and runs tests 1 and 2, which catch a new fit route.

## 9. Open questions

One for the owner: does part B go on under the reworded limit of section 2a.4? The plan recommends it. The defect is a silent wrong estimate, and the copy now costs a third to a half of the limit.
The scope's two questions are answered: the result holds copies, in every family.
