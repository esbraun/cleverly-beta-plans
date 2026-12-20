# H numeric scale ladder results and release review

Review checkpoint on 2026-12-19 at 18:56 Pacific. Library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, [driver and machine](runs/wave-scale2-early.txt)
at plans `788fe1b41a00a224c0bc7f066ae5b2f068dba4b2`. Read with the
[second assignment](briefs/H-ladder-2.md) and [first 16 Linux cells](runs/H-ladder-pilot/).
These are fixed-data timing and resource checks. They do not measure inference,
and the Windows measurements stay separate.

## Early observations

The first 46 of 48 [new cells](runs/H-ladder-2/) exited zero and reported
four completed estimates each. All 184 attempts matched their exact fit
count or planned range. No timing cell in this snapshot was held, guarded,
refused, timed out or crashed. The 100k × 100 L1 med and imed cells were
still outstanding at this checkpoint. Exclude them from both sides of the
early comparison until their records are verified.

| Learner | n × p | Cells | Pilot budget, extrap. s | Observed elapsed s | Largest estimate tree RSS, bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| L0 | 30k × 100 | 8 | 115 | 116 | 404,533,248 |
| L0 | 100k × 20 | 8 | 178.5 | 169 | 462,229,504 |
| L0 | 100k × 100 | 8 | 178.5 | 190 | 671,817,728 |
| L1 | 30k × 100 | 8 | 1,422 | 1,129 | 721,522,688 |
| L1 | 100k × 20 | 8 | 705 | 838 | 871,505,920 |
| L1 | 100k × 100 through survival | 6 | 1,699 | 900 | 943,591,424 |

Rounded totals sum whole cell elapsed time, including the separate plan,
startup and four repetitions. They exclude snapshot transfers, waiting and
the [100.95 s control job](runs/H-ladder-2/controls.time). L0 took about
7.9 minutes against the original eight. The 22 comparable L1 cells took
about 47.8 minutes against 63.8. Narrow L1 fits cost more than the pilot
budget anticipated while 100-column L1 fits cost less. Avoid applying one
overall speedup to the wider cells.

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
The residual includes work influenced by the fitted predictions. No attribution
to one routine, asymptotic exponent or scale finding follows from these pairs.

## Safety controls

At 12k × 100 the [direct calls](runs/H-ladder-2/controls.jsonl) tested
the actual estimator before any preview. Every route refused at 1 MiB and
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

Across the first 46 cells the largest absolute estimate peak was
[943,591,424 bytes](runs/H-ladder-2/surv-L1-100000-100.jsonl) including
the worker and descendants. Even at a much smaller absolute peak the
[incremental mediation L1](runs/H-ladder-2/imed-L1-100000-20.jsonl) cold
increment reached 23.56 design units. Warm increments were 3.76, 2.93 and
3.18. Those ratios include model workspace and allocator effects. The
witness supplies lower bounds at a different size. Neither reading
establishes how many complete designs were live at the measured RSS peak.

## Conditional release recommendation

Keep both new assignments queued until the last two records, control
transcript, environment and independent review are reconciled. Exclude all
completed cells from new work. The following estimates guide the next
capacity check only. Use the [frozen gates](probes/H1/axis.py) and
[supervisor](briefs/H-ladder-2.sh) unchanged.

| Assignment | Scope | Reservation recommendation |
| --- | --- | --- |
| scale2-light-wide | 38 remaining L0 cells | Provisionally three hours on one idle worker. Both first steps use verified L0 records. Later steps need measurements from this assignment. |
| scale2-learn-mid | 16 L1 cells at 300k × 100 and 100k × 300 | Provisionally three hours on a separate worker. Reprice all 16 after both missing L1 inputs arrive. |
| scale2-learn-edge-n and scale2-learn-edge-p | Eight L1 cells per worker | Defer. Reprice each half independently from its measured middle axis. The original seven and eight hours are pilot-only scenarios. |
| scale2-learn-joint | Six L1 cells, point and both panel routes | Defer until both middle axes are available. Reprice 300k × 300 using the slower of the two directional projections. Admit 1M × 300 only after the corresponding measured joint predecessor. |

The two provisional three-hour reservations would total six worker-hours,
USD 0.78 at the guide's allowance. Reconcile against the live shared budget,
availability and three-worker project limit before dispatch. Preserve the
3,300 s per-cell deadline and 3 GiB reserve. Do not bypass a hold to collect
a larger size. The six completed L1 families at 100k × 100 imply
a largest next-step RSS projection of about 2.83 GB (extrap., three times
943,591,424 bytes). No remote memory assurance follows for unmeasured cells.
The joint 1M × 300 preflight alone requires about 25.35 GiB available.

### Reprice from committed records

On a dedicated Linux worker, after all 48 early files and statuses are
verified, use the existing `short.sh` helper in the audit directory.

```bash
one h-release runs/H-ladder-2/release-early 120 probes/H1/axis_release.py
```

Check status zero, empty stderr, 15 JSON records and final `done`. Use a
new checkpoint prefix for the same read-only command after learn-mid.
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
