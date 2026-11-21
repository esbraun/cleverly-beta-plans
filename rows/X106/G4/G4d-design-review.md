# X106 G4d design review: refit memo for `truncation_curve()` on DR-TMLE

Reviewer: independent Opus subagent, 2026-11-20. Plan reviewed: `G4d-comparison-plan.md` rev 1.
Code: cleverly-tmle main `974da72d`, `.venv` with Python 3.13.14, scikit-learn 1.9.1, numpy 2.5.4,
scipy 1.18.1, joblib 1.6.0. Experiments ran in the reviewer's scratchpad against the installed
venv. No repo file was edited.

## Verdict: REVISE

The idea is sound. A pure learner refitted on identical bytes returns an identical model, and a
prototype memo gave a bitwise-identical frame at 100k. The plan is not ready for three reasons.
First, one admitted class family is not pure: `Lasso` and `ElasticNet` draw from NumPy's global
generator on every fit (blocker 1). Second, the key misses inputs that change the fitted bits.
Third, a prototype of exactly this memo measured a 100k wall ratio of **1.147**, below the plan's
1.25 acceptance threshold. Under plan 2.2 that pilot result is a REVISE, so the plan has to
re-derive its expected gain (or change design) before any run.

Counts: 1 blocker, 5 major, 9 minor, 5 nits.

## Findings

### 1. Blocker: `Lasso` and `ElasticNet` with `selection="cyclic"` consume the global NumPy generator

The plan admits them as pure because only `selection="random"` uses `random_state`. In 1.9.1 the
coordinate-descent kernels always draw one seed:
`.venv/lib/python3.13/site-packages/sklearn/linear_model/_cd_fast.pyx:374` (also 748, 1161, 1512),
`cdef uint32_t rand_r_state_seed = rng.randint(0, RAND_R_MAX)`, where `rng =
check_random_state(random_state)` (`_coordinate_descent.py:757`). With `random_state=None` that is
`np.random.mtrand._rand`. The fit's *output* does not depend on the draw, but a memo hit skips it,
so the global generator's state after the curve differs from the baseline. Every later global draw
in the process then differs. G4c named exactly this hazard ("an unseeded stochastic learner
admitted by mistake would also change its global random-number consumption").

Experiment (full state compared, `(key, pos, has_gauss, cached)`):

| learner | global RNG moved by one fit |
| --- | --- |
| `Lasso(0.01)`, `ElasticNet(0.01)`, with and without weights | **yes** |
| `Lasso(0.01, random_state=0)`, `ElasticNet(..., random_state=RandomState(1))` | no |
| `LinearRegression`, `Ridge` (auto, cholesky, svd, lsqr, positive), `QuantileRegressor` (highs, highs-ds, highs-ipm), `LogisticRegression` (lbfgs, newton-cg, newton-cholesky), the listed `Pipeline` steps | no |

(A check that compares only `get_state()[1]` misses this: one `randint` advances `pos` and leaves
the key array unchanged until 624 draws are used. The witness has to compare the whole state.)

Fix: remove `Lasso` and `ElasticNet` from G4d. If they are wanted later, admit them only with an
integer `random_state` (verified: no global draw). Then add the witness below to every admitted
class, not only to the refused ones: the global NumPy state and `random.getstate()` after the curve
equal the disabled run's.

### 2. Major: the acceptance threshold will not be met; the expected ratio was derived from the wrong quantity

The plan expects about 1.5 because "refits are half the curve and the memo skips about three
quarters". The 13.3 s "refit" line of the G4 profile is `DRTMLE.refit` as a whole: row subsetting,
`as_target`, prediction, clipping and fold assembly, all of which a memo hit still runs. The memo
skips only `clone` and `model.fit`, and it adds a digest of `x`, `y` and the weights on every call.

Measurements on G4's fixture (threads 1, calling `sensitivity.positivity.truncation_curve` directly,
because the facade's assessment cache answers a repeated call in 0 s):

| n | curve | `fit_learner` calls / distinct keys | time in `fit_learner` | of it, distinct keys | key cost (BLAKE2b + params) |
| --- | ---: | --- | ---: | ---: | ---: |
| 10k | 9.2 s | 1,920 / 480 | 4.27 s | 1.12 s | 0.59 s |
| 100k | 29.9 s (instrumented) | 960 / 240 | 7.83 s | 2.10 s | 2.11 s |

A prototype memo, monkeypatched over every module's `fit_learner` (key: qualname, typed params,
dtype, shape, strides, BLAKE2b of `x`, `y`, `w`, `groups`, flags), gave at 100k **baseline 28.54 s,
memo 24.89 s, ratio 1.147, frame bitwise equal** (one pair, memo first). Hashing alone costs about
2.1 s of the 5.7 s gross saving. hashlib has no fast digest here (BLAKE2b 0.9 GB/s, SHA-256
1.2 GB/s, no xxhash), so a different hash function will not close the gap.

