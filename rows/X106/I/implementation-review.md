# X106 part I implementation review: planned-fit preview

**Verdict: fix then merge.** The bitwise refactor (I2) holds on 225 seeded fixtures, and every
count I made myself matches the preview. One route breaks the refusal-parity contract: the trial
route (ATMLE) previews a request that `estimate` refuses before its first learner. The witness
that should have caught it can pass vacuously for that route.

Counts: blocker 1, major 1, minor 5, nit 3.

Reviewed: branch `claude/project-thread-ld3koj` at `312806b8`, against merge base `132849b6`
(the code before the branch, unpacked with `git archive` to
`/tmp/claude-0/x106i/irev/base`). Plan: comparison-plan.md rev 5. Every run used
`.venv/bin/python` and `PYTHONHASHSEED=0`. Before each comparison I checked which source tree
each arm imported (`cleverly.__file__`): `/tmp/claude-0/x106i/irev/base/src/cleverly/__init__.py`
for the baseline, `/home/user/cleverly-tmle/src/cleverly/__init__.py` for the branch. The scripts
are in `/tmp/claude-0/x106i/irev/scripts/`.

## Verified claims

| # | claim (plan section) | evidence | result |
| --- | --- | --- | --- |
| 1 | I2 leaves every `estimate` result, warning and the RNG state unchanged, bit for bit (5.2) | `scripts/bitwise.py` fits every `KINDS` kind with `np.random.seed` fixed. It hashes every numeric array and scalar it reaches from the result (depth ≤ 7), the set of warnings, and `np.random.get_state()` after the fit. Run on the baseline and twice on the branch; `scripts/cmp.py` compares them | 116/116 kinds identical, 28,033 numeric paths, 0 nondeterministic paths |
| 1b | same, on the route-matrix fixtures (tuned caps, EP, ATMLE, longitudinal, survival, every C-TMLE, DR-TMLE and IPTW variant) | `scripts/bitwise2.py` runs the fit side only of `ROUTES`, `VARIANT_ROUTES` and both `STUDY_ROUTES` tables, importing the branch's test modules into the baseline tree with a stub `cleverly._planned_fits` | 100/101 and 9/10 identical. The two differences, `variant:ctmle_unseeded` and `study:atmle_unseeded`, also differ between two runs of the branch (no seed), so they are not I2 |
| 1c | the moved checks keep their order (5.1) | Every line removed from `longitudinal/estimator.py` is re-added, except 6 lines that the new `preview` branch rewrites (`estimator.py:6268-6349`). In `tmle.py` the moves are mechanical wrappers: `_single_preflight`, `_draw_preflight`, `_intermediate_preflight`, `_tuned_policies`, `_prepare_for_fit`. A fit makes as many preflight calls as before (`test_the_fit_calls_its_preflight_as_often_as_before_the_preview`) | no reordering found, and 1/1b confirm it |
| 2 | exact rows equal the realized counts; upper rows satisfy `min_fits <= realized <= fits` (3.2, 6.2) | `scripts/mycount.py`, `mycount2.py`, `mycount3.py`, `mycount4.py`: my own per-role `fit` subclasses plus a class-wide patch of `LinearRegression.fit` and `LogisticRegression.fit`, with no code from `_planned_fits_support` | 21 routes PASS (table below) |
| 3 | 360 candidate fits on the default library, 120 of them random forests; DR-TMLE at most 3170 fits and at least 230 (user guide) | the doc prelude `_EFFECT` run directly: `20 360`, `('random_forest', 120, None)`, lasso `internal_cv` 5, drtmle `3170 230 False`, `DR-TMLE reduction rounds` max 50 | match |
| 4 | the parity replay reaches its patched entries rather than passing vacuously (6.4, R3-4) | a probe plugin (`plug/parity_probe.py`) wraps `assert_preview_parity` across the 14 replayed modules and the parity module | 254 replays: 220 reached an entry (`TMLE.fit` 138, `_SequentialEstimator.fit` 40, `IdentifiedEffect.estimate` 27, `TMLE._fit_single` 14, `IPSI.fit` 1). In the 34 that reached none, the original traceback passes through no engine fit entry, so all 34 are genuine upstream refusals. See M1 for the case nothing guards |
| 5 | the preview fits nothing, tuners and density checks included (6.4) | `scripts/fitsnothing.py` runs every preview of the four route tables plus the three profiler fixtures under `sys.setprofile`. It records any call to a function named `fit`, `fit_transform`, `partial_fit`, `fit_predict`, `_fit`, `fit_learner`, `fit_on_rows` or `fit_tuner`. Positive control: the same hook on `estimate` of `tuned_cap_learner` sees 98 such calls | 114 previews plus the continuous-time preview: 0 calls, 0 errors |
| 6 | the preview moves no shared random state (3.3) | 1 (the RNG digest) and `test_the_preview_draws_no_shared_random_numbers`. `_fresh_seed` uses `SeedSequence` (`crossfit.py:1411`) | holds |
| 7 | the profiler exclusion set is pinned and its mutation fails (6.4) | `test_planned_fits_parity.py:481-536` | passes. Code-derived truth covers only the LTMLE and SDR tuned fixtures; see m4 |
| 8 | coverage is pinned both ways, `UNPRICED` is empty (6.5) | `test_planned_fits_refit.py:205-243`. `test_refusal_codes.py` and `test_sweep_coverage.py`: 82 passed | holds; the parity entries are not pinned (M1) |
| 9 | fast-tier cost (8) | `timing.sh`: `-n 4 --dist loadgroup`, thread variables set to 1 | the 14 replayed modules take 12.41 s at the baseline and 12.35 s on the branch, with 930 passed on each. The four new files take 85.49 s (380 passed), of which one test takes 64.9 s alone (m1). Added CI wall time is about 1.5 min at most, well inside the 1.5 h limit |

