# X329: check of the [independent review](independent-review.md)

Code: cleverly-tmle `e280f2719e58`, the change since `86918701afbd`. Plan: rev 3.
Method: derivations, small fits through the public API at both commits, and trial fixes in a scratch copy. No registered study and no full suite was run. "Promoted" means `experimental` at the merge base and `supported` at this head. In every simulated fit that was compared, the estimate and standard error are equal under both rules.

| # | finding | verdict | reviewer | severity here | known before |
| --- | --- | --- | --- | --- | --- |
| 1 | the count omits the fold-by-stratum normalization | confirmed | blocker | **major** | no |
| 2 | repeated intermediate fits reuse the first draw's density | confirmed, older than the change; no such fit can read `supported` | major | **minor** | no |
| 3 | clustered promotions have no evidence on follower clusters | confirmed as an evidence gap | major | **minor** | no; the plan and its review never mention clusters |
| 4 | a stochastic regime can enter the deterministic branch | confirmed that the label flips; the new label is right | major | **nit**, text | in part: the plan says "unchanged: stochastic regimes" |
| 5 | the evidence page omits the one-sided coverage | confirmed | minor | **minor**, text | yes: the plan promised it |

**Must be fixed before the merge: 1.** Finding 3 has a two-line fix in the same function and should go with it, or the gap should be written down. Finding 5 is a promised text and is cheap. Findings 2 and 4 need not hold the merge.

## 1. The count omits the fold-by-stratum normalization

**Confirmed. Major.** `_arm_leverage.py`, `composition_count`; `tmle.py`, `_composition_labelled`.

**The reviewer's example runs.** I fixed the fold assignment to theirs (stratum rows 4, 20, 20, 20, 20) and fitted `TMLE(learned_rule=LearnedRule(), n_folds=5, cv_evaluation=True)` with `strata=` and a constant propensity. The fit matches row T41.binary.

| code | count of `ey_learned_rule[learned rule][S=1]` | label |
| --- | ---: | --- |
| merge base | 4.0 | `experimental`, `sparse_arm_plugin` |
| this head | 42.0 | `supported` |
| with the fold-by-stratum weights | 6.28 | `experimental` |

**The derivation is right.** The stratum estimate is the plain average of the fold plug-ins, so a follower in fold v has the weight w / (g W_vs), with W_vs the stratum's mass in the fold. `fold_evaluated_stratum_weights` states this. The count reads w / g. A stacked report has no such factor, and the count is right there.

**The flaw is older; the promotion is new.** The old arm count, `arm_counts` and `regime_counts` read `data.weights` too. So the old rule passed some of these fits as well. But a small arm count labelled many of them, and the change removes that.

**It is common in small strata.** The library's default split is not stratified by arm or by stratum (`stratify_folds="none"`). I drew 1,500 splits a design. In these draws the rule treats 5% of the stratum.

| n, stratum share, folds | fits not refused | largest over smallest fold, median (95th percentile) | count after over before normalization, median (5th percentile) | arm count under 20, block at least 20, normalized under 20 |
| --- | ---: | ---: | ---: | ---: |
| 200, .20, 5 | .87 | 2.0 (4.0) | .79 (.40) | .167 |
| 300, .20, 5 | .98 | 1.8 (3.0) | .85 (.55) | .197 |
| 400, .20, 5 | 1.00 | 1.7 (2.6) | .88 (.62) | .037 |
| 600, .20, 5 | 1.00 | 1.5 (2.1) | .92 (.75) | 0 |
| 1,000, .20, 5 | 1.00 | 1.4 (1.8) | .95 (.84) | 0 |
| 1,000, .08, 5 | 1.00 | 1.8 (2.8) | .86 (.56) | .061 |
| 1,000, .05, 5 | .94 | 2.0 (3.8) | .79 (.44) | .307 |
| 300, .20, 10 | .40 | 3.0 (5.0) | .68 (.35) | .409 |
| 1,000, .08, 10 | .71 | 2.8 (5.3) | .69 (.35) | .220 |

So the risk sits in strata of about 40 to 100 rows. The study of T41 has n = 1,000, 5 folds and a smallest share of .2, where it does not occur. But the support key holds neither n nor the stratum size, so the small fits match the row.

Without strata the fold masses differ only through the observation weights. With lognormal weights of log-scale SD .5 the ratio is .96 to 1.13 (5th to 95th percentile, n = 300, 5 folds). With SD 1 it is .88 to 2.38 (n = 300, 10 folds).

**Real fits, with the harness of the `learned-rule-strata` study at small n.** Plus or minus is one Monte Carlo standard error.

