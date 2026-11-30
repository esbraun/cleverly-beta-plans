# X94 PR K2 implementation review (`keep_learners=`, longitudinal family)

Diff: `git -C /home/user/x94-k2 diff d7dd5657a...HEAD` on `x94-keep2`, head bef8d05e6 (a merge of
`x94-keep` into the branch). I read it against `plan.md` section 3.8, the K1/K2 split, the
joint-site seam (lines 1060-1115), and the draft body `/tmp/claude-0/x94-pathb/pr-k2-body.md`.

**Verdict: ready once the should-fix items are addressed. None of them needs another full
review.** Counts: **0 blocking, 2 should-fix, 5 nit.**

What I ran (targeted only, interpreter `/home/user/x94/.venv/bin/python`,
`PYTHONPATH=/home/user/x94-k2/src:/home/user/x94-k2`):

- `pytest -q -n 8 tests/unit/test_keep_learners.py tests/unit/test_keep_learners_sites.py
  tests/unit/test_keep_learners_longitudinal.py`: 449 passed in 48 s.
- A forced-keep sweep. A scratch pytest plugin, `scratchpad/k1/k2/plug/forcekeep.py`, sets
  `keep_learners=True` on every `_SequentialEstimator`, logs every `KeepingError`, and checks
  store coverage after each fit. It ran over the following existing test modules:
  - categorical, competing, separable, `hazard_*` and pooled-censoring;
  - g-formula, learned regimen, MSM, IPSI, drift and `scope_survival_drtmle`;
  - clustered, pooled-targeting and bootstrap.

  Result: 1120 passed, no `KeepingError`, and every store was opened.
- Probes in `/tmp/claude-0/-home-user/b5755697-08e8-5658-93d8-b000500cc36c/scratchpad/k1/k2/`:
  - `freq.py`: the frequency-bootstrap fast path for LTMLE and SDR;
  - `gaps.py`, `gap2.py`: S1;
  - `gf.py`, `gf2.py`: the g-formula one-class and censoring rows.
- Mutation controls on a fresh scratch copy
  (`/tmp/claude-0/-home-user/b5755697-08e8-5658-93d8-b000500cc36c/scratchpad/k2/mut/`, never the
  branch). The baseline was 166 passed for `test_keep_learners_longitudinal.py`.

  | mutation | result |
  | --- | --- |
  | M1: `sequential.py:5715` files fold `k` under `(k + 1) % K` | 5 failed |
  | M2: `sdr.py:504` drops `kept_as(scope="training-fold")` | 24 failed |
  | M3: `learned.py:867` drops `not_kept("learned rule's inner cross-fit")` | 5 failed |
  | M4: `ipsi.py:575` drops `held_out(fold, folds)` | 7 failed |

Not run: the fast suite, `nox -s docs`, ruff, mypy, the A/B replay.

## Verified, no finding

- **Default path.** I checked `git diff -w d7dd5657a...HEAD` on the longitudinal modules. Apart
  from frames, `file_fit` calls and docs, it has three changes:
  - a local renamed from `held_out` to `held` in `untargeted_fold_recursions`, so it no longer
    shadows the import;
  - `enumerate(folds)` in `fold_hazards`;
  - a `label=plan.label` default argument that binds the closure in `target_time_varying`.

  None of the three changes behaviour. `_fitted_response` in `gformula.py` is the old body moved
  under `kept_as`. Its GLM fits gain `inside_learner()` and `file_fit`, and both are inert
  without a frame. `keeping_draw`, `reopened`, `held_out` and `kept_as` return after one
  `ContextVar.get` at the default. `_split_kind` runs only inside a keep frame.
- **Refusal lifted, keys per role.** `methods.py` drops the longitudinal refusal, and all eight
  classes take the keyword; SurvivalCTMLE and SurvivalDRTMLE forward it to `LTMLE`. Keys:
  - `treatment`, `censoring`, `competing`, `density` and `ratio` (with `regimen=`) for the
    mechanisms;
  - `outcome` at the horizon and `pseudo_outcome` before it, with node, horizon, regimen and
    cause;
  - `hazard`, `continuation`, `tuner`;
  - the `g-formula` scope and the `training-fold` scope.

  `cause` is now `str` in `kept.py`, which matches the cause labels.
