# X207

## Current state

- State: Local suite passed 82032 with two failures, both cleared in targeted reruns. The plot control was expanded and independently reviewed. Final locked run 469 passed. Library PR #1246 open.
- Branches: TMLE `audit/x207` @ d77b4f02ce5 pushed. Plans audit/x207 via PRs.
- Open PRs: cleverly-tmle #1246 mergeable, checks pending.
- Running jobs: GitHub Actions 50987869636, 50987869668 and 50987869813. Local suite finished. See handoffs/X207.md. No study queued.
- Scratch: Windows Projects/cleverly-{beta-plans,tmle}-x207 worktrees, including .venv/x207-core (cache cleanup denied). %TEMP%/x207-repro holds the probe helper and cloudpickle. Also %TEMP%/x207-package/654fd89979e. Cleanup denied, do not retry.
- Open decisions: None pending Eric.
- Next step: Check every head job on #1246, resolve any failure or conflict and admin merge only when green.

## Reproduction

The unchanged external-review/external-follow-up-audit/reviews/D-bootstrap.py probe used sample seed 18633 and fit seed 18634. Both counts had zero failures and no count qualification. The 95% percentile endpoints were [0.26929526, 0.33632033] and [0.26055455, 0.37423457] respectively. Both fits retained supported T01.binary influence-curve inference, estimate 0.31271497200116527 and interval [0.2506031007759243, 0.37098885981222735].

## Baseline regression checks

- baab79c0922, pytest tests/unit/test_bootstrap_resolved_estimands.py -k missing_pairs. Both variants dropped ey1, with or without an earlier thrown refit.
- 5de6b39e24b, pytest tests/unit/test_bootstrap_intervals.py -k binary_ate. Both public paths passed the 200-refit and influence-curve controls and failed because three usable refits were labeled supported.