| law and size | stratum estimates | promoted | promoted with a normalized count under 20 | already `supported` before, normalized count under 20 |
| --- | ---: | ---: | ---: | ---: |
| `binary_steep`, n = 300 | 7,611 | 1,614 | 0 | 341 |
| `binary_weak`, n = 240 | 6,843 | 4,362 | 483 | 188 |

| group | estimates | coverage | SE/SD |
| --- | ---: | ---: | ---: |
| `binary_weak`, promoted, normalized under 20 | 483 | .928 ± .012 | .964 ± .032 |
| `binary_weak`, promoted, normalized at least 20 | 3,879 | .946 ± .004 | .982 ± .011 |
| `binary_weak`, still labelled | 1,229 | .931 ± .007 | .918 ± .020 |
| `binary_steep`, supported before, normalized under 20 | 341 | .950 ± .012 | 1.018 ± .038 |
| folds 4, 20, 20, 20, 20 of an 84-row stratum | 1,279 | .947 ± .006 | 1.011 ± .020 |
| the same stratum in equal folds | 1,499 | .967 ± .005 | 1.037 ± .018 |

In the smallest stratum of `binary_weak`, 19% of the fits are promoted in this wrong way. The limits of row T41.binary already record that this law covers .915 to .939 at n = 1,000. Several estimates come from one fit, so the first group's error is slightly optimistic.

**Reading.** The support label is wrong by the library's own floor, and users with small strata reach it often. That is a major. It is not a blocker: no number is wrong, and coverage in the affected group is 1 to 2 points lower, about what the floor is meant to flag, not a collapse.

**Smallest fix.** Count a rule's value with the weights of the reported estimate, on each draw: pass `self._validation_weights(data, nuisance)` to `composition_count` for the one-block case. It already returns `data.weights` for a stacked report. It also holds under `targeting_scheme="fold"`, because the report averages the folds there too.

**Tried.** The reviewer's fit reads 6.28 and is labelled. All 4,000 S4 property draws of `learned-rule-ovb-limits` still read `supported` in every stratum and overall. So do the first 150 draws of each of S1 to S7. Of 435 directly affected unit tests, 433 pass. The two failures are the `weights` and `strata` cases of `test_a_learned_rules_value_counts_its_followers_as_a_known_rule_does`. They compute the expected count from `data.weights`, which is the flaw itself.

- The fix also labels the fits in the last column of the first real-fit table, which read `supported` before. The plan's line "never tighter on the same rows" then needs this exception.
- Parity with `regime_counts` then holds only at equal fold masses. The arm and known-regime counts keep the older omission. Record it under roadmap F44(e), not in this change.

**Test.** The 4, 20, 20, 20, 20 stratum: expect 6.28 and the label. It fails at this head, with 42 and `supported`. Correct the hand count in the two cases above.

## 2. Repeated intermediate fits reuse the first draw's density

**Confirmed. Minor.** `extra` is built from `nuisances[0]` before the loop over draws.

**Reproduced** with two draws that differ in one follower's density (.5 against .01):

| order | this head | each draw's own density |
| --- | --- | --- |
| even draw first | 193.5, 200.1: no label | 193.5, 1.16: labelled |
| uneven draw first | 1.16, 1.24: labelled | 1.16, 193.5: labelled |

So the status depends on the order of the draws.

**Older, and no effect on support.** The merge base has the same line. No registered row has an intermediate together with `repeated`. Real fits with three repeats, learned rule or known rule, fold-evaluated or stacked, read `experimental` with "No registered study covers this configuration" at both commits. Their fitted densities do differ by draw (smallest .175, .181 and .190). Only the status and its reason can be wrong.

**Smallest fix.** Compute the divisor inside the loop from `nuisance`. The same holds for `treatment_observation`. Tried: the tests of the intermediate path pass.
**Test.** The two draws above in both orders, each labelled. The first order fails at this head.

## 3. Clustered promotions have no evidence on follower clusters

**Confirmed as an evidence gap. Minor.** The reviewer's arithmetic is right: 39.21 rows, 50.25% in one cluster, 3.94 clusters. I did not build that exact state as a fit.

**No other guard demotes such a fit.** The effective-cluster check reads the whole design, which has 200 equal clusters. The rule that labels an estimate when one cluster holds more than half of an arm's variance share applies to arm means, not to compositions.

**Real fits.** 200 clusters of 10, a covariate constant within clusters, the cluster effect of the `learned-rule-compositions` study, row T37.clustered. The rule treats few clusters. "Clusters" is the count of the same weights by cluster.

