# X106 part I design review 3: planned-fit preview (comparison plan rev 3)

**Verdict: REVISE.** Implementation may not start. Every fix is a plan edit; none needs theory, a
study or a pilot.

Counts: 0 blockers, 4 majors, 1 minor, 0 nits. Review 2: 9 of 13 resolved, 4 partly, 0 not.

Stage: plan-review. Reviewer: Opus medium, 2026-11-14. Plan: [comparison-plan.md](comparison-plan.md)
rev 3. Code: cleverly-tmle `ace8199645707126bdefa0cac817493bb903ad3c`, clean tree. Paths are under
`src/cleverly/` unless they start with `tests/`. Every finding comes from reading code. No number
here needed a run.

## Resolution of review 2

| finding | status | evidence |
| --- | --- | --- |
| R2-1 second-level draws | partly | Realization via `refit_seed`, `seed_unset` and the repeat seed is right for an integer `random_state`. Rows are labelled exact "when the outer folds are realized", which also covers a `split_plan` with `random_state=None`, where the repeat seed is fresh entropy (new 1). Bootstrap rows are now upper, but their `min_fits` is not a lower bound (new 2). |
| R2-2 DR-TMLE forcing | resolved | A small cap with a trace check is implementable. The loop records `exit_reason` `"cap"`/`"tolerance"`/`"stall"` (`estimators/targeting.py:1994`, `2245`, `2259`, `2366-2389`). Round 1 cannot stall (`previous is None`, `:2253-2257`), so "initial plus one round" is a valid minimum. Adaptive IPTW records `n_iter` and `failure="max_iter_reached"` (`estimators/iptw.py:1980-1992`). No finding. |
| R2-3 tuner stop rule | partly | Quantile and linear-program tuners now run, and only learner-backed tuners are deferred: right (`interventions/tuning.py:458-466`). The deferred-check names are wrong, and refusals inside `fit_tuner` are not covered (new 3, new 5). |
| R2-4 constructor checks | resolved | 5.1 keeps them in `__init__` and splits the study-layer prefix, with a witness. |
| R2-5 engine parity mechanism | partly | Signature rule and patching are right. The registry does not work under the xdist gate, and some cases pass without reaching a patched entry (new 4). |
| R2-6 exclusion mechanism | partly | A profiler mechanism is now named. As specified, it records a different set from the one it must equal (new 3). |
| R2-m10 bootstrap and `n_failed` | resolved | Rows with `B > 0` are upper, and fixtures assert `n_failed == 0`. |
| R2-m11 patch targets, class set | resolved | 6.1 and 3.3. |
| R2-m12 tuner retry | partly | The retry happens only when weights are `None` or all one. With other weights, the first `TypeError` raises a `CapabilityError` (`tuning.py:470-477`) (new 5). |
| R2-m13 `min_fits` per row | resolved | Table in 3.2; C-TMLE is forced with `patience` at least the path length. The bootstrap row is new 2. |
| R2-m14 7.1 fixture | resolved | Cases, fold counts and the worst-against-median rule are named. The 360 probe command is still "to be copied"; it must be in the evidence directory at implementation review. |
| R2-m15 one-vs-rest task | resolved | `task="classification"` fixture and the per-class sum. |
| R2-n16 KINDS contents | resolved | 5.2. |

## New findings

### 1. Major: second-level rows are labelled exact under a `split_plan` with no seed, where the inner draws are fresh entropy

Evidence. `_repeat_draws` replaces each `None` repeat seed with `_fresh_seed()` before it reads the
`split_plan` (`estimators/tmle.py:4421-4423`, `4439-4450`). Its docstring says the same seed reaches
"the folds, the learners and the C-TMLE selection folds". So with `split_plan=` and
`random_state=None`, the outer folds are fixed (3.3 says `folds="realized"`). But the seed that
`resolve_learner`/`seed_unset` hand to a nested `SuperLearner` (`learners/super_learner.py:346-364`,
`:859`), the C-TMLE `"cv<k>"` branches and the learned rule's inner folds is a new random draw on
each call. 3.2 still labels those rows exact.

Remedy. Make second-level rows exact only when the repeat seed is fixed: an integer `random_state`,
or the recorded seeds that `refit_plan` reads. Otherwise label them "one draw" or upper. Report the
seed state separately from `folds`, and add a `split_plan` with `random_state=None` to the nested
fixture. EP is unaffected, because `refit_seed` uses base 0 under `None`.

### 2. Major: the bootstrap `min_fits` is not a lower bound, and the plan's own fixture breaks it

Evidence. 3.2 sets `min_fits` to the original draw plus "one fit per role per fold per replicate".
A binary outcome regression whose training fold holds a single value gets a `ConstantFit` and no
fit (`estimators/_nuisance.py:1170-1186`). A replicate's resample can produce that fold even when
the original data did not. 6.2 adds a bootstrap fixture "sized so ... a constant inner fold binds",
which is the case where realized falls below this `min_fits`. A dropped replicate (`n_failed`)
also falls below it, yet the record presents `min_fits` to users as a minimum.

