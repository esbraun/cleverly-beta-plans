# X54 part S-l2: check of the independent review

Reviewed change: cleverly-tmle `eccc61e2...3b61fe58`. Review: [independent-review-l2.md](independent-review-l2.md). Two sessions that did not write the change checked its eleven findings, one the code and one the statistics.

**No blocker. Two majors, B1 and M5, to fix before the merge.** None of the 448 measured floors and no cell verdict changes, and no study needs to run again. No fit gave a wrong `supported` label, estimate or interval.

| # | finding | reviewer | severity here | when |
| --- | --- | --- | --- | --- |
| B1 | equal plans get different floors | blocker | **major** | before the merge |
| M5 | a stochastic plan near "always" reads the floor of the measured density | major | **major** | before the merge |
| B2 | a refit keeps a smaller bound and the measured floors | blocker | minor | with B1, same function |
| M1 | an estimated sample-law mechanism counts as known | major | minor | with B1 |
| M2 | an explicit bound resolves the automatic one | major | minor | with B1 |
| M4 | published pass probabilities and look bias are wrong | major | minor | before the merge, text |
| B3 | the bias test's error is .0054, not .005 | blocker | minor | text now, code before the next study |
| M3 | the record test replays a sample of the keys | major | minor | may follow; the full replay agrees |
| m1, m2, m3 | wording, and older copies of levels in a contrast | minor | nit | text; m2 predates this change |

**B1 and M5 belong together.** Raising each stochastic entry to the largest static or rule entry of its design settles M5 and the point-mass part of B1 at once, and the variance of the weights is largest at a deterministic plan, which supports it. A cap on the assigned probability keeps more of what the study measured but is not a full bound. The row chooses. The constant callable still needs B1's reclassification.

Either fix changes floors and statuses, so the repeat of the review reads that fix only.

The tried fix for B1, B2, M1 and M2 is in [fix.patch](evidence-l2-review/fix.patch), against `3b61fe58`, with four [test cases](evidence-l2-review/test_cases.py). It does not cover M5.

---

## Part 1. Findings on the code (B1, B2, M1, M2, m1, m2, m3)

Code: cleverly-tmle `3b61fe58`, the change since `eccc61e2`. Method: small fits through `LTMLE.fit` and `refit` on the study's laws, run on both commits. The fixes were tried in a scratch copy. No registered study and no full suite was run. The statistical findings (B3, M3, M4, M5) are not judged here.

| # | finding | verdict | reviewer | severity here | known before |
| --- | --- | --- | --- | --- | --- |
| B1 | equal plans get different floors | confirmed | blocker | **major**, fix before merge | in part: an earlier plan had a guard for this direction; plan review 3 (M2) had it removed for another reason |
| B2 | a refit keeps a smaller bound and the measured floors | confirmed | blocker | **minor**, fix with B1 | no |
| M1 | a declared sample-law mechanism is estimated but counts as known | confirmed | major | **minor**, fix with B1 | no |
| M2 | an explicit bound now resolves the automatic one | partly confirmed: the reviewer's example is refused earlier, on both commits; two narrower routes fail and are new | major | **minor**, fix with B1 | no |
| m1 | repeated fits do not read 40 under a small bound | confirmed, text only | minor | **nit**, text | in part: the exclusion is by design, the sentence is not |
| m2 | a contrast holds older copies of its levels | confirmed, same at the merge base | minor | **nit**, not this change | no |
| m3 | the page gives the wrong count and reference for unequal clusters | confirmed, text only | minor | **nit**, text | no; the same sentence is on two older pages |

**Must be fixed before the merge: B1.** B2, M1 and M2 sit in one short function and are worth fixing in the same commit. No finding changes an estimate or an interval, and none gave a wrong `supported` label in any fit I made.

### B1. Equal plans get different floors

**Confirmed. Major.** `_estimand_kinds.py:320-351` reads the declared plan, not the plan the fit ran.

**Reproduced.** Always treat, written as a static plan, a known callable that returns 1, and a density with probability 1. The estimate and interval are the same in all three. All fits below read support `experimental`.

