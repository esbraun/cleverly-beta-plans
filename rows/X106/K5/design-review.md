# X106 part K5 design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/K5/comparison-plan.md` rev 1. Binding context: `rows/X106/plan.md` sections 2 and 3.11
(K5 row), `external-review/scaling-assessment-2026-11-14/review-procedure.md`, and the K6 plan and
review as the format. Code: baseline cleverly-tmle main `70ccd44` (worktree `/tmp/claude-0/k5/base`);
candidate prototype `32eb2db` in `/home/user/cleverly-tmle` (`src/cleverly/estimators/ep.py`,
`src/cleverly/interventions/_rule_learners.py`, `src/cleverly/bases.py`, the untracked prototype
witness `tests/unit/test_ep_sieve_reuse.py`, and `tests/studies/ep_cate.py`). Reviewer: Opus design
review, 2026-11-18.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| K5a one family design per row set | REVISE | 1, 2, 3 |
| K5b debiasing inputs read once per nuisance fit | READY (finding 3's release of per-fold state and finding 5 before the witnesses are written) | none |
| Measurement plan (cells, stages, thresholds, counts) | REVISE | 1, 3 (missing cells); 8 and 9 before any run |
| Witnesses | REVISE | 4, 5, 6 (plus the mutation controls that findings 2 and 3 add) |

Counts: **blocker 0, major 3, minor 6, nit 4.**

## How the checks were made

Small checks only, on this container, thread variables at 1 (`OMP_NUM_THREADS`,
`OPENBLAS_NUM_THREADS`), the repository venv, each arm imported through `PYTHONPATH=<arm>/src` with
`cleverly.__file__` printed. Single unprofiled runs, not alternated pairs. No number here counts
toward a pilot. Scripts are in `/tmp/claude-0/k5/review/`.

- **Nesting, byte for byte (`nest_check.py`).** 21 families on 203 rows that include the domain
  ends, a `-0.0` modifier value and a declared level that no row holds: `Cosine` with and without
  an intercept, `Linear` with and without one, `Indicators` resolved from the schema, carrying its
  own levels in a non-sorted order, and without an intercept; `Additive` with a `Constant`
  component, with no intercepts at all; `Tensor` of cosines, of cosine and intercept-free
  `Linear`, of `Indicators` and cosine, of an `Additive` and a cosine, with no intercepts, and with
  `Constant`; `Interactions` of order 2 and 3, with and without the shared intercept; an
  `Additive` holding a `Tensor`; and the default sieve. At every size from 0 to the largest,
  `SieveDesigns.at(member)` matched `member.evaluate` in dtype, shape, strides, both contiguity
  flags and bytes (82 member designs, 75 read off the family, 7 size-0 members of families without
  an intercept evaluated themselves). For shipped types the bitwise claim holds.
- **Subclass (`subclass_check.py`).** A `Cosine` subclass whose columns depend on the size passes
  `check_basis` and `_nests`; its members are read off the family with the wrong values (finding 2).
- **Refusals (`refusals.py`, both arms, public `estimate("ep", ...)`).** Oversize fixed size with
  an unresolvable `Indicators`; size 0 with a cosine family whose second modifier has no domain;
  size 0 with an unresolvable `Indicators`; a row outside the declared domain under CV; an
  undeclared domain under CV. Every outcome (exception type and text, or the size-0 beta bytes) was
  identical between arms. An unresolvable `Indicators` is refused upstream of `check`, so the
  eager resolution of finding 10 is not reachable from the public call.
- **Public spot timings (`default_run.py`, `fixed_wide.py`; harness-like `ep_own` = fit minus
  time inside `EPEstimator._nuisances`).**

  | fixture | baseline fit / ep_own / peak RSS | candidate fit / ep_own / peak RSS | beta bytes |
  | --- | --- | --- | --- |
  | `default2`, 100k, CV (two runs each) | 5.65, 5.73 s / 3.56, 3.66 s / 354 to 356 MiB | 5.22, 5.29 s / 3.10, 3.14 s / 356 MiB | equal |
  | `default2`, 1m, CV (one run) | 63.96 s / 45.17 s / 1235 MiB | 57.46 s / 38.96 s / 1293 MiB | equal |
  | plan's `fixed` (`Additive(Cosine(W1, 6), Cosine(W2, 6))`, size 4), 100k (two runs) | 0.65, 0.68 s / 0.25, 0.26 s / 317 MiB | 0.73, 0.73 s / 0.29, 0.27 s / 327, 328 MiB | equal |
  | `Tensor(Cosine(W1, 15), Cosine(W2, 15))`, size 2, 200k (one run) | 1.17 s / 0.39 s / 379 MiB | 1.97 s / 1.26 s / 778 MiB | equal |

  The pre-fit RSS was 256 to 267 MiB at 100k and 200k, 355 MiB at 1m.
- **Phase memory (`phase_peak.py`, `tracemalloc`, `default2`, 200k).** Traced peak of the whole
  `estimate` call 146.2 MiB baseline, 153.8 MiB candidate. Traced peak during each `_nuisances`
  call (absolute, so it includes what the caller still holds): 46.8, 73.8, 95.7, 95.7, 95.7,
  95.7 MiB baseline; 46.8, 73.8, 122.9, 122.9, 122.9, 122.9 MiB candidate. The jump from the
  second fold on is the previous fold's retained state (finding 3).
- **Consumers of the shared arrays.** `debias_features`, `debias`, `_arm_increments`,
  `final_stage` and `logistic_newton` (`learners/parametric.py:104`) only read `design` and the
  pieces (`np.asarray`, elementwise products into new arrays, `@`). `nuisance_pieces` and
  `shrink_probabilities` raise no warnings, so reading the pieces once changes no warning count.
  `_check_domain(clip=True)` returns `np.clip(...)`, a new array, so `outside="clip"` mutates no
  shared frame.
- **Prototype witness.** `pytest -q tests/unit/test_ep_sieve_reuse.py`: 33 passed in 5.5 s,
  including the fit-level Fortran-order control (CV risks moved at n = 500 on this BLAS).

## Findings

### 1. Major (K5a, measurement plan). A single-size read evaluates the whole family, so fixed and scheduled sizes regress in time and memory, and no cell measures it

`SieveDesigns` evaluates the largest member on first use whatever is asked of it. Several row
sets are read at one size only: `check` under a fixed size or a schedule; the outer fit's final
curve (`fit` calls `_curve_at(outer, chosen)` with no state, so `_state` builds a fresh
`SieveDesigns` and evaluates the family on all `n` rows); `_curve_at(fit, size)` from
`tests/studies/ep_cate.py:506`; and, in `ep_fold_curve`, the fixed path (`curve(inner, nuisance,
size)`) and the CV path's final curve. Today each of these evaluates the member alone.

Measured: on the plan's own `fixed` fixture at 100k the candidate fit took 0.73 s against 0.65 to
0.68 s (about 1.10) with 10 MiB more peak RSS. With a wide family the cost is the ratio of family
width to member width: `Tensor(Cosine(W1, 15), Cosine(W2, 15))` at size 2 and 200k went from
0.39 s to 1.26 s of `ep_own` and from 379 to 778 MiB peak RSS (256 against 9 columns). At 1m the
same declaration would allocate about 2 GiB of design that today's fit never builds, and a
`MemoryError` is not in the fallback's `except (CapabilityError, DataError)`, so a fit that
completes today can fail. The plan's lifetime paragraph ("the family design on training rows is
the same array the size-6 member allocates today") is true only under CV, and its fixtures time
nothing but CV: `fixed` is a bitwise cell only.

Fix: use the family design only on row sets where two or more sizes are read, which is `check`
under CV and each fold's training and held-out rows. Every single-size read evaluates the member
itself: `check` under a fixed size or a schedule, `_curve_at` without a `state`, the rule
learner's fixed path and both final curves. A simple form is a `SieveDesigns(..., shared=False)`
mode, or building the state only in `_cross_validate`. Then add to the plan a nonregression
cell N4, `fixed` at 100k, `fit`, upper bound at most 1.05. Add a descriptive cell for the wide
`Tensor` fixed-size case at 200k. Add a work guard: a fixed-size fit evaluates no basis with more
terms than the member, with a mutation control that restores the family read and must fail.

### 2. Major (K5a). `_nests` accepts subclasses of the shipped bases, and a subclass can compute size-dependent columns

`_nests` tests `isinstance(basis, (Constant, Linear, Cosine, Indicators))` and the composite
types the same way. `check_basis` also accepts any subclass of a shipped type (`isinstance(basis,
_SHIPPED)`, `bases.py:1590`), so a user subclass is a valid sieve family today. In
`subclass_check.py` a `Cosine` subclass that divides its block by `self.size` passes
`check_basis`. `nested_columns` returns positions `[0, 1, 2]` for its size-2 member, and the
returned design differs from `member.evaluate`. The fit would then use the wrong design with no
refusal. The plan's list of types is right, but the code's test is wider than the list. A
subclass that overrides `_block`, `truncate`, `evaluate` or `terms` breaks the exactness argument.

Fix: test exact types (`type(basis) in (Constant, Linear, Cosine, Indicators)`, and likewise for
`Additive`, `Tensor`, `Interactions`), so a subclass is nested only in itself, as `UserBasis` is.
State this in the plan's K5a list. Add a witness with a size-dependent `Cosine` subclass that
asserts `nested_columns(...) is None` and that the cached design equals `member.evaluate`. Its
mutation control restores `isinstance` and must fail the byte test.

### 3. Major (K5a, K5b, measurement plan). The peak-memory claim does not hold: per-fold state outlives its fold, and 100k cannot see it

`cross_validated_risks` rebinds `predict = fit_fold(key, train)` only after `fit_fold` returns.
So the previous fold's closure stays alive through the next fold's inner nuisance fit. Today
that closure holds only `inner`. In the candidate it also holds the `_FitState`: the training-row
family design, eight pieces arrays and the modifier values. It also holds the held-out mapping
with its family design. At 200k the traced peak during folds 2 to 5's `_nuisances` rose from
95.7 to 122.9 MiB, and the whole fit's traced peak from 146.2 to 153.8 MiB (+5%). At 1m, one run
each gave whole-process peak RSS of 1235 MiB at baseline and 1293 MiB for the candidate: +58 MiB,
or +4.7% whole-process and about +6.7% over the pre-fit RSS. That is at the edge of the plan's
1.05 limit. `check` also now holds the family and a member copy together during `matrix_rank`.
Finding 1's final-curve family adds a transient `n x K` array late in the fit, when most memory
is live. N2 judges peak RSS at 100k with a 20 MiB floor, but the effect there is about
5 to 15 MiB, so N2 passes whatever the change does. D1 records 1m peak RSS but judges nothing.

Fix: release a fold's state when its sizes are done. The smallest change is `del predict` at the
end of the loop body in `cross_validated_risks` (result-neutral, shared by both callers). Another
is for the predictor to drop its caches after `sizes[-1]`. Correct the plan's lifetime paragraph
to describe what is held, and when. Make the 1m peak RSS a nonregression cell (whole-process
peak RSS, upper bound at most 1.05 over 3 or more pairs, with incremental RSS reported beside it)
rather than descriptive. Add a deterministic `tracemalloc` guard at small n: the traced memory
at entry to the second fold's `_nuisances` is at most the first fold's entry value plus a small
declared slack. Its mutation control keeps the previous predictor alive and must fail.

### 4. Minor (witnesses). The refusal witness cannot fail when the fallback is wrong

For every shipped nested type, all sizes read the same columns through the same
`Modifiers.values` and the same `_check_levels`. So the family and the size-1 member raise the
same exception with the same text on the same rows (the out-of-domain text quotes the row set's
min and max, which are equal). The planned check "same exception type and text with the cache as
with the patched uncached path" therefore passes even if the `except` is deleted and the
family's error propagates. It is blind to the component it is meant to test.

Fix: add a deliberate-mutation witness. Monkeypatch the family object's `evaluate` to raise a
sentinel `DataError` (and, separately, a `CapabilityError`). Assert that `at(member)` returns
the member's own design byte for byte, that `_unusable` is set, and that every later member is
also evaluated itself. Keep the end-to-end refusal comparison as a check of text identity, but
do not count it as the fallback's witness. State in the plan that a `MemoryError` or any other
exception propagates; after finding 1, only multi-size row sets can raise it.

### 5. Minor (K5a, K5b, witnesses). Arrays now shared across sizes are writable, and the immutability witness has no mutation control

Today every size gets fresh arrays. The candidate hands the same family design to every size
(returned as it is when the member is the family, and the source of every `take`). It also hands
the same pieces arrays to every size. No current consumer writes into them (see "How the checks
were made"). P1 PR 2 is editing `final_stage`, though, and an in-place `design *= root[:, None]`
or `w *= ...` there would silently corrupt every later size. The planned hash witness covers the
pieces and not the family design, and nothing shows that it can fail.

Fix: set `flags.writeable = False` on the cached family design and on each pieces array when
they are first computed. This is result-neutral, and a future in-place write then raises instead
of corrupting. Hash the family design beside the pieces in the witness. Add a mutation control:
patch `debias` to write in place into `design` and into `pieces.weight`, and the fit must raise,
or the hash test fail.

### 6. Minor (witnesses). The fit-level layout control depends on the BLAS, and the unit test compares too little of the layout

The layout mutation control asserts that a Fortran-ordered design moves the fit's CV risks. That
holds here at n = 500 (the prototype test passed). It relies on OpenBLAS choosing another
`gemv` or `gemm` kernel, and so another summation order, for the transposed layout. On another
BLAS, or a later OpenBLAS, the two can agree bit for bit, and a positive control that must fail
would then fail the fast suite spuriously. The prototype's unit check compares only
`flags.c_contiguous`.

Fix: make the unit-level layout witness the gating control. Compare `dtype`, `shape`, `strides`,
`flags.c_contiguous` and `flags.f_contiguous` with `member.evaluate` at every size, and keep the
`a[:, positions]` mutation that must fail it. Keep the fit-level control as information: skip
with a message when the Fortran fit happens to be bitwise equal, rather than fail.

### 7. Minor (K5a). The fold predictor builds the held-out design even when a declared final learner ignores it

Both predictors call `held_designs[-1][1].at(curve.basis)` before `_predict`, whether or not
`curve.learner` is set. With a declared `final_learner`, today's path never evaluates the basis
on held-out rows (`raw` reads `modifiers.values`). The candidate evaluates the family on each
fold's held-out rows for nothing. A basis-specific check that the schema does not make (an
`Indicators` carrying its own narrower levels) can then raise on held-out rows earlier, and
name another row set, than today. In `EPEstimator` this cannot happen, because `check` has
already evaluated every member on all rows. In `ep_fold_curve` no such pre-check exists.

Fix: read the held-out design only when `curve.learner is None`, and otherwise call
`_predict(held, None)`. The `learner` bitwise cell and the rule learner's witness with a
declared learner cover it.

### 8. Minor (measurement plan). The bitwise harness cells and the digest miss compositions and outputs

The B cells compare the nine fixtures against the baseline. Weights, clusters, missing outcomes
(the `missingness_bound` branch of `nuisance_pieces`), size 0, a schedule, `outside="clip"`,
`Interactions` and the study's private `_curve_at(fit, size)` call are compared only candidate
against patched candidate, in the unit tier. That comparison shares the candidate's routing.
The digest omits the debiasing scores (`score_before`, `score_after`) and the targeted arm
regressions. It omits the result's inference (estimates, standard errors and intervals or
band), its warnings and `inner_warnings`, and its status labels. The folds are fixed at five,
though the saving scales with folds times sizes (plan 2.2 and the procedure list folds as a
stress dimension).

