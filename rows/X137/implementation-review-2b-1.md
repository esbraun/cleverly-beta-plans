# X137 part 2b: implementation review 1 (adversarial)

Scope: the diff `claude/project-thread-4ejr6p...claude/x137-part2b` (E1 blocked prediction, E2
two-state walk, E3 in-place clip, E4 shared `held_ones`, E5 read-only plan arms), its witnesses,
and sections 3-5 of `plan-f5-residuals.md`. Section 0 (how memory is judged) is taken as settled.
The pooled A/B hashes and the traced measurements were not redone.

Checks run: `pytest -q tests/unit/test_survival_memory.py tests/unit/test_hazard_full_cells.py
tests/unit/test_longitudinal_pooled_censoring.py`, 80 passed. Probe scripts are in `/tmp/r2b/`
(`stack.py`, `sweep.py`, `lr2.py`, `lr3.py`, `probe.py`, `probe3.py`).

## Verdict: READY AFTER FIXES

E2-E5 are correct and bit-identical. E3 matches the shipped clip element for element, including
NaN, +inf, -inf, over-bound rows and bounded nodes, and it keeps memory order. E1 is bit-identical
for every shipped learner when BLAS runs single-threaded, which is what the A/B and the section 3
harness measure. It is not bit-identical under multi-threaded OpenBLAS (R1), and nothing proves
that E1 cuts any memory (R2). Neither finding needs a code redesign. Both need a stated contract
and witnesses.

## Findings

### R1 (major): blocked prediction is not bit-for-bit under multi-threaded BLAS

Location: `src/cleverly/estimators/_nuisance.py:1474-1488` (`predict_design`),
`src/cleverly/longitudinal/pooled_hazards.py:205-210` (`predict_block`), and the plan's E1 claim
and section 3.

OpenBLAS divides a gemv/gemm's rows among its threads according to the matrix's total row count.
Changing that count moves which rows fall in an unrolled group and which in the tail, so a row's
dot product can change in its last bit. A 65,536-row block has a different count from the whole
stack.

I fed cleverly's own `StackedRows.block` to sklearn `LogisticRegression.predict_proba` with 24
columns, 4 OpenBLAS threads (SkylakeX), and stack sizes from 131,075 to 196,730. Blocked
predictions differed from whole-stack predictions in 0-3 rows (C order) and 1-4 rows (F order),
each by 1 ulp (`/tmp/r2b/stack.py`). With `OPENBLAS_NUM_THREADS=1` every case gave 0 mismatches.
Shifting the base address changed nothing, so alignment is not the cause.

Every learner that goes through BLAS is affected: GLM, LogisticRegression, `_l1_logistic`, and
the SuperLearner meta-combination. Tree learners (HGB, RF, the boosters) predict each row on its
own and are unaffected.

The A/B (`part2b/pooled_ab.py`, X145 harness default `blas_threads=1`) cannot see this, and
neither can the witness at `tests/unit/test_survival_memory.py:196`. My end-to-end LTMLE probes at
n up to 39,347 happened to show 0 mismatches. The effect is rare, but it is real.

Fix: state the contract precisely in the plan, in the `predict_block` and `predict_design`
docstrings, and in the test module docstring. Results are bit-identical with single-threaded BLAS
or an integer thread limit. Under unlimited BLAS threads, linear learners may move in the last
digit, the same class of change `_threads.py` already documents for `n_jobs`. Then do one of two
things:

- add one A/B cell with unlimited threads at an odd stack size above one block and report the
  maximum absolute difference of estimates and influence curves; or
- waive that cell in the plan with this reason.

Do not claim "bit-for-bit for every learner" without that qualifier.

### R2 (major): no witness shows that E1 reduces memory

Location: `tests/unit/test_survival_memory.py:196-227` and `:511-541`.

- The equality witness patches `predict_block` to 16 and still passes when blocking is removed
  entirely (whole-stack prediction gives the same values). So it proves equality, not blocking.
- The memory tests use the `wide` fixture (n=3000 x 8 nodes = 24,000 rows), which is below one
  65,536-row block. `POOLED_BOUND` is therefore measured on the unblocked path and cannot fail if
  E1 regresses.

Fix (either is enough):

- (a) Add a tracemalloc test with `predict_block` patched small (for example 1,024) on a one-fold
  pooled fit. Bound it tighter than one stack, and use as the mutation control
  `monkeypatch.setattr(StackedRows, "predict_block", 10**9)`, asserting that the control exceeds
  the bound.
- (b) Cheaper: patch `StackedRows.rows` so that `rows(None)` raises when the stack exceeds
  `predict_block`, with `predict_block` patched small. This shows that no whole stack is
  materialised for prediction.

### R3 (minor, bordering major): `np.concatenate(parts)` holds the predictions twice

Location: `src/cleverly/estimators/_nuisance.py:1484-1488`.

All parts stay alive while their concatenation is allocated, so prediction peaks at 2 x (nT,)
floats per design: about 0.8 GB per design at 1M subjects x 100 intervals. That is small next to
the stack the change removes, but it is avoidable.

Fix: preallocate `out = np.empty(n_rows)`, write `out[start:stop] = model.predict(...)` per block,
and return `out`. The bits are unchanged because each block's call is the same.

### R4 (minor): the `moved()` witness is blind to the mutations that matter

Location: `tests/unit/test_survival_memory.py:731-738`.

The `moved()` half of `test_the_in_place_clip_is_the_shipped_clip` uses one cause (J=1) and no
`node_bounds`. With J=1 the over-bound shift reduces to the clip itself, so the shift branch of
`_clip_logits_into` never decides anything. The test does not catch:

- `_clip_logits_into(logits, self.logits, ...)` (wrong `eta` argument);
- dropping `self.node_bounds` / `bounded` in `moved` (`hazard.py:1145-1159`);
- applying the -inf restore before the clip.

The extra monkeypatch at `tests/unit/test_hazard_full_cells.py:367-372` is legitimate: it keeps
that test's per-cause mutation reaching `moved()` now that `moved()` uses the in-place helper.

Fix: in the `moved()` part, use J>=2, a delta that pushes some rows' maximum logit above
`bounds[1]`, and a state built with active `node_bounds`. Compare against the shipped expression
with the same `bounded`. Confirm the test fails under each mutation above.

### R5 (minor): E2, E4 and E5 have no witnesses

Locations: `src/cleverly/longitudinal/hazard.py:3958-3970` (E2),
`src/cleverly/longitudinal/sequential.py:1684-1695` (E4),
`src/cleverly/longitudinal/regimen.py:1182` and
`src/cleverly/longitudinal/estimator.py:1631-1651` (E5).

Their correctness holds by inspection. `direction()` returns a fresh array, so `step *= dx` is
safe. Every reader of `held_ones` only reads it, and an in-place writer would raise rather than
corrupt. But nothing would notice if any of them were reverted.

Fix: add unit tests that check:

- held and no-censoring factors in a fit are one shared, non-writeable object
  (`is` identity across plans and nodes);
- `_resolve_plan` returns read-only static arms;
- `_frozen_plans` keeps a read-only owndata array by identity, copies a writeable array or a view,
  and leaves the caller's array flags untouched;
- optionally, a tracemalloc bound on `walk_curve` holding two states, with the old
  three-temporary form as the control.

### R6 (minor): E5 relies on `encode_assignment` returning a fresh array, and a comment overstates

Locations: `src/cleverly/longitudinal/regimen.py:1180-1182` and
`src/cleverly/longitudinal/estimator.py:1641-1642`.

`_resolve_plan` freezes the array it receives. Today `data.encode_assignment`
(`src/cleverly/longitudinal/data.py:4159-4239`) always returns a fresh `np.zeros` buffer, so no
user array is frozen. A future fast path that returned the user's array (for example an
already-encoded 0/1 plan) would silently make the user's array read-only.

Separately, the comment "no reference can write to them" is not strictly true: any holder of an
owndata array can call `setflags(write=True)`.

Fix:

- Freeze only when `values.flags.owndata` is true and `values` is not the caller's object, or
  document the freshness requirement on `encode_assignment`. A one-line test covers it: a user
  ndarray plan stays writeable after a fit.
- Reword the comment to "no cleverly code writes to them".

### R7 (minor): the `predict_block` docstring gives the wrong reason

Location: `src/cleverly/longitudinal/pooled_hazards.py:208-209`.

"A multiple of 8, so every row keeps its byte offset modulo 64" controls only offsets relative to
the block. Absolute alignment of the freshly allocated block is not controlled, and my probes
showed that alignment does not decide the bits anyway. What decides them is the row partition
(R1).

Fix: drop the alignment rationale, or replace it with the R1 contract.

### R8 (major, plan sections 3-5): the records measurement can count bytes that existed before the fit

Location: `/home/user/cleverly-beta-plans/rows/X137/part2b/retained.py:50-67`.

`peak` is measured from `base`, taken after the frame and the study were built. `records` is
everything reachable from the result, minus the panel only. If the result reaches the
`CausalStudy` or the input frame (`ctx.frame`; the survival route builds
`cleverly.CausalStudy(ctx.frame, ...)`), those pre-fit bytes are added to `records` but were never
in `peak`. `excess = peak - records` then comes out too low and over-credits the change. The count
also includes reachable arrays outside section 0's per-node record definition.

I did not confirm whether the result reaches the frame. This is an unverified risk, but it moves
the judged number directly.

Fix:

- Count only buffers whose allocation traceback lies inside the traced fit: take the snapshot with
  `tracemalloc.get_object_traceback(base_array)` non-None while tracing is active, or record
  `id()`s of the arrays alive before the fit and exclude them.
- Have the script print the counted arrays by kind (node record, influence curve, plan, factor,
  other), so the reader can check them against section 0.

### R9 (minor, plan): report raw peak beside the judged excess

E4 (if the result keeps the factors) and part of E5 shrink arrays that are both in the peak and in
the records. They lower peak and records equally, so the judged excess does not move, and section
4 could read them as having no effect.

Fix: report raw peak, records, and excess side by side for before and after, and attribute each
change to the column it moves.

### R10 (minor, plan): acceptance is missing gates

Section 5 should also require the fast suite (`pytest -q -n auto --dist loadgroup`) and
`nox -s docs` to pass, and `python -m tests.docs_impact` to come back clean or properly waived.
Note in the plan that the default-library A/B ran cross-fit off only, and that the L0 cells
covered cf0 and cf1. Judging the pooled one-fold cells at blocked sizes is otherwise sound.

## What was checked and found sound

- E3: matches the old values element for element for NaN, +/-inf, over-bound and bounded nodes,
  and memory order is preserved (`np.array(..., copy=True)` keeps order K). One caveat:
  `logits[np.isneginf(self.logits)]` at `hazard.py:1158` assumes `delta` does not broadcast
  `self.logits` to a larger shape. That holds for every caller today.
- E2: `step` is fresh, `candidate` is not used after the loop, and the bits are the same.
- E4: every reader copies or only reads, and line 1906 forms new products.
- E5: there are no writes to plan values anywhere (grep).
- `block()` returns rows in order and in the stack's memory order (C/F). It is covered by the test
  at `test_survival_memory.py:184`.
- Fold gather through `rows(rows[start:stop])` scatters correctly. It is covered for folds 1 and 3.
