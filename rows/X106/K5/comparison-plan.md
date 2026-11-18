# X106 part K5 comparison plan

Rev 2.3, 2026-11-18 (see "Rev 2.3" and "Rev 2.2" at the end). Rev 2.1, 2026-11-18. Rev 2.1 adopts every finding of [design review 2](design-review-2.md) (5
minors, 4 nits; K5a and K5b READY, measurement plan and witnesses REVISE), before any pilot; see
"Rev 2.1" at the end. Rev 2 adopts every finding of [design review 1](design-review.md) (3 majors,
6 minors, 4 nits; K5a REVISE, K5b READY); the table at the end says where. Owner: cloud thread "Reuse EP sieve predictions" (implementation, harness,
acceptance). Design review and implementation review: Opus medium subagents, independent of the
implementer's context. Plan: `rows/X106/plan.md` section 3.11 K5 ("`EPMethod`: reuse nuisance
predictions across sieve sizes; cache common basis prefixes. Coordinates with P1"). Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Harness and counting rules:
part A's, as K8 used them (`rows/X106/K8/evidence/2026-11-18/`), copied into this part's evidence
directory with the K5 cases.

Baseline: cleverly-tmle main `70ccd44` (after K1c, #711), re-pinned to the branch point when the
PR opens. Candidate: branch `claude/project-thread-sfxcmc` (rev 2 code `d96349b` and its follow-up; the
acceptance commit is recorded in `environment.json`). Evidence:
`rows/X106/K5/evidence/<date>/`. Machine: the cloud class of part A (4 cores, about 16 GiB), the
five thread variables at 1, recorded in `environment.json`.

## Public entry points and configurations

- `ConditionalContrast(..., model=None)` fitted with `method="ep"` (`EPMethod` builds
  `EPEstimator`, `src/cleverly/estimators/ep.py`). Sieve size by cross-validation (the default,
  `Sieve.default(modifiers)`, sizes 1 to 6), by a fixed size, or by a schedule. Difference and
  log-ratio scales; a declared `final_learner` (difference scale).
- `LearnedRule(loss="ep")` (`interventions/_rule_learners.py`, `ep_fold_curve`), which runs the
  same size step (`cross_validated_risks`, `curve_from_pieces`, `nuisance_pieces`) inside each
  outer training fold. It is included because it repeats the same per-size work through the
  same helpers, so the same change applies; leaving it would keep two copies of one loop
  diverging.

Projection fits (`model=` declared) go through point TMLE, not this path, and are untouched.

## Diagnosed bottleneck (profile on `70ccd44`)

Fixture `default2` (below) at 100k, `LogisticRegression` outcome and treatment learners, five
folds: profiled fit 6.05 s (unprofiled 6.1 to 6.5 s). The outer nuisance fit and the five inner
per-fold nuisance fits take 2.45 s together; they are already fitted once per fold and shared by
every size (`_cross_validate.fit_fold`, `ep.py:1219-1228` at `70ccd44`), which is the first half
of the plan row: nothing more to share there. The rest is the EP learner's own work, about
3.6 s:

| per-size work, 31 curve fits (6 sizes x 5 folds + the chosen size) | profiled |
| --- | ---: |
| `logistic_newton` (debiasing regression, Newton iterations) | 1.55 s |
| basis evaluation: 69 `evaluate` calls (6 in `check`, 30 on training rows, 30 on held-out rows, 3 elsewhere) | 0.91 s |
| `debias` own arithmetic (features, scores, increments) | 0.39 s |
| final-stage least squares (`lstsq`) | 0.31 s |
| `nuisance_pieces` re-read per size (31 calls) | 0.14 s |
| `matrix_rank` in `check` | 0.06 s |

Basis evaluation: every size evaluates its member from scratch on the same rows, so a fold with
sizes 1 to 6 evaluates 21 cosine columns per modifier where the largest member has 6. The
cosine generator (`bases.py:798`) alone is 0.51 s. The debiasing inputs (`nuisance_pieces`:
shrunk outcome regressions, bounded propensities, weights) are recomputed per size from the same
nuisance fit.

## Component K5a: one family design per multi-size row set, members read by column (E, bitwise)

- `SieveDesigns(family, modifiers, frame)` is built with the resolved largest member only on row
  sets where two or more sizes are read: under cross-validation, `check`'s rows, each fold's
  training rows and each fold's held-out rows (1). There it evaluates the family once, on first
  use, stores it read-only (5), and returns a member's design as `family.take(positions, axis=1)`,
  or the family array itself when the member is the family. Every single-size read builds it
  with `family=None` and evaluates the member itself, exactly as today: `check` under a fixed
  size or a schedule, the outer fit's final curve, `_curve_at(fit, size)` without a state (the
  call `tests/studies/ep_cate.py:506` makes), and in `ep_fold_curve` the fixed path and the final
  curve.
