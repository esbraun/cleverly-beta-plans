# X94 PR K1 implementation review (`keep_learners=`, point family)

Diff: `git -C /home/user/x94-k diff origin/main...HEAD` on `x94-keep`, head cc9ee87a3 (9 commits,
two of them merges of main; merged-in files ignored). Read against `plan.md` rev 3.7, section 3.6
(with the K1/K2 split paragraph), `plan-review-8.md`, `plan-review-9.md`, and the draft PR body
`/tmp/claude-0/x94-pathb/pr-k-body.md`.

**Verdict: needs another review after fixes.** Counts: **2 blocking, 5 should-fix, 8 nit.**

What I ran (targeted only, interpreter `/home/user/x94/.venv/bin/python`,
`PYTHONPATH=/home/user/x94-k/src:/home/user/x94-k`):

- `pytest -q -n 8 --dist loadgroup tests/unit/test_keep_learners.py tests/unit/test_keep_learners_sites.py`:
  269 passed in 25 s.
- `pytest -q tests/unit/test_assessment_contract.py -k "CausalResult or causal_result or protocol"`:
  4 passed (the protocol's new attribute keeps `isinstance(result, CausalResult)` true).
- `python -m tests.docs_impact --worktree --body-file /tmp/claude-0/x94-pathb/pr-k-body.md`: PASS.
- Probes in `/tmp/claude-0/-home-user/b5755697-08e8-5658-93d8-b000500cc36c/scratchpad/k1/`:
  `dyn.py`, `dyn2.py` (B1), `tuner_sl.py`, `tuner_sl2.py`, `fitted_sl.py` (B2), `dr_rounds.py`
  (S4), `refute.py`, `cde.py`, `ep_rep.py` (nesting checks, no finding).
- Mutation runs on a scratch copy of the tree (`scratchpad/k1/mut/`, never the branch): S1 and S2.

Not run: the fast suite, `nox -s docs`, ruff, mypy, the A/B replay.

## Verified, no finding

- **Default path (check 1).** Every frame (`kept_as`, `held_out`, `in_sample`, `engine_fit`,
  `not_kept`, `inside_learner`, `draw`, `reopened`, `next_round`, `file_fit`, `handover`) returns
  after one `ContextVar.get` when no frame exists. No new RNG draw anywhere; `fit_learner` still
  clones once and fits once; no fit is reordered (the `_tuned_policies` rewrite keeps the
  map/cell/fold loop order, `density.py` only adds the fold index to the payload, `reduced.py`,
  `policy.py`, `joint_density.py`, `atmle.py` and `structural.py` only wrap calls).
  `map_parallel` takes the old branch when `handover()` is `None`. The serialize header gains a
  key only when kept learners exist. `ConstantFit.predict`/`predict_proba` change no default path
  (every reader tests `isinstance(model, ConstantFit)` first).
- **Exactly-once filing (check 2).** Coverage test (b) is a real gate on the "no fit bypasses the
  choke point" side: realized counting-learner fits must equal kept plus not-kept filings, so a
  fit that skips `file_fit` fails it. The static gate finds every direct `.fit` in `src/`. The
  six `not_kept` sites are the selection-only fits the plan names, and I traced each: the
  learned rule's inner cross-fit, the EP-rule size step, the tuned cap preflight (read only by
  `preflight_*_policies`, `tmle.py:5845`, `:5857`), bootstrap replicates, the cluster jackknife,
  and EP's size selection.
- **Nesting and ownership (check 3).** EP's inner TMLE files into EP's draw through
  `engine_fit`; `repeats>1` on EP is refused before any fit (`ep_rep.py`). `continued_by` covers
  `TMLE._resolved()`. `refute` (placebo, subset, random common cause) opens no store
  (`refute.py`), because it refits through `refit`, which opens no draw. The jackknife refitter
  is built with `keep_learners=False` and runs under `not_kept`. A-TMLE's `owner = object()`
  lives for the whole `with`.
