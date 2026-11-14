# X106 part I design review 2: planned-fit preview (comparison plan rev 2)

**Verdict: REVISE.** Implementation may not start. Every fix is a plan edit; none needs new theory,
a study or a pilot.

Counts: 0 blockers, 6 majors, 6 minors, 1 nit.

Stage: plan-review (procedure, "Review the plan before implementation"). Reviewer: Opus medium,
2026-11-14. Plan: [comparison-plan.md](comparison-plan.md) rev 2. Previous review:
[design-review.md](design-review.md). Code: cleverly-tmle `ace8199645707126bdefa0cac817493bb903ad3c`
(`git -C /home/user/cleverly-tmle log -1 --format=%H`), clean tree. Paths are under
`src/cleverly/` unless they start with `tests/`. Scripts are in `/tmp/claude-0/x106i/review2/`.
Commands and outputs for every number are given where the number is used.

## Resolution of review 1

| finding | status | evidence |
| --- | --- | --- |
| B1 refusal parity vs no-fold-draw | partly | 3.3 now realizes the draws and 6.4 states parity at engine and study level with fold fixtures and an exclusion set. Folds are a deterministic function of data and seed for an integer `random_state`: `CrossFitPlan.seeds` passes one seed through or spawns R with `SeedSequence(random_state).generate_state(R)` (`learners/crossfit.py:1526-1531`), `make_folds` uses `StratifiedKFold`/`StratifiedGroupKFold` with that int or `random_partition` with a local `RandomState(seed)` (`crossfit.py:1203-1260`, `:1273`), and `_fresh_seed` uses `SeedSequence()` entropy, not `np.random` (`crossfit.py:1400-1411`). LTMLE `_draws` is the same (`longitudinal/estimator.py:7725-7742`). So for the outer split the claim holds and no shared RNG moves. Two parts are wrong or missing: moving constructor checks into `fit` (new finding 4) and the derivation of the preview call from the 70 `build` closures (new finding 5). Inner draws are not realized (new finding 1). |
| B2 exact/upper labels | partly | Per-training-fold class, cluster and constancy counts (3.2), mechanism/outcome split for LTMLE/SDR/IPSI, `failed == ()` on every fixture, no-departure mutation control (6.5): resolved for rows built on the outer split. Rows that depend on inner or replicate draws are still labelled exact (new finding 1). A dropped bootstrap replicate is listed as an upper cause in 3.2 while every row with `(1 + B)` is labelled exact (new m10), the same contradiction as review 1's third bullet. |
| B3 counting wrapper | resolved, one patch target wrong | Dynamic subclasses, frequency attribute, factory patches, two guards (6.1). Patching `survival.cox.default_library` does not reach the engine, which imported the name (`survival/engine.py:45`, used at `:406-408`); patch `cleverly.survival.engine.default_library` or count class-wide on `CoxHazard.fit` (new m11). The SuperLearner default patch is right: `_resolve_library` lives in `learners/library.py` and calls `default_library` in its own module (`super_learner.py:55`). |
| M4 missing multipliers | resolved | Every bullet of review 1 is in section 4 (CDE `Rep*pass + L*B*Rep*pass`, `mechanism_law="sample"`, natural course, frequency-weighted bootstrap, tuner rows, EP inner TMLE and final learner, `split_plan`, the three DR-TMLE fields, continuous `(J+1)(M*V+1) + 4V+1`), with the two requested mutation controls. |
| M5 unit contract | resolved | Selector rule, attempted-fit rule, `internal_cv` from the final step with `cv=None` as 5, third-party meta-estimators as one fit (3.1). C-TMLE per-strategy formulas deferred to before implementation review, as review 1 allowed. See new m12 for a site where the attempted-fit rule doubles the count. |
| M6 tightness per upper row | partly | `min_fits <= realized <= fits` and per-row forcing are stated (3.2, 6.2). The DR-TMLE forcing knob does not force (new finding 2); `min_fits` is not defined per row and the C-TMLE forcing fixture tests the exact label, not the upper one (new m13). |
| M7 bitwise witness scope | resolved | Extra fixtures, `np.random.get_state()` after each fit, preflight-identity and no-added-call tests (5.2). Review 1's premise was partly wrong and rev 2 copied it: `KINDS` already holds `cde`, `atmle` and `continuous_survival` (new nit n16). EP is indeed absent. |
| M8 KINDS refit witness | resolved, two details | Class-wide count around `result.refit()`, refusal for `reconfigured_*` (6.3). `refit_plan` must read the result's recorded splits and seeds (the `_frozen_folds`/`_frozen_seeds` paths, `tmle.py:4421-4440`, `estimator.py:7691-7711`), and the comparison must name its patched classes (new m11). |
| M9 preflight before a tuner | partly | Both tuner sites located: `_check_policies` (`tmle.py:4246-4258`, `:4276-4283`) and LTMLE `estimator.py:5900-5924`. The stop rule is mis-scoped: most tuners fit no learner, and the point stop point leaves nearly the whole preflight unpreviewed (new finding 3). The both-ways exclusion pin has no stated mechanism (new finding 6). |
| m10 preview-cost limit | partly | Relative limit, boundary and stage-marker reference are stated and measurable. The fixture description is wrong (new m14). |
| m11 line citation | resolved | `_shares_nuisances_across_levels` is at `tmle.py:1851`. |
| m12 EXAMPLE_TARGETS | resolved | 10 adds both unconditionally. |
| m13 "budget" naming | resolved | `planned_fits`/`PlannedFits`, future cap `max_fits=` (2.1). |
| m14 ATMLE lambdas in searches | resolved | 2.2 `searches`, section 4 ATMLE row. |
| m15 permitted regressions, LTMLE guard | resolved | 5.2 and 7.2 state no permitted regression; 10k LTMLE fixture added. |
| m16 multi-class mutation needs an SL | partly | The fixture now names an SL on the treatment role, but an SL left at `task=None` takes the regression path on three levels (new m15). |

