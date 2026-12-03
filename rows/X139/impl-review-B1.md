# X139 implementation review B1 (PR B)

Reviewer: implementation review (Opus), 2026-12-03. Scope: `git diff
origin/claude/project-thread-fq426a..claude/x139-pr-b` (7 commits, 1207b1b9 head), read against
plan section 11 (rev 3.2) and `plan-review-4.md`, CLAUDE.md and `docs/architecture-invariants.md`.
Read-only; no file in cleverly-tmle was changed.

Checks run:

- `tests/unit/test_longitudinal_stream.py`, `tests/unit/test_continuation_grid.py`: 8 passed (7 s).
- `tests/unit/test_continuous_longitudinal.py -k "kept_blocks or memory_guard or kept_block_costs
  or frees_its"`: 6 passed in 260 s wall at `-n 3`. That is about 527 s of test time:
  kept-blocks cross-fit 177 s, guard 2 x 90 s, kept-block price 89 s, kept-blocks in sample 80 s.
- Scratch script (`/tmp/claude-0/.../scratchpad/ladder.py`): the kept-blocks fixture (n 160,
  `NODE_CELLS = 2**14`). In sample it ran 42 ladders, 22 of them accepted at a rung above 0, and
  none rejected a full ladder. The whole frame was bitwise equal at resident None and 0. The
  mutation "always accept rung 0" changed psi in every row. With `LADDER = 1`, which forces every
  rejection into a second pass, the frame was still bitwise equal between None and 0. So the
  second-pass branch is correct, but no committed test reaches it.

**Verdict: REVISE.** The core claims hold:

- The streamed walk reproduces `walk_node`'s accept and reject sequence, and is bitwise across
  kept-block counts and `n_jobs` on the Cox fixture.
- The partition depends on dimensions only.
- `GridHazards` keeps the Cox and SNA factors from today's call rows.
- The `walk_node` frees do not change results.

Two defects need fixing before the PR:

- The guard's `resident()` can choose the four-state dense walk when only the one-state streamed
  walk fits.
- Node construction now runs non-shipped learners on threads without `_LEARNER_LOCK`.

The cost statement B8 promised is missing from the docs, and several plan tests are missing.

## Ladder semantics (claim 2): verified

`_streamed` (`_longitudinal_stream.py:539-586`) against `walk_node`
(`_longitudinal_targeting.py:670-697`):

- Same outer condition.
- Same `v = metric @ score / length`, and `length == 0` gives converged.
- Accept means finite and `< length`. `ladder_decision` rejects on `not isfinite or >= length`,
  which is the same rule, NaN included.
- Halving is `step / 2**e`, which is exact for powers of two, the same as repeated `/= 2`.
- After an acceptance the step doubles and is capped at `initial_step`.
- The inner condition is checked before each trial (`halvings < 2*max_steps`, `step >=
  MIN_STEP`). `steps < max_steps` is constant inside the inner loop.
- A fully rejected ladder continues from the same state. `consumed < LADDER` without an
  acceptance gives the dense `else: break`.
- `history` is appended only after an acceptance.
- `standardized` and the initial statistic use the same expressions.
- The score is `unit_weight @ parts / total_weight` on identically committed `(c, P)` arrays.
- The replay uses the same `node_direction` and `tilt` calls on the same block bounds as the dense
  `_direction` and `_evaluate`, whose `_blocks` now calls `node_bounds`. The node source passes
  `(J, U, B)` from the same sizes, so the partitions coincide.

## Findings

### Major

**B1-1. major: `LongitudinalMemory.resident` walks the node whole when every block fits as
kept blocks. The whole walk costs about three more node states, so the fit runs above its budget.**
`src/cleverly/survival/_memory.py:812-818`

- Code: `count = min(int(free // kept_block), blocks)`, then `if count >= self.blocks: return
  None, self.whole`. That branch is reached only after `self.whole <= budget` has failed.