| panel, family, clusters | static | callable | point mass |
| --- | --- | --- | --- |
| one binary node, in sample, 8 | 12, `few_cluster_estimand_plugin` | 6, `influence_curve` | 6, `influence_curve` |
| the same, 11 | 12, `few_cluster_estimand_plugin` | 6, `influence_curve` | 6, `influence_curve` |
| the same, 12 | 12, `influence_curve` | 6, `influence_curve` | 6, `influence_curve` |
| three binary nodes, censored, in sample, 12 | 30, `few_cluster_estimand_plugin` | 30, `few_cluster_estimand_plugin` | 6, `influence_curve` |
| the same, cross-fitted, 15 | 17, `few_cluster_estimand_plugin` | 11, `influence_curve` | 5, `influence_curve` |

- The evidence key is (family, design, kind), with kind `arm_mean_always_never`, `rule_mean` and `stochastic_mean`. No row gives a floor reason.
- `DynamicRegimen("a", (1, 1, 1))`, a tuple of constants, already reads the static kind.
- At the merge base the callable and the point mass read 40 with "no floor study". The defect is new.

**How wide it is.** There are 56 categorical pairs of family and design. The callable's mean floor is below the always/never one in 18, and the point mass's in 40. The contrast floor is lower in 1 and 7. The follow-share bound does not help: on the six end-of-study designs I drew (two or three nodes, 15 clusters), always treat clears both bounds on at least 98% of draws.

**One-hot rules too.** A known rule written as a one-hot density is fitted as that rule, but reads the stochastic kind. That entry is below the rule's in 37 of 56 pairs. It can also go the other way: at 12 clusters on the three-node censored panel the rule reads 30 and its one-hot form reads 40.

**Did the static cells fail, or is it a transfer rule?** Both occur.

- One binary node in sample: a transfer rule. This study alone reads 6 for the static means. The 12 is kept from `few-cluster-arm-means`, where a cell at 11 clusters failed (coverage 0.908, not shown to be at least 0.90).
- Everywhere else: failed cells of this study, on the same law. My own 600 draws on the three-node censored panel, unequal sizes, mechanism declared through the learner, no truncation: the always interval covers 0.902 at 8 clusters and 0.897 at 12 (standard error about 0.012). The point mass covers the same, because it is the same interval. The measured density covers 0.963 and 0.957.

**Which side is wrong?** The lower one. By the letter of plan 1.2 item 3 a constant callable is a "known deterministic rule", so the code follows the plan's words. But the study measured two rules that vary, and a varying density. It never measured a constant as a rule. It measured the constant as a static plan, and that failed. A rule and a static plan may have different floors. One plan may not.

**Was it known?** Rev 3 of the plan set each rule and stochastic floor at least at the static ones. Plan review 3 (M2) showed that this does not bound adverse rules. The lower limit then went out with the claim. No file says that equal plans may now differ. The paragraph "one quantity, two kinds" covers point fits with two targeting steps, not one fit.

**Why not a blocker.** The support registry holds. The two t-tier rows that reach these designs start at 20 clusters, above the largest floor concerned (12 on the one-node design, 5 on the two-node one). From 20 clusters all forms read `supported`, rightly. Below, all read `experimental`. What is wrong is the floor and the parameter status, and few users write a constant as a density.

**Smallest fix, tried.** In `regimen_kind`, after the `known` checks, read what the fit ran:

1. No density kept, and one level per node over the reached rows: read the static class of those levels.
2. No density kept, but the levels vary: read `rule`.
3. A density kept: read `stochastic`, as now.

This uses the assignment and the declared plan, never a learner. All forms above then agree. It needs one sentence in `inference.md` and in the plan.

**The test.** Fit static, callable, point-mass, rule and one-hot rule together on `k1_l2_none_end`, `k3_l2_censored_end` and `k3_l2_none_survival`, and require equal floor and status wherever the plans are equal. It fails on the reviewed commit in all three and passes with the fix.

**What the fix leaves.** A density of 0.99 is not collapsed. It still reads 6 where always treat reads 30. In the same draws it covers 0.918 and 0.912. That is the question of M5: one measured density stands for all of them. If M5 is settled by a floor "not below the static entries", that also covers most of B1.

### B2. A refit keeps the parent's bound and the measured floors

**Confirmed. Minor.** `estimator.py:10533` passes the setting `"auto"`, not the bound used. The replay at 14860 does the same.

**Reproduced** on two binary nodes, 25 clusters, 10,000 rows, then a refit on every tenth row:

| fit | rows | bound used | floor | status |
| --- | ---: | ---: | ---: | --- |
| parent, `"auto"` | 10,000 | .005429 | 6 | `influence_curve` |
| `result.estimator.refit(smaller)` | 1,000 | .005429 | 6 | `influence_curve` |
| `result.estimator.fit(smaller)` | 1,000 | .01 | 6 | `influence_curve` |
| the same number given as a fixed bound | 1,000 | .005429 | 40 | `unmeasured_estimand_plugin` |

**Reach.**

- `refit` is public. Its docstring describes `result.data` "with one array changed", and also drawn units. Keeping the bound is intended. I found no guide that offers it for a new, smaller panel.
- The refit does get floors and statuses. It gets no support record, so it always reads `experimental`: on the two-node censored design at 25 clusters the parent reads `supported` and the refit does not.
- It needs a parent above 3,702 effective rows, a smaller refit, and cumulative probabilities between the two bounds. Here no row lay there, and the refit and the fresh fit agree in every number.
- At the merge base nothing checked the bound. This is a gap in a new guard, not a loss.

**Smallest fix, tried.** Pass `self._cumulative_bounds(prepared)` at the fit and `bounds` in the replay. The parent and the fresh fit keep 6, the refit reads 40, and its replay at the fitted bound agrees with it. The truncation mode stays as it is.

**The test.** The refit above, and its replay. It fails on the reviewed commit.

### M1. A sample-law declaration is estimated but counts as known

**Confirmed. Minor.** `_estimand_kinds.py:195-200` asks only whether the arrays exist.

**Reproduced** with varying weights, both treatment factors declared, no censoring, 20 clusters:

| `mechanism_law` | `g_bounds` | treatment learner fits | floor | status | floor with the fix |
| --- | --- | ---: | ---: | --- | ---: |
| `"target"` | 1e-8 | 0 | 6 | `influence_curve` | 6 |
| `"sample"` | 1e-8 | 2 | 6 | `influence_curve` | 40 |
| `"sample"` | `"auto"` | 2 | 6 | `influence_curve` | 6 |

So the tilted mechanism really is estimated, and such a fit reads a measured floor below the default bound. At the merge base this design read 40.

**Why minor.** It takes weights, a declared law of `"sample"`, and a fixed bound below the default. The support key carries `tilted_mechanism`, and the fit read `experimental`.

**Smallest fix, tried.** Add `and not tilts_node_declarations(data)` to the exemption.

**The test.** The three rows above as real fits, and one with a retention tilt, which I did not run. The present test uses placeholder arrays and cannot see this.

### M2. An explicit bound now resolves the automatic one

**Partly confirmed. Minor.** `_estimand_kinds.py:203` resolves `"auto"` for every fixed bound, clustered or not.

**The reviewer's example is not a defect of this change.** One weight of 200 among 100 rows is refused when the data are built: "the weights leave an effective sample size of 2.23". Both commits refuse it in the same words, with or without `id=`. `MIN_EFFECTIVE_SAMPLE_SIZE` is 3, the same limit as the automatic bound's.

**Two routes skip that check, and are new.** Four heavy rows, effective size 4.26, `g_bounds=0.02`:

| call | merge base | this change |
| --- | --- | --- |
| `refit` on a subset with effective size 1.11 | returns a result | raises "g_bounds='auto' needs an effective sample size of at least 3" |
| `n_bootstrap=60`, clustered | 60 usable | 49 usable, "11 of 60 bootstrap replicates failed and were dropped" |
| `n_bootstrap=60`, no clusters | 60 usable | 51 usable |

The dropped draws are the ones with the most uneven weights, so the bootstrap summary changes, not only its count. But it needs a parent fit with an effective size of a few rows. The fit already warns about that, and in the clustered example it withholds every interval.

**Smallest fix, tried.** Return `False` below `MIN_EFFECTIVE_SAMPLE_SIZE`, before `"auto"` is resolved. All 60 replicates come back, and the refit reads 40.

**The test.** A bootstrap of that panel under an explicit bound loses no replicate; a refit on the subset does not raise.

### m1. Repeated fits under a small bound

**Confirmed. Nit, text.** With `repeats=2`, three folds and `g_bounds=0.001`:

- 10 clusters: no estimand floor, `few_cluster_plugin`.
- 20 clusters: no estimand floor, `influence_curve`, support `experimental`.
- `repeats=1`: floor 40, "outside the measured magnitudes", at both counts.

The merge base gives the repeated fit the same statuses. A repeated fit has no floor family by design and takes the default of 20, as `inference.md` says earlier ("a fit outside the families keeps the default of its kind"). Only the later sentence, "a fixed lower bound under the one `"auto"` resolves to therefore reads 40", is too broad.

**Smallest fix.** Begin that section with "for a fit with one split (`repeats=1`)". No code and no test.

### m2. Contrast components are older copies

**Confirmed. Nit, and not from this change.** One binary node, 9 unequal clusters. The numbers are the same on both commits, and after save and load.

| level | floor | effective clusters | df | interval |
| --- | --- | ---: | ---: | --- |
| `ey_regimen[always]` as reported | 12 | 8.27 | 5.22 | .160 to .785 |
| the contrast's copy of it | none | none | 6.27 | .174 to .770 |

The contrast's own interval does not read the copies: `_mover_arms` refuses a clustered difference or one with a t reference. So no reported number is wrong. Only someone who opens `estimate.components` of a clustered contrast sees the older interval.

**Smallest fix.** After `_with_floors`, replace each contrast's components with the final levels, and assert equality after a save. I did not try it. It fits a separate change, because the point and policy routes need a look too.

### m3. The page's count and reference for unequal clusters

**Confirmed. Nit, text.** For five clusters of 10 rows and five of 70: 10 clusters, effective count 6.4, compared as 6, reference t on 4.4 degrees of freedom. With a strongly clustered curve it is 3.2. The page's first paragraph would give 10 and t on 8.

- `inference.md` gives the right rule. The same short form is on the pages of `few-cluster-point-estimands` and `few-cluster-arm-means`.
- The error is on the safe side for a user. The study's floors are nominal counts, and its unequal draws have effective counts below them: on average 5.1 at 6, 10.2 at 12 and 32.8 at 39. A fit is compared by its effective count, so it needs more clusters than the page suggests, not fewer.

**Smallest fix.** Say that the ladder counts clusters, that a fit compares its rounded effective count with the floor, and that its reference is t on max(K_df - 2, 1), which is J - 2 for equal clusters. No test.

### Tests run on the scratch copy

With the fixes for B1, B2, M1 and M2 together: `test_estimand_floors.py`, `test_few_cluster_longitudinal_designs.py`, `test_longitudinal_cluster_status.py` and four new cases for B1 and B2, 224 passed. The four new cases fail on the reviewed commit. M1 and M2 were checked by the probes above, not by new test cases. The rest of the suite was not run.

---

## Part 2. Findings B3, M3, M4 and M5

Code: cleverly-tmle `3b61fe58`, the change since `eccc61e2`. Theory: plan sections 1.2 item 3, 5.2, 5.4, 5.5, 5.7 to 5.9 and 7.
Method: derivations, exact recursions, simulation of the test statistics, and the committed record read through the study's own functions. No study draw was made. One data set was drawn and fitted once, to read the package's floors.

| # | finding | verdict | reviewer | severity here | known before |
| --- | --- | --- | --- | --- | --- |
| B3 | the bias test exceeds its stated error | confirmed; .00544 against .005 for normal errors | blocker | **minor** | no |
| M3 | the committed-record test replays a sample of the keys | confirmed; the full replay agrees everywhere | major | **minor** | the sampling was chosen, but the plan promises every cell |
| M4 | the published pass probabilities and look-bias figures are wrong | confirmed, every number | major | **minor**, fix before merge | in part; two plan reviews had the exact error at .90, not the rest |
| M5 | the follow share does not order mean weights, and does not justify transfer | wording partly right; the transfer point is right and worse than stated | major | **major**, fix before merge | in part; the text says "narrow", the code is not |

**No cell verdict and none of the 448 floors changes under B3, M3 or M4.** M5 does not move a measured floor either. It changes which plans may read one.

Fix before the merge: M5 (code and text) and M4 (the two tables and the sentence between them). B3 needs its sentence corrected in the same edit. M3 can follow.

### B3. The bias test

**Confirmed. Minor.** `few_cluster_sequential.py:219-228`.

