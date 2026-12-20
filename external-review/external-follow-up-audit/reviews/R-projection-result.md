# Independent X159 projection result review

**Retain R-123 as S3 confirmed and R-124 as S2 confirmed.** The point
memory check used an incomplete prediction in an actual admission decision.
The no-refit Wald test took 2.69 times the full fit on the interaction basis.
Reusing the first exact intercept tuple on that same fit brought the test
below fit time with identical output.

I checked the [candidate findings](../R-res-early-projection.md) against the
[fixed brief](../briefs/R-projection-warm.md), [preflight](R-projection-preflight.md),
[driver](../probes/R/res_early.py) and receipts through
`e1384b89617bd862fb6043c697c4e214fc85f8f1`. The two clocks below come from
the new independent GCP experiment. No pilot entered a median.

## Receipts and controls

[Environment](../runs/wave-res-early-projection-warm.txt) at `a56071f1b40`,
[interactions](../runs/R-res-early/inter30n10warm.jsonl) at `86c23f1936a`
and [Linear](../runs/R-res-early/linear70n10warm.jsonl) at `e1384b89617`
match the reviewed plans `71d5c32ac065eaac118c072fab11faecabf4c209`
and library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The coordinator
verified the three uploads, dispatcher exit and worker and disk removal.
The recorded host had Debian 12, eight CPUs, 31 GiB, no swap, Python
3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and
scikit-learn 1.9.1. All six numerical thread limits were one.

The [interaction](../runs/R-res-early/inter30n10warm.time) and
[Linear](../runs/R-res-early/linear70n10warm.time) processes ran separately
for 99.22/480 and 12.65/240 seconds with 12 GiB address limits. Both status
files and GNU exits were zero, stderr empty, final status completed, no
warnings or sampler failures. Neither process had children or shared-memory
growth. Minimum available memory exceeded 32 GB in both. Maximum VMS was
2.521 and 2.283 GB respectively, rounded up. Whole-process GNU maximum RSS
was 654,504 and 406,420 KiB including controls. Maximum **native fit**
sampled RSS/PSS was 641,802,240/639,376,384 and 416,174,080/413,939,712
bytes respectively, taking each maximum independently from phase exits.
Sampling can miss transients. The [meter](../runs/R-res-early/meter.jsonl)
saw the injected second fit and 10.07/10.01 retained design equivalents by
RSS/PSS. None of the storage claims below depends on RSS subtraction.

Both records carry the archived harness and X159 route/spec hashes. The
seed-0 binary point law, 10,000 × 100 frame, default categorical encoding,
1,000 unused auxiliary truth rows, no missingness or clusters, moderate
overlap and 28,480,000-byte encoded design match the brief. Each native
case used difference-scale conditional TMLE, separate outcomes by arm,
ten folds, seed 0, one job, L0 logistic learners on five columns and no
explicit budget. The interaction basis has 30 modifiers and 466 terms.
Linear has 70 modifiers and 71 terms.

Each plan gave 30 exact fits. First learner entry was in fit 0. Each native
fit logged 30 fits on 180,000 rows and 30 probability calls on 30,000 rows,
no other predictions, one worker and maximum input 355 columns / 25,560,000
bytes. Each four-entry report had zero learner calls and cumulative attempts
30, 60, 90, 120. The two scan controls left totals at 120 fits and 120
probability calls per case. The interaction budget checks added 30 of each,
matching 150 final attempts. Linear finished at 120.

## R-123 · Conditional projection width omitted from admission

The native plans and both budget plans give the same nuisance-phase prediction
of **37,735,200 bytes above prepared data** in their notes. The native
`peak_bytes` fields are null. Both budget plans returned before any learner.

| Interaction budget in bytes | Observed fit outcome | Learner attempts / completed fits | Distinct bytes at fit return before report |
| ---: | --- | ---: | ---: |
| 37,735,199 | PointMemoryError, prediction 37,735,200 | 0 / 0 | — |
| 37,735,200 | Completed, all 466 named point estimates exactly equal to the native fit | 30 / 30 | 74,560,000 |

At equality, the retained design and coefficient influence vectors each
occupied 37,280,000 bytes. Both were live **before any report**. The final
native fit after report showed the same result. The checks established
contiguous float64 storage, the expected 10,000 × 466 design and 466
length-10,000 vectors, disjoint byte spans and no overlap with prepared
covariates. Adjacent views can share a backing allocation. Only occupied
bytes count. The lower bound is 1.976 times the forecast, exceeding it by
36,824,800 bytes without counting learner workspace, temporary arrays or
other fit state. Linear retained 5,680,000 + 5,680,000 bytes, below the
same forecast. Its total peak and explicit-budget admission remain untested
by this payload comparison.

The prediction uses 356 columns, five keys and one target stem even with
466 reported estimates (`estimators/tmle.py:5513–5527,7173–7194`,
`estimators/_memory.py:324–340`). The formula gives
1.35 × (8 × 9,000 × 356 + 8 × 10,000 × 29) = 37,735,200.
The binary route is covered and the outer check uses strict greater-than
(`tmle.py:5414–5462,4634–4649,5677–5684`). The nuisance path evaluates
the projection after that check (`tmle.py:7784–7801`,
`effect_modification.py:625–631`), and `inference/influence.py:5287–5307`
creates the separate influence output. No projection-specific budget
check prevented admission.