| law | fits | promoted | promoted with fewer than 20 clusters | largest share of one cluster |
| --- | ---: | ---: | ---: | ---: |
| propensity near .5 | 60 | 4 | 0 | .01 |
| propensity falls to about .06 where the rule treats | 1,500 | 1,225 | 38 | .30 |
| falls to about .04 | 1,500 | 831 | 384 | .35 |

| group | coverage | SE/SD |
| --- | ---: | ---: |
| second law, all promoted | .950 ± .006 | .992 ± .020 |
| third law, promoted, fewer than 20 clusters | .914 ± .014 | .963 ± .036 |
| third law, all promoted | .930 ± .009 | .965 ± .025 |
| third law, still labelled | .942 ± .010 | 1.028 ± .030 |

**Reading.** The change does make clustered promotions, and the plan has no clustered evidence. They are harmless at usual propensities. The weak group needs a rule that treats a few clusters, and a propensity near .04 in them. Its coverage is 2.5 Monte Carlo errors below .95 and 1.6 below the group that stays labelled. No promoted fit had half its weight in one cluster. The old count also read rows, not clusters: 10 of the 131 fits supported before in the third law have fewer than 20.

**Smallest fix.** On a clustered fit take the smaller of the row count and the cluster count of the one block (`arm_variance_share` with `cluster`). I prefer it to keeping the arm count, which does not see clusters either. Tried on 1,200 fits of the third law: no promoted fit is left below 20 clusters, and 5 that were supported before are now labelled. The first 150 draws of each study cell and the clustered unit tests keep their results. The floor of 20 is not calibrated for clusters, so say that in F44(e).
**Test.** Equal clusters, followers' weight in a few of them, row count above 20 and cluster count below: labelled. The same weights spread over many clusters: not labelled.

## 4. A stochastic regime can enter the deterministic branch

**Confirmed that the label flips. Nit.** The reviewer's kind of input, a `Stochastic` comparator that is 0 or 1 on every sampled row and .5 in a gap with no sampled row, beside a learned rule at n = 1,000 (row T58.stochastic.fold_evaluated):

| | merge base | this head |
| --- | --- | --- |
| count, first sample | 4.97 by arm | 461.2 followers |
| value of the comparator | `experimental` | `supported` |
| its contrast with the learned rule | `experimental` | `experimental` |

It flips in 7 of 25 samples, exactly those with an arm count under 20.

**The new label is right.** The same rule declared as `Rule` gives the same estimate, standard error, counts and label, under T44. The influence curve reads the density at the sampled rows only, so the two fits are one computation. The count describes that computation. The whitelist in `_support.py` chooses which study covers a declaration, and it still does: the fit matches T58 and not T44. T58 covers known densities.

The input is also rare: a density that is fractional somewhere and on no sampled row. A density that is fractional on any sampled row keeps the arm count.

**Smallest fix.** Text only. In the plan and the docstring of `_own_regime`: "a stochastic regime whose density is 0 or 1 on every row of the sample is counted as the rule it equals there". A check of the declaration would give two labels to one computation.
**Test.** Optional: this comparator and the equal `Rule` get the same count and label.

## 5. The evidence page omits the one-sided coverage

**Confirmed. Minor, text only.** Plan section 3 promises "both studies' numbers and its direction" on the page. The section "Draws whose rule sends few rows to one arm" gives the .85 of this study and says that the value is overstated. It gives no number of the sibling study. Neither does the other changed page.

**The numbers are right.** From the committed draws of `ovb-limit-default-level`, S5 at z = 1, the 461 labelled draws that report a limit:

| limit | labelled draws | all 19,943 reported draws |
| --- | ---: | ---: |
| lower, default strengths | .794 | .951 |
| lower, measured strengths | .790 | .948 |
| upper, both | .996 | .948 and .942 |

The default lower limit is what a reader is most likely to use, and these draws now read `supported`. So the number belongs there.

**Smallest fix.** One sentence in that section: "In [the study of the default level], 461 such draws report a limit. Its one-sided 95% lower limit covers .79 and its upper limit .996. This too was read after the run." No test is needed.

## What to do

1. Code: count a rule's value with the reported estimate's fold weights (1), and with its clusters (3). Each needs its test. Correct the two cases of the parity test.
2. Code, optional here: each draw's own divisor (2).
3. Text: the sibling study's one-sided numbers (5), the stochastic sentence (4), the exception to "never tighter", and in F44(e) the older omission in the arm and known-regime counts.
4. No study needs a rerun. After the fix, repeat the label acceptance of S5; S4 is done.
