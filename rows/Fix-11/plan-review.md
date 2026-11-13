# Fix-11 plan review (rev 1)

**Verdict: amend then implement.**

Counts: 0 blocker, 3 major, 5 minor, 2 nit.

Reviewed against cleverly-tmle `0ffb28e`, scikit-learn 1.9.1 in `.venv`. Probes are in the
scratchpad `review/` folder (t1.py to t4.py). Every probe ran with `OMP_NUM_THREADS=1`.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `SuperLearner` documents `random_state` as "Seed for the inner fold split, for reproducibility" (`super_learner.py:203-204`) | confirmed |
| the seed reaches only `_resolve_library` (default library) and `make_folds` (`super_learner.py:335-347`) | confirmed |
| explicit candidates pass through `_resolve_library` unchanged (`library.py:135-160`) | confirmed |
| one-vs-rest members are rebuilt with `library=self.library, random_state=self.random_state` (`super_learner.py:440-455`) | confirmed; they inherit the fix through their own `fit` |
| `resolve_learner` seeds only a `SuperLearner` spec (`super_learner.py:835-838`) | confirmed |
| `default_library(task)` classification lasso is `LogisticRegressionCV(solver="saga", random_state=None)` when no seed is given (`library.py:63-77`) | confirmed |
| the study takes the lasso from `default_library(task)` with no seed (`_atmle_laws.py:757`) | confirmed |
| `get_params(deep=True)` of a `SuperLearner` does not expand `library` | confirmed by probe t4.py: an outer SL with a nested SL and a Pipeline exposes only `['random_state']`; `Pipeline([("sl", inner)])` exposes `['sl__random_state']` |
| scikit-learn `_set_random_states` sets every `random_state` / `__random_state` key from the meta seed | confirmed (source read; it overwrites explicit seeds too, which the plan rightly does not copy) |
| no module calls `np.random.seed` | confirmed: `grep -rn "np.random.seed\|random.seed(\|RandomState()" src tests` returns nothing |
| #605 moved `"auto"` from `nnls` to `cc_ls` for regression | confirmed: `git show 682708f^1:…super_learner.py` line 477 `"nnloglik" if task == "classification" else "nnls"`; `682708f` line 522 `… else "cc_ls"` |
| the committed run predates #605 | confirmed: manifest `cleverly_commit` 11e46810; `git merge-base --is-ancestor 682708f 11e46810` is false, and also false for c6f9e51c |
| the study's outcome ensemble uses `"auto"` on a gaussian outcome | confirmed: `_atmle_laws.py:804` passes no `meta_learner`; law `s6` keeps the default `family="gaussian"` (`_atmle_laws.py:121,374-386`) |
| `CONFIGURATION["learners"]` still says "NNLS for the outcome" (`adaptive_tmle_selective.py:100-108`) | confirmed |
| `ACCEPTED_BY_EXCEPTION` keyed to run 2's replicates hash (`red_cells.py:180-196`) | confirmed (179-197) |
| A/B replay procedure (`architecture-invariants.md:62-75`), `--same-source` for A/A | confirmed (`replay_committed.py:386-390,437`) |
| `methods-learners.md:270-277` shows `random_state=3` on a custom library | confirmed |
| declared command and 364 core-hours (`tests/canonical/adaptive_tmle_selective/README.md:11,20`) | confirmed |
| SAGA under two global seeds differs on a compact draw at `max_iter=50` (test 1 premise) | confirmed, probe t1.py below |
| "the 41 call sites" of `resolve_learner` | approximately: 43 call lines, two of which (`ctmle.py:2576,2633`) pass no seed (nit 2) |

Probe t1.py (n = 400, three features, `LogisticRegressionCV(solver="saga", penalty="l1")`):

```text
max_iter 50 scaled False diff global1 vs 2: 7.762478347606017e-05 seeded diff: 0.0
max_iter 50 scaled True diff global1 vs 2: 8.51549340723512e-05 seeded diff: 0.0
max_iter 2000 scaled False diff global1 vs 2: 7.762478347606017e-05 seeded diff: 0.0
max_iter 2000 scaled True diff global1 vs 2: 8.51549340723512e-05 seeded diff: 0.0
KFold has get_params: False
['estimator__m__random_state']
```

So test 1's witness is about 8e-5, far above its 1e-8 floor. Splitters such as `KFold` have no
`get_params`, so `get_params(deep=True)` never reaches a `cv=KFold(shuffle=False)` object, and the
"KFold raises on a seed with `shuffle=False`" counterexample cannot arise.

## Check 2: is the cause complete?

No finding against the cause for the selective study. I checked the rest of the A-TMLE path:

- Working-model selection uses the package's own active-set lasso (`atmle.py:192`, `:343`), which
  is deterministic. Its inner folds come from `stratified_partition` with seeds drawn from
  `np.random.default_rng(random_state)` (`atmle.py:1855`, `:1889-1896`).
