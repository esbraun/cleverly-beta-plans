---
order: 282
priority: S2
title: [Scan intercepts once per Wald test](scope.md)
status: S2 EFA-116 implementation
owner: Codex X299
next: Pin scan counts on one and three draws, then patch the wrapper.
---

## Log
- 2026-12-23 Codex X299 claimed EFA-116 for planning against library 8eb4dc1501c8.
- 2026-12-23 [Plan](plan.md) 2b450b1ff229 cleared [review](plan-review.md) 8e5a4b4a68ce. X299 and X313 share estimators/base.py in separate methods. Target X299 first while X313 studies run. The later branch takes the first merge before opening its PR and verifies both edits.