Remedy. Count, per replicate, only the roles that cannot be skipped. Mechanism roles are refused
rather than skipped, so they count. The binary outcome and missingness roles count 0. The other
choice is to set `min_fits` to the original draw's fits. State that the minimum assumes no dropped
replicate.

### 3. Major: the profiler window finds every post-tuner check, not the deferred ones, and the pattern misses names 5.3 defers

Evidence.

- 5.3 defers only "the checks that read the fitted tuner" and runs every other check in order.
  6.4 records every check-named call between the tuner fit and the first nuisance fit and requires
  that set to equal `unpreviewed`. On the point route, the window holds `_check_incremental`,
  estimand resolution and all the `_repeat_draws` preflights (`tmle.py:2137-2180`, `4451-4459`).
  On LTMLE it holds `_refuse_policy_variance`, `preflight_known_mechanisms` and
  `_refuse_undeclared_policy_scale` (`longitudinal/estimator.py:5931-5961`). The preview runs or
  must run those, so the equality fails by construction, or `unpreviewed` grows to cover them.
- `path_slots` (`estimator.py:5955`), which 5.3 defers, matches none of `_refuse*`, `refuse_*`,
  `*preflight*` or `_check*`.
- 5.3 says the LTMLE deferred checks lie "between the tuner fit and the first draw". In fact the
  draw comes first (`self._draws` at `estimator.py:5912`, `resolve_tuned_plans` at `:5914`). On the
  point route the continuous-dose site is `preflight_point_policies` (`tmle.py:4278-4283`). 5.3
  names only `preflight_vector_policies`, and `in_sample_policies` is the tuner fit, not a check.

Remedy. Profile the preview the same way. The deferred set is the checks `estimate` calls in the
window minus the checks the preview calls, and that set must equal `unpreviewed` and the pinned set.
Select names by window and difference, not by the name pattern, or extend the pattern to cover every
pinned name. Correct the LTMLE wording and the point-route names.

### 4. Major: the conftest registry does not work under the xdist gate, and replays that reach no patched entry count as passes

Evidence.

- The gate is `pytest -n auto --dist loadgroup` (CLAUDE.md). A registry filled in conftest lives in
  one worker process and fills in test order. The parity test sees only the builds its own worker
  ran before it. "Number of parity cases equals number of registered uses" compares the registry
  with itself, so it cannot detect a missing build.
- `point_entries` has a `"refit"` entry, and `test_continuous_msm_mechanism_refusals.py:180` calls
  `.refit(data)`. `TMLE.refit` goes through `_configured_for_refit` and `_fit_single`
  (`tmle.py:1959`, `1977`), not `fit`. So the replay raises the original refusal and the case
  passes without exercising `_planned_fits`. Refusals raised in `identify()` or in a constructor
  pass the same way.
- The 15 files import the helper by name (`from tests.unit._declaration_support import
  assert_refused_before_any_call`). A wrapper therefore has to replace the attribute before those
  modules import it.

Remedy. Run the replay inside the wrapped helper, straight after its own assertion. That is
independent of worker and order. Assert in each replay that a patched `_planned_fits` or
`planned_fits` was entered. Otherwise the case goes into a pinned "not an `estimate` entry" set
(refit, identify, constructor) with a reason. Compare the case count with a static count of call
sites, collected by an AST scan of `tests/`.

### 5. Minor: refusals inside `fit_tuner` are neither deferred nor previewed, and the retry count is conditional

Evidence. Before or at the boundary learner's fit, `fit_tuner` raises "no rows at risk"
(`tuning.py:455`), design errors (`:462`), and for non-unit weights a `CapabilityError` after the
first `TypeError` (`:470-475`). The 5.3 parity rule turns only the deferred checks into no-ops, so
`estimate` still raises these while a preview that skips the tuner fit does not. The R2-m12
two-fit count holds only for `None` or all-one weights.

Remedy. Have the preview run `fit_tuner` up to `model.fit`. Reproduce the weight refusal with
`supports_sample_weight`, which `longitudinal/estimator.py:213` already imports, or list it in
`unpreviewed`. State the two-fit count with its weight condition.

## Checks with no finding

- DR-TMLE small-cap forcing with trace, and adaptive IPTW forcing (R2-2 row).
- Realizing the nested `SuperLearner`, EP `refit_seed` and C-TMLE/learned-rule draws under an
  integer seed. A `Generator` or `RandomState` seed on a user's `SuperLearner` is deep-copied by
  `clone`, so the preview must draw from a copy and never advance the original. That is an
  implementation detail, not a plan gap.
- Patching engine `fit` to `_planned_fits` with an identical signature is implementable. Subclasses
  that call `super().fit` are covered by patching each class.

## Review 3 follow-up (rev 4)

**Verdict: REVISE.** One major remains (R3-4 refit replay), plus three minors. Each is a one-paragraph
plan edit. Checked against `ace81996`, reading only the five `R3-` edits.