- Per-fit native threads are capped at 1 by `thread_limit` in `fit_learner` (`_threads.py:127`
  `_LIMIT = 1`; `_fitting.py` wraps every fit), so HGB results do not depend on the thread count.
- `SuperLearner._cross_validate` writes results by index, so joblib completion order does not
  matter. `set(kept_names)` (`super_learner.py:391`) is used only for membership.
- The study's HGB has `random_state=None`, but with `early_stopping=False`, n = 3,200 and
  `max_features=1.0` it draws nothing that changes the output. The planner's probe found the cell
  bit-identical once every unset seed was set.

On its own, one `s6_cv` fit on one replicate is not enough evidence: it does not cover `s6_pooled`,
the K6 controls or `fit_point`. The planned A/A replay covers all 40 rows of both cells at 20
replicates, and the Fix-5 A/B shows that check can fail. With the A/A in place the evidence is
enough, subject to minor 5.

## Findings

### 1. major: the longitudinal replay audit and its refusal contract change, and the plan misses them

Evidence:

- The LTMLE draw resolves its outcome and pseudo learners through `resolve_learner(...,
  random_state=learner_seed)` (`longitudinal/estimator.py:5572-5577`), then hands the resolved
  templates to `_replay_recipe` (`:5599`). `_replay_random_state_omissions`
  (`:1298-1336`) refuses any template whose `random_state` is `None`.
- `tests/unit/test_refusal_paths.py:631-655` fits LTMLE with a bare
  `RandomForestRegressor(n_estimators=2)` and `random_state=7`, then asserts the
  `longitudinal_replay_random_state_unseeded` refusal. Under ship item 2 the resolved template
  carries `random_state=7`, so the refusal disappears and this test fails. The existing
  `test_seeded_stochastic_templates_are_accepted_and_replay_exactly`
  (`test_longitudinal_truncation_refit.py:1037`) shows a forest with an integer seed is accepted.
- Under ship item 1 the opposite error appears. `SuperLearner(library=[RF(random_state=None)],
  random_state=7)` becomes deterministic, because the ensemble seeds its member at fit. But the
  audit reads the unfitted template, still finds `None`, and keeps refusing
  (`test_longitudinal_truncation_refit.py:1077-1116` asserts that refusal). A public
  `replayability(result).unreconstructible` would then report something false.
- The docs state the old rule. `docs/technical-reference/scope-and-refusals.md:552-566,571` says
  "a declared `random_state=None` is refused" and gives the `LogisticRegression()` row.
  `docs/technical-reference/longitudinal-tmle.md:2056` says the learners take the draw's seed "so a
  Super Learner's inner folds draw again". The `RANDOM_STATE_UNSEEDED` sentence in
  `assessment.py:1936-1939` describes the old rule too.

Remediation: add to section 3 that `_replay_random_state_omissions` treats a `None` seed as
seeded when an enclosing `SuperLearner` has an integer `random_state`. A `None` seed under a
`SuperLearner(random_state=None)`, and a bare `None` that `resolve_learner` did not reach, stay
refused. Rewrite the two longitudinal tests:

- the bare-forest refusal moves to an LTMLE fit with `random_state=None`, or to a direct
  `_replay_recipe` call;
- the nested-SL test asserts acceptance and an exact replay;
- each test keeps a nonzero witness: a `SuperLearner(random_state=None)` with an unseeded member
  is still refused.

Add `scope-and-refusals.md` (the rule paragraph, the table and the code row),
`longitudinal-tmle.md:2056`, `assessment.py:1936` and `test_refusal_paths.py` to sections 3, 4
and 6. Run `tests/unit/test_refusal_paths.py`, `tests/unit/test_longitudinal_truncation_refit.py`
and `tests/unit/summary_fixtures` users as targeted checks.

### 2. major: the sizing claim names the wrong cell, and the 100-replicate proxy cannot test it

Evidence:

- The pilot is `SELECTIVE_PILOT_COVERED = {"s6_cv": 1159, "s6_pooled": 1126}` of 1,200
  (`test_adaptive_tmle_trial_design.py:616-617`). That is 0.966 for `s6_cv` and 0.938 for
  `s6_pooled`, so the binding cell is `s6_pooled`, not `s6_cv`. Run 2 read both at 0.937
  (`reported.csv`: `psi_coverage` 0.93667 and 0.93708).
