# X316 width smoke operator implementation review

Static review of width-smoke.md and width-design.md at plans
`217b13bda8d741065a6282da5b7129dcb5752654`, library
`90b8de50d692fdd263cf3057e50ac70a12ca68d0` versus
`db5a9683934db995ba3cf55a94ab8915f22b5108`. No execution or launch.
Hold until remediated and rechecked. This covers operations only.

## Major

1. Recovery after base plus interrupted head has no executable verification
   path. The VM verifier requires complete=True on **every** directory,
   even a restored head with just part.json. It also takes the environment
   from the first stored header. In curve_levels_replay.py, _run checks
   both environments before shard work, but a fresh head smoke after
   restoring base has no such guard. Python 3.13 can resolve a different
   patch on replacement. Check the current two interpreters against each
   other and restored headers (exact _run fields) before any new fit.
   Give recovery a prefix check with _inventory(complete=False), _block
   for each present ID, pairing for common IDs and complete base required
   if head exists. Keep strict completion for normal acceptance. Specify
   reopening the existing verified checkpoint branch on operator restart.
   Repeating New-Item and worktree add -b collides with prior state.
2. The operator requires native errors to terminate even inside the
   download and verification block. PowerShell 7 alone does not ensure
   the native error preference is effective. Require 7.4+ with that
   preference enabled or explicitly check native exits. Bound the ready
   wait and handle missing marker separately from other errors. A single
   storage cat immediately after create can terminate setup during boot.
   Ensure failures still reach private inspection and cleanup.
3. Sourcing env enables errexit. A bare poll returns nonzero even on
   success (wait_run.py returns 10). Capture its status in a conditional
   in the same shell, then handle 10/11/12 and the independent final
   checkpoint status before continuing. Give the operator or a second
   private connection the two-minute uploaded-list watch during a blocking
   call. A lone foreground poll prints only at return.

## Minor

* Use pytest -x for the fit-bearing checks to enforce stop on first failure.
  Add verbose IDs or a per-file count to verify each named module ran.
* Use the durable plans main ancestry check once merged and update both
  head literals, driver blob and design pin after the warning fix.

## Checked against source

The single-instance name, two-hour reservation and ready paths agree with
study_vm.py, study_vm_boot.sh and the VM guide. The launcher, wait helper,
driver and both lock blobs match the draft. The lean patterns preserve
the notebook and probe log. The slow refit test runs both callbacks.
Detached pins with remote containment, separate environments, absolute
head driver, five thread limits, smoke IDs, external staging and digest
encoding agree with _checkout, _run and _write. The operator checks
regular-file prefixes and staged bytes, keeps credentials off the worker
and holds uncertain free text privately before publication. No shared
test or allow-list changes in this brief. No census approval.

## Remediation for repeat review

Against review 02fed48e21f1. Static changes only, no Python, tests or VM.
The revised brief is Git blob 038731a97bae5daeb81985705f08c2b30fc82294. Pins checked against the
library and plans trees. No launch approval.

| Finding | Revised operator instructions |
| --- | --- |
| Major 1 | Preflight both live interpreters using every driver environment field before each step. Prefix mode checks every present block, complete base before head and all common pairs. Normal acceptance requires exact directories and complete IDs. Reopen the checkpoint worktree at the verified remote tip and refuse divergence. |
| Major 2 | Require PowerShell 7.4+ and terminating native failures. During the bounded boot wait inspect the marker command status explicitly, retry only a missing assigned marker and restore native handling in finally. Route failures to private inspection and cleanup. |
| Major 3 | Capture the blocking poll status inside a conditional, require done and successful upload independently, inspect stopped or failed jobs, and assign the operator a second IAP connection for two-minute watches. |
| Minor 1 | Both targeted pytest commands now use -x -v to stop on first failure and identify each selected case. |
| Minor 2 | Use the post-squash assignment on origin/main. Pin design 33ea354437cda44d55ad8c7958c01a9162b401d5 by blob 4570240eb56af5ef3ed31c6c91d11fa508293b59, library 4332c5dfc7721a44a5da9f863219f77b1f2d248a on VM and operator, and replay blob b2f4682e2f092fb12d26601734a12f632f1bce7f. Base and lock unchanged. |