The call structure also points at a better design. At 100k, 960 / 240 is exactly 4, that is, 2 of
the 8 bound pairs carry all distinct fits. At 5k, 7 of 8 rows of the curve are bitwise identical:
every canned bound below 0.2 clips nothing. The duplication sits at the **bound** level, not the
fit level. One digest per bound of the arrays that `retarget` reads from the pair (the truncated
mechanisms, and on the missing-outcome construction the bounded `gamma` arrays) could skip the
whole alternation for duplicate bounds, about 6/8 of the curve on this fixture rather than 1/8.
It would also need no learner allow-list. Its proof obligation is different: show that
`retarget` reads the pair only through those arrays (support labels, recorded bounds and
`missing_refit` targets have to be audited).

Fix: before any run, (a) re-derive the expected ratio from `fit_learner` time minus key cost (about
1.1 to 1.2 at 100k), and either lower the threshold with that reasoning written down before runs
(plan 2.2 lets a part set its threshold, not loosen silently) or drop the acceptance claim to
descriptive; or (b) assess the bound-level reuse as the G4d design, or record it under "Considered
and not done" with these numbers. Either way, add the 1.147 prototype to the plan as the pilot
expectation.

### 3. Major: the key ignores memory layout, and layout changes the fitted bits

The plan keys `x` on "dtype, shape and a BLAKE2b digest of the C-contiguous bytes". An F-ordered
array and its C-ordered copy have the same key, but scikit-learn fits them through different BLAS
or LAPACK paths. Experiment, 20 random problems at n = 5,000, predictions compared bitwise:

| learner | C vs F differ | C vs strided view differ |
| --- | ---: | ---: |
| `LinearRegression` (weighted) | 19/20 | 0/20 |
| `Ridge(1.0)` | 20/20 | 0/20 |
| `Pipeline(StandardScaler, SplineTransformer, LinearRegression)` | 20/20 | 0/20 |
| `Lasso`, `LogisticRegression` lbfgs / newton-cg | 0/20 | 0/20 |

Today every scoped call reaches `fit_learner` with a fresh fancy-indexed, C-ordered `x`
(`_nuisance.py:1419` `design[rows]`, `super_learner.py:510` `x[train]`), so the gap is not reached
on main. The key is the plan's safety argument, though, and no listed witness would catch it.

Fix: put `x.strides` (or at least `flags.c_contiguous`, `flags.f_contiguous`) in the key for `x`,
`y` and the weights. Add a witness that a C-ordered and an F-ordered copy of one `x` both miss,
and a mutation control (a key without layout) that fails it with `LinearRegression`.

### 4. Major: the key misses state that `clone` carries and global configuration that the fit reads

- **Non-parameter state that `clone` copies.** `sklearn.base.clone` keeps `_sklearn_output_config`
  (set by `set_output`) and `_metadata_request` (set by `set_fit_request`). Verified:
  `clone(StandardScaler().set_output(transform="pandas"))._sklearn_output_config ==
  {"transform": "pandas"}`. A pipeline whose scaler outputs pandas fits its final step on a frame,
  so the fitted model differs (`feature_names_in_ == ['x0', 'x1']`). Two learners with equal
  `get_params` but different output config would share a key.