| finding | status | evidence |
| --- | --- | --- |
| R3-1 seed for second-level rows | resolved, one gap | Exact only with an integer `random_state`; otherwise upper on one draw: right (`tmle.py:4421-4423`). The new `folds` value `"outer realized"` is not added to 2.2 (`folds`: `"realized"` / `"one draw"`) or to 3.3. `refit_plan` reads the recorded seeds (3.3), so its second-level rows are exact as well. Say so, or the integer-only rule marks them upper. |
| R3-2 bootstrap `min_fits` | resolved | Only roles with a continuous target add one fit per fold per replicate. `constant_folds` applies only to a binary target with no classes (`_nuisance.py:1165-1166`). A one-valued mechanism fold is refused, not skipped, so that replicate is dropped, and `n_failed == 0` is asserted. |
| R3-3 deferred set by profiler difference | partly | Window minus preview, keeping only functions that raise: right, and needs no name pattern. Two errors in the prose. (a) `path_slots` does not raise in its own code. `_enumerate_paths` does (`longitudinal/hazard.py:2064`, `:2125`), so the code-object rule finds `_enumerate_paths`, and `unpreviewed` must name what the rule finds, not `path_slots`. (b) 5.3 says `preflight_known_mechanisms` "does not read tuned values" and runs in the preview. It takes the tuned `plans` (`estimator.py:5956-5958`), as do `_resolve_tilts` and `_refuse_undeclared_policy_scale` (`:5927`, `:5960`). The preview has no tuned plans, so it cannot run them as stated. Remedy: every call after `resolve_tuned_plans` (`:5914`) that takes `plans` is deferred unless the preview can build the same plans without the tuner. Let the profiler difference decide, and drop the hand list. `_refuse_policy_variance` takes no plans and can stay in the preview. |
| R3-4 replay inside the helper | partly (major) | Replaying inside the helper fixes xdist, and the "reached an entry, or upstream with the same record" rule fixes the empty passes. But `refit` is patched to `refit_plan`, whose signature is `(result)`, while `TMLE.refit` takes `(data, *, random_state, frozen_folds, frozen_seeds, intermediate_value)`. So every refit build replays into a `TypeError` and fails. The patch is also redundant, because `refit` applies its frozen state and then calls `_fit_single` (`tmle.py:1959-1977`), which is patched too. `_fit_single(data, *, intermediate_value, shared)` (`tmle.py:2433-2439`) does not have `fit`'s signature either. Remedy: leave `refit` unpatched, and patch each engine's inner fit entry with a stated adapter that calls `_planned_fits` on the prepared data and the estimator's frozen state. |
| R3-5 `fit_tuner` validation step | partly (minor) | No-rows and design refusals move cleanly. The weighted no-`sample_weight` refusal cannot be decided before the fit without changing behaviour. Today it fires only on a `TypeError` from `model.fit` (`tuning.py:468-477`). A Pipeline boundary learner raises `ValueError` from `Pipeline.fit(..., sample_weight=)` whatever its final step, so it never reaches that branch. `supports_sample_weight` reads the final step (`learners/_fitting.py:181-195`) and would refuse a weighted KNN pipeline with `CapabilityError` where `estimate` now raises `ValueError`, breaking I2's bitwise refusal contract. Check (sklearn 1.9.1): `.venv/bin/python -c "...make_pipeline(StandardScaler(), LinearRegression()/KNeighborsRegressor()).fit(X, y, sample_weight=w)..."` printed `LinearRegression supports True fit(sample_weight)-> ValueError` and `KNeighborsRegressor supports False fit(sample_weight)-> ValueError`. Remedy: leave that refusal at the fit and list it in `unpreviewed`, or name a pre-check that agrees with today's path (a non-Pipeline whose `fit` signature has neither `sample_weight` nor `**kwargs`) and add the Pipeline case to the bitwise witness. |

Counts for rev 4: 0 blockers, 1 major (R3-4), 3 minors (R3-1 `folds` value, R3-3 prose, R3-5).

## Rev 5 check

**Verdict: READY.** Every R3f edit resolves its follow-up finding. Rev 5 introduces one minor and
one nit, and neither blocks implementation. Only the R3f edits were checked.

- R3-1 resolved: 2.2 and 3.3 now define `"outer realized"`, and `refit_plan` is `"realized"`, with
  exact second-level rows from the recorded seeds.
- R3-3 resolved: on LTMLE every call that takes the tuned `plans` is deferred, `_enumerate_paths`
  is named, and the profiler difference decides the list. Nit: 5.3 calls `_refuse_policy_variance`
  a "point check", but it is LTMLE's (`estimator.py:5931`).
- R3-4 resolved: `refit` is left unpatched, and `_fit_single` is patched through an adapter. `refit`
  sets `_frozen_folds`/`_frozen_seeds` on the estimator before it calls `_fit_single`
  (`tmle.py:1959-1977`), so the preview's shared `_repeat_draws` sees the frozen state.
- R3-5 resolved, one new minor: the weight refusal stays at the fit and is listed in
  `unpreviewed`. It is raised inside `fit_tuner` (`tuning.py:470-475`), not in a separate check
  function, so the 5.3 parity rule ("deferred checks patched to no-ops") cannot switch it off.
  Remedy: on a fixture where `estimate` raises that refusal, the parity test asserts that the
  refusal is the one listed in `unpreviewed` and that the preview raises nothing.
