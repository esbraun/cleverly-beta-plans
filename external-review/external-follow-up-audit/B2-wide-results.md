# B2 wide marketing journey · checkpoint review

> **Correction after independent review.** Disregard the gain curve's
> uncertainty estimates, tests and simultaneous bands from this run.
> [Reusing the data seed](reviews/B2-gain-challenge.md) made the first
> half-sample select the lowest scores. Point estimates and resource
> measurements remain descriptive. Any earlier release advice below
> is subject to the [prospective amendment](briefs/B2-streams.md).

## 100,000 customers × 300 features

**Recommend advancing all five primary stages to 300,000 × 300 under the
[existing gate](briefs/B2-wide-release.md#advancement-and-the-largest-refutation).**
Keep the sampled refutation on hold until the ATE ladder selects its largest
eligible input. No 30k fallback is needed. This is a capacity decision for the
next rung. A single synthetic draw cannot establish bias, coverage or the
value of deploying a retrained rule.

Reviewed plans checkpoint `e361e53f09ee309c9b4c13d8a29b254eccbd5e5a`.
The [worker record](runs/wave-b2-wide-a.txt) identifies plans
`2bbaab2796f4018b433ac92851690a381ac25c86` and library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The Debian 12 worker reported
8 CPUs, 31.35 GiB RAM, Python 3.13.18 and CatBoost 1.2.10. The
[pilot](B2-pilot-results.md) settings carried forward with seed 119,
500 iterations, depth 6, eight CatBoost threads, one fold worker, two
folds and the six other thread limits set to one.

### Capacity and checks

The [prechecks, postchecks and controls](runs/B2-wide/release/b2-wide-a/)
all exited zero. Every stage recorded matching plan, start, finish and
completion counts, 32 learner fits in total. No plan fitted a learner.
All five child and outer statuses were zero, stderr was empty and the
timers reported no swaps. Each wrapped step recorded zero Python warnings.
The model assessment below still needs attention.

| Stage and transcript | Planned / actual fits | 100k extrap. s | Cold wall s | CatBoost fit s | Main call less fit s | Peak RSS GiB | 300k extrap. s | 300k extrap. GiB | 300k decision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [Arm ATE](runs/B2-wide/100000-ate.jsonl) | 4 / 4 | 234 | 99.82 | 68.99 | 4.76 | 1.70 | 193 | 4.09 | Advance |
| [EP](runs/B2-wide/100000-ep.jsonl) | 8 / 8 | 302 | 103.35 | 92.63 | 1.96 | 1.60 | 200 | 3.79 | Advance |
| [Learned rule](runs/B2-wide/100000-rule.jsonl) | 4 / 4 | 226 | 88.50 | 68.56 | 2.52 | 1.62 | 171 | 3.85 | Advance |
| [Gain](runs/B2-wide/100000-gain.jsonl) | 4 / 4 | 230 | 104.80 | 68.53 | 27.74 | 1.51 | 203 | 3.52 | Advance |
| [Exposure ranking](runs/B2-wide/100000-rank.jsonl) | 12 / 12 | 417 | 167.13 | 149.12 | 8.79 | 1.49 | 323 | 3.47 | Advance |

The 100k forecasts used the 10k × 300 pilot and H's 100k to 300k × 100
CatBoost growth proxy. All five were conservative, including the common
2.56 GiB peak allowance. Cold wall includes startup, checks and post-fit work.
Main call less fit includes prediction and, for gain, resampling. Peak is
process-tree RSS sampled every 20 ms. GNU time recorded a higher high-water
mark for the rule, 1,770,928 KiB (1.69 GiB). Neither measure identifies
matrix copies. The five model plans returned no byte estimate.

The 300k columns are **extrapolations** from the 10k and 100k × 300 records
using the frozen formula. They predict the next prechecks. The two-point
wall slopes range from 0.098 to 0.245, so the 0.60 floor applies throughout.
The peak allowance in GiB is 0.5 plus three times the excess over 0.5 at
100k, above the power-law estimate for every stage. Even the longest
projection with the 10% margin is 356 s rounded up, below 3,450 s.
The highest predicted peak stays below 22 GiB. Retain the 24 GiB RSS stop,
5 GiB reserve and the independent live checks on the next worker.

All five input digests agree (`6cbed9e2…fb0b24ce`), with arm counts
33,350, 33,278 and 33,372. The data remained unchanged and the sign-flipped
outcome control changed the digest. The [control record](runs/B2-wide/release/b2-wide-a/controls.json)
covers the frozen driver hashes, pilot versions, corrupted counts, missing
draw, exit, iteration count, reversed arm values and budget controls in
[wide_gate.py](probes/B2/wide_gate.py).

### What the analyst sees

- **Arm effects.** Planning and fitting the unbounded t(3) law both refused
  for missing `q_bounds` before any learner fit. The second law clipped 21
  disturbances at ±20 and used known bounds [−22, 23]. Estimates were
  0.408577 and 0.799061 against population effects 0.4 and 0.8. Both
  estimates, their simultaneous bands and the forest notes read experimental.
  The unqualified E-value request correctly required a contrast. The omitted
  confounding bounds for 2 vs 0 collapsed to 0.799061 at zero strength and
  widened to [0.596656, 1.001467] at 0.05 on both axes. Saved table, summary
  and n matched, and an altered estimate failed the comparison.
- **Unresolved diagnostic detail.** No propensity was capped. The assessment
  ran three checks and skipped 14. It marked the equation check `passed`
  and the overall assessment `needs attention`, pointing to four findings
  about the nuisance models. The transcript contains no detailed
  `diagnostics.nuisance_models()` report. The cause and practical importance
  remain open. The recorded messages cannot clear the models or establish a
  missing-warning defect.
- **Conditional effects.** The nine-term EP fit for 2 vs 0 gave −1.010,
  −0.010, 0.863, 1.827 and 2.622 where the known curve gives −1, 0, 0.8,
  1.8 and 2.6. Row predictions aligned and their reversal failed. Summary
  and plot marked the curve experimental without intervals. The interval
  request refused as expected.
- **Learned value.** The two fold rules assigned 30,213, 1,483 and 68,304
  customers to arms 0, 1 and 2. The experimental estimate was 0.969524.
  The assigned conditional means averaged 0.975562 versus the sample oracle
  0.976456 and population optimum 0.98. The table, summary and actions
  survived replay. Reversing the actions broke the match. That control
  checks persistence only.
- **External score.** The 2,000 half-samples gave experimental intervals.
  AUTOC was 0.993595 against 1 and Qini 0.331144 against 1/3. TOC(1) was
  zero and every gain matched q times the curve's own average effect plus
  q times TOC, rejecting reversed gains. Its average effect was 0.798867.
  The cross-stage arm equality check applies to the direct and ranking
  fits. Both plot notes preserved experimental status and distinguished
  the grid band from the gap to random targeting.
- **Exposure ranking.** All four rows matched the full 300-column adjustment
  set before display truncation. Missing-column and missing-row controls
  were rejected. Both arm estimates matched the direct ATE exactly by label
  and read experimental. The independent email and SMS estimates were
  0.012867 and −0.003042 against zero, with adjusted p-values 0.4502 and
  0.7909. Their individual table labels read supported. The joint
  multiplicity claim read experimental. This fixed-adjustment exercise
  leaves [B2-101](B2-continuation.md#b2-101-candidate-order-still-moves-catboost-estimates-and-adjusted-p-values)
  open for the default mutual adjustment.

### Refutation remains pending

The ATE stage previewed 60 full-data refits (up to 240 learner fits) and
61 sampled refits (up to 244 including the sampled baseline). Neither
ran here. The 100k common setup allowance is 84.38 s. Adding 2,805.36 s
extrapolated from the [10k pilot's ten refits](runs/B2-wide/10000-refute.jsonl)
on 2,000 sampled customers yields 2,889.73 s before rounding inputs,
3,178.71 s with margin and a 2.70 GiB peak allowance. Thus 100k is an
eligible reference if larger inputs cannot fit. The release allows one
main sampled call after the ATE ladder. Its conclusions concern the
2,000-customer analysis only.