- **Refusals (check 4).** Construction: CTMLE (`ctmle.py:2477`), every `_SequentialEstimator`
  subclass (`estimator.py:5840`, before any other validation), `rank_exposures`
  (`exposure_ranking.py:960`, before the first fit). Translation: `TMLEMethod.estimator_kwargs`
  refuses the longitudinal route (`methods.py:1658`), `continuous_kwargs` refuses the
  continuous-time engine (`survival/data.py:258`). `ContinuousLongitudinalTMLE` has no method
  route, so nothing is missing there. The method meta-check enumerates every `*Method` on both
  routes. DRTMLE, AdaptiveIPTW and A-TMLE refuse an intermediate the same way with the option on
  and off (`cde.py`).

## Blocking

### B1. A kept learner returned from a loky worker overwrites the user's class in their session

`src/cleverly/learners/_keeping.py:739-773` (`run_in_frame` returns the fitted objects) and
`src/cleverly/utils/parallel.py:196-211` (`_map_in_frame` lets joblib unpickle them in the
parent). The fixture that hides it: `tests/unit/test_keep_learners.py:228-247`
(`counting_classes`).

Mechanism (cloudpickle 3.1.3, joblib 1.6.0): a class that is not importable by name (defined in
`__main__`, a notebook cell, or by `type()` at run time) is pickled by value with a class-tracker
id. When the parent unpickles the worker's return, `_lookup_class_or_track` finds the parent's
own class under that id, and `_class_setstate` then `setattr`s every attribute of the pickled
state onto it. The user's class keeps its identity, but each method is replaced by a copy whose
`__globals__` is a fresh dict holding only the globals the method referenced, as they were when
the worker pickled them.

Failure scenario (`dyn.py`): a script defines `SCALE = 1.0`, `CALLS = []` and
`class MyLR(LogisticRegression)` whose `fit` appends `SCALE` to `CALLS`. It runs
`TMLE(outcome_learner=MyLR(), treatment_learner=MyLR(), n_folds=3, keep_learners=True, n_jobs=2).fit(...)`,
then sets `SCALE = 2.0` and calls `MyLR().fit(...)` once more.

| keep, n_jobs | `MyLR.fit` replaced | `fit.__globals__ is globals()` | module `CALLS` after the last call |
| --- | --- | --- | --- |
| False, 2 | no | yes | 1 entry, `SCALE = 2.0` |
| True, 1 | no | yes | 7 entries |
| True, 2 | **yes** | **no** | **0 entries**: the call appended to the copied globals and read the stale `SCALE` |

After one keeping fit at `n_jobs >= 2`, the user's own class silently stops reading and writing
their module's state: a counter, a cache, a hyperparameter global, a helper function redefined
in a later notebook cell. Later fits with that class, keeping or not, can then give different
numbers, and nothing warns. The default fit is safe, because no fitted learner returns from a
worker. The test fixture rebinds the methods after each test, so the suite passes, and it shows
that the implementer saw the mutation. The docs sentence "A class defined in a notebook comes back
from a worker process as a pickled copy" (`docs/technical-reference/nuisance-learners.md:266`)
is wrong: the user gets back an instance of their own class, and the class has been changed.

`loads()` in the session that wrote the artifact does the same thing (`dyn2.py`: replaced with
`keep_learners` True and False). That predates K1, because a result already pickles its
config's unfitted learners. It is N7 below, not this finding.

Fix (the smallest that removes the mutation):

- In the worker, when `frame.pid != os.getpid()`, return the entries as the
  `cloudpickle.dumps` bytes that `_check_picklable` already computes. This also removes the
  second serialization.
- In the parent, load those bytes in `merge_entries` with a `pickle.Unpickler` subclass. Its
  `find_class` swaps cloudpickle's `_make_skeleton_class` and `_class_setstate` for wrappers:
  when the tracker hands back a class that existed before this load, `_class_setstate` leaves it
  unchanged. The learner instance then uses the user's class as it is.
