# X207

## Current state

- State: Cluster mutation fixed and independently cleared. Module 42 passed, integrated checks 1105 passed, sweep and plot matrix 1653 passed. Ruff, mypy, prose, docs impact and nox docs passed.
- Branches: TMLE `audit/x207` @ 654fd89979e pushed. Plans audit/x207 via PRs.
- Open PRs: No library PR.
- Running jobs: Local fast suite queued behind X199 PID 20232, session 88858 PID 19064 on Windows. See handoffs/X207.md. No study queued.
- Scratch: Windows Projects/cleverly-{beta-plans,tmle}-x207 worktrees, including .venv/x207-core (cache cleanup denied). %TEMP%/x207-repro holds the probe helper and cloudpickle. Cleanup denied, do not retry.
- Open decisions: None pending Eric.
- Next step: Monitor session 88858 behind X199, then verify results and finalize the PR body.

## Reproduction

The unchanged external-review/external-follow-up-audit/reviews/D-bootstrap.py probe used sample seed 18633 and fit seed 18634. Both counts had zero failures and no count qualification. The 95% percentile endpoints were [0.26929526, 0.33632033] and [0.26055455, 0.37423457] respectively. Both fits retained supported T01.binary influence-curve inference, estimate 0.31271497200116527 and interval [0.2506031007759243, 0.37098885981222735].

## Baseline regression checks

- baab79c0922, pytest tests/unit/test_bootstrap_resolved_estimands.py -k missing_pairs. Both variants dropped ey1, with or without an earlier thrown refit.
- 5de6b39e24b, pytest tests/unit/test_bootstrap_intervals.py -k binary_ate. Both public paths passed the 200-refit and influence-curve controls and failed because three usable refits were labeled supported.
