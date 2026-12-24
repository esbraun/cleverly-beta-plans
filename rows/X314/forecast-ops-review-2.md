# X314 forecast operations repeat review

**No blocker or major. Fix the two minor cleanup items before dispatch.** Static repeat of the previous findings and remediation against the forecast brief diff from `2ce341a5d31e` to `55c4d50ef024`. Checked the touched interfaces against the launcher, boot marker, wait helper and predictor at library `fc4b3f216c0`. No execution of the brief, tests, cloud access or extension data inspection.

## Previous findings

1. **Closed.** The preview and immediate recheck cannot create a VM. The operator must reconcile the held slot, pending assignments, locks and Pacific-month cost including extras separately from the launcher's estimate. The single paid call is separate from readiness polling. The native wrapper checks exit status and the inventory function attempts disk listing even when instance listing fails.
2. **Closed for checkpoint safety.** The independent VM digest, exact sidecar, downloaded bytes, input pin and forecast structure are checked before staging. The worktree has a single allowed path. The binary blob check avoids PowerShell text conversion and the remote ref must match before deletion. The VM deletion block checks the recorded instance ID and runs inventory in a finally block. Run each PowerShell fence as one unit in the same private session so a terminating error stops the remaining statements. On reconnect restore state and repeat verification before cleanup.
3. **Closed.** The wait helper runs inside a Bash conditional. Zero loops, 10 reaches marker and file checks followed by upload, and other nonzero statuses stop. Recovery instructions cover interrupted transfers and forbid recomputing finished output.

## Minor cleanup items

- **REST fallback and detached HEAD** (lines 225–255). Fetching the API commit and setting `$commit` leaves the checkpoint worktree on the rejected local commit. The API commit can have another ID even with identical bytes. After verifying the API commit and remote ref, check the worktree is clean, detach it at the verified commit and require its HEAD to equal that commit before worktree removal on either route. This satisfies the pushed HEAD rule in guide/rules.md.
- **Receipt before local scratch removal** (lines 249–257). Report the verified checkpoint to the row and wait for receipt before removing the operator worktree and transfer files, per the scratch section of guide/studies.md. Include the runtime scratch location in the private report. Delete the owned VM promptly after verification without waiting for receipt.

The original clearance, provenance and assignment gates remain in force. This review makes no study design or dispatch decision.

## Remediation

| Finding | Fix |
| --- | --- |
| REST fallback | Both routes detach a clean checkpoint worktree at the verified remote commit and check HEAD before worktree removal. |
| Receipt | Report the verified result and private scratch location after prompt VM cleanup. Require row receipt before removing operator files. |

The operator and X314 orchestrator reconcile the shared fleet using the configured project, reservations and pushed records.
