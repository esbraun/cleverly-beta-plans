# G · Band-rank placebo results

**Neither law triggered a repeat.** The [independent review](reviews/G-band-decision.md) found no new defect. Under the two [prespecified laws](G-band-plan.md), rejection rates on clean assignments were 5.28% and 5.52%. Both procedures detected every planted stale assignment with the expected sign. These are tests of the placebo verdict. The findings on the scope of the density route and the public explanation of the null remain open for remediation.

## Results by law

Each original used 2,000 observations, five folds and the classifier route. The 100 stale calls in each law used the same originals, seeds and folds as the first 100 clean calls. Each placebo used 20 refits. The primary sample contains 2,500 originals and 54,000 refits. No pilot observations enter. All clean and paired denominators are complete. There were no exceptions, refusals, descriptive readings or verified failures. All 200 stale rejections were correctly signed, with zero wrong signs.

| Public placebo | Clean rejections | Rate and MCSE | Marginal exact 99% interval | Upper tail at .05 | Upper tail at .10 | Stale detections |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [PJ1, band_permute](runs/G-band-read/g-band-read-primary-p0.jsonl) | 66/1,250 | .05280 ± .00633 | [.03784, .07127] | .342455 | .9999999995 | 100/100 positive |
| [LJ1, band_markov](runs/G-band-read/g-band-read-primary-l0.jsonl) | 69/1,250 | .05520 ± .00646 | [.03988, .07400] | .215793 | .9999999959 | 100/100 negative |

For each law separately the stale signed rate was 1, plug-in MCSE 0, exact 99% interval [.94840, 1]. Wrong signs had plug-in MCSE 0 and interval [0, .05160]. The exact limits show the uncertainty at those boundaries. Both signed controls met the 80/100 requirement. The [frozen rules](briefs/G-band-main.md#statistical-commitment) use one-sided binomial tails strictly below .001 and an inclusive repeat range [.0001, .01]. Neither clean count reached 89 for nominal or 160 for gross size. All four tails exceeded .01. No pooling, subgroup tests or repeat. The nominal test has only about .45 power at size .07. Modest inflation remains possible.

## What was warned

| Law | Original status | Original warnings | Clean public / refits | Stale public / refits |
| --- | --- | ---: | ---: | ---: |
| PJ1 | 1,250 experimental | 633 | 1,250 / 12,517 | 100 / 1,008 |
| LJ1 | 1,250 supported | 91 | 137 / 164 | 11 / 14 |

Counts are warning occurrences. The public summaries of refit warnings overlap their underlying records. The coordinator checked the warning text and counts against the deposited records. All [PJ1 warnings](runs/G-band-primary/PJ1/) were PositivityWarning for the uncapped up policy extrapolating above the observed maximum. All [LJ1 warnings](runs/G-band-primary/LJ1/) were SparseInfluenceWarning about variance based on few influential rows and possible Wald undercoverage. The clean screen judges the reported L2 placebo decision independently of the support of the original estimate. It provides no guarantee of interval coverage, identification, calibration for other density learners or detection of unmeasured confounding.

## Custody

[Fit release](briefs/G-band-release.md) and [reader release](briefs/G-band-read-release.md) record the exact revisions, ordered digests and workers. The independent [preflight](reviews/G-band-primary-reader.md) required complete verification before either readout. Two dedicated GCP jobs verified the original windows using suite 12e173953dbce88bc15ad8169454fcc568f30a77a44940328b1289ca0238b203 at plans e6bb2051c5fa5d8e9dda270b4a26ed9ab16b0324. Both returned one record, exit zero and empty stderr. The [point](runs/wave-g-band-read-primary-p0.txt) and [longitudinal](runs/wave-g-band-read-primary-l0.txt) environments retain library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. Four readout packets verified. All five primary and readout workers and disks removed.
