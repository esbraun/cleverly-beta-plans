# Fix-10 implementation review

**Verdict: merge after fixes.** Diff `0ffb28e5...3e4c0cf` on `claude/project-thread-sln0rg`, plan rev 2.2.

Counts: blocker 0, major 1, minor 3, nit 4.

## Verified, no finding

- **Plan conformance (check 1).** Every item of plan 1.1, 3.1, 3.2, 4.1 to 4.4 and 6 (except the OSP page, which waits for the regeneration) is built. Nothing outside the plan changed. `_STEP_SEARCH_XATOL` is removed with no alias.
- **Bit identity (check 1).** Base (worktree of `0ffb28e5`) and head were run on the same inputs and compared by exact `repr`:
  - `walk_loss` on 90 values: states A, B and C of the new test file, moved at t in {0, 0.05, 0.7, 3, -2} and by five random moves of scale 2 (bounded nodes, full and empty cells), each with `last_node` None, 1 and 2;
  - `walk_loss` on 12 values from `PointLaw("survival", 2)` with one and two causes, at the fit and under three random moves;
  - `solve_per_horizon` at horizon 2 with `step_bound=None` and with `step_bound=0.5, step_search=False`, one and two causes (logits bytes, trace, n_iter, failure, score);
  - point `step_search=False` walks at delta 0.05, 0.1 and 0.3 on `setting()`, the six reachability fixed-step fits, and the Newton walk.

  All identical.
- **Correctness of the slope and the step (check 2).**
  - The point slope `-sum w (y - p) Hd / total` is the derivative of the unclipped quasi-loss.
  - At the hazard site, `G = dN - h` holds at ordinary and full cells, and `G = (dN - l)/s - expit(theta)` at bounded nodes.
  - The `_clip_tangent` steps match `clip_logits`, including the ratio-keeping shift (`rate = m - m_top`), the right-sided `over`/`rising`/`falling` flags, the bounded-node exemption from the shift, and `-inf` held at 0.
  - The slope's `z` uses the same floating-point expression as `HazardState.moved`.
  - brentq is called only with `g(0) < 0 < g(delta)`. `rtol = 4 eps` is accepted by scipy >= 1.10. The cap of 200 is never reached (probe: 0 unconverged reports).
  - The descent check passes `L(0)` through `moved(0)`, which is idempotent on clipped logits. The halving loop is bounded at 64.
  - The rewritten exit applies under `step_search` only.
  - No path loops, moves the wrong way or returns NaN. A nan or non-negative `g(0)`, or a non-finite `g(delta)`, gives length 0, then `None` and a break.
  - Traced on the two-cause small law: 43 calls, 0 halved, 0 at the bound, 0 zero-length. Traced on the one-cause law at `tol=1e-16`: the walk floors at 2.6e-16 to 2.7e-16, ends with a zero length, and is labelled `line_search_exhausted`.
  - The declared rules and `iterate="best"` under a bound are untouched by the diff, and their tests pass.
- **Tests and mutations (check 3).** The changed files pass: 199 tests in 28 s at 4 workers. The slowest test takes 10.4 s (the two-cause stall control). The other suites of plan 4.5 pass: 606 tests, plus the slow `randomized-pilot` refit. My own mutations, applied through a session plugin with the dedicated controls deselected:
  - shift term dropped (`rate = m`): check 1 fails on A, B and C;
  - bounded `G` without `/ scale`: check 1 fails on B;
  - `mass=0.0`: the spy test and `test_a_two_cause_walk_converges_linearly` fail (see minor 2);
  - `loss=` dropped from the hazard call: the spy test fails;
  - the bounded loss search reverted at both sites: covered by the shipped controls, which pass.

  The reworked `test_step_bound.py` and `test_x22_derivative_strategy.py` test the exact step and the budget contrast, and no longer depend on the floor.
- **Doc claims (check 4).** I re-measured the doc table on head:
  - point search-on fits: 5, 5, 5, 8, 7 and 7 iterations;
  - `LTMLE` nodes, search on: 3 to 5 iterations, 4 of 4;
  - search off: 0 of 4 within 200;
  - declared rules: met in 0 to 5 iterations, point fits 0 or 1, and 3 of 4 nodes with search off.

  "Seven mutation controls" matches the test list. The 43 iterations match the test. The prose ledger test passes. ruff check, ruff format and mypy are clean. There are no em dashes.
- **Project rules (check 5).** No compatibility shim. Private helpers are not rendered, so numpydoc is unaffected. `itertools.pairwise` exists from Python 3.10. Every brentq argument exists from scipy 1.10.
- **Pattern (check 6).** No other loss-value line search with an absolute `xatol` remains in `src/`. The `scipy.optimize` users are `brentq` in the sensitivity modules (a root, not a minimiser), `root` in `mechanism.py`, `minimize` in `super_learner.py` and `linprog`. In tests, three uses remain, and none is a defect:
  - `tests/canonical/option_fixtures/stand_ins.py:178` keeps the bounded search on purpose, because it transcribes `tmle3`'s `optim` (parity at 1e-6);
  - `tests/studies/evidence/property_failures.py:2077,2200` (`xatol=1e-12*range`) are not step searches;
  - `tests/long_horizon_design.py:1744` is not a step search either.
