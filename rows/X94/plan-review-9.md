# X94 plan review 9 (rev 3.5: section 3.8 alone, the estimator-wide `keep_learners=`)

**Verdict: fix M1 in section 3.8, then write PR K. No further plan review is needed, provided the
M1 fix stays inside the fold-label rule.** Rev 3.5 resolves review 8. One finding is now wrong
in a new way (m2, the CTMLE reason) and one is only partly resolved (m6, the `ConstantFit`
count). The new mechanism is the right shape: `fit_learner` as the one place a learner is fitted,
`map_parallel` as the one route to a worker, explicit frames, and a raise in place of a silent
miss. The code bears this out with few exceptions. Every package fit of a nuisance learner either
goes through `fit_learner` or is one of the direct sites the plan names, apart from two configured
fits it misses (m5). No module other than `utils/parallel.py` builds a joblib `Parallel` or a
pool. The default stays inert.

One gap changes the mechanism. The fold-label rule accepts only two kinds of fold split: the
draw's `Folds`, and `Folds.single(n)` on one fold's training rows. "Any other partition raises."
The shipped code also uses tiled folds over stacked person-period rows, and it makes in-sample
fits inside a cross-fitted draw. So under `keep_learners=True` the rule raises `KeepingError` on
shipped compositions that work today (M1). The rest are wording fixes, test-design fixes, or
refusals that could be lifted, and they belong in PR K.

Plan read: `rows/X94/plan.md` rev 3.5, section 3.8 (lines 1076 to 1388), with the 3.7.9 table
and section 8 checked for m5 only, and `plan-review-8.md` with its remediation table,
`progress.md` and `TRACKER.md` row 43.

Code read: cleverly-tmle `origin/main` @ 5f1555d56 in a detached worktree (the commit 3.8 cites).
I grepped every `.fit(`, `.partial_fit(`, `.fit_transform(` and `.fit_predict(` call under
`src/cleverly` (132 lines, 54 of them in docstrings or error text), every caller of
`fit_learner`, `fit_on_rows`, `cross_fit_predictions`, `cross_fit_companion`,
`fit_conditional_density`, `classifier_ratio` and `fit_mixed_density`, every `Folds(` and
`Folds.single(` construction, and every use of `joblib`, `concurrent.futures`, `multiprocessing`,
`threading` and `contextvars`. I also checked the sklearn helpers that fit internally
(`cross_val_predict`, `GridSearchCV` and the like); the package calls none of them. The files
read in detail:

- `learners/_fitting.py:238-283`, `utils/parallel.py:130-175` and `_warnings.py:189-208`.
- `estimators/_nuisance.py` (:1150, :1318-1470, :1549-1580, :1735-1790, :1895-2060), `ep.py`
  (:490-600, :1580-1583, :1716-1840), `dose_response.py:1363-1560`, `ctmle.py` (:3339, :4470-4530,
  :5261), `atmle.py:1630-1685` and `:2225-2245`, and `_working_basis.py:405-440`.
- `_planned_fits.py` (:65-110, :284-330, :660-725, :1146-1180).
- `longitudinal/gformula.py` (:856-955, :1460-1530), `sequential.py` (:1363-1530, :1795-1815,
  :2890-2990), `hazard.py` (:1470-1500, :1575-1590, :1685-1695), `pooled_hazards.py:245-280`,
  `hazard_backward.py:820-832`, `ipsi.py:368-585`, `sdr.py:294` and `:581`, `regimen.py:1605-1632`,
  `frequency.py:525-560`, `structural.py:2561-2805`, `collaborative.py` (:573-600, :1608-1640) and
  `estimator.py` (:8851, :9878, :10987).
- `interventions/tuning.py:560-610`, `_rule_learners.py:405-455`, `fitted.py:200-240`, and
  `survival/_chunked.py:95-140`.

I ran no code.

Severity scale as in reviews 1 to 8: **B** blocker, **M** major (fix in the plan before the PR
that owns it is written), **m** minor (fix in the owning PR), **N** nit.

Counts: 0 blockers, 1 major, 6 minors, 5 nits.

## Review 8's findings in rev 3.5

