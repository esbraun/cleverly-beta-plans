# R · Archived complements, worker 130

**No new finding proposed.** The binary SNMM returned the intended identification error. A separate fold restriction blocked both comparison fits. Both historical negative-control examples now refuse, and the stratum benchmarks match an independent short fit.

## Evidence

Reviewed deposit `373c746d69d` against the [frozen brief and original blob map](briefs/R-complements.md). The [environment](runs/wave-rcomp-a.txt) pins library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, cleverly 0.2.11, Debian 12 x86_64, eight CPUs, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and scikit-learn 1.9.1. All six native thread limits were one. From the audit directory the recorded assignment was

```bash
bash briefs/short.sh rcomp-a d5632673c2085290beda8a86395aacc6a66c12ba all
```

The coordinator verified five transfers. All four [dispatched tasks](probes/R/complements/run.sh) returned zero with begin and end markers and empty stderr. The transcripts capture library exceptions as observations. These are fixed inputs with no sampling, coverage or speed claim.

| Transcript | Wall s / cap s | GNU max RSS KiB | Historical mapping |
|---|---:|---:|---|
| [binary](runs/R-complements/binary.jsonl) | 5.57 / 180 | 295828 | X165-F1 p03c, targeted refusal observed, restored control blocked |
| [point](runs/R-complements/point.jsonl) | 5.69 / 240 | 301444 | X172-F10 p14, both fit modes and planted controls |
| [strata](runs/R-complements/strata.jsonl) | 5.85 / 240 | 354052 | X175-F1 p07, both strata and marginal comparison |
| [offers](runs/R-complements/offers.jsonl) | 7.65 / 660 | 407872 | X172-F10 sequential offers, historical control and planted variant |

## X165-F1 · Identification and the separate fold requirement

The [binary probe](probes/R/complements/binary.py) uses 600 rows, seed 0, logistic learners and a single two-fold split. Setting A2 to one wherever A1 is one leaves zero rows with A1=1 and A2=0. With W1 at both nodes and A1 also in the second blip, the observed `DataError` names A2, the missing level 0 on rows with nonzero A1 and the unidentified feature coefficients. This directly addresses the [historical positivity failure](../library-audit-2026-12-06/findings/X165-F1.md) in this coding.

With only W1 in the blips, the restricted panel reached a `MethodConfigurationError`. Restoring the original A2 values restored 67 rows in the missing cell, and the A1-inclusive request reached the same configuration error. Both hit the [structural cross-fitting rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L279-L315) requiring at least five realized folds for a single cross-fitted split or at least eleven combined splits with few folds. All three warning lists were empty. No coefficient, fitted status or successful restored comparison was obtained. The specific refusal is observable, but acceptance under restored variation remains inconclusive. Keep the [Gaussian and recoded evidence](R-continuation.md) separate. This does not resolve EFA-016 or exercise the three-level p08 case.

## X172-F10 · Default-kind negative controls

The [original](../library-audit-2026-12-06/findings/X172-F10.md) returned a misleading Wald reading for outcomes determined by adjustment columns. In the [point probe](probes/R/complements/point.py), n=2,000, data seed 4, fit seed 1 and refutation seed 0, the in-sample and cross-fitted requests both raised `CapabilityError` for W1 by name, for 2W1−W3 because cross-fitted residual variance was 3.9e−31 of total variance against a 1e−8 floor, and for a constant because it was constant on analysis rows. None returned a Wald test. Only the cross-fitted fit specified outcome bounds. The constant exercises the X172-F6b mechanism on p14 data, leaving the original p04 input outside this assignment.

The [offers probe](probes/R/complements/offers.py) used seed 1000, 57,154 records for 20,000 customers, logged treatment probabilities, five plans, no cross-fitting, fit seed 42 and refutation seed 0. All four contrasts against none were present. The first-week discount group contained 6,679 customers, so both groups were represented. The discount-versus-none request refused tenure explicitly as an adjustment column.

| Positive control | Original estimate | Refitted control contrast | Displayed statistic |
|---|---:|---:|---:|
| Point in sample | 1.004532 | 1.990980 | 8.026859 |
| Point cross-fitted | 1.004185 | 1.990866 | 8.026859 |
| Offers discount vs none | −0.087784 | 1.993726 | 8.026859 |

Each planted input added twice the relevant treatment indicator and independent standard normal noise to the adjusted column, seed 172 for point and 173 for offers. All contrasts were near the planted +2, with finite statistics. The common statistic is consistent with the [documented inverse-normal ceiling](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/inference/influence.py#L600-L605) on the [refit's own test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/refute.py#L7440-L7451). The frame's printed 0.0 does not establish an exact zero p-value. Each summary printed less than 0.0001, descriptive L0, no pass or fail. The planted outcomes intentionally depend on treatment. They demonstrate a working contrast channel only. [EFA-012](G.md) concerns a different treatment alias and explanation.

## X175-F1 · Benchmark selection after refitting

The [strata probe](probes/R/complements/strata.py) used the archived n=1,000 guide data with data, fit and benchmark seed 1, S indicating W3 > 0 and W1 as benchmark. The [old failure](../library-audit-2026-12-06/findings/X175-F1.md) lost the stratum key on refit. Each returned key now matched the request. All three vectors matched the separate study omitting W1 at relative tolerance 1e−11 and absolute tolerance 1e−12.

| Selected key | Short ψ | Short ν² | Short σ² | Marginal ψ minus selected ψ |
|---|---:|---:|---:|---:|
| ate | 1.69838738 | 4.04875889 | 1.96546738 | 0 |
| ate[S=1] | 1.82919889 | 8.69152984 | 0.89605413 | −0.13081151 |
| ate[S=0] | 1.58469139 | 7.57946669 | 1.06941325 | +0.11369599 |

Both substitutions would fail the comparison. The capability row reported benchmark available with model refits. Separately, the omitted-confounding lower bound for S=1 returned 1.3668389541477766. For S=0 the raw gains 1.07729 and −0.00216 yielded shares 1 and 0 as [documented for clipped gains](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/omitted_variable.py#L4050-L4058). This completes p07 and the reversed stratum only. The wider p06 sweep, binary outcomes and weighted variants are outside this comparison.
