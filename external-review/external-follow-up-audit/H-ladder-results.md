# H numeric scale ladder results and release review

Early release review on 2026-12-19, [remote report](runs/H-ladder-2/release-early.jsonl)
at plans `0bc12a44e9e`. Library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, [driver and machine](runs/wave-scale2-early.txt)
at plans `788fe1b41a00a224c0bc7f066ae5b2f068dba4b2`. Read with the
[second assignment](briefs/H-ladder-2.md) and [first 16 Linux cells](runs/H-ladder-pilot/).
These are fixed-data timing and resource checks. They do not measure inference,
and the Windows measurements stay separate.

## Early observations

All 48 [early cells](runs/H-ladder-2/) exited zero and reported four
completed estimates each. All 192 attempts matched their exact fit count
or planned range. No early cell was held, guarded, refused, timed out or
crashed. The [remote summary](runs/wave-scale-summary.txt) verified the
16 pilot and 48 early records against individual repetitions. It produced
15 records ending in `done`, [exit zero](runs/H-ladder-2/release-early.status)
and empty stderr. No warning class was recorded in the early estimates.

| Learner | n × p | Cells | Pilot budget, extrap. s | Observed elapsed s | Largest process tree RSS, bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| L0 | 30k × 100 | 8 | 115.15 | 116.32 | 404,533,248 |
| L0 | 100k × 20 | 8 | 178.49 | 169.33 | 462,229,504 |
| L0 | 100k × 100 | 8 | 178.49 | 189.80 | 671,817,728 |
| L1 | 30k × 100 | 8 | 1,421.75 | 1,128.75 | 721,522,688 |
| L1 | 100k × 20 | 8 | 704.86 | 837.62 | 871,505,920 |
| L1 | 100k × 100 | 8 | 3,172.30 | 1,636.38 | 1,120,088,064 |

Rounded totals sum whole cell elapsed time, including the separate plan,
startup and four repetitions. They exclude snapshot transfers, waiting and
the [100.95 s control job](runs/H-ladder-2/controls.time). L0 took 475.45 s
against the 472.13 s pilot budget. L1 took 3,602.74 s against 5,298.92 s.
Narrow L1 fits cost more than the pilot budget anticipated while 100-column
L1 fits cost less. The separate launch projections based on the two preceding
n sizes underestimated **every** 100k × 100 elapsed time, by factors of
1.10–1.42 for L0 and 1.08–1.35 for L1. Keep the reservation and in-cell
stops in place. A single speedup factor would be misleading.

At 100k × 100 the [point L0 fit](runs/H-ladder-2/point-L0-100000-100.jsonl)
had warm medians of 0.524 s wall and 0.478 s outside the learner. The
[point L1 fit](runs/H-ladder-2/point-L1-100000-100.jsonl) had 17.457 s
and 0.478 s respectively. Some overhead comparisons differ considerably.
For [incremental mediation L1](runs/H-ladder-2/imed-L1-100000-20.jsonl)
at 100k × 20 the median was 5.736 s against
[1.455 s for L0](runs/H-ladder-2/imed-L0-100000-20.jsonl). For
[incremental effects L1](runs/H-ladder-2/tilt-L1-100000-20.jsonl) overhead
fell from 5.854 s at 20 columns to
[4.505 s at 100](runs/H-ladder-2/tilt-L1-100000-100.jsonl).
The final two L1 cells at 100k × 100 matched 20 planned fits on every
repeat. [Interventional mediation](runs/H-ladder-2/med-L1-100000-100.jsonl)
took 360.06 s overall and had a warm wall median of 86.658 s, including
85.311 s median learner time. [Incremental mediation](runs/H-ladder-2/imed-L1-100000-100.jsonl)
took 376.25 s overall, with corresponding medians of 91.031 s and 85.686 s.
The residual includes work influenced by the fitted predictions. No attribution
to one routine, asymptotic exponent or scale finding follows from these pairs.

## Safety controls

At 12k × 100 the [direct calls](runs/H-ladder-2/controls.jsonl) tested
the actual estimator before any preview. All three L0 routes below refused at 1 MiB and
one byte below its predicted budget B, with the correct budget reported
and zero learner calls. It accepted B.

| Route | Refusal class | B, bytes | Fits at B | Observed extra baseline blocks |
| --- | --- | ---: | ---: | ---: |
| Point | PointMemoryError | 10,303,200 | 4 | 1 |
| Longitudinal | LongitudinalMemoryError | 156,389,164 | 12 | 1 |
| Discrete survival | LongitudinalMemoryError | 154,799,428 | 10 | 1 |