- **`_split_kind`.** It accepts a single fold tiled over stacked person-period rows, which the
  hazard-backward continuation needs, and it still refuses a tiled split whose blocks differ.
- **Results.** `LongitudinalRepeat.fitted_learners` exists. `LongitudinalResult.fitted_learners`
  returns `repeats[0]`, the same convention as `.fits` and `.mechanism`.
- **Preflight tuners land in draw 0.** `_preflight` opens `keeping_draw(draws[0][0], self)`
  around `resolve_tuned_plans`, and `_draw_frame` reopens that handle for draw 0. The tuned cases
  of the new module check that the tuner keys sit in draw 0's store.
- **Keeping nothing where nothing should be kept.**
  - The learned regimen's inner cross-fit runs under `not_kept` (`learned.py:867`), and M3 shows
    that the tests catch its removal.
  - The jackknife sets `refitter.keep_learners = False`, runs under
    `not_kept("cluster jackknife refit")`, and re-raises `KeepingError`.
  - The replicate and refit templates set `keep_learners = False`.
  - The frequency-bootstrap fast path goes through `_run_draws` and keeps nothing (`freq.py`).
- **Refusals that remain.**
  - `CTMLE` (`ctmle.py:2478`) refuses with `CTMLE_REFUSAL`.
  - `ContinuousSurvivalTMLE` (`survival/data.py:259`) refuses with `CONTINUOUS_REFUSAL`.
  - `rank_exposures` (`exposure_ranking.py:960`) refuses with `LATER_RELEASE_REFUSAL`.

  All three go through `refuse_keeping`, which raises `MethodConfigurationError` with
  `IMPLEMENTATION_GAP` and `roadmap="X94"`.
- **Allowlist.** The site gate carries the drift smoother's closures (`b`, `d`, `e_a`, `e_l`,
  `e_r`, `q`, `u`, `v`), the estimator's dispatch and refit calls, and the policy-variance
  regression. Each entry has a true reason: no learner field configures that fit.
- **Workers and nesting.** The module compares stores at `n_jobs=1` and `n_jobs=2` (loky), and
  every case passes. `fit` is `@keeps_learners`, and `continued_by` carries the resolved copy, so
  `IPSI` through `super().fit` opens one store.
- **Witnesses.**
  - Stitched predictions: LTMLE treatment nodes, pooled censoring on the stacked split and SDR's
    training-fold mechanism, each with a `k + 1` control.
  - Fold isolation on ten cases.
  - A `NOT_KEPT` reason table per case.
  - A `_covers` check against `nuisance_models()`.

  M1 to M4 confirm that these bite.
- **Replay.** Twenty-one studies, `compare: equal`, one thread per BLAS. The list matches the
  body's claim. S2 covers its scope.
- **Joint-site seam (plan 1060-1115).** The body says the joint learner's future `file_fit` sits
  inside `_fit_node_regression`'s `kept_as` frame. That is true: `sequential.py:3689-3699` sets
  the node, horizon, regimen and cause. The plan wants `LearnerKey("joint")`, so C's site has to
  override `nuisance=` itself. Whichever PR lands second owns that, as the plan says.
- **Open question, answered: the MSM design and weights callables outside `inside_learner()`.**
  This is not a bug in the B2 sense. B2 was about a learner whose inner `fit_learner` calls hit
  the keeping frame and were swallowed into a false `DataError`.
  - The MSM callables are declared, known functions. An estimated `weights_kind` is refused, so
    they do not fit learners.
  - If one did call `fit_learner`, the call would run under the estimator's frame with no key
    and raise `KeepingError`. SuperLearner, the bootstrap and the jackknife all re-raise that
    error now, so the failure is loud.

  See N2 for the consistency point.

## Blocking

None.

## Should-fix

### S1. A fold or node whose regression target is constant keeps no learner, which leaves a hole in the fold labels that the docs deny

`sequential.py:3680-3686`, the `constant_target` shortcut. When every row a node regression is
fitted on has the same value, the node fits nothing and files nothing. Under cross-fitting this
happens per outer fold in `_untargeted_recursion_in_fold`, so the key exists with some labels
missing.

