# X139 implementation review B2 (PR B, narrow re-review of bafdd454)

Reviewer: implementation review (Opus), 2026-12-03. Scope: `git show bafdd454` in cleverly-tmle
(branch `claude/x139-pr-b`), read against `impl-review-B1.md`'s findings and its Remediation
section. Read-only. Nothing in cleverly-tmle was changed or committed.

Checks run:

- `test_longitudinal_stream.py`, `test_continuation_grid.py`, `test_continuous_longitudinal_exact.py`,
  `test_a_walked_node_frees_its_grid_sized_state`: 43 passed (18 s at `-n 3`).
- `test_continuous_longitudinal.py -k "kept_blocks or scheduled_visits_are_judged"`, the new guard
  unit test, `block_rows`, `retained`: 7 passed (61 s at `-n 3`).
- Scratch `mut_sched.py`: the "OR within a block only" mutation. It runs a per-block `scheduled`
  vector through `_grid_block` on the scheduled-visits fixture. The mutant's `visit_bound_share`
  is 0.024 against 0.150, and its frame differs, so the new test catches the mutation. Unmutated,
  the share is equal.
- Scratch `trim.py`: the kept-blocks in-sample fixture at `max_iter` 1 and 2, resident None, 0
  and 2. At `max_iter=1` (halving cap 2) every ladder is trimmed (8 of 8 shortened), and the
  frames are bitwise equal to the dense walk. At `max_iter=2` nothing is trimmed, and the frames
  are bitwise equal.

**Verdict: READY.** Every B1 major is fixed correctly. The stated non-fixes are justified. I found
no new defect that affects a result, memory or concurrency. The minors below are cheap and can go
in the same PR, but none blocks it.

## Per finding

**B1-1 (guard), fixed and correct.** `_memory.py:812-817`. When the whole walk does not fit,
`resident()` now always returns a count, capped at `self.blocks`. A count equal to the largest
node's block count runs `_streamed` with every block kept, at one state per block. The
`walk_blocks` docstring already describes that design. The prediction `streamed + count *
kept_block` matches the path taken. The unit test's numbers hold under `ALLOCATOR_MARGIN = 1.15`:
`int(70 * 1.15) / 1.15 = 69.57` gives 10 blocks, 60 ≤ 69.57; 31 gives (4, 30); 101 gives (None,
100). The test fails on the old early return.

**B1-2 (learner lock), fixed. No deadlock risk.**

- The lock is taken only around leaf calls into user code:
  - `GridHazards.cumulative`'s fallback (`_longitudinal_stream.py:125-127`);
  - the generic `hazards` call in `ContinuationModel.grid_hazards` (`_longitudinal_nuisance.py:786-789`).
- Neither region calls `for_blocks` or waits on another thread.
- The only other holder is PR A's nuisance `limited` (`engine.py:1592`), which wraps learner fits
  in a separate phase. No walk code runs inside it, so no thread holds the lock while it waits on
  a block thread.
- The RLock makes same-thread re-entry safe, for example a user learner that is itself built on
  a cleverly learner.
- Every other learner call on block threads is shipped code: Cox and stratified factors read from
  arrays, and the linear continuation path. `_linear_terms` returns `None` only for non-shipped
  members, so the lock never serialises shipped models.
- The `_UserCox`/`_UserContinuation` witness counts overlap inside the user methods. It reaches 1
  with the lock, and 4 without it, as the Remediation says. Coverage includes a user
  `continuation_learner` through the generic path (`CONTINUATION_CELLS` 2^15) at `n_jobs` 4.

**B1-3 (cost statement), fixed in the technical reference.** The user-guide sentence B1-3 asked
for is not there (minor B2-2).

**B1-4 (tests), partly fixed. The non-fixes are justified.**

- **The `u <= entry` zeroing (`longitudinal.py:1477`) is result-neutral for finite predictions.**
  I checked every reader of `state.continuation` in `_longitudinal_targeting.py`:
  - `node_curves`: the visit value enters only as `visit_value * exits[-1]`. The visit exit is
    zero at grid ≤ entry, because `jumps(..., closed=False)` and `visit_exit` multiply it. The
    `survival > 0` fallback cannot fire there, because survival is 1 at grid ≤ entry.
  - `node_scores`: `h = slot_weight * follow` is set to zero at grid ≤ entry (`_grid_block`). The
    `next_value` term reads `incidence` at `visit_at`, which is the row's stop, so it is after
    entry.
  - `node_direction`: the continuation direction is `h * (...)`, with `h` zero there. So the tilt
    leaves those cells at `lam / ((s+1)-s)`, and they are never read unweighted.
  - `soft_outcome`: `mass = before * exits[-1]` is zero there.
  - Everything is per `(row, u)` cell, with nothing summed across `u` before the weighting.
  - The exception: a user continuation learner that returns NaN or inf at `u <= entry`. Then
    `0 * NaN` would poison the soft outcome and `values`, and the zeroing prevents that (nit
    B2-5).
  - A mutation control cannot fail on finite learners, so leaving it out is right.
- **The full-ladder rejection is witnessed.** The `LADDER = 1` runs exist in both cases, and
  `halvings > 0` is asserted on the reference run.
- **The scheduled-visits test** (`test_scheduled_visits_are_judged_over_the_whole_node`) is sound.
  Its witness is on the factual judgment, but the result depends on the slot-design jumps. I ran
  the mutation (above), and the test's `visit_bound_share` assertion catches it.