| finding | resolved? | where, and what remains |
| --- | --- | --- |
| M1 (loops and sites outside `cross_fit_companion`; result classes) | yes | Filing moved into `fit_learner`, so no loop needs a return route of its own. The loops are listed with their `held_out` frames, and the attribute is named on all six result classes and on `CausalResult`. The static test is sound in design. Its site list misses two configured fits (m5). |
| M2 (workers, labels, scopes, components) | yes, with one new gap | The frame now travels in `map_parallel` and `run_recorded`, and labels compose. `scope` and `component` are added. The composition rule cannot name tiled folds or in-sample fits (M1 below). |
| M3 (nesting) | yes, with two misplacements | One rule, with engine, `not_kept` and unmarked-raise frames. StructuralNestedMean's LTMLE is a post-fit check, not an engine fit, and DoseResponseTMLE runs no inner fit (m1). |
| m1 (memory term) | yes | The term is dropped, and the existing guards are named. |
| m2 (CTMLE reason) | no, wrong in a new way | Under rev 3.5's own mechanism CTMLE's fits do reach `fit_learner`, so "outside the fitted-learner store" is false again. SurvivalCTMLE need not be refused (m2 below). |
| m3 (5 of 18 estimators) | yes | The neutrality rows are parametrized over the coverage list. That list is read from `__all__`, which misses EP and A-TMLE (m6 below). |
| m4 (size) | yes | About 2,500 lines is plausible (N4). |
| m5 (B and C wait on K) | yes | The 3.7.9 table and section 8 items 0 and 2 to 4 agree. |
| m6 (A-TMLE names, role map, `ConstantFit`) | partly | The names match `atmle.py:1641-1681`. "A `ConstantFit` counts as one fit, as `planned_fits` counts it" is false (m4 below). |
| m7 (`progress.md`, TRACKER) | yes | Both name rev 3.5, PR K and this re-review. |
| m8 (Q7) | yes | Decided. |
| m9 (`ImportError` text) | yes | |
| N1 to N8 | yes | |

## Summary against the questions asked

1. **One choke point.** Holds, with two misses. Every package fit of a nuisance learner goes
   through `fit_learner` (14 direct callers, plus `fit_on_rows` for the shared loops, CTMLE,
   DRTMLE and A-TMLE), with two kinds of exception. The first is the direct sites the plan
   names: `ParametricGFormula`'s GLMs, the boundary tuner and `ConstantFit`. The second is the
   allowlist categories it gives: inside a learner (Super Learner `:409` and `:518`,
   `ConstantDesignGuard` `iptw.py:480`, screeners), the refused continuous engines, and post-fit
   tools (`sensitivity/*`, `validation/*`). The two misses are A-TMLE's configured `basis` and a
   `FittedPolicy`'s `fit` (m5). No package code calls an sklearn helper that fits internally.
   The fits inside a meta-estimator run inside `model.fit`, so the "inside a learner" frame
   covers them.
2. **Raise on no key, no label or a duplicate.** Inert at the default, provided every frame is
   a no-op when no store exists. The plan says this of `file_fit` but not of `held_out` and
   `kept_as`, and it should (M1). Under `True` it breaks shipped compositions: pooled hazards and
   pooled censoring, the hazard-backward continuation fit, a cross-fitted tuned regimen, and EP
   with a declared final learner (M1).
3. **`map_parallel`.** Sound. `map_parallel` is the only place that builds a joblib `Parallel`
   (`parallel.py:15`). No module uses `concurrent.futures`, `multiprocessing` or
   `threading.Thread`. Super Learner's own `map_parallel` (`super_learner.py:530`) runs under the
   "inside a learner" frame the parent ships. One path re-enters the parent's context from a
   task: `survival/_chunked.py:107` (`copy_context`). It sits in a refused engine, but the static
   check should catch it (N1).
4. **Nesting.** The rule is right. Two sites are misplaced (m1). An `IPSI.fit` that calls
   `super().fit` needs care (N3).
5. **Refusals.** The continuous engines' refusal is reasonable. Supporting them needs filing in
   three engine-local fit sites and in `_chunked`'s context copies, which is a later row. CTMLE's
   refusal is needed, but for a different reason than it states. SurvivalCTMLE's is not needed
   (m2). `EPEstimator(size="cv")` can be supported (m3).
6. **Memory.** Sound. No guard counts kept learners. The rule of thumb and `pickled_size()` are
   the right tools, and `not_kept` keeps the jackknife and the bootstrap at one store.