## Verified rev 2 claims

- **360 candidate fits (6.1 probe).** Reproduced. Command:
  `.venv/bin/python /tmp/claude-0/x106i/review2/probe360.py` (three labelled `LogisticRegression`
  subclasses in `SuperLearner(n_folds=5)` on both roles, `TMLE(random_state=0)`, default 10 outer
  folds, `make_binary_outcome(n=400, seed=17)`). Output: `{'a': 120, 'b': 120, 'c': 120} 360`,
  that is 60 per role and candidate. The plan cites the probe without a script or output; copy this
  command into the plan or the evidence directory (part of m14).
- **KINDS size.** `.venv/bin/python -c "from tests.unit._capability_sweep_support import KINDS; print(len(KINDS))"`
  prints `114` (review 1 said 93). The four `reconfigured_*` kinds exist.
- **Point tuner call location**, **LTMLE tuned region**, **`_repeat_draws` checks**,
  **`assert_refused_before_any_call`** (`tests/unit/_declaration_support.py:67`, 70 uses in 15
  files): correct.

## New findings

### 1. Major: rows that depend on inner or replicate draws are labelled exact, but the preview realizes only the outer split

Evidence. 3.2 says the preview computes class, cluster and constancy counts "per training fold"
of the outer split, and rows built from them are exact. Several exact rows depend on a second
level of draws, seeded from the outer seed, whose training rows the outer split does not
determine:

- EP `"cv"`: each outer fold runs `self._nuisances(data.subset(train), n_folds=INNER_FOLDS,
  random_state=refit_seed(base, fold))` (`estimators/ep.py:1202-1208`, `refit_seed` at
  `:1366-1382`, which uses base 0 under `random_state=None`). The inner TMLE's `V`, `K` and
  constant-fold skips are counted on the inner training rows.
- Bootstrap replicates: `run_bootstrap(..., random_state=self.random_state)`
  (`tmle.py:2677-2686`) resamples rows, and each replicate refits on its own resample with its
  own folds, so class counts and constant folds change per replicate. Every `(1 + B)` row is
  labelled exact.
- A `SuperLearner` nested in a library ("recurses", 3.1): the nested ensemble's `V` is capped on
  the outer ensemble's inner training rows, drawn with the ensemble seed
  (`super_learner.py:346-352`).
- The learned rule's inner rule folds and C-TMLE's `"cv<k>"` selection branches read the same
  repeat seed (`crossfit.py:1511-1513`).