**Derivation.** The upper half passes when mean + z S/sqrt(n) <= .25 S. So the statistic is mean - .25 S, and its variance is sigma^2/n times

    v = 1 + .25^2 (kurtosis - 1)/4 - .25 skewness      (upper half; plus for the lower half).

For normal errors v = 1 + .25^2/2 = 1.03125, the reviewer's value. The code uses v = 1.

**One-sided error at a true bias of .25 SD, normal errors:**

| look | stated | real, by integration over the chi-square law of S^2 |
| --- | ---: | ---: |
| 1,000 (z 3.89) | .0000501 | .0000532 |
| 5,000 (z 3.89) | .0000501 | .0000581 |
| 8,000 (z 2.584), alone | .004883 | **.005331** |
| all five looks, with the fail boundary | .0050 | **.00544** (60 million simulated paths of mean and SD, error .00001) |

The reviewer's .0053313 is right. The excess is 9% of the level.

**Non-normal errors.** I read skewness and kurtosis from the moments of the 113,775 cells with a look.

- Over all cells v of the lower half is .87 to 1.21 for the middle 99.8%, and at most 1.49.
- On the 987 cells with a bias of .15 to .35 SD, the only ones where the test is in play, v on the side of the bias is .82 to 1.11, with median .94. There the error is usually **below** .005, because the errors are skewed away from the margin.
- v = 1.108 (skewness -.3) gives a five-look error of .0071 (simulated, +/- .0002). v = .912 (skewness .5) gives .0035.

So the real error is about .002 to .007 where it matters, against a stated .005.

**Replay of the committed looks.** I took all 246,787 rows of the look table and selected every cell in which a corrected bias bound could change a reading, or in which lost draws are imputed: 6,745 cells. I replayed each from its per-look moments with the study's own decision function. With the stored statistic it returns every stored verdict and look.

| corrected variance | verdicts that change | deciding looks that change | floors that move |
| --- | ---: | ---: | ---: |
| 1.03125 | **0** | 22 | **0 of 448** |
| each cell's own v | **0** | 27 | **0 of 448** |
| the larger of the two | **0** | 24 | **0 of 448** |

With the correct variance the statistic has unit variance again, so the boundaries need no new calibration. The 22 to 27 cells pass at a neighbouring look instead. No failing cell depends on the bias boundary alone.

The margin is wide. Of 15,494 passes at the last look, the closest to the bias boundary has a statistic of 3.73 against 2.584. No passing cell has a bias above .208 SD.

**Why not a blocker.** No decision depends on it, and the excess is 9% of a level that is itself a choice.

**Smallest fix.** Text: "at most .005 for coverage; about .0054 for a bias of exactly .25 SD with normal errors, because the margin uses the estimated SD". Then correct `bias_bounds` before the next study uses it, and not in this record: the stored bounds would no longer be the ones that ran. The third study of this row shares the function, and its run is going, so it takes the text fix and the same replay.
**Test.** Integrate the pass rule over the chi-square law of S^2 at one look, and compare it with the stated level. `test_boundaries_hold_the_pass_error` integrates the assumed process and cannot see this.

### M3. The record test

**Confirmed. Minor.** `test_few_cluster_longitudinal_committed_record.py:32` replays `[::200]` of 1,379 keys. It takes seven keys; the docstring says six.

**The full replay.** I ran `record_differences`, less its audit check, for all 1,379 keys, in two halves of 690 and 689. Each took 11.6 minutes. **There is no difference**: every look's decision, lost count and statistic, every published row, the draws, the not-decided table and all 448 floors follow from the moments.
The audit check scans the whole audit file once per key and would not fit the time limit, so I replaced it with one pass over the file. All 1,228 keys with audit rows agree with their first moment block, and the cells are the same in both files. The other 151 keys have neither.

**What the sample leaves open.** The reviewer's example is a later moment block that is changed alone. The manifest hashes the moment files, and a test compares the hashes, so that edit is caught. I checked that both moment files match. What is not caught is a wrong record that is committed together with its own hashes. The combine step replays every key, so that needs a fault after it.

**Was it a choice?** Yes. The progress log says of the first study's audit rows that the fast suite "must sample keys". The full replay costs about 23 minutes of processor time, near the repository's limit of 1,500 s for one item. But plan 5.8 says that the record test replays "every look of every gated cell", and 5.9 says "every verdict". No later revision changes that, and the evidence page does not mention the sample.

