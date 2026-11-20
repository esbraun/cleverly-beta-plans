# X106 part G4d comparison plan: cache refits of known-pure learners

**Withdrawn 2026-11-20 16:13Z by Eric's decision ("Drop G4d and record why").** The design review
([G4d-design-review.md](G4d-design-review.md), REVISE: 1 blocker, 5 major) built a prototype of
this memo and measured a 100k `truncation_curve()` ratio of 1.147 (28.54 s to 24.89 s, frame
bitwise), below the 1.25 acceptance bar. A skipped refit saves only `clone` and `model.fit`, about
7.8 s of the curve, and hashing the inputs costs about 2.1 s. The allow-list was also not pure as
written: `Lasso` and `ElasticNet` with `selection="cyclic"` draw once from NumPy's global generator
on every fit, so a memo hit would move every later global draw. The larger saving, reusing whole
bounds that clip no unit (about 6/8 of the curve on this fixture), stays declined for G4's reason: it
needs a clip certificate across the 55 sites that read the bounds. No code was written. The plan
below is kept as the record.

Rev 1, 2026-11-20. Opened by Eric's answer to G4's open question (2026-11-20 15:44Z, "Yes, plan
it as G4d"). Owner: cloud thread "Profile slow sensitivity and truncation paths". Design review
and implementation review: Opus medium subagents, independent of the implementer's context.
Procedure, harness and counting rules: G4's comparison plan (`G4/comparison-plan.md`) and part A's,
unchanged except where this plan says otherwise. Mode: **E, bitwise**.

## Why

`truncation_curve()` on a guarded DR-TMLE fit reruns the whole targeting alternation once per bound
pair, refitting the reduced regressions each time. At 100k on G4's fixture the curve takes 26.8 s
beside a 4.2 s fit, 13.3 s of it in refits. At 5k the reviewer counted 2,190 `fit_learner` calls
for 562 distinct (learner, X, y, weights) problems: a bound that clips no unit feeds the alternation
the same inputs as another such bound, so the same regression is fitted again on the same bytes
(G4 comparison plan, "G4c").

G4 declined to memoize because the package does not treat a refit as a pure function of its inputs
(`assessment.py` `_cache_eviction_rule`: "a learner's nested splitter or a user callback can read
global state"). Eric accepted an allow-list: a fit is memoized only for learners whose `fit` is a
pure function of their parameters and inputs, which the code checks.

## What changes

1. **A scoped memo** in `learners/_fitting.py`. A context manager `refit_memo()` installs a memo
   in a `ContextVar`. Inside it, `fit_learner` looks up a key before fitting and stores the fitted
   model after. Outside it, `fit_learner` is unchanged: no hashing and no lookup. The only caller
   that opens the scope is `truncation_curve()`'s DR-TMLE path (both closures: the ordinary
   reduced-bound closure and the missing-outcome construction). The memo is dropped when the call
   returns, so no fitted model outlives the call.
2. **The allow-list** (`_pure_fit(learner) -> bool`), exact types only (`type(x) is C`, so a
   subclass that overrides `fit` is refused):
   - `LinearRegression`, `Ridge` with `solver` in {"auto", "cholesky", "svd", "lsqr"} (no "sag",
     "saga", "sparse_cg" iterative variants that can read `random_state`), `QuantileRegressor`
     with `solver="highs"` (or its HiGHS variants);
   - `LogisticRegression` with `solver` in {"lbfgs", "newton-cg", "newton-cholesky"};
   - `Lasso` and `ElasticNet` with `selection="cyclic"`;
   - a `Pipeline` whose every step is allow-listed or one of `StandardScaler`, `MinMaxScaler`,
     `PolynomialFeatures`, `SplineTransformer`, `FunctionTransformer` with `func=None`;
   - nothing else. `SuperLearner`, search wrappers, tree ensembles (seeded or not), user classes
     and anything with a callable parameter take today's path. A seeded stochastic learner is
     pure given its seed, but its fit may read state the key does not see (a nested splitter),
     so it stays out in G4d. Extending the list is a later decision with its own witnesses.
   Every parameter of an admitted learner must be a primitive (None, bool, int, float, str, or a
   tuple of those) or itself an admitted step; anything else refuses the memo for that fit.
3. **The key**: the learner's class qualname and `get_params(deep=True)` items (sorted, `repr`
   for floats, which round-trips); for each of `x`, `y`, `sample_weight` and `groups`, the
   dtype, shape and a BLAKE2b digest of the C-contiguous bytes (`None` as its own token); and the
   `copy`, `warn_unweighted` flags. A key mismatch on any of these fits afresh.
4. **What a hit returns**: the same fitted model object. Callers only predict from it and read
   `diagnostics_`. The memo also stores the warnings and the package's records the original fit
   raised (`warnings.catch_warnings(record=True)` around `model.fit` only when the memo is
   active, plus `run_recorded`-style records), and a hit replays them through
   `warnings.warn_explicit` and `merge`, so the caller sees what the baseline shows (the G4b
   replay rule, including the `module=` name). `note_learner_fit()` is called on a hit too: the
   mark is a set flag, not a count, so behaviour that reads it is unchanged.
