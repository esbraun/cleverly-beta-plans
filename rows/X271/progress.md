# X271 progress

## Current state

- State — Verification. [Revision 3](plan.md) passed [review](plan-review-3.md). Point ratio mapping, callback qualification, display tests and independent arithmetic checks are pushed. The [implementation](implementation-review-2.md) and [statistical](statistical-review-2.md) reviews cleared after remediation. Tier disclosures are in the [draft](pr-body.md). Changed-file Ruff passed.
- Branches — Plans `audit/x271` @ 9312f8d82efc, library `audit/x271` @ f0ae5a4befc pushed.
- Open PRs — No X271 library PR. Check issue #1268 and repair #1271 before opening one.
- Running jobs — Waiting for shared capacity. No VM started for X271. No studies or reruns required.
- Open decisions — None for Eric.
- Next step — Use the approved launcher in guide/study-vm.md for the targeted tests in plan §8 and docs build. Run the new shared subtraction check against bdeda566241 as a negative control. Verify all new point modules, affected shared checks, test tiers, prose, docs impact and build. Review any further fixes.
- Scratch: efa-x271-lib and efa-orch-2315 worktrees.
