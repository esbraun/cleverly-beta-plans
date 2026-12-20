# X158-F6 · Challenge to the contrast alarm

**Keep one provisional S1 for supported pointwise intervals.** Lead with
dose 4.75, bandwidth 0.5, n = 2,000. All 4,000 fits warned about other
pairs. The analyst who prespecified this point saw a supported nominal
95% interval whose upper limit fell below the true risk on 189 draws
(4.725%). The opposite miss occurred on 61 draws (1.525%). That imbalance
matters when using the upper limit to rule out an unacceptable risk.
The earlier fix substantially reduced the loss. I found no evidence of
deterioration, a return of the original targeting error or a failure of
the project's own acceptance rule.

I read the [audit](../../external-follow-up-audit.md), [handoff](../handoff.md),
frozen design and sources, [completed contrast summary](../runs/R-dose-main/logs/rmain-dose-main-a/contrast-summary.jsonl)
and prior evidence before reading the [first contrast review](X158-contrast.md).
I agree on the screen and the candidate, subject to the checks below.
This is a source and summary review only. I did no fitting, raw-record
processing or independent rerun.

- Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
- Frozen plans `9cd9868c5b4e270359dd25323c74a84317434d9c`
- Summary `bee4651aa5dd4ca92ab573bc20ccc1f32946d129`, lines 1–4, 33–36, 45–48, 53–56 and 77

## Could this be the wrong target or an overlap failure?

