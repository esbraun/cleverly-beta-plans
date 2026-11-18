# X106 part I comparison plan: planned-fit preview

Rev 5, 2026-11-14 (cloud thread "Preview fit budget before running"). Rev 5 adopts the remedies of
the review 3 follow-up (one major, three minors) as the reviewer stated them, cited as R3f. Rev 4 adopts every finding
of [design review 3](design-review-3.md) (4 majors, 1 minor), cited as R3-1 to R3-5. Rev 3 adopted every finding
of [design review 2](design-review-2.md) (6 majors, 6 minors, 1 nit), cited as R2-1 to R2-6 and
R2-m10 to R2-n16. Rev 2 adopted every finding of [design review 1](design-review.md) (3 blockers,
6 majors, 7 minors), cited as B1 to B3, M4 to M9 and m10 to m16.

Code baseline: cleverly-tmle `origin/main` `ace81996`. Parent plan:
[`rows/X106/plan.md`](../plan.md) rev 3 (plans #649), section 2 and part I (3.9). Procedure:
[review-procedure.md](../../../external-review/scaling-assessment-2026-11-14/review-procedure.md).
The route maps in [notes/](notes/) were read from code without running it; they are hypotheses
that the counting witness of section 6 settles. A first counting probe (section 6.1) already
reproduced the assessment's 360 candidate fits for a binary ATE.

## 1. Component, mode and claim

| field | value |
| --- | --- |
| component | I1, a read-only report of the learner fits an `estimate` call would make; I2, the shared preflight it needs |
| mode | I1 is I (information, fits nothing). I2 is E (equivalent implementation, bitwise) |
| claim | proposed feature with an equivalent-implementation refactor. No optimization claim: nothing in `estimate` gets faster. The benefit is that a user sees the fit multiplier before starting 60, 100 or 400 refits |
| diagnosed gap | assessment, "Shared costs that the row count hides": the default library makes 360 nominal candidate fits for a binary ATE, 120 of them 300-tree forests (`learners/library.py:32-99`, `learners/super_learner.py:340-411`, `methods.py:598-599`), and nothing reports it before fitting. Refuter table: "display the extra baseline-fit count before enabling seed spread", "add a fit-count budget" |
| owner | this thread (plan, implementation); Opus medium reviewers for design and implementation |

## 2. Public API

### 2.1 Name and placement (m13)

`IdentifiedEffect.planned_fits(method=None, **overrides) -> PlannedFits`, with the signature,
method normalization (`IdentifiedEffect._method`, `_unused_ratio_refusal`) and dispatch
(`study.py:6406-6481`) of `estimate`, and the shortcut
`CausalStudy.planned_fits(estimand, method=None, **overrides)` beside `CausalStudy.estimate`
(`study.py:5318`). The user writes the same call twice, changing only the verb.

"Budget" means a cap elsewhere in X106 (`max_memory_bytes=`, execution budgets) and in the
refuter table, so the report is named for what it holds. A future cap on fits, if one is ever
added, is named `max_fits=`.

Rejected: `estimate(..., dry_run=True)` (one method, two unrelated return types, and
`records_fit`, `_warnings.py:305`, would need to know); a field on `MethodAvailability`
(availability is per method name, `methods.py:291-306`, the count depends on the whole
configuration); a free function (less discoverable; the repo puts pre-fit questions on
`IdentifiedEffect`, as `available_methods`).

Private entry for part G2: `cleverly._planned_fits.refit_plan(result) -> PlannedFits`, the
fits of one `refit()` of a fitted result on its own data, the unit G2 multiplies by a refuter's
draw count. It stays private here (review, open question 1); G2 designs the refute surface and
reads it.

### 2.2 The `PlannedFits` record

A frozen dataclass in `src/cleverly/_planned_fits.py`, exported as `cleverly.PlannedFits`,
fields documented under `Parameters` (CLAUDE.md numpydoc rules).

- `rows`: one `PlannedFitRow` per nuisance role and scope: `role` (the method field it reads,
  e.g. `outcome_learner`, `treatment_learner`, `censoring_learner`,
  `reduced_outcome_learner`, or an engine role with no field: `tuner`, `cox_hazard`,
  `cox_censoring`, `continuous_propensity`), `scope` (plain words: "per fold and repeat", "per
  node, regimen and horizon"), `learner` (the resolved learner's description as result
  summaries print it), `fits` (attempted top-level fits), `candidate_fits` (section 3),
  `bound` (`"exact"` or `"upper"`) and `why` (for an upper row, what can make the realized count
  smaller).
- `candidates`: per base estimator name (`hist_gradient_boosting`, `random_forest`, `lasso`, a
  user library's names, a Cox member's name), its candidate fits across rows, and
  `internal_cv`, the internal fold count of a candidate that runs its own cross-validation
  (section 3), else `None`.
- `multipliers`: the declared and realized factors with values (outer folds, repeats, bootstrap
  replicates, levels, nodes, regimens, horizons, causes, arms, strata, IPSI deltas, policy
  branches), so a reader sees where each count comes from.
- `searches`: each candidate search, with its maximum, whether it can stop early, and its
  learner fits: C-TMLE candidates, EP sieve sizes, DR-TMLE reduction rounds, adaptive IPTW
  updates, and ATMLE's lambda path with 0 learner fits (m14).
- `folds`: `"realized"` when an integer `random_state` fixes every draw (and for `refit_plan`,
  which reads the recorded seeds); `"outer realized"` when a `split_plan` fixes the outer labels
  under `random_state=None`; else `"one draw"` (section 3.3, R3f).
- `unpreviewed`: the names of the checks `estimate` still runs after the point where the
  preview stops (section 5.3), empty for most calls.
- `total_fits`, `total_candidate_fits`, `exact` (every row exact) and `notes`.
- `summary(detail=...)`, `to_frame(backend=None)`, `__repr__` and `_repr_html_`, as
  `MethodAvailabilities` (`methods.py:368-420`).

The record holds names and counts, no learner objects.

## 3. What is counted

### 3.1 Units (M5)

- **Fit**: one attempted call of `fit` on a role learner or its clone, made by the estimator,
  whatever the call site: `fit_learner` (`learners/_fitting.py:220`), `fit_on_rows`
  (`estimators/_nuisance.py:1358`), and the direct sites `longitudinal/gformula.py:924-954`,
  `survival/engine.py:252-266`, `survival/cox.py:470-503` and `interventions/tuning.py:474-478`.
  A call that raises counts. "Exact" assumes no fit raises; a raising candidate is not refitted
  and lowers the realized count. The tuner's weight retry (`interventions/tuning.py:468-477`:
  `fit` with `sample_weight`, again without on `TypeError`) is two attempted fits for a boundary
  learner that takes no weights, which happens only when the weights are `None` or all one; with
  other weights such a learner is refused (`CapabilityError`) (R2-m12, R3-5).
