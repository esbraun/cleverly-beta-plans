# X106 part I design review: fit-budget preview (comparison plan rev 1)

Stage: plan-review (procedure, "Review the plan before implementation"). Reviewer: Opus medium,
2026-11-14. Plan: [comparison-plan.md](comparison-plan.md) rev 1. Code: cleverly-tmle `ace81996`
(`git -C /home/user/cleverly-tmle log -1 --format=%H` = `ace8199645707126bdefa0cac817493bb903ad3c`).
Nothing was run; every claim below is read from code at that commit. Paths are under
`src/cleverly/` unless they start with `tests/`.

**Verdict: REVISE.** Implementation may not start. The fixes are plan edits; none needs new
theory or a study.

Counts: 3 blockers, 6 majors, 7 minors, 0 nits.

## Verified plan claims

| plan claim | verdict |
| --- | --- |
| `estimate` signature, `_method`, `_unused_ratio_refusal`, dispatch at `study.py:6406-6481` | correct (`study.py:6405-6481`, `6565-6641`) |
| `CausalStudy.estimate` at `study.py:5318` | correct; it is `identify(...).estimate(...)` (`study.py:5342`) |
| `records_fit` at `_warnings.py:305` | correct |
| default library: 3 candidates, 300-tree forest, lasso with internal `cv=5` (`learners/library.py:32-99`) | correct |
| SL fit = `C*V` CV fits + refit of kept candidates (`super_learner.py:340-411`) | correct, but `V` is not always `n_folds` (finding 2) |
| one-vs-rest for more than two levels (`super_learner.py:431-486`) | correct; `K` is `np.unique(target)` of the training rows (`super_learner.py:336-338`), and two levels take the binary path |
| failed candidate not refitted (`super_learner.py:363-374`) | correct (`:364-379`, `:399-409`) |
| `resolve_learner(None)` is the default SL with `V = learner_folds` (`super_learner.py:817-850`) | correct (`:845-852`); an explicit SL keeps its own `n_folds` |
| defaults `n_folds=10`, `learner_folds=5` (`methods.py:598-599`) | correct |
| `MethodAvailability` per method name (`methods.py:291-306`); `summary`/`to_frame` pattern (`methods.py:368-420`) | correct |
| `fit_learner` `_fitting.py:220`, `fit_on_rows` `_nuisance.py:1358`, `_screened` `_nuisance.py:1397`, constant fold `_nuisance.py:1169-1190` | correct |
| `resolve_n_folds` `crossfit.py:1134` | correct; outer splits are unstratified because `stratify_by` other than `"none"` is refused with cross-fitting on (`methods.py:556-563`) |
| `_shares_nuisances_across_levels` at `tmle.py:1838` | wrong line: `tmle.py:1851` (minor m2) |
| `TMLE._preflight_fit_configuration` at `tmle.py:2094` gathers most point checks | partly: fold-realized checks sit in `_repeat_draws` (`tmle.py:4391-4459`) and run before the first learner (finding 1) |
| ATMLE lambdas in-house (`atmle.py:2011-2060`) | correct; `WorkingDictionary.fit` is not a learner |
| SurvivalCTMLE search uses its own Newton solver (`longitudinal/collaborative.py:578-634`) | correct |
| SurvivalDRTMLE reductions are kernel smoothers (`longitudinal/drift.py:371-396`) | correct |
| continuous roles shared across horizons and arms (`survival/engine.py:738-770`, `survival/cox.py:479-503`) | correct, but the count is not the SL formula (finding 4) |
| parametric g-formula models (`longitudinal/gformula.py:860-960`) | correct; direct `learner.fit` and `fit_learner(copy=False)` at `:924-954` |
| `KINDS` at `tests/unit/_capability_sweep_support.py:2027` | correct; 93 kinds |
| `NeverFit` `_natural_course_support.py:17`, `CountingLinear` helpers `:33` | correct |
| engine selection `study.py:6643-6670`, `6836-6853` | correct (`6663-6670`, `6836-6853`) |
| "direct `.fit` in the longitudinal engines" | wrong: `longitudinal/estimator.py:6975`, `6994` are whole-estimator refits. The direct learner sites are `gformula.py:924-952`, `survival/engine.py:252-266`, `survival/cox.py:470-503`, `interventions/tuning.py:474-478` |
| 360 candidate fits, 120 forests, binary ATE, `n_folds=10`, `learner_folds=5` | correct: 10 folds x 2 SL roles x 3 x (5+1) = 360; forests 10 x 2 x 6 = 120. Holds for complete data, pooled outcome, and every training fold holding at least 5 of each class of each binary target |

