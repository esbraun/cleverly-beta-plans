---
priority: S1
title: [Match longitudinal verdicts to the fits their studies measured](scope.md)
status: merged in cleverly-tmle PR 1285 (`6a08da3d`)
owner: Claude project, thread "Implement placebo evidence limits [X320]"
next: none
---

## Log

- 2026-12-23: X320 opened.
- 2026-12-23: Claimed for the plan phase. Codex keeps X264 (`audit/x264`), which edits the same resolver.
- 2026-12-23: Confirmed, and wider than the scope says: held treatments, other times, one-step targeting and weights borrow verdicts too, and iterated-mean fits borrow the hazard E-value evidence. Plan rev 1 written. Weights on point rows opened as X322.
- 2026-12-23: First plan review found 1 blocker, 3 majors and 5 minors, all adopted in rev 2.
- 2026-12-23: Second plan review found 3 majors and 5 minors and no blocker, all answered in rev 3. Its prototype kept every measured verdict.
- 2026-12-23: Third plan review found no blocker or major; its 2 minors are in rev 4. Plan phase closed.
- 2026-12-23: Implemented. All 26 borrowed verdicts of the plan's table are red on main and descriptive on the branch.
- 2026-12-23: Two implementation reviews; the second found no blocker or major. 37 borrowed verdicts are now descriptive.
- 2026-12-23: Merged in the batch PR 1285 as `6a08da3d`. There `resolve` combines this row's nearest-row ranking with X264's preference for the band study's own design. Left over: weights and policies of the point and band rows (X322). Proposed to the coordinator as a feature: measure the hazard and held-treatment placebos, so they can read a verdict again.
