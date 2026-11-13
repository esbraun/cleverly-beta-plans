# Fix-11 plan, rev 2: seeded Super Learner candidates

Rev 2 adopts every finding of `plan-review.md` (3 majors, 5 minors, 2 nits); the changes are
marked "(rev 2, review N)".

Base: cleverly-tmle main `0ffb28e`. Code cited as `file:line` at that commit. Evidence for the
cause is in `progress.md` (entries of 2026-11-13).

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| scikit-learn 1.9.1 (installed), `sklearn/ensemble/_base.py`, `_set_random_states` | function body | the library's own rule for a meta-estimator: it sets every `random_state` parameter of a sub-estimator (`get_params(deep=True)` keys ending in `random_state`) from the meta-estimator's own seed, so an ensemble's fit is a function of its seed. Bagging and the forests seed their members through it |
| scikit-learn 1.9.1, `LogisticRegression` docstring, `random_state` | parameter entry | "Used when `solver` == 'sag', 'saga' or 'liblinear' to shuffle the data"; `None` means numpy's global `RandomState` (`check_random_state(None)`) |
| numpy, legacy global `RandomState` | `numpy.random.mtrand._rand` | seeded from OS entropy at import, so each worker process of a study starts in a different state |

No paper is needed: this is a reproducibility defect, not a statistical method.

## 1. Scope

**Defect.** `SuperLearner(random_state=s)` documents its seed as "for reproducibility"
(`src/cleverly/learners/super_learner.py:203-204`) but seeds only its fold split
(`super_learner.py:341-347`). Explicit library candidates pass through `_resolve_library`
unchanged (`src/cleverly/learners/library.py:135-153`), so a candidate whose own `random_state`
is `None` and whose fit is stochastic (SAGA, SAG, liblinear, forests, bagging, MLPs, SGD) draws
from numpy's global RNG. A seeded ensemble, and every seeded estimator that fits one, is then not
a function of its data and seed. `adaptive-tmle-selective` hits this through
`tests/studies/_atmle_laws.py:757`, which takes the lasso from `default_library(task)` without a
seed: for classification it is `LogisticRegressionCV(solver="saga", random_state=None)`
(`library.py:63-77`).

**Ships.**

1. `SuperLearner.fit` gives each library candidate whose `random_state` parameters (at any depth
   of `get_params(deep=True)`) are `None` the ensemble's own `random_state`, on a clone, when
   the ensemble's `random_state` is not `None`. Explicit candidate seeds (an int or a
   `RandomState`/`Generator`) are kept. The one-vs-rest members inherit it through their own
   `fit` (`super_learner.py:440-455`).
2. `resolve_learner` (`super_learner.py:800-845`) applies the same rule to a bare learner: when
   the estimator passes a seed, every unset `random_state` of the learner is set to it, on a
   clone. Today it does this for a `SuperLearner` only (`super_learner.py:835-838`). This covers
   the 43 call sites (two at `ctmle.py:2576,2633` pass no seed and do not change; rev 2, review 10) that route an estimator's learners through `resolve_learner` (TMLE, C-TMLE,
   DR-TMLE, IPTW, dose response, A-TMLE, longitudinal, rule learners, sensitivity outcome
   moments).