## Findings

### 1. Blocker: refusal parity contradicts the no-fold-draw design, and the parity test cannot run as written

Evidence. Section 2.3 requires the preview to raise exactly what `estimate` raises before its first
learner, and says a fold-dependent refusal "is priced; the preview cannot know". Section 3 says the
preview draws no folds. But `estimate` raises several refusals after drawing folds and before any
learner:

- point: `_repeat_draws` (`estimators/tmle.py:4421-4459`) draws every repeat's folds and runs
  `_preflight_cluster_validation_folds`, `refuse_empty_stratum_folds`,
  `_preflight_missing_outcome_folds` and `_preflight_training_support` before `_nuisances`;
- longitudinal: `preflight_mechanism_support` and `_preflight_followers` per draw
  (`longitudinal/estimator.py:5979-5988`), after `self._draws` (`:5966`);
- the parity fixtures include such cases: "a DR-TMLE stratum with no trainable rows in some
  training complement" and `test_removing_the_drtmle_fold_check_lets_a_learner_fit`
  (`tests/unit/test_refusals_before_the_nuisance_fit.py:12-14`, `:339`, `:364`).

The fixtures also call engines directly (`TMLE(...).fit(frame, outcome=..., strata=[...])`,
`DRTMLE(...).fit(...)`, `test_refusals_before_the_nuisance_fit.py:117`, `:178-197`, `:444-533`),
so "the preview raises the same exception" has no `IdentifiedEffect` to call. Some pre-learner
refusals sit in the study layer, outside every engine: `_estimate_effect_curve`
(`study.py:6494-6516`), `_estimate_trial` (`:6553-6560`), `continuous_kwargs`
(`survival/data.py:237-260`), and constructor checks (`tmle.py:1504`,
`survival/engine.py:390-396`). Section 5 moves engine checks only.

Remedy. (a) The preview realizes the outer draws exactly as `estimate` does
(`crossfit_plan(data).seeds()`, `split_plan`, `_frozen_*`) and runs the fold preflights. With an
integer `random_state` this is deterministic and consumes no shared RNG. With
`random_state=None` the record says fold-dependent counts and refusals describe one draw. (b) State
parity at two levels: engine `_fit_budget(data, **fit_kwargs)` against engine `fit` for the
engine-level fixtures (so `_prepare` refusals are included), and `IdentifiedEffect.fit_budget`
against `estimate` for study fixtures. (c) Add the study-layer and constructor checks to I2's scope.
(d) Any refusal that cannot be previewed (finding 9) goes in a pinned exclusion set, kept in step
with the code both ways, with the reason for each entry.

### 2. Blocker: the exact/upper labels contradict the code and each other, so a witness can pass for the wrong reason

Evidence.

- SL inner folds are stratified for classification. `make_folds` caps `V` at the rarer class count
  in the training rows, and at their cluster count (`learners/crossfit.py:1176-1200`;
  `super_learner.py:343-349`). The one-vs-rest `K` is the class count in the training rows
  (`super_learner.py:336-338`). Constant-fold skips are per training fold (`_nuisance.py:1169-1186`;
  hazards `longitudinal/hazard.py:1393-1417`). None of these is known without realized folds, yet
  the point, CDE, EP, ATMLE, hazard and continuous rows are labelled exact. At the matrix's n of 80
  to 400 with rare missingness or minority arms, `V` and `K` shrink.
- Section 3 lists "whether anyone leaves at a node" as data the preview reads for an exact count.
  Section 4 labels the LTMLE row "upper (no-departure nodes, ...)". Under that upper label, a
  preview that forgets the no-departure skip (`longitudinal/sequential.py:1730`) over-counts and
  still passes `realized <= previewed`. This is the vanishing-term case CLAUDE.md names.
- The point row reads "exact except SL failures" and is labelled exact, while section 3 says a
  failed SL candidate makes a row upper.

Remedy. With the folds of finding 1, compute per-training-fold class counts, cluster counts and
constant targets, and keep these rows exact. Split LTMLE, SDR and IPSI into mechanism rows (exact:
known nodes, no-departure nodes and pooled hazards all come from data) and outcome rows (upper only
for pseudo-outcome constancy below the horizon, `sequential.py:3258-3267`). Define a fit as an
attempted `fit` call. State once that "exact" assumes no fit raises. Make every matrix fixture
assert that no candidate was dropped (`diagnostics_.failed == ()`, `super_learner.py:364-379`).
Add a mutation control that removes the no-departure skip from the preview and must fail.