- **scikit-learn's global configuration** (`sklearn.get_config()`: `transform_output`,
  `enable_metadata_routing`, `assume_finite`, `array_api_dispatch`, `skip_parameter_validation`).
  It is thread-local and cannot change inside one synchronous call from the same thread, so this
  is defence in depth. It costs one sorted tuple per call.
- **The thread limit.** Verified at n = 200,000: `Ridge(solver="svd")` and `LogisticRegression()`
  coefficients differ bitwise between 1 and 4 BLAS threads (`LinearRegression` did not). The memo
  serves only the opening thread under one `thread_limit()` value
  (`learners/_threads.py:351`), so a collision needs `set_thread_limit` called from another thread
  mid-call. Still, put `get_thread_limit()` in the key.
- **Parameter encoding.** "`repr` for floats" leaves other values unspecified. Equality-based keys
  would merge `1`, `1.0` and `True`, and scikit-learn's estimator `repr` is truncated
  (`N_CHAR_MAX`), so nested steps must not be keyed by `repr`.

Fix: key every primitive as `(type(v).__qualname__, repr(v))`. Key each nested estimator by
qualname plus its own params recursively, excluding the object-valued entries `get_params(deep=True)`
returns (`steps`, step objects). Refuse the memo when any admitted object has
`_sklearn_output_config` or a non-default `_metadata_request`, or put both in the key. Add
`sklearn.get_config()` items and `get_thread_limit()` to the key.

### 5. Major: allow-listed fits nested inside a refused learner are memoized, which contradicts the refusal witness and the "not allow-listed" cell

`SuperLearner` fits its candidates through `fit_learner` (`learners/super_learner.py:399` for
`fitted_learners_`, `:508` for the cross-validated fits). Inside the scope, a `SuperLearner` of two
linear candidates is itself refused, but each `LinearRegression` candidate fit is looked up and
can hit. Three consequences follow:

- the witness "a `SuperLearner` [is] fitted every time (call count equals the disabled count)"
  fails if it counts `model.fit` calls, or passes vacuously if it counts only the outer call;
- the nonregression cell "shows the refused path costs nothing" in fact measures a partly
  memoized path;
- `fitted_learners_` of different `SuperLearner` fits then hold the **same** candidate objects.
  That is harmless today, because only `diagnostics_` leaves the fold workers (`reduced.py:1138`,
  `:1288`, `_nuisance.py:1300`). The plan does not state or test that.

Fix: decide and write it down. The simpler rule is that the memo is suspended while a non-admitted
learner fits (set the `ContextVar` to `None` around `model.fit` on the refuse path, restore it after),
so "refused" means today's path at every depth. The alternative keeps nested memoization: say so,
make the witness count inner fits, and add a witness that no object served by the memo is
reachable from the returned frame or result.

### 6. Major: the warning design is underspecified and its witness is vacuous

- **Vacuous witness.** "A learner that warns on fit" has to be a custom class, and the allow-list
  admits exact scikit-learn types only, so that learner is never memoized and the witness passes
  with or without replay. CLAUDE.md requires a nonzero witness. Use an admitted learner that warns:
  `LogisticRegression(max_iter=1)` raises `ConvergenceWarning`. Assert that the baseline list is
  not empty, as G4b does.
- **Package records are unreachable.** No admitted class calls `cleverly._warnings.warn` inside
  `fit`. The only package warning in `fit_learner` (unweighted fit, `_fitting.py:258`) is outside
  `model.fit`. Either drop the record capture or test it with a patched admitted learner. Do not
  claim it on the strength of a test that cannot fail.
- **The miss path.** `catch_warnings(record=True)` swallows the warnings of a miss as well. The
  plan says only that a *hit* replays. It must say that a miss replays its captured list the same
  way, immediately, and that a miss stores nothing when the fit or the replay raises (a caller's
  `"error"` filter). Add a mutation control for the miss path.
