**Verdict: amend then implement.** The two mechanisms (copy the data when a container is built, copy the settings when a fit starts) are right, and no estimate moves. But part B as designed breaks one sensitivity analysis, and three routes stay open. Do not start part B before findings 1, 2, 4 and 5 are in the plan. Part A can start once finding 3 is in it.

# X346 plan review, rev 1

- Plans commit read: `ba8a610c4` (`git diff --stat ba8a610c4 HEAD -- rows/X346` is empty). Code: `7a92b8cf`, and `45645f68` with the prototype applied.
- **Counts: 1 blocker, 5 major, 5 minor, 0 nit.**
- "Main" is `7a92b8cf`. "Prototype" is `evidence/tried-fix.patch` on `45645f68`. My scripts are in `/home/user/scratch/x346-review/`. Each ran as `PYTHONPATH=<checkout>/src OMP_NUM_THREADS=1 .venv/bin/python <script> <checkout>`.

## Verified claims

| claim | verdict |
| --- | --- |
| `utils/frames.py:223-224` returns a view, and `.loc` writes reach it | true. `study_edit.py`: 1.4807, then -1.9414 on main; 1.4807 and 1.4807 with the prototype |
| the cited lines of the engines and data readers | true. `tmle.py:5225` stores `self`; the six other sites are `copy.copy(self)`. A few citations land a line or two from the statement they mean |
| the four shared containers | `CausalData.from_arrays` (outcome, treatment) and `LongitudinalData.from_frame` (outcome) confirmed on main and closed by the prototype (`more.py`). The other two not run separately |
| no frame column is still shared after part A | true over the 251 sweep kinds that `share.py` could walk (it failed on `vector_policy` and `mixed_mtp`): no array of a result shares memory with a column of a pandas frame handed in. The same script on main finds such a share in 17 of the 22 kinds I ran, so it can detect them |
| no number moves | supported by a separate check (`prov.py`): the full summary text and every provenance field compared are equal in all 253 kinds. Time stamps and run ids were not compared |
| the copy costs 0.13 ms and 0.6 ms | true: 0.12 to 0.18 ms, and 0.62 ms |
| `hard.py` and `readers.py` | reproduced with the prototype: no reading moves |
| two tests fail for a reason | true: `test_crowded_fits_registry.py:459` (both parameters) and `test_continuous_longitudinal.py:953` |
| the other `refit` methods pass through `fit` | true for `_SequentialEstimator`, `BlipProjection`, `StructuralNestedMean`, `MediationTMLE` and `EPEstimator`. `ContinuousLongitudinalTMLE.refit` always refuses |
| the list of engines | incomplete: finding 5. The Riesz, C-TMLE, DR-TMLE, IPTW, survival C-TMLE and survival DR-TMLE classes subclass a decorated engine. `longitudinal/drift.py:371` is not an engine |
| section 6: every operation reads the same values | **false**: finding 1 |
| after a fit no reading takes a learner from `identified_effect` | **false**: finding 1 |
| no study needs a rerun | true: no fit moves |
| the merges since `7a92b8cf` | no effect. The patch applies cleanly to `45645f68`. `data/`, `utils/`, `learners/`, `estimators/`, `survival/` and `study.py` are unchanged. `structural.py` changed in its variance code, not in how `fit` or `refit` is wrapped. Re-anchor its line numbers |

## Findings

### 1. Blocker: the copy makes `simulated_confounding` refuse fits that it supports today

The sensitivity code compares the estimator's declarations with those in `result.identified_effect.functional`. Two scikit-learn learners are equal only when they are the same object. After the copy they differ, so the check reports corrupted metadata.

- `sensitivity/_simulated_confounding_learned.py:181`: `declared[0] != rule`
- `sensitivity/_simulated_confounding_request.py:981-983`: `replay_policies != declared_policies`
- `_simulated_confounding_learned.py:118` and `_simulated_confounding_fixed.py:215-240` compare with `is`. I found no failing input there.

`reg.py`, same data and seeds:

| fit, through a study | main | prototype |
| --- | --- | --- |
| `LearnedRule(loss="blip", learner=RandomForestRegressor(...))` | .57789, .57289, .59444, .58431 | `CapabilityError: simulated_confounding found inconsistent learned-rule parameter metadata` |
| `Shift(.5, cap=SupportBoundary(GradientBoostingRegressor(...), .9, ...))` | .6018, .54747, .60463, .56407 | `CapabilityError: continuous simulated_confounding found inconsistent structured policy metadata` |

The existing tests cannot see it: all 877 tests of `tests/unit/test_simulated_confounding*.py` pass with the prototype. They use a plug-in rule and a quantile cap, which hold no learner. The sweep comparison in section 2a compares estimates and summaries, not later operations.