Independent counts (realized = my labelled candidate fits; class-wide = every base-class fit):

| route | preview | realized | verdict |
| --- | --- | --- | --- |
| point ATE, Super Learner on both roles, `repeats=2` | exact, 20 fits / 250 candidate fits | 250 class-wide | = |
| three arms, one-vs-rest Super Learner, rare arm (11 rows) | exact, 185 | 185 | = |
| `n_bootstrap=3` | upper, 40 fits (min 25) / 180 | 180 | min ≤ realized ≤ max (at max) |
| C-TMLE greedy `patience=1` | upper, treatment 180 (min 72) | 72 | the minimum is tight |
| C-TMLE greedy, no patience | exact, 198 | 198 | = |
| DR-TMLE `max_outer=2`, three reduced fields | upper, 66 (min 48) | 66 | at the cap |
| DR-TMLE default reduced fallbacks | upper, 930 (min 48) | 354 | within bounds |
| adaptive IPTW `tol=0, max_iter=2` | upper, 30 (min 18) | 30 | at the cap |
| nested Super Learner in a library, seeded | exact, 185 | 185 | = |
| Super Learner of 10 inner folds, 10 clusters, 3 outer folds (cluster cap binds) | exact, 49 | 49 | = |
| Super Learner unseeded inside a seeded engine, clustered | exact, 52 | 52 | = |
| engine unseeded (`folds="one draw"`) | exact, 65 | 65 | = |
| `screen_treatment=True` | exact, 10 | 10 | = |
| binary outcome, `outcome_by_arm`, Super Learner | exact, 225 | 225 | = |
| LTMLE survival, 3 regimens × 2 horizons, censoring | outcome rows exact 18; pseudo-outcome rows upper 9 (min 0) | 39 | = at max |
| same, `repeats=2`, Super Learner mechanism | 162 | 162 | = |
| SDR survival | 51 | 51 | = |
| LTMLE in sample, `n_bootstrap=2` | upper 39 (min 10) | 39 | at max |
| competing causes | 48 | 48 | = |
| EP cv with `final_learner` (3 outer folds × (1 + 5 inner) per role; 3 sizes × 3 + 1 final fits) | exact, 46 | 46 | = |
| EP cv with Super Learner treatment / EP fixed sieve | exact, 208 / 7 | 208 / 7 | = |

