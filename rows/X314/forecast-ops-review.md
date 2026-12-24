# X314 forecast operations review

**Queue after fixes.** Two operational blockers and one should-fix. No declaration change. Static review of forecast-brief.md at `2ce341a5d31e`, sizing.md and library `fc4b3f216c0`. No tests, cloud access, extension data inspection or new draws. Section 7 cell power, controls and ladder review belongs to the later declaration. This job has no study cells.

## Blockers

1. **Separate preflight from launch** (brief lines 9–24). Pasting the first block issues the paid launch even if either inventory command failed or the requested post-preview checks never happened. A PowerShell comment does not stop execution. The launcher checks the budget ledger but accepts a private cap override and does not enforce fleet size (`tools/study_vm.py` lines 114–144). End the first block after preview, check native exit status after every command and require an assigned shared slot through creation. Immediately before the separate launch, recheck fleet plus pending starts, locks and Pacific-month spend including the new USD 0.26 plus extras. Stop on unknown state, three occupied slots or risk of exceeding USD 50 before credits, regardless of private overrides. Keep the GCP launcher as the only route. Poll readiness separately so a missing ready file cannot lead to repeating launch.
2. **Make the checkpoint mandatory before deletion** (lines 95–107). The download block proceeds straight from a two-file comparison to deletion. Neither transfer checks native status. Even on successful transfer this block never compares the VM digest, checks the JSON or pushes anything. Split cleanup into its own block. Supply executable commands that create fresh scratch, fail on either transfer error, verify all three hashes and the input pin and structure, then stage only the declared file in a separate worktree at PLANS. Check the committed blob byte-for-byte, push without force and verify remote HEAD. Preserve the snapshot on failure and give the server-side push fallback from guide/studies.md. Delete only the owned VM after verification and check disks even on failure or preemption. Name the scratch paths and cleanup in the brief.

## Should-fix

3. **Handle expected completion under errexit** (lines 57–90). The preceding shell enables `set -e`. A successful `wait_run.py` returns 10, which exits that shell before upload if reused. Capture status in a conditional, loop in the foreground on 0, verify marker and output then upload immediately on 10, and stop for diagnosis otherwise. Keep the session active through verified push. If the runner disconnects between final write and upload, inspect the owned output and snapshot before any replacement. The predictor writes a single file at the end, so there is no earlier partial result to push.

## Static checks

The one-shard name and reservation match the launcher. The lean patterns retain the nine sparse test modules and two shared checks. The dev extra includes pytest and pyarrow. The primary equivalence and predictive CLI tests are in scope. The predictor verifies the raw digest, creates the output exclusively and includes `summary_sha256`, `steps` and `details`. The row still needs verified extension provenance, code clearance and the four immutable assignment pins before dispatch. Test success and wall time remain unverified.

## Remediation pending independent recheck

| Finding | Change to forecast-brief.md |
| --- | --- |
| 1 | Split preview, immediate recheck, single launcher call, readiness and SSH. Require a held slot, known fleet and pending starts, locks and cumulative Pacific-month spend across projects including extras. Check native exits. |
| 2 | Require fresh downloads, independent VM and sidecar digests, input and JSON checks, a separate sparse worktree, single-path commit, binary blob verification and remote ref verification. Added REST fallback and isolated cleanup with ownership and disk checks. |
| 3 | Loop in the foreground on 0, handle 10 inside the conditional under errexit, verify completion and upload immediately. Inspect existing output and snapshots on interruption before any replacement. |

Static changes only. Dispatch still requires clearance, provenance and the four assigned pins.
