# X271 progress

## Current state

- State — Verification. [Revision 3](plan.md) passed [review](plan-review-3.md). Point ratio mapping, callback qualification, display tests and independent arithmetic checks are pushed. The [implementation](implementation-review-2.md) and [statistical](statistical-review-2.md) reviews cleared after remediation. Tier disclosures are in the [draft](pr-body.md). Changed-file Ruff passed.
- Branches — Plans `audit/x271` @ ead78319863f, library `audit/x271` @ f0ae5a4befc pushed.
- Open PRs — No X271 library PR. Check issue #1268 and repair #1271 before opening one.
- Running jobs — GCP targeted verification started at f0ae5a4befc. One Spot VM, two-hour limit. Run pytest on the new point tests and shared controls, the modules from plan §8, tier and docs map checks, mypy and nox -s docs. Negative control uses the new TestTheDerivedKind assertion on bdeda566241. Logs stay private on the VM. No study artifacts or checkpoints. No studies or reruns required.
- Open decisions — None for Eric.
- Next step — Inspect the private logs and exit codes. After verification, delete the VM and check disks as in guide/study-vm.md. Verify all new point modules, affected shared checks, test tiers, prose, docs impact and build. Review any further fixes.
- Scratch: efa-x271-lib and efa-orch-2315 worktrees.