The counts agree with the formula on ordinary data, so the matrix passes. The only fixture with a
class rare enough to cap `V` is on the point route (6.2), so a wrong inner count on any of these
routes is never exercised, and the "exact" label has no evidence there.

Remedy. Either (a) realize each second-level draw from the same seed derivation
(`refit_seed`, the bootstrap draw sequence, the learner seed handed down by `seed_unset`) and keep
the rows exact, or (b) label those rows upper with a `min_fits` and a reason. In either case add
one rare-class or constant-fold fixture per nested route (EP cv, bootstrap, learned rule, nested
SL), sized so the inner cap binds, and a mutation control that computes the inner counts on the
outer training rows instead and must fail.

### 2. Major: `tol=0` does not force DR-TMLE to `max_outer`, so the forcing fixture of 6.2 cannot be tight

Evidence. The alternation exits when every equation passes `_solved(relative, absolute, tol,
negligible)`, which is `relative <= tol or absolute <= negligible` with `negligible = 1e-3 / n`
(`estimators/targeting.py:225-240`, `:2232-2246`), or on a stall that does not read `tol` alone
(`:2253-2260`). Measured (`timeout 280 .venv/bin/python /tmp/claude-0/x106i/review2/drtmle_tol0c.py`;
`DRTMLE(**linear_drtmle(n_folds=3, estimands=("ate",)), max_outer=m, tol=0.0)` on
`make_binary_outcome(n=240, seed=11)`, class-wide counts of `LinearRegression.fit` and
`LogisticRegression.fit`):

```
max_outer 1 tol 0 {'lin': 30, 'log': 18}
max_outer 2 tol 0 {'lin': 42, 'log': 24}
max_outer 5 tol 0 {'lin': 78, 'log': 42}
max_outer 50 tol 0 {'lin': 306, 'log': 156}
```

Each round adds 12 + 6 fits up to 5 rounds, so 50 rounds would give 618 + 312. The run at
`max_outer=50` stopped after 24 rounds ((306 - 30) / 12 + 1). A forcing fixture written as
"`max_outer` with `tol=0`" at a large cap fails tightness and invites loosening the check.

Remedy. Force with a small cap (`max_outer` of 1 to 3) and assert from the fit's trace that the
exit was the cap. Do the same check for adaptive IPTW, whose loop reads only `tol` and `max_iter`
(`estimators/iptw.py:1446`); there `tol=0` does force, unless a later change adds a second exit.
Define `min_fits` for DR-TMLE as the initial fits plus one round, since round 1 always runs.

### 3. Major: the tuner stop rule is mis-scoped in both directions

Evidence.

- Most tuners fit no learner. `fit_tuner` computes a weighted quantile for `DoseQuantile` and
  solves an in-house linear program for a `SupportBoundary` whose learner is
  `LinearQuantileRegression`. Only a boundary with a scikit-learn learner calls `model.fit`
  (`interventions/tuning.py:452-478`; `finite_dimensional` at `:238-241`). Under 3.1's unit,
  only that case is a fit. Stopping before every tuner leaves checks unpreviewed that the preview
  could run without fitting, and a `tuner` row with `fits > 0` for a quantile cap breaks the
  "observes at least one counted fit" guard of 6.1.
- At a learner-backed point tuner, the stop point sits inside `_check_policies`, which
  `_preflight_fit_configuration` calls early (`tmle.py:2137`). After it come `_check_incremental`,
  estimand resolution, the strata, `cv_evaluation` and simultaneous checks (`tmle.py:2138-2180`)
  and all of `_repeat_draws` with its four fold preflights (`tmle.py:4421-4459`). So
  `unpreviewed` is nearly the whole preflight, not "the point declaration checks read at the
  fitted tuner" (5.3). The preview also lacks the resolved estimands and realized folds that its
  counts need.

Remedy. Stop only before a fit of a learner-backed boundary, and run quantile and linear-program
tuners as `estimate` does. For the learner-backed case, choose one of two designs and state it.
(a) The preview defers only the tuned declaration checks and runs the rest in order. Refusal
parity on tuned fixtures is then "the preview raises a refusal `estimate` raises, or none", and
the deferred checks are listed. (b) I2 moves the learner-backed tuner fit and its declaration
checks to the end of the preflight. That changes which refusal fires when two apply, so declare
it outside the bitwise contract and add a witness for it. List `unpreviewed` per engine by function name.

