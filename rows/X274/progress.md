# X274 progress

## Current state

- **State:** the plan phase is done. [Plan](plan.md) rev 4 had three reviews ([1](plan-review.md), [2](plan-review-2.md),
  [3](plan-review-3.md)) and a [last check](plan-review-4.md). Implementation has not started.
- **Branches:** none in cleverly-tmle. [prototype.patch](prototype.patch) applies to `e47f8b36dd80`, the head of X239
  (`claude/project-thread-mj4wt2`, PR #1273). It holds T04's targets, B1 and B2 in draft form, and takes the headline from the
  splitting names. The plan replaces that with the field `CVTargeting.headline`.
- **Open PRs:** none in cleverly-tmle.
- **Running jobs:** none. `Scratch:` none.
- **Open decisions:** none.
- **Next step:** check that #1273 is in main, and branch from main (from the head of #1273 if it is not). Then follow plan sections 3 and 8. No study runs.

## Notes for the implementer

- `python requests.py <library root>` in [probe](probe/) shows the arm labels, `reports.py` the two fold-level reports and `sparse.py` the copies of a
  sparse-arm result. Set `PYTHONPATH` to the `src` of the same root.
- A worktree has no venv of its own. The venv of the main clone works with `PYTHONPATH=<worktree>/src`.
- `test_support_rows.py` takes about a minute with two workers. Run the modules of plan section 4 in parallel, not in one command.