- **Candidate fit**: one attempted `fit` of a base estimator.
  - Plain learner: one fit is one candidate fit.
  - `SuperLearner`: `C * (V + 1)` per fit, `C` the library size after `_resolve_library`, `V`
    the inner fold count `make_folds` resolves on that fit's training rows (capped by the rarer
    class and the cluster count, `crossfit.py:1176-1200`, `super_learner.py:336-349`). A target
    fitted one-vs-rest (resolved task `self.task or infer_task(target)` is classification and the
    training rows hold K > 2 classes, `super_learner.py:329`, `336-338`, `431-486`) gives
    `sum over classes k of C * (V_k + 1)`, each member capping `V_k` at its own rarer class
    (`super_learner.py:460-470`). An explicit `SuperLearner` left at `task=None` infers regression
    on a three-level target and does no one-vs-rest (R2-m15).
  - Winner-refit selector (the Cox selection, `cox.py:470-503`; the continuous propensity
    selection, `engine.py:252-266`): `M * V + 1`, `M` members; a one-member library is 1 fit with
    no cross-validation.
  - Wrappers: a pipeline or the treatment screener (`_nuisance.py:1397`) counts its final
    estimator; a `SuperLearner` inside a library recurses.
  - Third-party meta-estimators (`GridSearchCV`, stacking, bagging) count as one candidate fit,
    with their insides described in `notes`.
- **Internal CV is reported, not counted**: `internal_cv` is read from the final step of a
  pipeline (the default lasso is a `Pipeline` whose last step carries `cv`, `library.py:66-99`),
  with `cv=None` read as scikit-learn's 5. A regularization path or grid is a different unit,
  and its size floats with library versions.
- **Not counted**: fluctuation and targeting regressions; the in-house L1 path (ATMLE lambdas,
  `atmle.py:2011-2060`) and Newton solver (SurvivalCTMLE, `longitudinal/collaborative.py:578-634`);
  the kernel smoothers of SurvivalDRTMLE (`longitudinal/drift.py:371-396`); `ConstantFit`
  shortcuts (they are counted as skipped, below).

### 3.2 Exact or upper (B2)

With realized folds (3.3), the preview computes per training fold the class counts, cluster
counts and constant binary targets (`_nuisance.py:1169-1186`; hazard cells,
`longitudinal/hazard.py:1393-1417`), and per node whether anyone leaves
(`longitudinal/sequential.py:1730`) and which node-cause cells have events. Rows built from
these are exact.

