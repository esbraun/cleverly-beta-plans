# X153-F2 fix plan: state a selector search's fit count before it runs

Finding: [X153-F2](../../../../external-review/library-audit-2026-12-06/findings/X153-F2.md).
Branch: cleverly-tmle `claude/x153-f2-f8`, on top of `claude/x153-minors` (which builds on the
F1 branch), so the three PRs merge in order without conflicts in `ctmle.py`.

## What the library already has

- `planned_fits` counts a C-TMLE fit exactly (greedy, ordered, discrete, lasso, learners; an
  upper bound under `patience=`), but a user must call it.
- `CostWarning` (`exceptions.py`, `_cost_check.py`, X138 part A) prices the *default learner
  library* and warns before the first learner when the best-case wall time passes an hour.
  It prices nothing for a learner the user passes, and at R0 it returns `default_core_hours`
  None even for the default library (p09), which is X138's open calibration (paused, laptop).

## Change

1. **Count statement in `CTMLE.fit`, before the first learner.** When the strategy scores a
   path over covariate sets (greedy, ordered) and the plan's learner fits pass
   `SEARCH_FIT_LINE = 100_000`, warn with `CostWarning` whatever the learners are:
   "this collaborative search plans N learner fits: (p'(p'+1)/2 + 1) mechanisms per branch
   over p' = K encoded mechanism columns, on B branches ... strategy='ordered' plans M,
   'lasso' L; patience= stops a path early; planned_fits gives the count". N, M, L come from
   the same planner `planned_fits` uses (no new counting code), run with warnings silenced and
   global random state restored, as `_cost_check` does. The line is a count, not a time:
   learner speed is the user's, and 100,000 fits is about 80 min at the fastest learner the
   audit measured (21 fits/s on L0 at R0), so a fit under the line cannot be a surprise of
   hours. It changes no number and is not recorded on the result.
2. **`CostWarning` docstring**: add the count-based statement for a collaborative search.
3. **Docs**: `docs/user-guide/methods-learners.md` strategy table: greedy's cost becomes
   "p'(p'+1)/2 + 1 treatment models per branch, p' the encoded columns: about 1.6M fits at
   100,000 rows and 100 covariates (355 encoded)"; `docs/technical-reference/collaborative-tmle.md`
   "what it costs" row and the variations section state the count formula
   (p'(p'+1)/2 + 1) x (V_outer + S(inner + 1)), the warning and its line, and name `ordered`,
   `lasso`, `oat` and `patience=` as the cheaper choices at wide p.
4. Tell the X138 thread (through the coordinator) that `default_core_hours` is None at R0 for
   TMLE, C-TMLE and DR-TMLE; that stays X138's.

## Tests

- the warning fires before any learner fits (spy learner count 0 with the warning raised as an
  error) when the line is lowered by monkeypatch to below a small greedy plan, and states the
  exact `planned_fits` count and the ordered and lasso counts;
- it does not fire under the line, nor for lasso, oat, derivative or discrete;
- with the warning silenced the result is bitwise the result without the check;
- the docs example count in the user guide matches `plan_counts.py`'s R0 figure (a comment, not
  a test: the audit records hold it).

Study moved: none.