Fix: add untimed 10k B cells against the baseline for weights, clusters, missing outcomes,
size 0, a schedule, `outside="clip"` and `Interactions(Additive(Cosine(W1, 4), Cosine(W2, 4)), 2)`
under CV. Add one replicate key of `tests/studies/ep_cate.py:fit_replicate` run in each arm's
worktree. Extend the digest with the fields above. Add `default2` with `n_folds=10` at 100k as a
descriptive cell.

### 9. Minor (measurement plan). State the expected margins, the shared-pair rule and the stage boundaries

On this container (not the timing machine, single runs) `default2` at 100k gave a `fit` ratio of
about 1.08 and an `ep_own` ratio of 1.15 to 1.17. The plan expects 1.10 to 1.13 for A2. With a
pilot near 1.08 against the 1.05 threshold, the formula's half-margin is about 0.014 in log
units. A pilot `s_80` above about 0.016 then needs more than 30 pairs, which is REVISE. That is
an acceptable outcome under the procedure, but the plan should record the expectation now.
Finding 1's fix also removes the final curve's family evaluation, which helps A2 slightly. Three
counting rules are missing. When A1 and A2 share pairs, the plan does not say which n applies
(it should be the larger). N2 takes A2's pairs without its own sizing. The nonregression form
of the formula (`log(limit) - log(observed)`) is not stated for N1 and N3. "`fit` is the public
call after imports and fixture creation" leaves open whether `CausalStudy(...)` and `identify`
are inside it.