### 3. Blocker: the counting wrapper cannot observe several fit sites, so their rows go unwitnessed

Evidence. A delegating wrapper changes the learner's type, and the code branches on type:

- `select_hazard` refuses a library of more than one member that is not all `CoxHazard`
  (`survival/cox.py:471-477`);
- the continuous Cox libraries cannot be set from a method (`survival/data.py:190-209`, the `_READ`
  set; `survival/engine.py:406-409`), and the default propensity candidates are built inside
  `_logistic_candidates` (`survival/engine.py:205-266`);
- the frequency-weighted bootstrap path admits only `type(learner) is LinearRegression` or a class
  that declares the attribute itself (`longitudinal/frequency.py:106-131`), so any wrapper or plain
  subclass leaves that path;
- `resolve_learner(None)` builds the default SL itself (`super_learner.py:845-852`). A fixture that
  passes `SuperLearner(library=counting)` keeps its own `n_folds` and never exercises the
  `learner_folds` plumbing behind the 360 claim.

The plan's list of direct `.fit` sites is also wrong (claims table). As written, the continuous
rows and the default-library row could pass with nothing counted.

Remedy. Build counting learners as per-label dynamic subclasses of the base class, on the
`CountingLinear` pattern (`tests/unit/_natural_course_support.py:46-59`), so `clone` and
`isinstance` keep working. Set the frequency-exact attribute on the `LinearRegression` subclass.
Patch the factories (`default_library` where `super_learner` resolves it,
`survival.cox.default_library`, `survival.engine._logistic_candidates`) or count class-wide on
`CoxHazard.fit`. Add two guards: every previewed row with `fits > 0` must observe at least one
counted fit, and a class-wide patch of `fit` on the bases used must total the labelled counts, which
catches an unlabelled site.

### 4. Major: section 4 omits or misstates multipliers that `estimate` runs

Evidence.

- CDE: the engine fits both levels (0, 1) whatever level the estimand names (`tmle.py:1838-1848`).
  The bootstrap runs inside `_fit_single` once per level (`tmle.py:2677-2686`), so the count is
  `R*pass + 2*B*R*pass`, not `(1+B)*R*pass`. Engines that override `_nuisances` (CTMLE) refit per
  level (`tmle.py:1851-1859`).
- `mechanism_law="sample"` with non-constant weights fits a treatment classifier beside the declared
  mechanism (`tmle.py` fit docstring, `treatment_probabilities`/`mechanism_law`; `_nuisance.py:2433`).
  The row says `treat` is 0 with a declared mechanism.
- A natural-course regime skips the treatment fit (`tmle.py` `_is_natural_course`).
- The LTMLE and SDR frequency-weighted bootstrap refits outcome regressions only
  (`longitudinal/estimator.py:6812-6835`), not `(1+B)` whole fits.
- Longitudinal tuned caps fit the tuner's boundary learner on all at-risk rows and per fold
  (`longitudinal/regimen.py:1381-1482` calls `fit_tuner`, `interventions/tuning.py:474-478`). The
  route notes say no fit.
- EP: a declared `final_learner` is fitted once per size in each cv fold plus once at the end
  (`estimators/ep.py:388`, `:1154-1172`, `:1229-1233`). Each cv fold also runs a whole inner TMLE
  with `n_folds=INNER_FOLDS=5` (`ep.py:87`, `:1203-1208`).
- A supplied `split_plan` sets F and the repeat count (`tmle.py:4436-4447`).
- DR-TMLE's reduced roles are `DRTMLEMethod` fields (`reduced_outcome_learner`,
  `reduced_treatment_learner`, `reduced_mechanism_residual_learner`, `methods.py:1777-1830`), each
  with its own fallback (`drtmle.py:1245-1259`), not one "engine role with no field".
- Continuous survival: per outer fold the count is `(J+1)*(M*V+1)` for the Cox selections (winner
  refit only; one fit for a one-member library) plus `4V+1` for the default propensity or 1 for a
  user learner (`survival/cox.py:470-503`, `survival/engine.py:252-266`), with `V` the unique inner
  labels (`engine.py:271-277`, `:741`).

