# Audit handoff · 2026-12-19–20

## Closeout · December 20, 10:54 Pacific

**Execution ended. No active workers, disks or unreserved launcher hours.** This entry supersedes all earlier launch instructions, outstanding lists and provisional findings counts below. All original checkpoints and partials remain evidence. Do not restart prior assignments. See the [report](../external-follow-up-audit-findings.md), [scope by historical ID](reviews/R-final-limits.md) and [post-fit ledger](H-post-final-results.md).

The report records 126 confirmed causes, including 26 critical, eight major, 76 moderate and 16 minor. [Independent review index](reviews/protocol-gap-review.md) covers the 34 critical or major findings. Priority rows X184 through X309 correspond to EFA-001 through EFA-126 by ID. [X309](https://github.com/esbraun/cleverly-beta-plans/pull/1787) separates the BRR refusal guidance from X278. The prior release queue entry keeps position 292. See [audit PR #1731](https://github.com/esbraun/cleverly-beta-plans/pull/1731) for final check and merge status. No library changes in this workstream.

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
[PR #1739](https://github.com/esbraun/cleverly-beta-plans/pull/1739) merged
X207 for EFA-024. [PR #1740](https://github.com/esbraun/cleverly-beta-plans/pull/1740)
merged X208–X210 for EFA-025 through 027 at report 6095ab54f62.
[PR #1741](https://github.com/esbraun/cleverly-beta-plans/pull/1741)
merged X211 and X212 for EFA-028 and 029 at report aac4f3f6430.
[PR #1742](https://github.com/esbraun/cleverly-beta-plans/pull/1742)
merged X213 for EFA-030 at report 8f829393a2b.
[PR #1743](https://github.com/esbraun/cleverly-beta-plans/pull/1743) merged
X214 and X215 for EFA-031 and EFA-032 at report 162943571b9. [PR #1744](https://github.com/esbraun/cleverly-beta-plans/pull/1744) merged
X216 through X221 for EFA-033 through EFA-038 at report 71154cb5136.
[PR #1745](https://github.com/esbraun/cleverly-beta-plans/pull/1745) merged
X222 through X227 for EFA-039 through EFA-044 at report 2b5193422aa.
[PR #1746](https://github.com/esbraun/cleverly-beta-plans/pull/1746) merged
X228 and X229 for EFA-045 and EFA-046 at report f566821c734. [PR #1747](https://github.com/esbraun/cleverly-beta-plans/pull/1747)
merged X230 for EFA-047 in report b17aff86b41. [PR #1749](https://github.com/esbraun/cleverly-beta-plans/pull/1749)
merged X231 for EFA-048 in report b578c944de6. [PR #1750](https://github.com/esbraun/cleverly-beta-plans/pull/1750)
merged X232 and X233 for EFA-049 and EFA-050 at report 1f99fa71f55.
[PR #1752](https://github.com/esbraun/cleverly-beta-plans/pull/1752) merged X234–X236
for EFA-051–053 at report ceecd663b0d. [PR #1753](https://github.com/esbraun/cleverly-beta-plans/pull/1753)
merged X237–X238 for EFA-054–055 at report a47660fd6e6.
[PR #1754](https://github.com/esbraun/cleverly-beta-plans/pull/1754) merged
X239–X242 for EFA-056–059 and the extension to X221 at report 2b621e23df0.
[PR #1755](https://github.com/esbraun/cleverly-beta-plans/pull/1755) merged
X243–X244 for EFA-060–061 at 49c40ce3c8f. [PR #1756](https://github.com/esbraun/cleverly-beta-plans/pull/1756)
merged X245–X246 for EFA-062–063 at 28dfcd9a7eb. [PR #1757](https://github.com/esbraun/cleverly-beta-plans/pull/1757)
merged X247 for EFA-064 and the additional X237 evidence at bd840998e6c.
[PR #1758](https://github.com/esbraun/cleverly-beta-plans/pull/1758) merged
X248–250 at 8157d9d6869 for EFA-065–067 in 92fe604701c. Seven more
diagnostics and guide issues since #1757. EFA-068–071 at 7db3afd380d
have X251–254 via [PR #1759](https://github.com/esbraun/cleverly-beta-plans/pull/1759)
at 75b437986e2. EFA-072–078 at 3d5a2fa0d6a have priority rows X255–X261
via [PR #1760](https://github.com/esbraun/cleverly-beta-plans/pull/1760) at 0812b48b301.
EFA-079 and 080 at 3e9ee49be14 have X262 and X263 via
[PR #1761](https://github.com/esbraun/cleverly-beta-plans/pull/1761) at b83dbe88d28.
EFA-081–082 at 51664f3963d have X264–265 via
[PR #1762](https://github.com/esbraun/cleverly-beta-plans/pull/1762)
at 821f19aefc0. EFA-083 at e5ab983fe24 has X266 via
[PR #1763](https://github.com/esbraun/cleverly-beta-plans/pull/1763)
at 429b1d80021. EFA-084–087 at 3d4520eafd0
have X267–X270 via [PR #1764](https://github.com/esbraun/cleverly-beta-plans/pull/1764)
at 02e4bfebb86. [PR #1765](https://github.com/esbraun/cleverly-beta-plans/pull/1765)
merged X271–272 at 386ca60ac60. [PR #1766](https://github.com/esbraun/cleverly-beta-plans/pull/1766)
merged X273–276 and extended X221 at a37d289317a. Report cc021842e8f
added four. [PR #1767](https://github.com/esbraun/cleverly-beta-plans/pull/1767)
merged X277–280 at 36e234b7041. Report 266c64519c8 recorded 97.
[PR #1768](https://github.com/esbraun/cleverly-beta-plans/pull/1768)
merged X281–283 at a626df872d1 from report b3aa1ab116f.
[PR #1769](https://github.com/esbraun/cleverly-beta-plans/pull/1769)
merged X284–285 and extended X221 at 7a6a1aa0bd4. Report 1cf74d377ae
reached 102. [PR #1770](https://github.com/esbraun/cleverly-beta-plans/pull/1770)
merged X286–288 at 902b9722cf6. Report 2d6b6ff0f75 has 105 confirmed,
including 25 S1, six S2, 60 S3 and 14 S4. Next X289, order 272. Check main first.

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
  groups were released at 16:59 Pacific. All 3,600 GN records checked through
  96fac3c47ba. GN finished cleanly and the worker and disk were removed.
  All 500 survival indices complete, 67 verified backups at 53b279bfddf.
  GS worker and disk removed. Three summary jobs finished on GCP, zero exits,
  four verified packets at 46abf5d69f5. Summary worker and disk removed. See
  [G results](G-results.md). Independent review agreed, no confirmation.
  Compare every incremental private packet with runs/G-main per
  [the supervisor](briefs/G-group.sh). Check partials before any recovery.
  No confirmation authorization.
- [Evidence wave](briefs/evidence.md) at a00696dcaf84a0fbe8d57ef8a4ec494fb4b87d30.
  All 17 snapshots verified and pushed by df23421e682. Worker and disk removed. [D
  bootstrap](reviews/D-bootstrap.md) confirmed. Reconcile [D tables](runs/D-2/)
  and options further. [F checks](F-continuation.md) received [independent
  review](reviews/F-evidence.md). The three torch examples passed on both
  installs and expanded display matched page 47. Full hospital calls finished
  with 60 descriptive draws each, no failures. Interpret the [fixed R
  checks](runs/evidence/primary-data.jsonl) for X146, X147 and X149.
- [D-3](briefs/D-3.md) started at 18:57 Pacific on a one-hour worker at
  c6c9dff629c5c7a5a1b67cd413f7d788ad0c48e1 for the alias and support witnesses,
  independent attempts and the fixed-input band witness. Six packets verified and worker removed.
  See [D reconciliation](D-verified.md) and [review](reviews/D2.md). D-011 and
  D-012 independently confirmed S3 provenance, EFA-039 and EFA-040. No repeats.
  [B2 pilot approved](briefs/B2-pilot-release.md) at 2fb314e5492c3bc909265f550d3012e6298f16b4,
  [six completed stages](B2-pilot-results.md), seven verified backups.
  Worker and disk removed. [Wide release plan](briefs/B2-wide-release.md)
  at 2bbaab2796f4018b433ac92851690a381ac25c86 cleared review for the
  100k rung only. Started b2-wide-a at 20:45 Pacific, four-hour lease.
  Completed at e361e53f09ee309c9b4c13d8a29b254eccbd5e5a. All 17 packets verified,
  worker and disk removed. [Checkpoint review](B2-wide-results.md) cleared b2-wide-b
  at that SHA, four hours, all five primary stages at 300k subject to each precheck.
  No sampled refutation until the ATE ladder finishes.
- X151 [main release](briefs/R-main-a.md) after independent acceptance of
  [the 54-fit excluded pilot](runs/R-primary-sampling/pilot) and both synthetic
  checks. Use the same frozen SHA as the evidence wave for all 70,100 attempts,
  recovery and summaries. The rmain-a assignment completed at 18:54 Pacific,
  119 verified backups, 1,402 chunks, summaries and all verify steps complete
  through 81fb872dca8. Worker and disk removed. No errors or invalids.
  Only tail15 has triggered
  [4R confirmation](briefs/R-confirm-release.md) so far. Independently approved,
  completed using the verified wrapper at 783d6805a5f, 23 packets, 320 chunks.
  The separate 16,000 attempts gave 14,995 covered, clear alarm. No further runs.
  Worker and disk removed. See [main results](R-primary-results.md) and [review](reviews/X151.md).
  Verify-sampling (3aaa6ccb397) stopped on interleaving in concurrent stdout.
  Preserved the failure. Required repeat-band checks had not yet started. The
  first setup-only attempt to run the remainder lacked shell variable base.
  Used the existing worker, environment and pinned one function with base set
  to the audit directory to complete them once. Three packets verified. Worker
  and disk removed. [Band results](Band-results.md) scoped to non-indexed helpers.
  [Verification-only retry](reviews/X151-verify.md) with the revised token and
  serial hash comparisons independently reviewed at ef60069f114. No repeats of
  any fit. All 1,722 chunks and 86,100 attempts verified at 68719d32bb7.
  [Independent tally](runs/R-verify/tally.jsonl) confirms decisions. Zero unexpected
  statuses and no pending confirmation. Both backups verified.
  Worker and disk removed.
  A [fixed historical batch](briefs/historical.md) for X151, X152 and X156
  at fc095021685 awaits a separate two-hour assignment. Retrieve archived
  originals via the parent of each row's closing commit before deciding
  whether reconstruction is necessary. [Recovered witnesses](briefs/R-recovered.md)
  and [X157](briefs/R-odds.md) share a two-hour worker under odds-plus at
  8b1c4b0689abb9cf54583c1a2bf90366612942a1, unstarted.
  [X158 through X162](briefs/R-policy.md) at f55556a2965f1573cf894fb939a75c0ee28a5b03
  includes the independent mediation, S0 and import checks before the archive
  cases. All 13 backups saved at 4c3aab919b7. Worker and disk removed.
  [Independent S1 confirmation](reviews/R-mediation.md) for interventional
  ratios without Z. [Policy results](R-policy-results.md) integrated as EFA-041 to 044.
  [Historical resource pilots](briefs/R-scale.md) cleared independent review at
  cc075c982eafd9c40a3ba14da19d9d3093ab4b24. First 18 checks only, one hour,
  interrupted before warn reached the library by a missing harness checkout.
  The environment, price and warn were backed up at 9520d04a11f. Worker and disk removed.
  The [recovery](briefs/R-scale.md#recovery-after-the-incomplete-checkout) completed only the 16 untouched cases.
  [Pilot results](R-scale-pilot-results.md) and 17 backups verified through 9d69820c602. Worker and disk removed.
  [Seed-1 warning pair](briefs/R-search-warning.md) released at
  0390efa74a0c731b1832f2aefd92ae5638c79467. No seed-0 repeats.
  [Results](R-search-results.md) at ff5fea9072d. Three packets verified, worker
  and disk removed. Warning present for greedy only. Guide discrepancy EFA-047.
  [Early fixed](briefs/R-res-early.md) cleared 8 cases only at
  418d5715d59ff8f35f7aecdbc266e605ee5564fc. All further pilots held.
  [Mid assignments](briefs/R-res-mid.md) eight bounded groups approved after
  guard and cutoff remediation at 251857bbd2d5599d0267abddac1e5afbc23a1aac.
  [Late cases](briefs/R-res-late.md) cleared for the 27 pilot cases only at
  db760b518e46c8fb0bcacce3fed314d5244ab0ec after X176 corrections.
  Check stage records and stderr even on zero exit. The original rank
  instrumentation starts after planning. No planning peak conclusion.
  [X158 excluded dose pilot](briefs/R-dose-release.md) approved at
  7956b9081a8211ce0807d8f1ace4e8edd73caeee. Include archived X158
  probes and studies/a1 in the sparse plans checkout. All 56 pilot attempts completed,
  outputs at f4a595d449f, worker and disk removed.
  Read-only [dose summary](runs/R-dose/check.jsonl) all 56 attempts and 27
  planning rows, no alerts. Both backups verified and worker and disk removed.
  [Reviewed pilot](R-dose-pilot-results.md). [Proposed worker](briefs/R-dose-worker.md)
  rejected for a degenerate control, fixed before any launch. Independent review
  approved synthetic smoke only at 9cd9868c5b4e270359dd25323c74a84317434d9c.
  [Smoke](runs/R-dose/smoke.jsonl) passed all three gates at 111da218c81.
  Zero fits. Two backups verified, worker and disk removed. Independent review released history, fresh and main only.
  Reconcile records before each launch and hold all confirmations. Use the same revision after any release.
  Include the same archival directories as for dose-pilot in each sparse checkout.
  Private namespace clear before first assignment. History started at 20:12 Pacific,
  all 113 attempts verified against fit and verification hashes at 28fb45be0b4,
  18 backups, zero exits, worker and disk removed. Fresh started at 20:23 Pacific,
  all 560 attempts verified at bdfe3f4f93d, 71 packets, worker and disk removed.
  [F2 review](R-dose-F2-results.md) found no recurrence. No unresolved flags.
  Confirmed no other stages in private storage. Main started at 21:03 Pacific,
  five hours on rmain-dose-main-a at the same SHA. Require review on any
  nonzero status or unresolved flags. [Independent a2 review](reviews/X158-a2.md)
  at a339b0341b1 requires one fresh 4R for index 5. Four-hour allowance, same
  frozen worker SHA, no dispatch without separate confirmation release.
  Keep 3,741/3,980 and U=.949244 as first look. [a4 review](reviews/X158-a4.md)
  at deposit 54ca423f0ae requires index 5 only at U=.9499354 and retains direct
  alarms at indices 2 and 6. Both primary cells passed independent release review
  conditional on the remaining cells. Commands after full reconciliation
  use the same REV. Assign rmain-dose-confirm-a2-a 13900 84 targets=5 a2
  and rmain-dose-confirm-a4-a 24700 84 targets=5 a4. Four and seven hours,
  shortened VM prefixes efa-rmain-dose-confirm-a2-a and efa-rmain-dose-confirm-a4-a.
  Check private namespace with and without dec19. Review contrast and milder separately.
  [Independent challenge](reviews/X158-refute.md) retains one candidate issue,
  historical W1 violates the uniform density bound. Require independent
  recount and separate appraisal of [the bounded design](R-dose-support.md).
  No pilot released. [Deterministic plan](briefs/R-dose-support-plan.md)
  cleared at 7bcea8c444b22f48fb22ebd8922e0d855a116f6a. Require 37 events.
  [Contrast](reviews/X158-contrast.md) at bee4651aa5d has a direct alarm
  at index 10, 3,750/4,000, and requires targets=7,12 in one 4R only after
  separate release. [Independent challenge](reviews/X158-contrast-challenge.md)
  concurs. All main windows complete at 46af038537f69f09244401b41b08fb5cf72a218d.
  Matched all 2,000 chunks against both logs and verified all 193 packets.
  All checksums and terminal records present, peak 3,761,344 KiB, 27 MiB
  spool, VM and disk removed. Milder no coverage trigger, index 6 below
  minimum. Independent final review accepted exactly a2 index 5, a4 index 5
  and contrast indices 7 and 12 together for 4R. The coordinator releases
  those three assignments only under the original REV, one 16,000-attempt
  stage per cell. No prior confirmation prefix at release. No milder run,
  rejudging direct alarms or pooling. Contrast
  13900 84 targets=7,12 at four hours with short VM prefix
  efa-rmain-dose-confirm-ctr-a. Keep main and 4R separate.
  a2 active from 23:01 Pacific on the reviewed command. [Bounded law plan](runs/R-dose/support-plan.jsonl)
  at f2a7c1a1e40 passed computational checks, 37 records, both packets verified,
  worker and disk removed. No pilot release.
  [R-long](briefs/R-long.md) at 6463a64f87 needs two hours on its own worker.
- See the [primary-source estimator derivations](H-theory.md). The [second timing ladder](briefs/H-ladder-2.md) cleared review for controls
  and early batch only at 200b0c4459. Use 788fe1b41a00a224c0bc7f066ae5b2f068dba4b2,
  which additionally checks environment equality, handles unique environment
  records on replacement and requires the coordinator gate on recovery. The 15 control
  records passed at 95907542be. Early batch completed, all 48 cells passed exit and record checks.
  50 verified packets. Worker and disk removed. The GCP release check completed
  at 0bc12a44e9e2fdcda41dd8d7fdd9bdd5878dbd74. Two verified backups. Worker and
  disk removed. Independent review released learn-mid (16 cells, started at
  19:22 Pacific) and light-wide (38 cells, 19:29 Pacific) from this commit on separate 3-hour
  workers. Light-wide exited zero, 39 backups, machine and disk removed.
  [Light readout](briefs/H-axis-summary.md) ready at ab52b41473bfc07e443fcac20af31a74db772ece
  with all 70 L0 statuses zero. All 88 records at 5eb56819fba, both backups
  verified, worker and disk removed. [Results](H-L0-results.md) include two
  narrow mediation memory signals requiring buffer evidence.
  [Untimed owner checks](briefs/H-buffer.md) independently approved at
  d02d989859b7b47ea657a43d3c1d84b41554a38a. Inspect incremental fold events.
  Learn-mid 16 of 16 verified at 91ef45d2c54, 17 verified backups. Worker and disk removed.
  Midpoint reader scale-mid-summary from this SHA completed at
  7e0267e083acc398bddefe60ebeedbb06c3ce54e. Two verified packets, worker
  and disk removed. All counts matched. Independent review released edge-n,
  edge-p and joint at this revision. Elapsed ratios up to 1.496 justify
  a 1.5 scheduling multiplier only, retaining all cell gates and same-route
  joint predecessors. Allow 4, 5 and 5 hours respectively and deduct setup
  and dispatch margin. [Thread controls](briefs/H-threads.md) cleared at
  6cc1456ff2aea886c9188cd53705f36ab82b5ecc including prediction windows.
  See [scale decisions](H-ladder-results.md). No edge or joint release
  without the [midpoint check](briefs/H-ladder-mid-review.md) and review.
- [Longitudinal pilot](briefs/R-long-sampling-pilot.md) approved at
  9a2998a7e749f1e996e971a58821367f5ae463e3. Completed all 176 attempts, 178
  records at b1135aea274. Two verified packets, worker and disk removed.
  [Read-only gates](R-long-sampling-results.md) passed at 9ebccb9dfa7. Require 500 supported issued intervals before a
  supported main alarm. The eight conditional examples cannot check tail mass.
  [X165](briefs/R-long-sampling-x165.md) and [X164](briefs/R-long-sampling-x164.md)
  independently approved for collection only at 89e12e53d3abb79a8ae1d79d8271e8552b6fa438.
  No prior production prefix. X165 started at 20:58 Pacific, two hours,
  rmain-x165-a, 204 chunks. [Reader](briefs/R-long-read165.md) cleared at 80cfd1184bf for a
  separate assignment only after all 204 chunks, transfer and shutdown checks.
  X165 completed at 7ac06e1c508, 204 matched chunks, 18 packets verified, worker and disk removed.
  [Initial readout](runs/R-long-x165/read165.jsonl) at ed043ba98f4, 51 records, both backups verified,
  worker and disk removed. Sampler and mutation passed. Historical 200 all refused.
  Tail has 3,998 supported returns. Two training-fold refusals at seeds 30700406
  and 30701372 have all six identifying rows held out in fold four. Keep both and
  independently review. The reader flagged these as unclassified. No final verdict.
  **One reviewed 4R required** for tail only. Intercept at A1 3748 hits and
  A1 modifier at A2 3743 hits versus cutoff 3747, both near, only latter signals.
  No other primary triggers. Require independent review and one separate 16k
  sample under the declaration. No pooling. [Independent review](reviews/X165-first.md)
  resolved both fold refusals. The declaration's nuisance classes and the public
  calibration limits constrain attribution. Separate correctly specified law in design.
  [Confirmation](briefs/R-long-confirm165.md) independently reviewed. Assign
  rmain-x165-confirm-a at 1f4ad3f3cf4fc13549efded593f5366716e54e74, two hours,
  short.sh blob 3c7f1567b64e0c7beace84d6b43bdeed2d688069. Hold another hour for
  the subsequent reader on a fresh worker, conditional on complete verification.
  The namespace contained only the first X165 assignment before this release.
  Completed all 320 chunks of 50, dual hashes and 18 packets verified.
  Reader assigned long-confirm-read165 at 6284121a22d22dea27841d4446852b2cfca3a3f6.
  Fresh results at fd9fa9880b0. All five refusal flags across both looks
  match training-fold refusals. [Independent review](reviews/X165-refute.md)
  and [exact recount](runs/R-long-confirm165/recount.jsonl) at b87882b3357 confirm both alarms.
  Both readouts verified and workers removed. See [EFA-048](R-long-X165-results.md). No further r04b study.
  Separate [correct-nuisance pilot](briefs/R-sn-pilot.md) approved at
  97078bd7fa8a7ff34dea9854fade22b388ddc5b1 for 64 excluded attempts only.
  Cleared at ab4c9c808ae. Two packets verified, worker removed.
  [Separate main](briefs/R-sn-main.md) and [interface check](briefs/R-sn-assess.md)
  independently cleared at cfe7b784d25767c2b1d0fadeb103c307d7453608.
  Dispatcher 0d433120d142aeff1ff13f2baa0c9f7337209f7a. First stage only.
  Collect 360 chunks, then reconcile before readout. No previous GLM assignment.
  rmain-x165-glm-a released 21:56 Pacific, two hours, 6600 80 dense tail.
  Never pool these results with r04b. Verify all 12 commands and both controls
  and match dispatcher and hashes before assigning the separate reader.
  Collection completed at 8930989cf6dc1cdca012b52daedde753d970ce64.
  All 360 hashes matched and 22 packets verified. No problems, worker removed.
  Reader at this deposit completed f520f184bff, both backups verified, worker
  removed. [Both direct alarms](R-sn-main-results.md) support EFA-048, no 4R.
  [Independent refutation](reviews/SN-glm-refute.md) agrees. Separate approved
  [recount](briefs/R-sn-glm-recount.md) at 1f99fa71f551c401708311d358c95d78aa92973f.
  Recount at 92c024f95d8 agreed on all four records. Both packets verified.
  EFA-048 updated. Worker and disk removed. [PR #1751](https://github.com/esbraun/cleverly-beta-plans/pull/1751)
  merged the stronger X231 evidence after independent review and green checks.
  [Structural assessment](R-sn-assess-results.md) completed 8f0d2dcf49b,
  13 records, all controls pass, two packets verified and worker removed.
  X164 q05-a started at 21:22 Pacific after independent review. [Readout](briefs/R-long-read164.md) cleared
  at 9485887b67f only after all eight deposits. Check component controls independently.
  X164 q05-a complete at e135472af3d, 200 matched hashes, 2,400 returns,
  no inspection flags. About 23 min overall, peak 3,393,216 KiB, 1.5 MiB
  snapshot spool, 37 verified packets, worker and disk removed.
  Released q05-b only, same SHA, 200:400, two hours, started 21:49 Pacific.
  Completed 2ba51d4e1fd, 200 matched hashes, zero flags, peak 3,266,384
  KiB, 664 and 659 s fit windows, 37 packets verified, worker removed.
  q05-c 400:600 completed at 1b1b4a7acf9 with 200 matched hashes, no flags,
  32 packets, peak 3,329,264 KiB and windows 573 and 553 s. VM and disk removed.
  q05-d 600:800 finished at 0415144f393, 31 packets verified, no flags.
  Both 100-frame windows matched, peak 3,281,288 KiB. Worker and disk removed.
  No q05 performance reads. Twin-a 0:250 released at same SHA, two hours.
  Started twin-a at 23:00 Pacific. Hold each later range until the previous range verifies.
  Twin-a complete at 2284e81e12e, 41 verified packets, 250 matched hashes,
  750 frames, no inspection flags, peak 2,356,904 KiB, 2.9 MiB spool.
  Worker and disk removed. Released twin-b 250:500 at the same SHA, two hours.
  Separate interpretation, confirmation and recovery review.
- [X182 bounds](briefs/R-bounds-pilot.md) approved for the 30 excluded attempts only
  at 0390efa74a0c731b1832f2aefd92ae5638c79467.
  Include the archived X182/probes in addition to the audit in the plans checkout.
  Pilot completed at 115fc9ba1ea, 33 records and two verified backups,
  worker and disk removed. **Failed support gate** despite 30 issued intervals.
  All auto and autoomit fits are experimental on effective arm size.
  Preserve pilot. [Twelve fixed controls](briefs/R-bounds-control.md) only cleared at
  d3163b6e94e86328f1248fd1da1f72c420abcbd8. Expect 14 records, two supported auto
  returns, four warnings on tight only. [Observed exactly](R-bounds-pilot-results.md#paired-eligibility-checks)
  at c0f36a849f1. Two backups verified, worker and disk removed.
  [Revised excluded pilot](R-bounds-next-pilot-results.md) at
  f6d0fe474f72f583ca272ad484a44ab2836e27de, 200 attempts at 646dddda0de,
  two packets verified, worker and disk removed. Revised operational gate
  passed, zero supported issues. Cleared for separate no-fit smoke only
  at 3f6a1982935a95c7089f04b625dfbce7946704ca.
  Smoke c754b87f68f passed, fits=0, released=false, both packets
  verified and worker and disk removed. Independent gate review approved history and main. Frozen
  [release](briefs/R-bounds-next-release.json) 079cee0bfbed8764e76a25c87eb3ca2b9b3052aa
  pins both packets and retains the failed original gate. Two hours each,
  6700 84 per [protocol](briefs/R-bounds-prospective.md). No confirmation
  without a separately verified and approved trigger.
- [Core diagnostics](F-core-results.md) ran once at
  2b1df93d1b2ecfddcb53a351298dcab71af63505 and finished at d9b5b7793b2.
  Two verified backups, worker and disk removed. Keep both variance misses
  against the incomplete expectation. Test the omitted leverage factor using
  the [existing transcript](briefs/F-core-variance.md) with no refit. The
  [worked examples](briefs/G-worked.md) reviewed at the same input SHA share
  a one-hour assignment with that arithmetic and the longitudinal verifier
  at dccd2b2fb9a4821fff21348b35146725967bdf53. Five verified backups at f10ae5ede0b, worker and disk removed.
  F variance reconciled. Longitudinal checks complete with no issues.
  All seven DVDS pairs matched, all six nontrivial controls separated.
  [Pension converter](briefs/G-worked.md#conversion-recovery) needs pandas before
  any fit. Run only pension-reader for this example, same estimation environment.
  Share the lease with [the authors' RHC results check](briefs/G-rhc.md).
  Assignment pension-reader approved for collection at 98628fc7eefa99b1514479157693c3ea917e0b21,
  completed at e7415251f3f, three verified backups, worker and disk removed.
  Wrapper status 1. Conversion succeeded. The first cross-fitted TMLE refused
  unknown outcome support before fitting. No new q bounds and no repeat.
  RHC exited zero. All three stacks converged. Both grid crossings matched.
  Two lower endpoint and two lower limit gaps exceed one basis point.
  [Independent arithmetic](briefs/G-rhc-diagnostic.md) released at
  f5593da698fc5a1009d344cf93c531c8b312389f. Inspect the switch and mutation
  controls even on zero exit. Completed at 0a7e7fff8ff, both backups verified.
  All controls passed, localized switches plausible, worker and disk removed.
  A [distinct pension example](briefs/G-pension-fixed.md) cleared at
  382b3d0c7dc49e8041a4b9dd02f85e8fd19c887e. Keep in-sample TMLE arithmetic
  separate from the five-split reference and the retained refusal.
  Released pension-fixed, one hour. [Fixed results](G-pension-results.md)
  at 4bd6b55936c. Both exited zero. All three packets verified, machine
  and disk removed. Arithmetic checks passed. SE difference across
  fitting recipes unresolved. No rerun.
- [Post-fit smoke](briefs/H-post-pilot.md) independently approved at
  2b1df93d1b2ecfddcb53a351298dcab71af63505, two hours. Only five cold
  cells. Review before the 66 pilot cells or heavy L1 refutations. The remaining fixed replays, notebook and
  resource pilots stay queued behind the current assignments.

## December 19 late shift

- X158 first confirmation rmain-dose-confirm-a2-a started at 23:01 Pacific.
  At d2d2d802b38 the first six windows verify, with 504/1600 matched hashes.
  Check the current private prefix and committed logs before further work.
  Keep a4 then contrast in order. The [recount](briefs/R-dose-recount.md)
  passed [preflight](reviews/X158-recount-review.md) only. Seal each final
  commit, data tree, log tree and wave file. Require a final provenance
  review before any recount. The bounded design planning job passed all
  37 records at f2a7c1a1e40. No bounded pilot release.
- [Fixed targets](D-new-targets-results.md) at 8947793246a and
  [replay](reviews/D-new-targets-challenge.md) at cddcbc29f97 agree in
  all 33 records. Both workers retired. [Supplement](D-supplement-results.md)
  at deb6934a0ce passed 16 controls. Follow up the residual metadata and
  [G10 control](reviews/D-g10-refute.md), approved at
  3715371aa9bcc62c055667dc2318c842e6b8037c as support-g10, one hour.
  Require all three returned rows and complete evidence strings.
- The E recount at d3ee2f5 reproduced 251 main results and the worker
  and disk were removed. The w25-only 4R used rmain-e-plus-confirm-a
  at 63bf4ca9a36d96fdfa7215e124c1bda21713a096. Matched all 400 hashes,
  20,000 attempts, 10 verified packets, peak 2,165,104 KiB, 4.1 MiB spool.
  Retired VM and disk. Readout e-plus-confirm-read approved at deposit
  a468f449a2253aea5d0f750d0a8e079e1c9f2c02 with worker SHA as argument.
  Expect 16 records. Use the separate stage without pooling or retesting
  bias or direct alarms. Obtain independent review.

## Checkpoint near 23:41 Pacific

- [G10](runs/evidence/scope-g10.jsonl) at 6894259717f has all three
  supported returns. The categorical contrast emitted its own sparse
  influence warning. The efficiency caveat appeared on the continuous
  fits only. [Auxiliary reporting](C-auxiliary-results.md) verified
  at 254b72fa06d. Both jobs had two packets each, exit zero, empty
  stderr and their VMs and disks removed.
- [Residual D reader](briefs/D-scope-residual.md) at 9a6fc0891ae is on
  hold for independent review and fixes. Require a new gate before any
  dispatch. The held reader has no results.
- The [separate w25 reader](runs/E-plus-confirm/read.jsonl)
  completed at 6195273b47a, 16 records, both packets verified and VM
  and disk removed. [Independent review](reviews/E-plus-confirm-challenge.md)
  confirms the coverage alarm at 18,798/20,000. Extend X237 after
  independent numerical checks. Two [preflighted](reviews/E-plus-second-preflight.md)
  one-hour assignments at d3d163d4713a3d089aa17b710da72e0d8d433e53
  are cleared. Use e-plus-confirm-recount and e-plus-guide,
  separate fresh workers with the original seeds, no repeated samples.
  Four recount records and seven guidance records. Check the controls
  separately from the shell status.
- Twin-b started at 23:28 Pacific. Range 250:350 verified. X158 a2
  verified through 840. Check the current deposits before new work.
  X182 historical replay verified at c0303ef0d54, all three original commands and ten packets with no repeat. Local SSH process returned a negative code after remote exit zero. The second status check is separate from replay. Preserve the original
  failed pilot and assess history without an alarm.

## Independent checks after 23:45 Pacific

- [X182 new sampling](R-bounds-next-main-results.md) fully verified at
  312cfb2154d, 400 chunks, 16 packets and 20,000 issued intervals.
  No supported issues. [Review](reviews/X182-main-challenge.md)
  confirmed three pooled alarms were experimental only. No 4R trigger.
  The second historical SSH check was clean. Both workers and disks
  were removed.
- The [w25 recount](runs/E-plus-confirm/recount.jsonl) at 5e11fa9de66
  independently matched all 16 readout records. The guide probe is next.
  The [residual reader](reviews/D-residual-preflight.md) was corrected
  and cleared at e30cbfc4dbeb2cf451a3b652b016bee7a4bc90d9, 29 controls.
  Run support-scope-residual with both the four tables and main packet.
  The [public memory comparison](briefs/F-public-memory.md)
  at ef2d9350b43 awaits separate review. The crossings arm needs its
  reviewed scripts before use.

## December 20 · 00:02 Pacific

- Twin-b verified at 312829db4bc with 250 matched hashes, 41 packets
  and 750 frames. No inspection flags. Peak 2,361,000 KiB. Released
  twin-c 500:750 after retirement. It started around 23:57 Pacific.
  Hold twin-d 750:1000 for verification. Keep the same SHA and two hours.
  X158 a2 completed verification through chunk 1260 exclusive. Seal all
  final object IDs before the isolated X158 recount. No repeated jobs.
- The independently checked w25 confirmation and [advice controls](E-plus-guide-results.md)
  have two verified packets each. The latter completed at 405c1c53f5d.
  No surviving processes, both VMs and disks removed. The same five
  controls are described in EFA-064.
- [Registry reader](runs/D-residual/checks.json) completed at ac846b458c9.
  29 controls, 480 linked and 664 unlinked, no mapping flags. Preserve
  ten and one negative verdicts respectively. Three verified packets.
  Worker and disk removed. Check discrepancies against current measurements
  and public support text, including D01 and D02.
- [F memory preflight](reviews/F-memory-preflight.md) passed for f-memory
  ef2d9350b43f4a1d33dfc413318c8c0b305d872c. Started at 00:02 Pacific with a one-hour lease.
  [C preflight](reviews/C-crossings-preflight.md) released crossings at
  f6d3eb20da7572ddcdcfaa164eed94cc3a03c672. Use 1 hour.
  Check control results manually and preserve all failures.
  Then prioritize B2 300k as above.

## December 20 · 00:19 Pacific

- [Public memory](F-public-memory-results.md) preserved both packets of
  the failed f-memory check at a3c43851228. Separate reviewed f-node
  localization at 15ad2be0fee, two verified packets. All differences
  in the default fit were zero-weight departures. No fit discrepancy
  in the measured outputs. Retain the limits on unused responses in the
  constrained fit. Both workers and disks removed. No repeat.
- [Crossings](C-crossings-results.md) at 22d5c499eaf, all 65 observations,
  three packets, worker and disk removed. Four messages checked against
  the source and protocol. No incorrect estimate in those controls.
- Dose a2 confirmation at 6f582f1a411, all 137 packets, 1,600 chunk
  hashes matched. Zero review flags. 15,013/15,933 at index 5 met the
  alarm threshold. [Seal](briefs/R-dose-recount.md) at e4b17b48722.
  No promotion from this alone. Await independent adjudication, a4 and
  contrast plus the isolated recount. Worker and disk removed. Launched
  rmain-dose-confirm-a4-a with the approved 7 h lease. Twin-c verified
  through chunk 700 exclusive. Keep twin-d for after complete verification.
- Paired a-narration at c247bfebd8e. Three packets, 16 and 15 lines,
  statuses zero, stderr empty. Independent review needed for new
  candidates. [D limits review](reviews/D-limits-challenge.md) released
  support-limits at cb41947c335fc311348d5b2fd6b2b15d1fa0ce4d.
  Check all seven responses and every returned estimate, then B2 300k.

## December 20 · 00:30 Pacific

- Twin-c verified at 7fa987b3a6f, 42 packets with 250 matched hashes,
  750 frames and zero inspection flags. Peak 2,390,144 KiB. Removed
  instance and disk. Twin-d 750:1000 started around 00:27 at the same
  approved revision. After final verification and removal, reconcile all
  eight deposits before [readout](briefs/R-long-read164.md). No performance
  reads on the individual deposits. Use one hour, a fresh plans SHA and
  the reviewed reader and dispatch arm from 9485887b67f.
- [A2 review](reviews/X158-a2-challenge.md) retains one candidate. The
  warning concerns other rows. Uniform positivity is absent in that
  law. Do not promote before all three seals, recount and adjudication.
  X158 a4 started around 00:19. Confirm only index 5 and keep the
  approved separate contrast targets 7 and 12 for the next job.
- [Narration](A-narration-results.md) and [D public limits](D-limits-results.md)
  are reconciled in the report. Support-limits at ad5f9107abe had two
  verified packets and seven calls with 22 estimates. A and D workers
  and disks removed. A-107 remains unconfirmed. More availability and
  post-fit probes in preparation. No launch before independent preflight.
- B2 b2-wide-b at e361e53f09ee309c9b4c13d8a29b254eccbd5e5a
  started around 00:25 with 300k × 300. ATE completed at 309a096556e.
  Check each gate and all five outcomes before the next assignment.
  Keep the once-only sampled refutation for the largest eligible ATE
  and await review. Last budget report 144 VM-hours unreserved.

## December 20 · 00:39 Pacific

- All 78 roadmap rows merged with green checks. Preserved closed or older
  logs under archive/tracker-history.md. PR #1731 body updated through #1760.
  New status cells abbreviate the shared priority designation only.
- [iQuit example](briefs/G-iquit.md) cleared on 83307ce065439604534a84f0b0062186da42979a.
  One hour tilt-iquit. [Paired availability](briefs/A-availability.md)
  cleared on 08a3a838885d75a27ee31491f15b45b8c9bc92cc after fixing
  the single end-of-study outcome in the panel fixture. One hour a-availability.
  [Postfit](briefs/C-postfit.md) follows independent preflight only. Use
  distinct private worker names. Preserve nonzero results for adjudication.
- B2 at 300k passed the ATE, EP and rule gates. Gain in progress. Twin-d
  first 100 chunks verified. Dose a4 through 252 matched. Preserve all
  results before retirement. Use the first available slot for iQuit,
  then paired availability. Read X164 once all eight assignments are verified.

## December 20 · 01:02 Pacific

- [B2 300k](B2-wide-300k-results.md) verified at 75cf206e7cd, 17 packets,
  all five stages complete. [Seed reuse](reviews/B2-gain-challenge.md)
  invalidates gain uncertainty through this assignment. Keep every draw.
  Do not use the 300k deposit as a launch pin. [Amendment](briefs/B2-streams.md)
  at 06c28e4d6f25a563613bf54394dd81fdb3116998 awaits independent preflight
  before b2-wide-c, four hours. Hold d for a separate decision.
- iQuit e52c889d91c and [band controls](G-band-fixed-results.md)
  f5bb8a3b955 each have two verified packets. G-005 requires independent
  reproduction and severity review. [Calibration design](G-band-plan.md)
  approved at b29a84d21a6, pilot still under construction.
- Twin-d verified at 5e62803be7d, 42 packets, all 250 matched. All eight
  assignments reconciled. [X164](briefs/R-long-read164.md) reader dd81304a376
  two packets, all four bound checks pass, 45,600 experimental attempts,
  no supported screen. Await interpretation. [Availability](briefs/A-availability.md)
  at f8b0684f2dd stopped on the source runtime guard in WorkingBasis.fit.
  Two verified packets, exit 75. Preserve the partial and skip completed
  observations in any recovery. All finished workers above and disks removed.
- Postfit started around 01:01. Dose a4 verified through 672 at 2ae2bb62db4.
  H L1 n next on the launcher. Last budget preview 139 VM-hours left.

## December 20 · 01:14 Pacific

- [Verified density reproducer](reviews/G-density-refute.md) at 68f6185d9a7
  confirms a critical calibration assurance failure across public surfaces.
  All 158 refits paired, two packets verified, worker and disk removed.
  The contradictory null explanations also affect classifier users.
- Independent [pilot preflight](reviews/G-band-pilot-review.md) cleared only
  the excluded G pilot on 480b4c44cd85280df617e4d5488102a2e172f160.
  g_runner and coordinator on external/follow-up-audit-2026-12-19, private
  worker efa-dec19-g-band-pilot, prefix clear, one hour, 2,690 + 10 s,
  started 01:12 with 22 s setup. Enforce [the gate](briefs/G-band-pilot.md)
  and archive dispatcher times separately. Never use these indices for size
  or power. No production approval yet.
- Postfit all 29 records at 44dda5d1136. Three packets verified, disk and
  worker removed. Comparison of object-valued IDs hit a probe error. Check
  nested records, including omitted tests. [Availability recovery](briefs/A-availability-recovery.md)
  at aa47543000858005f5fe14fbd7229931c2eda166 [cleared](reviews/A-availability-recovery.md).
  The two earlier receipts match. Keep 14 completed and one interrupted
  source case closed. Only the exact planner preprocessing guard may pass.
- H L1 n running, first point cell at ebefbfbed71. A4 has 840 verified
  at 1bb72f543fd. Next b2-wide-c [cleared](reviews/B2-streams-review.md)
  at 06c28e4d6f25a563613bf54394dd81fdb3116998. Verify 21 substitution
  rejections, two mask controls and all prospective stage gates. Hold d.
  Last budget read $0.82 and 133 unreserved VM-hours. Never share profiles.

## December 20 · 01:23 Pacific

- [X164-F5](R-long-X164-results.md) readout reconciled. Old bound
  diagnostic reproduced at 32k, no supported verdict and no confirmation.
  The RMSE objective is separate from C4's named checks. EFA-083 is
  specific to the public learner wording.
- [G pilot](G-band-pilot-results.md) at 9b41e14f030, eight verified packets,
  setup 22 s, dispatcher total 156 s. All six plants signed and all
  controls passed. Worker and disk removed. Pilot records stay excluded.
  Production and readout still need independent implementation review.
- B2 c started 01:18 at 06c28e4d6f25a563613bf54394dd81fdb3116998.
  [Controls](runs/B2-wide/release/b2-wide-c/controls.json) at 2ea068334b9
  reject 21 substitutions and separate 16 vs 9 bottom overlaps. ATE pre
  admitted. Keep the earlier exclusions and review all stage decisions.
  A4 1,008 chunks verified at e5a57600b1e. L1 n point and conditional
  checkpoints at 7512de67d56. Last preview 129 VM-hours unreserved.
- [C comparison](C-postfit-results.md) at 1c76af7b318 has four provisional
  findings under challenge. Retain the trajectory error. Separate
  [field diagnostic](briefs/C-postfit-panel.md) at 85df8878423 needs
  preflight. Paired availability recovery ready on a future slot.
  The budgeted fleet remains at three eight-vCPU workers.

## December 20 · 01:33 Pacific

- The header-only count of 115 historical blockers and majors misses
  X148-F7's clustered case upgraded in its body. Scope now 116. Preserve
  all earlier TSV counts. Reconstruct the deterministic clustered
  covariance check and change folds, under separate preflight.
- [C review](reviews/C-postfit-challenge.md) cleared four reporting issues.
  Postfit-panel and contrast-review cleared at 3b81765e9029ae4538904b7683f6dccc1543354f.
  Use separate fresh one-hour workers per the preflight. Supplement the
  contrast runner with the supervision rules at d39911d5f5c. Keep the
  [independent reproduction](briefs/C-derived-review.md) at d39911d5f5c
  separate, pending preflight. No unmeasured contrast finding yet.
- [G implementation review](reviews/G-band-main-review.md) authorizes fresh
  primary packets only at 83b6258843cb6f82e8f94d73522afc02c7c37b90.
  [Brief](briefs/G-band-main.md) includes added mandatory recovery checks.
  One PJ1 and two LJ1 commands, independent two-hour workers. Freeze
  canonical receipts before separate short readouts. No confirmation
  release without evidence and review.
- B2 c [ATE](runs/B2-wide/release/b2-wide-c/ate-post.json) at 90e88765b81
  1M × 300, estimates 0.399346 and 0.803396. All four calls, 504.63 seconds
  and 11,589,824,512 bytes peak. EP started. A4 through 1,176 with both
  receipts at 76a61d05bd4. L1 n through tilt at d1efb9522ef. All active.

## December 20 · 01:56 Pacific

See the [02:00 dispatch inventory](briefs/dispatch-0200.md) for all current previews and active jobs.
Current superseding release log. All 87 confirmed findings still have merged
priority rows. EFA-088 / X271 (order 254) next. No new statistical verdicts.

- Dose a4 at least 1,596 of 3,200 chunks through both receipts at f8d1342e54c,
  continuing on rmain-dose-confirm-a4-a. Contrast follows a fully verified
  completion. No interim assessment. Check all seals before releasing recount.
- L1 million-row scale through [shift](runs/H-ladder-2/shift-L1-1000000-100.jsonl)
  at b66768c3f4d. First four warm medians 90.46, 132.90, 155.37, 340.76 s,
  plans matched. Longitudinal in progress. [Post-fit counts](H-post-theory.md)
  distinguish the underlying work from ladder observations.
- B2 million-row release c completed EP, rule and gain at 1dc07f0255a,
  ca1853d98da and 19bf8a6af98. Ranking started. Hold refutation until
  all receipts and the largest eligible size have been checked. Earlier
  sampling warning and revised stream requirements still apply.
- Next short GCP work includes contrast-review then derived-review
  ([clearance](reviews/derived-cluster-preflight.md)), paired availability
  recovery and postfit-panel. [G primary release](briefs/G-band-release.md)
  at 0e92752d768 authorizes just the three original windows on fresh workers.
  [Historical complements](reviews/R-complements-preflight.md) cleared at
  d5632673c2085290beda8a86395aacc6a66c12ba. X148-F7 reconstruction at
  cf92cb82320e713d6950d8f5bf884b74cd15d152 shares the derived-review clearance.
- [D author](D-full.md) and independent [C10](reviews/D-derivative-review.md)
  and [G51](reviews/D-guard-review.md) challenges await public evidence.
  Three clearances authorize one fresh one-hour GCP worker for each job.
  [support-full and derivative-review](reviews/D-full-preflight.md) at
  17bcf91ce17d1663dcf62d0f80755703b774a18b,
  [support-ledger](reviews/D-ledger-preflight.md) at
  f2598d7724ccb8f143454834341f953c40c69966 and
  [support-guard-review](reviews/D-guard-preflight.md) at
  398b23ee08853b9ed2c6e1aa4555f5ffda0c542d.
  Check all ledger controls manually. A successful process alone cannot
  certify the tables or clear any route. Separate any arm evidence from
  contrast evidence. No public examples or fresh replay decisions yet.

## December 20 · 02:11 Pacific

- B2 c final at 972fcfdba8eba6b91641bbf3cc652373b551bfdb. All 19
  packets reconciled, no survivors, worker and disk gone. [Results](B2-wide-1M-results.md)
  close all five primary runs. Authorize b2-wide-d on that deposit,
  `13900 auto refute`, four-hour lease, launcher efa-dec19-b2-wide-d,
  expected reference 300,000 and 2,000 sampled. Larger forecast exceeds
  guard. Run only once. Check all 61 sampled refits and 248 learner calls.
- contrast-review at 1e6cd0bba02 delivered 25 lines. Two receipts,
  clean exit and stderr, VM and disk removed. Independent evidence still
  pending. [Five additional journey checks](briefs/C-journey.md)
  cleared at 3f869ddefe99bc5fa777f65eea611cda48cf7997 for journey-checks,
  one hour on efa-dec19-journey-checks. Check all nested attempts.
- Dose a4 through 1,848 verified, in progress. L1 million-row
  longitudinal median 214.666 s at a1eb2594245. Survival started.

## December 20 · 02:21 Pacific

- EFA-088 S1 and EFA-089 S3 at a4034f5d74e have X271–X272 through
  [PR #1765](https://github.com/esbraun/cleverly-beta-plans/pull/1765)
  merged 386ca60ac60. 89 confirmed with 19 S1 and six S2. Next X273 order
  256. TRACKER has 665 bytes remaining. Keep dated log history and
  severity order intact when shortening our own entries.
- Independent point review at 426fb078ef7. Raw gradient SE diagnostic
  failed. The documented leverage rule accounts for it. See
  [challenge](reviews/C-derived-review.md). Postfit panel at 88374d98ba1
  matched all fields. Both workers had two verified uploads each, zero
  stderr, clean exits, no survivors and confirmed instance and disk removal.
- Availability attempt at aa475430008 stopped at identity comparison
  before any case. Both deposits at 45bc356f168 checked including empty
  output, stderr and no survivors, VM and disk removed. Retire that job.
  [Resume](briefs/A-availability-recovery.md) on launcher efa-a-availability-resume
  with job a-availability-resume at 9c50a48bd218f18bf150519512e48953f9def45e
  for one hour. [Independent clearance](reviews/A-resume-preflight.md).
  Fix JSON identity only, preserve original 15 exclusions.
- Dose a4 through 2,016 with both receipts at 4cb82fec2d9. L1 survival
  171.39 s at 72be1a1e768, six of eight million-row cells. Both active.

## December 20 · 02:42 Pacific

- D support-full 494d0b2b986, derivative-review 09b80f3a40b and
  support-guard-review 4b4bbd6879c complete. Respectively three, two
  and two verified packets, clean exits and empty stderr. See
  [arm calls](D-arm-results.md) and both challenges
  [C10](reviews/D-derivative-review.md) and [G51](reviews/D-guard-review.md).
  F44 disqualifies a different arm on the separate C10 inputs.
- [Ledger](D-ledger-results.md) ba32a8ce0cd verified three packets, six
  tables, all 17 controls, 459 IDs and 202 profiles. [Few-cluster check](briefs/D-few-review.md)
  at 3bcbe58a2ca5b9e31f367385780062eba470148d completed with two
  packets and 112 lines at 65dbfae80f4. All five workers retired
  with no surviving processes or disks.
- [Literal fixed reproduction](briefs/CD-witness.md) approved at
  39fdf59d06481828641f813b1104723968037cb3. Job support-witness
  on efa-dec19-support-witness, one hour. Require all three comparisons.
  Keep each alternate reviewer case separate. Hold D numbering through
  this comparison. Proposed D-027–030 to EFA-090–093, D-031 to EFA-038,
  X273–276 with native hazard scope in X221. Check additional survival
  cases separately. No reruns of sampling or timing cells.
- A4 through 2,436 at 3023361fa26. L1 million-row mediation in progress.
  After the D checks, remaining short work includes a-availability-resume
  then journey-checks. Proceed with the authorized G primary packets. Keep
  the conditional readers, B2 d, scale and historical releases distinct.
  Scale-buffer is pending. The [dispatch index](briefs/dispatch-0200.md)
  predates these completions.

## December 20 · 02:52 Pacific

- [Exact checks](CD-reproduction.md) through 1ab2b8497fa verified four
  packets, 42 matching records. See EFA-090–093 and EFA-038. Worker
  and disk gone. Supplementary [survival](briefs/D-survival-scope.md)
  support-survival at 81178e6427cc7fdb2fa59be46727a173fb6b07b8 and
  independent support-surv-review at e8608e1c598e75185081bdd305fa6cf4c7935ae3
  cleared for one hour each. Use distinct efa-dec19- prefixes.
- A recovery c67f86c2d06 verified five packets and all four ends,
  both runtime passes complete, all 15 source exclusions intact. Each
  77-call map exited 2 on the same four cases. Review these and nested
  discrepancies. Worker and disk removed. Exclude the interrupted object from all comparisons.
- A4 matched through 2,604, live 2,620 at d5732b7ba9f. L1 mediation
  completed at 008bed00173, warm 421.69 seconds. Last imed in progress.
  [Journey checks](briefs/C-journey.md) job journey-checks
  at 3f869ddefe99bc5fa777f65eea611cda48cf7997 for one hour,
  then survival before the G primary. No blanket restarts.

## December 20 · 03:03 Pacific

- [Availability](briefs/A-availability-results.md) reconciled. Both maps
  agree on 62 catalogs and four invalid declarations. Retired A-107
  using v0.2.11 docs, numbered A-108–111 as EFA-094–097.
  [Supplement](briefs/A-availability-supplement.md) 43cafadcab43c9ce8f36f5cb39e2291454003b7e
  previewed as efa-a-availability-supplement, one hour, pending review.
- [Journey results](C-journey-results.md) 26135bd76d9, six verified
  packets. The first four outputs were byte-checked against the verified
  archives after the synthetic event time labels tripped the email
  matcher. No data edits. All five exit 0. The palindromic action arrays
  did not discriminate reversal. C-114–116 in review. Check tilt eligibility
  on the study law separately. Survival original seven cases a5a932a9c22,
  two packets, verified synthetic labels and empty stderr. Both workers
  and disks retired. Independent literal reproduction on a fresh worker.
- X158 a4 verified through 2,772, live beyond at 5082df3654f.
  H imed still running. Proceed with [G primary](briefs/G-band-release.md)
  and cost pilot scale-post-smoke. Keep original and reviewer results
  separate, no resampling or replacing cases.

## December 20 · 03:12 Pacific

- [Tilt and noise review](reviews/C-tilt-challenge.md) and the two
  [survival records](D-survival-results.md) completed. The literal
  [independent check](reviews/D-survival-challenge.md) at 156c0eba8e7
  was byte-identical, two verified packets, no surviving worker or disk.
  EFA-038 extends to 16 more visit-4 targets. All 45 clustered intervals
  experimental. EFA-101 and 102 concern text. X221 and X281–285 on main.
- [Fixed tilt scope](briefs/G-tilt-scope.md) cleared at
  9bd50598e52c88960664671684a48a7d90ee7f85, one hour on efa-dec19-g-tilt-scope,
  89 records. [A supplement](briefs/A-availability-supplement.md)
  cleared at 43cafadcab43c9ce8f36f5cb39e2291454003b7e for 13 records
  per interpreter. Both are distinct new declarations. No restarts.
- P0 of [G primary](briefs/G-band-release.md) active from 03:06:46.
  First six incremental packets plus environment preserved through
  946d703cfff. G l0 then l1 next. X158 a4 through 2,940 and a partial
  at ece3deec9e8. Next contrast, then independent seal/recount gate.
  H imed still active. Next fixed tilt scope then scale-post-smoke.
  Keep timings on dedicated workers. Review tilt claims independently,
  including the actual evidence sentence and stored figure notes.

## December 20 · 03:22 Pacific

- [G release](briefs/G-band-release.md) P0 preserved at ca1ba374f91,
  1,250 files matched the verification digest, zero failures,
  18 verified packets, 2,665,292 KiB tree peak, 4.1 MiB spool.
  No process or disk survived. L0 longitudinal shard started about
  03:21 with the same approved pin. Reserve interpretation for the
  GCP summary after both longitudinal shards close. Do not confuse
  identifiers l0 and l1 here with the scale ladder learner settings.
- [H numeric](briefs/H-ladder-2.md) learn-edge-n at f65ac660c7b
  completed all eight million-row L1 cells with counts matching,
  11 verified packets including two inflight. Last warm 495.587 s.
  Progress to edge-p, joint and readout after the fixed checks and H
  post-fit pilot gates. See the [cost review](reviews/scale-gap-0311.md).
- [Validity gap review](reviews/validity-gap-0311.md) led to two
  independently cleared one-hour public checks after tilt. Use
  efa-dec19-support-boot-targets at 4a05eb1a238d88904d678d33399aa0692b9cebb8
  per [T01](briefs/D-boot-targets.md) and efa-dec19-support-band-targets
  at a78fb92c6fc05fc965dba9922e983a0a37d5dba5 per [T02](briefs/D-band-targets.md).
  Job names omit efa-dec19-. Inspect all six and eight records,
  respectively. No claim until the promised measurement and public
  qualification are checked. Any serious results need independent
  challenges and exact reproduction.
- Dose a4 through 3,108 and partials through 3899832078e. Inspect
  verification, summary and accounting before launching contrast.
  Recount held through all three input seals and new independent review.

## December 20 · 03:39 Pacific

- [Row and target index](D-coverage-final.md#row-and-target-index)
  cce93f0a296 covers all 459 IDs once each in the paired inventories.
  [T01 and T02](D-targets-results.md) six and eight records at
  48d06b1f8ec and d07929fd5a2. [Tilt](G-tilt-scope-results.md)
  89 records at bfd7d123461. All three jobs exit zero, two packets
  each, verified and retired. [D challenge](reviews/D-targets-challenge.md)
  and [G challenge](reviews/G-tilt-scope-challenge.md) support a literal
  [reproduction](briefs/DG-target-review.md) under §2.3. Approved
  d3ad7db8981068235183cee04d8ff34b32415687, one hour on
  efa-support-target-review, job support-target-review. Hold
  G-007 and D-034/035 through comparison. No coverage inference.
- A4 confirmation finished. All 3,200 chunks and 331 packets verified at
  0e29d76b94b65d0ef23b4d69c42e8fcccd4d906c. Target index 5 is
  dose 3.5 and bandwidth 1.2. Its provisional supported coverage is
  15,047/15,984. The two dose-4 alarms were direct main results.
  [Seal](briefs/R-dose-recount.md) at 9e4e12cac6b. H edge-n and a4
  workers and disks gone. X158 contrast started 03:28:36 on
  efa-rmain-dose-confirm-ctr-a. Keep 7 and 12 separate. No new test.
- [G primary](briefs/G-band-release.md) l0 active, next l1. H
  scale-post-smoke at 2b1df93d1b2ecfddcb53a351298dcab71af63505 started
  03:34:44. First three checkpoints at b938c51d9a9, excluded smoke only.
  Do not launch 66-cell pilot before review. [F/G fixed checks](briefs/FG-cross-check.md)
  approved at 939a3b141bea0f24e3ff88d8a1b735065f4e264b, one hour
  efa-dec19-fg-cross-check with job fg-cross-check. Require 33 and 7
  records and independent warning review. Hold after any missing outputs.

## December 20 · 04:00 Pacific

- G primary longitudinal 0–624 ecb22f42cf8 verified all 625 files,
  no failures, 38 packets, 3,698,680 KiB peak, spool 2.5 MiB. The final
  625–1249 shard began 03:53:48. Use both readouts only after
  reconciling the entire primary and an independent release.
  X158 contrast passed 420 matched chunks at 666cec9b88f.
- [Independent reproduction](DG-reproduction.md) at dae27763d33
  verified four packets, 103 identical records. Confirmed G-007 and
  D-034/035 as EFA-103–105. [F/G](FG-cross-check-results.md)
  fa52ab456de verified three packets and all 40 lines. Both controls
  and numerical checks passed on the stated paths.
- [Post-fit smoke](H-post-smoke-results.md) 9b1dc4775fe, six verified
  packets. L1 full refit per-fit ratios .96991 and .98022, excluded
  cold checks only. All four completed workers above and disks gone.
  Approved 66-cell scale-post-pilot from
  9b1dc4775fe23d96614296a0cd58a8070783f0bd, three hours,
  10,200 seconds capped by remaining lifetime less two minutes,
  on efa-dec19-scale-post-pilot. Preserve underscores in object names.
  Keep the two 10k L1 refutations and all main work held separately.
  [Implementation review](reviews/H-post-main-implementation.md)
  requires changes before the new supervisor is used for pricing or
  timing. Recheck amended code and synthetic controls before release.
  [Revised design](briefs/H-post-main-design.md) remains the basis.

## December 20 · 04:10 Pacific

- All EFA-001–105 have priority rows X184–288 on main. [PR #1770](https://github.com/esbraun/cleverly-beta-plans/pull/1770)
  merged 902b9722cf6. [Scorecard](../external-follow-up-audit-findings.md#confidence-scorecard)
  at 2c963ee595c includes Linux L0 measurements and the additional F/G checks.
  No library changes. Keep the audit PR open through final reconciliation.
- [G reader review](reviews/G-band-primary-reader.md) is conditional on
  all three producers. Only L1 remains live. [Contrast](briefs/R-dose-recount.md)
  through 588 verified at 83ce0ed6755. Pilot 66 in progress, preserve all
  partials. Never advance an interrupted key as unstarted.
- [Remediation review](reviews/H-post-main-remediation.md) clears **only**
  synthetic controls on study-efa-scale-post-main-check-s1-of-1,
  prefix of same name. Approve the [exact check](briefs/H-post-main.md#mechanical-commands-after-release-only)
  with leading syntax checks on GCP, mode check, attempt a, one hour,
  remaining lifetime less 120 s at dispatch, revision
  1949e4a20ac1063f6b825ec1d1e62f44c8f02665. Preserve three batches on
  external/follow-up-audit-2026-12-19, including the suffix on the
  environment receipt. Initial prefix check empty. Recheck budget, prefix
  and fleet at launch. All live inventory, pricing and timing held.
  Route reader under construction, dispatcher arm 400ff4c654d.
- **Hold historical-a before first launch.** Cross-fitted X151-F2 needs
  explicit bounds to reach the intended positives on continuous Y.
  Recheck F12 reason visibility, F6 equal40 and F17 mixed-law labeling.
  Preserve original scripts. Supersede the unstarted variants after review.

## December 20 · 04:20 Pacific

- All [G primary](briefs/G-band-read-release.md) windows verified on the
  committed tree at e6bb2051c5fa5d8e9dda270b4a26ed9ab16b0324.
  L1 contributed 33 packets with all 625 hashes, zero failures,
  2,800,696 KiB peak and 2.3 MiB staging. All three workers and
  disks removed. Two independently preflighted one-hour readouts
  next in order PJ1 then LJ1. No inference from partial records.
  X158 contrast through 756 verified at d53278180e8.
- Initial H supervisor check [546 records](runs/H-post-main/scale-post-main-check-a/check.jsonl)
  c472e475586, three verified packets, no stderr, all 544 keys in order
  and [three boundary checks](runs/H-post-main/scale-post-main-check-a/boundaries.txt)
  passed. Worker and disk gone. No timing approval. [Reader review](reviews/H-post-routes.md)
  led to amendments 9893166b20d. Further scheduling and RAM corrections
  in progress. Recheck the revised code and prospective commands
  independently. Keep earlier check separate. Hold H2 through pilot
  and prerequisite review. Protect remaining resources for both
  validity and the two joint default calls within the released limits.
- [Historical review](reviews/R-open-0406.md) and report corrections
  335f9ffc8a0. Superseding variants 67c7414a7e3162917920186228e28b691654cf0f
  await independent review, as do the proposed X151-F6 comparisons.
  Historical-a at fc095021685 retired unstarted. No repeat of any
  original primary study.

## December 20 · 04:28 Pacific

- Both primary readouts [PJ1](runs/G-band-read/g-band-read-primary-p0.jsonl) at
  493fa6f6f36 and [LJ1](runs/G-band-read/g-band-read-primary-l0.jsonl)
  at 1131864046f verified two packets each. Clean rejections 66 and 69
  out of 1,250, signed stale detections 100 of 100 per law.
  No repeat trigger. Independent statistical adjudication pending.
  Next authorized historical reconstruction r-cluster-fold.
- [Combined review](reviews/H-post-routes-remediation.md) authorizes one
  synthetic Python check. Release exactly its four commands at
  626d265f7794e46b2060bf12b27d54adfff12e25 on a fresh
  study-efa-scale-routes-check-s1-of-1, same private prefix, one hour.
  Two verified packets, two output records expected. Earlier shell
  boundaries unchanged. Keep live work held. Correct manual forecast
  notes before use. Continue monitoring and push through
  external/follow-up-audit-2026-12-19.
- [F6](reviews/R-F6-design.md) design cleared for implementation only.
  [Contrast](briefs/R-dose-recount.md) through 840 recorded at
  717cc029265. Do not draw more samples beyond the declaration.

## December 20 · 04:37 Pacific

- [G final primary](G-band-main-results.md) d5e1b223567 independent decision
  no new finding, no repeat. Both readout workers and disks removed.
  H [revised synthetic check](runs/H-routes/scale-routes-check.jsonl)
  at 0b0c4b3cc08 passed all controls for 544 keys, two packets verified,
  VM and disk removed. Keep manual forecast disposition on hold.
  X158 contrast matched 1,008 attempts at 7d8aead7c02. H pilot in L1 plots.
- [Original clustered reconstruction](runs/R/cluster-fold.jsonl)
  e1aae6e676b, two verified packets, worker and disk gone. Both original
  comparisons omitted leverage scaling. [Challenge](reviews/X148-fold-challenge.md)
  queued first after res-early-fixed. Approve [literal repeat and independent arithmetic](briefs/R-fold-challenge.md)
  at d1af8c7e379ab27ce97a11060549e178813dd3ad, one hour on
  study-efa-r-fold-challenge-s1-of-1. Preserve all original failures.
- [Historical-a and b](briefs/historical.md) cleared per [review](reviews/historical-remediation.md).
  Approve separate two-hour assignments on study-efa-dec19-historical-a-s1-of-1
  and study-efa-dec19-historical-b-s1-of-1 at
  67c7414a7e3162917920186228e28b691654cf0f. Retain original A list
  and add bins20,insample,classifier on B. Preserve any partials if
  6,750 s gate reached. No previously started part may be repeated.
- [F6 excluded pilot](reviews/R-F6-worker.md) approved at
  f169cff412f7ee04363610fc7d7d4dee1651fcdd on
  study-efa-rmain-f6-pilot-a-s1-of-1 for two hours. Use the [worker brief](briefs/R-F6-worker.md),
  explicitly include rows/X151 and verify archive paths. No main release.
  All prefix checks empty before these four new approvals. Verify
  private prefixes, budget, live workers, boot and protocol before each,
  preserve through external/follow-up-audit-2026-12-19.

## December 20 · 04:47 Pacific

- X148-F7 [reproduction](reviews/X148-fold-challenge.md) e1dea86a510
  verified three packets and both cases. All ten checks and four controls
  passed per case. No recurrence on the reconstruction. Raw p4 unavailable.
  Worker and disk gone. No new finding. Ledger corrected 90159769e97.
- [R early fixed](R-res-early-fixed-results.md) 2b700856e21 eight completed
  cases including intentional first-entry stop. Nine verified packets.
  Worker and disk gone. [R late](briefs/R-res-late.md) started on
  study-efa-dec19-res-late-pilot-s1-of-1. Keep cold and warm evidence separate.
- [R early gates](briefs/R-res-early.md) and the [independent readout](R-res-early-fixed-results.md#scheduling-recommendation)
  clear search, rank, trial, dosecheck, light, parallel and projection only.
  Release these seven groups at 418d5715d59ff8f35f7aecdbc266e605ee5564fc.
  Use the literal command in the brief with each group separately.
  Seven independent one-hour workers study-efa-res-early-GROUP-s1-of-1,
  same private prefixes, 34 cases total. No started part in these groups.
  Retain the 25 GiB entry gate, active foreground supervision, immutable
  backups, per-packet publication and cleanup. Check budget, occupancy
  and prior starts at each launch. Hold dose for ten preflight checks.
  No larger, warm or repeat assignment released.
- X158 contrast verified through 1,176 at fc151d75fdc. H2 pilot
  through all numeric and four L0 categorical operations. Three L1
  categorical operations last. No live diagnostic until their receipts
  pass and the reviewed suite is frozen again.

## December 20 · 04:50 Pacific

- Pilot 07708115a8ee4c866ef43016eab284a173b6fb48 completed and
  pushed all 66 original pairs. Verified all 67 packets including
  environment, zero gate errors, no survivors. No main attempts or
  exceptional notes. Independent review verified the final delta
  including all 133 new files and the earlier shell and Python controls.
  Only unrelated R changes to dispatcher since 626d265f779. Authorize
  [pilot diagnostic](briefs/H-post-routes.md) on fresh
  study-efa-scale-routes-pilot-s1-of-1 after worker/disk cleanup.
  One hour. Same private prefix and audit branch. Use full pilot
  deposit SHA as REV, [combined syntax](reviews/H-post-routes-remediation.md)
  then scale-routes-pilot with argument pilot. Expect two packets and
  680 lines, no slopes, 66 measured, 478 pending. Keep price and timing held.
  Continue all budget, single assignment, custody and supervision checks.
- R late pilot through lp355 at 449895f1eac. X158 through 1,176 with
  retained partials. No launch until spare capacity. Next F6 pilot
  and CatBoost p edge.

### 20 Dec, 05:00 Pacific · H2 first quotes and regression dispatch

[Post-fit pilot reconciliation](H-post-pilot-results.md) at 338fdcbab0f reconciles 66 cases, 40 unresolved work signatures and zero slope estimates. All pilot and reader receipts reconciled and workers retired. Allow **read-only price** at c9d693b52d106cef13ec4559bf662cb91378f9aa, one hour under the launcher, no estimator calls or timing authorization. Only prior main prefix is check. Use [supervisor](briefs/H-post-main.md) syntax checks, LIMIT from remaining lease less 120 s and pass `a price` then this literal SPEC and T = 120 seconds per key for gates, verification and transfers. Prior check phase took about 2 s, with about 23 s including setup. Review realized costs again before any measurements.

```
R1:1-1+R1:2-2+R1:1-2+A0:1-4+A0:35-38+A0:1-4,A0:35-38+A0:5-8+A0:39-42+A0:14-14,A0:27-27,A0:48-48,A0:61-61+A1a:1-6+A1a:7-12+A1b:1-21+A1b:22-42+A1c:1-5+A1c:6-10+A1b:6-6,A1b:15-15,A1b:27-27,A1b:36-36+A0:3-4,A0:37-38+A0:3-4+A0:37-38+A0:7-8,A0:41-42+A0:4-4,A0:38-38+A0:8-8,A0:42-42+A0:4-4,A0:8-8,A0:38-38,A0:42-42+A1a:3-3,A1a:9-9+A0:9-9,A0:11-12,A0:15-16,A0:18-19,A0:25-26,A0:29-30,A0:33-34,A0:77-77,A0:79-80,A0:83-84,A0:86-87,A0:93-94,A0:97-98,A0:101-102+A1b:1-1,A1b:3-4,A1b:7-8,A1b:10-10,A1b:13-14,A1b:17-17,A1b:20-21+A1b:22-22,A1b:24-25,A1b:28-29,A1b:31-31,A1b:34-35,A1b:38-38,A1b:41-42+A1c:1-1,A1c:5-5,A1c:6-6,A1c:10-10
```

Review the 28 alternatives individually. No overlapping runs. Require independent quote and work review before scheduling R1. Keep the source including short.sh identical through execution or reprice. The late regression pilot at 4488460fb09 finished all 27 with 28 receipts, VM and disk removed. Review repeated warnings separately. H1 p-edge launched under the existing authorization after n-edge completed. F6 excluded pilot dispatched under its own authorization at f169cff412f7ee04363610fc7d7d4dee1651fcdd. Contrast confirmation continues, no X158 decision.

### 20 Dec, 05:04 Pacific · clustered comparison and native warning controls

The F6 pilot at bd67a5e4c0f4ffcfcfdfbf7a1f16d7b0844a2982 passed [independent review](reviews/R-F6-pilot.md). I verified the seven packets, all 14 chunk hashes and 19 source hashes. All 56 readings issued experimental intervals and matched both variance identities. The three conditional statuses at draw 100006 are consistent with the 15-cluster floor. Keep all discarded-count exceptions in the reconstruction. Worker and disk removed. Only the pilot prefix exists. Release the [F6 main](briefs/R-F6-worker.md) under f169cff412f7ee04363610fc7d7d4dee1651fcdd, with that full evidence pin and unchanged two-hour reservation subject to fleet, spend and clock checks. Both designs required. No supported-label or coverage assessment from this comparison.

The [late readout](R-res-late-pilot-results.md) finds no new scale verdict. [Review](reviews/R-swap-warning.md) clears the [native warnings comparison](briefs/R-swap-warning.md) at 107d54050cc1800a008ee54d758221a7ad0e40ea. Allow two hours, uncapped then capped only. Only prior res-late prefix is pilot. Preserve stderr, inspect achieved refits and failures separately. Do not treat equal counts as proof of warning attribution.

### 20 Dec, 05:09 Pacific · paired default refutation costs

The [price review](reviews/H-post-price-a.md) and coordinator independently matched the 28 alternatives at b76263ae4e49169fe2fd19e5546be856d498cfc3. All 5 packets verified. The worker and disk are gone. Check and price are the only prior main prefixes. I matched the 11 script hashes, 71 prerequisites, 478 pending keys, refusal and controls, calculated 2,444.1243 s numeric and 2,409.8539 s grouped with no clock or memory holds, and verified 6,484.1243 s required through last start. Release **only #3** in that review for three hours at c9d693b52d106cef13ec4559bf662cb91378f9aa, attempt a, T 120, R1:1-2, digest 5ed26a1adbc7b0d2816ccf4e062c188105b1f0e119f00abcbdda818dd2502418, conditional on clean prefixes, clock, live spend, fleet and setup checks. Enforce both 3,500 s guards and check actual overhead. Neither pilot nor other timing runs again. Restore this entire attempt before any repricing. Use the newer dispatcher only with fresh prices. No supplement release.

F6 main started, first checkpoint within 29 s including setup. Contrast confirmation and numeric H1 p-edge continue. Keep one separate fixed public reproduction of the X158 point-of-use observations apart from the independent full saved-record recount.

### 20 Dec, 05:16 Pacific · all X158 inputs sealed

Contrast confirmation at 8abd4da3dc8d2430fb8a6e3d6c31c4b7766b7274 completed all 16,000 attempts. All 179 packets, both sets of 1,600 hashes and terminal status verified. Peak 2,750,092 KiB, spool 40 MiB, VM and disk gone. Indices 7 and 12 covered 15,041 and 14,925 times respectively out of 16,000 supported intervals. Both crossed the original alarm rule. All fits warned. No pooling, re-testing or finding verdict until reconciliation.

The [final seal](reviews/X158-seal-review.md) and [public API preflight](reviews/X158-witness-review.md) clear two distinct one-hour jobs at **9abc6a760f86144b096f6cb4e98fab2e972b76de**, [recount](briefs/R-dose-recount.md) then [witness](briefs/R-dose-witness.md). Neither prefix exists. Release both only under the usual live launcher checks. Do not start the second if the first fails validation. No further sampling.

F6 comparison at 9171c680ad6c69c109aae89195a212c12d6c5ea7 completed. All 60 chunk hashes, 19 sources and nine packets verified. Peak 1,796,264 KiB, spool 1.7 MiB. VM and disk gone. R1 started, numeric gate matched the price and ingredients. The first L1 p-edge checkpoint is published.

### 20 Dec, 05:22 Pacific · X289 merged, dispatcher recovery

[Report at 5c9ce2a4dc2](../external-follow-up-audit-findings.md) includes EFA-106 (S3) on the [clustered standard-error description](R-F6-results.md). Independent arithmetic reproduced the historical fixed ATT excess, all 12,000 experimental readings and both controls. Current public readings are descriptive only. [Plans PR #1771](https://github.com/esbraun/cleverly-beta-plans/pull/1771) merged X289 at ec7e0a4d0cb0d91dfa0071f188c07a03e3f1676c after review and green plans-check. Next free EFA-107 / X290.

The initial warning worker exited 1 **after** the uncapped case had returned zero and its evidence was uploaded. The shell helper clobbered the caller’s output prefix. Status looked for uncapped.stderr.status. No capped files, command or packet, no survivors, clean library. Two receipts at a3957a6817c967443a6508fa85d7f11e1d3374f0 verified and the worker and disk removed. [Independent recovery review](reviews/R-warnings-recovery.md) clears only the [untouched capped case](briefs/R-swap-warning.md#recovery-for-the-unstarted-capped-control-only) with one hour at **7c80c675205b22181127bc3906c55bc72f07fcdb**, res-late-warnings-capped. The prefix is unused. Replace the pins for the as yet unstarted scale-buffer and scale-threads with this same SHA. Probes and declared inputs unchanged. Keep all other releases. One hour each, subject to the launcher and backup checks. The read-only X158 recount is now dispatched. Numeric R1 and L1 p-edge continue.

### 20 Dec, 05:33 Pacific · X158 adjudicated, X290 merged

The [recount](runs/R-dose/recount.jsonl) at aef1cf23dde agreed on all 8,400 distinct chunks, 64,000 attempts, 19 decisions. [Independent replay](reviews/X158-witness-results.md) at 8747c6d204a matched all 204 points on 18 fixed fits including both endpoints. Two packets verified per job. Both workers and disks gone. [Challenge](reviews/X158-final-challenge.md) and replay reviewer agree on EFA-107, one S1. Lead with [fresh contrast](R-dose-F6-results.md), retaining the distinction between affected points, sibling warnings and earlier acceptance. No separate dose-4 extension or more sampling. Report 2590e0aadc6. [Plans PR #1772](https://github.com/esbraun/cleverly-beta-plans/pull/1772) merged X290 at b43d5e83e61d2d38151e8bac3b9178f69dc7d42f after independent review and green plans-check.

The capped recovery at a7dd00f0e05 returned zero, two authenticated packets, matching environment except plans SHA, 10 drift and 6 swap refits and no warning. Worker and disk gone. Uncapped repeated the identical warning 20 times on drift and six on swaps. File separately after readout. Early search reserved, only prior prefix fixed. Numeric R1 still active, H1 p-edge through tilt.

Authorize only [synthetic H2 reader controls](briefs/H-post-final.md) at 3e821dec49d8913736470ceda6af5eb2136c94d4 after [review](reviews/H-post-final-implementation.md), one hour, launcher label efa-hfinal-check-a, job scale-routes-hfinal-check-a, argument check, subject to fresh launcher checks. No earlier prefix. Require two records, verified termination and independent review. No live read until R1 and private state reconcile.

### 20 Dec, 05:38 Pacific · roadmap and early work

[EFA-108](R-swap-warning-results.md) reported at a6e0b2c8b58. [Plans PR #1773](https://github.com/esbraun/cleverly-beta-plans/pull/1773) merged X291 at 5ede717f4a061d013ac0d841a3808c0c3d474cd8 after independent review and green plans-check. All 108 confirmed findings have one priority row each, X184–X291. Next free EFA-109 / X292, order 275. Scorecard dbffbc40bb4 corrects the Gaussian cell 5 placement and separates missingness tilts. A final review suggested independently reproducing the exact saved public examples of EFA-048, 054 and 055 in addition to the completed recounts. No new draws or Monte Carlo screens.

Early search d1983428daa finished four cases with five verified packets, worker and disk gone. Rank next. H1 p-edge through tilt, default R1 numeric in progress. [H supplement](briefs/H-supplement-design.md) 1a under preparation, no release. The R1 timing tree must be fully restored before live reading or pricing the next subset. Current short.sh differs from the initial quote. Preserve and verify the approved digest against its original SHA and use a fresh reviewed price for any subsequent order.

### 20 Dec, 05:44 Pacific · fixed replay clearance

The [validity review](reviews/validity-close-0535.md) found no new sampling trigger. Hospital overlap and marketing deployment qualifications and study distinctions are in 491a4552c16. [Independent preflight](reviews/R-serious-preflight.md) approves the [three public witnesses](briefs/R-serious-witness.md). Authorize serious-witness once at 52d0a6942a98dc0c4026ae4349c29050788779e2 for one hour with fresh prefix and standard launch checks. No prior attempt. Require return to reviewer for independent interpretation. Neither this nor the earlier recount constitutes a fresh simulation.

Rank finished at 55f2310f505 with two completed pilots and three receipts, VM and disk removed. Trial reserved. H2 R1 numeric first live packet at 189a7a11e75. Keep until terminal comparison. Synthetic H2 reader and grouped pilot have different gates. The grouped pilot remains unreleased.

### 20 Dec, 05:58 Pacific · X292 and X293 merged, R1 checkpoint

Trial at cf773fcfd56 completed both cases, three verified packets, VM and disk gone. [Eight pilot readout](R-res-early-pilots.md) and [independent challenge](reviews/R-res-early-challenge.md) support S3 EFA-109 (misstated trial grid lengths) and S4 EFA-110 (ambiguity about per-candidate memory). [Report](../external-follow-up-audit-findings.md) at 5d344997e66. [Plans PR #1774](https://github.com/esbraun/cleverly-beta-plans/pull/1774) merged after remediation, re-review and successful plans-check at 593308777b7a8a928e4d038d3d602700cbe42c1e. All 110 have priority rows. Next EFA-111 / X294, order 277.

[Three fixed witnesses](reviews/R-serious-result.md) at a9e12b32c42, exit 1. Two verified packets, no survivors, disk and VM removed. EFA-054 and 055 matched. EFA-048 reproduced the printed numbers but the comparator treated four archived keys as the entire seven-row export. Preserve the failed assertion and unperformed checks. No rerun. Independent study evidence and decisions unchanged.

[H2 synthetic controls](reviews/H-post-final-controls.md) at 8110108fbe1 passed, 544 keys, both packets verified, disk and VM removed. R1 first cell and verified receipt at 3631c2b00f4, 2,436.736 seconds, four calls of 240 learner fits. Numeric and grouped gates match the review. Grouped default still active. L1 edge-p through shift. No live reader or further main work until R1 reconciliation. Early dose preflights in progress.

[Grouped pilot 1a](briefs/H-grouped-1a.md) has [passed re-review](reviews/H-grouped-1a-preflight.md). Clear only scale-grouped-1a-a 6600 at 797fdd36643ec836e791cc39135fe9f7f470b32f, two hours with at least 6,720 seconds remaining at invocation. No earlier grouped or h1a prefix. Require fresh private, budget, fleet and guard checks. Prepare must pass and upload before the six keys in order. Hold on first discrepancy.

### 20 Dec, 06:01 Pacific · dose resource checks

[Gate review](reviews/R-res-early-dosecheck.md) at e0b291b4e17. All 11 packets verified, no survivors, worker and disk deleted. Five 100k default refusals and five first-entry stops at 17 bins. No completion claim. Check the advice for the density term separately. Fresh prefix clear. Authorize only the six named 3k dose pilots of [the brief](briefs/R-res-early.md) at 418d5715d59ff8f35f7aecdbc266e605ee5564fc, one hour under the usual checks. No large, explicit study or warm extensions. [Final serious challenge](reviews/serious-final-challenge.md) retains all three S1 decisions and the failed SNMM comparator.

### 20 Dec, 06:10 Pacific · X294 merged, two more resource groups

[Density warning review](reviews/R-res-density-challenge.md) confirms EFA-111, S3 seam. [Report](../external-follow-up-audit-findings.md) at ac1e7a90980 after the §11 fields pass a96d5b9a66c. [X294](https://github.com/esbraun/cleverly-beta-plans/pull/1775) merged at 7bdcba9352a7b552c2e16d710b3a99fd1c7d2a86 with green plans-check after independent review. All 111 mapped to priority rows. Next EFA-112 / X295, order 278.

Light completed all six at 416fe18f05c. A transport failure during the partial checkout left no HEAD, PID, output or running task. Verified the expected FETCH_HEAD, completed the same checkout and ran once. Dose completed all six at 631a0b2345e. Each group has seven authenticated packets, no survivors and worker and disk deleted. Readouts pending. Check possible direct Riesz knot retention and grid accounting separately. Next parallel and projection. [Budget priorities](reviews/R-budget-priority.md) and [cold trial proposal](briefs/R-solver-cold.md) under review. No large release yet. Preserve the H2 budget, reader and pricing reservations.

### 20 Dec, 06:14 Pacific · cold pair and independent Riesz checks

[Early dose](R-res-early-dose.md) had six completed 3k reports. [Light](R-res-early-light.md) found two direct Riesz candidates requiring independent demonstration before any final verdict. Reserve one hour for a fixed witness under separate preflight. No dispatch yet.

Conditional [cold solver release](briefs/R-solver-cold.md) after [review](reviews/R-solver-cold.md). The revised lease guard is 3,450 seconds remaining at short.sh invocation. Same execution SHA 418d5715d59ff8f35f7aecdbc266e605ee5564fc. Both prefixes clear. Subject to live checks, release res-early-solvercodes for one hour, large solvercodes, and only after successful reconciliation res-early-solvercat for one hour, large solvercat. No other expansion. Of 58 VM-hours unreserved after early parallel, protect all previously planned groups, the reader and price work, and the Riesz hour, leaving at most eight for H2 additional timings after this pair.

Early parallel in progress. H1 edge-p completed through long at 926492ce3de. H2 grouped R1 underway. No repricing or timing additions until reconciliation.

### 20 Dec, 06:18 Pacific · public Riesz witness release

The [independent probe](briefs/R-riesz-witness.md) cleared [preflight](reviews/R-riesz-preflight.md). Release one hour at bd20360ce5e00dad75c29140c263f2c332c7629f for riesz-witness, fixed inputs only. A fresh listing showed no prefix. Enforce private custody, fleet and spend checks at launch. Preserve both rows and any nonzero exit, stderr or unmet control. Require independent challenge on the deposited cases. No finding decision until then. Prioritize immediately after early projection.

Early parallel at 6350b9854a0 completed seven cases. Reconcile and read in full. R1 grouped default and H1 wide survival continue.

### 20 Dec, 06:28 Pacific · post-fit checkpoint and X295

The seven [parallel pilots](R-res-early-parallel.md) have eight verified packets and the worker and disk are gone. The [worker equation review](reviews/R-ipsi-equation.md) confirms EFA-112, S3, reported at f9fe03124f0. [Plans PR #1776](https://github.com/esbraun/cleverly-beta-plans/pull/1776) merged after independent review and successful plans-check at fd306f2df89603c88c06615ab221249d9a75965a. All 112 confirmed findings have priority rows. Next EFA-113 / X296, order 279. R-120 and R-121 remain separate candidates.

H2 grouped R1 checkpoint at 705b959857f. Preserve both inflight records for byte comparison with the completed calls. The numeric calls each ran three blocks of 20 refits, all four learner fits per refit. H1 edge-p on survival. Early projection has two complete records and one active 70-modifier interaction check. Preserve even a cutoff. Next Riesz independent witness, then historical-a and historical-b.

### 20 Dec, 06:40 Pacific · first main post-fit timing complete

Projection at 1dce03018d8 completed all three [cold pilots](R-res-early-projection.md). Four verified packets, no survivors and worker and disk gone. The SSH client returned an error after printing zero active Python processes. Complete receipts and process exit had been verified independently. Authorize the [independent two-cell warm witness](briefs/R-projection-warm.md) under [preflight](reviews/R-projection-preflight.md) on 71d5c32ac065eaac118c072fab11faecabf4c209 for one hour. Prefix clear. Job res-early-projection-warm, argument projectionwarm. No 70-modifier interaction rerun. Require fresh guards and review both outcomes independently.

[Riesz replay](reviews/R-riesz-result.md) at 8fffacf9fe3 delivered both records, child zero, supervisor 1 on one inner optimization warning. Two packets verified, no survivors, VM and disk gone. EFA-113 S2 and EFA-114 S3 independently confirmed, report f2c30ed327c. Roadmap branches under review. Historical-a running. H1 through survival at 89a711a8955.

R1 at 2380e8edbf2 completed both numeric and grouped calls. All thirteen packets verified, both inflight prefixes identical, no survivors, VM and disk gone. Verified all eleven historical script fingerprints and both gate projections. 4,992 seconds supervisor total with 2,436.736 and 2,512.335 seconds measured. Both workloads have 60 complete refits per call, 240 learner fits each time. One grouped warm ratio exceeds one, median below. Ready for independent receipt review. No second timing order yet.

### 20 Dec, 06:42 Pacific · H2 R1 snapshot cleared

Independent [receipt review](reviews/H-post-R1-receipts.md) and [reader control review](reviews/H-post-final-controls.md) reconciled. Private listing confirms just the initial check, price and run, with no other main or live reader prefixes. Thirteen pairs verified in run-a. Private UTC completion times for the gate, checkpoint, measurement and verification were 13:15:18, 13:42:49, 13:55:57, 13:55:58 for numeric then 13:56:00, 14:23:31, 14:37:54, 14:37:56 for grouped, then exit at 14:37:57. Run reservation clock began no earlier than the launch check at 13:13:04. Both transfers finished with more than 8,100 s of the three hours left, and both 3,500 s start checks passed. Deposit commit ordering reflects collection. Matched decision hashes, actual fits, verification receipts, all eleven script digests to the quoted launch commit, and all ten unchanged sources against the new snapshot. Only short.sh differs.

Authorize the [first read](briefs/H-post-final.md) on complete immutable snapshot f2c30ed327c0958cebc8db998ab8377a2c6362b8, job scale-routes-hfinal-r1-a, argument r1, launcher efa-hfinal-r1-a, one hour subject to fresh guards. Expect 680 lines. No additional post-fit timing before read and review. The independent warm projection experiment has been reserved separately and reduces the remaining additional H2 timing allowance to seven hours.

## 06:50 Pacific · Riesz disposition and fixed replays

R-120 and R-121 now EFA-113 (S2 unused fold storage) and EFA-114
(S3 exact optimizer forecast) at f2c30ed327c. [Review](reviews/R-riesz-result.md)
retains the unfinished call and warning. All final fits converged. #175
returned its two rows with zero child exit and nonzero supervisor exit.
Preserved and reconciled both, no retry. VM and disk removed. X296–X297
merged via #1777 at d673a932b14d38c6b1ffb6eb3210664803dcd5d7.
114 findings through that batch.

Warm projection #183 completed at e1384b89617 with three verified packets,
zero exits, VM and disk removed. [Independent review](reviews/R-projection-result.md)
supports R-123 and R-124. [Historical A](R-historical-a-results.md)
through quick supports R-125 for the error message alone. Map deposited,
shift in progress on #32. #65 through survival. #178 R1 route read
dispatched at f2c30ed327c. Keep 42 hours for remaining assignments,
three for readers and pricing and at most seven for additional H2 timing.
No H2 repeats or combined run released yet.

## 07:00 Pacific · EFA-115–117 and H2 timing release

EFA-115 to EFA-117 (R-123 to R-125) at bc6193ff2b9. The [findings](../external-follow-up-audit-findings.md)
now have 117 entries, 26 S1, eight S2, 68 S3, 15 S4. Independent
roadmap review clarified that the Wald test has 465 df on 466 terms.
X298–X300 merged in #1778 at d2ecb1fba216ef70b413abf0662e0a54252d4ea2.
Historical A complete through 9032b671a9b, 13 packets verified, no
surviving process, worker and disk removed. Historical B at 788145a6ace,
four packets verified, zero exits. Reconcile the 18 B observations.
Next [odds and recovered](briefs/) at 8b1c4b0689abb9cf54583c1a2bf90366612942a1.
H1 edge-p retains the mediation inflight checkpoint from 82a0f18e0a7.

[Partial route read](H-post-R1-results.md) completed, 680 lines
at 489e3a86d8d. Two packets verified, no process, worker or disk left.
Do not start either R1x path. Both parents exceed the time gate at
both immediate sizes. Preserve the grouped warm-2 exceedance and both
cold memory flags. No clearance for the 476 pending keys.
Fresh price-b deposit 713b1ff4016, five verified packets, zero exit,
worker and disk removed. All 73 inventory hashes checked. All 22
sheets bind the original 71 smoke and pilot hashes, as specified.
All 11 historical script hashes match. No H2 work since the price.

**Release only [quote 17](reviews/H-post-price-b.md)** at the exact
pricing revision 7d50aaff3f08dd920a815d9a277e32e42b4df405, seven
hours on study-efa-hrun-b-s1-of-1, no prior prefix. Standard supervision,
T=120, 30 ready and 26 conditional. Verify actual-host gates and
conditional work. No restart of any started key. Preserve receipts
and add the additional order approval after receipt. Keep the remaining
40 VM-hours for the protected assignments plus two for final readers
before the odds reservation. Use no further discretionary hours.

## 07:10 Pacific · Policy adjudication and next receipts

Two [independent](reviews/R-learned-density-scope.md)
[reviews](reviews/R-learned-shift-adjudication.md) extended S1 EFA-033
to T-point-shift-learned-density at a03c237b338. Shared map-only check.
The warning-free +0.5 case uses cap 1.5 against study cap 5.
No calibration claim. X216 branch external/x216-learned-shift
at 7489eb6f055 under review. Count unchanged.
Historical B worker and disk gone. [X157](R-odds-results.md) and
recovered checks at 2f111517838, all 17 packets verified and zero exits,
no worker or disk left. [Recovered data](R-recovered-data-results.md)
retains failed positive controls under EFA-003 and EFA-045. Reconcile
the two missed default support expectations in X155-F4. Long-all
dispatched at aafd64606630fabbc2c7f0a25ada24eee5810dc2. Next finalslice-all.

H2 run-b dispatched as approved. [Order approval](runs/H-post-approvals.jsonl)
at e9aa15e4939 after matching revised sheet and revisions. All 14 initial
receipts verified at bd1724c3013. Follow each gate, verify full order and
reconcile host, signatures and inputs. H1 L1 100k by 1,000 mediation
in progress with inflight receipt. 38 hours unreserved, all assigned.

## 08:42 Pacific · Session recovery

Host restart after 07:15. [X216](https://github.com/esbraun/cleverly-beta-plans/pull/1779)
merged at 64778feb9adad447f5f162d656fc94f7538bd66c. X164, X165-F2
and three X172 replays in [bootstrap checks](R-long-bootstrap-results.md).
Long-all zero exit, 13 verified packets and no remaining worker or disk.
Retain 25 deliberate step-bound warnings. Five remaining long-all parts
need interpretation. [Riesz cases](R-recovered-effects-results.md)
and [growth challenge](reviews/R-sieve-growth-challenge.md) retained.
R-126 and R-127 await disposition, next EFA-118, X301.

Recovered #65 and #180 at c6746989e35 and c56c4023968. Zero exits,
no active Python. Eleven and 173 verified packets respectively.
Eight L1 cells completed with matching inflight prefixes. All 56 H2
order entries completed with matching verification digests. VMs and
disks gone. Need independent H2 interpretation and final disposition
file before the approved GCP reader. No H2 timing retries.
Finalslice-all #35 was ready with empty home and no checkpoints.
Dispatched once on original lease. Eleven verified packets through
df503d28952. Supervisor exit zero. Bands stopped at obsolete
minimum_draws= after one record. Preserve partial, no repeat. Nine
other cases exit zero. Clusters emitted a positivity warning.
Verify retirement. Joint L1 #66 launched at original pin. Monitor
through completion, six outcomes then reader. B2 d and remaining
assignments retain reviewed pins. No spare budget.

## 08:49 Pacific · H2 ledger and X301–302

Confirmed EFA-118 and EFA-119 (R-126, R-127) at f90d060db02,
119 findings. [X301 and X302](https://github.com/esbraun/cleverly-beta-plans/pull/1781)
independently reviewed, merged at 87aaf255a00a68aa9a11b765e30fc4cd032dfeb3.
X216 also merged. #35 gone with disk. All 11 packets verified.
H2 [run-b](H-post-run-b-results.md) complete at c56c4023968 and
[420 dispositions](H-post-disposition-review.md) independently reviewed.
Approve the [final reader](briefs/H-post-final.md) only at the revision
of this entry after confirming files pushed and bound scripts match.
One hour, unique efa-hfinal-final-a, job scale-routes-hfinal-final-a
with argument final. Require 680 lines, 124 measured, four holds,
131 budget-deferred, 285 blocked, no pending. Interpret independently.

Three live assignments verified dispatched once. #66 joint L1 after
completed edge p, #135 B2 d on approved reference and #36 Twins fresh
source and wheel. All environments saved. Work in foreground, refresh
each every few minutes. [Dispatch list](reviews/remaining-dispatch.md)
for outstanding workers, use #181 for H2 final and #182 for L1.
24 reserved-purpose hours still available, no discretionary allowance.
Remaining retrospective checks include X163/X168, X173–183 partial,
R mid, complements, solver cold and availability. R-128 under review.
Next free EFA-120, X303. Preserve every start, timeout and warning.

## 08:59 Pacific, December 20

Plans #1781 and #1782 merged through X305. The [threshold review](reviews/R-threshold-rendering.md) distinguishes correct decisions from display defects. EFA-120–122 indexed at b258b30e40d. Total 122, including 26 critical and eight major. #36 Twins both streams, #66 joint L1 and #135 refutation remain active. Preserve prefixes. #181 H2 final is released at 4be041379c16faae41df02788242d03fdb5db824 for first vacancy. #182 L1 summary still held for all 70. These reader assignments supersede provisional numbering in remaining-dispatch. Independent report and protocol checks underway.

## 09:35 Pacific, December 20

#135 at 097a23e2019 completed, 9 verified packets, all four prefixes matched, no Python or outstanding transfer. VM and disk removed. [B2 review](B2-wide-refute-results.md) reconciles 248 learner calls, descriptive only. #181 launched and dispatched at released 4be041379c16faae41df02788242d03fdb5db824, 23 VM-hours left after reservation. #66 four joint cells delivered, #36 paired checkpoints active. [Protocol](reviews/protocol-gap-review.md) and [integrity](reviews/report-integrity.md) reviews are snapshots. The report now includes 13 reproduction inserts, p13 correction, updated scorecard and [post-fit supplement](H-tool-readiness.md). Refresh scale and replay coverage after each remaining return.

## 09:49 Pacific, December 20

#181 H2 final 1599b1eaf28 two packets verified, complete with 420 unmeasured. [Independent review](reviews/H-post-final-challenge.md) and documented §7 exceptions in report. #36 both Twins streams c4383b184f6 each 22 cells with setup drift only, all 56 prefixes matched, 59 verified transfers. #47 79ed71547cd fixed six replays plus control, eight verified packets. All three workers and disks removed. #48 choice and #49 panel dispatched from approved 251857bbd2d5599d0267abddac1e5afbc23a1aac. #66 active. Remaining 17 VM-hours for #50–54, #59, #67, #130, #142, #174, #176 then #177 and #182. No discretionary reruns.

## 10:13 Pacific, December 20

#49 original learned2 preview refused. [Reviewed continuation](reviews/R-panel-resume.md) released untouched ipw5 and ipw3 only on original worker at 251857bbd2d5599d0267abddac1e5afbc23a1aac with elapsed charged from #48 launch, new environment file, original interpreter, no install. Subset completed 278a6139e40. Thirteen verified receipts. #48 eight and #50 seven verified with clean exits. All three VMs and disks confirmed removed. #51 CatBoost and #52 hazard are active. #52 initial checkout failed before PID, installer or probe. Completed checkout from verified FETCH_HEAD on same worker, lease rechecked, dispatched once. #66 last survival running, 69/70 L1 checked. Thirteen hours remaining after #52 for #53–54, #59, #67, #130, #142, #174, #176–177 and #182.

## 10:51 Pacific, December 20

GCP execution has ended. The launcher reserved its last VM-hour for #142. The final fleet check returned zero instances and zero disks. The last delayed billing display was $3.65 against $50, not a final bill. Preserve all immutable private snapshots. The local temporary transfer copies remain because automatic approval review blocked their deletion.

- #66 joint L1, eight verified packets including the matched long prefix. All 70 L1 records terminal with counts matched, including eight original pilots. #182 reader at 79be410aeaa732e1a1aabc5a5cae603805dc44d4 verified 88 lines. See [L1](H-L1-results.md). #174 at 797fdd36643ec836e791cc39135fe9f7f470b32f followed fresh prefix and numeric price reconciliation with synthetic gates, two refusals, four grouped timings, 22 verified packets. [Grouped scope](H-grouped-results.md).
- #51 six, #52 twelve, #53 seven and #54 eleven verified transfers, including expected walk progress on stderr and prespecified stops. [Visits](R-mid-visits-results.md) records both width controls. #130 four terminal complements and environment verified. #176 then #177 had two verified packets each, with the coded arm reconciled before categorical launch. [Solver conclusions](R-solver-cold-results.md).
- #59 four packets. #67 eight packets including the failed LightGBM loader. No light1 or light2 retry. A continuation shell selected an incorrect setup line and stopped before any case. Corrected that selection, verified syntax and absence of starts, then executed the untouched four CatBoost controls under the [reviewed conditions](reviews/H-threads-resume.md). Preserve all negative statuses. #142 three packets, both 13-line streams and manifests matched. Earlier overlength label preview refused before reservation, then original brief label used.
- #1783, #1785 and #1786 merged through X308, covering EFA-123–125. Reconcile the final BRR guidance review before report closure.

## Historical outstanding list · superseded

[Coverage review through EFA-048](reviews/protocol-gaps.md) distinguishes
assigned work from outstanding checks. Review wording and known support
table references refreshed after that pass. Additional scope reconciliation
assigned. Revised [D inventory](briefs/D-scope.md) approved and
released as support-scope-next at 2bef0129a72411107793d8d12c3645bf6ee461e7.
Failed in the synthetic size check before writing tables. Both backups at
ee179628445 verified, VM and disk removed. The reviewed support-scope-fixed
recovery at 6df5cb86f5bd5524dc311610e3286f25187f3208 changes only the missing R
in that fixture. Recovery d8460910cf8 delivered all five tables, passed 15 controls, three
packets verified, VM and disk removed. Resolve the 72 missing declaration
interfaces, 77 rows without a linked fit or case and five unmatched
studies before interpreting the tables. [C auxiliary checks](briefs/C-auxiliary.md)
at fe5f6d034ebe9c42f833c966f98e786886b1ca2c approved. [Fixed D cases](briefs/D-new-targets.md)
approved at 555cbe520fe414cb2f58984e2f290a987a2dcfa8. [Supplement](briefs/D-supplement.md)
at 39606a3c9a08884ba6d21e1cd3111c0c03d4aa92 approved, 16 controls.
Keep the [first recovery interpretation](D-scope-results.md) separate.
New targets delivered 33 records at 8947793246a. Two packets verified,
worker and disk removed. D10, G31 and case-control scope require review. [New E pilot](briefs/E-stress-plus-pilot.md)
released at fecf373d55ba5f71f7bef21ad6962b082fc4e462. Result a0c4be4215c,
75 records, all 64 regular and seven boundary checks completed. Both packets
verified, worker and disk removed. Independent review cleared the
[main worker](briefs/E-stress-plus-main.md) after paired and flat marker fixes.
Authorize only stage 1 at 74da2b23e4106fdc51ba1029af5fbc971ad36504, two hours,
rmain-e-plus-a, prefix clear. Completed at 9914ec933a821458e6a1f9fc715d9ba5f71205ad
with 800 matched chunk hashes, 29 verified packets, 40,000 attempts,
peak 2,226,232 KiB and 8.3 MiB spool. Reader at 8f0efd8ff62fecd46ba6a0b7d8d8078b1b314672
has 251 records and two verified packets. Both workers and disks removed.
Review width and site signals independently. Check rendered warnings separately
from Python warnings. Only w25 triggers a fresh 20,000. No confirmation released.
[Fixed renderings](runs/E-plus-display/display.jsonl) at af8ae66e12d confirm a width caution
in printed summaries. Two packets verified and worker and disk removed.
[Independent recount](briefs/E-plus-recount.md) authorized at
07f76a9801d00090429fbf252893edf9a34d7899, 15 events expected.

Reconcile independent results, review each new serious finding to closure, and
add a separate priority roadmap row per new confirmed cause via a plans PR.
The B4 MSM distinction is documented. Finish G and review all endpoints against
the frozen gates. Resolve any confirmation requirement under separate review.
Continue [coverage](../external-follow-up-audit-findings.md#coverage), including
per-ID historical reproductions and variants, supported-setting stress and
evidence checks, remaining journeys, post-fit checks and scale ladders. Related
unit tests alone do not count as the requested replays. Preserve all partials.
Check every workstream against the original protocol before closing #1731.