The [archived A1 sampler and classifiers](../../library-audit-2026-12-06/evidence/X158/studies/a1/law.py)
use the pinned [binary law](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/dose_response_law.py#L1-L24).
The conditional normal dose mean lies in [1.4, 3.6], with SD 1.5.
Every dose on the fixed [0, 5] interval is within 3.6 of every possible
mean. Thus the true density is at least φ(2.4)/1.5 > 0 everywhere needed
by the [contract](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L51-L91).
The true kernel weights divided by this density are bounded. This rules
out the true-density objection to [a4](X158-refute.md). It gives no
automatic bound on estimation error or finite-sample skew.

For index 10 the target window is [4.25, 5]. With z = (a − 4.75)/0.5
the integration limits are −1 and 0.5. The first row of the inverse
local-linear moment matrix gives weight
`K(z)(M2 − z M1)/(M0 M2 − M1²)` in dz, where Mj integrates z^j K
over those limits. This includes the boundary correction and the change
of variables. The outcome index 0.7 W1 − 0.5 W3 is normal with variance
0.74. The [independent integral](../probes/R/dose.py#L56-L99) averages
the conditional probability over that index, checks mass and first
moment, and gives .36844469563974824. Orders 80 and 160 agree within
1e−10. The [registered truth](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/dose_response/summary.csv#L6)
agrees to rounding. The outcome at the central dose alone would answer
a different question.

The [fit](../probes/R/dose.py#L128-L206) uses oracle Q, true bin hazards
on sample edges and an approximate reconstructed density. The driver
checks oracle predictions, issued interval access, alpha, re-targeting,
Kish and window counts. It reuses library functions in several checks.
Dropping inverse density must move at least one pair per fit. The pooled
weighted median density error was .000765 (99% limits .000743–.000783).
Multiplying the density by 1.5 passed the mutation gate on all 4,000
fits. These checks cannot certify each node or a nuisance convergence
rate. No score cap bound at index 10. No recorded failures or holds.

## Could the alarm be a decision or selection artifact?

The [declaration](../briefs/R-dose-main.md), [addendum](../briefs/R-dose-worker.md)
and [readout](../probes/R/dose_stats.py#L49-L74) agree. Each primary has
4,000 issued supported intervals, so conditioning on issuance drops no
draws. U is the upper endpoint of a two-sided exact 99% interval.

| Index (h, dose) | Hits | Coverage (MCSE) | U | Quarter-width hits, U | Decision |
| --- | ---: | --- | ---: | --- | --- |
| 7 (.5, .25) | 3,768 | .94200 (.00370) | .951114 | 1,522, .40053 | Confirm |
| 10 (.5, 4.75) | 3,750 | .93750 (.00383) | .946957 | 1,446, .38135 | Direct alarm |
| 12 (1, .1) | 3,762 | .94050 (.00374) | .949730 | 1,499, .39473 | Confirm |

Every denominator clears 500. Every control loses over .05 coverage and
has U < .948 on the same draws. Index 10's interval [.926985, .946957]
clears the direct rule. At m = 4,000 the [near region](../R-dose-pilot-results.md#exact-planning-checks)
starts at 3,755 hits. The bias estimate −.000179 (MCSE .000755) does
not flag, and adding two sample SDs does. The paired one-step coverage
was .94275, a gain of .00525 (.00244). It changes both the point and SE.
This comparison cannot isolate the cause. The residual controls belong
to the separate a2 check.

There were 15 prespecified comparisons with dependent pairs. The
planning probability .00068 of a direct screen at p = .95 and fixed
m = 4,000 concerns a single fresh comparison. The exact intervals
do not account for multiplicity or the choice of historical witnesses.
Seeds 60,000–63,999 were used on the old estimator. The figures establish
what happened on that replay. Neither a familywise result nor a fresh
discovery follows. Descriptive grid results cannot add primary alarms.

## Does prior disclosure defeat S1?

The strongest rebuttal is that this particular loss was already known.
[X158-F6](../../library-audit-2026-12-06/findings/X158-F6.md) originally
reported .921 and a .021 one-step advantage here. The post-fix
[acceptance reading](../../library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/results-reading.txt#L321-L335)
on a wider grid and 6,000 other draws found .939 (.0031), with .045
of intervals below truth and .017 above, median node Kish 73. That is
consistent with this replay. The [earlier rule](../../library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/declaration.md#L118-L149)
accepted .93 per pair and judged the floor by pooled Kish bands.
The [registered study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dose-response.md#L60)
reports .9410 at this pair with sieve learners and n = 4,000.
Its [declared margins](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dose-response.md#L230-L242)
distinguish a .90 primary floor from nominal .95. Avoid claiming a
guarantee of exact calibration, that the project never studied this
pair, or that this result is worse than documented.

The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L319-L345)
discloses pooled .936 at Kish 60–120 and about .925–.94 with asymmetric
misses on heavy-tailed laws at 60–80. The [limits](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dose-response.md#L263-L268)
warn that above-floor intervals can under-cover and explicitly say
“Smaller sizes are not claimed” per scenario. X95(a) and the discount
tutorial also caution about thin overlap. The contrast law has bounded
true weights. Its summary supplies no current within-pair Kish distribution.

The §4 exception is the information available when reading this point.
The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/policies.md#L341-L365)
directs analysts to the individual interval, support flag and label.
At n = 2,000 the reason says “The registered dose-response study measures
this configuration (scenario binary, tail).” The limits mention sieve
learners and aggregate n = 1,000–8,000. The smaller tail scenario measured
only (.5, .4). The label page acknowledges that size and learner are
ignored. The result omits the scenario-specific qualification and the
remaining asymmetric risk. See `src/cleverly/estimators/dose_response.py:1274–1290,1327–1331,2011–2040`.

The warning on each of the 4,000 fits counts the same four below-floor
pairs 0, 5, 6 and 11.
The [warning check](../probes/R/dose_main.py#L161-L184) and zero
anomalies support this reading. The warning refers to
`low_dose_support_plugin` intervals, while index 10 always has
`influence_curve` and passes both guards. The summary names experimental
rows and flags the band separately. See `src/cleverly/estimators/dose_response.py:1786–1793`,
`src/cleverly/estimators/_dose_response_summary.py:109–132` and
`src/cleverly/_summary/_estimates.py:402–443`. No isolated one-pair fit
was tested. The defensible claim is that no warning addressed **this
supported point**.

Under §§3, 4, 6 and 9 retain one candidate for the pointwise support
decision. The [a4 review](X158-refute.md) reports larger misses at dose 4
(.929884 and .924749) on selected supported subsets of 3,266 and 2,392.
Its true density lacks the uniform lower bound, and the heavy-tail
qualification directly applies. Keep a4 as qualified evidence for the
same issue. Tie the registered scenario's size limit to the demonstrated
consequence. Distinguish EFA-023 (band), EFA-031
(historical figures), EFA-032 (below-floor reason) and X158-F7/F8
(floor and kernel bypasses). Recommend matching pointwise support to
scenario evidence and showing the boundary risk alongside the interval.
These data do not identify a replacement floor.

## Separate GCP verification

1. Independently reconcile all 400 ten-attempt chunks to archived hashes,
   metadata, paired seeds, ordered indices and the 18-pair grid. Recount
   warnings against actual sibling flags, both floor checks, support
   reasons, issuance, caps, hits, miss directions and shortened hits
   from saved endpoints. Check the frozen truth, controls, MCSEs and
   decisions independently. Keep any discrepancies open. Recounting
   saved records does not itself rerun a public fit. The lead still
   needs independent reproduction of the serious finding under §2.3.
2. After separate review and release, run the whole contrast cell **once**
   for 16,000 fresh attempts at seeds 8,240,000–8,255,999. Reassess
   **only indices 7 and 12**. Keep both reads separate. A second near
   result stays inconclusive. Index 10 has no confirmation trigger and
   cannot be rejudged from the other pairs' confirmation. Hold final
   classification for stage reconciliation. No new study is authorized here.