- **Plan test 3's direct `_factual` witness is still missing.** I re-read `_factual`
  (`longitudinal.py:893-904`). Its contiguity assumption holds by construction:
  `observed_position = cumsum(~follow) - 1`, and `visit_observed` is built on `others` in row
  order (`:1417-1423`). Accepted as is.

**B1-5 (passes), fixed. Both changes keep results bitwise identical to `walk_node`.**

- **The `walk=False` branch** (`_longitudinal_stream.py:534-554`) gives the same record as dense
  `walk_node(walk=False)`:
  - parts and start from `node_rows` on the same `(problem, state)`;
  - the same `blocks.score`, statistic, `converged`, `standardized` and `history = [statistic]`;
  - steps and halvings 0.
  - The soft outcome is `soft_outcome` on the same built state, which `_soft(current)` rebuilt
    before. `node_rows` does not mutate the state.
  - `passes` is 1, as the dense formula `1 + 0 + 0` gives.
  - The per-thread peak does not grow: `node_rows`' temporaries are released before
    `soft_outcome` runs, and only `(c_b, P)` outputs are held.
- **The trimmed rungs** (`:571-577`) are exact.
  - The dense inner loop tries rung `e` if and only if `step / 2^e >= MIN_STEP` and
    `halvings + e < 2 max_steps`.
  - Both conditions are monotone in `e`, so the filtered list is a prefix, and
    `reach = 2*max_steps - halvings` is the cap's bound.
  - An empty list is the dense `while ... else: break`.
  - After a fully consumed trimmed ladder, the next iteration finds `sizes` empty and stops, as
    the dense loop would.
  - The halving by `2.0**e` is exact.
  - Verified bitwise at `max_iter=1`, where every ladder is trimmed (`trim.py`). But no committed
    test reaches the trim (minor B2-1).
- **Keeping `advance`'s recomputation is justified.** It is deterministic: the same `v`, `size`
  and state give the same candidate bit for bit, so results are unaffected. Caching the accepted
  rung would hold up to `LADDER` candidates per kept block until the decision, which the guard
  prices at one state. Fine.

**B1-6 (log lines), fixed** (`longitudinal.py:1803-1813`, `:1920-1924`). INFO level, as
`_chunked.py:1145` does.

**B1-7 (stratified pricing), fixed conservatively.** See minor B2-3.

**B1-8 (CI time), checked.**

**B1-9 (user guide), fixed.** See nit B2-4.

**The nits** are applied. The autouse dense fixture in the exact module and the local patch in
the B7 test close the low-memory-runner gap.

## New findings

**B2-1. minor: no committed test reaches the trimmed ladder or the `if not sizes` stop.**
`_longitudinal_stream.py:573-577`.

- Scenario: an off-by-one in `reach` (for example `- 1`, or `<=` against the cap) changes steps
  and halvings only near the halving cap or `MIN_STEP`. `max_iter=20` on the kept-blocks fixture
  never gets there, so the suite stays green.
- Fix: add `(0, 1, 4)` at `max_iter=1` to the in-sample kept-blocks runs (about 10 s; every
  ladder is trimmed there, measured) and compare it bitwise with dense at `max_iter=1`.

**B2-2. minor: B1-3's user-guide sentence is missing.** `docs/user-guide/run-time-and-memory.md:124`.

- The row now names the constructor keyword, but the guide says nothing about run time growing as
  n x M (quadratic on continuous times, linear on day times). That is the thing a user scaling
  this class needs.
- Fix: one sentence in the row or under it, linking `#cost-and-memory`.

**B2-3. minor: stratified learners are now priced at a curve per row, about `(J+2) n M` over all
nodes.** `_memory.py:907`.

- The bound is safe. But a fit using `StratifiedNelsonAalen` with few strata is now priced near
  the old n x M arrays, so it may be refused or streamed where it would fit. The technical
  reference (`continuous-time-longitudinal.md` "Cost and memory") says hazards are read "from
  each stratified learner's cell curves, rather than kept as `(c, M)` arrays per hazard", and a
  reader would infer they are cheap.
- The default library is Cox only, so the default fit is unaffected.
- Fix (either):
  - say in the docs that a stratified learner's curves are priced at one per row, because the
    strata are unknown before the fits;
  - or re-price after the nuisance fits from the actual cell counts. The guard runs before the
    learners by design, so the docs sentence is the proportionate fix.

**B2-4. nit: the user-guide prose and table disagree.** `run-time-and-memory.md:112`.

- The prose says "Two kinds of fit check their memory ... treatments over time (`LTMLE`, `SDR`,
  `IPSI`) and fits with exact event times". The table lists a third kind,
  `ContinuousLongitudinalTMLE`, which also checks before training.
- Fix: "Three kinds", or add "and treatments over time with exact event times, through the
  constructor".

**B2-5. nit: the zeroing at `longitudinal.py:1477` has no comment.** The Remediation shows it is
result-neutral for finite predictions, and that it guards against a user learner's non-finite
output at `u <= entry`. A later cleanup could remove it as dead. Fix: a one-line comment saying
it is a guard (zero weight there; keeps `0 * NaN` out of the soft outcome).

**B2-6. nit: the learner lock is held around `self.hazards`, which includes `stack`.**
`_longitudinal_nuisance.py:787-788`. That serialises the feature stacking on the generic path,
not just `model.predict`. Results are unaffected; it only costs threads. Narrowing the lock to
the `model.predict` call inside `hazards` would need a flag, so leave it unless the generic path's
threading matters.
