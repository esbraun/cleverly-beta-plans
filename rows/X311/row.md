---
order: 296
priority: S3
title: [Label the band of a targeting curve](scope.md)
status: S3, implementation and statistical claim remediation
owner: Codex X311
next: Finish display and edge handling, then repeat the claim review and independently review implementation. Take X237 before the library PR.
---

## Log
- 2026-12-23 Codex X311 claimed the targeting curve band label for planning against library 90c893ccf2d.
- 2026-12-23 Reproduced mixed point labels and finite limits without band labels at n = 1,000. [Plan](plan.md) d417369fba48 cleared [repeat branch review](plan-review-2.md) e07fa3928772 after clarifying the nominal 95% level. H observed 95.55% joint coverage. No study or limit change.
- 2026-12-23 Fresh verification of merged rev 2 at 70d74d8a8560 cleared implementation with no blockers, majors or minors. Corrected the review citations to line 178. X237 #1303 (`claude/project-thread-2p7gdd` @ a758cbf7182c) lands first in `_summary/vocabulary.py`. X311 (`codex/x311-band` @ 90c893ccf2d) will take that merge before its PR and check both the width and targeting notes.
- 2026-12-23 `codex/x311-band` @ 6acd205499f adds the table label and guides. [Statistical review](claims-review.md) ea88d91ed6a9 requests learner guidance, promised display work and precise tie wording. All 16 prior columns matched the parent on the n = 1,000 fixture and compared, withheld and split cases.
