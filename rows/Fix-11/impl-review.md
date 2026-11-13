# Fix-11 implementation review

**Verdict: merge after fixes.** B1 is a one-paragraph README rewrite. M1 and M2 are small code
changes, each needing one test. None of them needs a study rerun, and no other reviewer has to
look again once the fixes come with their tests.

Counts: 1 blocker, 2 major, 5 minor, 0 nit.

Reviewed: `git diff 0ffb28e...claude/project-thread-1tqhtc` (8d83500..55bc384), plan rev 2,
`plan-review.md` and `progress.md`. I did not re-raise the cause, the design, or the owner's
decision of 2026-11-13.

## Verified, no finding

- **Plan conformance (check 1).** Items 1 to 5 are built as the plan describes: `seed_unset`,
  seeding in `SuperLearner.fit`, `resolve_learner`, the replay audit, and the A-TMLE working basis.
  Item 6 and section 5 are superseded by the owner's decision. `tests/studies/` is byte-identical
  to 0ffb28e, so `CONFIGURATION` still describes run 2. Every docs item in section 6 is present.
  The change to `_select`'s argument order is justified: `tests/unit/test_atmle_engine.py:734`
  replaces the last positional argument. I traced it, and `force_arm` is still last.
- **The extra sites.** The EP final learner, the g-formula learners, and the marginal quantile
  and tail learners can each move a result only where a learner's `random_state=None` drew from
  numpy's global generator. No cleverly learner class besides `SuperLearner` has a
  `random_state`, so no site had a `None` that meant a fixed default.
  - g-formula: `GLM` exposes no `random_state`, so `seed_unset` returns the same object and
    `_instance` keeps its `isinstance(template, GLM)` path. The estimator's `random_state` is the
    right choice over the simulation seed: that seed is a uint64 shifted right by 2, outside
    scikit-learn's range. Bootstrap replicates are copies with the same `random_state`, as in
    LTMLE.
  - Registered studies: the g-formula studies declare `GLM` or `None`. `ep_cate` declares HGB with
    `random_state=0`. `marginal_bound_coverage` uses the default candidates. The A-TMLE studies
    pass `basis`, which is deterministic. None of these can move.
- **Correctness of `seed_unset` (check 2).** Probes and tests cover deep keys
  (`model__random_state`), a Pipeline inside a library, an explicit int or `RandomState` that is
  kept, a caller that is never mutated, and the identity return when nothing is unset.
  - A `SuperLearner` nested in a library gets its top-level `random_state` seeded and seeds its
    own candidates at fit; `library` is a list that `get_params` does not expand.
  - One-vs-rest members are built with `random_state=self.random_state` and seed themselves.
  - `resolve_learner` still validates the learner and seeds a fallback learner too.
  - A-TMLE always passes an int seed, a fresh one under `None` (`atmle_result.py:845`).
- **Replay audit, the cases the plan names.** These are all correct: `SL(7)[RF(None)]` accepted,
  `SL(None)[RF(None)]` under `None` refused, a `RandomState` reported as non-integer, a Pipeline
  member, `SL(7)[SL(None)[RF(None)]]`, and a bare forest under LTMLE 7 or `None`. The exception is
  M1.
- **Tests (check 3).**
  - Ran the new file, the three longitudinal tests, the `TestTheLongitudinalWrappersKeepTheInnerCode`
    class and the `force_arm` control: 27 passed.
  - Mutation 1: `super_learner.seed_unset` replaced by the identity. 8 of the 18 tests in
    `test_learner_seeding.py` fail, including the ensemble, one-vs-rest, nested, `resolve_learner`
    and A-TMLE tests.
  - Mutation 2: the audit restored to the old rule. Both audit tests fail.
  - Test 1 is the nonzero witness that keeps the determinism checks from passing vacuously.
- **Rules (check 5).** `ruff check` and `ruff format --check` are clean on the changed files, and
  `mypy` passes on the four main modules. The `seed_unset` doctest passes.
  `test_documentation_prose.py` and `test_study_provenance.py` pass (173). `python -m tests.prose`
  reports no unjudged finding, so the ledger needs no change. The commits follow the
  compatibility rules: no aliases and no migration code. The bit-equality tests compare two fits
  in one process, so they carry no rtol risk across platforms. Nothing depends on the Python
  version.
