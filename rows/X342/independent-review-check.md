# X342: check of the independent review

The probes and the tried patch, against cleverly-tmle main at `45645f68`, are in [evidence-review/](evidence-review/).

The review read cleverly-tmle `2965bd42`. This check reads main at `45645f68`, which holds the merged change (PR 1330) and the later rewording of the limits of `T12` in `4a46869c`.

| finding | their rating | verdict | severity here | already known to the row | follow-up fix |
| --- | --- | --- | --- | --- | --- |
| 1. `T12` undercovers with a rare kind of cluster | blocker | partly confirmed: the undercoverage is real, but the width pair and this change do not cause it | minor | yes in general, through X238. The new page did not say it | one row of text in the page |
| 2. The wide control changes three things | major | confirmed, and stronger than stated: the low ratio needs the constant treatment model too | major | yes. It knew both differences, and dropped a true statement about the treatment model for lack of a committed reading | corrected text |
| 3. The same-number exception is not tied to its test | major | confirmed | minor | no | tests |
| 4. The scope audit accepts partial evidence | major | confirmed for the audit. Another test already fails in each case | minor | no | test |
| 5. The paired gain interval is called exact | minor | confirmed, on three pages | minor | no | text |
| 6. The sentence on joint coverage | minor | partly confirmed: the sentence is loose, on two pages | minor | no | text |

There is no blocker, so no hold is due. No label, estimate, standard error, interval or study result is wrong. Main already answers none of the six in full. The rewording in `4a46869c` names rarer outcomes, unequal clusters and 111 to 149 clusters as unmeasured, and it does not name rare kinds of cluster or the wide control. The attached patch closes all six with text and tests.

## Finding 1: a rare kind of cluster

**Reproduced without conditioning.** The probe uses the treatment draws and the fit of the study. The untreated cluster risk is 0.375 with probability 0.96 and 1 otherwise, and the treated risk is 0.5. The Monte Carlo standard error is in brackets.

| design | draws | `ey0` | `ey1` | ATE | log RR | log OR | SE ratio of `ey0`, ATE | supported |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `j40`, 2 covariates | 4,000 | 0.827 (0.006) | 0.950 (0.003) | 0.890 (0.005) | 0.870 (0.005) | 0.887 (0.005) | 0.938, 0.952 | 100% |
| `j40`, 1 covariate | 4,000 | 0.822 (0.006) | 0.954 (0.003) | 0.875 (0.005) | 0.854 (0.006) | 0.870 (0.005) | 0.922, 0.938 | 100% |
| `j40`, no covariate read by a learner | 4,000 | 0.821 (0.006) | 0.953 (0.003) | 0.875 (0.005) | 0.853 (0.006) | 0.871 (0.005) | 0.921, 0.938 | 0%, see below |
| `j40`, equal shares, no pair needed | 2,000 | 0.828 (0.008) | 0.955 (0.005) | 0.885 (0.007) | 0.871 (0.008) | 0.882 (0.007) | 0.947, 0.963 | 100% |
| 150 clusters, the same law, no pair needed | 2,000 | 0.932 (0.006) | 0.952 (0.005) | 0.938 (0.005) | 0.938 (0.005) | 0.939 (0.005) | 0.980, 0.975 | 100% |
| 150 clusters, rare share 1.08% | 2,000 | 0.914 (0.006) | 0.952 (0.005) | 0.936 (0.006) | 0.932 (0.006) | 0.935 (0.006) | 0.946, 0.954 | 100% |
| `j40`, the uniform risks of the study | 2,000 | 0.953 (0.005) | 0.946 (0.005) | 0.949 (0.005) | 0.954 (0.005) | 0.952 (0.005) | 0.997, 0.976 | 100% |

The review's bound of 0.825 for `ey0` is right. The exact 99% interval here is 0.811 to 0.842.

**The cause is the missing kind of cluster.** 19% of the draws at `j40` hold no cluster of the rare kind. On them `ey0` covers 0.11 and the ATE 0.46. On the other draws they cover 0.997 and 0.992. The width is not the cause: with fewer covariates the coverage is the same or slightly lower, and it is the same with equal shares, where 3 columns on 40 clusters are inside the limit of .20 column per cluster. It also occurs at 150 clusters, where no pair is needed. The fits with no covariate use a small arm-mean learner that the library does not know, so they read `experimental` for that reason alone.

**It is not new.** On the merge base `7a92b8cf`, 400 draws of `j40` give the same estimate errors, standard errors, coverage and labels for all five targets, equal in every printed digit. `T12` held the pair of 3 columns on 40 clusters there too. The pair decides the label of a fit on 40 clusters with unequal shares, but not its coverage.