- Probe t2.py, `sizing.primary_replicates(MARGINS, {...}, 1200, implementations=1)`:

  ```text
  cv 0.9658 pooled 0.9383 -> R 2400
  cv 0.9658 pooled 0.9333 -> R 2400
  cv 0.9658 pooled 0.9250 -> R 4800
  cv 0.9333 pooled 0.9383 -> R 2400
  cv 0.9250 pooled 0.9383 -> R 4800
  ```

  Probe t3.py with run 2's own counts at 2,400: `0.93667 0.93708 -> 2400`,
  `0.92917 0.93708 -> 2800`. The count leaves its floor once either cell falls below about 0.93.
  That is 0.005 under the `s6_pooled` pilot and 0.007 under run 2.
- A 100-replicate unpaired coverage estimate has binomial SE sqrt(0.937 x 0.063 / 100) = 0.024.
  It cannot tell 0.937 from 0.925. The plan also declares no decision rule for the proxy, so it
  passes almost whatever happens.
- The `cc_ls` change is not tolerance-level: it changes the outcome ensemble's weights. "Cannot
  move the count" therefore needs measuring, not asserting.

Remediation:

1. Correct the claim to "the count stays at 2,400 while each cell's pilot-equivalent coverage stays
   at or above about 0.933".
2. Replace the proxy with a paired check that has a declared rule. Fit the first 100 replicates
   of each cell at the branch, on the declared seeds. Pair each with run 2's committed row for the
   same replicate in `replicates.parquet`. Take D, the largest absolute shift of either interval
   endpoint.
3. Over all 2,400 run-2 replicates of each cell, count the intervals that have an endpoint within
   D of that replicate's truth. Only those can flip.
4. Declare beforehand: if that count is at most 0.004 x 2,400 per cell, so coverage stays at or
   above 0.933, the count stands. Otherwise re-size from the run-2 counts before the declaration.

The check costs the same 15 core-hours or less, and it measures the claim.

### 3. major: the direct-fit audit list is incomplete, so the planned invariant would be false

Evidence: `grep -rn "fit_learner(\|clone_learner(\|clone(" src/cleverly` also finds these sites
that take a user object and are not on the plan's list:

- `estimators/_working_basis.py:423` runs `clone(basis).fit(covariates)` on the user's
  `working_basis` with the A-TMLE seed in scope. A stochastic basis such as `RBFSampler()` or
  `Nystroem()` with `random_state=None` leaves a seeded A-TMLE fit non-deterministic, which is the
  method this row is about.
- `interventions/tuning.py:468-470` runs `clone(tuner.learner)` then `.fit(...)`. It bypasses
  `clone_learner` and `fit_learner`, and no seed is in scope.
- `longitudinal/estimator.py:1368,9009-9010` are replay clones, which come from `resolve_learner`
  upstream.
- `estimators/iptw.py:483` comes from the `resolve_learner` at `:1353`.
- `estimators/atmle.py:1555` receives resolved learners.
- `interventions/_rule_learners.py:427,445` come after the `resolve_learner` at `:425`.

The new `architecture-invariants.md` section, "A seeded fit is a function of its data and seed",
would be false at the first two sites.

Remediation: list every site above in section 1. State the audit's search rule:
`fit_learner(`, `clone_learner(`, `clone(` and `.fit(` on any object a user can supply. Apply
`seed_unset(basis, seed)` at `_working_basis.py:423` (or its caller in `atmle.py`), with a unit
witness that uses `RBFSampler()` as the basis. Record `tuning.py` as having no seed in scope. Word
the invariant so it names any recorded exception. Leaving the audit to implementation time is
acceptable once the list and search rule are in the plan.

### 4. minor: test 2's opt-out half passes whatever the candidates do

Evidence: under `random_state=None`, `make_folds` draws a fresh seed from OS entropy
(`crossfit.py:1251`, `_fresh_seed()`). The two fits then differ through their fold splits even if
the implementation wrongly seeded the candidates.

Remediation: use a one-candidate library. With one candidate the weight is 1
(`super_learner.py`, `z.shape[1] == 1`) and predictions come from the full-data refit alone, so
folds cannot cause a difference. Alternatively, assert `fitted_learners_[k]` keeps
`random_state is None`.

### 5. minor: the A/A replay cannot see job-count dependence, and Q1 overstates "replayable for good"

Evidence: the A/A runs both sides at `--jobs 4`. The regeneration runs at 16 jobs locally, and
later replays run at 4 in the cloud. `architecture-invariants.md:68-69` says committed rows "drift
across platforms in the last bits".

Remediation: run the A/A sides at different job counts, for example `--jobs 4` and `--jobs 2`.
Reword Q1 to "replayable bit for bit on one platform, and within last-bit platform drift
elsewhere".

### 6. minor: section 2 understates the move

Evidence: the plan says the change "is of the order of the solver tolerance". The Fix-5 A/B
measured a maximum of 0.007 in the estimate, against a median of 2e-5 (`progress.md`, first
entry). That is about 0.05 SD: the SD is about 0.145, since `red_cells.py:189` puts 0.0290 at
0.20 SD. A tail 350 times the median fits discrete flips, either the CV-chosen `C` of
`LogisticRegressionCV` or the ensemble weights, rather than tolerance noise.

