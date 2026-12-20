# B2 · Wide pilot observations

> **Correction after independent review.** Disregard the gain curve's
> uncertainty estimates, tests and simultaneous bands from this run.
> [Reusing the data seed](reviews/B2-gain-challenge.md) made the first
> half-sample select the lowest scores. Point estimates and resource
> measurements remain descriptive. Any earlier release advice below
> is subject to the [prospective amendment](briefs/B2-streams.md).

The [pilot](briefs/B2-wide.md) at `2fb314e5492c3bc909265f550d3012e6298f16b4` finished all six independent stages, with [environment](runs/wave-b2-pilot-a.txt) and all stage snapshots verified at `09fc953a790`. Each started at 10,000 rows and 300 adjustment columns. Each terminal record reports no failed checks, zero child exit and zero outer status. Pilot values describe capacity and wiring only. Each time includes cold process overhead. Peak is sampled process-tree RSS, including the runtime. It cannot identify a count of live matrix copies.

| Stage | Learner fits | Seconds | Peak MiB |
| --- | ---: | ---: | ---: |
| [ATE](runs/B2-wide/10000-ate.jsonl) | 4 | 60.31 | 932.4 |
| [EP](runs/B2-wide/10000-ep.jsonl) | 8 | 82.40 | 926.8 |
| [Rule](runs/B2-wide/10000-rule.jsonl) | 4 | 61.08 | 940.5 |
| [Gain](runs/B2-wide/10000-gain.jsonl) | 4 | 59.66 | 931.4 |
| [Ranking](runs/B2-wide/10000-rank.jsonl) | 12 | 110.88 | 938.7 |
| [Refutation](runs/B2-wide/10000-refute.jsonl) | 44 | 517.10 | 931.5 |

The refutation stage used four learner fits to reconstruct the input and 40 more for the sampled baseline and three draws in each of three tests. The operation itself took 459.89 s. The proposed main uses 61 sampled refits, including the baseline, plus the original fit. The default on the entire dataset was previewed only. The counter logs the first twelve learner events and then every tenth, so terminal counts and the sample checks are essential. Do not classify an absent intermediate log line as a missing fit.

One size cannot establish an exponent. The pilot cannot settle whether a one-million-row analysis fits. Hold larger stages pending independent review of a staged capacity plan and the separate refutation budget.
