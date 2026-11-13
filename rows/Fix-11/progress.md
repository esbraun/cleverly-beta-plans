# Fix-11 progress

One dated entry per step, newest last.

- 2026-11-13: row opened by the coordinator from the Fix-5 thread's report: two runs of the default
  path of `adaptive-tmle-selective` at main 1702164 (A/B replay, `--replicates 20 --rtol 0`)
  differ on all 40 rows (estimate: median 2e-5, max 0.007); the other 131 studies replay bit for
  bit.
- 2026-11-13: cause found at cleverly-tmle main 0ffb28e. `tests/studies/_atmle_laws.py:757`
  takes the lasso candidate from `default_library(task)` with no `random_state`. For
  classification it is `LogisticRegressionCV(solver="saga", random_state=None)`, and SAGA draws
  its sample order from numpy's global `RandomState`, which every worker process seeds from OS
  entropy. `SuperLearner(random_state=0)` seeds only its own fold split
  (`src/cleverly/learners/super_learner.py:335-348`); `_resolve_library` passes explicit
  candidates through unchanged (`src/cleverly/learners/library.py:135-153`). Probes (scratch):
  the source ensemble fitted on replicate 0 of `s6_cv` under `np.random.seed(1)` and `(2)` moves
  its predictions by up to 9.7e-4 (the lasso carries weight 0.76); a full `s6_cv` cell fit under
  the two global seeds differs in estimate (1.3967803 vs 1.3967769), SE and bounds, and is
  bit-identical when every unset `random_state` in the library is set to 0. No module in `src/`,
  `tests/` or `docs/` calls `np.random.seed`.
- 2026-11-13: second finding. The committed run (declared at c6f9e51c) predates cleverly-tmle
  #605 (Codex group C), which made `meta_learner="auto"` pick `cc_ls` for regression; the study's
  outcome ensemble (gaussian `s6`) uses `"auto"`. #605 merged to main before X90 (#604), so its
  check of moved studies could not see this one. The study's `CONFIGURATION` still says "NNLS
  for the outcome". The committed artifacts therefore describe neither main's code nor any
  reproducible run.