Remediation: state the median and the maximum, and name the discrete-selection mechanism. The
conclusion stands: no estimand change, and each ordering is a valid fit.

### 7. minor: `seed_unset` assumes `set_params`, which `clone` does not require

Evidence: `sklearn.base.clone` rebuilds an object from `get_params(deep=False)` through its
constructor and never calls `set_params`. `_validate_learner` (`library.py:107-121`) requires only
`fit` and `predict` or `predict_proba`. A custom learner with `get_params` but no `set_params` and
an unset `random_state` works today. Under the plan it would raise `AttributeError`.

Remediation: in `seed_unset`, rebuild the top-level case as
`type(est)(**{**est.get_params(deep=False), "random_state": seed})`, or raise
`MethodConfigurationError` naming the learner. Add a one-line test.

### 8. minor: the red-cell reading omits the green outcome

Evidence: the ledger ratchet "fails when the cell turns green or the study is rerun"
(`red_cells.py:177-178`). With `cc_ls` the `s6_cv` bias leg (0.0290 against a margin of 0.0355)
could turn green.

Remediation: declare that a green `s6_cv` removes the `ACCEPTED_BY_EXCEPTION` entry, which is
also a shared-registry edit under Eric's OK. Also declare that a red bias leg failing the
diagnosis thresholds goes to step-9 diagnosis.

### 9. nit: test 7's mutation control must patch the name where it is used

If `super_learner.py` imports `seed_unset` by name, monkeypatching `_fitting.seed_unset` leaves
both call sites unchanged and the control fails for the wrong reason. Patch
`cleverly.learners.super_learner.seed_unset`, or call it as `_fitting.seed_unset`.

### 10. nit: call-site count

"41 call sites": grep finds 43 `resolve_learner(` calls. `ctmle.py:2576,2633` pass no seed and do
not change.

## Check 3: the design (no finding beyond 1 and 7)

- **One seed for every candidate.** This matches `default_library(task, random_state=s)`, so an
  explicit library built from it fits as the default does. The Super Learner oracle result needs
  no independence between candidates. Fixing only the study would leave the documented
  "for reproducibility" false for every user, so the library fix is right.
- **`resolve_learner` on bare learners** is sound and coherent with the repeat semantics: "the seed
  of the draw" then reaches every learner, not only a Super Learner. It is in scope once finding 1
  is folded in.
- **The replay argument** (a study moved by the change already differed run to run) holds for
  scikit-learn, where `None` always means numpy's global `RandomState`. Every worker's global RNG
  starts from entropy, and nothing seeds it.
- **Counterexamples searched.** In this repo: no cleverly learner has a `random_state` whose `None`
  means something special (`grep "self.random_state = random_state" src` finds only
  `SuperLearner` and estimators). Splitters are unreachable (probe). No registered study uses
  XGBoost, LightGBM or CatBoost (none installed; `grep -rn --include=*.py -i "xgboost\|lightgbm\|catboost" src tests`
  finds only comments in `_threads.py` and `phases.py`).
- **Not verified here.** From those libraries' documentation, which I did not read first-hand
  here: in their scikit-learn wrappers `random_state=None` means a fixed default seed. For a
  user's ensemble the change then swaps one deterministic seed for another. It is still
  deterministic and not a defect, but the docs sentence should say "candidates with no seed of
  their own", not "unseeded candidates".

## Check 6: studies

- The regeneration reasoning and the #605 claim are confirmed.
- The proxy needs a measurable rule (finding 2) and the red-cell reading needs its green case
  (finding 8).
- The A/B base-vs-branch gate is informative: the Fix-5 A/B found the other 131 studies
  bit-identical at 20 replicates, so any other move would show at `--rtol 0`.

## Check 7: docs

The plan's page list is incomplete. Add `docs/technical-reference/scope-and-refusals.md:552-571`
and `docs/technical-reference/longitudinal-tmle.md:2056` (finding 1). The grep found no other
statement that the change makes false: `example-notebooks.md:212` and `results-assessment.md:870`
stay true.

## Open questions

- **Q1. Regenerate?** Yes. The artifacts describe neither main's code (`cc_ls`) nor a run anyone
  can reproduce. Queue it only after finding 2's paired check.
- **Q2. Code first?** Yes, with Eric's OK. The fast tier recomputes verdicts from the committed
  artifacts, and the ledger ratchet is keyed to the unchanged hash, so nothing goes red. Put the
  README note that the artifacts predate seeding and `cc_ls` in the code PR, not the follow-up.
- **Q3. Bare learners in `resolve_learner`?** Yes, but only together with finding 1. Without it
  the change breaks `test_refusal_paths.py` and leaves the replay audit and its docs wrong.
