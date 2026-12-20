# R · Parallel point TMLE and longitudinal IPSI at 10k × 100

**All seven cold pilots completed.** The reported estimates and inference
fields agree exactly across job counts and memory limits for matched
contrasts. The three-tilt serial IPSI fit crosses eight design equivalents
on either baseline. Neither that observation nor the large cold worker
footprints identify how many independent design copies were live.
The four-job guard admitted all three limits here. Its published equation
understates the recorded forecast by 641,256,652 bytes (R-122).

## Records and checks

I read the [brief](briefs/R-res-early.md), [driver](probes/R/res_early.py),
[environment](runs/wave-res-early-parallel.txt), archived sources identified
in the start records and packets through plans `6350b9854a0`. The recorded
command was `bash briefs/short.sh res-early-parallel "$REV" parallel`
at plans `418d5715d59ff8f35f7aecdbc266e605ee5564fc` and library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Debian 12, eight CPUs, 31 GiB,
no swap, Python 3.13.18, cleverly 0.2.11, CatBoost 1.2.10, scikit-learn
1.9.1. Each case used a fresh interpreter with a 12 GiB per-process
address ceiling, data and fit seed 0, 1,000 auxiliary rows and ten folds.

Every status and GNU time exit was zero, stderr empty, `finished=completed`,
with no logged warnings, exceptions, sampler errors, refusals or cutoffs.
Minimum sampled available memory was 31,040,229,376 bytes. Only the fit
logged learner calls. Serial parent attempts matched the fit counts.
Four-job records have zero parent attempts and four distinct learner
processes completing work among six sampled children. The child logs
count completions, so they cannot rule out a failed entry before logging.
The [fixed control](runs/R-res-early/meter.jsonl) detected an extra serial
fit and ten retained designs above eight on both memory measures. It did
not exercise child failures or native thread limits.

| Case | Process seconds / cap | Fit wall | Learner sum / union | Wall less union | GNU max RSS KiB | Fit threads |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Cat 1](runs/R-res-early/cat10j1.jsonl) | 155.92 / 420 | 149.944 | 149.603 / 149.603 | 0.342 | 516,080 | 16 |
| [Cat 4](runs/R-res-early/cat10j4.jsonl) | 60.32 / 420 | 53.636 | 160.089 / 47.645 | 5.991 | 496,468 | 60 |
| [Two tilts, 1](runs/R-res-early/ipsi10p100t2.jsonl) | 11.38 / 150 | 5.216 | 1.271 / 1.271 | 3.945 | 384,020 | 3 |
| [Three tilts, 1](runs/R-res-early/ipsi10p100t3.jsonl) | 12.93 / 150 | 6.655 | 1.446 / 1.446 | 5.209 | 420,188 | 3 |
| [Default, 4](runs/R-res-early/defaultj4small.jsonl) | 18.45 / 135 | 11.663 | 1.986 / 1.654 | 10.010 | 493,580 | 15 |
| [15 GB, 4](runs/R-res-early/g15j4small.jsonl) | 18.27 / 135 | 11.472 | 1.907 / 1.577 | 9.895 | 488,212 | 15 |
| [30 GB, 4](runs/R-res-early/g30j4small.jsonl) | 17.59 / 135 | 11.053 | 1.916 / 1.568 | 9.485 | 487,728 | 15 |

Times in seconds. The sum counts simultaneous learner intervals repeatedly.
Subtracting their union before rounding leaves a cold remainder including
startup, instrumentation and work outside the wrapped learners. GNU max
RSS does not measure the simultaneous tree. These single observations
cannot estimate warm medians, speedups or scaling exponents under
[§7](../external-follow-up-audit.md) or the [earlier §4](../library-audit-2026-12-06/README.md).

## Work and output agreement

| Route | Planned / completed fits | Fit rows | Predict calls / rows | Probability calls / rows | All calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cat, both | 20 exact / 20 | 180,000 | 0 / 0 | 40 / 40,000 | 60 |
| Two tilts | 300 upper / 300 | 2,579,634 | 160 / 1,600,000 | 640 / 3,700,000 | 1,100 |
| Three tilts, each of four cases | 350 upper / 350 | 3,003,813 | 240 / 2,400,000 | 860 / 5,000,000 | 1,450 |