- 2026-11-13: plan rev 1 reviewed (`plan-review.md`: amend then implement; 0 blockers, 3 majors, 5 minors, 2 nits). Plan rev 2 adopts all: longitudinal replay audit follows the new seeding rule, A-TMLE working basis seeded, direct-fit audit table and search rule, paired sizing check with a declared rule (`s6_pooled` binds), A/A at two job counts, green-cell case. Decision card to Eric on the regeneration route (recommended: code first, regeneration after).
- 2026-11-13: code part implemented on cleverly-tmle `claude/project-thread-1tqhtc` (commits
  8d83500, eb1ce85, f235e1c, a test commit for the audit sites, and the `_select` argument-order
  fix; base 0ffb28e). `seed_unset(learner, seed)` in `learners/_fitting.py`; `SuperLearner.fit`
  seeds candidates; `resolve_learner` seeds any learner; longitudinal replay audit reads inherited
  seeds; `RANDOM_STATE_UNSEEDED` message rewritten; A-TMLE working basis seeded with the fit's
  `random_state`; study `CONFIGURATION` text fixed (cc_ls, candidates seeded); docs per section 6;
  study README "Replaying the committed run" note.
  - **Direct-fit audit (search rule re-run at the branch).** `fit_learner(`, `clone_learner(`,
    `clone(`, `.fit(` in `src/cleverly`. Covered upstream by `resolve_learner`:
    `estimators/_nuisance.py:1340` (`fit_on_rows`, learners from `TMLE._resolve_learner`),
    `learners/density.py:1027` and `learners/density_ratio.py:147` (treatment learners from
    `TMLE._resolve_learner` via `_nuisance.py` `treatment_model`, from LTMLE's
    `resolve_learner(..., random_state=learner_seed)` via `sequential.py`, and via
    `policy.py`/`joint_density.py`, whose learner args come from the same two), `iptw.py:483`,
    `atmle.py:1555`, `_rule_learners.py:427,445`, longitudinal replay clones. **Seeded here with the
    seed in scope** (decision, below): `estimators/ep.py` final learner (`_curve_at`, the EP
    estimator's `tmle_kwargs["random_state"]`), `longitudinal/gformula.py:817,876,904` (templates
    seeded in `ParametricGFormula._gformula_settings` with the estimator's `random_state`, not the
    simulation seed, which is a uint64 >> 2 and out of range for scikit-learn's `random_state`),
    `sensitivity/marginal.py:621` (declared quantile factory output and pseudo-outcome learner,
    seeded with the draw's `seed`). **Recorded exception:** `interventions/tuning.py:468` (no
    seed in scope). Not user-supplied (internal lbfgs logistic or scaler fits):
    `sensitivity/simulated_confounding*.py`, `validation/_point_generated.py`,
    `validation/_longitudinal_plasmode.py`, `validation/refute.py:4433`, `longitudinal/drift.py`.
    The two `ctmle.py` `resolve_learner` calls without a seed are validation only (result
    discarded), so they are not fits and not exceptions.
  - **Decisions.** (1) Audit sites with a seed in scope are seeded rather than recorded: the
    invariant is that a seeded fit is a function of its data and seed, and each site had a seed
    to hand; tests in `test_learner_seeding.py` record the seed each declared learner is fitted
    with. (2) `seed_unset(learner, None)` returns the learner, so call sites need no guard. (3) The
    replay audit carries the inherited seed itself (not an "integer" flag): a `None` under a
    `SuperLearner` with a `RandomState` is reported `NON_INTEGER`, which is what the fit actually
    gives it, rather than `UNSEEDED`. (4) `WorkingDictionary.fit(random_state=None)` defaults to no
    seed so the existing engine tests that pass `basis=None` are unchanged; the only src caller
    passes the fit's seed. `_select` takes `random_state` before `force_arm` so the existing
    `force_arm` mutation control (which replaces the last positional argument) still targets it.
    (5) Test 8 uses `RBFSampler(n_components=4)`, not 10: at 10 the A-TMLE working-model lasso
    (`atmle._coordinate_descent`) runs for minutes on n = 300 (stack seen in `_optimality`); 4
    moves the estimate under the mutation control. The slow lasso on collinear random features is
    an unrelated performance observation, not filed. (6) The `Generator` case of test 3 was
    dropped: scikit-learn rejects a `Generator` as `random_state`. (7) Ruff NPY002 is suppressed
    per line in the new test, whose subject is the legacy global generator.
  - **Mutation controls run** (file copied with sha256, restored, hash checked): ensemble seeding
    removed -> 6 seeding tests fail; audit inheritance removed -> 2 audit tests fail;
    `resolve_learner` seeding removed -> 4 tests fail (including the refusal-paths sibling and the
    A-TMLE test).
- 2026-11-13 17:48Z: Eric decided: no regeneration and no check run; merge the fix once reviewed and green and keep run 2 with a README note (decision card closed on "Fix only, keep the current run"). Rule recorded in `guide/decisions.md`.
- 2026-11-13: owner decision relayed by the coordinator: `adaptive-tmle-selective` is not
  regenerated; run 2 stays ("we should wait for a more substantial change than seeding to rerun
  studies"). The study's `CONFIGURATION` text change was reverted (the file equals 0ffb28e, still
  "NNLS for the outcome", which run 2 ran). The README note now says the run predates candidate
  seeding and #605's `cc_ls` default, records the decision, and that a replay at main reproduces
  its rows only approximately (Fix-5 A/B: median 2e-5, max 0.007 in the estimate). Plan sections
  5, 7.2-7.3 and Q1 are superseded by this; the A/B replay gate still applies to the other studies.
- 2026-11-13: implementation review remediated (cleverly-tmle f174a4d0).
  - B1: README replay note now states both measurements for what they are: the Fix-5 spread
    between two unseeded replays at 1702164 (median 2e-5, max 0.007), and the coordinator's
    2-replicate replay at 0ffb28e vs the committed rows (max 0.0030); the full-size gap was not
    measured.
  - M1: the audit visits `seed_unset(member, ensemble random_state)` for each library member and
    no longer passes an inherited seed through lists and dicts; the GridSearchCV grid case under
    `SuperLearner(random_state=7)` is refused (test added).
  - M2: `ep_fold_curve` seeds the declared learner with the fold seed (test: the recorded seeds
    equal the split's inner seeds). The study helper `tests/studies/_learned_rule_law.py`
    `outer_ep_curve` seeds `rule.learner` with the estimator's `random_state`. Result-neutral for
    every registered study: grep finds one EP rule declaration in `tests/studies/`
    (`_learned_rule_ep_law.py:76`), with no learner, so `seed_unset(None, ...)` is a no-op;
    `outer_ep_curve` is only reached for EP rules. `datasets/treatment_rules.py:300`
    (`learned_rule_truth`) recorded as a named exception in the audit and the invariant.
  - m1: `seed_unset` wraps `set_params` errors in the named `MethodConfigurationError` (test with
    a Pipeline step lacking `set_params`).
  - m2 decision: a `Generator`-valued `SuperLearner.random_state` draws one integer from the
    Generator after the fold draw and seeds the candidates with it. Reason: scikit-learn refuses a
    Generator, so passing it silently dropped stochastic candidates; leaving them unseeded would
    break the seeding rule; refusing would break a configuration that fitted at 0ffb28e and whose
    folds already consume the Generator. Drawing after the folds keeps the fold draw identical,
    and the fit is a function of the Generator's state. The audit still refuses such an ensemble
    (its own seed is non-integer). Test added.
  - m3: LTMLE, SDR, IPSI, SequentialGComputation, SequentialIPW `random_state` docstrings say
    every learner `random_state` that is `None`, including a Super Learner's candidates, inherits it.
  - m4: replay table rows say "at one draw", and the paragraph notes each draw passes its own seed
    under `repeats` above 1. m5: the marginal docstring and the invariant say "0 when the draw has
    none" (kept the code: the default candidates already take 0 there).
- 2026-11-13: implementation review (`impl-review.md`: merge after fixes; 1 blocker, 2 majors, 5 minors) remediated in cleverly-tmle f174a4d0; follow-up ef7603f7 draws a Generator's candidate seed only when a candidate needs one, so a Generator-seeded ensemble of seeded candidates leaves the generator where the fold draw left it (with a test). A/B replay of the other 139 studies running (base 0ffb28e vs branch, 20 replicates, --rtol 0).
- 2026-11-13: done. cleverly-tmle #639 merged by Eric (main 45ef4eb; main CI green at d25c463, which contains it). A/B replay of the other 139 registered studies, base 0ffb28e vs branch ef7603f, 20 replicates, `compare --rtol 0`: every study equal.