### 4. Major: moving constructor checks into `fit` breaks the bitwise contract of I2

Evidence. 5.1 puts "the study-layer and constructor checks ... `tmle.py:1504`,
`survival/engine.py:390-396`" into each engine's `fit` preflight. Those checks raise in
`__init__` (`tmle.py:1497-1506`, for example `n_bootstrap` of 1 and `alpha_sig` outside (0, 1);
`survival/engine.py:385-396`). Moved into `fit`, `TMLE(n_bootstrap=1)` would construct without
error. The E contract keeps refusals bitwise, and fast-suite tests that expect construction to
raise would fail. The move is also unnecessary. The preview goes through the same study dispatch
as `estimate`, which constructs the engine, so constructor checks already run before any count.

Remedy. Leave constructor checks where they are. Split the study-layer paths
(`_estimate_effect_curve`, `study.py:6494-6516`; `_estimate_trial`, `:6553-6560`;
`continuous_kwargs`, `survival/data.py:237-260`) into a shared "check and build the engine"
prefix and a "fit" suffix. Have `planned_fits` and `estimate` both call the prefix, and add a
witness that a constructor refusal raises identically from `planned_fits` and `estimate`.

### 5. Major: engine-level parity has no stated way to turn the existing fixtures into preview calls

Evidence. 6.4 runs "for every fixture ... pinned with `assert_refused_before_any_call` on an
engine" the comparison `engine._planned_fits(data, **fit_kwargs)` vs `engine.fit(data,
**fit_kwargs)`. The helper takes an opaque zero-argument `build` closure
(`tests/unit/_declaration_support.py:67-85`), used 70 times in 15 files, so no engine, data or
keyword arguments are exposed. Without a mechanism, "every fixture" becomes a hand-picked subset,
and a fixture that goes through the study layer is not separated from one that calls an engine.

Remedy. Give `_planned_fits` exactly the signature of the engine's `fit` (frame or prepared data
plus the same keywords, so `_prepare` refusals are included). Run each `build()` a second time
with every engine class's `fit` patched to call `_planned_fits`, and `IdentifiedEffect.estimate`
patched to `planned_fits` for study-level builds. Collect the fixtures by a registry or a pytest
hook, not a list, and assert the count of parity cases equals the count of
`assert_refused_before_any_call` uses outside the excluded set.

### 6. Major: the both-ways exclusion pin has no mechanism, so it can pass vacuously

Evidence. 6.4 asks that the pinned set fail when "an entry whose check moved before the stop
point" or "a post-stop check that is not listed". The code has no list of checks, and the plan
does not say how a test discovers which checks run after the stop point. A static set compared
with itself, or with `unpreviewed`, passes whatever the code does.

Remedy. Name the mechanism. For example: run each tuned fixture under `estimate` with a profiler
hook (`sys.setprofile`) that records calls in `cleverly` between the first learner-backed tuner
fit and the first nuisance learner fit, whose names match the refusal-function pattern
(`_refuse*`, `refuse_*`, `*preflight*`, `_check*`). Assert that set equals the pinned set and the
record's `unpreviewed`, and that no pinned name is called before the stop point. Add a mutation
control that appends a dummy post-stop check and must fail.

### m10. Minor: rows with bootstrap replicates are exact only if no replicate is dropped

3.2 lists "a bootstrap replicate that raises is dropped" as an upper cause. Section 4 labels the
point, CDE and LTMLE rows with `(1 + B)` exact. A replicate can fail for a reason other than a
learner fit (the bootstrap summary counts `n_failed`, `inference/_summaries.py:385-389`). Remedy:
state that exact rows with `B > 0` assume no dropped replicate, and have every bootstrap fixture
assert `n_failed == 0`.

### m11. Minor: patch targets and the class set of the class-wide guard

`survival.cox.default_library` must be patched where the engine reads it
(`cleverly.survival.engine.default_library`, imported at `survival/engine.py:45`). The class-wide
guard of 6.1 and 6.3 needs a stated class set. Patch final estimators only (`LinearRegression`,
`LogisticRegression`, `GLM`, `CoxHazard`, the factory classes), never `Pipeline` or transformers,
which would double-count. Compare against `total_candidate_fits`, which equals `total_fits` only
when no role holds a `SuperLearner`. `refit_plan` reads the result's recorded splits and seeds, so
its `folds` is `"realized"` even under `random_state=None`.

### m12. Minor: the tuner's weight retry makes two attempted fits

`fit_tuner` calls `model.fit(..., sample_weight=...)` and, on `TypeError`, calls `model.fit`
again without weights (`interventions/tuning.py:468-477`). It always passes weights. Under 3.1's
attempted-fit rule, a boundary learner without `sample_weight` makes 2 fits per tuner fit. State
that in the tuner row, or count completed fits for that site, and add a fixture with such a
learner.

### m13. Minor: `min_fits` is not defined per upper row, and the C-TMLE forcing fixture tests the other label

"E.g. one round, one candidate step" leaves the minimum open. A minimum of 0 makes
`min_fits <= realized` vacuous. Define it for each upper row: DR-TMLE (finding 2), adaptive IPTW
(initial fits, since the loop may run 0 updates), C-TMLE with `patience` (the steps before the
first possible stop), and LTMLE/SDR/IPSI outcome rows (fits at nodes whose target is the observed
outcome). On the outcome rows, assert `realized == fits` on fixtures where no pseudo-outcome is
constant. `patience=None` turns C-TMLE into the exact row, so it does not test the upper row's
maximum. Force the upper row with `patience` at least the path length.

### m14. Minor: the 7.1 fixture is misdescribed and the comparison is ambiguous

The probe is the assessment's script in the plans repo
(`external-review/scaling-assessment-2026-11-14/estimators/probe.py`), not a package module. Its
`point_tmle` case uses `n_folds=3` with `GLM`/logistic learners (`probe.py:16`). The default
10-fold library is `point_default` (`probe.py:29`). Name the case and its fold count. "Judged on
the worst of 5 alternating repeats" does not say what the worst preview is compared with. State it
as worst preview against the median reference, or worst against worst. Record the 6.1 probe
command and output (above) in the evidence directory.

### m15. Minor: one-vs-rest needs `task="classification"` on an explicit SL

An explicit `SuperLearner` with `task=None` infers regression on a three-level target. Command:
`.venv/bin/python -c "..."` fitting `SuperLearner(..., task=task)` on `y` in {0, 1, 2}. Output:
`None regression False` and `classification classification True` (task, `task_`,
`hasattr(one_vs_rest_)`). `resolve_learner` keeps an explicit learner's task
(`super_learner.py:860-863`). The fixture for review 1 m16 must set `task="classification"`. The preview must
read `K` from the resolved task (`self.task or infer_task(target)`, `super_learner.py:329`), not
from the role. Its `V` is per class: each one-vs-rest member caps `V` at its own rarer class
(`super_learner.py:460-470`), so the formula is `sum over classes C * (V_k + 1)`, not
`K * C * (V + 1)`.

### n16. Nit: "fixtures the KINDS map lacks"

`KINDS` already holds `cde`, `atmle` (pooled, cross-fitting off) and `continuous_survival`
(`tests/unit/_capability_sweep_support.py:2049`, `:2215`, `:2230`). The extra fixtures needed are
EP fixed and cv, ATMLE cv, and continuous survival with a user treatment learner.

## Not findings

- Outer-fold realization for an integer seed or a `split_plan` matches `estimate` exactly and
  touches no shared RNG (B1 row above). The continuous engine's `default_rng(seed)` feeds only
  `_stratified_folds`, outer then one inner draw per fold in order (`survival/engine.py:712-742`,
  `:271-277`). A preview that replays that order gets the same labels, and its `V` is
  `min(learner_folds, largest event-code count)` either way.
- The 7.1 reference ("estimate until first learner fit") is measurable with a counting subclass
  that writes the time and `ru_maxrss` on its first `fit`, in a fresh subprocess.
- Option table, docs, studies, coordination, rollback and acceptance fields are complete.