Point TMLE has two fits per fold. IPSI has five treatment and five
censoring factors per fold in each of the [out-of-fold and training-fold
mechanisms][mech], then five regressions per fold per regimen. This gives
2 × 10 × 10 + 5 × 10 × R, matching the [plan][plan] and observed counts
at R = 2 and 3. The IPSI plans say `exact=false`. Meeting their bounds
here does not change that qualification. The counters measure wrapped
calls and exclude work internal to a candidate.

| Contrast | Estimate | SE | Reported interval | Support |
| --- | ---: | ---: | --- | --- |
| ATE | 0.14158154306530235 | 0.010105534523229239 | [0.12169112793726691, 0.1613123738794047] | supported |
| Odds ×2 vs natural | 0.04669061486424897 | 0.0051286022384166895 | [0.036637488861775744, 0.05673491742932846] | experimental |
| Odds ×0.5 vs natural | −0.047983984739708385 | 0.0051177495050748496 | [−0.057954426412621156, −0.037898641119686834] | experimental |

The full reported 13-field ATE row agrees between the two job settings.
Both 11-field rows agree across all three-tilt runs. Dropping ×0.5 leaves
the ×2 row unchanged. Absolute differences are zero at recorded precision,
within 1e−10. Each row has difference scale, mover interval scale and
p-value 1e−15. IPSI names G37.cross_fitted as nearest, differing on family
and treatment. This checks consistency only. It supplies no accuracy or
support evidence.

## Memory by phase

Each pair below is tree RSS / PSS in bytes. Samples include phase boundaries
and nominal 50 ms polling. Peaks are separate maxima during `fit0` through
its exit. Sampling can miss short peaks. RSS can count a shared page several
times, so use PSS for the parallel comparison. Do not add shared-memory use
to either measure.

| Case | After data | Before fit | Fit peak |
| --- | ---: | ---: | ---: |
| Cat 1 | 274,182,144 / 271,462,400 | 362,430,464 / 360,329,216 | 525,889,536 / 524,588,032 |
| Cat 4 | 274,305,024 / 271,519,744 | 364,658,688 / 362,430,464 | 2,401,570,816 / 1,849,847,808 |
| Two tilts, 1 | 280,887,296 / 277,947,392 | 291,581,952 / 289,141,760 | 383,938,560 / 376,387,584 |
| Three tilts, 1 | 280,842,240 / 277,694,464 | 291,311,616 / 288,843,776 | 397,373,440 / 394,237,952 |
| Default, 4 | 279,568,384 / 276,376,576 | 293,175,296 / 290,812,928 | 2,128,158,720 / 1,742,003,200 |
| 15 GB, 4 | 280,379,392 / 277,507,072 | 292,474,880 / 290,065,408 | 2,140,446,720 / 1,687,995,392 |
| 30 GB, 4 | 280,637,440 / 277,725,184 | 291,295,232 / 288,826,368 | 2,128,502,784 / 1,616,344,064 |

