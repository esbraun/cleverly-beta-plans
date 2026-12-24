---
order: 173
priority: S2
title: [Expose and bound first-assessment redraw costs](https://github.com/esbraun/cleverly-beta-plans/blob/f61a23e707962cb60c0ab1994b03ef3ebfbdb731/rows/X190/scope.md)
status: S2 EFA-006 closed, cleverly-tmle PR #1293 merged
owner: Codex X190
next: Complete. Main CI passed on 3bbcf89e829. No pending studies or follow-up work.
fix: S2.4 | X190 | EFA-006 · Expose and bound first-assessment redraw costs | [acceptance checks](https://github.com/esbraun/cleverly-beta-plans/blob/f61a23e707962cb60c0ab1994b03ef3ebfbdb731/rows/X190/scope.md#acceptance-criteria) and merge | none
---

## Log

- 2026-12-23: Codex X190 claimed EFA-006 after checking pending claims X288 and X189.
- 2026-12-23: Plan review found two possible readings with a finite cache. Revision 2 passed independent repeat review.
- 2026-12-23: Claim #2203 and plan #2209 merged. Preview, deferral and benchmark code pushed.
- 2026-12-23: Implementation review remediated. Repeat design review cleared the paired benchmark.
- 2026-12-23: #2222 merged. One GCP slot allocated for the paired run.
- 2026-12-23: All 29 records verified, including the planted fault and both cache paths. Evidence review cleared.
- 2026-12-23: #2245 merged. GCP checks passed, VM and disk deleted. Opened cleverly-tmle #1293.
- 2026-12-23: The shared vector-reader check now pins the two legitimate declaration differences. [Review](https://github.com/esbraun/cleverly-beta-plans/blob/f61a23e707962cb60c0ab1994b03ef3ebfbdb731/rows/X190/vector-review.md) clear, both cases passed, #1293 CI restarted.
- 2026-12-23: CI passed the vector cases and exposed an unseeded inner fold in a plotting fixture. [Independent review](https://github.com/esbraun/cleverly-beta-plans/blob/f61a23e707962cb60c0ab1994b03ef3ebfbdb731/rows/X190/plot-review.md) cleared the seed fix and mutation control.
- 2026-12-23: [cleverly-tmle #1293](https://github.com/esbraun/cleverly-tmle/pull/1293) merged as 3bbcf89e829 after all three workflows passed. [Benchmark and controls](https://github.com/esbraun/cleverly-beta-plans/blob/2ceef89aba478716e57539cdfba729a88f59d1c8/rows/X190/results.md) verified, no remaining GCP compute or disk.
- 2026-12-23: [Main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51462593611) passed on the merge. All 121 full reports agreed with baseline. All 36 partial reports blocked validation. On 100,000 rows the warm first call took 3.630 seconds, repeat 0.0029 seconds and partial call 0.196 seconds. [Independent evidence review](https://github.com/esbraun/cleverly-beta-plans/blob/f61a23e707962cb60c0ab1994b03ef3ebfbdb731/rows/X190/evidence-review.md).
