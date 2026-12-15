# X153 progress

## Current state

- 2026-12-15 (late): every fix is written; PRs wait on the CI hold (coordinator, Eric 12-15
  "if there's a problem, stop new PRs until it's resolved"). Merge order below.
  1. F1: cleverly-tmle PR #1165 (`claude/x153-f1-cache`, head c70454d3), reviewed; merge when CI
     is green (its docs-impact job was cancelled once; rerun it when the queue drains).
  2. F3-F7 minors: branch `claude/x153-minors` (e86a97c5, on the F1 branch). Open the PR after
     #1165 merges, base main. Shared tests edited: three derivative tests expect DataError,
     `test_a_repeated_full_candidate_is_refused`, the bad-split match. Study moved: none.
  3. F8 + F2: branch `claude/x153-f2-f8` (fb951119, on the minors branch). Opus implementation
     review approved; its fixes applied (the empty set fits no learner, so the greedy search
     fits p'(p'+1)/2 sets per branch: 63,190 x 25 = 1,579,750 search fits at R0; the record's
     1,579,775 total adds 25 non-search fits). Shared test edited: the preflight-count fixture in
     `test_planned_fits_refit.py` also turns off C-TMLE's search statement. Study moved: none.
- R0 evidence on the F8 branch: `R0-ordered-after-F8.json`, peak 2.65 GB (11.43 GB before;
  2.03 GB and 7.1 designs above the 0.61 GB baseline, under the 3 GB / 8-design gate), same
  estimate to 9 digits. Greedy default on F2/F8 (`R0-greedy-default-after-F2F8`): the CostWarning
  fires before the first learner with 1,579,750 fits (warning text in `R0-greedy-default-after-F2F8-warning.txt`, pre-review wording); peak 1.18 GB at its 600 s budget.
- X138 told (via coordinator) that `default_core_hours` is None at R0.
- Next: after the hold lifts, open PRs 2 and 3 in order, merge on green, update TRACKER fix rows
  1l and 9x, then close the row.
- Scratch: worktrees /tmp/wt-x153 (F1), /tmp/wt-x153m (minors), /tmp/wt-x153f (F2/F8).

## Earlier state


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