- Scenario: `whole = 100`, `streamed = 10`, `kept_block = 5`, `blocks = 10`, budget (after
  `ALLOCATOR_MARGIN`) `= 70`. Then `count = min(12, 10) = 10`, and the method returns `(None,
  100)`. The engine runs the dense walk predicted at 100 under a 70 budget.
- This is not an edge case. `whole - (streamed + blocks * kept_block)` is about `3 c state_row`,
  so every budget in that band hits it. L2 ("admitted under 13 GiB") may land there.
- The `walk_blocks` docstring (`_longitudinal_stream.py:371-373`) states the opposite design: "A
  count streams the node even when every block fits in it".
- No test covers it: the guard tests force `resident` through `forced`.
- Fix: return `(self.blocks, self.streamed + self.blocks * self.kept_block)` in that branch.
  Add a unit test on `LongitudinalMemory.resident` with a budget between the all-kept streamed
  peak and `whole`.

**B1-2. major: node construction now calls non-shipped learners on worker threads without
`_LEARNER_LOCK`.**

- Call sites:
  - `src/cleverly/survival/_longitudinal_stream.py:125` (`GridHazards.cumulative`, any learner
    other than Cox or SNA);
  - `src/cleverly/survival/_longitudinal_nuisance.py:785` (`ContinuationModel.grid_hazards`
    generic path, a user `continuation_learner`);
  - reached from `_NodeSource.sweep` (`longitudinal.py:925`, `:942`) and `build` (`:998`, through
    `for_blocks` in `_assemble`, `evaluate`, `ladder`, `_soft`).
- Before PR B, `_node_base` and `_continuation_input` ran serially, and only the walk was threaded.
  User hazard and continuation learners are admitted with `cross_fit=True` (C13 refuses only in
  sample).
- With `n_jobs > 1`, two threads now enter one fitted user model at once. C2's `HazardSource`
  (`_chunked.py:1388`) and the PR A nuisance jobs hold `_LEARNER_LOCK` for exactly this case.
  Plan 11.3 B2 "Threads" requires it here too.
- No test fits a user learner with `n_jobs > 1`. The kept-blocks test uses Cox only and the
  default continuation (linear path).
- Fix: wrap the fallback `cumulative_hazard` call and the generic `self.hazards(...)` call (or
  `model.predict` inside it) in `with _LEARNER_LOCK:`. Add a test: a user hazard learner and a
  user continuation learner, `n_jobs` 1 vs 4, resident None vs 0, bitwise. That also covers plan
  test 1's "user `continuation_learner` path ... bitwise across resident and n_jobs".

**B1-3. major: B8's cost statement is missing.**
`docs/technical-reference/continuous-time-longitudinal.md:254-276`

- Plan 11.1 says PR B "documents C-1's exponent as the estimator's cost on its grid". B8 lists:
  about 1.65 n M cells per regime, M the number of distinct event, visit and horizon times,
  day-resolution times bound M, and the measured rate (about 5 us per cell).
- The new "Cost and memory" section describes memory and blocking only. It says nothing about run
  time growing as n x M, or quadratically on continuous times.
- That limit is the main thing a user scaling past 4k rows needs to know. It is also why the
  class engine and windows were dropped.
- Fix: add the paragraph, linking the L-cell measurements when they land. Add one sentence to the
  user guide row.

### Minor

**B1-4. minor: plan 11.5 tests missing or weaker than specified.**

- Test 1: no mutation control for the `u <= entry` zeroing in `_continuation_block`
  (`longitudinal.py:1449`).
  - `_ZeroContinuation.grid_hazards` is not exercised.
  - No full-fit test runs the generic path (see B1-2).
- Test 2:
  - No fixture rejects a whole ladder and starts a second pass. Measured above: 0 of 42 ladders
    in sample. The branch is correct under `LADDER = 1`, but no committed test reaches it.
  - No assertion shows the fixture has a halving, which the "first rung" mutation in the docstring
    depends on.
  - No `scheduled_visits` cross-block fixture with the "OR within a block only" mutation. The
    edited cross-fit witness (`test_continuous_longitudinal.py:809-810`) cannot catch that
    mutation: the PositivityWarning still fires.
