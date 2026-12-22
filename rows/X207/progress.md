# X207

## Current state

- State: Closed. See row.md for merges and verification.
- Branches: Merged library audit/x207 at d77b4f02ce5 and fix/x207-history-time at 2227e1d5c83. Plans audit/x207.
- Open PRs: None in the library.
- Running jobs: None.
- Scratch: Projects/cleverly-{tmle,beta-plans}-x207 worktrees. Automatic review denied cleanup of .venv/x207-core and %TEMP%/{x207-repro,x207-package/654fd89979e,x207-time-package}. Do not retry denied operations.
- Open decisions: None.
- Next step: None.

## Verification

Both failures from the 82,032-pass local run cleared. Disk exhaustion interrupted a save, then all 13 tests in that module passed. The outcome plot test now checks both five and 200 draws, 26 passed. The final locked run passed 469. See pr-body.md and the review files.

The main timing repair addressed job 157493792294. The measured CI spline call exceeded its estimates in all three trials. The original probe passed locally, so the CI cause cannot be identified from timing alone. The new benchmark measures fresh full blocks with the production projection and merge. Independent planning review caught high startup cost under unequal phase speeds and a lifetime issue. The approved revision finishes each phase independently after one reaches 0.25 s. Deterministic controls caught both an omitted merge and early release. Implementation review corrected the callable-basis startup explanation. No statistical result, margin or existing timing assertion changed. Branch full runs 51025928815 and 51026969217 passed.

## Reproduction

The unchanged external-review/external-follow-up-audit/reviews/D-bootstrap.py probe used sample seed 18633 and fit seed 18634. Both counts had zero failures and no count qualification. The 95% percentile endpoints were [0.26929526, 0.33632033] and [0.26055455, 0.37423457] respectively. Both fits retained supported T01.binary influence-curve inference, estimate 0.31271497200116527 and interval [0.2506031007759243, 0.37098885981222735].

## Baseline regression checks

- baab79c0922, pytest tests/unit/test_bootstrap_resolved_estimands.py -k missing_pairs. Both variants dropped ey1, with or without an earlier thrown refit.
- 5de6b39e24b, pytest tests/unit/test_bootstrap_intervals.py -k binary_ate. Both public paths passed the 200-refit and influence-curve controls and failed because three usable refits were labeled supported.