These results verify the threshold comparison on this input. They do not
show that B bounds actual process RSS. The [memory guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md)
excludes learner workspace. The array witness counted the planted one
and nine disjoint copies despite aliases, partial arrays and reordered rows.
It saw one extra point design in `_nuisance.fit_on_rows`, a single learner
input in each panel route, and two simultaneous baseline blocks for both
mediation routes under both learners, in `_mediation_nuisance._fit` and
`fit_fold`. The witness inspects active stack arrays at learner entries.
It cannot count hidden native allocations or peaks between calls.

Across the 48 cells the largest absolute estimate peak was
[1,120,088,064 bytes](runs/H-ladder-2/med-L1-100000-100.jsonl) including
the worker and descendants. The cold increment there was 8.20 design units.
The repeat with the highest total RSS added 3.61 units. Each unit equals
the float64 size of the larger of the baseline matrix and the largest
observed matrix passed to a learner. At 100k × 20 both
[L0 mediation](runs/H-ladder-2/med-L0-100000-20.jsonl) and
[L0 incremental mediation](runs/H-ladder-2/imed-L0-100000-20.jsonl)
showed cold increments of 8.13 and 9.13. On the same narrow input the
[incremental mediation L1](runs/H-ladder-2/imed-L1-100000-20.jsonl) cold
increment reached 23.56 design units. Warm increments were 3.76, 2.93 and
3.18. Those ratios include model workspace and allocator effects. The
witness supplies lower bounds at a different size. Neither reading
establishes how many complete designs were live at the measured RSS peak.

## Approved assignments and remaining gates

The 48 observations and the [release report](runs/H-ladder-2/release-early.jsonl)
passed review. The coordinator approved light-wide and learn-mid, three
hours each. No later assignment is released by this review. Keep the
[frozen gates](probes/H1/axis.py) and [supervisor](briefs/H-ladder-2.sh)
unchanged. Exclude every completed or started cell from new work.

| Assignment | Scope | Review decision |
| --- | --- | --- |
| scale2-light-wide | 38 remaining L0 cells | Approved 3 h. Extrap. 4,248.43 s for cells and 7,936.31 s including the margin to start the final cell. The first 16 have measured predecessors. The remaining 22 use scheduling allowances only. |
| scale2-learn-mid | 16 L1 cells at 300k × 100 and 100k × 300 | Approved 3 h separately. Extrap. 4,906.43 s for cells and 8,330.60 s including the margin to start the final cell. All 16 have measured predecessors. |
| scale2-learn-edge-n and scale2-learn-edge-p | Eight L1 cells per worker | Defer. Reprice each half independently from its measured middle axis. The original seven and eight hours are pilot-only scenarios. |
| scale2-learn-joint | Six L1 cells, point and both panel routes | Defer until both middle axes are available. Reprice 300k × 300 using the slower of the two directional projections. Admit 1M × 300 only after the corresponding measured joint predecessor. |

The two approved assignments total six worker-hours,
USD 0.78 at the guide's allowance. Reconcile against the live shared budget,
availability and three-worker project limit before dispatch. Preserve the
3,300 s per-cell deadline and 3 GiB reserve. Do not bypass a hold to collect
a larger size. Neither first step triggered a projected hold for any family.
The largest next-step RSS projection is 3,360,264,192 bytes (extrap., three
times the L1 mediation peak at 100k × 100). The largest L1 elapsed projection
is 619.51 s for mediation at 100k × 300, extrapolated from 20 and 100 columns
at 100k. A projection alone cannot establish that a larger cell will fit.
The joint 1M × 300 preflight alone requires about 25.35 GiB available.

### Repricing and interpretation

The initial release calculation is complete. Once all 16 learn-mid outcomes
are reconciled, use the [midpoint review](briefs/H-ladder-mid-review.md)
to compare actuals with these forecasts and price both edges and the joint
assignment. Use a fresh output prefix and preserve the early release.
The [summarizer](probes/H1/axis_release.py) checks the controls, all pilot
and early records, individual fit counts, warm medians and memory arithmetic.
It reports the original pilot budgets separately from the launch projections.
Use `wait` for an assignment missing a prerequisite on a different worker.
A `budget_only_from_np` entry covers a predecessor still to be measured
within the same assignment. It uses 11 s setup plus the remaining observed
seconds at 100k × 100 for L0 or 100k × 300 for L1 scaled by relative n × p,
capped at 3,300 s. This allowance cannot grant eligibility or generate holds.

For nonempty assignments `brief_hours` sums projected eligible seconds and
the within-assignment allowances, adds one hour and rounds up.
`scenario_hours` also checks the last cell can start with 3,500 s left and
a 120 s dispatch deduction, assuming five minutes to start and eight seconds
per prior checkpoint. These two allowances are planning assumptions. The
last cell overlaps the 3,500 s reserve. Review any difference before launch.
A projected empty assignment needs no dedicated reservation. Preserve actual
hold files when the frozen supervisor encounters them. At completion use
the original axis report for measured slopes and labelled extrapolations.