- A cruder alternative: snapshot `vars(cls)` of every class in
  `cloudpickle.cloudpickle._DYNAMIC_CLASS_TRACKER_BY_CLASS` before the `Parallel` call in
  `_map_in_frame`, and restore each changed attribute afterwards.
- Either way, pin the private cloudpickle names in a test, so that a cloudpickle release that
  renames them fails CI instead of silently bringing the mutation back.
- Tests:
  - delete the `counting_classes` fixture;
  - add a witness: a run-time class's methods, and their `__globals__`, are the same objects
    after a loky `keep_learners=True` fit;
  - add a control: the same assertion fails with the plain object return (the current code).
- Rewrite the docs sentence to say what happens.

### B2. A learner fit directly at a keeping site runs its inner `fit_learner` calls in the keeping frame, and SuperLearner turns the resulting `KeepingError` into a false `DataError`

The sites:

- `src/cleverly/interventions/tuning.py:600-612`: `fit_tuner` calls `model.fit` directly and
  only wraps the later `file_fit` in `kept_as(nuisance="tuner")`.
- `src/cleverly/interventions/fitted.py:230`: `fit_policy` calls the user's `fitted.fit(frame)`.
  It is called per fold at `estimators/_tuned_policies.py:989`, outside any key.

Neither call runs under `inside_learner()`. When the learner or callable fits a cleverly
`SuperLearner`, each candidate goes through `fit_learner` → `file_fit` in a `"keep"` frame that
has no `nuisance` (only `regimen`), so `file_fit` raises `KeepingError`. The candidate CV in
`learners/super_learner.py:533-543` has `except Exception: return index, test, None`, which
swallows it.

Failure scenarios, each run with the option off and on:

- `tuner_sl.py`: `TMLE(..., policies=[Shift(1.0, cap=SupportBoundary(SuperLearner([gb_quantile, lr]), 0.5, features=("W",)), target="fold_average"), Shift(0.0, cap=None)], keep_learners=...)`
  on `lawp.sample(240, 11)`. Off: fits. On: `DataError: every learner in the library failed to fit`.
  `tuner_sl2.py` shows the six swallowed errors were
  `KeepingError: a GradientBoostingRegressor was fit with no kept-learner key ({'regimen': 'tuned'}, role None)`.
- `fitted_sl.py`: a `FittedPolicy` whose `fit(frame)` fits a `SuperLearner` to choose its shift.
  Off: fits. On: the same `DataError`.

So the opt-in turns a valid fit into a refusal that blames the user's library. That breaks the
plan's rule that a defect stops the fit loudly as a `KeepingError`. A callable that calls a
cleverly learner other than a Super Learner gets a raw `KeepingError` instead, which is a crash
of a supported composition.

Sibling search (check 6): the other direct `.fit` calls the static gate allows in point-family
code are `WorkingDictionary`/`_working_basis` (no `fit_learner` inside), `screeners`
(scikit-learn only), the estimator `fit`s in `study.py` and `ep._nuisances` (handled by
`keeping`), and post-fit tools (no keep frame). No other instance. The longitudinal
`regimen.py:1686` `fit_policy` is a K2 concern with the same fix.

Fix:

- Run `model.fit` in `fit_tuner` (both attempts) and `fitted.fit(frame)` in `fit_policy` under
  `inside_learner()`. That is the plan's rule for "the fits a learner makes inside its own
  `fit`".
- Make the broad handlers re-raise `KeepingError`: `super_learner.py:542`, and the bootstrap
  replicate handler at `inference/bootstrap.py:870-873`. Today a mis-scoped site inside a replicate
  would be counted as a failed replicate, as the existing control at
  `test_keep_learners.py:628-636` shows. That way a defect can never become a refusal or a
  dropped replicate.
- Make the static gate require `inside_learner` (or `fit_learner`) around any direct `.fit` in
  a function that calls `file_fit`. Today calling `file_fit` anywhere in the function exempts
  every `.fit` in it (`test_keep_learners_sites.py:_calls_file_fit`).
