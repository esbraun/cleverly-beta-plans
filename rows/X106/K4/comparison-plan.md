# X106 part K4 comparison plan: AdaptiveIPTW, profiled

Rev 2.1, 2026-11-15. Rev 2.1 takes review 2's nits (R2-2, R2-4). Rev 2 adopts every finding of [design review 1](design-review.md) (3 majors,
7 minors, 3 nits; numbers cited where each change lands). Owner (implementation and harness): cloud thread "Profile AdaptiveIPTW,
importance and Cox at scale". Implementation review: an Opus medium subagent of the same thread,
independent of the implementer's context. Plan: `rows/X106/plan.md` rev 3, section 3.11 (K4:
"cache terms invariant across updates", profile first). Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`.

Baseline: cleverly-tmle main `b2cc2573`, re-pinned to the branch point when the PR opens.
Candidate: branch `claude/x106-part-k4`. Evidence: `rows/X106/K4/evidence/<date>/`. Machine and
harness: as part K8's plan (part A's harness copied; isolation, sentinels, polling, guard, seeded
order).

## Profile (stage 0, done before this plan)

The assessment's targeted AdaptiveIPTW call (`estimators/probe.py` case `point_iptw`: four
standard-normal covariates, `LinearRegression` reduced outcome, `LogisticRegression` treatment,
`LinearRegression` outcome learner (the probe replaces the GLM), 3 folds, seed 20261114, `estimands=('ate',)`), cProfile at
baseline `b2cc2573`:

| n | form | fit s | where the time goes |
| ---: | --- | ---: | --- |
| 100k | targeted | 0.88 | learner fits about 0.55 s; imports 0.14 s |
| 1m | targeted | 6.18 | nuisance fits 1.92 s; targeting 2.85 s, of which reduced-regression fits 1.15 s, `apply_mechanism_tilt` 0.32 s, `_constant_design` 0.21 s, scores 0.30 s; **training-support preflight 1.06 s** |
| 1m | one_step | 6.81 | same shape |

Two rounds converge at 1m. The preflight's 1.06 s is `TMLE._check_training_support`
(`estimators/tmle.py:3882-4000`, reached from `AdaptiveIPTW._preflight_training_support`,
`iptw.py:1178-1207`): 0.72 s are four `np.unique(unit_of[mask]).size` calls (`tmle.py:3941`,
`:3959`), one per arm and outcome class, each passing over up to n row labels (hashed on the locked NumPy 2.5.4) to learn whether a
count is below 2, and 0.09 to 0.14 s are `missing_training_support` (`learners/crossfit.py:1044-1078`),
which sorts `values[train]` with `np.unique` per fold and support entry to find which of two or
three values is absent. The same preflight is 0.69 of 3.84 s (18%) of a cheap point `TMLE` fit at
1m, so it is shared with every point engine that inherits `TMLE._preflight_training_support`
(`tmle.py:3806-3880`, the caller at `:3858`) and with C-TMLE's selection folds (`ctmle.py:3044`,
`:3054`) and with part I's `planned_fits` preview, which runs the
same preflight.

What the plan row asked for, terms invariant across targeting updates, is measured and **below
the practical threshold**: the per-round recomputations that do not change between rounds are the
fold iteration (`Folds.__iter__`, 0.19 s cumulative over the whole fit, every caller), the
training-row masks `train[mask[train]]` in `_foldwise_column.run_fold` and `_constant_design`
(inside their 0.10 s and 0.14 s own time) and `one_value`'s constant-target check (0.078 s).
Caching them saves at most about 0.25 s of 6.18 s at 1m (4%), below a 1.10 ratio, and the rest of
each round (the reduced fits, the tilt, the scores, the design comparison) reads the updated
mechanism and cannot be cached. K4's invariant cache is recorded as "assessed, below practical
threshold" and not implemented. A reduced learner more flexible than `LinearRegression` lowers
this share further.

## Component K4a training-support unit counts (E, bitwise)

Change (one function; the `missing_training_support` rewrite of rev 1 is **dropped** (2): it saved
about 6 ms per call and was slower on many-valued supports such as `SplitPlan.validate`'s, so it
is recorded as "assessed, below practical threshold").

`TMLE._check_training_support`'s four unit counts (`tmle.py:3941`, `:3959` at `b2cc2573`) feed
only `count < 2` and the refusal text when the count is below 2. A private
`_units_up_to_two(unit_of, rows, clustered)` replaces `int(np.unique(unit_of[rows]).size)`:

- unclustered (`data.cluster is None`; `_independent_units` returns `np.arange(n)`): the count is
  `np.count_nonzero(rows)`, exact;
- clustered with integer labels (every library path writes int64 codes: `encode_clusters`,
  `subset`, the bootstraps, plasmode): 2 as soon as one selected label differs from the first,
  else the exact `np.unique` count (0 or 1), so the refusal message is byte-identical;
- clustered with non-integer labels (for example a `dataclasses.replace(data, cluster=...)` with
  float NaN labels, which `np.unique` merges and `!=` would split) (4): the baseline expression.

What remains: one boolean mask and gather per arm and class. On the locked NumPy 2.5.4
`np.unique` hashes, so its cost follows the number of distinct labels (13): large unclustered
(n distinct labels), small clustered (10,000 codes cost about 0.13 s at 1m).

Semantics (bitwise): every refusal (class, reason, message) and every pass/fail decision on the
witnesses below; nothing downstream reads the count.

Supported configurations (7): every cross-fitted point engine that inherits the preflight
(TMLE, AdaptiveIPTW, DR-TMLE, EP), C-TMLE's selection partition and its nested selection folds
(`ctmle.py:3044-3060`), and part I's preview, which reaches the preflight through
`_repeat_draws`. Multi-arm treatments gain more (five counts for three arms, 0.64 s at 1m).
`cross_fit=False` and single-fold draws return before the counts (`tmle.py:3840`): no effect.
Library alternatives: `np.unique` is already the hashed library routine and `np.bincount` over
contiguous codes would still pass over n labels; no dependency. No cache: cold and warm runs are
the same.

## Cells and thresholds (fixed now)

Plan 2.2 counts (5-pair pilot per cell, n from the formula, at least 7, REVISE above 30).
Acceptance ratios are baseline over candidate; nonregression ratios are candidate over baseline
(8). Every cell runs in a fresh subprocess; the `fit` stage starts after imports and fixture
creation. Budgets: 120 s at 10k, 300 s at 1m. The acceptance size is 1m alone (9): the
unclustered count's cost grows with the number of distinct labels, and at 100k the preflight is
below 0.1 s, under the harness's resolution against a 0.9 s fit; a 100k kernel row is reported
descriptively.

Fixture (12): the probe's `point_iptw` call exactly (`probe.py:13-15, 41-42`): four standard-normal
covariates, `A ~ Bernoulli(expit(0.2 W1 - 0.2 W2))`, binary `Y`, `AdaptiveIPTW(estimands=('ate',),
outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
n_folds=3, random_state=20261114)`. The kernel stage captures the arguments of the
`_check_training_support` call made by one fit (data, realized draws, `subject="cross-fitted
AdaptiveIPTW"`, remedy) through a recording wrapper with named arguments, then times that call
alone.

