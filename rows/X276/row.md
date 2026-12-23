---
order: 259
priority: S1
title: [Match survival guard evidence to the fitted engine](scope.md)
status: S1 EFA-093 implemented and reviewed; cleverly-tmle PR [#1281](https://github.com/esbraun/cleverly-tmle/pull/1281) open, in CI
owner: cloud thread (implementation)
next: Merge PR #1281 once every CI job is green, check main, then close the row.
---

## Log

- 2026-12-23: claimed by a cloud thread; plan phase started against cleverly-tmle main 8777b639.
- 2026-12-23: confirmed at 8777b639. Two more faults share the cause: truncation and constant-node statuses, and partly declared censoring on `G51.declared`. Plan rev 1 written.
- 2026-12-23: first plan review found 1 major and 5 minors, all adopted in rev 2.
- 2026-12-23: second plan review found 1 major and 1 minor, adopted in rev 3. It also found a fault in native fits, opened as X320.
- 2026-12-23: third plan review found no blocker or major; its minor is in rev 4. Plan phase closed.
- 2026-12-23: claimed by the implementation thread.
- 2026-12-23: implementation review found 3 minors and no blocker or major, all fixed; PR #1281 opened.