- `nested_columns(family, member)` gives the positions only when the member is the family (same
  exact type and equal), or when both are built from bases of these exact types, not subclasses
  (2): `Constant`, `Linear`, `Cosine`, `Indicators`, and `Additive`, `Tensor`, `Interactions` of
  those (`_nests`), and every member term names a family term (names unique; a duplicated name
  returns `None`). `BSpline` truncation moves its knots, so it is never nested; `UserBasis`, a
  subclass of a shipped type and any other type only when the member is the family. Otherwise
  the member is evaluated itself.
- Exactness (11): each column of these bases is the same sequence of elementwise operations on
  the same input arrays whatever other columns exist. A cosine column is `sqrt(2) * cos(j * pi
  * u)` with the same `u`; `Linear` and `Indicators` return themselves on truncation; `Additive`
  stacks its components' non-intercept blocks; `Tensor` and `Interactions` form products with
  `einsum` over no summed index, which computes each output element on its own (one multiply at
  order 2, a chain of them at order 3 or a nested `Tensor`, in the same order at every size). The
  one theoretical exception is a SIMD body using `fma(a, b, 0)` against a scalar tail using
  `a * b + 0`, which could disagree only in the sign of a product that rounds to zero; it cannot
  arise for cosines or indicators. Each column's input array is today's own (the family is
  evaluated on the same row set the member would be), so no position-dependence of ufuncs enters.
- Layout: `take(..., axis=1)` returns a C-ordered array, as `column_stack` does in `evaluate`.
  Fancy indexing `a[:, positions]` returns a Fortran-ordered array, and the prototype showed it
  changes the final-stage least squares in the last bit (`default5` beta differed by 1.1e-16
  while every debiasing coefficient and risk matched), because `design @ beta` then goes through
  another BLAS kernel. The unit witness compares dtype, shape, strides and both contiguity flags.
- Refusals: if the family's evaluation raises `CapabilityError` or `DataError`, the cache marks
  itself unusable and every member is evaluated itself, so the refusal text and order are today's.
  Any other exception (a `MemoryError`) propagates; after (1) only multi-size row sets evaluate
  the family, and the size-step evaluates the largest member there today anyway. Resolution of
  the largest member happens only under CV, where no size can exceed the family and so
  `size_refusal` cannot fire (10): in `EPEstimator` when the shared cache is built, in
  `ep_fold_curve` eagerly at the top of its CV branch.
- `EPCurve.predict` and `raw` route through private `_predict(frame, design)` and `_raw` that read
  a given design; the public methods pass `None` and evaluate as today. The fold predictor reads
  the held-out member design from the fold's `SieveDesigns`, keyed by the identity of the held-out
  mapping that `cross_validated_risks` builds once per fold, and only when the curve has no
  declared final learner, which reads no basis (7).