**Counterevidence and scope.** The guard implements its comparison correctly.
The memory limit governs a prediction. The documented learner exclusion and
prepared-input baseline cannot account for these two estimator outputs.
The [point reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L3546-L3578)
specifies three vectors per reported estimate. Users sizing a worker from
that note can underbudget even for retained outputs. This is a confirmed
inaccurate envelope under §9. The admitted fit completed with ample RAM.
There was no crash, proven false refusal, hard RSS ceiling or learner-count
error. Keep S3 and update the pilot's earlier caveat about missing explicit
budget evidence. Include resolved term count and live projection phases in
both prediction and admission.

## R-124 · Repeated intercept scans dominate the Wald test

Seconds below use monotonic fit exits, within 4 microseconds of every
`fit.wall`. Remainder subtracts the union of learner intervals per fit.
Medians apply separately to indices 1–3. The final column divides test by
full fit, using the ratio of medians on summary rows.

| Basis / index | Fit | Learners | Remainder | Test | Curve | Interval | Report | Test / fit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Interactions 0 cold | 4.9304 | 0.1113 | 4.8191 | 13.4940 | 0.1791 | 0.3307 | 14.1227 | 2.737 |
| 1 | 4.8669 | 0.1111 | 4.7558 | 13.1018 | 0.1762 | 0.0292 | 13.3982 | 2.692 |
| 2 | 4.8802 | 0.1079 | 4.7723 | 12.9991 | 0.1728 | 0.0298 | 13.3026 | 2.664 |
| 3 | 4.8536 | 0.1059 | 4.7478 | 13.1151 | 0.1743 | 0.0289 | 13.4187 | 2.702 |
| **Interactions warm median** | **4.8669** | 0.1079 | 4.7558 | **13.1018** | 0.1743 | 0.0292 | 13.3982 | **2.692** |
| Linear 0 cold | 1.1986 | 0.1115 | 1.0871 | 0.2718 | 0.0704 | 0.2877 | 0.6879 | 0.227 |
| 1 | 1.1271 | 0.1052 | 1.0219 | 0.2560 | 0.0727 | 0.0054 | 0.3729 | 0.227 |
| 2 | 1.1355 | 0.1074 | 1.0281 | 0.2574 | 0.0695 | 0.0053 | 0.3654 | 0.227 |
| 3 | 1.1206 | 0.1046 | 1.0159 | 0.2589 | 0.0716 | 0.0053 | 0.3693 | 0.231 |
| **Linear warm median** | **1.1271** | 0.1052 | 1.0219 | **0.2574** | 0.0716 | 0.0053 | 0.3693 | **0.228** |

Each test, curve and interval occurred in that order inside its own report.
Only the test timer enters the numerator. Even charging the full build and
plan (0.5185 and 0.1852 s) to each fit gives ratios 2.433 and 0.196. No pair
reversed the expected ordering. All four native Wald results per case were
finite and unchanged, 673.14513527 on 465 df (p = 8.095976e−10) and
98.23398900 on 70 df (p = 0.01465428).

| Last fit, separate control | Reads each time | Scans forwarding / reusing | Seconds forwarding / reusing | Complete Wald equality to native |
| --- | ---: | ---: | ---: | --- |
| Interactions | 467 | 467 / 1 | 13.2432 / 0.1244 | Both yes |
| Linear | 72 | 72 / 1 | 0.2676 / 0.0099 | Both yes |

Both controls found one named intercept at index zero. The wrapper continued
to receive every read. Only reuse of the exact first tuple changed within
the second test. Both preserved the full dataclass including selected terms.
`estimators/base.py:1757–1766` computes a list used only for repeated-draw
covariance and reads the property once more. `effect_modification.py:659–667`
implies 217,155 versus 465 and 5,040 versus 70 length-10,000 closeness
checks, derived from the measured scan counts. The intervention took the
interaction test below fit time on the same result. The two additional
clocks are single, fixed-order controls. They establish the mechanism
without estimating a general speedup.

**Counterevidence and scope.** This is a joint inference test exposed directly
on the fitted result, outside the diagnostics namespace. I apply §7's
no-refit comparison by function because the [user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/conditional-effects.md#L110-L125)
uses it to check variation on the fitted basis. Even under a narrower reading,
the intercept search alone uses order nK² work where one order nK scan
suffices. The measured excess survives inclusion of all learner work and
disappears in the same-fit control. That supports S2 for avoidable scale
cost. Dense covariance, rank and solve still require order nK² + K³
(`effect_curves.py:255–275`). There is no evidence of a changed overall
exponent or an incorrect statistic. A slower learner could reverse the
ratio. Linear differs in both k and basis, so it checks discrimination and
cannot by itself identify the cause. Read the tuple once per call and
construct the tested names only on the repeated-draw path.

Both conclusions concern these fixed, single-draw cases. The four timing
passes are separate fits, with no exercise of the multiple-draw covariance
branch. The smaller suggested public fixture was not run. Cite the
[executed brief](../briefs/R-projection-warm.md) for reproduction. No
Monte Carlo or coverage claim follows. The earlier 70-modifier interaction
pilot remains cold only. [X159-F5](../../library-audit-2026-12-06/findings/X159-F5.md)
concerned actual basis copies and a harness stop at 100k. This replay neither
settles it nor duplicates it. X159-F2 concerns the band, timed separately
here. No prior report of the forecast omission or repeated intercept
search surfaced in the earlier reviews.
