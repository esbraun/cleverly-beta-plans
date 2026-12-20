# R · Historical scale pilot results

Pinned library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, plans
`cc075c982eafd9c40a3ba14da19d9d3093ab4b24`.
[Brief and commands](briefs/R-scale.md), [historical sources](R-scale.md),
[raw outputs](runs/R-scale/), [first worker](runs/wave-rscale-pilot.txt)
and [recovery worker](runs/wave-rscale-pilot-b.txt). Eight vCPUs, 31 GiB
reported, native threads fixed at one. These are bounded, cold checks.
They do not measure steady-state growth or validate the full reference size.

The first worker saved price and failed on the missing harness import before
entering the estimator on warn. Its three backups remain at 9520d04a11f.
The new worker checked out the harness, completed the other 16 cases once,
and supplied 17 verified backups through 9d69820c602. All 16 exits were
zero with empty stderr. Inspect refusals in the outputs themselves.

## X153 · Search and retention

The [planner](runs/R-scale/price.jsonl) exposed no default core-hour price
in any of its four cases. This cannot establish warning behavior. The
[failed import](runs/R-scale/warn.stderr) leaves that timing question
open. [Ordered search](runs/R-scale/order.jsonl) reached the first
instrumented learner without a search warning and stopped by design.
Its planner counted 17,775 fits over 355 encoded columns.
[Separate paired check](briefs/R-search-warning.md).

The [ordinary cache](runs/R-scale/cache.jsonl) kept 21 entries across 21 path
positions at 5k × 20. [Disabling eviction](runs/R-scale/mutant.jsonl)
raised this to 211 and traced peak memory from 16 to 110 MB. Both selected
size 12, had six counts of 211 mechanism fits and returned exactly
0.1766334089146948. Neither retained a targeted fit or submodel.
This exercises X153-F1. X153-F8 requires the separate larger attribution.

## X154 · Adaptive selection

At 100 inputs the [dictionary check](runs/R-scale/basis.jsonl) reported
127,082 bias columns on categorical data versus 10,898 with numeric
codes. Dense 100k storage of 101.67 GB versus 8.72 GB is arithmetic.
The [10k × 100 trial](runs/R-scale/wide.jsonl) predicted 646,117,540,256
bytes and refused before the first learner, named the quadratic expansion
and suggested disabling interactions. The smaller [600 × 10 trial](runs/R-scale/solver.jsonl)
completed all 75 planned learner calls and returned a finite experimental
ATE of .124535. Its 2.94 s fit included .12 s in the instrumented learners.
No conclusion about larger solver accuracy or conservative overprediction.

## X155 · Direct Riesz dictionaries

The plan and estimate refused both a [regime mean](runs/R-scale/mean.jsonl)
and a [contrast](runs/R-scale/contrast.jsonl) with 1,073,741,825 columns.
The declared [tensor](runs/R-scale/tensor.jsonl) and [sieve](runs/R-scale/sieve.jsonl)
both produced the same named refusal in plan and estimate for 5,764,802
columns. All four identified the 4,096-column limit and alternatives.
None exhausted the 6 GB address limit. This is a guard check only.

## X157 · Longitudinal odds

At 10k × 100, five nodes, ten folds and three regimens the [serial pilot](runs/R-scale/ipsi.jsonl)
completed all 350 planned calls and returned two contrast rows.
[One byte](runs/R-scale/tiny.jsonl) triggered LongitudinalMemoryError
during planning before any learner. Four-process peak memory remains open.

## X160 · Exposure ranking

At 20k × 20 the ordered candidate names, estimates and adjusted p-values
matched exactly with retention enabled and disabled. The relevant output
entries were compared in order, including the adjusted p-values. Retention
counts equalled the candidate count or zero as requested.

| Candidates | Kept | Calls planned and made | Peak MB above baseline | Held MB above baseline | Peak in designs |
| --- | --- | --- | --- | --- | --- |
| [25](runs/R-scale/keep25.jsonl) | 25 | 50 | 99.9 | 93.0 | 13.9 |
| [25](runs/R-scale/drop25.jsonl) | 0 | 50 | 30.9 | 30.4 | 4.3 |
| [50](runs/R-scale/keep50.jsonl) | 50 | 100 | 185.2 | 165.1 | 16.5 |
| [50](runs/R-scale/drop50.jsonl) | 0 | 100 | 64.8 | 44.6 | 5.8 |

Both kept-fit peaks exceed eight designs. This ratio includes per-candidate
output arrays and temporary allocations. It cannot identify eight simultaneous
copies. The [retention description](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/rank-exposures.md#L190-L206)
accounts for shared input columns and about fourteen additional numeric
columns per fit without cross-fitting. The original counter starts after
planning. Neither planning memory nor the original 100-candidate limit
is cleared here.
