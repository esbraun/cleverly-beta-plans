# X106 J2e implementation review: one clever-weight base per regimen

Stage: implementation review (independent reviewer, 2026-11-19). Reviewed: `git diff 51e1f9a..HEAD`
on `claude/x106-part-j2e` (worktree `/tmp/claude-0/wt_j2e`, 5 commits, `7222fe3`..`8503079`)
against plan rev 5 and "Rev 5 changes after the design review" in `comparison-plan.md`, and
`design-review-j2e.md`; the mutation log `/tmp/claude-0/j2e/mutations.log`; and the bitwise
harness in `evidence/2026-11-19-j2e/`. Nothing in the implementation was edited.

## Verdict: REVISE

The source change is correct and, as far as I can reason through the code, bitwise at every kept
column. The bitwise run that finished during this review agrees (18/18 cells `yes`, normalised
counts equal and positive in both arms). One mutation control is recorded as caught when no
value test caught it (finding 1). That leaves the single-node per-regimen base with no nonzero
witness, which CLAUDE.md and design finding 11 require. The fix is a small test and a re-run.
Everything else is should or minor.

## What I checked and found sound

- **Same values at columns < horizon.** Every base is the old per-record expression built once,
  with the same operands and dtype. Each record then takes `base[:, :t]` instead of zeroing the
  tail. Single node `hazard.py:4261` and multi-node `4259` (`np.array(carried[r], dtype=float)`,
  an owning copy). Backward `hazard_backward.py:1633`: `at_risk` and `weight` are fixed for the
  pass. Drift `drift.py:1475`: `view` and `bounded` are fixed per plan, and `bounded` is built
  before the plan loop. Separable `separable.py:1224-1240`: `factual` is hoisted, and
  `state.survival` is a field set once in `__post_init__` (`separable.py:359,371`). `composed` is
  pure (`440-469`) and `before` depends only on `levels`. Collaborative `collaborative.py:2355-2361`
  slices `at_risk` and `inverse_observed()` before an elementwise multiply and `where`, which is
  the same IEEE operation on each kept entry. No reduction is reordered anywhere.
- **Aliasing.** `frozen` (`_fit_cache.py:112`) only flips the flag of the array it is given, and
  every such array is new (`np.where` output or an `np.array` copy). `inputs.at_risk`, `carried`,
  `bounded`, `weight` and `view.at_risk` are never frozen or written. A grep of `src/` and
  `tests/` finds no write into `hazard_clever` or into a `ScoredNode.clever` (the column view
  that `scored_nodes` returns, `sequential.py:1008-1010`). The one hit,
  `test_longitudinal_fit_cache.py:169`, writes into an iterated-mean `steps[0].clever`.
  `tests/studies/` and `tests/canonical/` hold no use of the field.
- **Memory kept alive.** A record keeps only its regimen's `(n, T)` base. Separable's `bases`
  dict and `factual` are locals, so no record is wider than on main, and collaborative records
  are narrower.
- **Keying.** Separable keys by the ordered tuple `target.levels`. `(0, 1)` and `(1, 0)` get
  different bases. Two labels with equal levels (static `a0` and `zero`, both `(0, 0)`) share one
  base, which is correct because the base reads only the levels and the final state. The test
  covers both.
- **Normaliser** (`child.py:77-88`, `bitcells.py:57-68`). It is applied inside `feed` to every
  `RegimenFit.hazard_clever`. Kept columns are hashed by dtype, shape and bytes. A baseline tail
  that is not exactly zero, NaN included, raises. It cannot hide a difference in a kept entry.
  Candidate detection uses `hasattr(hazard, "frozen")`, and `51e1f9a`'s `hazard.py` has no such
  name. If detection went wrong it would raise or skip the read-only check, and could not hide a
  value difference.
- **Tests:** `test_hazard_clever_views.py`, `test_boundary_node_variance.py`,
  `test_hazard_time_varying.py` and `test_hazard_time_varying_multinode.py` give 179 passed at
  `-n 2`. Ruff check and format are clean. The fixtures are seeded (`_random_panel` uses
  `default_rng(0)`, and the laws are exact).

## Findings