Remedy. Add these rows and terms to section 4, each with a matrix fixture. Add mutation controls
for the CDE per-level bootstrap factor and for the EP final-learner term.

### 5. Major: the unit contract lacks the selector rule and the attempted-fit rule

Evidence. Section 3 defines candidate fits only for a SuperLearner (`C*(V+1)`). Discrete selectors
refit the winner only: Cox (`cox.py:479-503`) and the continuous propensity (`engine.py:254-266`).
C-TMLE's covariate-set paths fit per candidate and per branch: the `"full"` branch cross-fits over
F folds, each `"cv<k>"` branch fits once, and the cache dedupes by `(tag, covariates)`
(`estimators/ctmle.py:3925-3995`). A greedy forward path therefore grows as `p(p+1)/2` per branch.
`internal_cv` reads "the declared integer `cv`", but the default lasso is a `Pipeline` whose final
step carries it (`library.py:66-99`), and sklearn's `cv=None` means 5.

Remedy. Add a selector rule: `M*V` CV fits plus 1 winner refit; a library of one is 1 fit with no
CV. Define a fit as an attempted call, so a raising fit counts. Read `internal_cv` from the final
step and report `cv=None` as 5. Treat any third-party meta-estimator (`GridSearchCV`, stacking,
bagging) as one candidate fit whose inside is reported in notes. Write the C-TMLE per-strategy
formulas from the selector code before implementation review.

### 6. Major: one tightness fixture per "upper-bound kind" cannot catch a wrong multiplier on another upper row

Evidence. `realized <= previewed` passes for any over-count. A formula that uses F^2 where the code
runs F passes every fixture except the one tightness fixture of its kind. The plan does not name the
knob that forces each search to its maximum. DR-TMLE's cap is `max_outer`
(`estimators/targeting.py:190-195`, `:749`, `:823`). A C-TMLE run without `patience` reads the whole
path (`ctmle.py:4188-4192`), so it is exact, not upper.

Remedy. Require tightness per route and per upper row, not per kind: either make each fixture's
realized count equal its preview (searches forced to their maximum, no constant targets), or have
the preview also report a declared minimum and test `min <= realized <= max`. Name the forcing knob
for each search (DR-TMLE `max_outer` and `tol`, C-TMLE `patience=None`, adaptive IPTW `max_iter`).
Label C-TMLE without `patience` exact.

### 7. Major: the I2 bitwise witness does not cover every engine I2 changes, and the call-count guard can change warnings

Evidence. `KINDS` has no continuous-survival kind, no EP curve and no ATMLE trial (key list at
`_capability_sweep_support.py:2027-2200`; `fit_atmle` is defined at `:1085` but is not a key). I2
moves checks in all three. "RNG consumption bitwise" has no stated measurement. The "run once per
fit" guard conflicts with the code: the CDE path calls `_preflight_fit_configuration` three times
(`tmle.py:1828`, and `:2462` once per level), and refit calls it again (`:2988`). Folding these into
one call can change the recorded warnings, which the E contract keeps bitwise.

Remedy. Add continuous survival, EP fixed and cv, and ATMLE pooled and cv fixtures to the bitwise
comparison. With integer seeds, compare results plus `np.random.get_state()` after each fit. Replace
the "once" guard with two tests: the preview and `fit` call the same preflight function, and I2
adds no preflight call.

### 8. Major: the KINDS refit witness is not feasible as described

Evidence. The fixture functions take no learner argument and build their learners inside, for
example `fit_ordinary()` (`_capability_sweep_support.py:109`) and `linear_in_sample()`
(`tests/conftest.py:297-310`). Rebuilding 93 kinds "with wrapped learners through its fixture
function" means rewriting every fixture. Four `reconfigured_*` kinds are results "whose refit this
version refuses" (`_capability_sweep_support.py:2024-2026`).

Remedy. Count with the class-wide patch of finding 3 around `result.refit()` and compare totals per
kind, leaving per-role checks to the route matrix. For a kind whose refit refuses, assert that
`refit_budget` raises the same refusal.

### 9. Major: a preflight cannot be gathered without fitting where a tuner runs first

