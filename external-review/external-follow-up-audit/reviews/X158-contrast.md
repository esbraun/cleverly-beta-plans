# X158-F6 independent review of the completed contrast cell

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` · Worker plans
`9cd9868c5b4e270359dd25323c74a84317434d9c` ·
[Contrast deposit](../runs/R-dose-main/logs/rmain-dose-main-a/contrast-summary.jsonl)
at `bee4651aa5dd4ca92ab573bc20ccc1f32946d129`.

**Decision.** Retain the direct nominal alarm at index 10. Require one
independent 16,000-attempt confirmation of the complete contrast cell,
**targets=7,12**. Only those two comparisons are reassessed. All three
controls work and there are no validity holds. Carry one **S1 candidate
for supported pointwise undercoverage and the scope of the support
reason** into findings review. The old large targeting losses have
substantially diminished. This evidence does not establish their return
or a new numerical bug in the estimator.

I reviewed the deposited summary, contrast verification logs, frozen
design and source, and earlier evidence. I relied on the worker's complete
ordered read and did not independently hash or reprocess compressed
draws. No other ongoing stream was read. No fit, rerun or launch.
This review does not fulfill the separate reproduction requirement
for a serious finding or authorize dispatch.

## Frozen decisions

The [main declaration](../briefs/R-dose-main.md) and [worker addendum](../briefs/R-dose-worker.md)
condition on supported issuance. On each primary, all 4,000 attempts
issued a supported `influence_curve` interval, no rows were capped and
no attempt was withheld. Yield and conditional coverage coincide.
Parentheses give MCSEs. Limits are two-sided exact 99% Clopper–Pearson.

| Index (h, dose) | Smoothed truth | Hits | Coverage (MCSE) | Exact limits | Truth above / below interval | Action |
| --- | ---: | ---: | --- | --- | ---: | --- |
| 7 (0.5, 0.25) | .25808413 | 3,768 | .94200 (.00370) | [.931817, .951114] | 158 / 74 | Confirm |
| 10 (0.5, 4.75) | .36844470 | 3,750 | .93750 (.00383) | [.926985, .946957] | 189 / 61 | Direct alarm |
| 12 (1, 0.1) | .24637436 | 3,762 | .94050 (.00374) | [.930205, .949730] | 169 / 69 | Confirm |

At m = 4,000 the [prespecified check](../R-dose-pilot-results.md#exact-planning-checks)
places 3,755–3,771 hits in the confirmation region. At 3,750, index 10
has U = .94695744 < .948. For indices 7 and 12, U lies in [.948, .952]
and coverage is below .95. Each clears the 500-observation minimum.
A1's separate alarm-law G1/G3 counts do not apply to contrast. These
are per-pair reads on selected historical witnesses. No multiplicity
adjustment or independent discovery claim.

| Index | Shortened hits and upper limit | Bias (MCSE) | One-step coverage (MCSE) | Paired one-step minus TMLE hit rate (MCSE) |
| --- | --- | --- | --- | --- |
| 7 | 1,522, .40053 | +.001047 (.000815) | .95200 (.00338) | +.01000 (.00259) |
| 10 | 1,446, .38135 | −.000179 (.000755) | .94275 (.00367) | +.00525 (.00244) |
| 12 | 1,499, .39473 | +.001577 (.001068) | .95275 (.00335) | +.01225 (.00258) |

Shrinking endpoint distances by 75% on the same draws lowers coverage
by more than five percentage points with each shortened U below .948.
All shifts by two sample SDs trigger the bias check. No original bias
exceeds 3.5 MCSE. At index 10, 4.725% of all intervals fell wholly
below truth and 1.525% wholly above. Total noncoverage was 6.25% against
a nominal 5%. Neither a small signed mean error nor a one-step coverage
above A1's historical .93 benchmark resolves this imbalance.

## Validity and overlap

The [environment](../runs/wave-rmain-dose-main-a.txt) records Debian 12
x86_64, 8 CPUs, 31 GiB, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4,
SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, seven workers and
single-thread native pools. Five verified ranges cover chunks [0,400)
with breaks at 84, 168, 252 and 336. All eleven contrast statuses are
zero with empty stderr. The [driver](../probes/R/dose_main.py) and
[reader](../probes/R/dose_stats.py) require ordered attempts and matching
metadata, seeds 60,000–63,999 for both data and fit, n = 2,000. All
4,000 fits succeeded. No refusal, error or review anomaly.

The [oracle and fitting code](../probes/R/dose.py) uses the archived
[A1 law](../../library-audit-2026-12-06/evidence/X158/studies/a1/law.py)
with the pinned sampler. In `tests/studies/dose_response_law.py:1–23,52–106`
the conditional normal dose mean lies between 1.4 and 3.6. On [0,5],
the largest possible absolute deviation from that mean is bounded by
3.6. Thus the **true** density is uniformly at least φ(2.4)/1.5 > 0
with φ the standard normal density. The fixed equivalent kernels are
bounded, so their true inverse-density weights are bounded too. Boundary
observations can still be sparse. This bound does not extend automatically
to the fitted density and does not guarantee a symmetric sampling law.

The independently coded truth integrates the outcome index of variance
.74 and the local-linear Epanechnikov weight truncated to [0,5] for
all three boundary targets. The driver checks quadrature orders 80 and
160 within 1e−10, unit mass, zero first moment, oracle Q, re-target,
node Kish, windows, positive SEs, interval order and public accessor
agreement. Dropping inverse density must perturb a point on every fit.
Weighted median density error was .000765, exact 99% median limits
[.000743, .000783]. All fits fell below .10 (fraction 1, plug-in MCSE
0). The 1.5× density mutation put less than half the weight within
tolerance on every fit, exact lower rate .99868. The re-target and
window checks reuse public functions and the median is across pairs.
They cannot exclude shared code errors or guarantee every node's accuracy.
The separate residual mutation check belongs to a2.

All 4,000 fits warned. Each warning counts **four different pairs**
below the floor, indices 0, 5, 6 and 11. Each received experimental
`low_dose_support_plugin` status with coverage .91850 (.00433),
.91975 (.00430), .92550 (.00415) and .92325 (.00421) respectively.
No window-only downgrade. Preserve these descriptive scorecard limits
and [R-104](../R-dose-status.md) separately. The warning at
`src/cleverly/estimators/dose_response.py:1786–1793` tells users about
the below-floor intervals. It gives no relevant caution for index 10.
The study did not test a reduced grid containing only that pair.

## Attempted refutation and §4 attribution

- [X158-F6](../../library-audit-2026-12-06/findings/X158-F6.md) recorded
  .906, .921 and .887 coverage and one-step gaps .047, .021 and .067
  in this order. Current gaps are all below .013. Capping never bound
  on these three pairs, so it cannot explain those paired differences.
  The [one-step comparison](../probes/R/dose.py) changes both point
  construction and SE. It does not isolate a targeting error. Earlier
  seeds were chosen on a different estimator. Keep the present reads
  separate from any independent results.
- The [acceptance declaration](../../library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/declaration.md)
  identifies contrast as light-tailed. Its [different-seed record](../../library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/results-reading.txt)
  used a wider grid, 6,000 fits from seed 330,000, with all three
  supported throughout. It reported .939 (.0031), .939 (.0031) and
  .935 (.0032), median node Kish 73, 73 and 74. The index-10 result
  corroborates the size and direction of this residual shortfall.
  The old acceptance rule tolerated these rates. There is no evidence
  of deterioration since that fix. The current summary gives no
  within-pair Kish distribution.
- The pinned [support page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L319-L345)
  describes about .925–.94 at Kish 60–80 on heavy-tailed laws. Index
  10 sits in that numerical range. Its uniform positivity and lack of
  clipping show why a reader should also be warned about bounded-weight
  boundary fits. The [method evidence](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dose-response.md#L60)
  discloses .9410 for this pair at n = 4,000 with sieve learners.
  Lines 263–267 explicitly caution that the old floor could under-cover
  and state “Smaller sizes are not claimed” by scenario. These are
  meaningful limitations. Avoid claiming the project never measured
  this behavior or promised exact .95 coverage.
- The actionable difference is at the point of use. The registered
  binary scenario uses n = 4,000. The n = 1,000 tail scenario measures
  only (0.5, 0.4). At n = 2,000, index 10 receives “The registered
  dose-response study measures this configuration (scenario binary,
  tail).” The code gives an aggregate 1,000–8,000 range and a sieve
  caveat, with no per-scenario size check
  (`src/cleverly/estimators/dose_response.py:1186–1199,1273–1290,1327–1340,2011–2039`).
  The [label page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L369-L394)
  acknowledges this broad classification. Under audit §§3, 4 and 6,
  the combination of a real supported miss, a warning confined to
  other intervals and an unsupported implication of scenario-level
  measurement merits review as **one S1 candidate**. Cross-check for
  overlap with D. Keep the distinction between the documented design
  choice and its demonstrated consequence. Recommend conditioning the
  label on measured scenario sizes or expanding the evidence and
  surfacing the residual boundary limitation beside the interval.

## Confirmation and capacity

After separate review and release, retain the frozen worker, all 18 pairs
and fresh seeds 8,240,000–8,255,999 for both data and fit. Use 1,600
ten-attempt chunks. Recheck the two requested indices on their own new
eligible m with the same controls and holds. Confirmation governs for
each. A second near result is inconclusive. Keep index 10's main decision
unchanged. No pooling, eligibility top-up or further look.

**Four hours is a conditional forecast.** The [excluded pilot](../R-dose-pilot-results.md#capacity)
projected 13,772 s using smaller blocks. Under the released worker
layout, 19 full 84-chunk windows and one last four-chunk window each
need verification. The [worker budget](../briefs/R-dose-worker.md#capacity-and-supervision)
projects up to 442 s of fitting per full window with reserve, plus 9 s
startup and 60 s for snapshots. This gives 511 s before separate
verification. A four-hour lease leaves at most 13,900 s inside the
wrapper after the 500 s allowance. The [supervisor](../briefs/R_worker.py)
needs 1,650 s remaining to admit the last window and summary. Thus
setup plus the first 19 windows including verification and transfers
must fit 12,250 s. At 511 s per window that leaves 2,541 s total for
setup, verification and remaining overhead, only 261 s if every verify
takes its full 120 s. Check actual remaining lease and elapsed window
times. Treat an admission stop as a hold, preserve verified checkpoints
and resume only missing work under the frozen recovery plan.