Reproduced with `gap2.py` on the branch. It used
`tests/unit/test_clustered_cross_fitted_ltmle._weighted`: one cluster has zero weight, so fold
2's training target is constant. Result:
`fitted_learners[LearnerKey('pseudo_outcome', node=1, regimen='never', horizon=2)]` has labels
`[0, 1, 3]`, and label 2 is missing.

The same class appears in three more places:

- `hazard_backward.py:840-845`. `fit_continuation`'s all-0 and all-1 branches set `fraction` and
  file nothing.
- `gformula.py` `_fitted_response`. A one-class response files a `ConstantFit` only when
  `n_classes == 2`, so a one-class multinomial covariate or treatment model keeps nothing.
- A node that is constant across every fold. A grid node where no follower had the event is
  common in survival. That node has no key at all.

Failure scenario: a user stitches out-of-fold predictions with
`for k in range(K): fits[key][k].predict(X[fold == k])` and gets `KeyError: 2` on real data with
sparse late events. Meanwhile:

- `nuisance-learners.md:254` says "A fold whose binary target took one value keeps a
  `ConstantFit`";
- the body says "every nuisance keeps every fold label";
- the module's label check passes only because no fixture reaches the shortcut.

Fix, preferred: in each shortcut, call `file_fit(ConstantFit(constant))` under the existing
frame. For the g-formula multinomial, file a constant fit that carries the class vector. For the
node-wide case this means moving the `kept_as` frame of `sequential.py:3689` above the
`constant is not None` test. Add the `_weighted` clustered case to the module as a witness, with
a control that skips the filing. Alternatively, document that a constant fold or node fits
nothing and has no label, and narrow the body's claim to match.

### S2. The A/B replay is 21 chosen studies, not `--all`

This is the same issue as K1's S3. The invariant (`architecture-invariants.md:62-67`) and the
plan's "Neutrality" 1 say `replay --all`. The -w diff shows only frames on the default path, so
the risk is low. But K2 also wraps loops whose studies are not in the list:

- `hazard_mtp`, `hazard_time_varying_multinode`;
- `stochastic_categorical_ltmle`, `boundary_node_ltmle`;
- `mtp_policy_variance`, `mtp_density_tails`, `option_ratio_trim_hazard`;
- `weighted_ltmle`, `ipsi_repeated`, `sdr_repeated`;
- the `long_horizon_*` and `lmtp_*` families.

Fix: run `--all` at `d7dd5657a` and at the head and paste the output, or have the coordinator
record the same waiver as K1's.

## Nits

- **N1.** `learners/_keeping.py` `_split_kind`: `folds.is_single and folds.n % outer.n == 0`. A
  single fold is label-free whatever its length, and `held_out`'s docstring says so ("one fold of
  every row ... adds no label"). A single fold over a subset whose length is not a multiple of
  `n` now raises `KeepingError` instead of passing. The failure is loud, so no data is lost.
  Either drop the modulus for the single case, or say in the docstring that it is required.
- **N2.** The MSM `design` and `weights` callables, and a point-family `Rule` callable, do not run
  under `inside_learner()`. A regimen's `rule` and `density_fn` now do. Wrapping them too would
  make "a user callable is opaque to the store" uniform, and would turn a future learner call
  inside one into a clean pass-through rather than a `KeepingError`.
- **N3.** The body says SurvivalCTMLE's collaborative treatment and censoring fits are
  "allowlisted" by the site gate. They are not in `test_keep_learners_sites.py`. They are
  `_newton`/`_logistic` solves (`collaborative.py:581-660`), which the gate does not see as fit
  calls. The docs (`nuisance-learners.md:264`) state it correctly. Fix the body's sentence.
- **N4.** The memory bound in `nuisance-learners.md` says "at most T × (r × h × c + m)". It leaves
  out two fits:
  - the per-arm horizon regressions of `_single_arm_predictions` (`kept_as(arm=code)`,
    `sequential.py:3868`), which multiply the horizon term by the node's levels K_t;
  - the tuners, under `"all"` plus each fold.

  Either name both, or drop "at most".
- **N5.** `nuisance-learners.md` says that `result.fitted_learners` "holds the reported draw's
  learners". On a repeated longitudinal fit the reported number aggregates the draws. The
  property, and its docstring, return the first draw, as `.fits` does. Say "the first draw's" for
  the longitudinal result.