- **The contract.** Copy G4b's contract (`marginal.py:1157-1185`) explicitly: `simplefilter("always")`
  inside the capture, `registry=None`, `module=` from `_module_of`, the `"once"` difference
  declared, and witnesses for `"error"` and `"ignore"` as well as `"always"`, `"default"` and
  `"module"`. The argument that "the registry is reset between fits" also holds between hits only
  because every `predict` goes through `check_array`'s `catch_warnings`
  (`sklearn/utils/validation.py:1020`). State that dependency.
- **Thread safety.** G4b refused to call `catch_warnings` outside a worker process ("swaps
  process-wide state, so it is safe only where nothing else runs at the same time",
  `marginal.py:1134`). G4d calls it in the caller's process on every miss. With n_jobs=1 and the
  package's own code nothing runs concurrently, but a user who runs a curve while their own threads
  raise warnings would have those warnings captured, attributed to this fit, stored and replayed on
  later hits. Declare this as a condition, or capture only when no other non-daemon Python thread is
  alive. Python 3.14's context-aware warnings remove the problem; note that for later.

### 7. Minor: admitted parameters that make a fit impure or mutate its inputs

- `copy_X=False` (`LinearRegression`, `Ridge`) and `copy=False` (`StandardScaler`, `MinMaxScaler`)
  write into the caller's `x` (verified: `LinearRegression(copy_X=False)` with and without weights,
  `Ridge(copy_X=False)`, `Pipeline(StandardScaler(copy=False), ...)` all mutate `x`). A hit does not.
  This is unobservable today because scoped inputs are temporaries, but it breaks "pure".
- `warm_start=True` with `fit_learner(..., copy=False)` reads the previous `coef_` (verified: a
  second fit of the same object differs). With `copy=False` the caller also expects the object it
  passed to come back fitted, and a hit returns a different object.
- `verbose` (LogisticRegression, Pipeline) prints on a miss and not on a hit. `Pipeline(memory=...)`
  reads a disk cache. `n_jobs` other than `None` or 1 opens joblib inside scikit-learn.

Fix: bypass the memo when `copy=False`. Refuse `copy_X=False`, `copy=False`, `warm_start=True`,
truthy `verbose`, `memory is not None` and `n_jobs not in (None, 1)`.

### 8. Minor: inputs the digest cannot represent

The plan does not restrict the input types. A `DataFrame` carries column names into
`feature_names_in_`. A sparse matrix changes the solver (`Ridge` "auto" goes to `sparse_cg` or
`sag`, `_ridge.py:935-956`). An object array's bytes are pointers. Fix: memoize only when `x`, `y`,
the weights and `groups` are exactly `np.ndarray` (not a subclass) of a numeric or bool dtype.
Refuse otherwise.

### 9. Minor: each admitted class needs its own purity witness, or should be dropped

The plan defers extensions to "a later decision with its own witnesses", but several admitted
classes have none: `QuantileRegressor` (HiGHS), `PolynomialFeatures`, `SplineTransformer` and
`FunctionTransformer`. None can be a reduced learner on the curve's fixture. Fix: trim the list to
what the scope plausibly uses, or add a parametrized fast witness per admitted class and solver.
It refits twice in one process and checks: bitwise equal predictions, unchanged global NumPy and
`random` states (full state, see 1), and unchanged inputs.

### 10. Minor: the witnesses cover one call site

On G4's fixture every scoped call comes from `_slab_column` (`reduced.py:1273`; trace at 2k:
1,200 of 1,200). `_foldwise_column` (`reduced.py:1136`) and `cross_fit_companion`
(`_nuisance.py:1223`) are other call sites with other array construction. Fix: add
`reduced_crossfit="pooled"`, an in-sample fit (`cross_fit=False`, the single-fold path that can pass
`models=`), and a `SuperLearner` reduced learner with admitted candidates (see 5) to the bitwise
witnesses.

### 11. Minor: mutation controls to add

The listed controls miss components that vanish when the inputs happen to agree. Add:

- a key that omits `x`. The `g_r` regressions have the treatment indicator as target and the same
  weights at every step, so only `x` separates them, and this is the control most likely to bite;