**The library already states this limit where a user sees it.**

- Every clustered interval carries the condition `CLUSTER_POPULATION`. The summary of such a fit prints a note: "A kind of cluster that makes up 7.2% of the clusters in the population is absent from 1 in 20 such samples. This is not a safe limit." The share of 4% in the review is below that number. The note adds that intervals covered as little as 86.6% in simulations with 10% responding clusters.
- `T12` holds the limit `X238-rare-clusters`, with coverage 0.9234 to 0.9394 at 52 and 104 clusters. Those numbers are true for their law. They are milder than this case, and the page of that study says that a rarer kind can do worse and that its lowest coverage is no bound.
- The section "A population of clusters" of the inference reference says that no cluster count and no rule on the cluster totals changes the label.
- The project owner decided this question in X238, on 2026-12-22: "Keep supported, state the limit".

**What is owed now.** The new page lists its limits and does not say that its cluster risks are uniform, so a reader can take its 0.95 for a wider class of laws. The patch adds one row with these numbers and a link. Narrowing the pair would not help, because the same loss occurs where no pair is needed. A new stress cell would measure again what `clustered-site-composition` measured. No open row fits, and none is needed. X238 is closed and owns the subject. A user-visible lower number than 86.6% would be a change to X238's note, and it is optional.

## Finding 2: the wide control

**Measured.** The SE ratio of the ATE on the clusters of `j68`, with a 99% bootstrap interval.

| outcome columns | treatment model | redraws | draws | SE ratio | coverage |
| --- | --- | --- | --- | --- | --- |
| 21 | constant | no (the committed control) | 3,000 | 0.782 (0.756 to 0.809) | 0.876 (0.006) |
| 21 | constant | yes | 3,000 | 0.809 (0.780 to 0.836) | 0.889 (0.006) |
| 3 | constant | no (the matched control) | 3,000 | 0.977 (0.945 to 1.010) | 0.942 (0.004) |
| 3 | constant | no, other seeds | 6,000 | 0.990 (0.966 to 1.015) | 0.952 (0.003) |
| 21 | logistic | no | 5,000 | 0.929 (0.906 to 0.955) | 0.941 (0.003) |
| 21 | logistic | yes (only the width differs from `j68`) | 8,000 | 0.931 (0.912 to 0.952) | 0.941 (0.003) |
| 3 | logistic | yes (`j68`) | 5,000 | 0.983 (0.959 to 1.008) | 0.946 (0.003) |

The cited 0.96 and 0.98 for the matched control are consistent with these runs. The matched control passes the calibration it should, so the reviewer's request is answered: the width is needed for the low ratio.

It is not sufficient. The source comment says that neither the constant treatment model nor the single draw is the cause. That is wrong for the treatment model. With the logistic model that every gated design fits, 21 columns give 0.93 and not 0.79. At 8,000 draws the upper end is then about 0.95, so the control would pass its ceiling of 0.95 only about half the time. The declared rule removes the pair when the control is red. The inference reference already says that a fitted treatment mechanism can hide part of the loss. An earlier version of the row's plan said that a fitted propensity weakens the effect, and the row removed that statement because no committed file held it (`plan-review-rev2.md`, item 5). It was right. The page does not disclose either difference and says that the study "can see a regression that is too wide".

**Why this is a major and not a blocker.** The pair rests on 25 calibration cells that measure the labelled fits directly at 28,000 draws each. A ratio of 0.93 would fail that rule, because its interval would reach below 0.93. So the study can see the matched wide fit, through the calibration cells and not through the control. The label stands.

**Smallest fix.** Text. The patch discloses the treatment model and the draws, gives these numbers on the page, and corrects the comment in `_design_width_clusters_law.py` and the sentence in the inference reference. No rerun is needed, because the calibration cells carry the label. A control with the logistic model would need more columns or a higher ceiling to be sure to pass, and that is a new declaration for a later study.

## Finding 3: the same-number exception

**Mutations on main, each undone.**

| mutation | main | with the patch |
| --- | --- | --- |
| the test of `T31` in `SAME_NUMBERS` renamed to `numbers`, `percentile` or the test of `C11.binary` | 3 of 3 checks pass each time | `test_each_scope_of_the_same_numbers_names_its_test` fails each time |
| the upper percentile limit moves by 0.001 at 200 refits when the fit has more than one target | all 5 tests pass | `test_the_t31_percentile_interval_does_not_read_the_other_targets` fails |

The finding is right on both points. It is minor, because both named tests exist and pass, and the numbers of `T31` are equal at 200 refits. The patch makes the comparison at 200 refits and passes.