**Second-level draws (R2-1).** Some counts depend on draws below the outer split, each seeded
by a pure function of the outer seed: the EP `"cv"` inner TMLE (`random_state=refit_seed(base,
fold)`, `ep.py:1202-1208`, `1366-1382`), a `SuperLearner` nested in a library (its seed handed
down by `seed_unset`, `super_learner.py:346-352`), the learned rule's inner rule folds and
C-TMLE's `"cv<k>"` branches (the repeat seed, `crossfit.py:1511-1513`). The preview realizes each
of these from the same derivation, as it does the outer split. Their rows are exact only when the
repeat seed is fixed, which needs an integer `random_state`: a `split_plan` with
`random_state=None` fixes the outer labels but still draws a fresh entropy seed for the repeat
(`tmle.py:4421-4423`), which reaches these draws (R3-1). Otherwise these rows are counted on one
draw at their nominal caps and marked upper, with `min_fits` as for bootstrap rows below; the
record's `folds` then reads `"outer realized"`. Bootstrap replicates are not replayed: each replicate's resample and
folds are counted at their nominal `V` and `K` with no constant-fold skip, so every row with
`B > 0` is upper. Its `min_fits` is the fits of the original draw (realized) plus, per replicate,
one fit per fold for each role whose target is continuous; a binary target can turn constant in a
replicate's fold and take a `ConstantFit` with no fit (`_nuisance.py:1170-1186`), so binary roles
add nothing to the minimum (R3-2); a replicate that is dropped (`n_failed`,
`inference/_summaries.py:385-389`) also lowers the count (R2-m10). Each bootstrap fixture asserts
`n_failed == 0`, and a fixture with no binding cap asserts `realized == fits`.

Rows stay upper only where the count depends on fitted values or replicate draws:

- a pseudo-outcome that turns constant below the horizon (`sequential.py:3258-3267`), on the
  outcome rows of LTMLE, SDR and IPSI (their mechanism rows are exact);
- C-TMLE with `patience` set (early stop, `ctmle.py:4188-4192`); without `patience` it reads the
  whole path and is exact (M6);
- DR-TMLE reduction rounds up to `max_outer` (`targeting.py:190-195`, `749`, `823`); the loop also
  exits on `relative <= tol or absolute <= 1e-3 / n` and on a stall (`targeting.py:225-240`,
  `2232-2260`), so `tol=0` does not force the cap (R2-2); adaptive IPTW updates up to `max_iter`
  (its loop reads only `tol` and `max_iter`, `iptw.py:1446`);
- bootstrap replicates (above).

Each upper row also reports a declared minimum `min_fits`, and the witness tests
`min_fits <= realized <= fits` on every fixture (M6). The minimum per upper row (R2-m13):

| upper row | `min_fits` |
| --- | --- |
| DR-TMLE reductions | the initial fits plus one round (round 1 always runs) |
| adaptive IPTW updates | the initial fits (the loop may run no update) |
| C-TMLE with `patience` | the candidate steps before the first point where the stop can fire |
| LTMLE, SDR, IPSI outcome rows | the fits at nodes whose target is the observed outcome; fixtures with no constant pseudo-outcome assert `realized == fits` |
| rows with bootstrap replicates | as above in this section |

### 3.3 Folds

The preview realizes the outer draws exactly as `estimate` does
(`crossfit_plan(data).seeds()`, `split_plan`, the frozen-fold paths; `tmle.py:4391-4459`,
`longitudinal/estimator.py:5966`), from its own generator, so it consumes no shared RNG. With an
integer `random_state` or a `split_plan` (which sets F and the repeat count, `tmle.py:4436-4447`)
the folds are the ones `estimate` will use, and the record says `folds="realized"`. With
`random_state=None`, `estimate` draws fresh folds, so fold-dependent counts (`V`, `K`, constant
folds) and fold refusals describe one draw, and the record says `folds="one draw"`. On ordinary
data the counts agree across draws; they differ only where a training fold holds fewer than `V`
of a class.

Cost: the draws are index arrays (O(n) per repeat), and per-fold class and constancy counts are
O(n) per role. No learner is touched. `refit_plan` reads the result's recorded splits and seeds,
so its `folds` is `"realized"` and its second-level rows are exact even when the original fit was
unseeded (R2-m11, R3f). A `split_plan` under `random_state=None` gives `"outer realized"`: outer
rows exact, second-level rows upper (3.2).

## 4. Routes and their count structure (M4)

Every route `estimate` reaches is priced. The formulas are the route maps' readings with the
review's corrections; implementation confirms each against code, and the counting witness
decides. Notation: F outer folds (realized), Rep repeats, B bootstrap replicates, K arms, L
levels of an intermediate variable.