**Remediation.** The estimator and the identified effect of one result must hold the same copied declarations. Finding 2 needs the effect copied too, so solve both together: `estimate` copies the effect and the method with one memo, builds the engine from them, and the fit does not copy again what `estimate` already copied (for example, a private mark on the settled object). Do not loosen the checks. Add both fits above as tests, each equal to its values on main, and a test with a saved and loaded result. Correct sections 2a and 6.

### 2. Major: a study's second estimate still moves when the caller edits the declared question

`IdentifiedEffect` keeps the caller's own regimen dict, its lists, and the learner of a learned rule. Part B copies the method and leaves the effect out of scope. This breaks the plan's own rule ("or the study, says or refits") and is the S1 symptom: a silent change of a second estimate. `more.py` and `leak.py`, with the prototype:

| edit after the first estimate | first | second, from the same `effect` |
| --- | --- | --- |
| regimen dict: `rg["always"][:] = [1, 0]; rg["never"] = [0, 1]` | .6757, .4431 | **.7965, .6348** |
| `set_params` on the learner of `LearnedRule` | .5779 | **.6276** |

The kept result's refit does not move, but its `identified_effect` then names regimens that were not fitted (`{'always': [1, 0], 'never': [0, 1]}`). In the sweep, 31 kinds share this dict with the caller. A list of policies is safe already.

**Remediation.** Copy the estimand and the functional in `CausalStudy.identify`, with one memo. Test a second estimate after each edit above, and that `result.identified_effect` still shows the fitted regimens. Remove the "out of scope" line on `identified_effect`.

### 3. Major: part A makes a refused write succeed

On main, the outcome and treatment of a container built from a pandas frame are read-only, because pandas 3 marks its views so. `np.array(...)` makes them writable. `more.py`:

| | main | prototype |
| --- | --- | --- |
| `from_frame(...)`: outcome, treatment writable | no, no | yes, yes |
| `study.data.outcome[:300] = 0`, then a second estimate | `ValueError: assignment destination is read-only` | **1.4807 becomes 0.7729, no warning** |
| the same on a `CausalData` that the caller passed to `TMLE.fit`, then a refit (`leak.py`) | the same error | **1.4807 becomes 0.7729** |

A prepared container is also an object the caller handed in, and every result fitted on it shares it. The plan does not mention it. Its out-of-scope line lists `result.data.outcome[0] = 5` as a user's choice, but main refuses that write for these fits.

**Remediation.** Mark each stored array read-only after the copy, in every container, including `from_arrays` (writable on main too). Check the internal code that writes into containers, and `learners/_fitting.py:739`, which copies read-only learner input. Test that the write raises for each container. Change the out-of-scope line.

### 4. Major: arrays among the settings stay shared

`own_copy` returns "everything else as it is", which includes a NumPy array. An array is as easy to edit in place as a list. `more.py`, prototype: `LTMLE({"always": np.array([1, 1]), ...})`, then `rg["always"][:] = [1, 0]`: the kept result's refit goes from **.6757 to .7965**, as on main. With lists the refit does not move.

The type tests are exact (`type(value) is dict`, `list`, `tuple`), so by reading the code an `OrderedDict`, a `defaultdict`, a named tuple or a mapping proxy that holds a learner or a list is shared as well. I did not run those.

**Remediation.** Copy arrays, and handle mappings and sequences by kind. State what is not copied in the module's docstring. Test an array regimen and a dict subclass.

### 5. Major: `fit_data` is missing from the list of engines

`ContinuousSurvivalTMLE.fit_data` (`survival/engine.py:1110`) and `ContinuousLongitudinalTMLE.fit_data` (`survival/longitudinal.py:1059`) are public and do not pass through `fit`. The plan decorates `fit` and `refit` only. The study route is covered by its own copy; a direct call is not.

`leak.py`, prototype: after `fit_data` the result's hazard learner is the caller's object. Setting its `terms` moves the refit's first risk from **.0951 to .0908**.

Test 2 would not catch this, because it looks for the mark on `fit`. Test 1 depends on whether a sweep kind calls `fit_data` directly; the prototype passed that probe with this hole open.

**Remediation.** Decorate both `fit_data` methods. Decorating both `fit` and `fit_data` of the longitudinal engine copies twice, which is harmless. Test 2 must check every public entry that builds a result: `fit`, `fit_data`, `_fit_levels`, and a `refit` that does not call `fit`. `ENGINE_ENTRIES` in `tests/unit/_planned_fits_support.py:465` lists most of them already.

### 6. Major: the tests can pass with findings 1 to 5 present