- **No module seeds the global generator** (grep of `src/` and `tests/`; only the new test does,
  and it restores the state).

## Findings

### B1 (blocker). The README attributes a run-to-run spread to "the gap" between the committed run and main

`tests/canonical/adaptive_tmle_selective/README.md:39-40`: "The Fix-5 A/B replay of 20
replicates measured the gap in the estimate at a median of 2e-5 and a maximum of 0.007."

- What Fix-5 measured (`rows/Fix-5/progress.md:296-300`): two side-A replays, both at main
  1702164, which differed from each other (median 2.0e-5, max 0.0072). That is the spread between
  two unseeded runs. It is not the distance from the committed rows to a replay at main.
- Both of Fix-5's runs postdate #605, which the same paragraph names as the second cause. The
  NNLS-to-`cc_ls` move is therefore in neither number, and the committed-to-main gap was never
  measured.
- The rounding is fine. The attribution is the problem.

**Fix.** State what was measured: "two unseeded replays at main differed from each other by a
median of 2e-5 and a maximum of 0.007 in the estimate". Then either quote the measured gap to the
committed rows or say it was not measured. The branch side of the A/B replay now running prints
each study's gap to its committed rows (`replay_committed.py`, `rtol_to_committed`), so the gap
can be read from that run's output for `adaptive-tmle-selective` at no extra cost.

### M1 (major). The audit accepts a `None` that the ensemble's seed never reaches

`src/cleverly/longitudinal/estimator.py:1316-1342`. Under a seeded `SuperLearner`, `visit` passes
the inherited seed through every `Mapping` and `list` value it walks. `seed_unset` reaches only
the keys of `get_params(deep=True)`, which does not expand a list or dict held in a parameter, so
the two walks disagree.

Probe (scikit-learn 1.9.1):

- The candidate is `GridSearchCV(TransformedTargetRegressor(regressor=Ridge()),
  {"regressor": [RandomForestRegressor(n_estimators=5)]}, cv=2)`, inside
  `SuperLearner(..., random_state=7)`.
- `_replay_random_state_omissions` returns `()`, so the learner is accepted.
- Fitted under `np.random.seed(1)` and `np.random.seed(2)`, the ensemble's predictions differ by
  up to 1.97.
- At 0ffb28e the same learner was refused as `UNSEEDED`, so this case regressed.
- The invocation-time `fitted_bound_mismatch` preflight would still refuse the curve. Meanwhile
  `replayability(result).refit_nuisances` reports a replay that cannot happen. The audit is meant
  to accept exactly what replays exactly, and here it does not.

**Fix.** Make the audit apply the function the fit applies. In the `SuperLearner` branch, visit
`[seed_unset(member, seed) for member in library]` (or the `(name, member)` pairs) with
`inherited=None`, and drop the inheritance everywhere else. Add one test case: the grid above
under `SL(7)` is refused.

### M2 (major). The direct-fit audit missed the learned-rule EP final learner; the table is incomplete

Re-running the search rule (check 6) found two sites missing from the audit table.

**`src/cleverly/interventions/_rule_learners.py:556`.** This call fits the user's declared EP rule
`learner` raw:

- `fit_fold_rules` (`:692`) passes `learner` unresolved to `fit_fold_rule`.
- The EP branch (`:405-415`) hands it to `ep_fold_curve`, which calls `curve_from_pieces(...,
  final_learner=learner)`. That reaches `fit_learner(clone_learner(learner))` at `ep.py:387`.
- The non-EP branch of the same function does call `resolve_learner(learner, random_state=seed)`
  (`:425`), and the fold `seed` is in scope.