- a key without layout (see 3);
- an allow-list that admits unseeded `Lasso`, which must fail the global-RNG witness (see 1);
- a miss path that does not re-emit (see 6).

The `sample_weight` control as described ("two fits share X and y but not weights") cannot arise
inside a curve, because rows differ with weights. Say it is a direct `fit_learner` unit witness.

### 12. Minor: where the lookup sits in `fit_learner`

The plan does not say. Fix: `note_learner_fit()` first, then the routing and the unweighted
`_warn` exactly as today, then the key, then the lookup, so a hit skips `clone` and `model.fit`
only. Key on the **routed** parameters (what reaches `model.fit`, after `_qualified` and the
`accepts_groups`/`supports_sample_weight` decisions, with the weights after `np.asarray(...,
dtype=float)`). That also settles `groups` and step qualification. If the key itself raises (for
example `get_params`), fall through to today's path.

### 13. Minor: rely on an owner check, not on joblib's behaviour

The plan's evidence is correct: a `ContextVar` set in the caller reads `None` in joblib 1.6
threading workers (verified, both `parallel_config(backend="threading")` and
`prefer="threads"`). It also proposes a witness that "would fail if a future joblib propagated
context". Fix: make that impossible rather than detected. The memo stores
`threading.get_ident()` at open, and `fit_learner` uses it only from that thread. Keep the witness.

### 14. Minor: scope condition and nesting

"Both closures" are `DRTMLE._reduction.refit` and `missing_refit` (`drtmle.py:1301`, `:1314`),
which the fit also calls. The scope must be opened in `truncation_curve` around the bound loop
(`positivity.py:1586-1601`), only when the estimator is a guarded `DRTMLE` with reduced sets.
The fit's own calls must stay outside it. Say what a nested `refit_memo()` does: the simplest rule
is a fresh memo restored on exit.

### 15. Minor: memory bound evidence

The O(p) argument holds for the admitted classes: none keeps a reference to `x`. At 100k the
prototype held 240 entries. Fix: measure the retained bytes at two n (for example 10k and 100k) in
the witness and assert they do not grow with n. That catches a future admitted class that stores
its training data, which a single 64 MiB cap at one n would hide.

### 16. Nit: ladder

Plan 2.2's ladder includes 1m "where safe". G4d runs 300k descriptive and says nothing about 1m.
State why it is omitted.

### 17. Nit: work guard wording

"At most a stated count below the disabled count" reads backwards. State it as "memo fit count
<= disabled count - k" with k fixed in the test, or as the exact expected count.

### 18. Nit: the 5k fit count

The plan says "calls to `model.fit`". The reviewer's 2,190 counted `fit_learner` calls. Count the
same thing in both arms, and report distinct keys beside it.

### 19. Nit: `note_learner_fit` on a hit

This is correct (the mark is a set, `utils/random.py:31-35`). Note in the plan that it also keeps
`_cache_eviction_rule` and the determinism marks unchanged, because the memo does not alter what
the assessment cache sees.

### 20. Nit: study statement

"No study calls `truncation_curve()` with the memo off" reads as if the memo were optional. Say:
no study output can move, because the frame is bitwise, so none is regenerated.

## What holds

- `fit_learner` is the single choke point for the scoped fits. Returned models are only predicted
  from and read for `diagnostics_` on the scoped paths (`reduced.py:1136-1138`, `:1273-1288`,
  `_nuisance.py:1292-1300`), and no scoped path calls `fit_learner(copy=False)` (the only callers
  are in `longitudinal/gformula.py:926`, `:954`).
- The marks are flags, so a hit that calls `note_learner_fit()` leaves the assessment cache's view
  unchanged.
- The admitted classes other than `Lasso` and `ElasticNet` do not touch the global NumPy or Python
  generators at 1.9.1, and refit bitwise in one process.
- Process workers and joblib threading workers do not see the memo. Fits sent to them run as today.
- The prototype memo kept the 100k frame bitwise, and its retained models are small (O(p)).
