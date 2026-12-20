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

## Checkpoints after resumption

All work stays on [audit PR #1731](https://github.com/esbraun/cleverly-beta-plans/pull/1731).
The original 15 findings have priority rows X184–X198 via plans PR #1734. The
[report](../external-follow-up-audit-findings.md) at 9ca15ba0d0e adds EFA-016
through 018. [PR #1736](https://github.com/esbraun/cleverly-beta-plans/pull/1736)
merged X199 (S1 shifted blip), X200 (candidate order) and X201 (S6 combiner)
and extended X193 for the same trial reporting cause. Keep all IDs stable.
X202 and order 185 were next at that merge. Check current plans main first.

- The interrupted work is preserved at 2ecef9f4e98. G.md supersedes G-startup.md.
  Keep Windows, [first Linux replay](runs/R-cloud/) and [independent witness](reviews/R/)
  separate. R-101 passed independent review at zero, three and 200 counterexamples.
- [Wave 1](briefs/wave.md), commit 452c5628e54. The hospital worker completed
  both [B1-1](runs/B1-1/) targets and was removed with its disk. A-1 pages are
  still assigned to one Sol-supervised worker. Never start a duplicate. Original
  prefix 0–7 stands. Both installs now have 8–44 and 66 verified and pushed.
  Three optional PyTorch examples on page 13 per install lack that documented extra.
  Check live progress and reconcile later snapshots against runs/A-1 before reassignment.
- [Short checks](briefs/short.md), commit 3130715f5da. Both workers completed,
  all snapshots verified and pushed and workers and disks removed. See
  [ties, dose and routes](runs/seams/). G pilot v1 held on design review, v2
  cleared after remediation. [Nine pilot records](runs/G-pilot-v2/) are for
  wiring and cost only. Main needs a frozen declaration and independent review.
- [Scale and independent checks](briefs/reviews-scale.md), d081a9d2850.
  One assigned worker for the C pipeline, H2 tie table, B6 band witnesses and
  16 small timing cells. Check for partials before dispatching anything further.

## Outstanding

Reconcile independent results, review each new serious finding to closure, and
add a separate priority roadmap row per new confirmed cause via a plans PR.
Check the absorbing panel MSM interval against the underlying contrast. Complete
the G study design and run with a Sol runner, accounting for survival time.
Continue [coverage](../external-follow-up-audit-findings.md#coverage), including
per-ID historical reproductions and variants, supported-setting stress and
evidence checks, remaining journeys, post-fit checks and scale ladders. Related
unit tests alone do not count as the requested replays. Preserve all partials.
Check every workstream against the original protocol before closing #1731.