- Test 3: no test compares node exits bitwise with pre-PR code for Cox and SNA on a fixture with a
  non-follower visit hazard and fold groups (m-a). The `_factual` `observed_position` slicing
  (`longitudinal.py:899-905`) has no direct witness, though the code reads correctly. Only
  `retained` is checked against today's computation.
- Fix:
  - Add a ladder-rejection witness: patch `S.LADDER = 1` and compare against dense, or pick a
    fixture with a long rejection run.
  - Assert `halvings > 0` in the kept-blocks test.
  - Add the scheduled-visits block fixture.
  - Add a node-exits comparison using the removed `_cumulative` formula inline, as
    `test_longitudinal_stream._today` does.

**B1-5. minor: wasted ladder pass, and doubled builds when `walk=False`.**
`_longitudinal_stream.py:553-555`, `:587`

- When a fully rejected ladder leaves `halvings >= 2*max_steps` or `step < MIN_STEP`, the loop
  still calls `ladder()`. That rebuilds and replays every non-kept block and evaluates four rungs,
  only for `ladder_decision` to return `consumed = 0`.
- With `walk=False` (the initial pass and every cross-fit training pass), `evaluate()` builds each
  non-kept block and `_soft` builds it again.
- `advance` recomputes the accepted direction and tilt on kept blocks. C2's `keep` reuses the
  accepted candidate instead.
- Results are unaffected. Each costs a pass that L2s's 4x bound must absorb.
- Fix:
  - Test the inner condition before `ladder()`.
  - Compute `soft` in the evaluation pass when `walk` is false.
  - Optionally keep the accepted rung's candidate for kept blocks.

**B1-6. minor: plan B6's log line is not implemented.** `longitudinal.py:1772`

- `self.predicted` is stored and never read. No log names the predicted cells, the predicted time
  or `resident`. `passes` and `replayed` are counted but not surfaced either.
- L2s needs the pass and replay counts.
- Fix: emit a debug log line, or record the counts where the runner can read them.

**B1-7. minor: stratified Nelson-Aalen curves are priced at most one block per hazard, but kept
for every cell.** `_longitudinal_stream.py:95-98`; `_memory.py` (`light += ... min(c, block) * M`)

- `GridHazards` always keeps `hazard_cells` curves `(cells, M)` per hazard per node.
- With a `by` column of many levels, cells approach the training rows. That brings back the n x M
  array the PR removes, while the guard prices one block. Plan X1's fix said keep the cells only
  while they number at most a block.
- Fix: fall back to per-block prediction when `len(curves) > block rows`, or price `cells * M`.

**B1-8. minor: new tests cost about 530 s of fast-suite time** (measured above). Check them against
`tests/ci-budget.json` (`unit_seconds` 1500 per group) and the load groups. The cross-fit
kept-blocks case alone is 177 s. Fix: run the whole-result comparison only at `(None,1)`, `(0,4)`
and `(2,1)`, or reduce max_iter or n, and keep the five-setting sweep in sample.

**B1-9. minor: user-guide row and text.** `docs/user-guide/run-time-and-memory.md:112-115`

- The paragraph now lists `ContinuousLongitudinalTMLE`, but it still says "Pass
  `max_memory_bytes=` to `estimate`". This class takes the keyword in its constructor and is not
  dispatched by `estimate`.
- The edited line is about 120 characters, over the docs' wrap width.
- Fix: name the constructor keyword for this class and rewrap.

### Nits

- `test_continuous_longitudinal.py:1027`: the docstring says the whole walk is "priced at five node
  states". The code (`_memory.py`, `walker = 4 * block_state`; `whole_walk = 4 * c * state_row`),
  the `walk_node` comment and the docs all say four. Also record the plan deviation from five
  (N1), which the `del` frees justify, in the PR body or the plan.
