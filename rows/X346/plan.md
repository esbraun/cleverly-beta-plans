# X346 plan: a result owns its data and its settings

Rev 1, 2026-12-25

Code is cited at cleverly-tmle `7a92b8cf`, paths under `src/cleverly/`. Probes and the tried fix are in [evidence/](evidence/).

## 0. Sources

None. No statistical method is added or changed.

## 1. Scope

**The rule.** After a fit, no change to an object that the caller handed in changes what the result, or the study, says or refits.
Two parts, one PR each.

| part | the caller changes | what moves today | severity |
| --- | --- | --- | --- |
| **A. data** | the data frame, in place, such as `df.loc[df.A == 1, "Y"] = 0` | **the next estimate from the same study: 1.48 becomes -1.94, with no warning.** A refit of a kept result moves the same way, and so does every refutation | S1: a silent wrong estimate from ordinary pandas code |
| **B. settings** | a learner, in place or replaced on the estimator; any other setting of a point estimator | the license of an in-sample tilt, the learner names, notes and summary, every refit | S2, as opened |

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

**Out of scope.**

- A caller who edits the result itself, such as `result.estimator.outcome_learner = x` or `result.data.outcome[0] = 5`. `result.estimator` is the
  result's own, so this is the way to change a refit on purpose. The docs say so.
- State inside an object that cleverly cannot copy: a user's own policy class or function, the values a function reads, and a
  learner that cannot be cloned. A fit that uses the last one is refused already.
- `result.identified_effect`, the declared question, which several fits share. After a fit no refit or reading takes a learner from it.
  A test holds that.

## 2. Theory

No estimand, influence curve, remainder or variance changes. The linear-remainder question does not arise.

## 2a. Early challenge

The row follows the statistical path, because after a changed learner a license and every refit read differently.

**1. Can it work at all?** Yes. The fix was tried on a scratch copy, both parts ([tried-fix.patch](evidence/tried-fix.patch), a prototype and not reviewed code).

| check | result |
| --- | --- |
| estimates, variances, influence curves, statuses, labels and summaries of all 253 sweep kinds (850 estimates), against main ([same_numbers.py](evidence/same_numbers.py)) | equal bit for bit |
| kinds that still reach a learner or an estimator of the caller's, hazard libraries counted | 0 of the 251 the probe can walk |
| readings after the caller's change ([readers.py](evidence/readers.py)) | none move; on main 7 of 11 do |
| data after an in-place edit ([data_edit.py](evidence/data_edit.py), [study_edit.py](evidence/study_edit.py)) | does not move |
| cost of the copy, per fit | 0.13 ms with default learners, 0.6 ms with a Super Learner of four |
| about 8,300 targeted tests | two fail for a reason: they assert that the learner is the caller's own object (section 4). The other failures need study files that the lean checkout lacks |

One run of 373 modules hit its time limit at 8% with one failure that was not identified. The later runs cover the modules that spy on an
estimator or a learner. The implementation finds that test, through CI at the latest.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| folds, repeats, weights, clusters, strata, replicate weights, two-phase and case-control data | covered: sweep kinds, tests 1 and 6 |
| `refit()` on every engine | covered. `TMLE.refit` and `ContinuousSurvivalTMLE.refit` do not pass through `fit`, so each takes the copy itself |
| bootstrap, jackknife and replicate refits inside a fit | untouched: they run on the copy the fit made |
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
| a prefitted learner in `FrozenEstimator` | shared | shared, by scikit-learn's own rule; it cannot be refitted |
| a learner without working `get_params` | refused | refused, same error |
| `CoxHazard`, which `sklearn.clone` cannot copy | refit moves | does not move, through `survival/cox.py:1116` |
| a learned rule, a tuned policy or a dict of settings that holds a learner | shared | copied, one level at a time |

**4. What ends the row?** For either part: a number of an unchanged fit moves and the cause is the copy, or the copy costs more than 1% of
the cheapest fit in the refutation loops. Neither happened.

## 3. Code

### Part A

1. `utils/frames.py`, `column_array`: `np.array(...)` in place of `np.asarray(...)`, on both returns.
2. The reads that skip it: `data/causal_data.py:842-886` (treatment, cluster, intermediate, replicate columns), `longitudinal/data.py:1043` and `:1922`,
   `survival/data.py:127`, `survival/_longitudinal_data.py:287-291`, `survival/engine.py:1100`.
3. `CausalData.from_arrays` and the array forms of `treatment_probabilities` and `censoring_probabilities`: copy on entry.
4. The `with_*` methods that take a caller's array (`with_outcome`, `with_treatment`, `with_weights`, `with_extra_covariate`, and the longitudinal
   ones): copy when the stored array would share memory. Internal callers hand over fresh arrays, so test with `np.shares_memory` which need it.

The copies hold 8 bytes per row for each column that was shared, at most two. The memory guards' tests pass on the tried fix.

### Part B

