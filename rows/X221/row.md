---
order: 204
priority: S1
title: [Distinguish weighted arm risk from a weighted contrast](scope.md)
status: S1 EFA-038 confirmed; Part A implemented on cleverly-tmle branch claude/project-thread-q1n3cw; implementation review in progress ([progress](progress.md))
owner: X221 (implementation thread, cloud)
next: Finish the implementation review, then open PR A once the 0.2.12 release PR is in. Part B (end-of-study rows) follows as a second PR.
---

## Log

- 2026-12-22: claimed by a cloud thread; plan phase started against cleverly-tmle main 4940e26b.
- 2026-12-22: confirmed on main; the same fault also covers G14.three_arm, G14.continuous_time, G14.end_of_study, G31.three_arm and G31.isotonic. Plan rev 1 written.
- 2026-12-22: first plan review found 3 blockers and 6 majors, all adopted in rev 2.
- 2026-12-22: second plan review found 1 blocker and 5 majors, all adopted in rev 3.
- 2026-12-22: third plan review found no blocker and 3 majors, all adopted in rev 4.
- 2026-12-22: fourth plan review clean, no finding. Plan phase closed.
- 2026-12-22: claimed for implementation; Part A code, tests, docs and three re-executed tutorials pushed at 2d731b44. The label moves from supported to experimental only.
