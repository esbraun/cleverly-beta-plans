---
order: 185
priority: S2
title: [Route treatment weights through screened and nested pipelines](scope.md)
status: S2 EFA-019 [library PR 1297](https://github.com/esbraun/cleverly-tmle/pull/1297) in full CI
owner: Codex X202
next: Watch full CI on 1f1fec6b2cc. Resolve failures, merge on green, verify main and archive.
fix: S2.5 | X202 | EFA-019 · Route weights through nested treatment pipelines | [acceptance checks](scope.md#acceptance-criteria) and merge | none
---

## Log

- 2026-12-23 Codex X202 claimed EFA-019. Recheck screened and nested fits on library main.
- 2026-12-23 Claim #2205. Reproduced the routing failure with unit and unequal weights. Wrote [plan rev 1](plan.md).
- 2026-12-23 Rev 1 merged in #2206. Adopted all four [review findings](plan-review.md) in rev 2.
- 2026-12-23 Rev 2 merged in #2216. Adopted the [CV scorer finding](plan-review2.md) in rev 3.
- 2026-12-23 Rev 3 merged in #2219. [Independent review](plan-review3.md) found no issues. Implementation started.
- 2026-12-23 Plan sign-off #2223. Fixed explicit scorer dropout and clarified failure handling. Fresh implementation review cleared 5e81771c724.
- 2026-12-23 Passed GCP checks and docs impact after the [descriptor fix](implementation-review3.md). Opened library PR 1297.
- 2026-12-23 Full CI exposed hidden classifier signatures in fit counters. [Independent review](implementation-review4.md) confirmed the correction preserves the assertions and counts.
- 2026-12-23 Fixed native pipeline defaults and generated scorer cache keys. Independent reviews 5 to 7 cleared the changes. Full CI restarted.