| route | count | bound |
| --- | --- | --- |
| point TMLE, every arm target (ATE, EY, ATT, ATC, RR, OR, PAR, PAF), multi-arm, strata | per draw `sum over folds (treat + obs_treat + miss + out)`; `treat` 0 for a declared mechanism with `mechanism_law` other than `"sample"` with varying weights (which still fits a classifier, `_nuisance.py:2433`) and 0 for a natural-course regime; `out` K with `outcome_by_arm`; times `(1 + B) * Rep` | exact; upper when `B > 0` (3.2) |
| controlled direct effect | the engine fits both levels whatever level the estimand names (`tmle.py:1838-1848`); shared nuisances (`_shares_nuisances_across_levels`, `tmle.py:1851`) give `Rep * pass + L * B * Rep * pass`, since the bootstrap runs once per level (`tmle.py:2677-2686`); engines that override `_nuisances` (C-TMLE) refit per level | exact; upper when `B > 0` |
| MTP and dose shifts | density: one pooled hazard fit per fold (bins change rows); classifier: per fold per policy branch; a tuned cap whose boundary is a scikit-learn learner adds `tuner` fits (quantile and linear-program tuners fit none, `tuning.py:238-241`, `452-478`) | exact |
| IPSI, learned rule, effect modification and projection curves, MSM axis | engine roles; learned rule adds its inner rule folds; the projection path's repeats and full-refit bootstrap as P1 PR 1 leaves them (section 12) | exact, except the learned rule's classifier: upper with min 0, since a fold whose pseudo-outcomes share one sign fits none (implementation review n1) |
| C-TMLE, each strategy | outcome and missingness as TMLE; covariate-set candidates fit per candidate and branch (`"full"` cross-fits over F, each `"cv<k>"` once), deduplicated by `(tag, covariates)` (`ctmle.py:3925-3995`), so a greedy forward path grows as `p(p+1)/2` per branch; per-strategy formulas (ordered, discrete, learners, derivative, outcome-adaptive, lasso paths) written from the selector code before implementation review | exact without `patience`, else upper |
| DR-TMLE | TMLE roles; inner designs over `F(F-1)/2` pairs; reduced regressions from the three method fields `reduced_outcome_learner`, `reduced_treatment_learner`, `reduced_mechanism_residual_learner` (`methods.py:1777-1830`), each with its own fallback (`drtmle.py:1245-1259`), per round up to `max_outer` | upper |
| adaptive IPTW | treatment role, fold mechanisms, reduced refits up to `max_iter` | upper |
| EP | outer roles; in `"cv"` mode each outer fold runs a whole inner TMLE with `INNER_FOLDS = 5` (`ep.py:87`, `1203-1208`); a declared `final_learner` is fitted once per size in each cv fold plus once at the end (`ep.py:388`, `1154-1172`, `1229-1233`); a fixed sieve has no selection | exact |
| ATMLE (trial with external data) | five roles per nuisance call; `Fo` calls pooled or `Fo + Fo(Fo-1)/2` with cross-validated selection; the lambda path in `searches` with 0 fits | exact |
| LTMLE iterated mean, SDR, longitudinal IPSI and MTP | mechanism rows `sum over folds, nodes (treat_t + cens_t + comp_t)` with no-departure nodes and declared mechanisms at 0 and pooled hazards one call per role per fold; SDR refits the mechanism per training fold; outcome rows `F * R * J * sum(h)`; learner-backed tuned caps add `tuner` fits on all at-risk rows and per fold (`regimen.py:1381-1482`); the frequency-weighted bootstrap refits outcome regressions only (`estimator.py:6812-6835`) | mechanism exact (upper when `B > 0`), outcome upper |
| hazard survival model, SurvivalDRTMLE | mechanism plus one fit per fold, node and cause with events (pooled: per cause with events); continuations where covariates vary over time | exact |
| SurvivalCTMLE | initial hazards only; its search fits no learner | exact |
| continuous-time survival | per outer fold `(J + 1) * (M * V + 1)` for the Cox selections plus `4V + 1` for the default propensity or 1 for a user learner (`cox.py:470-503`, `engine.py:252-266`, `271-277`, `741`) | exact |
| g-computation, IPW, parametric g-formula | the roles their engines share with the routes above; the g-formula's own model list (`gformula.py:924-954`) | as their engine |

The non-TMLE baselines are priced because `available_methods` offers them and their roles are
the shared ones; this adds no feature to a non-TMLE estimator (decisions.md, 2026-11-14).

`variable_importance` is not an `estimate` route; G2 or a later part prices it as candidates
times `refit_plan`.

**Placement.** Each engine class gets a private `_planned_fits(data, **fit_kwargs)` beside its
`fit`, so a change to fitting code and its count sit in one diff. The counting of a learner
object (3.1) lives once in `_planned_fits.py`. The coverage test of 6.5 fails when an engine has
no `_planned_fits`.