**Smallest fix.** The patch records on each test its row and the families that it adds, compares that record with `SAME_NUMBERS`, and checks the added families on the fits. It compares the two fits at 200 refits. The label test joins it, and the seed control stays.

## Finding 4: the scope audit

**Mutations of `properties.csv`, each undone.**

| cell set to failed | scope audit on main | `test_the_row_holds_the_pair_that_the_run_measured` on main | scope audit with the patch |
| --- | --- | --- | --- |
| `j40__rr__correctly_specified` | passes | fails | fails |
| `j68__ey0__correctly_specified` | passes | fails | fails |
| `j40__ate__shrunken_se_control` | passes | fails | fails |
| `j68_wide` | passes | fails | fails |

The audit does accept partial evidence. No wrong registry can pass the suite, because the other test reads the whole declared rule. The defect would show as a disagreement between two tests after a red cell. So it is minor.

**Smallest fix.** The patch reads the designs through the study's own `design_verdicts` and `studied_clusters`, and keeps the four mutations as test cases.

## Finding 5: the paired gain

`coverage_gain_interval` resamples the paired differences and takes percentiles. The page calls the interval exact. The committed replicates hold 38 draws that only the `t` band covers and none the other way, out of 5,600. The published interval is 0.0041 to 0.0098. An exact binomial interval for 38 of 5,600 is 0.0043 to 0.0102. The review gives 0.0099 for that upper end, a small error of its own. The gain gates nothing. The same words stand in `band-t-reference.md` and `band-t-reference-held-out.md`, which are older than this change. The patch corrects all three.

## Finding 6: joint coverage

The review's inequality is right: the joint coverage is at most the lowest coverage of a member. So a member that covers less than the band's floor cannot be hidden. The sentence has a second reading that is true. In a calibrated band each member covers more than 95%, and one member can take more than its share of the misses while others take less. "Offset" does not say which reading is meant. `band-t-reference.md` has a similar sentence. The patch states what the gate shows and what it does not show on both pages.

## Extra findings

1. **No undeclared label change.** A dump of every registry field on the merge base and on main shows the declared changes for `G08`, `T12`, the band tables and `EXEMPT_STUDIES`. The only other changes are limits of the `G42` rows, which came to main with another pull request (1328). The one field that decides a label is the band family of `G08.cross_fitted`, as the plan declares.
2. **`T12` with a constant treatment model reads `supported`, and the new study does not cover it.** This is the usual model of a cluster-randomized trial, and it hides less of the loss. The labels hold up: the SE ratio of the ATE is 1.002 on `j40`, 0.983 on `j50`, 0.972 on `j80` and 0.976 on `j110` (5,000 to 8,000 draws). The lowest coverage of any target is 0.942 (0.003). The patch adds this to the limits of the page. Severity minor.
3. **Other `T12` designs that no study covers hold up too.**

| design | draws | coverage over five targets | SE ratios |
| --- | --- | --- | --- |
| 40 of 149 clusters treated whole | 4,000 | 0.947 to 0.951 | 0.977 to 1.001 |
| 52 clusters of 8 to 40 rows | 1,500 | 0.943 to 0.950 | 0.976 to 0.987 |
| the same, with the risk following the size | 1,500 | 0.943 to 0.949 | 0.980 to 0.999 |
| 44 clusters, both covariates confound | 1,000 | 0.947 to 0.957 | 0.989 to 1.029 |

The Monte Carlo standard error of these coverages is 0.003 to 0.007. The rows on unequal sizes count all draws, of which 50% to 87% read `supported`.

4. **`G08.in_sample`.** One fit of the study's seven plans at n = 500 reads `experimental`, because of the width of its regressions. No supported fit outside both studies was found, but only this one was tried.

## Tests run on the patch

- The three modules that hold the changed checks, 134 tests, all pass: the same-number tests, the scope tests and the design tests of the clusters study.
- Five related modules: 991 pass and 3 fail. The same 3 fail on clean main, because they read study data that is not in this lean checkout.
- The shared evidence tests of the touched pages: every failure but one came from the data of `band-t-reference-held-out`, which is also not checked out. The other was the count of declared limits in the validation grid. The patch corrects it, and the test then passes.
- Ruff passes on the changed files, with a newer release than the pinned one. The documentation site was not built, because its tool is not installed here. Continuous integration must build it.

## Is a repeat review due?

No. A repeat is due when a fix changes the theory, the scope, a study, or any estimate, standard error, interval, p-value, label or refusal, or to clear a hold. The patch changes none of these, and no blocker is confirmed. The one major is closed by the corrected text, as `guide/early-challenge.md` allows. The row's log should name it as a major that the review of the finished change found. A later choice to add a control with the logistic treatment model would change a study, and it would then need a repeat.