1. **New module `learners/_settled.py`**, in the learners area of `tests/docs_map.py`:
   - `own_copy(value, memo)`: a learner becomes an unfitted clone (`survival.cox._clone`, which handles the hazard learners and calls
     `sklearn.clone` for the rest). A list or dict is rebuilt. A tuple, or an object of a cleverly class, is copied only when something inside it was.
     Everything else is returned as it is. The memo keeps two roles that shared one learner sharing one copy.
   - A learner that cannot be cloned is kept as it is. The fit names it if it uses it (`clone_learner`), and today's fits that never use it still run.
   - `settled(estimator)`: a shallow copy with `own_copy` applied to each attribute.
   - `fits_a_copy`: a decorator that runs a method on `settled(self)`.
2. **`@fits_a_copy`, outermost**, on `fit` of `TMLE`, `_SequentialEstimator`, the parametric g-formula (`longitudinal/estimator.py:13353`),
   `BlipProjection`, `StructuralNestedMean`, `MediationTMLE`, `EPEstimator`, `DoseResponseTMLE`, `ContinuousSurvivalTMLE` and
   `ContinuousLongitudinalTMLE`; on `TMLE._fit_levels`; on `refit` of `TMLE` and `ContinuousSurvivalTMLE`. Outermost, so that the cost check, the kept-learner
   frame (which knows its owner by `id`) and the fit all see one object.
3. **`IdentifiedEffect.estimate`** (`study.py`): `settled(...)` around the checked method. This covers `result.method` and the trial's `.learners`.

**Why at the start of the fit, not where the result is built.** The result reaches the learners by many paths (section 1). One copy at entry
closes all of them, and what the fit ran is what the result holds. Copying at each construction site would leave the next path open.

**Why a copy, not a record of each reading.** X328 records one number. Refits need the learner itself, so records cannot settle them.
`config.fitted_columns` stays: it is counted once per fit and costs nothing.

**What a user who changes a learner on purpose sees.** `estimator.outcome_learner = x` affects the next `fit`, never an earlier result. This is what
the longitudinal docs promise already.

## 4. Tests

Every new test fails on main. Part A: 5 and 6. Part B: the rest.

1. **The sweep.** For each kind in `KINDS`, record the learners and estimators handed in, walk the result, and find none of them. An allow-list, empty but for
   `FrozenEstimator`, names what may be shared. **Control:** with `settled` replaced by `copy.copy` the test fails on at least one kind per result class.
2. **The list of engines.** Every class with a public `fit` that returns a result carries the mark `fits_a_copy`, found the way
   `test_every_engine_defines_a_preview_beside_its_fit` finds them. A new engine cannot forget it.
3. **What a user sees**, one fit per family: the license of an in-sample forest after the learner is replaced; the refit after an in-place change, equal bit for
   bit; the same after a save and a load; `cross_fit` and `g_bounds` set on a point estimator after the fit.
4. The copy itself: one object in two roles stays one; an unclonable learner that is not used does not stop the fit; the caller's estimator and learners are unchanged
   by the fit; a `RandomState` that advances later.
5. **The data**, per container and frame layout (mixed, one float block, one covariate, continuous dose, known probabilities, polars): no array shares memory with
   the caller's. `from_arrays` and `with_*` too.
6. **The estimate**: the second estimate of a study after `.loc` equals the first; a kept result's refit after `.loc` equals the fit, point and longitudinal.
7. Rewritten, because they assert the old sharing: `test_crowded_fits_registry.py:459` (assert that the result's learner is *not* the caller's, and set the
   copy's degree to show that the recorded count still answers) and `test_continuous_longitudinal.py:953` (compare type and parameters).
8. No test reads a learner from `identified_effect`: a static check over `validation/`, `sensitivity/`, `_summary/` and `estimators/`.

## 5. Studies

None. No fit moves, so no study has a reason to rerun and none needs a **Recorded before** row.

## 6. Plots and assessment

No estimator, engine, target, option, result class or support-key value is added. Every plot and every operation reads the same values for a fit whose inputs were not
changed. `KINDS` and the plot matrix stay as they are.

## 7. Docs

- `docs/user-guide/results-assessment.md`, "Result structure": what a result owns, and how to change a refit on purpose.
- `docs/user-guide/methods-learners.md:456`: the sentence on cloned candidates, extended to the result.
- `docs/user-guide/data-design.md`: the study copies the columns it reads. Edit the frame, then build a new study.
- `docs/technical-reference/validation-methods.md:5282`: true for every family, and for the learners inside.
- `docs/architecture-invariants.md`, "Public causal workflow": the rule, its two mechanisms and tests 1, 2 and 5.
- The release notes: both changes, the data one first.

The row has no roadmap item.

## 8. Order and dependencies

1. **Part A first, as its own PR, now.** It waits for nothing. Its files (`utils/frames.py`, `data/`, `survival/data.py`) are in none of the branches of X332, X337, X340, X341 and X342, checked on 2026-12-25.
2. **Part B after X341 merges.** Both change what `fit_configuration` reads of a learner, and both edit `test_crowded_fits_registry.py`.
3. **Part B does not wait for X332, X337, X340 or X342.** They change bodies in `tmle.py`, `longitudinal/estimator.py`, `study.py` and others, and part B adds one line above a
   `def` there. Whoever merges second merges main and runs tests 1 and 2, which catch a new fit route.

## 9. Open questions

None for the owner. The scope's two questions are answered: the result holds copies, in every family.