- Add both probes as tests, each with the option on and off.

## Should-fix

### S1. The "right model per fold" witness covers one nuisance; mislabelled folds elsewhere pass the suite

`tests/unit/test_keep_learners.py:485-501` checks only the plain TMLE `"propensity"` key. The
plan's table (section 3.6, "right model per fold") also names:

- `outcome_by_arm`, missingness and a Super Learner;
- DRTMLE inner designs and AdaptiveIPTW leave-two-out pairs;
- A-TMLE and a vector treatment;
- the "fold isolation" row (flip a held-out row's target: that fold's kept learner is bitwise
  unchanged; flip a training row: it moves).

Coverage test (a) (`_check_every_fold`, `:180-198`) checks only the set of labels.

Verified mutation, on a scratch copy: file fold `k`'s model under `k + 1` in
`learners/density.py:2173` (`fold_label(fold, folds)`) and in both `reduced.py:1218` and `:1359`
(`held_out(index, folds)`). All 265 tests of `test_keep_learners.py` still pass. A kept density,
or a DR-TMLE reduced regression, that predicts the wrong fold's rows would ship unnoticed.

Fix: parametrize the stitched-prediction witness over one key of each fold loop. That means
`cross_fit_companion` by arm, `fit_conditional_density`, `classifier_ratio`, `_foldwise_column`,
`_slab_column`, a `(k, m)` key of `fit_inner_designs` or `fit_fold_mechanisms`, and A-TMLE's
fold pairs, and the witness keeps its `k + 1` control. Add the fold-isolation row.

### S2. Coverage (a) does not tie the store to the fit's nuisances, so a wrongly placed `not_kept` passes

Plan (a): "every nuisance row of `study.diagnostics.nuisance_models()` has a kept `FoldFits`
under its key". This check is not built. Test (b) (`:310-347`) accepts any filing made under
`not_kept` as excluded, as long as it carries a reason. It never checks which fits a case
excludes.

Verified mutation, on a scratch copy: replace both
`with kept_as(nuisance="missingness", role="missingness_learner"):` in `_nuisance.py` (`:2927`,
`:4075`) with `with not_kept("mutation"):`. All 269 tests pass, and the missingness mechanism
leaves the store entirely. The code as written keeps it: I read all six `not_kept` sites. But
the gate that is supposed to stop an estimator from shipping with some of its learners kept
cannot see this regression.

Fix: per counted case, assert the exact set of not-kept reasons (empty for most cases;
`{"EP size selection"}` for `study:ep_cv`, and so on). Also assert that the store's
`(nuisance, role)` pairs cover the nuisance rows of `nuisance_models()`, or of the result's
`diagnostics`, as the plan says.

### S3. The A/B replay ran 13 studies, not `--all`

The PR body (Evidence) replays a hand-picked list. `docs/architecture-invariants.md:62-67` and
plan section 3.6, "Neutrality" 1, require `replay --all --replicates 20 --jobs 4`. K1 rewrites
shared loops that the list does not exercise:

- AdaptiveIPTW's key solver (`adaptive_iptw*` studies);
- `classifier_ratio` and the policy-set ratio loops (`policy.py`, `joint_density.py`);
- the learned-rule fold loop (`_rule_learners.py`);
- tuned caps (`_tuned_policies.py`) and vector densities.

The in-suite on/off check does not replace the replay, because it compares the branch with
itself, not with `main`. Fix: run `--all` at the merge base and at the head, and paste the output.

### S4. DR-TMLE and AdaptiveIPTW keep every alternation round; the memory rule and the `round` docs leave this out

`estimators/drtmle.py:1633` (`kept_as(round=next_round("reduced"))`) and `iptw.py:1584`.
`dr_rounds.py` (n = 2,000, 5 folds, binary outcome, linear learners) keeps 50 keys and 270 fitted
learners for two primary nuisances. Rounds 0 to 14 hold the reduced regressions, and `max_outer`
lets the alternation run to its cap (the registered study used 100).

