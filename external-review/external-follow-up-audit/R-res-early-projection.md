# R · Conditional projection at 10k × 100

**All three X159 pilots completed.** For 70 modifiers with pairwise
interactions, the process took 500.95 of 540 seconds. The fit took
85.209 seconds and the subsequent heterogeneity test alone took
396.685 seconds without a refit. Learner counts were exact. The memory
note was identical at all three widths and below the payload of even
one wide interaction design. Two separate issues warrant review.

## What ran

I read the packets through plans `1dce03018d8`, the [brief](briefs/R-res-early.md),
[fixed checks](R-res-early-fixed-results.md), [driver](probes/R/res_early.py)
and archived `rows/X159/probes/routes.py:build` and
`rows/X159/scale/proj-inter{30,70}-R0.json` at
`42bd97e279ee541610e2651f2a07c89757e949d7`. The recorded assignment
was `bash briefs/short.sh res-early-projection "$REV" projection`, with
plans `418d5715d59ff8f35f7aecdbc266e605ee5564fc` and library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The [worker](runs/wave-res-early-projection.txt)
had Debian 12, eight CPUs, 31 GiB, no swap, Python 3.13.18, cleverly
0.2.11, NumPy 2.5.4, SciPy 1.18.1 and the same six one-thread
environment limits as the controls.

Each cold interpreter had a 12 GiB address ceiling. The two archived
100k interaction specifications were reduced to 10k and run once.
The linear control changes just the basis in the reduced 70-modifier
specification. The point frame has binary outcome, p = 100, default
categories and seed 0, with 1,000 auxiliary rows. Each fit used
`ConditionalContrast` on the difference scale, default TMLE, separate
outcome models by arm, ten folds, seed 0, one job, no explicit budget
and [L0](../library-audit-2026-12-06/harness/learners.py) logistic learners
on five columns. Modifiers x001 onward have declared domains [−6, 6]
with clipping. Pairwise interactions add one term for each pair to the
intercept and main effects.

All three statuses and GNU time exits were zero. Each stderr was empty,
with `finished=completed`, no warnings, exceptions, refusals, children,
shared-memory growth or sampler failures recorded. The first learner
entry was in `fit0`. All 30 exact planned fits completed on 180,000 rows
in aggregate, matching parent attempts. Per fold a treatment model sees
9,000 rows and the two outcome models split another 9,000. Each case
had 30 probability calls on 30,000 rows, no other prediction calls
and no additional learner work during reporting. Maximum learner input
was 355 columns, 25,560,000 bytes. The [meter](runs/R-res-early/meter.jsonl)
detected an extra wrapped fit and ten retained designs above eight.
It does not measure internal linear algebra or validate a memory model.

| Case | Process s / cap | Build / plan s | Fit / learner union / remainder s | Report s | GNU max RSS KiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Interactions 30](runs/R-res-early/inter30n10.jsonl) | 25.10 / 540 | 0.282 / 0.243 | 4.968 / 0.112 / 4.856 | 14.190 | 592,544 |
| [Linear 70](runs/R-res-early/linear70n10.jsonl) | 7.60 / 540 | 0.105 / 0.082 | 1.229 / 0.114 / 1.115 | 0.707 | 407,616 |
| [Interactions 70](runs/R-res-early/inter70n10.jsonl) | 500.95 / 540 | 5.488 / 5.306 | 85.209 / 0.112 / 85.097 | 399.522 | 1,834,840 |

| Case | Basis terms K | Wald test s | Curve with band s | Pointwise intervals s |
| --- | ---: | ---: | ---: | ---: |
| Interactions 30 | 466 | 13.583 | 0.175 | 0.311 |
| Linear 70 | 71 | 0.279 | 0.076 | 0.296 |
| Interactions 70 | 2,486 | 396.685 | 1.729 | 0.671 |