Check 6, the new refusals. The learned-regimen refusal names X11
(`longitudinal/estimator.py:6575-6587`). It follows the existing study-layer precedent, which
names X11 (b2) for the same facade gap (`study.py:5036-5045`), and the refusal tests pass. No
finding on X11. The refusal `refit_plan` raises when it cannot count a refit names X106; see m2.

## Findings

### B1 (blocker). The trial preview misses `estimate`'s g_bounds refusal, so the user guide's parity sentence is false on this route

`plan_trial_effect` (`src/cleverly/estimators/atmle_result.py:820-962`) is a second copy of the
start of `fit_trial_effect` rather than a shared prefix, which plan 5.1 asked for ("`_estimate_trial`
... split into a shared 'check and build the engine' prefix"). It never calls
`resolve_g_bounds`, which `fit_trial_effect` runs before any learner (`atmle_result.py:1011`). It
also re-implements only part of the checks `fit_adaptive_tmle` runs before its first learner
(`atmle.py:1849-1864`): form, population, observed and `force_arm`, `check_split`, covariate names.

Command (test fixture `_atmle()` with one override per row):

```
== g_bounds inverted   planned_fits: OK   estimate: ValueError: g_bounds pair must satisfy 0 < lower < upper < 1; got (0.9, 0.1)
== g_bounds 0.6        planned_fits: OK   estimate: ValueError: scalar g_bounds must lie in (0, 0.5); got 0.6
== g_bounds str        planned_fits: OK   estimate: ValueError: g_bounds must be 'auto', a float, or a pair; got 'nope'
```

So the preview prices fits for a call that refuses. That contradicts
`docs/user-guide/methods-learners.md:336-337` ("If the fit would refuse your data or settings
before training its first model, `planned_fits` raises the same error") and the docstring of
`IdentifiedEffect.planned_fits`. The same probe passed on point TMLE, DR-TMLE, C-TMLE, LTMLE and
continuous survival: 30 cases, 1 mismatch, and that one (continuous survival with
`learner_folds=1`) is a refusal raised after the learners ran
(`scripts/parity_probe2.py`).

Remedy:
- Factor the trial pre-learner block into one function that both `fit_trial_effect` and
  `plan_trial_effect` call. It covers learner resolution, `resolve_g_bounds`, `_outer_folds`, and
  the `_check_inputs`/form/population/observed/force_arm/`check_split`/covariate-name checks moved
  out of `fit_adaptive_tmle` the way `check_split` already was. The fit's behavior must stay
  bitwise.
- Add a trial refusal fixture, invalid `g_bounds` at least, that runs through
  `assert_refused_before_any_call`, so the replay covers the route.

### M1 (major). The parity replay passes vacuously for any fit entry not in its hand-written list, and nothing pins that list

`preview_entries()` (`tests/unit/_planned_fits_support.py:414-449`) patches a fixed list: the
`fit` of TMLE, EP, `_SequentialEstimator`, IPSI and the continuous-time engine, two inner
entries, and `IdentifiedEffect.estimate`. When the replay reaches no patched entry, the check at
`_planned_fits_support.py:532-539` accepts any equal record. A real fit that refuses before its
first learner then re-raises the same record and passes, so for an unpatched entry the replay
tests nothing.

Today all 34 no-entry replays are genuine upstream refusals (claim 4). But two paths reach a fit
with no entry on the list:
- the trial function route (`fit_trial_effect` and `fit_adaptive_tmle` called directly);
- any future engine subclass that overrides `fit`. `test_every_engine_defines_a_preview_beside_its_fit`
  requires a `_planned_fits` beside the override, but not a replay entry for it.

B1 escaped through exactly this hole.

Remedy:
- Pin `{owner for owner, name, _ in preview_entries() if name == "fit"}` against the set of
  classes in `_engines()` that define `fit` in their own `vars`.
- Add the trial entry (`fit_trial_effect` → `plan_trial_effect`).
- In the no-entry branch, assert that the original traceback holds no `cleverly` frame whose
  name is a fit entry (`fit`, `_fit_single`, `fit_data`, `_fit_data`, `fit_trial_effect`,
  `fit_adaptive_tmle`). The probe plugin above shows how cheap that is.

### m1. One fast-tier test takes 65 s on the default learner library

`test_the_fit_calls_its_preflight_as_often_as_before_the_preview[iptw]`
(`tests/unit/test_planned_fits_refit.py:370-375`) builds `AdaptiveIPTW` with only a
`treatment_learner`, so the reduced regression falls back to the default library. Run alone it
takes 64.94 s (`pytest ...[iptw] --durations=3`), against CLAUDE.md's rule to pass explicit
learners. Remedy: pass `reduced_outcome_learner=LinearRegression()`. The preflight call count
does not depend on the learner.

### m2. `refit_plan`'s refusal names X106 for a case that is not missing work

`src/cleverly/_planned_fits.py:1222-1236` raises `IMPLEMENTATION_GAP` with `roadmap="X106"` in two
cases:
- **"the result keeps no estimator configuration"**: the only case tested
  (`test_planned_fits_refit.py:182-186`, a bare object). It is a permanent property of the input,
  not a gap X106 will close.
- **"has no planned-fit preview"**: unreachable while the coverage pin keeps `UNPRICED` empty.

X106 is an umbrella row that will close. A refusal that names it will then point to a closed item
or fail `test_every_roadmap_id_is_a_literal_with_a_heading`.

Remedy:
- Raise the no-estimator case as `INVALID_DECLARATION` with no roadmap id.
- Turn the no-preview branch into an assertion that cites the coverage test, or name the row
  that would add a new result family.

### m3. Roadmap part (i) is not updated

Plan section 10 asks for "the X106 contract's part (i) updated in this PR". `docs/roadmap.md:611`
still reads "(i) fit budget | a preview of the nuisance fits a method plans, before fitting", and
the diff does not touch `docs/roadmap.md` (`git diff --stat 132849b6 HEAD`). Part (a) shows the
house pattern ("Delivered: ..."). Remedy: mark part (i) delivered and name
`IdentifiedEffect.planned_fits` / `CausalStudy.planned_fits`, or record the deferral in the plan.

### m4. The longitudinal preview skips `_refuse_design` under a learner-backed tuned cap without listing it

With `plans is None` (preview of a learner-backed tuned cap), `_preflight` skips `_resolve_tilts`
and `_refuse_design` (`longitudinal/estimator.py:6303-6305`). `_unpreviewed_checks`
(`estimator.py:6513-6566`) lists `_resolve_tilts` but not `_refuse_design`. That is correct for
LTMLE and SDR, where `_refuse_design` is a no-op. Three subclasses override it with real
refusals: `SequentialGComputation` (`:9938`, the scale refusal), `SequentialIPW` (`:10184`) and
`ParametricGFormula` (`:10488`). None of them is in the profiler fixtures.

I could not reach the gap from the study: every tuned g-computation and IPW request I tried was
refused earlier, by the same record on both sides (`scripts/tuned_baselines.py`,
`scripts/tuned_gcomp.py`). So this is latent. Remedy: append `cls._refuse_design` when the class
overrides it. The g-computation check reads no tuned values, so it could also run in the preview.

### m5. The class-wide guard covers two classes; the plan named more

Plan 6.1 asks the class-wide patch to cover "`LinearRegression`, `LogisticRegression`, `GLM`,
`CoxHazard` and the factory classes". `BASES` (`tests/unit/_planned_fits_support.py:45`) holds the
first two only. GLM and Cox fits are seen only through their labelled subclasses, so an unlabelled
GLM or Cox fit site would go uncounted. Remedy: add `GLM` and `CoxHazard` to `BASES`, guarding
against double counting of the labelled subclasses the way `counting()` does.

### n1. Plan text

Plan section 4 calls the learned-rule row exact. The code marks the rule classifier upper with
`min_fits=0` (`tmle.py`, `_plan_rule`), because a fold whose pseudo-outcomes share one sign fits
no classifier. That depends on fitted values, so the code is right. Update the 3.2 list.

### n2. `PlannedFits.min_fits` is missing from the Attributes list

`PlannedFits.min_fits` is a public property but is not under `Attributes`
(`_planned_fits.py:178-182`).

### n3. The mutation controls accept any `AssertionError`

The mutation controls catch any `AssertionError` (`test_planned_fits.py:1300-1305`, `:1144-1149`).
A message `match=` naming the role would show each one fails for its intended term.

## Not delivered or out of scope

- Section 7 measurements and the 6.1 probe transcript (the evidence directory does not exist):
  pending in the thread, out of scope here.
- `rows/X106/I/acceptance.md`: not written yet.

## Fast-tier documentation check

`pytest -n 4 tests/unit/test_documentation_api.py tests/unit/test_documentation_runtime.py -k "methods or planned or PlannedFits or example or numpydoc or docstring"`: 427 passed in 380.37 s.
`python -m tests.prose` reports no finding in the new section; the one
`methods-learners.md` finding (line 554) is pre-existing and accepted in `tests/prose-report.md:33`.
I did not run `nox -s docs`.

## Remediation check (d33d6565)

**Verdict: merge.** Every finding is resolved. The fix keeps the trial fit bitwise, and the
replay's derived entries fail when an entry is missing rather than passing vacuously.

| finding | status | evidence |
| --- | --- | --- |
| B1 trial g_bounds | resolved | `_check_and_build` (`atmle_result.py`) is now the one pre-learner prefix of both `fit_trial_effect` and `plan_trial_effect`: learners, `resolve_g_bounds`, `_outer_folds`, and the new `check_adaptive_inputs` (`atmle.py`), which `fit_adaptive_tmle` also calls. My probe now gives the same `ValueError` on both sides for (0.9, 0.1), 0.6 and "nope". `test_the_trial_preview_refuses_bad_g_bounds_as_the_fit_does` runs the three cases through the replay helper |
| trial fit still bitwise | holds | `bitwise2.py study:` compared the pre-fix merge `6772615f` with `d33d6565`: 9/10 identical, every seeded ATMLE route (cv, pooled, in sample, controls only, missing outcome) and EP included. The difference, `atmle_unseeded`, has no seed. `bitwise.py` over KINDS: 116/116 identical, 28,033 paths, same RNG state and warnings |
| M1 vacuous replay | resolved | `preview_entries()` is now derived from every package class with `_planned_fits` on its MRO that defines a fit entry in its own body, plus every `fit_*` function `study.py` imports. The derivation found `AdaptiveIPTW._fit_single`, which the old hand list missed. When a replay reaches no entry, `fit_path_frames` must find no package fit-path frame on the original traceback. `test_the_replay_patches_every_fit_entry_both_ways` pins the list both ways, and `test_mutation_an_entry_dropped_from_the_derived_list_fails_the_replay` (trial function, point engine) fails with "an entry the replay does not patch" |
| m1 65 s test | resolved | explicit learners; the slowest new test is now 7.9 s. The new and replayed modules plus the refusal codes run in 43.06 s at `-n 4`: 1389 passed |
| m2 refit_plan refusal | resolved | the no-estimator case is `INVALID_DECLARATION` with no roadmap id, worded as refute words it. The no-preview branch is an assertion that cites the coverage test |
| m3 roadmap (i) | resolved | `docs/roadmap.md:611` reads "delivered: ..." |
| m4 `_refuse_design` | resolved | `_unpreviewed_checks` appends an overriding `_refuse_design`. `test_a_design_refusal_the_tuned_preview_skips_is_listed` pins the three subclasses |
| m5 class-wide guard | resolved | `BASES` holds GLM and CoxHazard, with a depth counter so a nested fit counts once |
| n1 plan text | open, plan-side | the plan's 3.2 list still calls the learned-rule row exact; edit the plan |
| n2, n3 | resolved | `min_fits` is listed under Attributes; each mutation control now uses a `match=` that names its term |

The fix introduced one nit. The trial fit now runs `check_adaptive_inputs` twice: once in the
prefix and again inside `fit_adaptive_tmle`, on the already-checked arrays. That is redundant
O(n) work with no effect on results, as the bitwise comparison above shows. Optional cleanup.
