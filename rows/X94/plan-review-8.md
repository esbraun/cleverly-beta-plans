# X94 plan review 8 (rev 3.4: section 3.8, the estimator-wide `keep_learners=`)

**Verdict: revise section 3.8, then a short focused re-review of 3.8 alone before PR K is
written.** Rev 3.4 settles the right question. PR K adds an opt-in, write-only store, with no
label, and parts B and C file their networks in it. That satisfies Eric's access requirement for
cross-fitted fits, and the 3.7.7, 3.7.10 to 3.7.12, section 8 and Q7 edits apply it
consistently. The mechanism, however, is designed around one fold loop (`cross_fit_companion`),
and the code has more than that:

- Several fold loops and fit sites bypass that function (M1).
- Several outer-fold fits run inside a worker, or inside a caller's own loop, where the
  `ContextVar` is not visible and the fold label is not known (M2).
- Three estimators fit their nuisances through an inner estimator whose own `fit` would reset
  the store (M3).

Each of the three changes the mechanism, not only its wording, so the revised 3.8 should be
reviewed again. The rest of the plan (A, B′, C, the studies) is not affected and needs no review.

Plan read: `rows/X94/plan.md` rev 3.4 in the plans worktree (uncommitted;
`git diff -- rows/X94/plan.md` against rev 3.3), with `plan-review-7.md`, `progress.md` and
`TRACKER.md` row 43.

Code read, all committed code: cleverly-tmle `origin/main` @ 5f1555d56 in a detached worktree.
bee56c35e, the commit that section 3.8 cites, is its ancestor two commits back, and `git diff
--stat bee56c35e 5f1555d56` touches no file under `src/`, so every `file:line` below holds at
both. The files read:

- `estimators/_nuisance.py` (:1150-1505 `cross_fit_predictions` and `cross_fit_companion`;
  :1549 `fit_on_rows`; :2283-2400 `fit_mixed_density`; :3677-3975 the leave-two-out sites),
  `reduced.py`, `atmle.py` (:1608-1681, :2060-2120), `ep.py` (:1580-1583, :1716-1800),
  `dose_response.py` (:1363-1376), `iptw.py`, `ctmle.py` (:1289-1340), `tmle.py` (:4080-4110)
  and `serialize.py`.
- `learners/density.py` (:1991-2180), `density_ratio.py` (:82-240), `super_learner.py`
  (:370-530) and `_fitting.py`.
- `longitudinal/sequential.py` (:1374-1503, :5500-5700), `sdr.py` (:490-555), `ipsi.py`
  (:540-580), `learned.py`, `msm.py:790`, `hazard_backward.py` (:1225-1260, :1554),
  `estimator.py` (:1918-1965, :7830-7850), `gformula.py`, `drift.py` (:345-400, :1060-1105),
  `structural.py` (:1780, :2789-2805), `_memory_guard.py` (:1-200, :1247-1320) and
  `_fit_cache.py`.
- `interventions/joint_density.py` (:1600-1700), `survival/engine.py:390-404`, `cox.py:754`,
  `_longitudinal_nuisance.py`, `_chunked.py:107`.