3. One helper, `seed_unset(learner, seed) -> learner` in `src/cleverly/learners/_fitting.py`,
   used by every site. It returns the learner itself when nothing is unset (no clone, so a learner
   with no `random_state` keeps today's object and path), and otherwise a `clone_learner` copy with
   `set_params` on the unset keys. It never mutates the caller's object. A learner with
   `get_params` but no `set_params` and an unset top-level `random_state` is rebuilt through its
   constructor, `type(est)(**{**est.get_params(deep=False), "random_state": seed})`, which is what
   `sklearn.base.clone` already relies on; a nested unset key on such an object raises
   `MethodConfigurationError` naming the learner and the remedy (pass a seed) (rev 2, review 7).
4. **The longitudinal replay audit follows the new rule (rev 2, review 1).**
   `_replay_random_state_omissions` (`longitudinal/estimator.py:1298-1336`) reads the resolved
   templates and refuses any `random_state=None`. After item 2 a bare learner resolved at an
   integer `learner_seed` carries that seed, so it is accepted, which is right: it now replays
   exactly. After item 1 a `None` member of a `SuperLearner` with an integer `random_state` is
   seeded at fit, so the audit must treat it as seeded: when `visit` meets a `SuperLearner` whose
   `random_state` is an integer, a `None` seed anywhere inside its library is not an omission.
   A `None` member under `SuperLearner(random_state=None)`, and a bare `None` that no seed reached
   (LTMLE `random_state=None`), stay refused with the same code. The refusal message
   (`assessment.py:1936-1939`) and its docs are rewritten to state the rule.
5. **A-TMLE working basis (rev 2, review 3).** `_working_basis.py:423` fits
   `clone(basis).fit(covariates)` on the user's `working_basis` with the A-TMLE seed in scope; it
   becomes `seed_unset(basis, seed)` before the clone, with the seed passed from the A-TMLE fit
   (`atmle.py` caller; the implementer threads the fit's `random_state` there).
6. The A-TMLE selective study's declaration and artifacts are brought in line (section 5).

**Not changed.** A `SuperLearner(random_state=None)` stays unseeded, and so do its candidates:
`None` is the caller asking for no seed. A candidate that reads no `random_state` parameter but
is stochastic anyway (a custom learner drawing from `np.random`) cannot be seeded from outside;
section 6 documents that a learner must take its randomness from its `random_state`.

**Direct-fit sites (audit, in this row; rev 2, review 3).** Search rule: every
`fit_learner(`, `clone_learner(`, `clone(` and `.fit(` in `src/cleverly` on an object a user can
supply. Known sites and their status at 0ffb28e:

| site | status |
| --- | --- |
| `estimators/_working_basis.py:423` (A-TMLE working basis) | seeded in this row (item 5) |
| `interventions/tuning.py:468-470` (`clone(tuner.learner)`) | no seed in scope; recorded as the named exception of the invariant |
| `longitudinal/estimator.py:1368,9009-9010` | replay clones of templates resolved upstream; covered |
| `estimators/iptw.py:483` | from `resolve_learner` at `:1353`; covered |
| `estimators/atmle.py:1555` | receives resolved learners; covered |
| `interventions/_rule_learners.py:427,445` | after `resolve_learner` at `:425`; covered |
| `estimators/ep.py:387`, `longitudinal/gformula.py:817,876,904`, `estimators/_nuisance.py:1340`, `learners/density.py:1027`, `learners/density_ratio.py:147`, `sensitivity/marginal.py:621` | to trace: covered upstream, seeded with the seed in scope, or recorded with the reason |

The implementer runs the search again, fills the last row and records the result in
`progress.md`; the implementation review checks it. The invariant (section 6) names each
recorded exception.

**Learners whose `None` is already a fixed seed.** XGBoost, LightGBM and CatBoost wrappers are
said to treat `random_state=None` as a fixed default seed (not read first-hand here; none is
installed or used by a study). For such a candidate the change swaps one fixed seed for another:
still deterministic. The docs therefore say "candidates with no seed of their own", not
"unseeded candidates" (rev 2, review check 3).

**Same seed, not a stream of seeds.** Every unset candidate gets the ensemble's own integer, not
a per-candidate draw as in `_set_random_states`. Reason: `default_library(task, random_state=s)`
already gives every default candidate the same `s` (`library.py:49-77`), so an explicit library
built from `default_library(task)` then fits exactly as the default library does. Two candidates
of one class with one seed draw the same random stream, which is not a statistical fault: the
ensemble weights are chosen on out-of-fold risk either way, and the oracle result of the Super
Learner (Polley 2010, Theorem 1, cited in the class Notes) is conditional on the library and
needs no independence between candidates.

## 2. Theory

No estimand, identification or influence curve changes. The candidate seed only fixes which of
the solver's random orderings is used. For a convex problem solved to tolerance (SAGA on the L1
logistic loss), every ordering gives a point within the stopping tolerance of the same optimum,
so most rows move at the order of the solver tolerance: median 2e-5 in the estimate across the
Fix-5 A/B rows, 3.4e-6 on the planner's replicate. The tail is larger, a maximum of 0.007 (about
0.05 SD, the SD being about 0.145), which fits discrete flips downstream of the ordering: the
CV-chosen `C` of `LogisticRegressionCV`, the ensemble weights, or the lasso selection of the
working model. Every ordering is a valid fit of the same estimator; the seed only fixes which one
is used (rev 2, review 6). The linear-remainder check does not apply.

## 3. Code

- `src/cleverly/learners/_fitting.py`: `seed_unset(learner, seed)` beside `clone_learner`
  (`_fitting.py:38`). Keys: `name for name, value in learner.get_params(deep=True).items() if
  (name == "random_state" or name.endswith("__random_state")) and value is None`. Learners
  without `get_params` are returned as they are.