1. **blocking: the single-node "base from `r = 0`" mutation was caught by the anchor check, not
   by any value check.** The script (`mutate.py`, `hazard_base_r0_single`) rewrites
   `q[r][:, None] * inverse, 0.0)`, which is the exact source anchor that
   `test_boundary_node_variance.py:960-972` requires once. I re-ran the mutation on a scratch copy
   (`tests/unit/test_hazard_clever_views.py`, `test_hazard_time_varying.py`,
   `test_hazard_survival_law.py`, `test_hazard_mtp.py`, `test_boundary_node_variance.py`). The
   result was 2 failed, 247 passed, and both failures are
   `test_a_wrong_clever_weight_scale_is_caught[...]` with
   `AssertionError: the mutation anchor occurs 0 times in _cell_fits`
   (`tests/unit/_source_mutation.py:46`). For a static fit, `q_observed()[r]` is the indicator
   of arm `r` (`hazard.py:670-678`). The mutation therefore gives regimen `a1` the weights of the
   `a0` rows, and nothing in the fast suite notices. `_check_views` sees distinct buffers either
   way. Required: (a) add a nonzero witness to
   `test_a_single_node_hazard_fit_shares_one_base_per_regimen`, modelled on the drift test
   (`:191-198`): each static arm's base has nonzero rows, and every one of them has observed `A`
   equal to that arm. (b) Re-run the control with a mutation that keeps the anchor, for example
   `q = inputs.q_observed()` changed to `q = inputs.q_observed()[[0] * len(plans)]`. (c) Make
   `mutate.py` record the names of the failing tests (`-rf`), so a spurious catch is visible.
   Replace the log line.
2. **should: the normaliser self-test crashes on the baseline arm and is weaker than design
   finding 3(c).** `selftest-base.json` holds a traceback from `bitcells.py:504`,
   `padded[:, : fit.horizon] = fit.hazard_clever`, because the baseline field is `(n, T)` wide.
   The line needs `fit.hazard_clever[:, : fit.horizon]`. The kept-column change is made at
   `[0, 0]` (`:510`), where the design review asked for column `horizon - 1`. Both checks force
   `CANDIDATE[0] = False`, so the candidate branch (wrong width, or writable) is never shown to
   trip. Required: fix the slice, change the entry `[0, fit.horizon - 1]`, add the two
   candidate-mode trips, and re-run and record on both arms.
3. **should: the tests are in one commit, not in each producer group's commit (plan finding 12,
   "Rollback").** If `29c2a6c`, `fd8c83e` or `2a370e3` is reverted alone, `8503079` fails,
   because the width and read-only asserts meet the old full, writable field. Required: split
   `8503079` so the tests land with their groups. Hazard single and multi-node plus the save
   test go with `7222fe3`, separable with `29c2a6c`, backward and drift with `fd8c83e`, and
   collaborative with `2a370e3`. The other option is to amend the plan's rollback paragraph to
   say that a revert also removes the matching tests.
4. **minor: the field comment and the test module docstring overstate the sharing.**
   `sequential.py:950-954` says "the records of one regimen hold views of one array across causes
   and horizons". That is false for collaborative, where each record owns its own array, and too
   narrow for separable, where the base is per level pair and shared across labels. It also does
   not say that a loaded result is writable and unshared (plan finding 8). The module docstring
   at `test_hazard_clever_views.py:3-5` makes the same claim. Required: wording such as "Read-only
   in a fitted result, and it may be a view of an array shared with the fit's other records; a
   loaded result holds its own writable copy."
5. **minor: the save test claims more than it checks.** The docstring at
   `test_hazard_clever_views.py:276-277` says a loaded record "no longer shares its regimen's
   buffer", but the test only checks values and widths. Required: assert that `again.flags.writeable`
   is true and that two loaded records of one regimen do not share memory, or trim the docstring.
6. **minor: the cross-regimen check uses `id` only.** `_check_views:80` checks that the owners'
   ids differ. Design finding 6 asked for "distinct objects with no shared memory". Owners are
   buffer owners, so this is close to equivalent, but add
   `not np.shares_memory(a, b)` over owner pairs.
7. **minor: positivity of the normalised count is not checked by `bitcompare.py`.** Equality is
   enforced through the `normalised` part of the digest, but nothing fails at 0. The current
   counts are positive in all 18 cells (8 to 32). Required: `bitcompare.py` (or the packet)
   fails a hazard cell whose count is `0`.
8. **minor: handoff items still open.** The roadmap X106 (j) sentence (`docs/roadmap.md`, row
   (j) of the X106 table) has not gained J2e yet, so `python -m tests.prose` and `nox -s docs` are
   still to run. The packet does not yet record the write-search command over `tests/studies/`
   and `tests/canonical/`, and my grep found nothing. These are acceptable after the acceptance
   figures, but they must be done before the PR.

## Deviations from the plan

- The tests are all in one commit (finding 3).
- The separable mutation control is the frozenset key from design finding 2, not the
  role key of the original rev 5 list. That matches the adopted change and is fine.
- The freeze-removed, width+1 and copy-per-record controls mutate only the single-node hazard
  path. The other producers' read-only and width checks run through the same `_check_views`, so
  this is acceptable.
