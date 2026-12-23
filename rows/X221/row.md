---
order: 204
priority: S1
title: [Distinguish weighted arm risk from a weighted contrast](scope.md)
status: S1 EFA-038 confirmed; Part A merged as cleverly-tmle PR #1264 (`2d05ab21`); Part B merged as PR #1274 (`8777b639`) ([progress](progress.md))
owner: cloud thread (Part B)
next: none, both parts are merged.
---

## Log

- 2026-12-22: claimed by a cloud thread; plan phase started against cleverly-tmle main 4940e26b.
- 2026-12-22: confirmed on main; the same fault also covers G14.three_arm, G14.continuous_time, G14.end_of_study, G31.three_arm and G31.isotonic. Plan rev 1 written.
- 2026-12-22: first plan review found 3 blockers and 6 majors, all adopted in rev 2.
- 2026-12-22: second plan review found 1 blocker and 5 majors, all adopted in rev 3.
- 2026-12-22: third plan review found no blocker and 3 majors, all adopted in rev 4.
- 2026-12-22: fourth plan review clean, no finding. Plan phase closed.
- 2026-12-22: claimed for implementation; Part A code, tests, docs and three re-executed tutorials pushed at 2d731b44. The label moves from supported to experimental only.
- 2026-12-22: two implementation reviews, no blocker left. Part A merged as cleverly-tmle PR #1264. The study of the unmeasured risks is row X316.
- 2026-12-22: Part B claimed by a cloud thread; inventory started.
- 2026-12-23: Part B implemented. Review 1 found 3 majors and 5 minors, the repeat review 2 minors, all fixed ([impl-b-review.md](impl-b-review.md)). Opened as cleverly-tmle PR #1274. The `G42.*` rows are row X317.
- 2026-12-23: main went red at #1264 (issue #1268) because an interval audit held 7.6 GB in the same shard as another fit. PR #1271 lowers it to 2.3 GB.
- 2026-12-23: Part B merged as cleverly-tmle PR #1274 (`8777b639`), and the memory fix as PR #1271. Row closed.