**Smallest fix.** Replay every key when `CLEVERLY_VERIFY_ALL_CELLS=1`, which the repository already uses for weekly checks of large studies, and keep the seven in the fast suite. Read the audit file in one pass first. Correct the docstring and the plan's sentence.
**Test.** A changed C2 sum in block 5 of a key outside the sample must be named by the full mode.

### M4. The published operating figures

**Confirmed, every number. Minor, but fix before the merge.** Evidence page, "Looks" and "Two replicate counts"; plan 5.8.

**The critical counts.** The implemented bounds pass at most 64, 149, 237, 418 and 730 misses, and fail at 356 (3,000 draws) and 572 (5,000). The fixed-length test at .005 passes at most 731. These are the reviewer's.

| true coverage | page, fixed | exact, fixed | page, five looks | exact, five looks | exact loss, points |
| --- | ---: | ---: | ---: | ---: | ---: |
| .895 | .000027 | .0000277 | .000034 | .0000302 | 0 |
| .900 | .004998 | .004920 | .005003 | .004492 | .04 |
| .905 | .1467 | .1384 | .1456 | .1305 | .78 |
| .910 | .7086 | .6749 | .7067 | .6613 | **1.36** |
| .915 | .9873 | .9797 | .9871 | .9777 | .20 |

- Both page columns are the normal approximation, not only the five-look one.
- The largest loss is **1.49 points**, at a coverage of .9085. The plan accepts at most .2 points "at every true value", so its criterion fails.
- The cause is one count. The last look allows 730 misses, where the fixed test allows 731. With 731 the loss disappears (.6753 at .910), but the error at .90 is .005009, just over the level. So no exact boundary meets both conditions, and the rule that ran is the conservative one.

**The look-bias table comes from a rule that was dropped.** Its values are those of an interim bound of z = 3.29, which passes at most 69 misses: +.0103 at .925 and +.0001 at .95. The study used 3.89.

| true coverage | page | exact, at the bound used |
| --- | --- | --- |
| .925 | +.010, 1.2 standard errors | **+.0142, 1.7 standard errors** |
| .95 | +.0001 | +.0004 |

**Does a committed decision depend on them?** No. Verdicts use exact binomial bounds. The sizing uses the approximation only at a true coverage of .925, where the exact chance of missing is 4e-8 against 2e-9. Over the 89,932 cells at or above their predicted floors that adds about .003 to a chance of any false red of .020, against the .10 allowed.

**Smallest fix.** Replace both tables with the exact values. Replace "stays .005, as in a run of fixed length" with ".0045, against .0049 for a run of fixed length". In the plan, replace the .2-point sentence with the real loss and its cause.
**Test.** A binomial recursion with the critical counts taken from `coverage_bound`, compared with the numbers printed on the page.

### M5. The follow share

**The wording is partly wrong, and the transfer is unsupported for stochastic plans. Major.** `inference.md:1793`; the docstring of `follow_share` (`cluster.py:1902`); `_estimand_kinds.py`, class `stochastic`; plan 1.2 item 3.

**The ordering claim.** The reviewer's numbers are right: 50.5 against 2.5 for the mean of 1/g(assigned) over all rows. But one reading of the sentence is exactly true. Average the inverse probability over the rows that follow the plan, or weight by the plan's own probability for a stochastic plan. That mean is 1 / (follow share), 2.0 against 2.5 in the example. I checked it on the six uncensored designs. So the claim is true for that average and false for the one that the plan prints beside it (E[1/g]). The text must say which.

**Why it matters.** The precision depends on the mean **square** of the weight, E[w^2], and the follow share does not order that. The measured stochastic plan mixes levels, so its weights are much smaller than those of a static plan with the same share:

| design (population, exact) | bound | measured: share, E[w^2] | always: share, E[w^2] | P(top) = .95: share, E[w^2] |
| --- | ---: | --- | --- | --- |
| `k2_l3_none_end` | .127 | .134, 3.3 | .164, 11.5 | .157, 9.4 |
| `k2_l3_censored_end` | .105 | .112, 3.9 | .136, 13.7 | .131, 11.2 |
| `k3_l2_none_end` | .140 | .144, 1.4 | .176, 8.0 | .169, 5.9 |
| `k3_l2_censored_end` | .105 | .109, 1.8 | .133, 10.5 | .127, 7.8 |
| `k3_l3_none_end` | .050 | .054, 6.6 | .084, 48.7 | .077, 36.0 |