- `utils/parallel.py:130-175`, `targets/base.py:84`, `_planned_fits.py`, `methods.py`
  (`Runtime`) and `docs/architecture-invariants.md` ("Option defaults keep the shipped code
  path").

I ran no code.

Severity scale as in reviews 1 to 7: **B** blocker, **M** major (fix in the plan before the PR
that owns it is written), **m** minor (fix in the owning PR), **N** nit.

Counts: 0 blockers, 3 majors, 9 minors, 8 nits.

## Summary against the questions asked

1. **Every fit site.** Not covered. `cross_fit_companion` has only nine direct callers (eight
   in `_nuisance.py`, one in `reduced.py`). The "about 45 sites" are mostly callers of
   `cross_fit_predictions` and direct `fit_learner` calls. At least seven fold loops of their
   own, and the result classes of four estimators, are outside the mechanism as written (M1).
2. **Thread and process safety of the `ContextVar`.** Safe at one level: the parent reads the
   store before dispatch, and each worker returns its model. Repeats run serially. `--jobs`
   replays and `validation/simulation.py` run whole fits inside one process each, and Super
   Learner's own workers are below the filing point. Not safe where `cross_fit_companion`
   itself runs inside an outer-fold worker: there, under loky or a threading backend, the
   learners are silently dropped at `n_jobs > 1` (M2).
3. **`LearnerKey` indices.** Not well defined at the outer-fold, leave-two-out and
   vector-density sites (M2), nor for A-TMLE's nuisances (m6).
4. **Pickle and save/load size.** Sound in design. The rule-of-thumb sizing, the unpicklable
   refusal and the `ImportError` translation are right. Two wording points: m9 and N3.
5. **Memory budget.** The guard term is neither exact nor derivable from `FitCounts` (m1).
6. **Refusals.** The continuous-time engines' refusal is well posed and true. The CTMLE and
   SurvivalCTMLE refusal is well posed, but its stated reason is false (m2).
7. **Replacing `network_learners` and `joint_networks`.** Sound. One store, opt-in, no field of
   its own. PR B and PR C, though, gain a needless wait on PR K (m5).
8. **The neutrality proof.** The A/B replay is the invariant's command and is the right gate.
   The plumbing and opt-in tests cover 5 of the roughly 18 estimators that gain the option
   (m3).
9. **The size estimate.** Low. 900 `src` lines do not cover the loops of M1, the nesting rule
   of M3 or the constructors of about 18 estimators (m4).
10. **Simpler alternatives.** No cheaper mechanism meets "every fold's learner, for any
    learner". A narrower first cut does: wire the shared loops and the estimators whose sites
    are all on them, and refuse the rest by name until a K2 lands (m4).

## Findings

### M1. Fold loops and fit sites outside `cross_fit_companion`, and results with no home

Section 3.8 "Mechanism" defines one return route: `run_fold` in `cross_fit_companion` hands back
its model, and the parent files it. These sites fit nuisance learners in loops of their own,
with their own `run_fold` and `map_parallel` or a serial loop, and never reach that route:

- `learners/density.py:1991-2180` `fit_conditional_density`, whose docstring says the loop is
  "deliberately *not* `cross_fit_predictions`". It serves the continuous-treatment density
  (`_nuisance.py:2385`, `:2694`), the longitudinal continuous nodes (`sequential.py:2733`) and
  each dose component of a vector treatment (`interventions/joint_density.py:1693`).
- `learners/density_ratio.py:193-240` `classifier_ratio`, with its own `run_fold`. It serves the
  policy ratios (`sequential.py:200`, `interventions/policy.py:4514`, `:4687`).
- `estimators/reduced.py:1208-1215` and `:1345-1365`: DRTMLE's two reduced-regression loops,
  which call `fit_on_rows` directly.
- `estimators/atmle.py:2073-2104`: A-TMLE's serial fold loop and its fold-pair loop, which call
  `_fit` (`:1608`) six times per fold (`:1641-1681`).
- `longitudinal/gformula.py:924-954`, `estimators/ep.py:524`, `:594` (the ratio and final
  learners), `interventions/tuning.py:598-608` and `interventions/_rule_learners.py`: direct
  fits.

The plan's file list names none of `learners/density.py`, `learners/density_ratio.py`,
`interventions/*`, `longitudinal/sdr.py`, `ipsi.py`, `learned.py` or `msm.py`. "`cross_fit_companion`
gains a required keyword `keep`" also does not reach the callers of `cross_fit_predictions`
unless the keyword is required there too, and on `fit_mixed_density`,
`fit_conditional_density` and `classifier_ratio` as well.

The result side has the same gap. The store is placed on `NuisanceEstimates` and
`LongitudinalRepeat`, and read through `TMLEResult` and `LongitudinalResult`. But
`AdaptiveTMLEResult` (`atmle_result.py:266`), `DoseResponseResult` (`dose_response.py:404`),
`EPFit` (`ep.py:1381`) and `StructuralNestedMeanResult` (`structural.py:2305`) are separate
classes. A-TMLE keeps its own `Nuisances` (`atmle.py:770`). `CausalResult` (`study.py:276`) is a
`Protocol`, so "reads through" means that every class conforming to it gains the attribute.

**Fix.** In 3.8, list every fold loop and direct fit site by function, and give each the same
return route: its worker returns the model when a store is set, and its parent files it. Make
`keep` required on every shared fitter, not on `cross_fit_companion` alone. Name the attribute
on each of the six result classes, or refuse the estimator by name (m4). Then derive the size
estimate from that list.

### M2. Outer-fold fits run inside workers and callers' loops: the store is lost and the labels collide

Many outer-fold fits call the shared fitter with `Folds.single(n)` and `fit_rows=train`, or with
`only=` and a `fit_mask` that removes the outer fold:

- `sdr.py:501-551`: SDR and IPSI training-fold mechanisms, under `map_parallel`.
- `sequential.py:5661-5690` `untargeted_fold_recursions`: SDR, `msm.py:790` and
  `learned.py:951`, under `map_parallel`.
- `ipsi.py:543-579`, under `map_parallel`.
- `hazard_backward.py:1239-1252` and `:1554`, in a serial loop.
- `_nuisance.py:3774`, `:3816` and `:3945` (`fit_inner_designs`, `fit_fold_mechanisms`), in a
  serial loop over `k`.

At these sites:

1. **The store is lost in workers.** `cross_fit_companion` runs inside the outer worker. Under
   loky, or under a threading backend set with `joblib.parallel_config` (which `map_parallel`
   honours, `parallel.py:141-143`), the worker sees the `ContextVar` default `None` and keeps
   nothing. At `n_jobs=1` it keeps everything. So the result's contents depend on `n_jobs`, and
   the statement that "workers never read the `ContextVar`" does not hold for these sites.
2. **The labels collide.** The function sees label 0 (single fold) or label `m` (`only=later`).
   The outer `k` exists only in its caller, so K outer fits file under one key and one label and
   overwrite each other. The `(k, m)` labels of `FoldFits` cannot be formed from inside
   `cross_fit_companion`, which the plan says files "by fold label".
3. **Two different fits get one key.** SDR and IPSI fit both a cross-fitted mechanism (fold `k`
   trained on the training rows of fold `k`) and a training-fold mechanism on the same rows
   (`estimator.py:7834-7848`, planned as scope `"training-fold "`). They have the same nuisance
   and node, and the same label `k`, but they are separate fits. `LearnerKey` has no field that
   tells them apart.
4. **The vector density has no field for its components.** A vector-treatment density fits one
   density per dose component and one cell classifier (`joint_density.py:1662`, `:1693`), and
   `LearnerKey` has neither a component field nor a cell field.

**Fix.** Pass the label explicitly with the key at each call. For example, `keep=` takes
`(LearnerKey, label_prefix)`, or `LearnerKey` gains `scope` (mirroring the `planned_fits` scope)
and the fitter takes `left_out=`, as `_fit_outcome_by_arm` already does. Make every outer-fold
worker collect into a local store that it returns, and have its parent merge that store. State
that no worker reads the `ContextVar`. Add `component` to `LearnerKey`. Make the "right model per
fold" and completeness rows cover SDR, IPSI, the MSM and learned-rule paths, the hazard-backward
path and a vector treatment, at `n_jobs=1` and `n_jobs=2`.

### M3. Estimators that fit through an inner estimator, and internal refits: the nesting rule is undefined

"The estimator's `fit` sets [the store] around each draw." Several fits run inside another fit:

- `EPEstimator._nuisances` runs `TMLE(**self._nuisance_kwargs()).fit(data)` (`ep.py:1580-1583`).
  Its `"cv"` mode also runs an inner TMLE per outer fold (`:1785`).
- `DoseResponseTMLE._engine` builds a `TMLE` from an explicit keyword list
  (`dose_response.py:1363-1376`).
- `StructuralNestedMean` runs a nonparametric `LTMLE` (`structural.py:2789-2805`).
- The cluster jackknife refits with `refitter = copy.copy(self)` under `map_parallel`
  (`tmle.py:4080-4109`, and the same in `longitudinal/estimator.py`). The copy keeps
  `keep_learners=True`.
- The bootstrap's `_replicate_estimator()` and the refits of the post-fit tools.

Each inner `fit` sets the variable afresh. That has three consequences:

- EP and DoseResponseTMLE keep nothing. Their option is not forwarded, and even if it were, the
  learners would land on an inner result that is thrown away. So "take it directly" does not
  hold.
- Every jackknife or replicate refit at `n_jobs=1` builds a full store that is then discarded,
  multiplying peak memory by the number of clusters.
- "Run under a cleared store" is overridden by the refit's own `fit`.

**Fix.** State one rule. Only the outermost public `fit` (or the method API) creates the store.
An inner engine fit writes into the outer store under its own scope: EP's inner TMLE, and EP's
cv-mode inner TMLE labelled per outer fold. Every internal refit, replicate and copy is built
with `keep_learners=False` and runs with the variable reset. Test EP, DoseResponseTMLE and the
jackknife.

### m1. The memory term is not exact, and cannot be computed from `FitCounts`

`FitCounts` (`_memory_guard.py:143-200`) holds no library size `L` and no per-node training
rows. A node's Super Learner trains on its at-risk followers, not on `n`. A one-vs-rest ensemble
holds one `cv_predictions_` per class (`super_learner.py:470-495`). And the dominant kept state
is left uncounted: `fitted_learners_`, forests, and the training rows a KNN keeps. "Point
estimators run no guard" also needs care: `DoseResponseTMLE` has `node_memory` and
`max_memory_bytes`, and `fit_conditional_density` refuses an oversized long table. Either derive
the term from the `planned_fits` rows (fits per role) times a stated per-fit size, labelled as a
lower bound, or drop it and rely on the docs and `nbytes()`. Do not call it exact.

### m2. The CTMLE refusal's reason is false

`CTMLESelection.selected` (`ctmle.py:1289-1340`) records "the index into `path` that the
cross-validated risk chose". What is missing is plumbing for the candidate fits, not a record of
the choice. Reword the reason, for example: "its collaborative search fits its treatment
mechanisms outside the fitted-learner store". The refit hint also needs fixing, because the
selected mechanism is fit on the analysis sample, not on `result.nuisance.folds`. The
continuous-engine refusal is true: `survival/engine.py:390-404`, `cox.py:754` and
`_longitudinal_nuisance.py:452` fit outside every shared loop. Those two classes are not `TMLE`
or `_SequentialEstimator` subclasses, though, so say whether they gain a parameter only in order
to refuse it, or whether only the `Runtime` and method route refuses while the constructor
raises `TypeError`.

### m3. The plumbing and opt-in tests cover 5 of about 18 estimators

The A/B replay proves the default only on the paths the registered studies run. PR K edits
A-TMLE, EP, DoseResponseTMLE, SNM, IPSI, SurvivalDRTMLE, the baselines and the density routes as
well. Parametrize plumbing check 2 and opt-in check 3 over every estimator that gains the option
(small `n`, fast suite), so that each edited site has a written-out-default check.

### m4. The size is low, and a narrower first cut is the simpler alternative

The estimate of 450 lines for "the sites and estimator parameters" has to cover:

- about 45 key constructions;
- at least seven own-loop return routes (M1);
- the outer-fold collection (M2) and the nesting rule (M3);
- about 18 constructors with numpydoc entries, because the subclasses override `__init__`
  (`drtmle.py:775`, `drift.py`, `collaborative.py`, `iptw.py`, `ctmle.py`);
- six result classes.

A total of 1,400 to 2,000 `src` lines is more realistic. A simpler route that keeps "for any
learner": PR K1 wires the shared fitters, the density loops and the estimators whose sites are
then all covered, which includes the TMLE family and LTMLE, SDR and IPSI, where Eric's torch
learners sit. It refuses the remaining estimators by name, as CLAUDE.md allows for a well-posed
composition that is not built, and K2 lifts those refusals. The completeness test then gates
exactly the supported set.

### m5. PR B and PR C need not wait for PR K, and 3.7.9's table disagrees with section 8

PR B no longer adds a field, so it can merge without the hazard site's key. Whichever of B and K
merges second files the hazard network, which is the rule 3.8 already uses for A and K. The same
holds for C and the joint site. Separately, the 3.7.9 table still says that B′ and C start "from
main after A and B merge", while section 8 says "after A, K and B merge".

### m6. A-TMLE's nuisances need key names, and the completeness test needs a role map

The A-TMLE diagnostics do not use the names `LearnerKey` lists. Its fits are `theta`, `qt`, `g`,
`pi` and `pibar` (`atmle.py:1641-1681`). For the completeness row, `planned_fits` counts roles
that 3.8 files with `keep=None` (for example the tuner) and has `"upper"` rows. State which roles
and scopes the test compares, and whether a `ConstantFit` fold counts as a planned fit.

### m7. `progress.md` and TRACKER row 43 still describe rev 3.3

Both still say four PRs and "review 7: no further plan review", and neither names PR K.

### m8. Q7 is open, but 3.4, 3.5 and 3.8 are written as decided

Say what changes if Eric chooses to keep torch learners by default. For example, a per-learner
default (`keep_learners=None`, meaning "on for torch learners"), and which 3.8 rows and tests
then change.

### m9. The `ImportError` text is wrong for learners in the config

Results already pickle the unfitted learners of the config, so a missing user module can fail
`load()` without `keep_learners` set. "Says the result kept its fitted learners" is then wrong.
Say "a learner the result holds", and add "fitted learners are kept" only when the store is
non-empty.

### N1. `run_fold` already returns six elements

`run_fold` (`_nuisance.py:1431-1447`) already returns six elements, so the model would be the
seventh. Alternatively, reuse the `describe_mechanism` slot pattern.

### N2. `ConstantFit` has no prediction method

`ConstantFit` (`_nuisance.py:1496`) is a bare dataclass with no `predict` or `predict_proba`. A
user who reads a kept fold gets an object that cannot predict. Give it both methods, or document
the exception.

### N3. `nbytes()` should be named for what it returns

`nbytes()` returns a pickled size, while numpy's `nbytes` means bytes in memory, and the saved
artifact is gzip-compressed (`serialize.py:50`). Name it `pickled_size()`.

### N4. Drop the sentence about older artifacts

"An artifact from before the field reads `None`" is true but unneeded under the compatibility
policy. Drop it, so that nobody writes a test for it.

### N5. The `FoldFits` description is wrong for pair labels

"`folds[k]` gives the rows fold `k`'s learner never saw" is wrong for a `(k, m)` label, whose
learner never saw folds `k` and `m`.

### N6. The torch rows of the test table belong to PR B and PR C

The B and C torch rows of 3.8's test table land in PR B and PR C, since PR K has no torch. Say
so in the table.

### N7. The docs example raises `KeyError` on some fits

`fitted_learners["outcome"][0]` raises `KeyError` under `outcome_by_arm=True` or with
intermediate levels. Name the example's fixture.

### N8. Say that SurvivalDRTMLE's drift regressions are not kept

SurvivalDRTMLE's drift regressions are a kernel smoother (`drift.py:369-392`), not learners, so
nothing is kept for them. Say so in the docs, beside supplied nuisances.

## Checked and sound

- **Citations.** `_nuisance.py:1247`, `:1328`, `:1431`, `:1452`, `:1466` and `:1496`,
  `targets/base.py:84` (`READS_SINK`), `sequential.py:1376` (`keep_models`), `tmle.py:1520`,
  `estimator.py:5799` and `:1918`, `super_learner.py:402-417` and `:518`,
  `inference/bootstrap.py:744` and `_memory_guard.py:16-20` all match.
- **One-level filing.** The parent reads the store, and the worker returns its model, which is
  the route `mechanisms=` already uses to survive a process pool. Filing happens only in the
  parent after `map_parallel` returns, so there is no concurrent write. `survival/_chunked.py:107`
  already copies contexts into threads, and it sits in a refused engine.
- **Labels.** None, and none is needed. The option stays out of every support key, and
  provenance and the cache key change only when it is `True`. This agrees with section 0.
- **Opt-in neutrality.** The store is write-only, keeping draws no random numbers, and
  `fit_learner` returns a fresh clone per fold (`_fitting.py:261`). So `True` against `False`
  can be `np.array_equal`.
- **Save and the unpicklable refusal.** Both are well posed: cloudpickle at `serialize.py:40`,
  and `VersionMismatchWarning` as the whole contract.
- **Parts B and C.** Replacing `InitialHazards.network_learners` and `joint_networks` with the
  store is sound. Each part has one fit site, a draw's store is shared by reference with the
  truncation replay, and the plan has no remaining reader of the old fields (a grep finds none).
  The S-c harness memoizes `fit_panel`, not result fields. Q7's recommendation, off for every
  learner, keeps the result's contents independent of the learner's type.
- **Super Learner.** `candidates()` from `learner_names_` and `fitted_learners_`, and not keeping
  the inner candidate fits, are right. `cv_predictions_` holds their out-of-fold predictions.

## Remediation table

(For the plan's author to fill: finding, adopted or rejected, section, reason.)

| finding | outcome | plan section | note |
| --- | --- | --- | --- |
| M1 | adopted, with a different mechanism | 3.8 "What is kept", "Mechanism", "Coverage tests", result attributes | No per-loop return route: `fit_learner` files every fit, and the three direct `.fit` sites (GLM in `gformula.py`, the tuner, `ConstantFit`) call `file_fit`. A fit under a keeping frame with no key or label raises, so a missed site stops the fixture fit. The loops of M1 are listed, each with its `held_out` frame. A static AST test fails a new direct fit. The attribute is named on the six result classes and `CausalResult`. |
| M2 | adopted | 3.8 "Mechanism" steps 3 and 4, `LearnerKey` | `map_parallel` ships a picklable keeping frame to each task, and `run_recorded` returns the worker's filed learners with its value, as it already returns warnings. The serial path takes the same route, and no worker reads the `ContextVar`. Labels compose from the `held_out` frames, so an outer `k` and an inner `m` give `(k, m)`, and `Folds.single` adds nothing. A collision raises. `LearnerKey` gains `scope` (`"training-fold"`) and `component`. The rows cover SDR, IPSI, the MSM, learned rules, hazard-backward and a vector treatment at `n_jobs=1` and `2`, and under the threading backend. |
| M3 | adopted, with one refusal | 3.8 "Nesting" | Only the outermost fit opens a store. Engine fits (EP, DoseResponseTMLE, SNM's LTMLE) run under `engine_fit(scope)` and write into it. Refits, replicates and copies run under `not_kept` with `keep_learners=False`. An unmarked nested fit raises. `EPEstimator(size="cv")` is refused, because its inner folds have no label in the draw's `Folds`. |
| m1 | adopted (term dropped) | 3.8 "Memory" | No guard counts kept learners. The docs give the rule of thumb and `pickled_size()`, and the existing guards are named and unchanged. |
| m2 | adopted | 3.8 "Refusals", "The option" | New CTMLE reason and hint (`result.ctmle_selection`, analysis sample). The continuous classes do not gain the parameter: their constructors raise `TypeError`, and only `Runtime` and the method route refuse it. |
| m3 | adopted | 3.8 "Neutrality" 2 and 3 | Parametrized over the whole coverage list. |
| m4 | adopted in part | 3.8 "Size", "Refusals" | The size is restated as about 2,500 lines (1,300 to 1,600 `src`). There is no K1/K2 split: with the choke points, each estimator costs a few frames. The named refusals are the cut, and an estimator whose coverage row cannot go green joins them rather than keep some of its learners. |
| m5 | adopted | 3.7.9 table, 3.8 "Parts B and C", 8 items 0 and 2 to 4 | B and C do not wait for K. Whichever merges second adds that site's filing. B′ and C start after A and B. |
| m6 | adopted | 3.8 `LearnerKey`, "Coverage tests" (b) | A-TMLE's names are given. `FoldFits.role` maps a key to its `planned_fits` role. The tuner is now kept. Upper rows are bounded by `min_fits` and `fits`, and a `ConstantFit` counts as one fit. |
| m7 | adopted | `progress.md` current state, TRACKER row 43 | Both name rev 3.5, PR K and the 3.8 re-review. |
| m8 | adopted (resolved) | 3.8 "Decided", 9 Q7 | Eric decided Q7 on 2026-11-30: kept only with `keep_learners=True`, for every learner. No per-learner default. |
| m9 | adopted | 3.8 "Save, load and pickling" | The text now says "a learner the result holds", and adds the kept clause only when the store is non-empty. There is a test row for each case. |
| N1 to N8 | adopted | 3.8 | N1: moot, because `run_fold` no longer changes and filing is in `fit_learner`. N2: `ConstantFit` gains `predict` and `predict_proba`. N3: `pickled_size()`. N4: sentence dropped. N5: the `FoldFits` labels are restated per label. N6: the B and C rows land in whichever of B or K (C or K) merges second. N7: the example's fixture is named. N8: the drift smoother and the policy-variance regression are listed as not kept. |