Fix: write the observed numbers beside the prototype figures. State "n is the larger of A1's
and A2's", the nonregression form of the formula, and that N2 is judged on A2's pairs. Define
`fit` as the `estimate("ep", ...)` call alone, or the `fit` of the learned-rule TMLE for `rule`.
Say that `ep_own` includes `check`, the pseudo-outcomes, `data.subset` and `_result`. Say that
the `_nuisances` timer is installed on the class before the estimator is built.

### 10. Nit (K5a). Resolution of the largest member moved ahead of the size refusal

`check` now calls `self._designs(frame)`, which resolves `member(max_size)`, before the loop's
first `size_refusal`. `ep_fold_curve` resolves `resolved` before the fixed path's `size_refusal`
and before the first inner nuisance fit. Resolution can raise only for an `Indicators` with no
levels. The public call refuses that earlier, as the refusal checks show, so no public refusal
order changes. A direct caller of `check` or `ep_fold_curve` would see it.

Fix: resolve the family lazily on the first `at`, or add one line to the plan saying the order
is protected by the upstream refusal, naming where that refusal lives.

### 11. Nit (plan text). Restate the exactness argument at its true strength

"`Tensor` and `Interactions` products are ... each a single correctly rounded multiply" holds for
order 2 only. Order 3 and a `Tensor` of a `Tensor` chain two or more multiplies. The real argument
is that each column is the same sequence of elementwise operations on the same input arrays
whatever other columns exist, and `einsum` with no summed index computes each output element on
its own. One theoretical exception remains: a SIMD body using `fma(a, b, 0)` and a scalar tail
using `a * b + 0` can disagree only in the sign of a product whose exact value is nonzero but
rounds to zero. It cannot arise for cosines or indicators. Say so rather than claim a proof
without exceptions.

