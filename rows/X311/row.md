---
order: 296
priority: S3
title: [Label the band of a targeting curve](scope.md)
status: S3, docs review passed and GCP checks running
owner: Codex X311
next: Record regression, type and rendered docs results, verify GCP cleanup, then fetch both repos and repeat docs impact with the final body.
---

## Log
- 2026-12-23 Codex X311 claimed the targeting curve band label for planning against library 90c893ccf2d.
- 2026-12-23 Reproduced mixed point labels and finite limits without band labels at n = 1,000. [Plan](plan.md) d417369fba48 cleared [repeat branch review](plan-review-2.md) e07fa3928772 after clarifying the nominal 95% level. H observed 95.55% joint coverage. No study or limit change.
- 2026-12-23 Fresh verification of merged rev 2 at 70d74d8a8560 cleared implementation with no blockers, majors or minors. Corrected the review citations to line 178. X237 #1303 (`claude/project-thread-2p7gdd` @ a758cbf7182c) lands first in `_summary/vocabulary.py`. X311 (`codex/x311-band` @ 90c893ccf2d) will take that merge before its PR and check both the width and targeting notes.
- 2026-12-23 `codex/x311-band` @ 6acd205499f adds the table label and guides. [Statistical review](claims-review.md) ea88d91ed6a9 requests learner guidance, promised display work and precise tie wording. All 16 prior columns matched the parent on the n = 1,000 fixture and compared, withheld and split cases.
- 2026-12-23 [Implementation review](implementation-review.md) and [repeat claim review](claims-review.md) passed at 6205f72bc7d. Focused groups passed 33 and 50 tests. Launched one Spot worker for [regression verification](verification.md), no new study. X237 #1303 has capability sweep failures. X311 (`codex/x311-band` @ 6205f72bc7d) and X237 (`claude/project-thread-2p7gdd` @ a758cbf7182c) now follow first green and ready in `_summary/vocabulary.py`. Trial merge clean. The later merge preserves both note keys. Take the first merge before opening if available. No refresh of an open PR except a conflict or failing check. The same first-green order applies to `docs/user-guide/reading-output.md`. X237 changes width near line 165 and X311 adds the targeting band to the inventory near line 320.
- 2026-12-23 `codex/x311-band` @ 908d5a3d8a06 cleared [repeat docs review](docs-review.md) 81b6fa8b444c and docs impact without waivers. The two plots guide tests passed. Regression tests cover 6205f72bc7d. Only prose and the alpha docstring changed since, with the strict build assigned to 908d5a3d8a06.