7. **Coverage tests.** Right in design, with three faults. Check (b) compares against counts
   that `planned_fits` does not make (m4). The meta-check reads `__all__`, which misses EP and
   A-TMLE (m6). The fixture list lacks the M1 compositions.
8. **Neutrality at the default.** The A/B replay, the plumbing row and the opt-in row are the
   right three checks. They prove the default only if every frame is inert without a store (M1).
9. **Size.** About 2,500 lines is about right. M1 and m5 add perhaps 100 to 200 (N4).
10. **`ConstantFit` and `planned_fits`.** `planned_fits` does not count a `ConstantFit` fold,
    and it counts a retried tuner fit twice. Check (b) as written fails on the one-class
    fixture (m4).

## Findings

### M1. The fold-label rule cannot name tiled folds or in-sample fits, so `keep_learners=True` raises on shipped compositions

Step 3 recognizes two kinds of fold split. A loop over the draw's `Folds` appends `k`. A loop over
`Folds.single(n)` "on one fold's training rows" appends nothing, and "any other partition raises
`KeepingError`". The shipped code has two more patterns, and the coverage fixtures do not include
most of them.

- **Tiled folds over stacked rows.** Five sites stack the person-period rows of several nodes and
  tile the draw's assignment: `Folds(np.tile(folds.assignment, count), folds.n_folds)`. They are:
  - the pooled hazards (`hazard.py:1691`, LTMLE's `hazard_pooling="pooled"`, with its count at
    `:1583`);
  - the pooled censoring (`pooled_hazards.py:257` and `sequential.py:1807`);
  - the hazard-backward continuation hazards (`hazard_backward.py:829`).

  The fold loop inside `cross_fit_companion` iterates the tiled `Folds`, which is not the draw's
  `Folds` (it has `count × n` rows), so `held_out` raises. Fold `k` of the tiled split is fold
  `k` of the draw, so the label is well defined. The rule just does not recognize it.
- **In-sample fits inside a cross-fitted draw.** Some nuisance fits train on every analysis row
  while the draw has K folds:
  - a cross-fitted tuned regimen fits its tuner once on every reachable row (θ_n,
    `regimen.py:1616`) and then once per fold (`:1627`);
  - EP fits its declared final learner, or its ratio learner, on all `n` rows (`ep.py:524` and
    `:594`; `planned_fits` row "EP final learner at the chosen size", `ep.py:1815`).

  These fits are not in a fold loop, and a `Folds.single(n)` on all rows inherits no outer
  label, so they raise "no label". `FoldFits` has no label for "trained on every row" in a
  K-fold draw. Today the only label of an in-sample fit is `0`, which is defined only when the
  draw is single. The plan lists "the direct fold fits of EP … the tuner" among the `held_out`
  loops, but the two fits above are not fold fits.
- **Inertness at the default is stated for `file_fit` only.** `held_out`'s partition test and
  `kept_as`'s "set twice to different values" test are written as unconditional. If either runs
  without a store, a default fit on any of the paths above raises. The A/B replay would not show
  it unless a registered study runs pooled hazards.