## 5. The shared preflight (I2, mode E)

### 5.1 Scope (B1)

Each engine's `fit` starts with one private preflight holding every check that precedes its
first learner fit, including the fold checks after the outer draws (`_repeat_draws`,
`tmle.py:4421-4459`: cluster-fold, empty-stratum, missing-outcome-fold and training-support
checks; `longitudinal/estimator.py:5979-5988`: mechanism support and followers).
`_planned_fits` calls the same preflight. Checks move; none is duplicated.

Constructor checks (`tmle.py:1497-1506`, `survival/engine.py:385-396`) stay in `__init__` (R2-4):
the preview goes through the same study dispatch as `estimate`, which constructs the engine, so
they already run first. The study-layer paths (`_estimate_effect_curve`, `study.py:6494-6516`;
`_estimate_trial`, `:6553-6560`; `continuous_kwargs`, `survival/data.py:237-260`; and the engine
construction in `_estimate_point` and `_estimate_longitudinal`) split into a shared "check and
build the engine" prefix and a "fit" suffix; `planned_fits` and `estimate` both call the prefix.
A witness shows a constructor refusal raises identically from both. The continuous engine interleaves `default_rng(seed)`, fold
draws and checks (`survival/engine.py:711-726`); its preview draws from its own generator.

### 5.2 E contract and witnesses (M7, m15)

Estimates, standard errors, influence curves, statuses, refusals, warnings and RNG state
unchanged, bitwise. Witnesses, run between baseline and candidate worktrees under the isolation
rule of plan 2.2 (`PYTHONPATH=<arm>/src`, `cleverly.__file__` and HEAD per arm, a sentinel read
back):

- every `KINDS` result (`tests/unit/_capability_sweep_support.py:2027`; it already holds `cde`,
  `atmle` pooled and `continuous_survival`, `:2049`, `:2215`, `:2230`), plus EP fixed and cv,
  ATMLE cv, and continuous survival with a user treatment learner (R2-n16);
- with integer seeds, each fixture's results and recorded warnings compared bitwise, and
  `np.random.get_state()` compared after each fit, to show no shared RNG moved;
- the refusal fixtures of section 6.4 raise the same records at both arms;
- the fast suite.

