# Fix-11 plan, rev 1: seeded Super Learner candidates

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
   the 41 call sites that route an estimator's learners through `resolve_learner` (TMLE, C-TMLE,
   DR-TMLE, IPTW, dose response, A-TMLE, longitudinal, rule learners, sensitivity outcome
   moments).
3. One helper, `seed_unset(learner, seed) -> learner` in `src/cleverly/learners/_fitting.py`,
   used by both. It returns the learner itself when nothing is unset (no clone, so a learner with
   no `random_state` keeps today's object and path), and otherwise a `clone_learner` copy with
   `set_params` on the unset keys. It never mutates the caller's object.
4. The A-TMLE selective study's declaration and artifacts are brought in line (section 5).

**Not changed.** A `SuperLearner(random_state=None)` stays unseeded, and so do its candidates:
`None` is the caller asking for no seed. A candidate that reads no `random_state` parameter but
is stochastic anyway (a custom learner drawing from `np.random`) cannot be seeded from outside;
section 6 documents that a learner must take its randomness from its `random_state`.

**Direct-fit sites (audit, in this row).** These fit a user learner without `resolve_learner`:
`estimators/ep.py:387`, `longitudinal/gformula.py:817,876,904`, `estimators/_nuisance.py:1340`,
`learners/density.py:1027`, `learners/density_ratio.py:147`, `sensitivity/marginal.py:621`.
For each, the implementer traces where the learner template comes from. Where it already came
through `resolve_learner` upstream, nothing changes. Where an estimator seed is in scope and the
template did not, apply `seed_unset` with that seed. Where no seed is in scope, record it in
`progress.md` with the reason. The audit result is part of the implementation review.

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
so the change is of the order of the solver tolerance: the measured gap between two global seeds
was at most 9.7e-4 in the source ensemble's predictions and 3.4e-6 in the estimate on one
replicate (median 2e-5 across the Fix-5 A/B rows). The linear-remainder check does not apply.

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
   bit for bit (`np.array_equal`). Under `random_state=None` the two differ (the opt-out stays an
   opt-out).
3. **Caller not mutated, explicit seeds kept.** After the fit, the caller's candidate still has
   `random_state is None`; a candidate built with `random_state=7` fits with 7 (assert through
   the fitted ensemble's per-candidate model `get_params()["model__random_state"]` or the
   equivalent attribute the implementation exposes; if none is exposed, assert equality with a
   SuperLearner whose candidate was seeded 7 by hand).
4. **Nested keys.** A `Pipeline([("scale", StandardScaler()), ("model", saga)])` candidate is
   seeded at `model__random_state`.
5. **No clone when nothing is unset.** `seed_unset(LinearRegression(), 0) is` the same object.
6. **Estimator boundary.** `resolve_learner(saga_bare, task="classification", random_state=3)`
   returns a clone with `random_state == 3` and leaves the argument unchanged.
7. **A-TMLE end to end.** A compact `TrialWithExternalData` fit (the smallest law and n that
   `tests/unit/test_adaptive_tmle_*` already uses, explicit learners) whose source learner is a
   SuperLearner with the unseeded SAGA candidate: the estimate and standard error are equal bit
   for bit under two global seeds. Mutation control in the same test: with `seed_unset`
   monkeypatched to the identity, the two estimates differ.

Targeted runs: the new file, `tests/unit/test_learners.py`,
`tests/unit/test_super_learner_refit_and_simplex.py`, the A-TMLE unit files, and
`tests/unit/test_documentation_api.py` for the docstrings. The full suite runs in CI.

**Replay proof that nothing else moves.** A/B replay per `docs/architecture-invariants.md:62-75`,
`replay --all --replicates 20 --jobs 4` at the base and at the branch, `compare --rtol 0`.
Expected: every study equal except `adaptive-tmle-selective`. Argument: a study whose output
depends on an unset candidate seed already differs between two runs, because every worker seeds
the global RNG from entropy; the Fix-5 A/B replay found exactly one such study. Plus an A/A
replay of `adaptive-tmle-selective` at the branch (two runs, `--same-source`, 20 replicates):
equal bit for bit. This replay is about 4 core-hours for the selective study alone and several
for `--all`; it goes to a runner brief (section 7).

## 5. Studies

**`adaptive-tmle-selective` regeneration.** The committed run (declared at c6f9e51c) is stale on
two counts: it used an unseeded lasso, so no run reproduces its rows, and it predates #605, which
moved the outcome ensemble's meta-learner from `nnls` to `cc_ls`. Laws, cells, seeds, margins,
replication count (2,400) and learners stay as declared. The run is the declared command of
`tests/canonical/adaptive_tmle_selective/README.md`, about 364 core-hours: over the 24-hour cloud
limit at 4 cores, so it goes to the local queue (about 23 wall-hours at 16 cores).

- Design review (step prompt 7) before the run, on the unchanged design plus two facts: the
  sizing pilot (1,200 replicates, `SELECTIVE_PILOT_COVERED`) predates both changes, and the
  rule's count sat at its floor of 2,400 for `s6_cv` coverage down to 0.94, so a tolerance-level
  learner change and the `cc_ls` weights cannot move the count unless coverage falls below 0.94.
  The review checks that claim on a 100-replicate proxy of both cells (about 15 core-hours,
  cloud runner) before the queue item.
- Red-cell reading declared before the run. The `s6_cv` bias leg read 0.20 SD in run 2
  (margin 0.0355, estimate 0.0290) from an O(K/n_v) targeting term with no defect, accepted by
  `ACCEPTED_BY_EXCEPTION` keyed to run 2's `replicates.parquet` hash
  (`tests/studies/evidence/red_cells.py:180-196`). A regeneration changes the hash and the
  exception then fails by design. Declared reading: if `s6_cv` again fails only its bias leg and
  the run-2 diagnosis reproduces (projection truth within 0.005 of Psi, projection coverage at
  least 0.93), the exception is re-keyed to the new hash with Eric's written OK; any other red
  cell gets the step-9 diagnosis. Editing `red_cells.py` is a shared-registry edit and needs
  Eric's typed OK.
- Whether to regenerate at all is Eric's call (section 8, Q1).

No new study: the defect is reproducibility, and the unit tests and replay measure it exactly.

## 6. Docs

- `docs/architecture-invariants.md`: a short section "A seeded fit is a function of its data and
  seed": `SuperLearner` and `resolve_learner` seed unset candidate seeds; a custom learner must
  draw its randomness from its `random_state`; no module seeds numpy's global RNG.
- `docs/user-guide/methods-learners.md`: one sentence where the page shows `random_state=3` on a
  custom library (`:270-277`): candidates with no seed of their own take the ensemble's.
- `tests/canonical/adaptive_tmle_selective/README.md`: a declaration-history entry dated at the
  run, naming both causes.
- Prose procedure (`python -m tests.prose`, ledger) for every touched page; `nox -s docs`.
- No roadmap item exists for this; nothing leaves `docs/roadmap.md`.

## 7. Order of work

1. Implement sections 3, 4 and 6 on `claude/project-thread-1tqhtc`; implementation review
   (Opus medium); remediation.
2. Runner brief A (cloud, Sonnet): A/B replay `--all` base vs branch, and the A/A replay of the
   selective study. Gate: only `adaptive-tmle-selective` differs in A/B; A/A equal.
3. Depending on Q1/Q2: the 100-replicate proxy, design review, declaration commit, local queue
   item, registration, PR.

No dependency on other rows. Shared files touched: `super_learner.py` and `_fitting.py` (no open
row edits them today) and `architecture-invariants.md` (a new section of its own).

## 8. Open questions

- **Q1. Regenerate the selective study?** Recommended: yes. Its artifacts describe neither main's
  code (`cc_ls`) nor any reproducible run, and a regeneration under the fix makes them replayable
  for good. Cost about 23 hours of the local queue, behind the fix studies already queued.
  Alternative: keep run 2 and record in the README that it predates seeding and `cc_ls` and
  replays only within solver tolerance. Eric decides (decision card).
- **Q2. Merge the code fix before the regeneration?** Recommended: yes, as the X82 pattern
  (code first, the verdict-enabling regeneration as a follow-up PR). The fix makes every other
  thread's A/B replay exact for this study now, and it does not make the committed artifacts
  any staler than they are today (they already predate `cc_ls`). Needs Eric's OK since the
  default rule is one PR after the studies pass.
- **Q3. Seed bare learners in `resolve_learner` too (ship item 2)?** Recommended: yes, on the
  same reasoning as scikit-learn's own meta-estimators: a seeded estimator should be a function
  of its seed whatever learner form the user passes. The replay argument of section 4 covers it.