**Fix.**
- Let `held_out` accept a `Folds` whose assignment is the draw's, tiled (`assignment.reshape(-1,
  n)` with every row equal to the draw's assignment), and label it `k`. Alternatively, have the
  five callers pass the draw's `Folds` to `held_out` explicitly.
- Add an explicit label for a fit on every analysis row of a cross-fitted draw (for example
  `"all"`), with `FoldFits` documenting it. Use it for the tuner's θ_n fit and for EP's final and
  ratio learners.
- State that `kept_as`, `held_out`, `engine_fit` and `not_kept` each do one `ContextVar.get` and
  return when no store exists, so no `KeepingError` test can run at the default.
- Add a pooled-hazard LTMLE, a pooled-censoring fit, a cross-fitted tuned regimen and an EP fit
  with a declared final learner to the coverage fixtures and to the plumbing row.

### m1. Nesting: StructuralNestedMean's LTMLE is a post-fit check, and DoseResponseTMLE has no inner fit

- `StructuralNestedMeanResult._nonparametric` (`structural.py:2786-2805`) runs only from
  `check_model` (`:2561`, `:2675`), which runs on the result after the fit. It runs over
  `n_splits` fold splits, each with a structural refit (`_refit`, `:2781`). No outer store exists
  at that point. So "writes into the outer store's draw under `scope="nonparametric"`" cannot
  happen, and the nesting test row for it cannot pass. Move `check_model` to the post-fit tools
  that refit under `not_kept`. Drop the `"nonparametric"` scope from `LearnerKey`, or keep it only
  if a later row keeps the check's fits.
- `DoseResponseTMLE._engine` (`dose_response.py:1363-1376`) builds a `TMLE` only for its helper
  methods (`_prepare`, `_folds`, `_scaler`, `_resolve_learner`). `_fit_prepared` calls
  `fit_nuisances` itself (`:1557`), and `engine.fit` is never called. Its sites are ordinary
  sites of the outer store, and no `engine_fit` frame is needed. EP is the only true engine fit.
- EP's outer `fit` opens the store before its inner TMLE draws the `Folds`. Say that the first
  engine fit sets the draw's `Folds` when the draw has none, and that every later engine fit
  must match it.

### m2. The CTMLE reason is false under rev 3.5, and SurvivalCTMLE need not be refused

Under the choke point, CTMLE's fits do reach `fit_learner`. Its candidate mechanisms go through
`cross_fit_predictions` and `fit_on_rows` (`ctmle.py:4484`, `:4501` and `:4516`, ten sites in
all). So "fits its treatment mechanisms outside the fitted-learner store" no longer holds. What
the labels cannot name:

- one mechanism fit per candidate covariate set, with no `candidate` field in `LearnerKey`;
- the selection splits, which build `Folds(assignment, inner.n_folds + 1)` (`ctmle.py:3339` and
  `:5261`) and so raise under `held_out`.

The refusal is still the right cut, since a `candidate` field and selection-split labels are a
row of their own. Reword the reason, for example: "its collaborative search fits a treatment
mechanism per candidate covariate set on selection splits of its own, which the kept keys and
fold labels cannot name."

`SurvivalCTMLE` is different. Its treatment and censoring mechanisms are package-internal
main-term logistic fits by Newton's method (`collaborative.py:581-634`), and it refuses
`treatment_learner=` and `censoring_learner=` (`:278`). Its only learner is `outcome_learner`,
which it fits once on the full data, or out of fold at `n_folds ≥ 2` (`:1632-1636`), through the
LTMLE path. So it can keep that learner. Its logistic mechanisms join the drift smoother in the
"not kept: package-internal" list. Either support it or give a true reason for refusing it.

### m3. `EPEstimator(size="cv")` can be supported rather than refused

The size step's inner TMLE per outer fold (`ep.py:1779-1800`) and the final learner at each size
per fold are model-selection fits, like a Super Learner's inner-fold candidates, which 3.8
already leaves out. Run the size step under `not_kept("EP size selection")`, and keep the outer
nuisances and the chosen size's final learner. Then no inner fold needs a label, and the refusal
and its text go. Check (b) then excludes the scopes ending "EP size step's inner TMLE, per outer
fold" and "EP final learner at each size, per outer fold" (`ep.py:1799`, `:1805`).

### m4. `planned_fits` does not count what check (b) says it counts

- `count_cross_fit` skips a constant fold: `if constant_skip and _one_value(...): continue`
  (`_planned_fits.py:712`). Its docstring says the fold "takes a `ConstantFit` and fits no
  learner". `ParametricGFormula`'s counter skips a one-class response the same way
  (`gformula.py:1484`). So "a `ConstantFit` fold counts as one kept fit, as `planned_fits` counts
  it as one attempted fit" is false. A kept `ConstantFit` would make (b) fail on the one-class
  fixture.
- `sample_weight_attempts` (`_planned_fits.py:1146-1180`) counts a boundary tuner retried
  without weights as two attempted fits, while one model is kept.
- One-class nodes on two paths keep nothing: `ParametricGFormula` returns `learner=None` with a
  constant (`gformula.py:910-918`), and a rule learner returns `FoldRule(loss, None, constant,
  …)` (`_rule_learners.py:441-444`). So check (a), "every nuisance row has every label", fails
  there unless those branches file a constant or the check exempts them.

**Fix.** In (b), compare `planned_fits` with the kept fits that are not `ConstantFit`. Count a
retried tuner as one kept fit against `sample_weight_attempts` attempts. In (a), either file a
`ConstantFit` at the `ParametricGFormula` and rule-learner one-class branches (they then predict
like the cross-fit one), or exempt them by name.

### m5. The static fit-site list misses two configured fits, and the generators in `datasets/`

The plan says three direct `.fit` sites exist. The grep finds two more fits of a configured
object, outside `fit_learner`, that run during an estimator's fit:

- `_working_basis.py:429`: A-TMLE's `basis` (a user transformer, such as random features), fit
  inside `WorkingDictionary.fit` (`atmle.py:2235`). It is a configured field. Either file it as
  `LearnerKey("basis")` or list it as not kept, with a reason.
- `interventions/fitted.py:230`: `FittedPolicy.fit(frame)` per fold (`regimen.py:1686` and
  `_tuned_policies.py:968`). It is part of the intervention, not a nuisance, so it should be
  allowlisted with that reason and listed in the docs.

The allowlist category "a data generator in `validation/`" also misses
`datasets/two_decisions.py:550` and `:557`. `datasets/treatment_rules.py:366` reaches
`fit_learner` through `fit_on_rows`, but runs under no store. Widen the category to `datasets/`.

### m6. The coverage meta-check reads `__all__`, which misses EP and A-TMLE

`EPEstimator` is not in any package's `__all__`, and A-TMLE has no estimator class: it is
`fit_adaptive_tmle` (`atmle.py:1907`), reached through `AdaptiveTMLEMethod`. So the meta-check
cannot see two estimators that PR K edits, and "about 18 constructors" counts A-TMLE as one.
Enumerate the method registry (every `EstimationMethod` that fits learners) together with the
public classes. Say that A-TMLE takes the option through `Runtime` and the function's keyword,
not through a constructor.

### N1. Add `contextvars.copy_context` to the static-worker check

`survival/_chunked.py:107` runs each block in a copy of the caller's context, inside a
`map_parallel` task. That gives the task the parent's `ContextVar`, which is what 3.8's step 4
rules out. It is harmless today, because the engine is refused, but the static check as written
(`Parallel`, `concurrent.futures`, `multiprocessing`, `threading.Thread`) would not flag a new
use.

### N2. Say what the pickling check compares, and what it returns

"When a worker runs in another process than its parent" should say whether "parent" means the
`map_parallel` caller or the outermost fit. A nested pool inside a loky worker differs from the
outermost fit but not from its caller. Also say that the check is a `dumps` test, and that the
objects travel back as objects, so the parent never unpickles bytes. It costs one extra
serialization per kept learner under loky.

### N3. "Outermost" should be one entry point, not each class's `fit`

`IPSI.fit` calls `super().fit` (`estimator.py:10987`), and other subclasses do the same. If each
public `fit` opens a store, the inner call meets a store with neither frame and raises. Open the
store at one entry point, the base class's `fit` or the method API, and let subclass overrides
pass through.

### N4. The size

About 2,500 lines holds. The M1 rule and fixtures and the m5 sites add perhaps 100 to 200. The
static test's allowlist alone will hold about 80 `(module, function)` entries, most of them the
`estimator.fit(data)` calls in `study.py` and the post-fit tools. That fits its 120 lines only
if each entry is one line.

### N5. A time budget for the parametrized rows

The coverage, plumbing and opt-in rows fit about 18 estimators over a dozen fixtures at
`n_jobs=1` and `2`, under loky and under threading. State the budget the fast suite allows them,
and group the loky rows with `xdist_group`, as `--dist loadgroup` expects.

## Checked and sound

- **The choke point.** `fit_learner` (`_fitting.py:238-283`) is the one place a nuisance
  learner is fitted, apart from the named direct sites and the two in m5. The fits inside a
  meta-estimator (Super Learner `:409` and `:518`, `ConstantDesignGuard`, screeners, a user's
  `GridSearchCV` or stacking estimator) run inside `model.fit`, under the "inside a learner"
  frame. That frame must also reach Super Learner's own `map_parallel` workers, which the
  shipped frame's mode does.
- **Workers.** `map_parallel` routes both its serial and its parallel path through
  `run_recorded`, and `run_recorded` has no other caller, so extending its return is local. The
  `require="sharedmem"` and `joblib.parallel_config` paths take the same route.
  `_memory_guard.py:1597` imports `effective_n_jobs`, not `Parallel`.
- **Refits.** The jackknife copy (`tmle.py:4089-4092`, `estimator.py:6117`),
  `_replicate_estimator` (`estimator.py:8870`, used at `:9173`), `run_bootstrap`
  (`bootstrap.py:744`) and the frequency replicate (`frequency.py`, `estimator.py:8851`) are all
  replicates, and `not_kept` covers them.
- **The continuous-engine refusal.** True. `survival/engine.py:390-404`, `cox.py:754-755` and
  `_longitudinal_nuisance.py:396`, `:452` and `:657` fit outside `fit_learner`, under `_chunked`'s
  copied contexts. Their constructors take no `keep_learners`, so they raise `TypeError`.
- **The default path.** `file_fit` is one `ContextVar.get` when nothing is kept, and
  `fit_learner` already returns a fresh clone per fold. The `copy=False` calls in `gformula.py`
  fit a fresh `_instance` (`:856-867`). So opt-in neutrality can be `np.array_equal`.
- **Keys.** A-TMLE's names (`g`, `pi`, `pibar`, `theta`, `qt`, `q`, `delta`) match
  `atmle.py:1641-1681`. `scope="training-fold"` matches `estimator.py:7834`. `component` covers
  `joint_density.py:1662` and `:1693`.
- **Memory, save and load, Parts B and C, labels, docs.** As in review 8, and the rev 3.5
  changes (no guard term, `pickled_size()`, the `ImportError` clauses, the second-merger rule)
  are right.

## Remediation table

| finding | outcome | plan section | note |
| --- | --- | --- | --- |
| M1 | adopted | 3.8 `FoldFits`, "Mechanism" steps 1 and 3, "Coverage tests", "Neutrality", tests table | `held_out` now accepts the draw's `Folds` tiled over stacked rows and labels it `k`. The sites are pooled hazards, pooled censoring and the hazard-backward continuation. A new `in_sample()` frame labels a fit on every row of a cross-fitted draw as `"all"` (the tuner's θ_n fit, and EP's ratio and final learners), or `0` in a one-fold draw. Every frame does one `ContextVar.get` and returns when no store exists, so no check runs at the default. The four compositions join the coverage fixtures, which the plumbing row uses as well. |
| m1 | adopted | 3.8 "Nesting", `LearnerKey` | SNM's `check_model` moves to the post-fit refits under `not_kept`, and the `"nonparametric"` scope is dropped. DoseResponseTMLE's sites are ordinary sites, so EP is the only engine fit. The first engine fit sets the draw's `Folds`. |
| m2 | adopted | 3.8 "Refusals", "What is kept", section 1 | The CTMLE reason now names the per-candidate mechanisms and the selection splits. SurvivalCTMLE is supported: its Newton mechanisms are listed as package-internal and not kept. |
| m3 | adopted | 3.8 "Nesting", "What is kept" | The refusal of `size="cv"` is gone. The size step runs under `not_kept("EP size selection")`, and the outer nuisances and the chosen final learner are kept. Check (b) excludes the two size-step scopes. |
| m4 | adopted (file a `ConstantFit`) | 3.8 "Mechanism" step 5, "Coverage tests" (a) and (b) | The `ParametricGFormula` and rule-learner one-class branches file a `ConstantFit`. Check (b) compares only fits that are not `ConstantFit`, and counts a retried tuner as one kept fit against two attempts. |
| m5 | adopted | 3.8 "What is kept", static fit-site test | A-TMLE's `basis` (a feature transformer) and `FittedPolicy.fit` (part of the intervention) are listed as not kept and allowlisted. `datasets/` joins the generator category. |
| m6 | adopted | 3.8 "The option", "Coverage tests" | The meta-check enumerates the method registry together with the public classes. A-TMLE takes the option through `fit_adaptive_tmle` and `Runtime`, and the constructor count is now 17. |
| N1 | adopted | 3.8 static-worker test | `contextvars.copy_context` is checked, and `_chunked.py:107` is allowlisted as a refused engine. |
| N2 | adopted | 3.8 step 4, "Save, load and pickling" | The comparison is with the `map_parallel` caller's process id. The check is a `cloudpickle.dumps` test, and the objects travel back as objects. |
| N3 | adopted | 3.8 "Nesting" | One entry-point wrapper opens the store. A `super().fit` on the same object passes through it. |
| N4 | adopted | 3.8 "Size", static test | About 2,700 lines, 1,400 to 1,800 of them in `src`. The allowlist is one line per entry, about 80 entries. |
| N5 | adopted | 3.8 "Coverage tests" | A 90 s budget, with the loky rows in one `xdist_group`. |