- `ContinuationModel.grid_hazards` docstring: "`a_i = x_i . w_x` for all rows in one product". The
  engine calls it per node block, so `a_i` is per block, not per whole node as plan 11.2 said.
  This is harmless under the fixed partition. Say "the call's rows".
- `_NodeSource.sweep` and `build` docstrings lack `Parameters` and `Returns`. The module is
  private, so numpydoc validation likely skips it, but `.claude/rules/docstrings.md` asks for the
  form.
- `test_soft_outcome_chain` and `test_a_walked_node_frees_its_grid_sized_state` spy on
  `walk_node`, so they assume the dense path (resident None from free memory). On a low-memory CI
  runner they would fail with a KeyError or on the count assert, not pass silently. Forcing
  `resident=None` through the `forced` seam makes that explicit.
- The mutation moves in `test_censoring_weight_at_the_slot` and `test_soft_outcome_chain` still
  test what they claim. The first swaps the slot design for the observed design in every censoring
  `GridHazards` and `retained` call, including `_past_cap`, as before. The second feeds the
  initial fit's block state to `soft_outcome`. No thresholds were loosened.

## Not in scope here

The 11.6 equivalence check (PR A merge vs PR B) and L1-L5 must still run on the PR B head. This
review covers only the across-settings bitwise claim and the code reading of the
rounding-against-today claim.

## Remediation (tmle bafdd454)

1. Fixed: `resident()` returns the block count (streaming) whenever the whole walk does not fit; unit test `test_the_guard_streams_whenever_the_whole_walk_does_not_fit` (old code returns `(None, 100)` there).
2. Fixed: `_LEARNER_LOCK` around `GridHazards.cumulative`'s user-learner call and the continuation's generic `hazards` call. The cross-fitted kept-blocks test now fits user learners for every hazard and the continuation (`CONTINUATION_CELLS` 2^15, n 100), runs (None,1), (0,4), (2,4, LADDER 1), and asserts no two user-learner calls overlap; with the lock removed the counter reaches 4 (verified).
3. Fixed: cost statement (about 1.65 n M cells per regime per pass, a few us per cell, linear on day times, quadratic on continuous times, no exact walk over fewer cells).
4. Partly: full-ladder rejection witnessed (a LADDER=1 run in both cases, bitwise); halving witness asserted; scheduled visits judged over the whole node (`test_scheduled_visits_are_judged_over_the_whole_node`, witness that per-block judgment differs). Not added: the `u <= entry` zeroing mutation, because the zeroing is result-neutral (the continuation at u <= entry is weighted by zero visit mass: the row's exits are zero at or before its entry), confirmed by removing it (exact module unchanged); `_ZeroContinuation.grid_hazards` returns zeros only for nodes without training rows. The 11.2 hazard-level bitwise claim with fold groups is `test_retained_is_one_calls_product_for_any_block` (Cox and SNA, two groups); `visit_observed` uses the same `GridHazards`.
5. Partly: unreachable rungs trimmed (no ladder pass after the dense loop's condition fails; rungs below MIN_STEP or past the halving cap not evaluated); a pass without steps builds each block once (scores and soft outcome together). Kept: `advance` recomputes direction and tilt for kept blocks; caching the accepted rung would keep LADDER candidate states per kept block, which the guard prices at one.
6. Fixed: log lines (walked cells per pass, 5 us time estimate, predicted peak, kept blocks; passes and replays at the end).
7. Fixed: stratified curves priced at one per row per hazard (strata unknown before the fits).
8. Checked: module serial time 294 s (budget 1,500 s per group); the cross-fit kept-blocks case is now 41-47 s.
9. Fixed: the user-guide row names `ContinuousLongitudinalTMLE(max_memory_bytes=...)`; the class removed from the `estimate` sentence.
Nits: wording to four states; `grid_hazards` docstring; `sweep`/`build` numpydoc sections; walk_node spies force the dense walk (autouse fixture in the exact module, local patch in the B7 test).