- Test 1 looks for learners and estimators only. It would pass with a shared regimen dict or array. Extend it to every array, list, dict and set handed in; `share.py` is a working version. Allow-list a container that the caller prepared, once finding 3 makes it read-only.
- Test 1 would also find the learner that `identified_effect` shares in the learned-rule kinds, if the kind passes one. The plan does not say whether that path is excused. After finding 2 it need not be.
- Test 6 edits only the frame. Add the edits of finding 2.
- Test 8 asserts that no code reads a learner from `identified_effect`. The comparisons in finding 1 read one through `!=`, which a static search for a learner attribute misses. Replace it with a run of each `validation/` and `sensitivity/` operation on fits whose declarations hold a learner, compared with main.
- No test runs an operation after the fit on a kind with a learner inside a rule or a policy. That is how finding 1 got through.

### 7. Minor: the unclonable-learner test needs another route

Section 3 and test 4 say that an unclonable learner the fit never uses does not stop the fit. For the case in `hard.py`, a `missingness_learner` with complete data, both main and the prototype raise `RuntimeError: no params`. Name a route where such a fit runs today, or assert the refusal.

### 8. Minor: `own_copy` hides every clone error

`except Exception` keeps the caller's learner and says nothing. Catch the errors that cloning raises, and list this case in the docs as one the result does not own.

### 9. Minor: some copies in part A are made twice

`column_array` copies again after a cast that already made a new array, and the prototype's `from_arrays` copies the full covariate matrix, which main does not share with the caller. The second costs an extra n by p array for a moment, so "at most two columns" does not hold there. Copy only when `np.shares_memory` or a missing `owndata` flag says so.

### 10. Minor: a subclass that records on itself loses the record

With the prototype, a `TMLE` subclass that sets `self.seen` in `_fit_single` leaves nothing on the caller's estimator (`more.py`: 1 on main, `None` with the prototype). The record is on `result.estimator`. This is a fair price. Say so in the docs and the release notes.

### 11. Minor: the docs list is short of two pages

`docs/technical-reference/continuous-time-survival.md:615` and `docs/technical-reference/validation-methods.md:5366` also say what a result stores of its estimator.

## The unidentified failing test

Not identified for certain. I ran 115 modules that match the patterns with the prototype and stopped the run after 31 modules had reported: 2,184 passed, 63 failed, all in `test_crowded_fits_registry.py` (33) and `test_support_scope_sources.py` (30). On the clean worktree the same two modules fail 61 tests, for missing study files. The difference is the two parameters of `test_a_learner_changed_after_the_fit_changes_no_reading`, which the plan lists. A separate run found the known failure in `test_continuous_longitudinal.py`. So I found no new failing test, and the unidentified one may be one of these. CI must settle it.

## Not checked

- 84 of those 115 modules, the full suite, and any test that needs study data.
- The counts "118 of 253" and "233 of 253", and the "7 of 11" readings on main.
- Whether the branches of X332, X337, X340, X341 and X342 touch the files of part A.
- Process pools, `keep_learners=True` beyond what the sweep and the tests above run, metadata routing, torch learners, and exposure ranking beyond its sweep kinds.
- A study's mediation, two-phase, case-control and replicate-weight inputs beyond the sweep kinds.
- A declaration that refers back to itself. By reading, `own_copy` would recurse without end, because it fills its memo last.

## Remediation, plan rev 2

Each fix was tried on the scratch copy ([tried-fix.patch](evidence/tried-fix.patch), on `45645f68`).

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| 1 blocker | adopted | 2a, 3 (part B, steps 3 and 4), 4 (test 8), 6 | the eight numbers above are equal to main again; the sensitivity checks are untouched |
| 2 major | adopted | 1, 3 (part B, steps 3 and 4), 4 (tests 1 and 6) | `identify` copies for the study, `estimate` copies again for each result, so two results share nothing |
| 3 major | adopted | 1, 3 (part A, step 5), 4 (test 5) | through read-only views; the cost in `owned` is stated |
| 4 major | adopted | 2a, 3 (part B, step 1), 4 (test 4) | |
| 5 major | adopted | 2a, 3 (part B, step 2), 4 (test 2) | |
| 6 major | adopted | 4 (tests 1, 2, 6 and 8) | |
| 7 minor | adopted: the refusal is asserted | 3 (part B, step 1), 4 (test 4) | |
| 8 minor | adopted: `TypeError` and `RuntimeError` only | 3 (part B, step 1), 7 | |
| 9 minor | adopted | 3 (part A, steps 1 to 3) | |
| 10 minor | adopted | 3, 7 | |
| 11 minor | adopted | 7 | |
| not checked: a self-referring declaration | adopted | 2a, 3 (part B, step 1), 4 (test 4) | for lists and dicts |

The unidentified failing test: 147 modules, 7,600 tests, ran to the end on the revised prototype. The only failures with a cause in the change are the three that section 4 of the plan rewrites.