- With Super Learners, each holding `cv_predictions_` (n × L), the kept size grows as
  rounds × folds × arms × 3. The docs' rule of thumb ("draws × folds × kept nuisances",
  `nuisance-learners.md:271`; `run-time-and-memory.md`) leaves out the round factor, so it can
  be off by one to two orders of magnitude.
- `round` is a call counter of `_fit_reduced`, not the alternation iteration. Rounds come out as
  `{0: qr, gr1, gr2; 1: gr1, gr2; 2: qr; 3: gr1, gr2; ...}`, so `round=k` means a different
  iteration for `qr` than for `gr1`. The docs (`nuisance-learners.md:239`) say "the round of a
  reduced regression refitted in every round".

Fix: decide which rounds are kept.

- If every round stays, document the factor, and define `round` as "the k-th refit of this
  family". Better, number it by alternation iteration, and say that the last round's learner is
  the one behind the reported reduced nuisance.
- Or keep only the final round's learners. This matches "fits whose predictions enter the
  estimate" just as well and bounds the memory.

### S5. Two docs statements contradict the code

- `docs/technical-reference/scope-and-refusals.md:783`: the unpicklable-learner row says
  `implementation_gap`. `_check_picklable` (`_keeping.py:776-787`) raises
  `MethodConfigurationError(text)` with no `reason=`, so the code is the class default,
  `invalid_declaration`. Pass `reason=RefusalReason.IMPLEMENTATION_GAP` (it is a gap, not a bad
  declaration), and assert the reason in
  `test_an_unpicklable_learner_is_refused_from_a_worker_process`.
- `nuisance-learners.md:266`, "comes back ... as a pickled copy": see B1.

## Nits

- **N1.** `kept_as(...)` arguments are evaluated on the default path, so the frames do more than
  the "one `ContextVar.get`" the module docstring and plan claim. Examples:
  `str(data.stratum_label(code))` (`reduced.py:1120`), `float(arm)`, `_branch_names(...)`
  (`policy.py`), and the `kept_roles` dict (`drtmle.py:1626`). Each is cheap, deterministic and
  draws nothing, but the claim should say "no check and no filing", or the arguments should be
  computed lazily.
- **N2.** `serialize.py:188`: the `ModuleNotFoundError` branch drops `_payload_note(saved)`, so a
  cross-version load that also misses a module loses the version line. Add the note to the
  new `ImportError`.
- **N3.** `ctmle.py:2477` tests the truthiness of `kwargs.get("keep_learners")`. So
  `CTMLE(keep_learners="no")` gets the CTMLE refusal, not `check_keep_learners`'s "must be True
  or False". Call `check_keep_learners` first.
- **N4.** `tests/unit/test_keep_learners_sites.py:43-44` gives `screeners.build` and
  `_lasso_screen` the reason "inside a learner's own fit". They actually run from
  `ScreenedLearner.screen.support(rows)` through `learner_for_rows` in the fold loop
  (`_nuisance.py` `fit`). The accurate reason is "the screen's selection fit, held by the kept
  learner's `ScreenMask`".
- **N5.** `tmle.py:3922`: on the shared-nuisance CDE path (`shared is not None`), `handles` stays
  empty, so `reopened(None)` runs targeting with no draw frame. No targeting step refits a
  learner on that path today (DRTMLE and AdaptiveIPTW refuse `intermediate=`, `cde.py`). A
  future one would raise "fit outside a draw". `_prepare_shared` could return its handles.
- **N6.** The plan says the option enters provenance and the cache key only when `True`. Neither
  is built: `provenance.record` and `_cache_key` never see it. This is harmless, because the
  cache is per result. Record the deviation in the plan or the PR body.
- **N7.** Pre-existing, outside K1: `loads()` in the writing session replaces a run-time class's
  methods for any result, default ones included (`dyn2.py`). The loader B1 adds could be reused
  in `_read`. Otherwise file a roadmap item.