- Lifetime and memory (3): the caches live in the fold predictor's closure and in `check`'s
  locals, and are not stored on `EPFit`, `EPEstimator` or the result. `cross_validated_risks`
  now deletes each fold's predictor and held-out mapping at the end of its loop body (`del predict,
  held`), so a fold's family design, pieces and held-out design are released before the next
  fold's nuisance fit (rev 1 kept them alive through it: +27 MiB traced at 200k, design review).
  Within a fold the family design (`n_train x K`) is alive with one smaller member's `take` copy,
  where today one member at a time is alive; at the largest size the family is the member, as
  today. In `check` the family, one member copy and `matrix_rank`'s SVD copy coexist, where today one
  member and its SVD copy do. Within a fold the held-out family design is also live (`n_test x
  K`). One 1m pair after the release (`probe1m`, not counted): peak RSS 1,158 MiB against
  1,266 MiB at baseline.

## Component K5b: the debiasing inputs read once per nuisance fit (E, bitwise)

`nuisance_pieces` (and the scaler's width and the modifier frame) are computed once per nuisance
fit and shared by every size's curve on that fit (`_FitState` in `EPEstimator`; the `reads` cache
in `ep_fold_curve`). The pieces are read lazily after the first design, so the evaluation order of
a single size is unchanged. Each array is handed out as a read-only view (`read_only_pieces`; a
view, so the nuisance fit's own arrays keep their flags), so a future in-place write in `debias`
or `final_stage` raises instead of changing later sizes (5). `nuisance_pieces` emits no warning,
so reading it once changes no warning record.

## Not taken (assessed)

- Warm-starting each size's Newton solve from the previous size's coefficients (nested features):
  converges to a tolerance, not bitwise, and the chosen size is a discrete argmin of CV risks.
  Out of scope under plan 2.1 M1 (a).
- Common cross-products across sizes (plan row "cache exact common basis prefixes/cross-products"):
  the debiasing Hessian `X' W X` uses Newton weights that change with each size's iterate, and the
  final stage is a QR/SVD solve, so no cross-product is shared exactly. `x.T @ v` for the initial
  scores could be read as columns of the family's product, but BLAS accumulation per column is not
  guaranteed independent of the other columns: not bitwise, and 0.05 s at 100k.
- Evaluating the family once on the whole sample and slicing rows for folds: saves about 0.2 s
  more, but the bitwise claim would rest on every ufunc being position independent across SIMD
  bodies and tails, which holds on this AVX-512 machine (checked) and is not guaranteed elsewhere.
  Per-row-set evaluation keeps each column's input array exactly today's.
- `matrix_rank` in `check` (0.06 s) is called once per size on the success path already.

## Fixtures

The law of the profile: `W1..W4 ~ U(-1, 1)`, `C` uniform on `{0, 1, 2}`, `A ~
Bernoulli(expit(0.4 W1 - 0.3 W2))`, binary `Y ~ Bernoulli(expit(W1 + A (0.5 + sin 2W1 + W2^2) -
0.5))`, data seed 7; `PointTreatment(outcome="Y", treatment="A", adjustment=(W1..W4, C))`;
`outcome_learner=LogisticRegression()`, `treatment_learner=LogisticRegression()`, `n_folds=5`,
`random_state=0`. Declared domains `(-1, 1)` and levels `(0, 1, 2)`.

| case | modifiers | sieve | scale |
| --- | --- | --- | --- |
| `default2` | W1, W2 | default (cosines, sizes 1 to 6 by CV) | difference |
| `default5` | W1..W4, C | default (cosines and indicators, CV) | difference |
| `wide` | W1, W2 | `Sieve.default(..., max_size=10)` by CV | difference |
| `logratio` | W1, W2 | default, CV | log ratio |
| `tensor` | W1, W2 | `Tensor(Cosine(W1, 3), Cosine(W2, 2))`, CV | difference |
| `bspline` | W1 | `BSpline(W1, 4)`, CV (not nested: evaluated per size) | difference |
| `fixed` | W1, W2 | `Additive(Cosine(W1, 6), Cosine(W2, 6))`, size 4 | difference |
| `learner` | W1, W2 | default, CV, `final_learner=HistGradientBoostingRegressor(max_iter=50, random_state=0)` | difference |
| `rule` | W1, W2 | `LearnedRule(loss="ep", modifiers=...)`, default sieve, CV, inside a cross-fitted learned-rule TMLE with the same learners | value |

## Stages

