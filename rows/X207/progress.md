# X207

## Current state

- State: Rev 1 merged in #1859. Review b38415045559 requires changes for missing first keys and stale derived counts.
- Branches: TMLE `audit/x207` @ fbfcb13694e (main baseline). Plans audit/x207 from 633a19056c17.
- Open PRs: No library PR.
- Running jobs: None. No study queued.
- Scratch: Windows Projects/cleverly-{beta-plans,tmle}-x207 worktrees. %TEMP%/x207-repro holds the probe helper and cloudpickle. Cleanup denied, do not retry.
- Open decisions: None pending Eric.
- Next step: Remediate all findings in plan-review.md, merge rev 2 and repeat review.

## Reproduction

The unchanged external-review/external-follow-up-audit/reviews/D-bootstrap.py probe used sample seed 18633 and fit seed 18634. Both counts had zero failures and no count qualification. The 95% percentile endpoints were [0.26929526, 0.33632033] and [0.26055455, 0.37423457] respectively. Both fits retained supported T01.binary influence-curve inference, estimate 0.31271497200116527 and interval [0.2506031007759243, 0.37098885981222735].
