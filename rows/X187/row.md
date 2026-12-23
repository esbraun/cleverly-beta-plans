---
order: 170
priority: S2
title: [Make clustered point inference invariant to arm labels](scope.md)
status: Part A merged in cleverly-tmle #1272 (`0ebd1067c`). Part B is in #1279, reviewed clean, in CI
owner: Claude thread "Implement clustered stratum standard errors [X187]"
next: Merges in the batch PR with #1273, #1277, #1280, #1281 and #1282. Then close the row.
fix: S2.1 | X187 | EFA-003 part B · Centre each clustered variance on its own estimate (strata, three-arm and known-score ATT, contrasts, sensitivity limits) | implementation review and merge | none
---

## Log
- 2026-12-22: claimed; plan phase started.
- 2026-12-22: replay confirmed EFA-003. It also found that `reference=0` on labels -1/0 (or 1 on 0/.5/1) picks the wrong arm on every point fit, so the row moves from S2 to S1. No longitudinal and no registered number moves.
- 2026-12-22: [plan review 1](plan-review.md): 2 blockers, 4 majors, 4 minors, all adopted in rev 2. Part B opened for the stratum and three-arm masses.
- 2026-12-22: [plan review 2](plan-review-2.md): 5 minors, folded into rev 3. Part A code and tests pushed.
- 2026-12-22: [implementation review](implementation-review.md): 1 major, 3 minors, 1 nit, fixed. PR 1272 opened.
- 2026-12-23: PR 1272 merged with every CI job green. Part A is done, and the row stays open for part B at S2.
- 2026-12-23: part B claimed. The gap covers every clustered stratum estimate, not only the ATT and ATC, and also the known-score ATT and mixed contrasts. No study reruns for it, and X54 S-l2 and S-l3 do not move.
- 2026-12-23: [plan review b1](plan-review-b1.md): 1 blocker, 4 majors, 6 minors, all adopted in rev 2.
- 2026-12-23: [plan review b2](plan-review-b2.md): 3 majors, 3 minors, all adopted in rev 3.
- 2026-12-23: [plan review b3](plan-review-b3.md): 2 majors, 2 minors, all adopted in rev 4.
- 2026-12-23: [plan review b4](plan-review-b4.md): 1 minor, folded into rev 5. The plan phase is done.
- 2026-12-23: part B implementation claimed. Library code and tests pushed. One deviation from the plan: a fold-evaluated clustered fit read row shares in its variance and none in its covariance, so both now read the estimate's mass per fold ([progress](progress.md)).
- 2026-12-23: [implementation review b1](implementation-review-b1.md): 1 major, 4 minors, 4 nits, fixed. [Review b2](implementation-review-b2.md): 4 minors, 3 nits, fixed. PR 1279 opened.