`fit` is the `effect.estimate("ep", ...)` call alone (the learned-rule TMLE's `fit` for `rule`);
`CausalStudy(...)`, `identify` and the fixture are outside it (9). `ep_own` is `fit` minus the
time inside `EPEstimator._nuisances`, whose accumulating timer is installed on the class before
the estimator is built, identically in both arms (the method is unchanged by K5). `ep_own` holds
`check`, the pseudo-outcomes, `data.subset`, every curve fit and prediction, and `_result`.

## Cells and thresholds (fixed now)

Ratios are baseline over candidate; nonregression ratios candidate over baseline. Plan 2.2
counts: 5-pair pilot per cell, pilot pairs not counted, n the smallest count of at least 7 with
`t(0.975, n-1) s_80 / sqrt(n) <= gap`, REVISE above 30. For acceptance `gap = (log(pilot ratio)
- log(threshold)) / 2`; for nonregression `gap = (log(limit) - log(pilot candidate-over-baseline
ratio)) / 2` (9). A1 and A2 share pairs (one run records both stages); their n is the larger of
the two. N2 is judged on A2's pairs. A cell judging two metrics (N1, N4) takes the larger of the
two metrics' n. N5 has its own 5-pair pilot and its own acceptance pairs; D1's descriptive 1m
pairs are separate and count toward nothing.

| cell | case, n | stage | rule |
| --- | --- | --- | --- |
| A1 | `default2`, 100k | `ep_own` | acceptance: lower 95% bound at least 1.10 |
| A2 | `default2`, 100k | `fit` | acceptance: lower 95% bound at least 1.05 (rev 1's value, restored in rev 2.1) |
| A3 | `default5`, 100k | `ep_own` | acceptance: lower 95% bound at least 1.10 |
| N1 | `default2`, 10k | `fit` | nonregression: upper 95% bound at most 1.10 (0.05 s floor); incremental stage RSS at most 1.05 (20 MiB floor) |
| N2 | `default2`, 100k, A2's pairs | whole-process peak RSS | nonregression: upper bound at most 1.05 (20 MiB floor) |
| N3 | `bspline`, 100k | `fit` | nonregression (only K5b applies): upper bound at most 1.05 |
| N4 | `fixed`, 100k | `fit` and whole-process peak RSS | nonregression (no family is read): upper bounds at most 1.05 (0.05 s and 20 MiB floors) (1) |
| N5 | `default2`, 1m | whole-process peak RSS | nonregression: upper bound at most 1.05 (20 MiB floor), n by the formula (at least 7, REVISE above 30); incremental RSS, `fit` and `ep_own` reported beside it (3) |
| D1 | `default2`, 300k | `fit`, `ep_own`, peak RSS | descriptive, 3 pairs (1m is read from N5's pairs) |
| D2 | `wide`, `logratio`, `default2` with `n_folds=10`, 100k; wide `Tensor(Cosine(W1, 15), Cosine(W2, 15))` at size 2, 200k | `fit`, `ep_own`, peak RSS | descriptive, 3 pairs each (8, 13) |
| D3 | `rule`, 100k | `fit` | descriptive, 3 pairs |
| B | every case at 10k; also weights, clusters, missing outcomes (10% of `Y` missing at random given `W1`), size 0 (`Sieve(..., size=0)` if accepted, else recorded as refused in both arms), a schedule `size=lambda n: 3`, `outside="clip"` on the modifiers, `Interactions(Additive(Cosine(W1, 4), Cosine(W2, 4)), 2)` under CV, `n_folds=3` and `n_folds=10`; `default2` and `rule` at 100k; one replicate key of `tests/studies/ep_cate.py:fit_replicate` run in each arm | digest | bitwise, one untimed pair each (timed pairs also compare digests) (8) |

Observed on this container in rev 1 (single runs, not the timing machine; design review 1): A2
about 1.08, A1 1.15 to 1.17. Against A2's 1.05, a pilot ratio of 1.08 leaves a half-margin of
about 0.014 in log units, so a pilot `s_80` up to about 0.038 still sizes n at or below 30
(design review 2, finding 1, which corrects review 1's 0.016, the n = 7 bound); a noisier pilot
is REVISE, which the procedure accepts as an outcome. Expected gains are
modest because the Newton solves, the final least squares and the nuisance fits stay. With the
default learner library (30 to 120 s per nuisance fit) the public gain is negligible; the
`ep_own` cells measure what the change touches. Three 1m probe pairs (`probe1m` in
`results.jsonl`, not counted; candidate `d96349b`, before the read-only views) gave baseline
against candidate `ep_own` 49.2 against 49.4 s, 53.0 against 44.9 s and 50.7 against 45.2 s, and
peak RSS 1,266, 1,282 and 1,266 MiB against 1,158 MiB each time. N5 reads 1m.

Digest (8): SHA-256 of `fit.model.beta` (or `None`), the chosen debiasing's coefficients,
`score_before`, `score_after`, `targeted_t` and `targeted_r`, `cv_risks`, `chosen`,
`inner_seeds`, `inner_warnings`, `fit.predict` on the first 2,000 rows, `clipped_share`, the
status and status reason, and the fit warnings' categories and messages. For `rule`: every
estimate's psi, variance, standard error, interval and influence curve, the status, and each
outer fold's EP rule record (sizes, risks, chosen, seeds). For the `ep_cate` key: the row the
study's `fit_replicate` returns.

Budgets: 120 s per run at 100k and below, 600 s at 200k and above. Isolation as plan 2.2: each
arm's child has `PYTHONPATH=<arm worktree>/src`, records `cleverly.__file__` and HEAD, refuses a
run imported from elsewhere; sentinel: whether `cleverly.estimators.ep` has `SieveDesigns`
(absent at baseline, present at candidate). Pilot seeds 501 (A1/A2), 503 (A3), 505 (N1), 507
(N3), 509 (N4), 510 (N5 and D1 1m); acceptance seeds 511, 513, 515, 517, 519, 520 in the same order; descriptive 521 to 528;
bitwise 531.

## Witnesses (fast suite, `tests/unit/test_ep_sieve_reuse.py`)

- Nesting, bit for bit: for `Cosine` (with and without intercept), `Linear`, `Indicators`,
  `Additive(Cosine, Indicators, Linear)`, `Additive` of components without intercepts or without
  the shared intercept, `Tensor(Cosine, Cosine)`, `Interactions(Additive(Cosine, Cosine), 2)` and
  the default sieve with levels, at every size from 0 to the largest: `SieveDesigns.at(member)`
  equals `member.evaluate(frame)` in bytes, dtype, shape, strides and both contiguity flags, on
  rows with domain endpoints and a declared level absent from the rows (6).
- Not nested: `BSpline` gives `None`; mutation control: with `_nests` accepting `BSpline`, the
  byte test fails (its truncated terms share names with other knots). A `Cosine` subclass whose
  columns depend on the size gives `None` and its own design; mutation control: an `isinstance`
  test reads wrong columns (2). `UserBasis`: only the family itself.
- Layout (gating, 6): `a[:, positions]` gives the same bytes with the other contiguity, and
  `at` gives C order. The fit-level control (a Fortran design moves the CV risks) is information:
  it skips when the BLAS sums both layouts alike.
- Fallback (4): the family's `evaluate` patched to raise `DataError`, and separately
  `CapabilityError`, leaves `at(member)` returning the member's own design for this and later
  members, and marks the cache unusable; without the fallback the error escapes. The end-to-end
  refusal check (a row outside a declared domain gives today's type and text) stays as a text
  check.
- Read-only (5): the family design refuses a write; a `debias` patched to write in place into
  `weight`, or into the design, raises `ValueError` ("read-only") in a CV fit.
- Cached against per-size fits, bit for bit: the `uncached` fixture patches `SieveDesigns.at` to
  evaluate the member and `_FitState.pieces` to recompute each time, and compares beta,
  debiasing coefficients, `cv_risks`, `chosen`, `inner_seeds` and predictions for CV on both
  scales, CV with levels, a fixed size, a schedule, `tensor`, `bspline`, a declared final
  learner, weights and clusters; and the EP rule learner's estimates and influence curves for CV
  and a fixed size. Deliberate mutations run during rev 1 (reversed column positions: 19
  failures; an in-place write into the weights: 11 failures) are recorded in the implementation
  review.
- Held-out keying: a predictor called with two different held-out mappings returns each
  mapping's own prediction, and the first mapping again returns the first bytes.
- Pieces: read once per nuisance fit (outer and each fold) and unchanged after the fit.
- Work guards (12): inside `EPEstimator.fit`, a CV fit with `F` folds and `M` sizes makes `2F + 2`
  evaluations, `2F + 1` of the family and one of the chosen member (per-size path `2FM + M + 1`);
  a fixed-size fit makes two, both of the member, none of the family (1); each `ep_fold_curve`
  call under CV makes `2F + 1`.
- Release (3, 13): weak references to every `SieveDesigns` show none alive at entry to each
  nuisance fit (outer and each fold), and none after the fit; mutation control: removing the
  `del` in `cross_validated_risks` fails it.

## Study impact

Bitwise, so no study moves and none is regenerated (plan 2.4). Grid rows on this path: `ep-cate`,
`ep-crr`, `ep-assessment` (EP curve), `learned-rule-ep` (EP rule learner), and P1's declared,
unrun `learned-rule-ep-declared`. `tests/studies/ep_cate.py` calls `EPEstimator._curve_at(fit,
size)`; that signature is kept (a third, optional `state` argument), so no study module changes.

## Coordination

P1 PR 2 changes `final_stage` (a declared final learner on the log-ratio scale) and may touch
`curve_from_pieces`'s learner arguments; K5 changes neither function's body. K5 changes
`EPEstimator.check`, `_curve_at`, `_cross_validate.fit_fold`, `EPCurve.raw`/`predict` (routing
only) and `ep_fold_curve`'s `curve` and `fit_fold`. The EP compositions thread is told before
the PR opens; whichever merges second rebases.

## Library and native decision

NumPy only, no dependency.

## Rollback

Two private helpers and their call sites; a regression reverts the commit.

## Design review 1 findings and where rev 2 puts them

| finding | disposition |
| --- | --- |
| 1 (major) single-size reads evaluate the family | adopted: family only on multi-size row sets; N4 cell; D2 wide `Tensor`; fixed-size work guard |
| 2 (major) subclasses treated as nested | adopted: exact types; subclass witness and mutation control |
| 3 (major) fold state outlives its fold; peak memory claim | adopted: `del predict, held` in `cross_validated_risks`; lifetime paragraph rewritten; N5 at 1m; weak-reference guard with mutation control (a `tracemalloc` bound was replaced by the weak-reference check, which is deterministic and names the object) |
| 4 (minor) refusal witness blind | adopted: patched-family fallback witness for both error types |
| 5 (minor) shared arrays writable | adopted: read-only family design and read-only views of the pieces; in-place-write mutation controls |
| 6 (minor) layout control BLAS-dependent | adopted: unit layout test gates (strides and both flags); fit-level control skips when the BLAS agrees |
| 7 (minor) held-out design built for a declared learner | adopted: read only when the curve has no learner |
| 8 (minor) B cells and digest too narrow; folds fixed | adopted: B cells and digest extended, `ep_cate` key, `n_folds` 3 and 10 |
| 9 (minor) margins, shared-pair rule, stage boundaries | adopted: Stages section, counting rules; A2 threshold 1.03 given the observed 1.08 |
| 10 (nit) resolution order | adopted: resolution only under CV, where no size refusal can fire |
| 11 (nit) exactness wording | adopted |
| 12 (nit) work-guard scope | adopted |
| 13 (nit) weak references; D2 duplicate | adopted: weak references; `default5` removed from D2 |

## Rev 2.1: design review 2 findings

| finding | disposition |
| --- | --- |
| 1 (minor) A2 lowered on wrong arithmetic | adopted: A2 back to 1.05, the margin restated |
| 2 (minor) 1m probe misreported | adopted: all three probe pairs reported with arms in order |
| 3 (minor) N5 counts | adopted: N5 has its own pilot and formula n; D1 drops 1m; two-metric rule; N4 floors |
| 4 (minor) no witness for the learner held-out read | adopted: work guard with a declared final learner expects `F + 2` in `EPEstimator.fit` and `F + 1` per `ep_fold_curve` call, with the mutation (always reading the held-out design) failing it |
| 5 (minor) layout control skip probe | adopted: the fit-level control skips when the Fortran fit's digest equals the normal one |
| 6 (nit) `assert_same_design` | adopted: strides and `f_contiguous` compared |
| 7 (nit) release witness hides cycles; rule learner | adopted: the witness checks first without `gc.collect()` (reference counting alone must free the fold state), and a rule-learner release case is added |
| 8 (nit) uncached rule-learner pieces | adopted: the rule learner reads its pieces through a module-level helper the `uncached` fixture patches |
| 9 (nit) three sentences | adopted |

## Rev 2.2 (2026-11-18, after the pilots, before any acceptance pair)

Pilots (seeds 501 to 510, label `pilot` in `evidence/2026-11-18/results.jsonl`; they set n and
count toward nothing):

| cell | pilot | n by the formula |
| --- | --- | --- |
| A1 `ep_own`, 100k | ratio 1.213, sd of log ratio 0.021 | 7 |
| A2 `fit`, 100k | 1.114, sd 0.020 | 7 |
| A3 `default5` `ep_own`, 100k | 1.268, sd 0.054 | 8 |
| N1 10k `fit` | candidate over baseline 0.94, sd 0.118 | 24 |
| N3 `bspline` `fit`, 100k (5.2 s) | 1.000, sd 0.056 | 51: REVISE |
| N4 `fixed` `fit`, 100k (0.80 s) | 0.984, sd 0.069 | 44 (above 30 also with the 0.05 s floor): REVISE |

N3 and N4 are REVISE under plan 2.2 (M10): the container's run-to-run noise on these fits (about
5 to 7% per pair) cannot resolve a 5% limit within 30 pairs. Neither cell measures a change of
work: by construction and by the work guards, a fixed-size fit makes the same two basis
evaluations as today (`test_a_single_size_never_evaluates_the_family`) and a B-spline sieve the
same per-size evaluations, so the only code they run differently is reading the pieces once
(fewer operations) and the read-only views (O(1)). The claim is therefore redesigned, not
dropped: N3 and N4 become a deterministic nonregression, judged in the fast suite and once in
the harness, that the candidate makes no more basis evaluations than the baseline on those fits
(counted by wrapping `evaluate` in each arm's child: baseline and candidate both 2 for `fixed`;
`M + 2FM + 1` for `bspline`, with `nuisance_pieces` reads `F + 1` against `FM + 1`), plus their
peak RSS from the same pairs (pilot: `bspline` 7 to 13 MiB lower, `fixed` 0.6 to 3.8 MiB higher,
inside the 20 MiB floor). Their timing is reported descriptively from the five pilot pairs and
three more pairs per cell (seeds 517 and 519), with the observed bounds, and judges nothing.
Every other cell keeps its rule; acceptance pair counts: A1/A2 7, A3 8, N1 24, N5 from its pilot.

Rev 2.2 was saved at 16:42 while the N5 pilot (label `pilot`, seed 510) was still running; its
N3 and N4 rows were fixed from the A1 to N4 pilots, and the N5 pilot set only N5's n. Arm order
within each pair is drawn from the cell's declared seed (`drive.py`), as in every cell above.

## Rev 2.3 (2026-11-18, after the acceptance review, before these pairs)

The [acceptance review](acceptance-review.md) found (M1) that rev 2.2 kept N4's peak-memory limit
but counted no pairs for it, and gave N3 no memory rule. Rev 2.3 adds both, with no change to any
other cell and no limit moved:

| cell | case, n | metric | rule | pairs |
| --- | --- | --- | --- | --- |
| N3m | `bspline`, 100k | whole-process peak RSS | nonregression: upper 95% bound of candidate over baseline at most 1.05, or the candidate's median excess at most 20 MiB (the floor) | 7, seed 541, label `accept23` |
| N4m | `fixed`, 100k | whole-process peak RSS | the same | 7, seed 543, label `accept23` |

n = 7, the minimum: the 13 pairs on record for these cases (pilot, descriptive, count) have peak
RSS within a few MiB of each other in both arms, so the formula gives 7. (Check, computed after
these pairs ran with `evidence/2026-11-18/nsize.py`: the 5-pair pilots, seeds 507 and 509, give
c/b 0.968 with sd 0.009 and 1.009 with sd 0.005, n = 7 for both.) Pilot, descriptive and
count pairs stay uncounted. The N3 and N4 timing stays descriptive and judges nothing.
