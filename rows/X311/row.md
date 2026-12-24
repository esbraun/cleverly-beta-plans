---
order: 296
priority: S3
title: [Label the band of a targeting curve](scope.md)
status: S3, implementation
owner: Codex X311
next: Implement the reviewed rule and run the targeted tests. Check the X237 merge before opening the library PR.
---

## Log
- 2026-12-23 Codex X311 claimed the targeting curve band label for planning against library 90c893ccf2d.
- 2026-12-23 Reproduced mixed point labels and finite limits without band labels at n = 1,000. [Plan](plan.md) d417369fba48 cleared [repeat branch review](plan-review-2.md) e07fa3928772 after clarifying the nominal 95% level. H observed 95.55% joint coverage. No study or limit change.
- 2026-12-23 Fresh verification of merged rev 2 at 70d74d8a8560 cleared implementation with no blockers, majors or minors. Corrected the review citations to line 178. X237 #1303 (`claude/project-thread-2p7gdd` @ a758cbf7182c) lands first in `_summary/vocabulary.py`. X311 (`codex/x311-band` @ 90c893ccf2d) will take that merge before its PR and check both the width and targeting notes.
