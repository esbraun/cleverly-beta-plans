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
[PR #1737](https://github.com/esbraun/cleverly-beta-plans/pull/1737) merged
X202–X206 at 8e673e74022 for EFA-019 through 023 in report 81ea74adeb7.
X207 and order 190 were next. Check current plans main first.

- The interrupted work is preserved at 2ecef9f4e98. G.md supersedes G-startup.md.
  Keep Windows, [first Linux replay](runs/R-cloud/) and [independent witness](reviews/R/)
  separate. R-101 passed independent review at zero, three and 200 counterexamples.
- [Wave 1](briefs/wave.md), commit 452c5628e54. The hospital worker completed
  both [B1-1](runs/B1-1/) targets and was removed with its disk. A-1 finished
  at 396752ff9a78a29ccd0fa7986dff0f5ac9d06336, with 121 private packets
  verified and pushed. Prefix 0–7 intact. The two installs agree for 67 pages,
  619 blocks, including three missing torch imports on page 13 and one text
  difference on page 47. The remaining 22 cells are page 65, Twins. Both
  installs hit the 900-second cell timeout. Retain both results. Use this
  same plans SHA for the separate [A-3](briefs/A-3.md) supplement.
- [Short checks](briefs/short.md), commit 3130715f5da. Both workers completed,
  all snapshots verified and pushed and workers and disks removed. See
  [ties, dose and routes](runs/seams/). G pilot v1 held on design review, v2
  cleared after remediation. [Nine pilot records](runs/G-pilot-v2/) are for
  wiring and cost only. Main cleared independent design review, see below.
- [Scale and independent checks](briefs/reviews-scale.md), d081a9d2850.
  Independent witnesses in [review1](runs/review1/) support the five findings.
  All 16 [timing cells](runs/H-ladder-pilot/) completed at 5d38c87bc62. The worker and disk were removed.
  Compare the learner and baseline before interpreting incremental RSS.
- [G production release](briefs/G-release.md) at ed86922e4edc870d7fae8cd3433071b3adc75621.
  The first eight non-survival cells at indices 0–6 are verified at e046f0c94cd.
  The initial survival request exceeded the regional family CPU quota. No worker or
  disk was created. The launcher charged its reservation. Keep concurrent workers
  to three unless quota changes. The replacement passed its seven-record gate
  at 2cdc88724ff. All 63 initial trials were independently reviewed. Both
  groups were released at 16:59 Pacific. Non-survival and survival have
  separate live workers expiring at 18:41 and 19:54 Pacific respectively.
  Do not dispatch another copy. Compare each incremental live or final object
  with the local files under runs/G-main. Ranges and group metadata are in
  [the supervisor](briefs/G-group.sh). No confirmation authorized by this brief.
  Sol monitors, coordinator verifies and pushes incremental private snapshots.
  Check the exact per-index files and remote partials before any restart.
  Through fffaaea52cc, GN ranges through 299 are complete and range 300:400
  is in progress. GS through 111 is complete with the next 56 in progress.
  Keep monitoring the GS lease. Neither worker may run a second assignment.
- F evidence review ongoing. [Fixed-record probe](probes/F/evidence_replay.py)
  and [eight laws](probes/F/evidence_laws.py) await the [evidence wave](briefs/evidence.md)
  at a00696dcaf84a0fbe8d57ef8a4ec494fb4b87d30. Use the next available slot.
  This includes the [D checks](briefs/D-2.md) and [independent bootstrap
  reproduction](reviews/D-bootstrap.md). Reconcile every table and warning.
  A three-refit support issue awaits the independent output. Keep the ideal
  rank example separate from any empirical coverage claim.
  Also covers page 13 with the optional extra, page 47 display differences
  and [B1-2](briefs/B1-2.md). No registered study reruns.
  Reviewed fixed evidence and examples at d27ec779148. The same worker will run
  the first [R batch](R-primary.md) for X146, X147 and X149 and the excluded
  [X151 smoke pilot](briefs/R-primary-sampling.md). Independent design review
  approved only the pilot at c2a06779055, with all main runs held. Check raw
  label counts and withholds. The revised [main](briefs/R-primary-main.md)
  specifies 70,100 attempts and has conditional approval pending the pilot,
  driver smoke and [wrapper verification](briefs/R-release.md). Review held the
  first wrapper. Re-review at 85a3e31e48 approved pilot and fixtures after
  isolating the deadline guard, now corrected at a00696dcaf. Require all seven
  fixture PASS lines, five driver PASS records, accepted pilot and real backup
  preflight. Reconfirm release and freeze plans SHA across all main assignments. No confirmation until triggers and separate release.
  A [fixed historical batch](briefs/historical.md) for X151, X152 and X156
  at fc095021685 awaits a separate two-hour assignment. Retrieve archived
  originals via the parent of each row's closing commit before deciding
  whether reconstruction is necessary. [Recovered witnesses](briefs/R-recovered.md)
  at ec85e0d5ac0 supply 15 additional fixed-input checks, unstarted.
- The [second timing ladder](briefs/H-ladder-2.md) cleared review for controls
  and early batch only at 200b0c4459. Use 788fe1b41a00a224c0bc7f066ae5b2f068dba4b2,
  which additionally checks environment equality, handles unique environment
  records on replacement and requires the coordinator gate on recovery. No active
  scale assignment. Next free slot after evidence or non-survival calibration.
- G summaries require all 4,100 verified records. Use the commands in G-main
  through [G-summary.sh](briefs/G-summary.sh) from a full results checkout.
  Check nominal survival comparisons separately from screening thresholds.

## Outstanding

Reconcile independent results, review each new serious finding to closure, and
add a separate priority roadmap row per new confirmed cause via a plans PR.
The B4 MSM distinction is documented. Finish G and review all endpoints against
the frozen gates. Resolve any confirmation requirement under separate review.
Continue [coverage](../external-follow-up-audit-findings.md#coverage), including
per-ID historical reproductions and variants, supported-setting stress and
evidence checks, remaining journeys, post-fit checks and scale ladders. Related
unit tests alone do not count as the requested replays. Preserve all partials.
Check every workstream against the original protocol before closing #1731.