Whole maxima agree with fit maxima except for serial IPSI, where reporting
reached 393,236,480 / 390,824,960 and 430,002,176 / 427,834,368 for two
and three tilts. The [earlier harness](../library-audit-2026-12-06/harness/cell.py#L267-L283)
used the last sample through plan end as its baseline when a plan existed.
Use pre-fit as the closer comparison here.

| Case | RSS rise above data / pre-fit | PSS rise above data / pre-fit | Historical measure in designs above data / pre-fit |
| --- | ---: | ---: | ---: |
| Cat 1 | 251,707,392 / 163,459,072 | 253,125,632 / 164,258,816 | RSS 8.84 / 5.74 |
| Cat 4 | 2,127,265,792 / 2,036,912,128 | 1,578,328,064 / 1,487,417,344 | PSS 55.42 / 52.23 |
| Two tilts, 1 | 103,051,264 / 92,356,608 | 98,440,192 / 87,245,824 | RSS 8.26 / 7.40 |
| Three tilts, 1 | 116,531,200 / 106,061,824 | 116,543,488 / 105,394,176 | RSS 9.34 / 8.50 |
| Default, 4 | 1,848,590,336 / 1,834,983,424 | 1,465,626,624 / 1,451,190,272 | PSS 117.44 / 116.28 |
| 15 GB, 4 | 1,860,067,328 / 1,847,971,840 | 1,410,488,320 / 1,397,929,984 | PSS 113.02 / 112.01 |
| 30 GB, 4 | 1,847,865,344 / 1,837,207,552 | 1,338,618,880 / 1,327,517,696 | PSS 107.26 / 106.37 |

A point design is 8 × 10,000 × 356 = 28,480,000 bytes, versus 25,632,000
for the largest training matrix. IPSI uses the historical 8 × 10,000 ×
(100 + 50 + 5 + 1) = 12,480,000 bytes. The widest input actually logged
was 155 columns and 12,400,000 bytes. The generic 8,080,000-byte input
field misses the longitudinal history. Shared-memory peaks were zero
serially, 28,442,624 for Cat 4 and 8,044,544 for each parallel IPSI fit.
All four-job fits still had six children and 40,960 shared-memory bytes at
exit. Their PSS then remained about 1.80 GB for Cat and 1.32 GB for IPSI.
These totals include resident workers and imports.

## Historical disposition

### X150-F8 · The four-job memory increase persists at this size

The [earlier result](../library-audit-2026-12-06/findings/X150-F8.md)
compared warm medians at 100k on four cores, serial CatBoost with four
threads against four jobs with one each. It measured 0.57 GB extra RSS
versus 2.98 GB extra PSS (10.5 designs) and 0.57 GB shared-memory growth.
The current [R1 specification](../library-audit-2026-12-06/evidence/X136/X150-scale/R1-jobs4-ate.json)
is reduced to 10k and the [driver](probes/R/res_early.py#L425-L440) sets
one CatBoost thread in **both** cases, 500 iterations and depth six.
The [guide][threads] now explains the shared copy, training rows, learner
memory and roughly 200 MB fixed cost per process. A cold 52.23-design
rise with four jobs cannot establish 52 independent designs, a regression
at 100k or an undocumented excess.

The six numerical thread environment limits are one. The [learner](../library-audit-2026-12-06/harness/learners.py#L48-L55)
sets CatBoost's constructor option, while the [prediction wrapper](../library-audit-2026-12-06/harness/learners.py#L458-L459)
forwards the matrix without an explicit prediction thread count.
The driver leaves `threads_per_fit` unset. A process thread count includes
idle native pools, helpers and the sampler. The peaks of 16 and 60 neither
establish CPU oversubscription nor demonstrate a bound on active CatBoost,
BLAS or prediction threads. No LightGBM measurement was made. A concurrency
claim needs active thread evidence by phase and an explicit limit control.

The plans quote 37,735,200 and 1,629,544,263 bytes **above prepared data**,
the latter including 1 GiB for started processes. They exclude learner
working storage and warn that an admitted fit can exhaust memory.
Neither baseline isolates those arrays. The generic `peak_bytes` field
is null in all seven logs. Forecasts are in the plan notes.

### X157-F6 · Three tilts still cross eight on the serial pilot

The [old ladder](../library-audit-2026-12-06/findings/X157-F6.md) reached
11.8 designs at 10k and 10.4 at 100k, with a 12.9 GB extrapolation at 1M.
At the current pin adding ×0.5 raises serial fit RSS above pre-fit by
13,705,216 bytes, about 1.10 designs. Only three tilts cross eight on
that baseline. Both do above data. The [fold recursion][ipsi] returns
held-out slices. The meter does not isolate histories from other live
arrays, temporary storage or allocator effects. This is a threshold
signal at one size. The former ladder, attribution and extrapolation
remain unverified.

### X157-F7 · No refusal at 10k, historical boundary untested

The [historical case](../library-audit-2026-12-06/findings/X157-F7.md)
refused default and 15 billion bytes at 100k on a 16 GB machine, predicting
16.5 GiB. The 30 billion override completed at 6.47 GB whole-tree PSS.
The current 10k serial forecasts were 242,604,306 and 270,807,907 bytes.
All three four-job plans predicted 2,965,049,359 bytes. Only the budget
changed between those three, with roughly 32.6 GB available at fit entry.
All admitted the same work, well below either explicit budget. Differences
in their sampled peaks have no identified budget cause.

The [guard][guard] checks the whole call including prepared panel,
simultaneous band and parallel workers against the explicit limit or
available memory at fit start. The notes specify calibration with logistic
and linear learners and GLM outcome, an allowance for particular binned
density learners and exclusion of other learners' own memory. All five
IPSI notes flag extrapolation for 155 design columns and censoring.
The [earlier one-byte control](runs/R-scale/tiny.jsonl) refused serial
planning before any learner with a named memory error and alternatives.
The [serial positive](runs/R-scale/ipsi.jsonl) completed. Neither checks a
near-boundary four-job refusal. No runtime guard defect follows here.

## Provisional finding for independent review

### R-122: The published longitudinal worker equation omits a fixed memory term

- **Severity:** S3
- **Confidence:** confirmed by equation and recorded plan
- **Lens:** scale
- **Area:** DOCS
- **Component:** Longitudinal parallel memory prediction
- **Location:** [Technical reference, worker equation][formula] and [module summary][summary] omit the fixed term used in [predict][predict].

**What is wrong.** The printed worker term adds parent and worker shares,
240 MiB per started worker and 64 MiB for helpers. It omits the family
and fold dependent fixed term c. The [later table][table] actually lists
c and describes its calibration. It does not place it in the equation.

**Why it is wrong.** For parallel folds the implementation adds c once,
before the maximum against bootstrap and the 1.35 margin. The [share
table in code][share] gives IPSI at ten folds w = 0.7, m = 1 and
c = 475,004,928 bytes (453 MiB). It also has nonzero entries for SDR
and table-free continuous SDR. Serial fits, zero-c entries and cases
where bootstrap dominates both expressions are counterexamples to any
claim that every forecast changes.

**Reproduction.** Use the three-tilt seed-0 plan in
[defaultj4small](runs/R-res-early/defaultj4small.jsonl). For an independent
arithmetic check, the [IPSI coefficients][coef] multiply FRT, FT, RHJ,
RSJ, one and p equal to 150, 50, 3, 15, 1 and 155. There is one draw,
no pooling, bootstrap or binned learner term, and 256 multiplier rows.

```python
from math import ceil

draw = 381464.3333333333 + 80000 * (
    3.445266104166661 * 150 + 1.1518990048501285 * 50
    + 1.9822039007936785 * 3 + 17.37978764087301 * 15
    + 13.420442947750992 + 7.33073273478836 * 155
)
band = 2 * 256 * 80000
workers = 4 * .7 * draw + (4 * 240 + 64) * 2**20
print(ceil(1.35 * (draw + band)))
for fixed in (0, 453 * 2**20):
    print(ceil(1.35 * (draw + workers + fixed + band)))
```

The serial result is 270,807,907. With the same final ceiling in each
case, the printed worker formula gives 2,323,792,707 and the implementation
gives 2,965,049,359. The latter matches all three four-job plan records.

**Impact.** A reader using the equation could predict admission at
2.5 billion bytes where the recorded forecast exceeds the budget.
This is a hypothetical boundary comparison. The plan itself supplies
the correct number and the tested budgets were larger. No unsafe
admission, false refusal or effect on estimates is demonstrated.

**Suggested fix.** Include +c(F) once inside the parallel fold expression
in both places, specify its units and check a ten-fold IPSI worked example
against the plan.

**Related.** X157-F7 motivated the worker recalibration. This finding
concerns its documentation and leaves the 100k guard verdict open.

[mech]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L9831-L9867
[plan]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L9146-L9166
[ipsi]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/ipsi.py#L539-L585
[threads]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#L165-L219
[guard]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L2430-L2595
[formula]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4031-L4056
[summary]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L16-L25
[table]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4154-L4195
[share]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L650-L681
[coef]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L548-L556
[predict]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L2074-L2114