The fit remainder subtracts the union before rounding and includes
instrumentation. The [report hook](probes/R/res_early.py#L404-L418)
timed each successful public operation separately. The curve uses 20
values of x001 from −2 to 2 with all other modifiers zero and seed 0.
Its timing includes the [default simultaneous band][curve]. The
interval call is `curve.predict(grid, interval=True)`. Overall report
time also covers the summaries, grid creation and instrumentation.
`rows=4` is the list length for fit summary, test, predictions and curve
summary. The [driver](probes/R/res_early.py#L486-L490) deliberately
records only 3,000 characters and null `estimates` here. The test
statistic, full coefficient set, support fields and interval values
cannot be validated from these excerpts.

## X159-F5 · Reduced-size comparison only

The [original finding](../library-audit-2026-12-06/findings/X159-F5.md)
and [X141 evidence](../library-audit-2026-12-06/evidence/X141/audit-evidence-X159.md)
concern 100k × 100. The 30-modifier interaction fit reached a warm
median 3.35 GB above baseline, about nine bases. The 70-modifier
interaction fit passed the harness's 14 GB stop on its first fit.
Linear 70 reached 1.48 GB absolute. The old stop was imposed by the
harness. There is no old completed wide report to compare. These pilots
do not test EP, curve coverage, a duplicate term, or repeated splits.

| RSS bytes | After data | Build peak | Plan peak | Before fit | Fit peak | After fit | Report peak |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Interactions 30 | 275,243,008 | 383,619,072 | 385,699,840 | 315,748,352 | 606,765,056 | 446,287,872 | 544,583,680 |
| Linear 70 | 275,210,240 | 314,744,832 | 314,744,832 | 309,370,880 | 384,208,896 | 384,208,896 | 417,398,784 |
| Interactions 70 | 275,333,120 | 767,385,600 | 769,368,064 | 347,021,312 | 1,878,851,584 | 992,915,456 | 1,395,400,704 |

| Case | Fit peak PSS bytes | Basis bytes | Fit RSS rise above data / pre-fit bytes | Basis equivalents | Encoded design equivalents |
| --- | ---: | ---: | ---: | ---: | ---: |
| Interactions 30 | 603,684,864 | 37,280,000 | 331,522,048 / 291,016,704 | 8.89 / 7.81 | 11.64 / 10.22 |
| Linear 70 | 381,238,272 | 5,680,000 | 108,998,656 / 74,838,016 | 19.19 / 13.18 | 3.83 / 2.63 |
| Interactions 70 | 1,875,642,368 | 198,880,000 | 1,603,518,464 / 1,531,830,272 | 8.06 / 7.70 | 56.30 / 53.79 |

Each ratio pair uses the same baseline order. The encoded design
is 8 × 10,000 × 356 = 28,480,000 bytes. The basis is 8 × 10,000 × K.
Use the larger of the two when judging the eight-design signal, hence
the encoded design for Linear 70. Both interaction fits cross eight
above data and fall below eight above pre-fit, the closer match to the
[historical baseline](../library-audit-2026-12-06/harness/cell.py#L267-L283).
The whole sampled maxima were in fit except for Linear 70, where report
PSS reached 415,385,600 bytes. The wide peak virtual size was
3,376,160,768 bytes. Nominal 50 ms sampling with boundary readings can
miss peaks. The three report subcalls have end readings only. Ratios
do not count independent allocations.

The current [projection code][project] reuses a weighted basis and
[constructs influence curves in blocks][influence]. Dense basis and
influence output still require nK entries each. The Gram matrix needs
K² entries. Weighted products cost order nK² and a dense factorization
order K³. The paired 70 cases show that changing the basis alone
materially changes build, plan, fit and report costs. No growth exponent
or 100k verdict follows from one cold n. The [larger-case gate](briefs/R-res-early-large.md#forecast-and-review-before-each-release)
requires at least linear wall growth with n and a twofold reserve.
At three times n the wide case fails that 2,400 s gate even at the
minimum growth assumption. The pilot had only 39.05 seconds to spare.
No release follows from this review.

## Candidates for independent review

### R-123: The point TMLE memory guard omits conditional projection width

- **Severity:** S3 on the demonstrated forecast error
- **Confidence:** confirmed by the plans and array dimensions
- **Lens:** scale
- **Area:** COND
- **Component:** `ConditionalContrast` with point TMLE, `planned_fits` and `max_memory_bytes`
- **Location:** [estimators/tmle.py:5513–5527][counts] counts `len(estimands)` and nuisance width. [tmle.py:7173–7194][stem] returns `(spec.target,)`. [estimators/_memory.py:324–340][vectors] charges `3 * counts.estimates` vectors per draw.

**What is wrong.** All three plans say the largest phase is nuisance
fitting and quote 37,735,200 bytes above prepared data. They omit the
projection's design and targeting work and count a single target where
the [result][target] returns one estimate per basis term. The generic
`peak_bytes` field is null. The forecast appears in the note.

**Why it is wrong.** The [point reference, Memory][memory] says
“The prediction counts the arrays the fit holds” and specifies three
vectors per reported estimate. The [user guide, Set a memory limit][limit]
excludes several routes, including EP and learned rules. This binary
point TMLE lies inside the [implemented scope][scope]. The [plan][preview]
and [outer check][check] use the same predictor. For this unstratified
one-draw fit it takes five prediction keys and one target, giving
2 × 5 + 3 × 1 + 16 = 29 vectors. The [nuisance phase][model] gives
1.35 × (8 × 9,000 × 356 + 8 × 10,000 × 29) = 37,735,200 bytes
independently of K.

The forecast excludes prepared input and learner workspace. It is
an estimate rather than an enforced resident-memory ceiling. Neither
qualification explains this omission. [After the budget check][order],
[the nuisance path][actual] calls `EffectModificationSet.evaluate`
before training. [Interactions][basis] stacks the columns into a fresh
array. [Evaluation][evaluate] holds the design while forming
`design * weights[:, None]` for its Gram matrix. Those two dense
float64 arrays alone require 74,560,000 bytes at K = 466 and
397,760,000 bytes at K = 2,486. The latter's design alone is
198,880,000 bytes. The [influence code][influence] later creates another
n × K result. This proof requires no conversion from RSS to array sizes
and no addition of peaks from disjoint phases. A [separate evaluation][planning]
during planning also helps explain its high peak. The documentation
expressly makes the preview advisory, so planning without a refusal
is expected.

**Reproduction.** For the deposited cases compare the three `plan.notes`
above and the archived seed-0 route. An independent smaller public
check for both findings is `python projection_check.py` below. This
additional fixture has not been executed here. It uses 12 adjustment
variables and 2,000 rows to isolate the width from nuisance encoding.

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Additive, Linear, Modifiers, interactions

rng = np.random.default_rng(0)
cols = [f"x{i:03d}" for i in range(1, 13)]
frame = pd.DataFrame(rng.uniform(-1, 1, (2000, 12)), columns=cols)
frame["A"] = rng.binomial(1, .5, len(frame))
frame["Y"] = rng.binomial(1, .4 + .1 * frame["A"] + .1 * frame[cols[0]])
study = CausalStudy(frame, design=PointTreatment(
    outcome="Y", treatment="A", adjustment=cols))
mods = Modifiers(cols, domains={c: (-1., 1.) for c in cols})
kw = dict(outcome_learner=LogisticRegression(max_iter=500),
          treatment_learner=LogisticRegression(max_iter=500),
          outcome_by_arm=True, random_state=0, n_folds=10, n_jobs=1)
pairs = interactions(Additive(*(Linear([c]) for c in cols)), order=2)
for model in (Linear(cols), pairs):
    effect = study.identify(ConditionalContrast(mods, model=model))
    print(effect.planned_fits(**kw).notes)
    fit = effect.estimate(**kw)
    print(len(fit.estimates), fit.nuisance.effect_modification.design.nbytes)
    print(fit.heterogeneity_test().df)
```

The current formula predicts the same figure for 13 and 79 terms.
The basis payload should change from 208,000 to 1,264,000 bytes.
Compare the plan with the two live matrices above, then verify separately
that a one-byte explicit fit limit refuses before learning. A limit between
the prediction and a proven live payload should expose the missing charge
without inducing an out-of-memory event. The archived pilots omitted
explicit limits.

**Impact.** A user can choose a configuration whose estimator arrays
alone exceed the forecast even before any learner. This is a documented
envelope error. The exact learner counts are right. There was no crash,
observed explicit-budget breach or guard-induced rejection here. A
stronger runtime severity needs distinct evidence, such as a controlled
admission at a budget smaller than the actual required estimator arrays
and verification of the consequence.

**Suggested fix.** Count the resolved terms and the largest live
projection phase in both preview and admission, including dense outputs,
workspace and repeats, or explicitly exclude unsupported projections.

**Related.** [X159-F5](../library-audit-2026-12-06/findings/X159-F5.md)
concerns actual peak storage. This issue concerns its forecast.

---

### R-124: The projection heterogeneity test rescans every basis column for every term

- **Severity:** S2 proposed for avoidable work and the §7 no-refit comparison
- **Confidence:** confirmed for the scans and cold comparison, warm comparison pending
- **Lens:** scale
- **Area:** COND
- **Component:** `result.heterogeneity_test()`
- **Location:** [estimators/base.py:1753–1766][test] evaluates `if j not in contrast.intercept_columns` inside a comprehension and reads the property again. [effect_modification.py:659–667][intercept] loops over all terms and checks `np.allclose(column, 1.0)` for every term without the intercept name.

**What is wrong.** The public test recomputes an unchanged tuple K + 1
times. In a single-draw fit the list built by the first K scans is never
used. The test alone took longer than the whole fit for both interaction
pilots with no learner calls. The matched linear control showed the
opposite ordering.

**Why it is wrong.** The [guide, Read the result][guide] exposes the
test as an operation on the completed fit. [Audit §7](../external-follow-up-audit.md#7-lens-c-scale-appropriate-to-each-method)
flags a no-refit diagnostic costing more than the fit. Identifying
constant columns needs just one scan. With one named intercept the
current code makes (K + 1)(K − 1) full-column closeness checks instead
of K − 1. This is O(nK²) work just to identify the intercept, where
O(nK) suffices. The [Wald test][wald] also needs [joint covariance][cov],
a rank check and a solve. These have real costs of order nK² and K³.
The redundant scan does not change the overall dense asymptotic order.
There is no subphase profiler here to assign all the timing difference
to that scan.

**Reproduction.** See the seed-0 command above and the three `part`
records named `test`. On the smaller public fixture expect 12 and 78
tested coefficients. Independently count reads of the property during
the test only, then compare the original with one locally captured tuple
on the same unchanged fit. Check the selected terms, degrees of freedom,
statistic and p-value for agreement. Include a repeated fit to exercise
the branch that uses the tested names. The expected counts below follow
from the source, independently of the clock.

| Case | Current full-column checks | One scan | Cold test / fit s |
| --- | ---: | ---: | ---: |
| Interactions 30 | 217,155 | 465 | 13.583 / 4.968 |
| Linear 70 | 5,040 | 70 | 0.279 / 1.229 |
| Interactions 70 | 6,180,195 | 2,485 | 396.685 / 85.209 |

**Impact.** Users requesting a single joint test on a wide projection
can spend several times the fit wall on it. The exact redundant work
and the two cold reversals justify investigation under §7. Confirm the
timing verdict with at least three matched warm observations and a
separate counter or isolated comparison before attributing a measured
saving. The pilots do not show an incorrect statistic, hours of default
work or a failure of the estimator itself.

**Suggested fix.** Read the intercept tuple once per call and build
the tested-name list only for the repeated covariance path.

**Related.** X159-F5 measured fit memory. Its 70-modifier case stopped
before reporting. X159-F2 concerned band width, a distinct operation.

[curve]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/base.py#L1769-L1805
[project]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/effect_modification.py#L750-L771
[influence]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/inference/influence.py#L5252-L5303
[counts]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L5513-L5527
[stem]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L7173-L7194
[vectors]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_memory.py#L324-L340
[target]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/targets/builtin.py#L967-L987
[memory]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L3546-L3578
[limit]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#L241-L269
[scope]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L5414-L5462
[preview]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L2882-L2903
[check]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L5643-L5684
[model]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_memory.py#L474-L552
[order]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L4634-L4649
[actual]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L7784-L7801
[basis]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/bases.py#L1465-L1477
[evaluate]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/effect_modification.py#L620-L630
[planning]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L3103-L3107
[test]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/base.py#L1753-L1766
[intercept]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/effect_modification.py#L659-L667
[guide]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/conditional-effects.md#L110-L125
[wald]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/effect_curves.py#L247-L280
[cov]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/inference/results.py#L752-L764
