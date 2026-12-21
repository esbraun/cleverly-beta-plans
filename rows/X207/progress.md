# X207

## Current state

- State: Rev 2 merged in #1862. Independent repeat review 036c4411fc45 cleared all four findings. Existing study refits have fixed keys, so no rerun is planned.
- Branches: TMLE `audit/x207` @ fbfcb13694e (main baseline). Plans audit/x207 from 633a19056c17.
- Open PRs: No library PR.
- Running jobs: None. No study queued.
- Scratch: Windows Projects/cleverly-{beta-plans,tmle}-x207 worktrees. %TEMP%/x207-repro holds the probe helper and cloudpickle. Cleanup denied, do not retry.
- Open decisions: None pending Eric.
- Next step: Implement the reviewed plan from 3be09ff53988 on audit/x207. Pin 3 vs 200 and missing keys before code.

## Reproduction

The unchanged external-review/external-follow-up-audit/reviews/D-bootstrap.py probe used sample seed 18633 and fit seed 18634. Both counts had zero failures and no count qualification. The 95% percentile endpoints were [0.26929526, 0.33632033] and [0.26055455, 0.37423457] respectively. Both fits retained supported T01.binary influence-curve inference, estimate 0.31271497200116527 and interval [0.2506031007759243, 0.37098885981222735].