### 12. Nit (witnesses). Scope the work guard

The profile's 69 evaluations include two made after `EPEstimator.fit` (in `_result`), while the
guard's `2F + 2` and `M + 2FM + 1` count inside `fit`. Say "inside `EPEstimator.fit`". Extend
the guard to `ep_fold_curve` (`2F + 2` per outer fold under CV) and, after finding 1, to the
fixed-size case.

### 13. Nit (witnesses, cells). Use weak references for "nothing retained", and drop a duplicate cell

Searching the pickled payload for the class names misses anything that pickling does not reach.
Register a weak reference to every `SieveDesigns` and `_FitState` created during a fit (patch
their `__init__`), then run `gc.collect()` and assert that all are dead after `fit` returns.
D2 repeats `default5`, which A3 already times; take it out of D2 or say that D2's three pairs are
A3's.

## Checks with no finding

- For every shipped nested type and composition tried (intercept on and off at each level, a
  `Constant` component or factor, level names resolved from the schema or carried in a
  non-sorted order, `Interactions` groups of order 2 and 3, `Tensor` term order with absorbed
  intercepts, size 0), the member read off the family equals its own evaluation in bytes,
  strides and flags. Name matching is safe within shipped types, because a duplicated name in the
  family returns `None`. `BSpline` is correctly excluded, and `UserBasis` is nested only in
  itself.
- `take(positions, axis=1)` gives the same C layout as `column_stack`. The full-width member
  returns the family array itself, which is the same layout.
- The held-out keying by identity is sound. `cross_validated_risks` builds one mapping per fold
  and passes it to every size, each fold has its own closure and list, and the list keeps the
  mapping alive, so an identity cannot be recycled.
- Reading the pieces once changes no warning, because `nuisance_pieces` emits none. Their
  computation is deterministic and is not mutated by its consumers (subject to finding 5).
- The `ep_own` stage is sound for this change. `_nuisances` is unchanged, and `_state` and the
  family evaluation fall outside it in both arms.
- K5b is bitwise by construction: the same function is called on the same nuisance fit, once
  instead of once per size.
- The "not taken" items (warm starts, shared cross-products, whole-sample evaluation sliced by
  rows) are correctly excluded under plan 2.1 M1 (a).
- Study impact (none, bitwise), the library decision (NumPy only) and rollback (one commit)
  are complete for a bitwise E component. The `ep_cate` study's `_curve_at(fit, size)` call
  still works with the optional third argument.