Evidence. In LTMLE the tuned-cap branch draws folds and fits tuners inside the pre-learner region
(`longitudinal/estimator.py:5895-5921`), and refusals follow it (`_refuse_fold_average_compositions`,
`_refuse_design`, `path_slots`, `:5921-5960`). Point tuned policies fit tuners in
`estimators/_tuned_policies.py:555`, `:704`. The plan does not place those calls relative to
`_preflight_fit_configuration`. A preview that runs the whole preflight there fits a learner,
which breaks "fits nothing". Other engines are feasible: LTMLE's region from `_prepare` to
`_fit_draw` is already contiguous, and TMLE's checks are already gathered. Fold-dependent checks
need finding 1. ContinuousSurvivalTMLE interleaves `default_rng(seed)` and fold draws with checks
(`survival/engine.py:711-726`). That is safe because the preview can draw from its own generator.

Remedy. Count tuner fits as a `tuner` role. For a tuned design, the preview stops before the first
tuner fit. Checks after that point go in the pinned exclusion set of finding 1, and the record
notes that `estimate` can still refuse. Locate the point tuner call before implementation.

### 10. Minor: the preview-cost limit has no pilot or bound, and its fixtures are not named

The 2 s and 64 MiB limits at 1m point rows and 100k longitudinal rows (section 7.1) cover a preview
that, after findings 1 and 9, runs the full preflight. In LTMLE that includes `resolve_plans`,
regimen masks, `path_slots` and per-draw support checks (`longitudinal/estimator.py:5895-5988`).
Remedy: either justify the limits with an allocation bound, or state the limit relative to the
time and RSS `estimate` spends before its first learner (for example at most 1.1 times that, plus
0.5 s), read from stage markers. Name the assessment scripts, methods, T and regimens of both
fixtures, and say what the timed boundary includes.

### 11. Minor: wrong line citation

`_shares_nuisances_across_levels` is at `tmle.py:1851`, not `:1838`.

### 12. Minor: the EXAMPLE_TARGETS condition can be settled now

`IdentifiedEffect.estimate` is on the spine (`tests/unit/test_documentation_api.py:95`) and
`CausalStudy.estimate` is not. Add `IdentifiedEffect.fit_budget` (and `FitBudget` if it is exported
at top level) unconditionally.

### 13. Minor: "budget" means a limit elsewhere in this row

The procedure, plan 2.1 (`max_memory_bytes`, execution budgets) and the refuter table ("add a
fit-count budget") use "budget" for a cap. A count report named `fit_budget` invites a later cap
argument with a clashing name. Either rename (`planned_fits()` returning `PlannedFits`) or record
that a future cap will be named `max_fits=`.

### 14. Minor: ATMLE lambdas are missing from `searches`

Parent plan 3.9 lists "ATMLE lambdas" among the candidate searches the preview reports. The plan
puts them only under "not counted". Report the lambda path in `searches` with its size, and 0
learner fits, so the parent's list is met.

### 15. Minor: permitted regressions are not stated, and the I2 guard covers one engine

Add "no permitted regression beyond 7.2's limits". Add a 10k LTMLE fixture to 7.2, because I2 also
moves the longitudinal preflight.

### 16. Minor: the multi-class mutation control needs a SuperLearner on that role

A linear multinomial learner does no one-vs-rest. The 3-arm fixture behind the "drop `K`" mutation
must put an SL with labelled candidates on the treatment role (`super_learner.py:336-338`).

## Answers to the plan's open questions

1. Keep `refit_budget` private in this part. G2 owns the refute surface. The KINDS witness can test
   a private function. Agreed.
2. Yes, count a SuperLearner's candidate fits and not a candidate's internal search. Add finding
   5's selector and attempted-fit rules and its `internal_cv` reading. A `LassoCV` path is a
   different unit, and mixing it in would make the count depend on sklearn internals that float
   with versions.
3. No. Price what `estimate` fits, including its own `n_bootstrap` with the CDE per-level factor of
   finding 4. `assess()` and refuter draws are G2's: refit budget times draw count.

## Procedure fields

All present except: fixtures and measurement boundary for 7.1 are not named (m10), and permitted
regressions are not stated (m15). Tolerances (integer equality; bitwise for I2), thresholds,
budgets, owner, rollback, affected studies (none) and library alternatives are fixed before runs.

## API style

The placement on `IdentifiedEffect` beside `available_methods`, `summary(detail=...)`,
`to_frame(backend=None)` and `short_repr` match `MethodAvailabilities` (`methods.py:368-420`). The
frozen dataclass documents its fields under `Parameters` (CLAUDE.md numpydoc rules). The refusals
are the same records `estimate` raises. No finding beyond m12 and m13.
