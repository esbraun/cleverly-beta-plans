# G band-rank placebo primary decision

**Stop after the primary readouts. Neither law warrants a repeat or a new statistical finding.** All four upper tails exceed .01. Both signed controls cleared the required 80/100. This closes the two classifier checks under [audit §§1, 2.4 and 6](../../external-follow-up-audit.md), [design revision 2](../G-band-plan.md) and the [production brief](../briefs/G-band-main.md).

## Evidence and decision

The [fit release](../briefs/G-band-release.md) at `83b6258843cb6f82e8f94d73522afc02c7c37b90` and [readout release](../briefs/G-band-read-release.md) at `e6bb2051c5fa5d8e9dda270b4a26ed9ab16b0324` match both records for library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The three window receipts match the released digests. Both readers exited zero with empty stderr, matching suite and environment, and successful checks. I compared the records and sampled warnings against the [design review](G-band-design.md), [production review](G-band-main-review.md) and [reader preflight](G-band-primary-reader.md). I used the coordinator's verification of the complete deposits and warning inventory. No new run or recomputation.

Each independent dataset contributes one two-sided L2 decision from 20 refits. The first 100 per law also supply paired controls. The readouts show full eligible denominators, no failures, refusals, descriptive or missing readings, and no assignment or decision discrepancies. The [excluded pilot](../G-band-pilot-results.md), fixed examples, registered studies and earlier G screen contribute no observations.

| Primary law and draw | Parent support throughout | Clean rejections | Rate | MCSE | Marginal exact 99% interval | Upper tail at .05 | Upper tail at .10 |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| [PJ1, band_permute](../runs/G-band-read/g-band-read-primary-p0.jsonl) | experimental | 66/1,250 | .0528 | .00633 | [.03784, .07127] | .342455 | .9999999995 |
| [LJ1, band_markov](../runs/G-band-read/g-band-read-primary-l0.jsonl) | supported | 69/1,250 | .0552 | .00646 | [.03988, .07400] | .215793 | .9999999959 |

Each clean count is below both preregistered alarm cutoffs (89 nominal, 160 gross). The unrounded binomial upper tails meet neither the strict alarm rule (< .001) nor the separate inclusive confirmation rule ([.0001, .01]). Both observed excesses over .05 are smaller than one MCSE. Both intervals include .07, so modest inflation remains plausible. The .10 reference screens for gross inflation. These are one-sided screens with marginal intervals and no pooling.

Both laws had 100/100 two-sided planted rejections, all in the predicted direction, positive for PJ1 and negative for LJ1. In each law the signed rate was 1 (exact 99% interval [.94840, 1]) and the wrong-sign rate 0/100 ([0, .05160]). The plug-in MCSE is zero at both boundaries. The intervals show the remaining uncertainty. The controls restore 200 observed doses or 300 whole trajectories per draw. They demonstrate sensitivity to those specific assignment errors. They share the original fit, folds and seed with the clean call and count regardless of its verdict.

## Warnings and limits

| Category | Original | Clean public summaries | Clean refit warnings | Planted public summaries | Planted refit warnings |
| --- | ---: | ---: | ---: | ---: | ---: |
| PJ1 PositivityWarning | 633 | 1,250 | 12,517 | 100 | 1,008 |
| LJ1 SparseInfluenceWarning | 91 | 137 | 164 | 11 | 14 |

Public summaries repeat underlying warnings. Keep the columns separate. [PJ1 index 0](../runs/G-band-primary/PJ1/rmain-gband-primary-p0/main/pj1/00000.json.gz) summarizes 12 clean refit warnings about extrapolation above the observed maximum. The declared band can extend beyond that sample maximum. [LJ1 index 4](../runs/G-band-primary/LJ1/rmain-gband-primary-l0/main/lj1/00004.json.gz) warns that few rows drive the original influence curve and the Wald interval may under-cover. [Index 11](../runs/G-band-primary/LJ1/rmain-gband-primary-l0/main/lj1/00011.json.gz) has two refit warnings on each of the clean and planted calls. These cautions matter for the estimates. Neither changes eligibility or supplies a reason to discard trials. The placebo t reading uses variation across refit estimates. This study does not measure Wald coverage.

Evidence concerns five-fold classifier fits at n = 2,000 on the specified point and three-node panel laws. Under fresh population positions, the point conditional outcome mean depends only on covariates and the symmetric panel residual gives mean one half. The procedure moves positions within recipients' bands, retaining dose dependence on covariates. Empirical donor reuse and five-neighbor selection enter the measured rates. No exact finite-sample t law follows. These results cannot certify causal effects, exclude confounding, establish learner rates or cover different histories, learners or density estimation. Retain the [separate scope and wording findings](../G-band-fixed-results.md) EFA-079 through EFA-082, including the [excluded density decision](G-density-refute.md).