- **N8.** Docs detail:
  - the key table names EP's `"final"` only, while the code uses `"ratio"` on the log-ratio
    scale (`ep.py:1728`);
  - `component` also carries the structural nested mean's factor label (`structural.py:762`);
  - the `Runtime` docstring (`methods.py:1016`) names only CTMLE and the continuous-time engine
    as refusing, not the longitudinal route or `rank_exposures`.

## Re-review (head 02325f62a)

Fixes read: 97acf4893, 81428641a, 02325f62a (and the merge 9ac6bf46f of origin/main 7ed98ccdb,
whose files I ignored). Updated PR body: `/tmp/claude-0/x94-pathb/pr-k-body.md`.

**Verdict: not ready to open the PR.** One new blocking finding (R1), introduced by the B1 fix.
It is a two-line change. After it, the PR can open without another full review: a narrow check of
R1 is enough. Open: **1 blocking, 1 should-fix (S3, waivable), 1 nit (N5, accepted).**

What I ran (targeted only):

- `pytest -q -n 8 --dist loadgroup tests/unit/test_keep_learners.py tests/unit/test_keep_learners_sites.py tests/unit/test_serialization.py`:
  339 passed in 31 s.
- The first review's probes again, on the new head (`scratchpad/k1/`):
  - `dyn.py` and `dyn2.py`: the class is not replaced and its globals stay the module's, for
    `keep_learners` on and off, at `n_jobs` 1 and 2, and on `loads()` in the writing session.
  - `tuner_sl.py`: the fit now succeeds with the option on and keeps
    `LearnerKey('tuner', regimen='tuned')`. `fitted_sl.py` now succeeds as well.
  - `dr_rounds.py`: rounds 0 to 7 each hold `qr`, `gr1` and `gr2`.
- New probes: `save_dyn.py` and `load_dyn.py` (a fresh process loads a run-time class in full,
  and a second load reuses it), and `race.py` (R1).
- The mutations again, on a fresh scratch copy of the head (`scratchpad/k1/mut/`):

  | mutation | result |
  | --- | --- |
  | density fold `k` → `k+1` | 3 failed |
  | reduced fold `k` → `k+1` | 3 failed |
  | missingness under `not_kept` | 6 failed |
  | `merge_entries` uses plain `pickle.loads` | 1 failed (the run-time class witness) |
  | `inside_learner` removed from `fit_tuner` | 2 failed (the repro and the static gate) |

### Status of the first review's findings

