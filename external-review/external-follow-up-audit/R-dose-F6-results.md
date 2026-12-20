# X158-F6 · pointwise dose intervals at the edge of the dose range

## Which comparisons speak to the current label

The two **fresh contrast** comparisons measure the coverage of individual 95% intervals for smoothed means at n = 2,000. The same 16,000 simulated samples supply both readings. Coverage was 94.006% at dose 0.25, bandwidth 0.5, and 93.281% at dose 0.1, bandwidth 1. Both were issued and supported every time. All 16,000 fits warned about four different points. Only indices 0, 5, 6 and 11 failed the floor. Neither target had a clipped row. Every target node Kish effective size was in [60, 80). See [the recount](runs/R-dose/recount.jsonl#L25-L28).

The [design](briefs/R-dose-main.md) fixed one 16,000-attempt follow-up if supported coverage was below .95 with upper exact 99% endpoint in [.948, .952]. Confirmation then governs. A final alarm requires at least 500 supported issued intervals, upper endpoint below .948 and a positive control. After shrinking both endpoint distances to one quarter, coverage must fall by at least .05 and its upper endpoint fall below .948. We kept all 15 main comparisons and the four triggered reassessments. These are pointwise screens. We make no simultaneous error claim and do not use the remaining points of the confirmation grids to retest any result. The historical seeds selected in earlier work provide replay evidence only.

## All declared results

Index is zero-based. The denominator counts supported issued intervals. Each pair of misses counts upper endpoints **below** the truth first and lower endpoints **above** it second. Short and one-step are hit counts on those same eligible samples. The first is the control, the second a paired diagnostic. The uncertainty columns use binomial plug-in Monte Carlo standard errors and two-sided 99% Clopper–Pearson intervals. Insufficient cells retain their counts and have no coverage verdict.

| Stage, cell, index | Dose, h | Draws | Hits / eligible | Coverage | MCSE | 99% limits | Misses | Short | One-step | Screen |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- |
| [main a2, 1](runs/R-dose/recount.jsonl#L3) | 3.5, 0.8 | 4,000 | 3,789/3,998 | 0.94772 | 0.00352 | [0.93798, 0.95638] | 165 / 44 | 1,506 | 3,793 | No alarm |
| [main a2, 2](runs/R-dose/recount.jsonl#L4) | 4, 0.8 | 4,000 | 0 eligible | — | — | — | — | — | — | Insufficient |
| [main a2, 5](runs/R-dose/recount.jsonl#L5) | 3.5, 1.2 | 4,000 | 3,741/3,980 | 0.93995 | 0.00377 | [0.92959, 0.94924] | 194 / 45 | 1,421 | 3,745 | Confirm once |
| [main a2, 6](runs/R-dose/recount.jsonl#L6) | 4, 1.2 | 4,000 | 0 eligible | — | — | — | — | — | — | Insufficient |
| [main a4, 1](runs/R-dose/recount.jsonl#L8) | 3.5, 0.8 | 4,000 | 3,780/3,999 | 0.94524 | 0.00360 | [0.93530, 0.95409] | 152 / 67 | 1,388 | 3,783 | No alarm |
| [main a4, 2](runs/R-dose/recount.jsonl#L9) | 4, 0.8 | 4,000 | 3,037/3,266 | 0.92988 | 0.00447 | [0.91758, 0.94091] | 202 / 27 | 1,105 | 3,051 | Alarm |
| [main a4, 5](runs/R-dose/recount.jsonl#L10) | 3.5, 1.2 | 4,000 | 3,761/3,998 | 0.94072 | 0.00373 | [0.93044, 0.94994] | 180 / 57 | 1,382 | 3,767 | Confirm once |
| [main a4, 6](runs/R-dose/recount.jsonl#L11) | 4, 1.2 | 4,000 | 2,212/2,392 | 0.92475 | 0.00539 | [0.90978, 0.93799] | 158 / 22 | 807 | 2,226 | Alarm |
| [main contrast, 7](runs/R-dose/recount.jsonl#L13) | 0.25, 0.5 | 4,000 | 3,768/4,000 | 0.94200 | 0.00370 | [0.93182, 0.95111] | 158 / 74 | 1,522 | 3,808 | Confirm once |
| [main contrast, 10](runs/R-dose/recount.jsonl#L14) | 4.75, 0.5 | 4,000 | 3,750/4,000 | 0.93750 | 0.00383 | [0.92698, 0.94696] | 189 / 61 | 1,446 | 3,771 | Alarm |
| [main contrast, 12](runs/R-dose/recount.jsonl#L15) | 0.1, 1 | 4,000 | 3,762/4,000 | 0.94050 | 0.00374 | [0.93020, 0.94973] | 169 / 69 | 1,499 | 3,811 | Confirm once |
| [main milder, 1](runs/R-dose/recount.jsonl#L17) | 3.5, 0.8 | 4,000 | 3,775/4,000 | 0.94375 | 0.00364 | [0.93370, 0.95273] | 157 / 68 | 1,461 | 3,785 | No alarm |
| [main milder, 2](runs/R-dose/recount.jsonl#L18) | 4, 0.8 | 4,000 | 2,016/2,144 | 0.94030 | 0.00512 | [0.92588, 0.95272] | 108 / 20 | 786 | 2,026 | No alarm |
| [main milder, 5](runs/R-dose/recount.jsonl#L19) | 3.5, 1.2 | 4,000 | 3,786/4,000 | 0.94650 | 0.00356 | [0.93667, 0.95525] | 166 / 48 | 1,471 | 3,790 | No alarm |
| [main milder, 6](runs/R-dose/recount.jsonl#L20) | 4, 1.2 | 4,000 | 381/412 | 0.92476 | 0.01300 | [0.88493, 0.95437] | 23 / 8 | 145 | 385 | Insufficient |
| [confirm a2, 5](runs/R-dose/recount.jsonl#L22) | 3.5, 1.2 | 16,000 | 15,013/15,933 | 0.94226 | 0.00185 | [0.93733, 0.94692] | 725 / 195 | 5,797 | 15,028 | Alarm |
| [confirm a4, 5](runs/R-dose/recount.jsonl#L24) | 3.5, 1.2 | 16,000 | 15,047/15,984 | 0.94138 | 0.00186 | [0.93643, 0.94606] | 739 / 198 | 5,835 | 15,058 | Alarm |
| [confirm contrast, 7](runs/R-dose/recount.jsonl#L26) | 0.25, 0.5 | 16,000 | 15,041/16,000 | 0.94006 | 0.00188 | [0.93507, 0.94480] | 622 / 337 | 5,921 | 15,222 | Alarm |
| [confirm contrast, 12](runs/R-dose/recount.jsonl#L27) | 0.1, 1 | 16,000 | 14,925/16,000 | 0.93281 | 0.00198 | [0.92755, 0.93781] | 743 / 332 | 5,819 | 15,195 | Alarm |

For the older A1 screen alone, requiring 3,000 eligible on main, indices 1 and 5 on a2 and a4 were at or above .93. Index 2 on a4 was between .92 and .93. The other three were insufficient. These bins have no role in the new alarm rule. The a2 and a4 names refer to samples of size 2,000 and 4,000. Both confirmations were at dose 3.5.

### Paired diagnostics on eligible points

Monte Carlo standard errors appear in parentheses. The flag tests absolute mean error against 3.5 Monte Carlo standard errors when at least 500 intervals qualify. The paired gain subtracts the TMLE hit indicator from the one-step indicator before computing its mean and Monte Carlo error. The historical .05 gap and .93 one-step benchmarks do not determine the alarm. Zero-eligible points have no paired reading.

| Stage, cell, index | Bias | Bias flag | One-step coverage | Paired gain |
| --- | ---: | --- | ---: | ---: |
| main a2, 1 | -0.000044 (0.000396) | False | 0.94872 (0.00349) | +0.00100 (0.00150) |
| main a2, 5 | -0.000022 (0.000361) | False | 0.94095 (0.00374) | +0.00101 (0.00142) |
| main a4, 1 | -0.000198 (0.000290) | False | 0.94599 (0.00357) | +0.00075 (0.00130) |
| main a4, 2 | -0.000021 (0.000522) | False | 0.93417 (0.00434) | +0.00429 (0.00203) |
| main a4, 5 | -0.000139 (0.000266) | False | 0.94222 (0.00369) | +0.00150 (0.00117) |
| main a4, 6 | -0.000371 (0.000605) | False | 0.93060 (0.00520) | +0.00585 (0.00244) |
| main contrast, 7 | 0.001047 (0.000815) | False | 0.95200 (0.00338) | +0.01000 (0.00259) |
| main contrast, 10 | -0.000179 (0.000755) | False | 0.94275 (0.00367) | +0.00525 (0.00244) |
| main contrast, 12 | 0.001577 (0.001068) | False | 0.95275 (0.00335) | +0.01225 (0.00258) |
| main milder, 1 | 0.000053 (0.000374) | False | 0.94625 (0.00357) | +0.00250 (0.00158) |
| main milder, 2 | 0.001618 (0.000817) | False | 0.94496 (0.00493) | +0.00466 (0.00228) |
| main milder, 5 | 0.000206 (0.000341) | False | 0.94750 (0.00353) | +0.00100 (0.00141) |
| main milder, 6 | 0.004944 (0.001960) | Insufficient | 0.93447 (0.01219) | +0.00971 (0.00686) |
| confirm a2, 5 | 0.000172 (0.000181) | False | 0.94320 (0.00183) | +0.00094 (0.00082) |
| confirm a4, 5 | -0.000027 (0.000130) | False | 0.94207 (0.00185) | +0.00069 (0.00067) |
| confirm contrast, 7 | -0.000539 (0.000412) | False | 0.95137 (0.00170) | +0.01131 (0.00136) |
| confirm contrast, 12 | -0.000851 (0.000539) | False | 0.94969 (0.00173) | +0.01688 (0.00148) |

## Identification and target

The [contrast law](briefs/R-dose-main.md#inputs-and-independent-truths) uses three independent standard normals. Conditional dose is normal with SD 1.5 and mean bounded between 1.4 and 3.6 by two hyperbolic tangents. On [0,5] the density therefore has lower bound φ(3.6/1.5)/1.5, where φ denotes the standard normal density. Binary outcome log odds are −0.3 + 0.9 sin(1.1(A−1.5)) + (0.8 + 0.1 A)(0.7 W1−0.5 W3). The contrast uses the registered binary law at a different sample size with different learners and a different grid. By contrast, the means on a2, a4 and milder include an unbounded normal term. Those designs lack the uniform lower bound. Their results do not establish a failure under that identification condition.

We integrated the binary response over the normal outcome index with variance .74. The target then integrates this mean against the boundary-adjusted local linear Epanechnikov weight on the declared interval. It is distinct from the unsmoothed response at the centre. [Original quadrature](probes/R/dose.py) used orders 160 and 80, with no library kernel. The [independent recount](probes/R/dose_recount.py) agreed to within 9 × 10⁻¹⁵ on the contrast grid. At the two fresh targets the truths were .25808413 and .24637436, the mean errors −.000539 and −.000851 (MCSE .000412 and .000539). The alternative one-step calculation gained .01131 and .01688 coverage (paired MCSE .00136 and .00148). This comparison alone identifies neither the mechanism nor a remedy.

## Frozen reproduction

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The [worker](briefs/R-dose-worker.md) took the A1 oracle outcome and near-oracle binned density learners, default five-fold DoseResponseTMLE, logistic fluctuation, floor 60 and pointwise intervals. Data and fit seeds increase by one from the [sealed starts](briefs/R-dose-recount.md#reconciliation-rules). Main begins at 20,000, 40,000, 60,000 and 8,170,000 in table order. Confirmations begin at 8,200,000, 8,220,000 and 8,240,000. The following are the recorded assignments, each on its own worker. Completed draws remain immutable.

```bash
REV=9cd9868c5b4e270359dd25323c74a84317434d9c
bash briefs/short.sh rmain-dose-main-a "$REV" 17500 84 a2 a4 contrast milder
bash briefs/short.sh rmain-dose-confirm-a2-a "$REV" 13900 84 targets=5 a2
bash briefs/short.sh rmain-dose-confirm-a4-a "$REV" 24700 84 targets=5 a4
bash briefs/short.sh rmain-dose-confirm-contrast-a "$REV" 13900 84 targets=7,12 contrast
```

[Sealed preflight](reviews/X158-seal-review.md) cleared a separate read-only assignment, `bash briefs/short.sh dose-recount 9abc6a760f86144b096f6cb4e98fab2e972b76de`. All 8,400 distinct checkpoint hashes, 64,000 attempts and 19 primary decisions reconciled. The [completion record](runs/R-dose/recount.jsonl#L28) binds the ordered ledger. This run took 22.82 s and peaked at 506,928 KiB. No interrupted sample was replaced.

## Disposition

**R-115 / EFA-107, confirmed S1.** The [independent public replay](reviews/X158-witness-results.md) recovered all 204 pairs, including both endpoints, on 18 inputs selected by position. All three planted changes were detected. The [independent challenge](reviews/X158-final-challenge.md) distinguishes the extent of prior disclosure from the caution that reaches the point itself. The earlier acceptance study already saw .935 coverage on a wider grid at dose .1, bandwidth 1. The new reading agrees with that evidence. We found no deterioration or basis for overturning the registered verdict. The issue is the supported point's remaining undercoverage and missing qualification. No separate bounded dose-4 exercise or further confirmation is needed for that claim.