5. **Processes and threads**: the memo lives in a `ContextVar` of the thread that opened the
   scope. joblib 1.6 does not copy context into its threading workers (checked: a value set in the
   caller reads `None` in every worker), and process workers do not share memory, so a fit that
   `map_parallel` sends to a worker sees no memo and fits as today. The memo therefore saves work
   on the serial path (`n_jobs=1`, the default, and every fit the opening thread makes itself)
   and nothing in workers. Results are bitwise in every case; only the saving differs. Forcing the
   curve's folds serial under the memo would change the parallel cost model and is not done.

Not changed: which bounds the curve evaluates, the alternation, any clip, any learner, the fit
itself, `planned_fits` (an upper bound that stays valid), and every other refit path.

## Memory bound

The memo holds one fitted model per distinct key plus its recorded warnings, for the length of one
`truncation_curve()` call. For the allow-listed learners a fitted model is O(p) to O(p^2) floats
(coefficients, a scaler's moments, a spline basis's knots), not O(n). Limit: the memo's retained
bytes, measured by `pickle.dumps` size summed over entries at the end of the call in a witness, at
most 64 MiB at 100k on the fixture; the incremental stage RSS of the curve at most the baseline's
plus 64 MiB. The digests are computed on the fly and not stored beyond their 32-byte keys.

## Cells (G4's harness: fresh subprocess, threads 1, alternating order, sentinels)

Fixture: G4's DR-TMLE probe fit (`DRTMLE(estimands=["ate", "ey0", "ey1"],
reduced_outcome_learner=LinearRegression(), reduced_mechanism_residual_learner=LinearRegression())`,
both guards), public `result.diagnostics.truncation_curve()` with its default bound grid.

- Acceptance: 100k, lower 95% bound of the paired wall ratio at least **1.25** (G4's profile
  puts refits at half the curve and the memo skips about three quarters of them, so about 1.5 is
  expected).
- Nonregression (allow-listed): 10k, upper bound of candidate over baseline at most 1.10
  (0.05 s floor), and plan 2.2's incremental RSS limit.
- Nonregression (not allow-listed): 10k with `reduced_outcome_learner` a `SuperLearner` of two
  linear candidates, upper bound at most 1.10 and outputs bitwise. This cell shows the refused path
  costs nothing.
- Descriptive: 300k, 1 pair; and the 5k fit count (calls to `model.fit`, by an instrumented child)
  against the reviewer's 2,190.
- Pilot of 5 pairs per cell, n from the plan 2.2 rule (at least 7, REVISE above 30).
- Budgets: 300 s at 100k, 900 s at 300k, 120 s at 10k.
- Sentinel: the code hash of `fit_learner` and of `truncation_curve` (both change).

## Witnesses (fast suite, `tests/unit/test_refit_memo.py`)

- Bitwise frame of `truncation_curve()` with the memo and with it disabled (a module flag the test
  patches), over: the ordinary closure; the missing-outcome construction; a fixture where some
  bounds clip units (so keys differ between bounds); `n_jobs` 1 and 2; weights; clusters.
- A work guard: on a small fixture the number of real `model.fit` calls under the memo is at most
  a stated count below the disabled count (a deterministic count, not a time).
- Mutation controls, each failing a bitwise witness or the guard:
  - a key that omits `sample_weight` (a fixture where two fits share X and y but not weights);
  - a key that omits `y`;
  - a key that ignores the learner's parameters (two learners differing in `alpha`);
  - an allow-list that admits subclasses (a subclass whose `fit` adds a constant).
- Refusals: an unseeded stochastic learner (a `fit` that draws from the global NumPy generator),
  a learner with a callable parameter and a `SuperLearner` are each fitted every time (call count
  equals the disabled count), and the global generator's state after the curve equals the
  disabled run's.
- Warnings: a learner that warns on fit shows the same (category, message, file, line) list and
  package records with the memo as without, under "always", "default" and "module"; mutation
  control: without the replay the lists differ.
- Scope: `fit_learner` outside `refit_memo()` never hashes (patched digest function not called);
  the memo is empty after the call returns, including when the curve raises.
- Workers: under `joblib.parallel_config(backend="threading")` and with process workers, the
  frame is bitwise against the disabled run, and a worker's fit is never served from the memo
  (a witness that would fail if a future joblib propagated context into workers without the
  memo being made thread-safe).

## Studies

None moves: the memo returns the fitted model the baseline would fit, so every output is bitwise,
and no study calls `truncation_curve()` with the memo off. No regeneration.

## Open questions

- Whether to extend the allow-list to seeded learners (forests with an integer `random_state`)
  after G4d. Not in scope; it needs a proof that their fit reads no state outside the key.