| finding | status | evidence |
| --- | --- | --- |
| B1 class overwritten by a loky return | fixed, but the fix brings R1 | `dyn.py`; the witness test, the plain-pickle control and the cloudpickle-name pin are present; the fixture is deleted |
| B2 inner `fit_learner` calls in a keep frame; SuperLearner swallowing | fixed | `tuner_sl.py`, `fitted_sl.py`; SuperLearner (`super_learner.py:543`) and the bootstrap (`bootstrap.py:872`) re-raise `KeepingError`; the static gate now requires `inside_learner` plus `file_fit` (with its own mutation test) |
| S1 fold-label witnesses | fixed | fold isolation on 14 cases; the density and reduced mutations now fail |
| S2 store vs nuisances, not-kept reasons | fixed | `NOT_KEPT` per case, a check against `nuisance_models()`; the missingness mutation fails. The cluster jackknife has no counted case, which I accept: its frame is a refit, `keep_learners=False` |
| S3 replay `--all` | partly fixed, still open | 20 studies, each loop K1 rewrote now has a study, `compare: equal`. The body says plainly that `--all` was not run. The invariant (`architecture-invariants.md:65`) still says `--all`: run it, or have the coordinator record a waiver |
| S4 rounds | fixed | `round` is now the per-family alternation iteration, per draw (`reduced.py:715`, `:383`; AdaptiveIPTW's per-spec counter was already per iteration). The memory text names the round factor |
| S5 docs vs code | fixed | `_pickled` raises with `IMPLEMENTATION_GAP`; the notebook-class sentence is rewritten and now true (`dyn.py`) |
| N1, N2, N3, N4, N6, N8 | fixed | N1: the module docstring states that the arguments are evaluated. N2: the version note is added to the `ImportError`. N3: `check_keep_learners` is called first. N4: the screen reason. N6: noted in the body. N8: the key table and `Runtime` docstring |
| N5 shared CDE path | skipped, accepted | the body's reason is true: a future refit raises `KeepingError` loudly, so nothing is dropped silently |
| N7 `loads()` in the writing session | fixed | `_read` uses `load_kept` (`dyn2.py`: not replaced). This also brings R1 |

### New findings

#### R1 (blocking). `_KeepingUnpickler` can leave a class hollow when the class it found is collected during the load

`src/cleverly/learners/_keeping.py`, `_KeepingUnpickler._skeleton` / `_setstate`. The unpickler
now runs on **every** `cleverly.load()` and `loads()` (`serialize.py:191`), not only on
`keep_learners` results.

`_skeleton` tests `tracker in _DYNAMIC_CLASS_TRACKER_BY_ID` under the lock, then releases the
lock and calls cloudpickle's `_make_skeleton_class`. That function allocates a new skeleton with
`types.new_class` and then calls `setdefault` on a `WeakValueDictionary`. Classes always sit in
reference cycles, so a tracked class whose last strong reference is gone stays in the weak dict
until the cyclic collector runs. A collection can run on any allocation, including the one
inside `types.new_class`. When it collects the old class at that moment:

1. `setdefault` stores and returns the new, empty skeleton;
2. `_existing` already holds its id, because `held` was computed before;
3. `_class_setstate` is skipped.

The loaded learners then belong to a class with no methods of its own. They silently fall back
to the base class's `fit`/`predict` (or raise `AttributeError` on a custom method).

Failure scenario (`race.py`):

1. `r = loads(blob)` for a result holding a `__main__` learner class.
2. `del r` with gc disabled, so the class is cyclic garbage but still tracked.
3. Load `blob` again, with a `gc.collect()` inside `types.new_class` standing in for an
   automatic collection.

Result: `class has own fit/score_tag: False False`. In a notebook the same sequence is
`r = load(path)` run twice, with the old result's class waiting for collection. That is rare,
but the result is silently wrong, and it is a regression: plain cloudpickle fills the new
skeleton. A collection that lands between the check and the lookup has the same effect, and
`gc.collect` from another thread is enough for that.

Fix: hold a strong reference, and decide "existing" by identity after the call:

```python
prior = pickler._DYNAMIC_CLASS_TRACKER_BY_ID.get(tracker) if tracker is not None else None
cls = make(*args)
if prior is not None and cls is prior:
    self._existing.add(id(cls))
```

`prior` keeps the old class alive across `make`, so the lookup returns it. A class created
fresh can never be skipped. Add `race.py` as a test (a forced `gc.collect()` in
`types.new_class` via monkeypatch), with the current membership check as its mutation control.

#### R2 (nit). Dynamic Enum classes are still overwritten

cloudpickle builds a dynamic `Enum` through `_make_skeleton_enum`, which the unpickler does not
wrap. A run-time Enum held in the session is therefore still overwritten by `_class_setstate`.
This is the old behavior, not a regression, and it is rare in a learner. Either wrap
`_make_skeleton_enum` the same way, with its tracker id at `args[5]`, or name the limit in the
`load_kept` docstring.

### Regressions looked for, none found

- `load()` switched from `joblib.load` to a plain unpickler. `_write` writes the payload with
  `cloudpickle.dump` (joblib writes only the header), so nothing in the payload needs joblib's
  array wrappers. `test_serialization.py` passes. A genuinely new class gets its full state
  (`load_dyn.py`).
- The worker path now sends bytes and loads them in `merge_entries`, in task order, and
  collisions are still checked. The second serialization of the first review is gone. The
  threading and `n_jobs=1` paths return objects as before.
- The default path: the new code runs only under a keep frame, or on `load()` (R1).
