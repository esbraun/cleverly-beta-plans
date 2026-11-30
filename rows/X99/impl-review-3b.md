# X99 implementation review 3b: re-review of the PR 3 remediation

**Verdict: merge.** Every finding of review 3 is fixed as its row says:

- Major 1's `_dead_before` is right for every unit observed before $t$ whose event fell at any
  earlier node. It is right on competing and eliminated fits, and in the pooled range and each
  fold's range alike.
- The new tests fail on the old code for the reason they name.
- Each half of the fix is caught on its own.
- The fix moves no result outside the configuration that was wrong.

Counts: blocker 0, major 0, minor 0, nit 1.

Scope: `git diff 699cbf61..f103e0ec` (2 commits, 7 files), against review 3 and its
"## Remediation" table. This is a narrow re-review.

## What I ran

Every run used `.venv/bin/python` at `-n 2`, with `PYTHONPATH` set to
`/home/user/cleverly-tmle/src`, to a scratch extract of 699cbf61's package (`git archive`), or
to a scratch mutated copy of the current package. Each scratch copy sat under a directory not
named `src`. The `cleverly-tmle` tree was not edited, and `git status` is clean at f103e0ec.

**Test runs on f103e0ec:**

- `test_blip_projection_curve.py`: **48 passed** (38 s).
- `test_blip_projection_refusals.py`, `test_blip_subpanel.py`, `test_blip_projection_exact.py`,
  `_prefix.py`, `_stack.py`, `_record.py` and `tests/e2e/test_blip_projection.py`:
  **144 passed**.
- `test_documentation_examples.py`, `test_docs_map.py`, `test_assessment_contract.py` and
  `test_capability_row_sweep.py`, with `-k "blip or docs_map or area"`: **45 passed**.

**The new tests on the old code** (699cbf61's package, f103e0ec's tests), filtered with
`-k "El3 or Rq or no_event or falls_back or per_slot or nonzero"`: **5 failed, 16 passed**. The
failures are B1 on El3-none2 (copies 1 and 5), B2 on El3-none2, and
`test_with_no_event_at_the_node_before_the_zero_target_stays_in_the_range`, in both legs:

- The `default` leg raises `DataError: GLM: a binomial target must lie in [0, 1]`.
- The `gaussian` leg misses by **0.04850** with (0.10674, -0.06434) against (0.15525, -0.11284).
  These are the numbers of review 3's probe, to every printed digit.
- El3, Rq, the per-slot witness, the stage-B witness on Ec and El3, and the fallback test pass
  on the old code, as they should. They cover paths that were right, but that no test ran
  before.

**Mutations of the fix on f103e0ec**, run against `-k "El3 or no_event"`:

| mutation (`_prefix.py`) | result |
| --- | --- |
| g: each fold's range from the deaths at $t-1$ only (`rows \| _dead_at(data, time - 1)` handed to `_fold_regressions`), with the pooled range kept | **5 fail**: B1 ×2 and B2 on El3-none2, and both legs of the range test. The `DataError` comes from the fold regression |
| h: the pooled range and constant rule from the deaths at $t-1$ only, with the fold range kept | **3 fail**: both legs of the range test, and B2 on El3-none2 |

So each half of the fix has a test of its own. Review 3's mutations b and c are now built into
`test_el3_a_dead_row_carried_at_its_value_breaks_the_curve`. Both pass on f103e0ec, which means
each mutated fit misses the curve by more than `FLOOR`. Their anchors are checked by
`_source_mutation.mutate`, which counts each anchor.

## Major 1: is `_dead_before` right?

`_dead_before(data, t)` is the union over $s < t$ of
`_dead_at(s) = uncensored_through(s) & event_free_through(s-1) & ~event_free_through(s)`. That
is exactly the set of rows observed after some earlier node whose event fell there.

- **Competing causes, not eliminated.** `event` is the any-cause indicator, so a unit whose
  competing event fell at $s$ is dead at $s$. Its target is then zero for every cause's $b$
  block and for $M$, as the at-risk weight requires. Ec's B1 and B2, and its stage-B witness at
  $\varepsilon > 10^{-3}$, pass.
