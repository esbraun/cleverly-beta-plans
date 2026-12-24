---
order: 282
priority: S2
title: [Scan intercepts once per Wald test](scope.md)
status: S2 EFA-116 GCP replay running
owner: Codex X299
next: Verify all four receipts, wider checks, worker deletion and docs impact before the library PR.
---

## Log
- 2026-12-23 Codex X299 claimed EFA-116 for planning against library 8eb4dc1501c8.
- 2026-12-23 [Plan](plan.md) 2b450b1ff229 cleared [review](plan-review.md) 8e5a4b4a68ce. X299 and X313 share estimators/base.py in separate methods. Target X299 first while X313 studies run. The later branch takes the first merge before opening its PR and verifies both edits.
- 2026-12-23 `codex/x299-wald` @ 06d43aef940 passed 12 focused tests and [implementation review](implementation-review.md). Both scan cases failed on the parent. [Replay](runner-brief.md) at `codex/x299-replay` @ bdf25056d71a cleared [repeat review](design-review-2.md). All three slots occupied. No launch.
- 2026-12-23 Released [matched replay](runner-brief.md) at plans 89922917fd93 on one GCP worker. Library `codex/x299-wald` @ 06d43aef940 against 8eb4dc1501c8. Receipt branch `codex/x299-results-ckpt` starts at 89922917fd93.
- 2026-12-23: X299 (`codex/x299-wald` @ 06d43aef940), X237 #1303 and X319 share estimators/base.py. Trial merges clean. First ready lands first between X237 and X299, then X319 builds on both. Keep the single getter read and check test_projection_wald.py against the new X319 joint reference, especially the chi-square witness.