- `src/cleverly/learners/super_learner.py:335-339`: after `_resolve_library`, when
  `self.random_state is not None`, replace each entry by `(name, seed_unset(estimator,
  self.random_state))`. `_cross_validate` (`:480-511`) and the final refit then fit the seeded
  clones (they are cloned again per fold by `fit_learner`, as today).
- `super_learner.py:835-838`: replace the SuperLearner-only branch by `seed_unset(spec,
  random_state)` for any spec when `random_state is not None`. For a `SuperLearner` spec with
  `random_state=None` this is the same as today (its `random_state` key is the only top-level
  one; `library` is a list and is not expanded by `get_params`).
- Docstrings: `SuperLearner` `random_state` ("Seed for the inner fold split, and for every
  library candidate whose own `random_state` is unset"); `resolve_learner`'s paragraph;
  `seed_unset` numpydoc with an example.
- `src/cleverly/longitudinal/estimator.py:1298-1336`: `visit` carries an "inherited seed" flag
  set when it enters the library of a `SuperLearner` whose `random_state` is an integer;
  `classify(None)` under the flag records nothing (item 4).
- `src/cleverly/assessment.py:1936-1939`: the `RANDOM_STATE_UNSEEDED` sentence states the new
  rule (a learner with no seed of its own that neither the estimator's seed nor an enclosing
  seeded Super Learner reaches).
- `src/cleverly/estimators/_working_basis.py:423` and its `atmle.py` caller: item 5.
- `tests/studies/_atmle_laws.py:757`: no code change is required (the ensemble now seeds the
  lasso). The study's `CONFIGURATION["learners"]` text (`tests/studies/adaptive_tmle_selective.py:100-108`)
  is corrected: "cc_ls for the outcome" (the `"auto"` default since #605) and "every candidate
  seeded by the ensemble's `random_state`".

## 4. Tests

New file `tests/unit/test_learner_seeding.py` (not a shared test file), fast tier.

1. **Mutation control (nonzero witness).** A `LogisticRegressionCV(solver="saga", penalty="l1",
   max_iter=50, random_state=None)` fitted twice on one compact draw (n = 400, three features)
   under `np.random.seed(1)` and `np.random.seed(2)` gives predictions that differ by more than
   1e-8. This shows the probe can see the defect; if a future scikit-learn makes SAGA
   deterministic, the test fails and names that, rather than letting test 2 pass vacuously.
2. **Ensemble determinism.** `SuperLearner([("saga", that candidate), ("ols", LogisticRegression())],
   task="classification", random_state=0)` fitted under the two global seeds: predictions equal
   bit for bit (`np.array_equal`). The opt-out stays an opt-out: a one-candidate
   `SuperLearner([("saga", candidate)], random_state=None)` (weight 1, predictions from the
   full-data refit alone, so folds cannot cause a difference) differs under the two global seeds,
   and its fitted candidate keeps `random_state is None` (rev 2, review 4).
3. **Caller not mutated, explicit seeds kept.** After the fit, the caller's candidate still has
   `random_state is None`; a candidate built with `random_state=7` fits with 7 (assert through
   the fitted ensemble's per-candidate model `get_params()["model__random_state"]` or the
   equivalent attribute the implementation exposes; if none is exposed, assert equality with a
   SuperLearner whose candidate was seeded 7 by hand).
4. **Nested keys.** A `Pipeline([("scale", StandardScaler()), ("model", saga)])` candidate is
   seeded at `model__random_state`.
5. **No clone when nothing is unset.** `seed_unset(LinearRegression(), 0) is` the same object.
   A minimal learner with `get_params` and no `set_params` and an unset `random_state` is rebuilt
   with the seed (rev 2, review 7).
6. **Estimator boundary.** `resolve_learner(saga_bare, task="classification", random_state=3)`
   returns a clone with `random_state == 3` and leaves the argument unchanged.
7. **A-TMLE end to end.** A compact `TrialWithExternalData` fit (the smallest law and n that
   `tests/unit/test_adaptive_tmle_*` already uses, explicit learners) whose source learner is a
   SuperLearner with the unseeded SAGA candidate: the estimate and standard error are equal bit
   for bit under two global seeds. Mutation control in the same test: with `seed_unset`
   monkeypatched to the identity where it is used (`cleverly.learners.super_learner.seed_unset`,
   or the module attribute if the call sites read it as `_fitting.seed_unset`), the two estimates
   differ (rev 2, review 9).
8. **A-TMLE working basis.** The same compact fit with `working_basis` a pipeline ending in
   `RBFSampler(n_components=10)` with no seed: bit-identical under two global seeds; with
   `seed_unset` patched to the identity at the basis call site, the two differ.
9. **Longitudinal replay audit (rewrites of existing tests; rev 2, review 1).**
   `tests/unit/test_refusal_paths.py:631-655` keeps its refusal by fitting the bare forest under
   LTMLE `random_state=None` (or calling `_replay_recipe` directly with the unseeded template);
   a sibling asserts that the same forest under `random_state=7` is now accepted and replays
   exactly. `tests/unit/test_longitudinal_truncation_refit.py:1077-1116` flips to acceptance plus
   an exact replay for `SuperLearner(library=[RF(random_state=None)], random_state=7)`, and keeps
   a nonzero witness: the same ensemble with `random_state=None` is still refused with
   `LONGITUDINAL_REPLAY_RANDOM_STATE_UNSEEDED`.

Targeted runs: the new file, `tests/unit/test_refusal_paths.py`,
`tests/unit/test_longitudinal_truncation_refit.py`, the users of `tests/unit/summary_fixtures`,
`tests/unit/test_learners.py`,
`tests/unit/test_super_learner_refit_and_simplex.py`, the A-TMLE unit files, and
`tests/unit/test_documentation_api.py` for the docstrings. The full suite runs in CI.

**Replay proof that nothing else moves.** A/B replay per `docs/architecture-invariants.md:62-75`,
`replay --all --replicates 20 --jobs 4` at the base and at the branch, `compare --rtol 0`.
Expected: every study equal except `adaptive-tmle-selective`. Argument: a study whose output
depends on an unset candidate seed already differs between two runs, because every worker seeds
the global RNG from entropy; the Fix-5 A/B replay found exactly one such study. Plus an A/A
replay of `adaptive-tmle-selective` at the branch (two runs, `--same-source`, 20 replicates, one
side at `--jobs 4` and the other at `--jobs 2` so job-count dependence would show; rev 2,
review 5): equal bit for bit. This replay is about 4 core-hours for the selective study alone and several
for `--all`; it goes to a runner brief (section 7).

## 5. Studies

**`adaptive-tmle-selective` regeneration.** The committed run (declared at c6f9e51c) is stale on
two counts: it used an unseeded lasso, so no run reproduces its rows, and it predates #605, which
moved the outcome ensemble's meta-learner from `nnls` to `cc_ls`. Laws, cells, seeds, margins,
replication count (2,400) and learners stay as declared. The run is the declared command of
`tests/canonical/adaptive_tmle_selective/README.md`, about 364 core-hours: over the 24-hour cloud
limit at 4 cores, so it goes to the local queue (about 23 wall-hours at 16 cores).

- **Sizing check (rev 2, review 2).** The pilot (`SELECTIVE_PILOT_COVERED`,
  `tests/unit/test_adaptive_tmle_trial_design.py:616-617`: 1,159 and 1,126 of 1,200) puts
  `s6_cv` at 0.966 and `s6_pooled` at 0.938, so `s6_pooled` binds; run 2 read 0.937 on both. The
  rule's count stays at its floor of 2,400 while each cell's coverage stays at or above about
  0.933 (reviewer's probes of `sizing.primary_replicates`), and leaves it below about 0.93. The
  `cc_ls` weights are not a tolerance-level change, so this is measured, not assumed, by a paired
  check with a declared rule:
  1. fit the first 100 replicates of each cell at the branch on the declared seeds (about 15
     core-hours, cloud runner);
  2. pair each with run 2's row for the same replicate in `replicates.parquet` and take D, the
     largest absolute shift of either interval endpoint over the 200 pairs;
  3. over all 2,400 run-2 replicates of each cell, count the intervals with an endpoint within D
     of that replicate's truth (only those can flip);
  4. declared before the check: if that count is at most 0.004 x 2,400 = 9 per cell (coverage
     stays at or above 0.933), the count of 2,400 stands; otherwise the count is re-sized from
     the run-2 counts by the rule before the declaration commit.
- Design review (step prompt 7) before the run, on the unchanged design and the paired check's
  result.
- Red-cell reading declared before the run. The `s6_cv` bias leg read 0.20 SD in run 2
  (margin 0.0355, estimate 0.0290) from an O(K/n_v) targeting term with no defect, accepted by
  `ACCEPTED_BY_EXCEPTION` keyed to run 2's `replicates.parquet` hash
  (`tests/studies/evidence/red_cells.py:180-196`). A regeneration changes the hash and the
  exception then fails by design. Declared reading: if `s6_cv` again fails only its bias leg and
  the run-2 diagnosis reproduces (projection truth within 0.005 of Psi, projection coverage at
  least 0.93), the exception is re-keyed to the new hash with Eric's written OK. If `s6_cv`
  turns green, the `ACCEPTED_BY_EXCEPTION` entry is removed (the ledger ratchet fails on a green
  cell). A red bias leg that misses the diagnosis thresholds, and any other red cell, get the
  step-9 diagnosis (rev 2, review 8). Editing `red_cells.py` is a shared-registry edit and needs
  Eric's typed OK.
- Whether to regenerate at all is Eric's call (section 8, Q1).

No new study: the defect is reproducibility, and the unit tests and replay measure it exactly.

## 6. Docs

- `docs/architecture-invariants.md`: a short section "A seeded fit is a function of its data and
  seed": `SuperLearner` and `resolve_learner` seed every learner with no seed of its own; a custom
  learner must draw its randomness from its `random_state`; no module seeds numpy's global RNG;
  the named exceptions of the direct-fit audit (`interventions/tuning.py`, and any others the
  audit records) are listed with the reason.
- `docs/technical-reference/scope-and-refusals.md:552-571`: the replay rule paragraph, its table
  and the `LogisticRegression()` row restated under the new rule (rev 2, review 1).
- `docs/technical-reference/longitudinal-tmle.md:2056`: the learners row of the seeds table says
  the draw's seed reaches every learner with no seed of its own, including a Super Learner's
  candidates, not only its inner folds.
- `docs/user-guide/methods-learners.md`: one sentence where the page shows `random_state=3` on a
  custom library (`:270-277`): candidates with no seed of their own take the ensemble's.
- `tests/canonical/adaptive_tmle_selective/README.md`: in the code PR, a note that the committed
  run predates candidate seeding and the `cc_ls` default and replays only within that change;
  at the regeneration, a declaration-history entry naming both causes.
- Prose procedure (`python -m tests.prose`, ledger) for every touched page; `nox -s docs`.
- No roadmap item exists for this; nothing leaves `docs/roadmap.md`.

## 7. Order of work

1. Implement sections 3, 4 and 6 (including the audit table) on `claude/project-thread-1tqhtc`; implementation review
   (Opus medium); remediation.
2. Runner brief A (cloud, Sonnet): A/B replay `--all` base vs branch, and the A/A replay of the
   selective study. Gate: only `adaptive-tmle-selective` differs in A/B; A/A equal.
3. Depending on Q1/Q2: the paired sizing check (can share runner brief A), design review, declaration commit, local queue
   item, registration, PR.

No dependency on other rows. Shared files touched: `super_learner.py` and `_fitting.py` (no open
row edits them today) and `architecture-invariants.md` (a new section of its own).

## 8. Open questions

**Decided 2026-11-13 (Eric, via the coordinator):** no regeneration and no paired check. "It's not
worth it - let's merge the fix now and fully accept the changes. we should wait for a more
substantial change than seeding to rerun studies." The code PR merges once reviewed and green;
run 2 stays committed with the README note; the study's `CONFIGURATION` keeps describing run 2.
Section 5's sizing check, design review and red-cell re-key do not run. Q1 and Q2 are closed by
this; Q3 stands.

- **Q1. Regenerate the selective study?** Recommended: yes. Its artifacts describe neither main's
  code (`cc_ls`) nor any reproducible run, and a regeneration under the fix makes them replayable
  bit for bit on one platform, and within the last-bit platform drift elsewhere (rev 2,
  review 5). The paired sizing check of section 5 runs first. Cost about 23 hours of the local queue, behind the fix studies already queued.
  Alternative: keep run 2 and record in the README that it predates seeding and `cc_ls` and
  replays only within solver tolerance. Eric decides (decision card).
- **Q2. Merge the code fix before the regeneration?** Recommended: yes, as the X82 pattern
  (code first, the verdict-enabling regeneration as a follow-up PR). The fix makes every other
  thread's A/B replay exact for this study now, and it does not make the committed artifacts
  any staler than they are today (they already predate `cc_ls`). Needs Eric's OK since the
  default rule is one PR after the studies pass. The stale-artifact README note goes in the code
  PR.
- **Q3. Seed bare learners in `resolve_learner` too (ship item 2)?** Yes (review agrees), on the
  same reasoning as scikit-learn's own meta-estimators, and only together with item 4 (the
  longitudinal audit), without which `test_refusal_paths.py` breaks and the audit and its docs
  are wrong. Settled.