- **`eliminate=`.** An eliminated event clears `uncensored` at $s$ (`data.eliminating`), so the
  row is not in `_observed_after(s)` and is not dead. It is composite-censored, which is what
  the prevented law asks for. A death from the remaining cause is still dead. El3 and
  El3-none2 run on an `eliminate=["D"]` fit, so the case is exercised.
- **Each fold's range.** `target_prefix` hands `rows | dead` to `_fold_regressions`, where
  `own = target[train & (rows | dead)]`, and `full()` now zeros every row in `dead`. A fold
  whose training rows hold an earlier death therefore puts the zero in its own range and in its
  `fixed` test. A fold whose training rows hold none never regresses a zero target, so nothing
  is missing there. Mutation g shows this half is tested.
- **Pooled range and constant rule.** The zero row enters `pool` whenever `dead` is non-empty
  (mutation h).

**Did the fix change anything else?** No.

- **The range and the constant rule.** Where some unit died at $t-1$, `pool` already held a zero
  row, and every fold's training rows that held such a death already put zero in their own
  range. So the range and the constant rule are unchanged there. That covers every t = 2 fit
  (El, Ec, Rq) and every fit with events at $t-1$ (El3).
- **The filler rows.** `full()` writing zero rather than the filler on rows that died before
  $t-1$ reaches nothing:
  - Those rows are outside `_observed_after(t-1)`, so the curve's node $t-1$ residual ignores
    them.
  - The fold regression overwrites them at their own node.
  - The targeting overwrites them at their own node.

  So only the configuration review 3 found wrong moves. The unchanged El, Ec and V tests agree.

The grid removal (`blip.py`) deletes code that could not be reached. `_horizons` now refuses any
non-integer entry with the node-range text, as before for an ungridded panel, and the inner
horizons are the sub-panel indices, as they were whenever `time_grid` was `None`. The refusal
module passes unchanged.

## The other findings

| finding | status |
| --- | --- |
| M2 | **Fixed.** `law_el3` is El declared at node 3, with an $A_3$ term in $Y_3$. A witness test asserts a node-3 truth above 0.1 and over 5% of the mass dead at node 1. El3 carries B1 (copies 1 and 5), B2, branch (ii) with the mean-zero witness, and the b/c mutation test |
| m1 | **Fixed.** The stage-A witness is parametrized over V, R and Ec, and the stage-B witness over El, Ec and El3. The witness reads $P_n\mathrm{IC}$ (`_mean_curve`) rather than the column sum, which is the right scale. Their reason (R's sum was 1.3e-10 over its rows) is consistent with what I measured: a mean of 1.6e-13 |
| m2 | **Fixed.** `law_r(pre_censoring=True)` (Rq) joins B1 and B2 |
| m3 | **Fixed.** The branch, the docstring, the page and the body all say nodes counted from one, and a code comment says why |
| m4 | **Fixed.** The Identification paragraph, the `eliminate=` bullet and row (aw) state exchangeability and positivity of each eliminated $D_s$ at every node, with $C_s$ as the composite. Young et al. (2020) is cited |
| m5 | **Fixed.** The El fit with distinct censoring and treatment Super Learners and no `competing_learner` asserts that every competing diagnostic names `censor_a` and `censor_b` |
| n1, n2, n3, n4 | **Fixed** as their rows say. The page also states the range rule (the plan amendment for 2.5) |

## Nit

- **n1.** `docs/user-guide/longitudinal-estimators.md`: the edited sentence leaves one source line
  that runs past the 100-column wrap ("... `eliminate=` prevents a competing cause, as `LTMLE`
  reads it. Censoring"). Rewrap it. Ruff does not touch prose, so the docs build will not flag
  it.

## Remediation

| finding | action |
| --- | --- |
| nit | The long line in `docs/user-guide/longitudinal-estimators.md` is rewrapped (cleverly-tmle 0956b2b2). |