| cell | entry point | metric | rule |
| --- | --- | --- | --- |
| kernel, 1m unclustered | captured `_check_training_support` call | stage wall | acceptance: lower 95% bound at least 5 (prototype 12.8) |
| kernel, 1m clustered (10,000 clusters of 100) | same, `id=` | stage wall | descriptive only (1): the stage is about 2% of the fit there |
| kernel, 100k unclustered | same | stage wall | descriptive |
| public, 1m | the probe's `AdaptiveIPTW(...).fit` | `fit` wall | nonregression: upper 95% bound of candidate over baseline at most 1.02; the gain and its interval reported |
| public, 1m | point `TMLE` with the probe's `cheap` learners | `fit` wall | as above |
| public, 1m | C-TMLE (`strategy='greedy'`, the probe's cheap learners), three-arm AdaptiveIPTW | `fit` wall | descriptive, 3 pairs each (7) |
| small-data control, 10k | the probe call | `fit` wall, incremental RSS | plan 2.2 limits |

Expected: kernel ratio near 13 (13), public gains near 1.13 (AdaptiveIPTW) and 1.2 (TMLE).

## Witnesses (fast suite, `tests/unit/test_training_support_counts.py`)

- `_units_up_to_two` against the full `np.unique` count on unclustered rows (0, 1, 2 and many
  selected), integer clusters (one, two and seven clusters; rows of one cluster, of two, all) and
  float labels with NaN (two NaN rows are one unit): equal below two, at least two above.
- Public refusals, compared with the module's function replaced by the full count: an arm in one
  row, an outcome class in one row, an outcome class held by two rows of one cluster, an arm in one
  cluster, two clusters holding an arm, and passing unclustered and clustered samples; same
  refusal class and text, or the same pass. DR-TMLE is the fitted engine because its outcome
  regression owes two units of each class (a plain TMLE takes the constant-target rule).
  `tests/unit/test_fold_policy_rules.py` keeps its existing messages and the two-events-one-cluster
  case.
- Mutation control (3): a variant that counts rows inside declared clusters must fail the count
  witness (two rows of one cluster are one unit); the existing
  `test_two_events_in_one_cluster_count_as_one_unit` fails under it as well.
- Work guard (6): with `numpy.unique` replaced by a counting wrapper, `_units_up_to_two` on a
  200,000-row unclustered selection and on a 2,000-cluster integer selection with two units makes
  no `np.unique` call.

## Study impact

None: preflight decisions and messages are bitwise, and no fitted number is touched.

## Overlaps

Part I (`claude/project-thread-ld3koj`, PR after release) moves preflight calls into one shared
preflight but does not edit this function body (checked against its diff at `312806b8`; design review 1
confirmed).
Whichever merges second rebases; no conflict expected. K1 (point TMLE) excludes this change: K4's ownership of the unit counts and the invariant cache's
"assessed, below practical threshold" reading are recorded in `rows/X106/progress.md` (10).

## Rollback

The helper and its two call sites revert together.
