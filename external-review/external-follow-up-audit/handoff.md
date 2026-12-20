# Audit handoff · 2026-12-19

## Execution

The 15 independent desktop workstreams have been archived. Do not recreate them or ask the
user to approve their queued commands. Keep one coordinator with the user's selected full
access and command approval policy set to never for this audit. Keep credentials private.
Delegate through [in-session subagents](https://developers.openai.com/codex/subagents/#approvals-and-sandbox-controls)
that inherit the coordinator's settings. Check the parent session before dispatch. Report
a missing service permission once to the coordinator instead of repeating a failed operation.

The coordinator owns Git writes and launches. Use one writer per checkout. Give each parallel
writer its own worktree if separate commits are needed. Preserve the [audit protocol](../external-follow-up-audit.md),
the library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and the prohibition on library changes.
Use the original roles, independent reviews and preregistration rules. The permission change
does not expand the audit's scope.

Use the desktop for coordination, source reading, result verification and publishing.
Route compute-heavy work to GCP through the [study VM guide](../../guide/study-vm.md).
Use a private operator profile, inspect current spend and fleet, preview the whole wave,
then use the project launcher with expiring workers and the reviewed brief. Check memory,
thread limits and available slots across all assignments before dispatch. Do not pile jobs
onto the desktop if capacity is unavailable. Keep queued work on hold. Keep runners active
with foreground polling. Save completed chunks to private snapshots, verify checksums and
contents, push each checkpoint through the coordinator and confirm cleanup after each job.

## Checkpoints

- The [consolidated report](../external-follow-up-audit-findings.md) contains 15 numbered
  findings. [Plans PR #1734](https://github.com/esbraun/cleverly-beta-plans/pull/1734) put
  those findings in priority rows X184–X198. Existing EFA IDs stay fixed.
- Commit `2ecef9f4e98` preserves the interrupted work. The [G startup note](G-startup.md)
  was superseded by [G.md](G.md). The continuation files contain provisional observations.
- The [cloud execution check](briefs/R-cloud.md) ran on Debian 12 with eight vCPUs and
  32 GiB provisioned. The environment record shows one CPU under the single-thread limit.
  [All nine outputs](runs/R-cloud/results.txt) and the [environment](runs/R-cloud/environment.txt)
  were recovered from a checksum-verified snapshot in `a9bbae6bff2`. The separate Windows
  [observations](runs/R/continuation_blip.txt) remain intact. Do not pool the two environments.
  Replaying the probe verifies the remote workflow. Independent finding review remains open.

## Next work

1. Independently review [R-101](R-continuation.md) first. Compare the 0/1 and 1/2 encodings
   at zero, three and 200 counterexamples, including the earlier X165 findings. Then check
   [B2-101](B2-continuation.md) and [B3-101](B3-continuation.md) against prior findings.
   Reconcile duplicates and assign a new stable ID and priority row to each new confirmed cause.
2. Use the [A inventory](A-continuation.md) and [A-1 brief](briefs/A-1.md) before assigning
   any unstarted page. Preserve indices 0–7 on both installs. The [rules subset](briefs/A-1-rules.md)
   overlaps A-1. Allocate each page and install once. Check for partial records before starting.
3. The [hospital replay](briefs/B1-1.md) needs a dedicated worker. Preserve the memory guard
   and rerun restrictions. Use the [report coverage table](../external-follow-up-audit-findings.md#coverage)
   to allocate other gaps. Do not treat unexecuted cells as passes.
