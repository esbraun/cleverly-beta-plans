# B2 wide marketing journey · 300,000 customers × 300 features

> **Correction after independent review.** Disregard the gain curve's
> uncertainty estimates, tests and simultaneous bands from this run.
> [Reusing the data seed](reviews/B2-gain-challenge.md) made the first
> half-sample select the lowest scores. Point estimates and resource
> measurements remain descriptive. Any earlier release advice below
> is subject to the [prospective amendment](briefs/B2-streams.md).

**Advance all five primary stages to 1M × 300 under the existing capacity
checks.** Keep the one sampled refutation separate until the 1M ATE record
is available. The 300k reference already qualifies as a fallback. Two
interpretation questions remain open about the nuisance diagnostics and
the targeting curve's simultaneous band.

## Reviewed evidence

Plans checkpoint `75cf206e7cdfe0eeca8eb1ad5b60d1a659927050` contains the
[environment](runs/wave-b2-wide-b.txt), [controls and stage decisions](runs/B2-wide/release/b2-wide-b/)
and five transcripts linked below. The worker used plans
`e361e53f09ee309c9b4c13d8a29b254eccbd5e5a` and library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Debian 12, eight CPUs,
31.35 GiB RAM, Python 3.13.18 and CatBoost 1.2.10 matched the earlier
assignment. The seed was 119 throughout. The learner had 500 iterations,
depth six and eight threads, with two folds and one fold worker.

Each stage regenerated the same bounded table, digest
`70c9255f…ddc35ba5`. Arms 0, 1 and 2 had 99,703, 100,703 and 99,594
customers. The bounded law clipped 78 t(3) disturbances at ±20.
The observed outcome range was −21.193 to 22.609 within the declared
[−22, 23]. The input remained unchanged and each sign-flip control detected
the alteration.

## Observed costs and 1M decisions

All plans made zero learner calls. The 32 observed CatBoost starts and
finishes agreed with the plans and terminal counts. All stage and gate
statuses were zero. There were no recorded Python warnings, stderr output,
swaps or failed checks. The [control record](runs/B2-wide/release/b2-wide-b/controls.json)
covers the frozen driver hashes, pilot validation, altered counts and
settings, dropped draw, swapped arm values and resource limits.

| Stage | Planned / actual fits | 300k extrap. s | Cold wall s | CatBoost fit s | Main call less fit s | Tree peak GiB | 1M extrap. s | 1M extrap. peak GiB | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [Arm ATE](runs/B2-wide/300000-ate.jsonl) | 4 / 4 | 193 | 210.44 | 133.54 | 17.71 | 3.68 | 477 | 11.10 | Advance |
| [EP](runs/B2-wide/300000-ep.jsonl) | 8 / 8 | 200 | 197.62 | 178.65 | 5.96 | 2.86 | 407 | 8.35 | Advance |
| [Learned rule](runs/B2-wide/300000-rule.jsonl) | 4 / 4 | 171 | 170.99 | 126.00 | 7.30 | 3.71 | 352 | 11.19 | Advance |
| [Gain](runs/B2-wide/300000-gain.jsonl) | 4 / 4 | 203 | 231.63 | 128.59 | 92.25 | 2.86 | 552 | 8.38 | Advance |
| [Exposure ranking](runs/B2-wide/300000-rank.jsonl) | 12 / 12 | 323 | 307.27 | 267.93 | 25.63 | 2.86 | 633 | 8.36 | Advance |

The [10k pilot](B2-pilot-results.md) and [100k checkpoint](B2-wide-results.md)
supplied the 300k forecasts. ATE took 9.1% longer than projected and gain
14.3% longer. For gain the main call outside CatBoost fitting increased from
27.74 to 92.25 s. This includes prediction and 2,000 half-sample draws.
Cold wall also includes setup and downstream work. Every sampled peak was
below its 300k projection. Sampling every 20 ms can miss short peaks.
For example, [GNU time](runs/B2-wide/300000-rule.time) recorded 3,928,088 KiB
(3.75 GiB) for the rule. Neither measure counts live design copies.

