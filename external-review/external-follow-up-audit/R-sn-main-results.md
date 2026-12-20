# X165 · Five-fold SNMM with correctly specified nuisance models

**Extend [EFA-048](../external-follow-up-audit-findings.md#efa-048-two-supported-snmm-intervals-undercover-when-a-rare-cell-just-clears-the-information-floor), S1.** At n=2,000, the supported 95% pointwise intervals covered **14,922/15,995 (93.29%)** for the first blip and **14,908/15,995 (93.20%)** for the second blip's A1 modifier. Both signal directly under the [prospective rule](R-sn-correct.md). No further sample is triggered. Under this extreme law the estimated chance of getting an interval at all is **0.06823%**. Each issued estimate carried a learner-rate caveat. No fit emitted a Python warning.

This is the stronger witness for the finding because all population nuisance means belong to the fitted GLM classes. The evidence concerns **finite-sample coverage among issued fits**. Its scope is one law, split procedure, sample size and coding. It leaves the asymptotic theory, the cause of the shortfall and performance at scale unresolved. A [fresh review](reviews/SN-glm-refute.md) corroborated this interpretation. The [independent GCP recount](runs/R-sn-main/recount.jsonl) matched the full inventory and both primary decisions.

## Decision and observed precision

The [reader](runs/R-sn-main/read.jsonl#L30-L42) counted inclusive hits against unrounded public endpoints. Parentheses give Monte Carlo standard errors. Exact central 95% binomial limits describe uncertainty in the coverage estimate.

| Primary target | Truth | Hits / issued | Coverage (MCSE) | Exact limits |
| --- | ---: | ---: | ---: | ---: |
| `blip[A1:1:intercept]` | 2 | 14,922 / 15,995 | .93291654 (.00197805) | [.92893, .93675] |
| `blip[A2:1:A1]` | .7 | 14,908 / 15,995 | .93204126 (.00198998) | [.92803, .93589] |

At m=15,995 the greatest h with P(Bin(m,.95)≤h)≤.0002 is 15,095. The review band h±27 spans 15,068 through 15,122 inclusive. Both counts fall below it. The family bound is .0008 for two targets with at most two looks each. Their errors can be dependent. The [terminal record](runs/R-sn-main/read.jsonl#L42) has no shortfalls, control failures, holds or fourfold request.

| Target | Bias (MCSE) | SD | Mean SE | Mean SE / SD (bootstrap SD) | 99% bootstrap limits for ratio | Bias / SD | RMSE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | −.001738 (.003279) | .414653 | .361269 | .87126 (.00531) | [.85769, .88528] | −.00419 | .41464 |
| A2×A1 | .000887 (.003272) | .413821 | .360775 | .87181 (.00534) | [.85798, .88585] | .00214 | .41381 |

The points show little signed bias. Mean reported SE was about 13% below the across-fit SD. The [interval calculation][interval] also uses effective degrees of freedom and skew-t adjustment. A mean SE ratio alone cannot establish undercoverage or identify a variance implementation error. The direct hit counts measure the shortfall after interval adjustment.

## Identification, selection and flow

The [generator](probes/R/sn_correct.py#L196-L221) draws binary W with probability .5. Write A=A1, B=A2, p=.25+.5W, g=.5+(r−.5)A. A and B use independent treatment innovations with probabilities p and g. With independent standard normal U,V, L2=W+A+U and Y=W+L2+A+(.5+.7A)B+V. Set d=.0005141505829491666 and r=1−2d for the rare law, r=.5 for the independent dense control.

Substitution gives Y(a,b)=2W+U+V+2a+.5b+.7ab. The first blip takes future treatment at reference zero. The second intercept is .5 and the all-one versus all-zero contrast is 3.2. These fixed-noise truths survive sample selection. The [fitted regressions][regressions] have the following population means.

* At W, regress Y, A, B and AB on W. Their means are 2W+2p+.25(1−p)+1.2rp, p, .5(1−p)+rp and rp. Binary W saturates each link. AB has its own logit regression.
* At W,L2,A, the mean of Y is W+L2+A+.25+(1.2r−.25)A. The logit of g is A logit(r). The product mean uses A times the same B prediction.

These are mean specifications in the original iid population. A Gaussian GLM here needs a linear mean. For fixed r both levels have positive probability and the population information is nonsingular. In a selected sample with six rare observations, even a correct class can yield imprecise nuisance fits, particularly on training complements. The [rate assumptions][rates] concern convergence. This experiment neither verifies the rates in finite samples nor tests a sequence as n increases.

Let K count (A,B)=(1,0). The [information floor][floor] requires uv/(u+v)≥5 in each binary stratum. This quantity is strictly below either positive count, and missing levels refuse. Any issued joint fit therefore has K≥6. The sampler draws Bin(2000,d) conditional on K≥6, draws independent states within hits and misses, permutes and adds U,V. This samples the conditional product law before splitting or fitting. For each target issuance I implies P(cover | I,K≥6)=P(cover | I). Only issuance needs scaling by T=P(K≥6)=.0006824922756304419.

The [inventory and sampler checks](runs/R-sn-main/read.jsonl#L2-L7) show 13,670, 2,018, 280, 30 and 2 attempts at K=6 through 10 respectively. All three exact two-sided screens passed at .001. Each corresponding stuck sampler mutation failed as intended.

| Screen | Observed | Rate (MCSE) | p |
| --- | ---: | ---: | ---: |
| K=6 | 13,670 / 16,000 | .854375 (.002789) | .46379 |
| All rare rows in one fold | 5 / 16,000 | .0003125 (.00013973) | .63254 |
| W=1 among hits | 74,195 / 98,676 | .751905 (.001375) | .16806 |

All five clumped draws had K=6 and produced the expected [training-fold][split] `DataError`. The inventory lists seeds and fold messages. They count in the flow and bootstrap. No draw was replaced. Each target issued on 15,995/16,000 conditional attempts, .9996875 (.00013973), exact limits [.99927088, .99989852]. Multiplying by T gives **.000682279** (.0000000954), scaled limits [.000681995, .000682423]. Every dense attempt issued. Across both laws there were zero crashes, experimental or withheld results, or other refusals. All returns supplied supported `influence_curve` intervals on the `skew_t` scale. The quiet, issued, supported and diagnostic subsets coincide among returns. There is no warned stratum to estimate.

## Descriptive controls and sensitivity

Each cell gives hits, coverage and MCSE on the row denominator. Only the two bold entries govern the decision. [Full records](runs/R-sn-main/read.jsonl#L17-L41) give exact limits, bootstrap SDs and 99% limits, paired changes and subgroup results.

| Sample | m | A1 | A2×A1 | A2 intercept | a−n |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rare issued | 15,995 | **14922 .93292 (.00198)** | **14908 .93204 (.00199)** | 15186 .94942 (.00173) | 15103 .94423 (.00181) |
| K=6 | 13,665 | 12732 .93172 (.00216) | 12715 .93048 (.00218) | 12980 .94987 (.00187) | 12903 .94424 (.00196) |
| K>6 | 2,330 | 2190 .93991 (.00492) | 2193 .94120 (.00487) | 2206 .94678 (.00465) | 2200 .94421 (.00475) |
| Dense iid | 2,000 | 1894 .94700 (.00501) | 1902 .95100 (.00483) | 1877 .93850 (.00537) | 1904 .95200 (.00478) |

The dense primaries were closer to nominal. The dense second intercept and rare regimen contrast were below .95 descriptively. No subgroup or secondary test was authorized. These comparisons cannot establish equivalence, isolate a threshold or clear every other interval.

The [reader](probes/R/sn_main_read.py) used 10,000 whole-attempt bootstrap draws per law, shared across targets with masks reapplied. Halving endpoint distances removed .23345 (.00334) and .23007 (.00333) of coverage on the two primaries, leaving 11,188 and 11,228 hits. Half-SE ratio upper 99% limits were .44264 and .44292. Adding half the original subset SD gave standardized bias 99% limits [.4747, .5174] and [.4811, .5240], increasing RMSE by .04817 and .04924. All required mutations were detected.

A first-order explanation for the paired pattern follows from the [population score][score]. The residual covariances of A with B and AB given W are (r−.5)p(1−p) and rp(1−p). Dividing by the first residual variance gives propagation of second-intercept and modifier errors into the first blip as −(r−.5)Δβ₀−rΔβ₁. The regimen adds both coefficients back, leaving multiplier 1−r on the modifier error. This explains why weak second-stage information can affect A1 strongly while partly cancelling in the regimen. It does not establish the origin of interval error.

## Relation to the other evidence and recommendation

On [historical r04b](R-long-X165-results.md) the original 200 now refuse. The separate fresh confirmation gave **14,970/15,997** and **14,997/15,997**, both at or below its cutoff 15,097. That law has continuous W and logit(g)=.5L2+6.4A, inducing nonlinear outcome means. The present law shares its rare mass, blips and fitting workflow while changing both histories and assignment. It has its own prospective family, seeds and decision. No results are pooled. Functional misspecification is unnecessary for this failure pattern. Changes between laws cannot quantify its contribution to r04b.

The candidate's [five-fold evidence][few] reports coverage around .934–.954 and the [registered tolerance][band] is [.92,.98]. Its [r04 design][grid] uses the other rare level. A shortfall against .95 under this design is compatible with that prior verdict. The [public limits][limits] caution about weak information. The [G42.two_nodes label][row] includes the [rate reminder][reason] directing users to `result.assess()`. The [diagnostics guide][diagnostics] also points to structural diagnostics. The [positivity warning][warn] checks a fitted residual ratio below .01, a distinct rule from the cell count. Passing that rule does not ensure calibrated precision. The study counted fit warnings and did not test the separate assessment workflow.

**Report disposition.** Retain one EFA-048 S1 for supported near-floor precision, distinct from the identification bypass. Avoid high-stakes reliance on nominal precision in this setting. Surface the limiting cell and effective information with any affected earlier blips, and qualify or withhold nominal support near the floor pending independent calibration in both rare directions. These data do not select a replacement cutoff. Scope remains five folds, one split, n=2,000, complete data and the declared binary coding.

## Audit trail

[Declaration](R-sn-correct.md) · [excluded pilot and power](R-sn-pilot-results.md) · [mechanical brief](briefs/R-sn-main.md) · [fit and capture](probes/R/sn_main.py#L35-L78) · [collection](runs/R-sn-main/main/) · [logs](runs/R-sn-main/logs/rmain-x165-glm-a/) · [reader output](runs/R-sn-main/read.jsonl).

* [Library pin][pin] `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. [Worker environment](runs/wave-rmain-x165-glm-a.txt) and [reader environment](runs/wave-long-sn-read.txt) on separate private Debian 12 x86_64 GCP VMs, eight vCPUs each. Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, six thread limits at one.
* REV `cfe7b784d25767c2b1d0fadeb103c307d7453608`, DEPOSIT `8930989cf6dc1cdca012b52daedde753d970ce64`, readout `f520f184bff08cfcb7f12914fdc068520dfb40e5`. The brief records both exact commands. Data, fit and bootstrap seed bases are 73165000, 74165000, 75165000 for rare and 73265000, 74265000, 75265000 for dense. Add the zero-based attempt index to the first two only.
* Worker began 21:56 PT. Twelve commands reconciled 360 verified chunks of 50 attempts with all 22 backups checked. Dense fit took 67 s and the four rare blocks about 118, 120, 120 and 119 s, with 1–6 s between commands. Peak group memory was 2,402,372 KiB. [Reader time](runs/R-sn-main/read.time) was 13.93 s at 331,576 KiB peak, [status zero](runs/R-sn-main/read.status), 42 stdout records and empty stderr.

[pin]: https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
[regressions]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/structural.py#L517-L610
[score]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/structural.py#L655-L696
[interval]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/inference/influence.py#L2081-L2094
[floor]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/structural.py#L3032-L3109
[split]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/structural.py#L3363-L3392
[rates]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L221-L226
[few]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L302-L325
[band]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/snmm_few_folds.py#L100-L107
[grid]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/snmm_cell_floor.py#L477-L510
[limits]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L338-L371
[row]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L6906-L6914
[reason]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L1550-L1555
[diagnostics]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L562-L570
[warn]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/structural.py#L3444-L3486
