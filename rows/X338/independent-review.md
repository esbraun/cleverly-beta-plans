# X338 independent review of the finished change

**Verdict: the change is right. It may go on to the registered audit and the study.** Nothing goes back to the builder.

Read at cleverly-tmle `4b3b7f7f` (PR 1377) against its base `ef521ad4`, with [plan](plan.md) rev 10 and the [build report](build-report.md).
Counts: 0 blockers, 1 major, 2 minors, all repaired. The repairs in the library repository touch tests only: `92defa41`, then main merged in at `d897047f`.

## The open question

**A truncation refusal wins over the estimated-weight status.** The registry order stays as built.

`estimated_weight_plugin` is a *shown* status: it keeps the interval and says that it conditions on the weights. `precedent_status` lets any withheld status win over a shown one. If the shown one won, an estimate would keep an interval that the bound has already made unusable. The plan's list in section 3 means the refusals that already withhold. The builder is also right that no `LTMLE`, `SDR` or blip coefficient reaches this pair today.

## Findings

1. **Major, repaired: six planted faults passed the tests.** The code was right in all six places. I planted 14 faults of my own and ran the three test files closest to the change.

   | fault that passed | place |
   | --- | --- |
   | every horizon of a blip reads the first horizon's cells | `longitudinal/blip.py`, `_blip_omissions` |
   | every treatment level reads the first level's cells | the same |
   | a withheld blip coefficient takes the support of the shown status | `blip.py`, `_estimates` |
   | a withheld working-model coefficient does the same | `estimator.py`, `_msm_estimates` |
   | a replay at a new bound reads the old bound | `estimator.py`, `_refit_bound` |
   | a contrast with a withheld coefficient keeps a t reference | `inference/results.py`, `_decided` |

   Three new tests and one longer one catch all six. The largest builds a blip projection with two earlier visits, two horizons and three levels, events, weights and 30 clusters, and compares D, O, R and H with sums written from the data frame.
2. **Minor, repaired: the static tier was red.** `test_coefficient_bound.py` imports study code and had no tier (`tests/tiers.py`). It checks the library, so it runs on every interpreter.
3. **Minor, repaired: the audit had one cap and one serial worker.** At about 33 CPU-hours that is more than a day on one machine. `evidence/build/registered_audit.py` now reads its cap from `X338_CAP_HOURS`, so four groups can share the 100 hours, and `audit_checkpoint.py` saves and restores the ledger. No fit, seed or comparison changed.

## Verified, no finding

Scripts are in [review/build](review/build/). They hold my own sums and call the library only to fit.

| check | result |
| --- | --- |
| Blip after two and three earlier visits, weights with zeros, 300 clusters, with and without events, one and two folds (`multi.py`, 4 fits, 20 coefficients) | D, O, R and H agree to 1e-13 or better. No one had checked a prefix of more than one step on a real fit |
| `LTMLE` in sample and with folds, `SDR` with folds, identity and logit links, projection weights, clusters, three bounds (`ltm.py`, 108 coefficients) | R, H and the decision agree |
| A saturated working model against the plan means and contrasts of a separate fit, iterated means and hazards (`haz.py`) | R and H agree to 1e-10 for iterated means and 1e-5 for hazards, whose targeting stops at a tolerance |
| Bits against the base: plans, working models, `SDR`, repeats, hazards, blips, two bounds, with and without clusters (`bits.py`) | 88 terms: points, curves and spreads identical. 30 statuses moved, each a joint hit. Bands drop exactly the withheld terms |
| Cost on 40,000 rows, 8 plans, 10 terms (`perf.py`) | 6.8 s against 5.2 s, same memory |
| Tests at `d897047f` | static tier 12,223 passed. The four files closest to the change, 143 passed |
| Statuses, warnings, saved results, replay, inner and outer separation | read in the code, and the builder's tests cover them |
| Docs | the pages state the rule, its limits and the accepted cost. The `docs` and `docs-impact` jobs are green at `4b3b7f7f` |

The study code follows section 5 of the plan: laws, seeds, gates, counts and the reading of the ordinary stop. Its [design review](../../guide/step-prompts.md) comes after the build probes, because C4 may still change its row count.

## What is left before the merge

1. The [registered audit](audit-brief.md), about 33 CPU-hours, cap 100.
2. The build probes, C4 first, then the pilot, the design review, the declaration and the run.
3. An independent read of `92defa41`, as it is code by the reviewer.

## C4 from the build probes

2,000 fresh pairs, no failed fit (branch `claude/x338-probes`, `ff46dab4`). All 2,000 were caught.

| `never`, same draws | covers |
| --- | ---: |
| small-bound reference | 1,917 of 2,000 (.9585) |
| interval at the .12 bound, withheld by the rule | 1,679 of 2,000 (.8395) |

The reference stood at 2,215 of 2,360 (.939) before the build, three standard errors lower. I checked whether the study fits something else (`c4law.py`). It does not: the truths are equal, both routes give the same numbers to the last bit on 400 shared samples, and the two generators agree within two standard errors on every mean and on the size of the standard error. So the gap is chance, and the counts add up to 4,132 of 4,360 (.948).

**C4 keeps its 6,000 rows and its pilot of 6,000 pairs.** The pilot needs 5,613 reference hits. From the pooled counts it reaches them with a chance above .99, and still .96 at the low end of their 95% interval (.941).