The CDE path calls `_preflight_fit_configuration` three times (`tmle.py:1828`, and `:2462` per
level) and refit once more (`:2988`). I2 keeps those calls as they are. Instead of a "once"
guard, two deterministic tests: the preview and `fit` call the same preflight function, and I2
adds no preflight call to any fit (a call count against the baseline's).

Bitwise, so no registered study moves and none is replayed or regenerated (plan 2.4, first
bullet). No permitted regression beyond section 7.2's limits.

### 5.3 Where the preview stops (M9, R2-3)

Only a tuner whose boundary is a scikit-learn learner fits anything (`interventions/tuning.py:452-478`;
`DoseQuantile` is a weighted quantile and `LinearQuantileRegression` an in-house linear program,
`:238-241`). The preview runs quantile and linear-program tuners as `estimate` does, and counts
nothing for them.

For a learner-backed tuner (point: `TMLE._check_policies`, `tmle.py:4246-4258`, `4276-4283`,
reached from `_preflight_fit_configuration` at `tmle.py:2137`; LTMLE: `longitudinal/estimator.py:5900-5924`),
the preview defers only the checks that read the fitted tuner and runs every other check in its
usual order, including estimand resolution and the fold draws its counts need. The tuner's fits
become a `tuner` row (the fit on all rows, and per fold where the target is fold-averaged). Which
checks are deferred is listed per engine by function name in the record's `unpreviewed`: on the
point route the declaration checks read at the in-sample tuned policies (`in_sample_policies`,
`preflight_vector_policies` and `preflight_point_policies`, `tmle.py:4246-4283`); on LTMLE, where
the draw runs before the tuner (`estimator.py:5912-5914`), every check after the tuner fit that
takes the tuned `plans` (`_refuse_fold_average_compositions`, `_refuse_design`, `path_slots` with
the `_enumerate_paths` refusal it calls, `preflight_known_mechanisms`, `_resolve_tilts`,
`_refuse_undeclared_policy_scale`, `estimator.py:5921-5960`). Checks after the tuner that do not read
tuned values (point: `_check_incremental`, `_repeat_draws`; LTMLE: `_refuse_policy_variance`) still
run in the preview. The profiler difference of 6.4 decides the final list; this paragraph is its
expected value, not a substitute (R3-3, R3f).

`fit_tuner`'s refusals that need no fit (no rows, design errors, `interventions/tuning.py:452-478`)
move into a validation step that `fit_tuner` and the preview both call, so the preview raises them
(I2, bitwise). The weight refusal stays at the fit, because today a `Pipeline` boundary learner
raises scikit-learn's `ValueError` there whatever its final step, and a pre-check would change that;
it is listed in `unpreviewed` (R3-5, R3f). When `estimate` raises it, the parity test checks that
the record is the one listed in `unpreviewed` and that the preview raises nothing (rev 5 check). Counts do not need tuned values: branch, node
and fold counts are declared.

Parity on tuned fixtures: the preview raises what `estimate` raises when the deferred checks are
patched to no-ops (equal record, or both none). The deferred set is pinned by the mechanism of
6.4.

## 6. Witnesses (fast suite)

### 6.1 Counting learners (B3)

- Per-label dynamic subclasses of the base class, on the `CountingLinear` pattern
  (`tests/unit/_natural_course_support.py:46-59`), so `clone`, `isinstance` and exact-type
  checks behave as for the base. The `LinearRegression` subclass declares the frequency-exact
  attribute so the frequency-weighted path (`longitudinal/frequency.py:106-131`) still admits
  it; a fixture asserts the path was taken.
- Factory patches for sites the user cannot set: the default library where `SuperLearner`
  resolves it (so the 360 fixture goes through `resolve_learner(None)` and the `learner_folds`
  plumbing, `super_learner.py:845-852`), `default_library` where the continuous engine reads it
  (`cleverly.survival.engine.default_library`, imported at `survival/engine.py:45`, R2-m11), and
  `survival.engine._logistic_candidates` (counting `CoxHazard` subclasses, so `select_hazard`'s
  type check, `cox.py:471-477`, still passes).
- Two guards on every fixture: each previewed row with `fits > 0` observes at least one counted
  fit; and a class-wide patch of `fit` on the final-estimator classes the fixture uses
  (`LinearRegression`, `LogisticRegression`, `GLM`, `CoxHazard` and the factory classes; never
  `Pipeline` or transformers, which would double-count) totals the labelled counts and equals
  `total_candidate_fits`, which catches an unlabelled site (R2-m11).
- A tuner fixture with a boundary learner that takes no `sample_weight` counts the retry as two
  attempted fits (R2-m12).
- Every fixture asserts no SuperLearner candidate failed (`diagnostics_.failed == ()`,
  `super_learner.py:364-379`), so an exact row is tested as exact.

The probe of 2026-11-14 (command and output to be copied into the evidence directory;
labelled counting candidates in an explicit `SuperLearner` of three
names, `n_folds=5`, default 10 outer folds, n = 400) counted 60 fits for each of the six
role-candidate pairs, 360 in all. The fast-suite version goes through the default factory.

### 6.2 Route matrix

For each fixture: `planned_fits(...)`, then `estimate(...)` with the same counting learners,
then exact rows equal per role and per candidate, and upper rows satisfy
`min_fits <= realized <= fits`, with every search forced to its maximum on at least one fixture
per route and row (M6): DR-TMLE with a small cap (`max_outer` of 1 to 3), asserting from the fit's
trace that the loop exited at the cap, because `tol=0` does not force it (R2-2); adaptive IPTW
with `tol=0` and a small `max_iter`, likewise asserting the exit; C-TMLE with `patience` at least
the path length, which forces the upper row to its maximum (C-TMLE with `patience=None` is the
exact row, tested separately) (R2-m13).

One fixture per row of section 4, plus the variations that change a multiplier: cross-fitting
off; `repeats=2`; `n_bootstrap=2`; a `split_plan`; three arms with a `SuperLearner(task="classification")` of
labelled candidates on the treatment role (one-vs-rest K = 3, m16, R2-m15); a rare class that caps
`V_k` for one one-vs-rest member; `outcome_by_arm`; missing outcome;
missing treatment; a declared mechanism with `mechanism_law="sample"` and varying weights; a
natural-course regime; strata; fewer clusters than folds; a minority class rare enough to cap
`V` in some training fold; a constant binary target in one fold; CDE with bootstrap; two
regimens times two horizons; a competing cause; a node where nobody leaves; pooled hazards; two
IPSI deltas; two MTP branches with the classifier ratio; tuned caps (point and longitudinal);
the frequency-weighted bootstrap; each C-TMLE strategy with and without `patience`; EP fixed and
cv, with a `final_learner`; ATMLE pooled and cv; continuous survival with one and two causes and
with a user treatment learner. Second-level draws (R2-1): one fixture per nested route (EP cv,
nested SuperLearner, learned rule, C-TMLE `"cv<k>"` branches, bootstrap) sized so an inner cap on
`V` or a constant inner fold binds. Data are small (n 80 to 400) with linear learners, as `KINDS`
does.

### 6.3 Refit witness over KINDS (M8)

For every kind in `KINDS`, `refit_plan(result).total_fits` equals the class-wide count of
`fit` calls made by `result.refit()` (the guard of 6.1, with no labels, so no fixture is
rewritten). Per-role checks are the route matrix's job. For a `reconfigured_*` kind, whose refit
this version refuses, `refit_plan` raises the same refusal.

### 6.4 Refusal parity, exclusions and "fits nothing" (B1)

- Mechanism (R2-5): each engine's `_planned_fits` has exactly the signature of its `fit` (frame
  or prepared data plus the same keywords), so `_prepare` refusals are included. The helper
  `assert_refused_before_any_call` (`tests/unit/_declaration_support.py:67-85`; about 70 uses in 15
  files) itself replays its `build()` after the original assertion, inside the same test (so it
  works under `-n auto`), with each engine class's `fit` patched to call `_planned_fits`, the
  inner entry `_fit_single` patched through an adapter that calls the engine's preview on the
  prepared data with the same keywords (`refit` is left unpatched, since it calls `_fit_single`,
  `tmle.py:1977`), and `IdentifiedEffect.estimate` patched to `planned_fits` (R3f). Each replay either reaches a patched entry, and must raise the same exception
  class, reason code and message, or refuses upstream of every entry (in `identify` or a
  constructor), which the replay records and asserts by checking that no patched entry was
  reached and the same record was raised. A replay that reaches no entry and raises something else
  fails (R3-4). A static AST test counts the helper's call sites in `tests/` and checks each
  module imports the helper from `_declaration_support`, so no use bypasses the replay. The fold
  refusals (`test_refusals_before_the_nuisance_fit.py:339`, `:364`) are among them.