- **OSP checker (check 7).** Clauses 1 to 5 match plan 5.2:
  - the in-cell columns are all 14 parquet columns: 11 exact and 3 bounded;
  - the `sha256` set equals the manifest's;
  - the failure-file names resolve to the three real files;
  - `configuration` holds no job count.

  I reran `controls --swap 40` at head `3e4c0cf`: all 8 controls behave as logged, exit 0. The logged run at `21a85d9` differs from head only in a docstring.

## Findings

### Major 1: the fixed-step relative-score range in the docs is wrong

`docs/technical-reference/point-treatment-tmle.md:907`. The row "`step_search=False`, any `max_iter` up to 1,000" now says $8\times10^{-4}$ to $10^{-2}$, and that range is not what the fits give. The six fixed-step fits of `TestRelativeReachability` give these values on head (bit identical to base):

| `max_iter` | relative score |
| --- | --- |
| 20, 300, 1000 | 5.2e-4 to 1.2e-2 |
| 19, 21, 99, 301, 999 | 3.6e-3 to 0.12 |

The walk alternates between two states. The edit changed a number for code this row leaves bit identical. The value 8e-4 matches no budget: continuous outcome with delta 0.01 gives 5.2e-4 at every even budget. The old "5e-4 to 1e-2" covered even budgets only.

Smallest fix: "a relative score of $5\times10^{-4}$ to $0.12$ on the point fits; it alternates between two values with the parity of the iteration".

### Minor 1: no test witnesses the tie-break of the top cause

`src/cleverly/longitudinal/hazard.py:1408`. The tie-break toward the largest move has no nonzero witness. I ran a mutant that breaks ties toward the smallest move (`m` replaced by `-m` in `ties`). It passes every non-control test in `test_hazard_step_slope.py` and `test_hazard_targeting_rules.py`: 38 passed.

The component matters at `t = 0` when two causes sit together at `high`, for example in a full cell with equal top hazards. If `m1 > m2 > 0`, the mutant drops cause 2's falling rate. That can flip the sign of `g(0+)` and end a walk with a false zero length.

Smallest fix: add a unit to state A, at a node that is not otherwise used, with two finite causes both at `HIGH` and moves `0.6` and `0.2`. Check 2 (the forward difference at 0) then fails under the mutant. Add the mutant as a control.

### Minor 2: the docstring's claim that no walk mutation catches `mass=0` is false

`tests/unit/test_hazard_targeting_rules.py:391`. The docstring of `test_the_hazard_step_checks_descent` says "No mutation of the walk carries this claim: with the mass set to 0 ... the walk still meets the count and rate gates". That holds for the one-cause gate only.

Under `mass=0.0`, `test_a_two_cause_walk_converges_linearly` fails: a window cut of 4.1 against the gate of 6.5 (8.4e-10 to 2.1e-10). The implementer's reported deviation is therefore partly wrong.

Smallest fix: reword the sentence to say that the two-cause window gate does fail, with a cut of 4.1 against 6.5. That margin is too thin to make it a control, so the spy remains the witness.

### Minor 3: the checker cannot tell a run on the old code from a correct one

`rows/Fix-10/check_osp_regeneration.py:225` (clause 3) and `:294` (clause 5). Two cases pass for the wrong reason or are never exercised:

- The baseline artifacts, restamped with the head commit and a clean tree, pass every clause. Clause 3 accepts a cell in which 0 rows moved, so a run whose bounded step never took effect passes. The correct run moves about 96% of the cell (385 of 400 in the swap control). This is the "term that vanishes at the truth" case of CLAUDE.md.
- No control exercises clause 5's commit-name check or its clean-tree check.

Smallest fix:

- In clause 3, require that at least 50% of the cell's rows moved in `estimate`, and print the count.
- Add two controls: committed artifacts restamped with the head commit (must fail clause 3), and `cleverly_worktree_clean=false` (must fail clause 5).

### Nit 1: the round-off floor is the point walk's, not every walk's

`docs/technical-reference/point-treatment-tmle.md:912`. "a round-off floor near $10^{-17}$" is the point walk's floor: 4.2e-18 to 8.0e-18, from the docstring of `test_the_walk_falls_to_the_round_off_floor`. The same paragraph goes on to the hazard walk, whose floor is 2.6e-16 (measured). Say "near $10^{-17}$ on the point walk and $3\times10^{-16}$ on the hazard walk".

### Nit 2: the brentq call count in the comment is stale

`src/cleverly/fluctuation/iterative.py:932`. "The measured searches took 5 to 31 slope evaluations" is out of date. The two-cause small law reaches 48 `function_calls` (6 to 48 measured), which is still well under the cap of 200. Update the range.

### Nit 3: the comment on `NEW_EXIT` describes the old exit

`tests/unit/test_step_bound.py:525`. The `#:` comment on `NEW_EXIT` reads "The exit ... before the search was exact", but the constant holds the new exit. It belongs to `SHIPPED_EXIT`. Swap or reword it.

### Nit 4: the plan's slow-test command selects nothing

Plan 4.5 gives `-k randomized_pilot`, which deselects every test (exit 5), because the test id is `randomized-pilot.ipynb`. Use `-k randomized`. With that selection the refit passes on head. Record the corrected command in the handoff, so that the exit-5 run is not read as a pass.