A plan close to "always" therefore passes the cutoff, with a **higher** share than the measured one, and reads the stochastic floor.

**The study's own cells show that this floor does not transfer.** The mean of "always" is the limit of such plans. Its red cells at or above the stochastic floor:

| design | in-sample: stochastic floor, red cells, top red count, lowest coverage | cross-fitted: the same |
| --- | --- | --- |
| `k2_l3_none_end` | 6, 61, 19, .879 | 5, 23, 15, .888 |
| `k2_l3_censored_end` | 6, 54, 20, .848 | 5, 37, 18, .869 |
| `k3_l2_none_end` | 6, 31, 16, .883 | 5, 10, 9, .891 |
| `k3_l2_censored_end` | 6, 37, 19, .879 | 5, 19, 13, .888 |
| `k3_l3_none_end` | 10, 52, 39, .728 | 14, 36, 39, .799 |
| `k3_l3_censored_end` | 39, 4, 39, .832 | none |

So 11 of the 24 end-of-study keys of `stochastic_mean` are contradicted at the edge of their range. I did not compute shares on the curve designs.

**Through the package.** One draw of `k2_l3_none_end`, 10 clusters, in sample, estimated mechanism:

| plan | estimate | standard error | floor it reads |
| --- | ---: | ---: | ---: |
| always | .4924 | .0894 | **30** |
| P(top) = .999 at each node | .4929 | .1100 | **6** |
| P(top) = .95 | .4904 | .0992 | **6** |
| the measured plan | .4863 | .0525 | 6 |

This is not finding B1. B1 concerns plans that are exactly constant, and collapsing point masses leaves .999 untouched.

**Other assignment densities.** The study has none above the cutoff. It ran one density per design.

**Does the plan rely on the ordering?** Yes. It calls the follow share "the scalar that orders regimens by their weights" and uses it as the only condition for a floor. An earlier plan revision also kept a stochastic entry at least as high as the static ones. That guard was dropped when the share came in. The plan calls the stochastic claim "narrow", and the page says "Its entries cover plans near the measured density". The code covers every density above the bound, so the page describes a restriction that does not exist.

**Rules.** The same gap exists and is smaller, because the rule kinds include an adverse rule with large weights. "Never" or "always" is red above the `rule_mean` floor on 6 of the 12 end-of-study designs, all with three levels or three nodes. The largest gap is cross-fitted `k3_l3_none_end`: floor 20, "always" red to 39, on a design where the adverse rule was removed. The docs already say that a rule is not bounded by the static plans. I would keep the rule entries and name this case on the page.

**Why major and not a blocker.** The committed floors are right for the plan that was measured. In the fit above every estimate still reads `experimental`, because no study registers that configuration. But the estimate loses its few-cluster status at counts where the study's nearest cells cover .85 to .89, and setting that status is the purpose of the change.

**Smallest fix.** Let a stochastic plan read its entry only if, besides the follow share, no assigned probability on the fit's rows exceeds the measured maximum, .77 (`expit(1.2)`). Otherwise it reads 40, "outside the measured magnitudes". This reads only the data and the declared plan. It is not a full bound: a constant .77 has an E[w^2] of 1.2 to 1.9 times the measured plan's on these designs. The page must therefore say that one density was measured. The strict choice is to raise each stochastic entry to the largest of its design's static and rule entries. That is safer, because E[w^2] is convex in each node's probabilities and so is largest at a deterministic plan, but it gives up most of what the study measured.
Text: "The follow share is the inverse of the average inverse probability over the rows that follow the plan. It does not order the variance of the weights. It is a condition for reading an entry, not evidence that coverage carries over."
**Test.** On a three-level, two-node fit at 10 clusters, P(top) = .95 must read 40 and the measured density 6. It fails today.

### What to do

1. Before the merge: the cap on assigned probabilities with its test, and the follow-share text in the page, the reference and the docstring (M5).
2. Before the merge: the two exact tables and the error sentence, with the bias figure of B3 (M4, B3).
3. After it: the full replay in the weekly check (M3), and the corrected bias statistic before any new study uses it (B3).
4. No study needs to run again for these four findings.
