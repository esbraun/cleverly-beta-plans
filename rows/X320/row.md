---
priority: S1
title: [Match longitudinal verdicts to the fits their studies measured](scope.md)
status: implemented and reviewed at `533496d7` on `claude/project-thread-eoi4iy`, waiting for its turn in the merge order
owner: Claude project, thread "Implement placebo evidence limits [X320]"
next: Merges in the batch PR of thread "Merge six waiting audit fixes together". Close the row once it is in `main`.
---

## Log

- 2026-12-23: X320 opened.
- 2026-12-23: Claimed for the plan phase. Codex keeps X264 (`audit/x264`), which edits the same resolver.
- 2026-12-23: Confirmed, and wider than the scope says: held treatments, other times, one-step targeting and weights borrow verdicts too, and iterated-mean fits borrow the hazard E-value evidence. Plan rev 1 written. Weights on point rows opened as X322.
- 2026-12-23: First plan review found 1 blocker, 3 majors and 5 minors, all adopted in rev 2.
- 2026-12-23: Second plan review found 3 majors and 5 minors and no blocker, all answered in rev 3. Its prototype kept every measured verdict.
- 2026-12-23: Third plan review found no blocker or major; its 2 minors are in rev 4. Plan phase closed.
- 2026-12-23: Implemented. All 26 borrowed verdicts of the plan's table are red on main and descriptive on the branch.