- Consequence: a seeded `LearnedRule(loss="ep", learner=<forest with no seed>)` fit is not a
  function of its seed. The new invariant bullet ("A user learner fitted outside those two routes
  takes the seed in scope through `seed_unset`") is false for this site.
- No registered study is affected: `_learned_rule_ep_law.py:76` declares no learner.

**Fix.** Use `learner=seed_unset(learner, seed)` in the EP branch, and add a `_RecordsSeed` test
like the EP one. Mirror the change in the study harness `tests/studies/_learned_rule_law.py:311`,
which rebuilds the curve from the raw `rule.learner`. For the study's `None` learner this changes
no result.

**`src/cleverly/datasets/treatment_rules.py:300`.** `learned_rule_truth` refits the caller's
`outcome_learner` through `fit_on_rows` with no seed. Its docstring requires a deterministic
learner, so this is a recorded exception, not a defect. Name it in the audit and in the
invariant's exception paragraph, or seed it with `result.repeats[0].seed`.

The rest of the table checks out. The `fit_learner(`, `clone_learner(`, `clone(` and `.fit(` hits
in `src/cleverly` are either covered by `resolve_learner` upstream or are internal fits:

- covered upstream: `reduced.py`, `ctmle.py`, `_nuisance.py`, `structural.py:603`,
  `dose_response.py`, and `policy.py`'s `classifier_ratio` via `treatment_model`;
- internal fits or estimator-level `.fit`: `refute.py`, `drift.py`, `study.py`,
  `validation/*`, `variable_importance.py`;
- `tuning.py:468` is the recorded exception.

### m1 (minor). A nested object with `get_params` and no `set_params` escapes as a raw AttributeError

`src/cleverly/learners/_fitting.py:140-142`. The refusal is written only for a top-level learner
without `set_params`. A Pipeline step with `get_params` and no `set_params` and an unset
`random_state` passes the `callable(set_params)` test on the Pipeline.

- `Pipeline.set_params(s__random_state=3)` then raises `AttributeError: 'Step' object has no
  attribute 'set_params'` (probed).
- That pipeline fitted at 0ffb28e. It now crashes any seeded fit, outside `SuperLearner`'s
  per-candidate guard.

**Fix.** Wrap the `set_params` call in `except (AttributeError, TypeError, ValueError)` and raise
the `MethodConfigurationError` that is already written, naming the learner and the keys.

### m2 (minor). A `SuperLearner` with a `Generator` seed now silently loses its stochastic candidates

`super_learner.py:339`. `make_folds` accepts a `Generator`, so
`SuperLearner(random_state=np.random.default_rng(0))` fitted at 0ffb28e. Now every candidate with
no seed of its own is given the `Generator`. scikit-learn rejects it at fit, and the candidate is
dropped with "dropping learner(s) ['rf'] from the ensemble: fitting raised". Probed: only `ols`
survives. A `Generator` is outside the documented type (`int or None`), but the result changes
silently.

**Fix.** Seed only from an `int`/`np.integer` (or `RandomState`) seed, so `seed_unset` returns
the learner unchanged otherwise. Alternatively, refuse a `Generator` in `SuperLearner.fit` with a
message.

### m3 (minor). Public docstrings still say only a default learner or a Super Learner inherits the seed

- `src/cleverly/longitudinal/estimator.py:6925-6928` (LTMLE `random_state`): "A default learner,
  and a SuperLearner with no seed of its own, inherit it."
- The same file at `:7246`, `:7532`, `:7998` and `:8218`: "inherited by a default learner".

After item 2, every learner `random_state` that is `None` inherits the seed. These are rendered
API docstrings of public estimators, so CLAUDE.md's "rewrite the text a change touches" applies.

**Fix.** One phrase each: "every learner `random_state` that is `None`, including a Super
Learner's candidates, inherits it".

### m4 (minor). A replay table row omits its one-draw condition

`docs/technical-reference/scope-and-refusals.md:566`: "`LogisticRegression()`, fit with
`random_state=None` | refuses it". Under `repeats` above 1, each draw passes its own seed (a
fresh integer under `None`) to `resolve_learner` (`estimator.py:5234`, `:6736`), so the audit
reads an integer and accepts. `longitudinal-tmle.md:2059` already states the condition.

**Fix.** Write "fit with `random_state=None` at one draw".

### m5 (minor). "The draw's seed" in the marginal bounds is 0 when the draw has none

`src/cleverly/sensitivity/marginal.py:1131-1132` and `docs/architecture-invariants.md:90-91` say
the declared quantile and tail learners take the draw's seed. `marginal.py:898` sets
`seed = int(repeat.seed) if repeat.seed is not None else 0`. Under a fit with `random_state=None`
the user's learner is therefore seeded with 0, which contradicts the same section's "random_state=None
... stays unseeded".

**Fix.** Add "or 0 when the draw has no seed, as the default candidates take" to both places, or
pass `repeat.seed` through as is (`None` stays unseeded).
