# X153 progress

## Current state

- 2026-12-15: audit phase done at cleverly-tmle `5535a74b`; fixing. Findings X153-F1 (blocker,
  greedy cache memory), F2 (major, default greedy time with no cost statement), F8 (major, the
  selector path keeps every candidate's arrays, 3.1 GB at R0), F3-F7 (minors); findings review
  by a fresh subagent confirmed all seven and corrected wording (the R0 pool is 355 encoded
  columns; fold selectors are freed per fold except under `patience=`). Coverage in
  `coverage.md`, X140 evidence in `rows/X140/audit-evidence-X153.md`.
- F1 fix: cleverly-tmle branch `claude/x153-f1-cache` (plan `fixes/F1/plan.md`): cache eviction,
  one trial at a time, lazy fold scoring; targeted tests pass; R0 rerun
  (`/tmp/x153/scale/R0-greedy-default-fixed`) running before the PR.
- Next: F1 PR and merge; F8 plan and review (exact path trim, or X140); F2 (cost statement and
  docs; ask X138 why `default_core_hours` is None at R0); minors PR (F3-F7; F7 first settles
  stall vs no solution).
- Scratch: /tmp/x153, worktree /tmp/wt-x153.

## Candidate findings (now filed as X153-F3 to F6)

- `candidates=` naming an unknown covariate fails after the outcome fit with the raw
  `ValueError: tuple.index(x): x not in tuple` (`ctmle.py:4507`); `ordering=` validates names.
- `ordering=` with a repeated name and `candidates=` with a repeated set are accepted.
- `selection_split` labels 1..3 with `selection_folds=3`: the message says the split "declares
  4 folds", not that labels must start at 0.
- Incremental: CT says "wrong by construction, not a gap"; SR and the refusal say
  `implementation_gap`, F5.
