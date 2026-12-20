# G · Independent calibration of refutation tests

**No new finding or confirmation run is indicated.** All 12 prespecified checks for excess
false alarms stayed below their thresholds. Every planted defect met its detection
requirement. The smallest upper-tail probability was .17647 for the binary negative
control, well above the confirmation range [.0001, .01]. These results support use
of the tested refutations with their stated caveats. They leave open smaller departures
from nominal size and performance under other data-generating laws.

## Evidence and scope

The study covers all 11 [documented test names](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/refutation.md#L557-L575)
on selected configurations at library commit `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
The [frozen declaration](briefs/G-main.md), [laws and seeds](briefs/G-pilot-v2.md)
and [release procedure](briefs/G-release.md) govern the interpretation. The verified
results are in plans commit `46abf5d69f5`. This report uses the [primary summary](runs/G-main/summary-primary.jsonl),
[descriptive summary](runs/G-main/summary-descriptive.jsonl) and [endpoint accounting](runs/G-main/summary-accounting.jsonl).
All three summary jobs exited zero. The [summary procedure](briefs/G-summary.sh)
required 4,100 completed records and no pending or partial files. Every endpoint has
its declared denominator. There were no incomplete samples or split label groups.

The [non-survival](runs/wave-gn.txt) and [survival](runs/wave-gs.txt) workers used
plans commit `ed86922e4edc870d7fae8cd3433071b3adc75621`, Debian 12, eight vCPUs,
31 GiB reported memory, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and
scikit-learn 1.9.1. Numerical threads were limited to one per process. The
[summary environment](runs/wave-gsummary.txt) used the same library and package versions.
The [probe](probes/G/calibration.py) and [driver](probes/G/main.py) used production
seed base 7121902. Pilot observations are excluded.

Eight cells used 500 independent outer samples each, with paired alternatives
on the first 100. The ninth cell used 100 paired descriptive checks. Endpoints
sharing a sample are reported separately. Point TMLE used n = 2,000 and five folds.
The two-decision sequential doubly robust estimator (SDR) used n = 1,000 and five
folds. Continuous-time survival used n = 1,000, two causes, ten folds and switched
variance. The generated-outcome, reassignment and descriptive cells used n = 1,000.

The primary estimate was `supported` throughout except for the SDR panel, which was
`experimental` throughout. The panel recorded 260 `SparseInfluenceWarning` occurrences.
The summary does not identify how many distinct samples or which individual refits
produced them. All other warning counts were zero. The panel's placebo and negative
control still issued L2 verdicts. The primary support label and a refutation's evidence
level answer separate questions, as described in the [verdict reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L5337-L5382).

## False alarms on the 12 L2 verdicts

Each row gives an observed fraction, its plug-in Monte Carlo standard error (MCSE)
and a 99% equal-tailed exact binomial interval for the probability of that event.
The final column is the probability of at least the observed count in 500 trials
under the stated screening reference. The alarm rule was an upper tail below .001.
The [declaration](briefs/G-main.md#screening-probabilities-and-interpretation)
gives a family-wide upper bound of .009345844872 for an initial alarm under those
references. The intervals below are per endpoint.

| Law and verdict | Failures | Rate | MCSE | 99% interval | Reference | First alarm | Upper tail |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| Continuous point placebo | 25/500 | .050 | .00975 | [.02828, .08069] | .05 | 42 | .528649 |
| Continuous point negative control | 24/500 | .048 | .00956 | [.02677, .07824] | .05 | 42 | .610066 |
| Binary point placebo | 25/500 | .050 | .00975 | [.02828, .08069] | .05 | 42 | .528649 |
| Binary point negative control | 30/500 | .060 | .01062 | [.03594, .09279] | .05 | 42 | .176471 |
| SDR placebo | 22/500 | .044 | .00917 | [.02380, .07330] | .05 | 42 | .759055 |
| SDR negative control | 17/500 | .034 | .00810 | [.01663, .06073] | .05 | 42 | .965710 |
| Survival placebo | 32/500 | .064 | .01095 | [.03907, .09757] | .122 | 86 | .999994 |
| Survival subset | 23/500 | .046 | .00937 | [.02528, .07578] | .122 | 86 | .999999998 |
| Dummy outcome, any band | 41/500 | .082 | .01227 | [.05351, .11874] | .10 | 73 | .924911 |
| Simulated outcome, any band | 23/500 | .046 | .00937 | [.02528, .07578] | .10 | 73 | .999997 |
| Plasmode, any band | 32/500 | .064 | .01095 | [.03907, .09757] | .10 | 73 | .998238 |
| Reassignment, any confident failure | 0/500 | .000 | .00000 | [0, .01054] | .02 | 22 | 1 |

**Survival needs a separate nominal comparison.** The decision on each sample
used a two-sided p below .05. The .122 reference comes from the documented
gross-error tolerance of 122 rejections per 1,000 trials for both survival tests
([registry](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_interpretation.py#L1739-L1829)).
Against .05 the [separate upper tails](runs/G-main/summary-accounting.jsonl) are
.09445 for placebo and .68790 for subset. Both 99% intervals contain .05. The
placebo data also accommodate a rate near .098. A user should retain the published
warning that subset rejected sound analyses at rates of .076–.093 on the library's
own law. This audit measured one different law, at one horizon for one cause.

**Generated outcomes use a joint decision.** At 400 draws, any of the three
intervals failing to fit inside its band triggers failure. A .05 size claim does
not follow from the individual 95% intervals. Dummy outcomes failed most often
among these three cells, and the 99% upper limit .11874 exceeds the audit reference
.10. The data do not establish a .10 ceiling. The generated coverage reading does
not establish the original estimator's coverage.

## Descriptive readings

The following L0 entries count how often the displayed p was below .05. None
issued a pass or fail. The library withdrew point and longitudinal subset verdicts
after other laws produced elevated false-alarm rates. These results give no basis
to restore them.

| Reading | Count | Rate | MCSE | 99% interval |
| --- | ---: | ---: | ---: | --- |
| Continuous point subset | 16/500 | .032 | .00787 | [.01525, .05817] |
| Binary point subset | 17/500 | .034 | .00810 | [.01663, .06073] |
| SDR subset | 19/500 | .038 | .00855 | [.01945, .06581] |
| SDR future treatment | 27/500 | .054 | .01011 | [.03131, .08556] |

## Planted defects and decision controls

The minimum requirement was 80 detections in 100 paired trials per defect.
Each table entry is a separate count out of 100. A dash means the test was
outside that cell. For **every** 100-trial entry in this section, the following
key gives its rate and uncertainty. At a boundary the plug-in MCSE is zero and
the exact interval still shows sampling uncertainty.

| Count | Rate | MCSE | 99% interval |
| --- | ---: | ---: | --- |
| 98/100 | .98 | .01400 | [.91057, .99896] |
| 99/100 | .99 | .00995 | [.92804, .99995] |
| 100/100 | 1 | 0 | [.94840, 1] |

| Law | Stale placebo | Hidden cause, baseline control | Hidden cause, later control | Subset, SE halved | Subset, SE doubled |
| --- | ---: | ---: | ---: | ---: | ---: |
| Continuous point | 100 | 100 | — | 98 | 100 |
| Binary point | 100 | 100 | — | 98 | 99 |
| SDR panel | 100 | 100 | 100 | 99 | 100 |
| Continuous-time survival | 100 | — | — | 99 | 100 |

The stale placebo preserved half of the original assignments or treatment
histories on each of 20 refits. Its detection measures sensitivity to that
implementation error. A correctly shuffled placebo cannot rule out hidden
confounding. The planted controls shared an unobserved cause with treatment,
giving large adjusted contrasts despite zero causal effects on the prior
controls. The later control and the point and panel subset checks remained
descriptive even when their p-values were small. For subset, the [driver](probes/G/main.py)
replayed both SE changes through the actual decision code on the original 20
subsamples of 70% and checked their statistics against the independent formula.

| Generated test | Estimate +.3, bias failed | SE halved, ratio failed | SE halved, coverage failed |
| --- | ---: | ---: | ---: |
| Dummy outcome | 100 | 100 | 100 |
| Simulated outcome | 100 | 100 | 100 |
| Plasmode | 100 | 100 | 100 |

Each detection required both a failed report and a failure of the designated
reading. Separately, on each of the first 100 indices of all three processes
and reassignment, the driver required the all-inside case and three isolated
failures to give the expected decisions before saving the record. Standardized
bias .4, ratio .65 or coverage .82 alone triggered failure in its respective
synthetic case. The all-inside case gave a pass for the three generated processes
and no confident failure for reassignment. These are deterministic checks of
decision logic. They add no independent power observations.

The [descriptive cell](runs/G-main/summary-descriptive.jsonl) met each of four
criteria in **100/100** samples separately, with uncertainty as in the key.
Leaking the outcome into the added noise column moved the mean estimate by
more than .2 in absolute value relative to clean noise. Bootstrap stability had
positive spread. With identical bootstrap rows and seeds, zero measurement
error matched stability within 1e−10 on every draw, and relative error SD 4
increased the mean by more than .10. These describe movement under perturbations.
The bootstrap rank tail was never used as a hypothesis test.

## Reassignment and the propensity tie

Reassignment reports a confident failure only if an eligible interval lies
wholly outside its band. Its [tie warning](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L4277-L4297)
matters here. The analyst's propensity model tied the selected model within
one paired standard error in 490 of 500 null samples. In that setting the bias
reading can miss outcome-model errors. All tied trials stayed in the denominator.

| Event | Count | Rate | MCSE | 99% interval |
| --- | ---: | ---: | ---: | --- |
| Null, propensity tie | 490/500 | .980 | .00626 | [.95769, .99253] |
| Any confident failure among tied nulls | 0/490 | 0 | 0 | [0, .01075] |
| Any confident failure among untied nulls | 0/10 | 0 | 0 | [0, .41130] |
| Interaction plant, propensity tie | 0/100 | 0 | 0 | [0, .05160] |
| Interaction plant, bias detection overall and in the untied group | 100/100 | 1 | 0 | [.94840, 1] |

No interaction sample tied, so power in that subgroup is unmeasured. A detection
required a failed report with the bias interval wholly outside [−.20, .20].
The omitted interaction affected both learners and was available to the
propensity selector. This is evidence for detecting that large bias. With
only ten untied nulls the study gives little precision about false failures
when the analyst's propensity model differs from the selected one. Silence
from reassignment supplies no affirmative assurance.

## Effect on the earlier audit

The [earlier G assessment](G.md#open-questions) had deterministic examples
and the library's own calibration counts. The new evidence answers part of
the consolidated report's Q3 independently on the nine declared cells. It
supports a **with stated caveats** rating for refutation validity on these
configurations. No new severity ID is warranted. Keep
[EFA-012](../external-follow-up-audit-findings.md#efa-012-a-negative-control-estimate-of-3-is-described-as-zero-by-construction)
open for the contradictory description when a control encodes treatment exactly.
The controls here had residual noise, so they do not challenge that finding or
its relation to X172-F10. The sensitivity benchmark issue EFA-005 is unchanged.

This study did not assess weak plants, high-dimensional or adaptive alternatives,
band-rank doses, clusters, sampling weights, missing outcomes or generalization
to larger and longer panels. It supplies no scale verdict and no evidence that
a user's causal assumptions hold. The prespecified confirmation rule did not
activate. No rerun or escalation is recommended.
