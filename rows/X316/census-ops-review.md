# X316 G14 historical census operations review

Preliminary static review of width-census-draft.md at plans `4f11e1dab517`
against width-smoke.md, width-design.md and width-plan.md at that revision
and library `4332c5dfc772`. These four files are unchanged at `d415f824ba8f`.
Line numbers below refer to the draft unless specified. No execution,
tests, cloud operations or assignment. Smoke acceptance, measurements,
sizing, budget and the final decision remain open.

**Hold for remediation and fresh review.** O2 also affects smoke recovery.
Apply that correction before relying on either brief.

## Findings

* **O1 blocker - checkpoint transfer fails on replacement (77-85).**
  After Push-Location to the temporary send directory, the unqualified
  `git ls-remote origin` has no checkpoint repository to resolve origin.
  With the required native error handling it stops before archiving the
  verified tip. Use `git -C $ck ls-remote origin "refs/heads/$branch"`
  and require one exact ref and SHA. Keep the separate smoke source pin.
* **O2 should-fix - recover uploads independently of the disposable VM
  (186-203, 235-242, 333-339, 514-519).** An upload can finish before
  its journal append or before the operator sees that line. Both the
  journal and local exit records disappear on preemption. A newer failure,
  merge or adverse report can therefore be missing from the acknowledged
  prefix. The general instruction to inspect private state needs a concrete
  recovery step. The same gap applies to width-smoke.md:274-275,374,388,
  409,515-524 even though it calls for object inspection on transfer errors.
  On disconnect reconcile the live worker first. Before replacement, list
  all private snapshot objects under every assigned attempt, including
  unseen labels. Match archive and checksum by label, inspect unknown or
  incomplete pairs privately and stop on unresolved evidence. Use the same
  allow-list, digest, privacy and prefix checks as on receipt. Recover the
  longest consistent prefix per part, retain every failure and reconcile
  with the pushed tree before dispatch. Keep a durable private operator
  record of completed steps, failures and original report digest and exit
  disposition. If status cannot be established, return for review. Do not
  infer success from a complete-looking final file or repeat a passed step.
  Keep object names, raw output and logs out of both repositories.
* **O3 should-fix - bounded checkpoints (21-23, 268-297, 325-328).**
  The initial 900-second wait precedes the uploads. Subsequent waits start
  after up to six serial saves and polling adds up to another 30 seconds.
  Unbounded transfers can also stall failure handling. Schedule against
  absolute per-part deadlines with measured headroom for staging, upload
  and operator work. Bound each transfer, monitor acknowledgement and
  stop safely for reconciliation if the 15-minute commitment cannot hold.
* **O4 should-fix - stop every writer before final backup (252-307).**
  The tracked PID belongs to measure.py, which starts Python as a child
  (width-smoke.md, measure.py). If only the wrapper dies, the failed key
  is saved and removed from live before the termination loop. Its child
  can keep writing unseen. A single pkill of remaining direct children
  also gives no bounded stop procedure for an overrun or operator error.
  Isolate each worker group, record its identity, provide a stop signal
  for external failures, stop all owned groups including the failed one,
  reap and verify quiescence, then save and reconcile final prefixes.
  Never clear a failed wave from file counts alone.
* **O5 should-fix - enforce prefix direction (371-418).** The archive
  verifier accepts any valid prefix. The inherited Git loop compares only
  incoming files. A delayed shorter prefix with identical overlaps passes
  as an empty change despite the regression rule. Before staging, require
  the existing committed paths for that key to be a subset of the incoming
  paths with identical blob hashes. Reconcile historical snapshots in
  prefix order and record stale receipts separately from new checkpoints.
* **O6 should-fix - restored report path (468-511).** A fresh VM with a
  restored report needs the reduce helper. Its definition shares the block
  with the exclusive write and save, while recovery says to run only the
  check. Separate helper installation from dispatch. Install on either
  path, verify the restored merge and original report receipt, then run
  only the byte check if the report already exists.

## Checks that agree

The six one-based residue classes, final ID formula, 3,212 shard files
and two separate smoke parts agree with tests/studies/curve_levels_replay.py
at 87-94, 584-610, 644-723 and 740-850. The prescribed base and head
working directories, absolute head driver, isolated shard calls and
smoke provenance checks agree with the driver. The final merge checks
the independent smoke captures and the paired census. Keeping the report
outside the root preserves the exact merge inventory.

In tests/studies/curve_levels_recount.py:484-575 the historical reproduction,
raw former, empirical, deployed and domination checks remain binding.
The diagnostic grants no authorization. The expected adverse exit is 1
with the exact blocker message after writing or byte verification. Requiring
both dispositions and retaining adverse evidence preserves that distinction.
The operator's restricted extraction, private free-text inspection and
immutable Git-byte checks should remain in place for recovered evidence.

## Remediation for independent repeat review

Against 600dc47a34ef. Revised smoke blob c42302a04aa08608e8cbd64c63472974f5bf9df9 and census draft blob
9ca6e11c519e89ef7f79f88fa76b73c67df3c650. Unchanged design blob 4570240eb56af5ef3ed31c6c91d11fa508293b59,
library head 4332c5dfc7721a44a5da9f863219f77b1f2d248a, base
db5a9683934db995ba3cf55a94ab8915f22b5108, replay
b2f4682e2f092fb12d26601734a12f632f1bce7f and reduction
1e23413a320e43f17133c04f6d0da55f58b670ac. Static changes only. Hold
for review. No execution, measurements, transfer or authorization.

| Finding | Change |
| --- | --- |
| O1 | Resolve origin in the checkpoint worktree from the send directory. Require one exact remote ref and SHA before archiving. |
| O2 | Both briefs use durable private operator receipts and independent per-attempt bucket listings. Reconcile live processes first, then all archive/checksum pairs, including unseen labels. Preserve failures, require original exit and digest evidence, and stop on unresolved state. |
| O3 | Absolute per-index schedule from wave start. Require measured staging, transfer and operator headroom before assignment. Bound uploads and acknowledgement, stop all groups on missed deadline, and reconcile late receipts. |
| O4 | Direct isolated process groups for workers and transfers. Record IDs, support external STOP, bound TERM and KILL, reap and verify all groups including failed ones, then separately preserve stopped prefixes. |
| O5 | Shared pre-staging check requires every prior path and identical Git bytes in the incoming scope. Reconcile historical snapshots in prefix order and classify stale or duplicate receipts privately. |
| O6 | Define the reduction helper separately on either path. Require the verified merge and durable original report disposition. On restoration only a pending byte check may run. |