- Exclusions (R2-6): the deferred checks of 5.3 are found, not listed by hand. Each tuned fixture
  runs `estimate` under a `sys.setprofile` hook that records the `cleverly` functions called
  between the first learner-backed tuner fit and the first nuisance learner fit, and runs
  `planned_fits` under the same hook. The deferred set is the `estimate` window's calls minus the
  preview's calls, restricted to functions that can raise a refusal (those whose source raises a
  `CleverlyError` subclass or builds a `Refusal`, found by reading their code objects, so
  `path_slots` is included and no name pattern is needed). That set must equal the pinned set and
  the record's `unpreviewed`, and no pinned name may be called by the preview (R3-3). A
  mutation control appends a dummy post-stop check and must fail.
- Mutation controls: a preview that skips the preflight fails engine parity; a preview that
  skips the fold checks fails the fold fixtures.
- Fits nothing: every route-matrix preview run with `NeverFit` learners
  (`_natural_course_support.py:17`) and the patched factories completes with `NeverFit.calls`
  0 and the class-wide count 0.

### 6.5 Coverage and mutation controls

- Coverage: every engine class that `estimate` dispatches to (`study.py:6663-6670`,
  `6836-6853`, trial, continuous, effect curve) and every `KINDS` estimator class defines
  `_planned_fits`; an `UNPRICED` exemption set, pinned both ways on the `test_sweep_coverage.py`
  pattern, starts empty and is empty at merge.
- Mutation controls, each a parametrized test that patches one term out of the formula and must
  fail its fixture: the `(1 + B)` factor; the `Rep` factor; the one-vs-rest `K`; the shrunken
  `V`; the constant-fold skip; the no-departure skip (B2); the SDR second mechanism pass; the
  CDE per-level bootstrap factor; the EP final-learner term; the tuner row; inner counts computed
  on the outer training rows instead of the inner ones (R2-1); `K * C * (V + 1)` in place of the
  per-class sum (R2-m15).

## 7. Measurement, budgets and limits (m10, m15)

The preview is not a speedup, so there is no paired latency comparison of it. Two measurements,
in `rows/X106/I/evidence/<date>/`, on the cloud 4-core/16 GiB class with thread variables at 1,
fresh subprocesses, stage markers flushed, raw records kept:

1. **Preview cost relative to the pre-learner work of `estimate`.** Fixtures, from the
   assessment's script `external-review/scaling-assessment-2026-11-14/estimators/probe.py`
   (copied into the evidence directory): `point_default` (default library, 10 outer folds,
   `probe.py:29`) and `point_tmle` (3 folds, GLM and logistic learners, `probe.py:16`) at 10k,
   100k and 1m, and the assessment's longitudinal LTMLE probe at 100k with its T and regimens
   named in the evidence README (R2-m14). Timed boundary: from the call to the
   returned record, after the study is built. Reference: the same fixture's `estimate` from the
   call to its first learner fit, read from a stage marker that a counting learner flushes on its
   first fit. Limit: the worst of 5 preview repeats against the median of 5 reference repeats,
   alternating: wall time at most 1.1 times the reference plus 0.5 s, and incremental RSS at
   most 1.1 times the reference's plus 32 MiB. A breach is REVISE.