All 1M entries are **extrapolations** from 10k, 100k and 300k at 300
features under the [frozen formula](briefs/B2-wide-release.md#advancement-and-the-largest-refutation).
The following log-log slopes use all three sizes and then the 100k–300k pair.
The pilot ATE did not include the two refit previews.

| Stage | Wall, all / pair | Fit time, all / pair | Peak, all / pair |
| --- | ---: | ---: | ---: |
| ATE | 0.345 / 0.679 | 0.273 / 0.601 | 0.389 / 0.704 |
| EP | 0.233 / 0.590 | 0.236 / 0.598 | 0.324 / 0.530 |
| Rule | 0.281 / 0.600 | 0.244 / 0.554 | 0.385 / 0.755 |
| Gain | 0.375 / 0.722 | 0.268 / 0.573 | 0.319 / 0.585 |
| Ranking | 0.281 / 0.554 | 0.267 / 0.533 | 0.315 / 0.593 |

The last-pair wall exponent governs ATE and gain. The 0.60 floor governs
the other three. The linear allowance above 0.5 GiB dominates the RSS
power fit for every stage. With the 10% time allowance the largest
projection is 696.1 s, below 3,450 s. The largest peak projection is
11.19 GiB, below 22 GiB. These are capacity estimates for the next
prechecks. One cold observation per size cannot establish a warm timing
envelope or guarantee completion.

## Analyst-facing results

- **Arm effects and sensitivity.** Both raw-outcome planning and fitting
  refused before learning for missing `q_bounds`. On the bounded law, the
  estimates were 0.400053 and 0.795037 against 0.4 and 0.8. Tables,
  simultaneous bands and forest notes marked the multi-arm fit experimental.
  The E-value request needed an explicit contrast. For 2 vs 0, zero-strength
  omitted-confounding bounds equalled the estimate. Strength 0.05 on each
  axis gave [0.585822, 1.004252]. The saved table, summary and n matched,
  and the changed-estimate control failed the comparison.
- **Assessment remains unresolved.** No propensity was capped. Three checks
  ran and 14 were skipped. As at 100k, the equation check read `passed`
  while the assessment read `needs attention` and cited four model findings.
  The transcript does not contain the detailed nuisance report. Zero
  captured Python warnings cannot establish that the models were adequate.
- **EP conditional effects.** With 11 terms per component, predictions at
  x = −0.9, −0.4, 0, 0.5 and 0.9 were −1.045, 0.028, 0.808, 1.850 and
  2.604 against −1, 0, 0.8, 1.8 and 2.6. Reversing rows broke alignment.
  The curve and plot marked the fit experimental. The interval request
  refused as expected.
- **Learned rule.** The fold rules assigned 91,878, 3,069 and 205,053
  customers to arms 0, 1 and 2. The experimental estimate was 0.979300.
  Assigned conditional means averaged 0.977698, below the same-covariate
  oracle 0.978286. Sampling noise can put the estimated value above that
  oracle. The rule table and assignments survived replay and reversed actions
  broke the match. This check cannot establish the value of a retrained rule.
- **External-score curve.** AUTOC was 0.995437 against 1 and Qini 0.333296
  against 1/3. TOC(1) was zero. The gains matched q times the sum of TOC(q)
  and the curve's own average effect 0.795067. Reversed gains failed the
  identity. Both plot notes retained the experimental caveat.
- **Exposure ranking.** All four adjustment sets matched the same 300
  names before truncation. Missing-row and missing-column controls were
  detected. The two experimental native contrasts agreed with direct ATE
  exactly by label. Email and SMS, both null exposures, gave −0.004483
  and 0.001715 with adjusted p-values 0.7510 and 0.7961. Their individual
  rows read supported and the joint adjustment read experimental.
  The fixed ordering does not retest the [default ordering issue](B2-continuation.md).

### Open question on interval width

At 300k the [gain output](runs/B2-wide/300000-gain.jsonl) reports a joint
95% TOC band narrower than the pointwise 95% interval at **all four**
interior grid points. At q = 0.2 the band is [1.545336, 1.616389] and the
pointwise interval is [1.535566, 1.626160]. The reported critical value
is 1.54, compared with 2.04 at [100k](runs/B2-wide/100000-gain.jsonl)
and 2.38 at [10k](runs/B2-wide/10000-gain.jsonl). This is a reason to
inspect the 1M interval rows and the calibration of the bootstrap scale.
These summaries alone cannot establish a calculation error or coverage.
The multi-arm curve is explicitly experimental.

## Next assignment

Use a fresh dedicated worker and the coordinator's reviewed plans SHA
from the audit directory. Keep the existing eligibility checks, 24 GiB
external RSS stop, 5 GiB reserve, time limits and checkpoint policy.

```bash
bash briefs/short.sh b2-wide-c "$sha" 13900 1000000 ate,ep,rule,gain,rank
```

The 300k preview counted 60 full-data refits (up to 240 learner fits)
or 61 sampled refits (up to 244 including the sampled baseline). Neither
ran here. The 300k common setup is 166.74 s. Adding the 2,805.36 s
extrapolation from the ten sampled refits in the 10k pilot gives
2,972.09 s using unrounded inputs, or 3,269.30 s with margin. The peak
allowance is 4.68 GiB. After the ATE ladder, the separate `auto refute`
assignment should use the largest qualifying original n. Its three tests
will still evaluate the 2,000-customer sample only.