2. **Estimate nonregression from I2** (E). The 10k point TMLE fixture with linear learners and a
   10k LTMLE fixture: small-data nonregression per plan 2.2 (pilot of 5 alternating pairs, n from
   the plan's formula against 1.10, at least 7, REVISE above 30; upper 95% bound of the wall ratio
   at most 1.10 with a 0.05 s floor; incremental RSS ratio at most 1.05 with a 20 MiB floor).

Budgets: each stage 120 s wall and 8 GiB RSS; a stopped stage is recorded as censored. No
permitted regression beyond these limits. CI holds no wall-clock threshold; it holds section 6.

## 8. Library alternatives

None: no library counts this package's engine fits. No new dependency, no native code.

## 9. Option table (plan M11) and assessment answers

| option | where it applies | elsewhere | pinned by | docs |
| --- | --- | --- | --- | --- |
| `IdentifiedEffect.planned_fits` / `CausalStudy.planned_fits` | every method and design `estimate` accepts | refuses as `estimate` does before its first learner; post-tuner checks listed in `unpreviewed` | 6.2 to 6.5 | API reference; user-guide section |

`PlannedFits` is not a fit result: no plot, refutation, validation or sensitivity row and no
capability-sweep kind. If `test_sweep_coverage.py`'s scan of public result classes picks it up,
it gets an `UNSWEPT` entry saying it is a pre-fit report, owner X106. No plot-matrix entry.
`refit_plan` is private; G2's option table covers the refute surface.

## 10. Docs (m12)

- Numpydoc docstrings (`name : type`) for both `planned_fits` methods, `PlannedFits` and
  `PlannedFitRow`. `IdentifiedEffect.planned_fits` and `PlannedFits` join `EXAMPLE_TARGETS`
  (`tests/unit/test_documentation_api.py:95` lists `IdentifiedEffect.estimate`), with Examples
  that run in the fast tier on explicit learners and check deterministic counts.
- A user-guide section near the learner-choice guidance ("Count the model fits before a long
  run"), leading with the call and the printed record of the default library's 360 fits, and
  saying where the count is an upper bound. New code fences get `PRELUDES` entries.
- Roadmap: the X106 contract's part (i) updated in this PR (after the roadmap PR of plan
  section 5 merges).
- `python -m tests.prose`, judge findings, `--update`, record reasons; `nox -s docs`.

## 11. Studies

None. I1 moves no result; I2 is bitwise (5.2). No study is replayed or regenerated; no
container or R-runner hash changes.

## 12. Coordination

- P1 (EP compositions): PR 1 is on `claude/project-thread-p7j75p` (`07943c57`) and opens after
  its local study, so this part most likely merges first. P1 says PR 1 leaves EP's fit count
  unchanged (new pre-learner refusals of missing treatment and strata; a final learner fitted
  once without all-one weights) and changes the TMLE projection path (an in-sample composite
  route for a missing treatment, `repeats` above 1 as R full draws, a full-refit bootstrap). The
  PR that merges second updates the formulas and fixtures; P1 has agreed to do so if it is
  second.
- Part G2 reads `refit_plan`. Parts B, C, D, J and K change memory or arithmetic, not fit counts;
  a part that changes a count meets the counting witness and updates the formula in its own PR.
- Threads in flight on fitting code (Fix-9 MTP ratio, X70 hazards, X6 continuous survival, X54)
  meet the same witness after this merges; each owner is told when it does.

## 13. Rollback

I1 is additive. If an I2 move fails the bitwise comparison, that move is reverted and the
engine's preview calls the check where it stands, with the reason recorded here. A wrong count
after merge is fixed under the counting witness, never by loosening it.

## 14. Acceptance

READY at implementation review when: every section-4 route is priced and in the matrix; exact
rows equal their counts and upper rows sit between `min_fits` and `fits` with the forcing
fixtures tight; the class-wide total and the observed-fit guard pass on every fixture; engine
and study refusal parity, the pinned exclusions and "fits nothing" hold; the KINDS refit totals
match; every mutation control fails; I2's bitwise comparison and section 7.2 pass; section 7.1
meets its limit; docs and prose ledger are done. The acceptance packet goes in
`rows/X106/I/acceptance.md`.

## 15. Open questions, answered by design review 1

1. `refit_plan` stays private; G2 owns the refute surface.
2. Candidate fits are counted and a candidate's internal search is not, with the selector and
   attempted-fit rules and the `internal_cv` reading of 3.1.
3. The preview prices only what `estimate` fits, including its own `n_bootstrap` with the CDE
   per-level factor; `assess()` and refuter draws are G2's.
