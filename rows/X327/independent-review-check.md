# X327: check of the independent review of the change

Reviewed change: cleverly-tmle `36006ebb...f94d0682`. Every finding is judged at `f94d0682`. A session that did not write the change checked them.

**No blocker.** All eleven findings point at something real, and most are overrated.

**One major that a normal user meets: finding 4.** With an id column that names each row its own cluster, `contrast()` of a thin estimate gives a narrower interval than the estimate itself, by 11% at the median on skewed noise. At the base the two were equal.

**One major in an unnatural case: finding 1.** A clustered fit reports a standard error near 0 when one node's residual is about 100,000 times smaller than another's.

**The rest is small.** The study's control (finding 7) gives the same verdict as the real earlier estimator. The study needs two additions before it is declared (findings 8 and 10).

| # | finding | verdict | reviewer | severity here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| **4** | singleton ids change a derived interval | **confirmed**, up to 31% narrower | blocker | **major** | no; the plan says such clusters are treated as rows | before the merge |
| **1** | the cluster correction drops a node | **confirmed in real fits**, below a residual ratio of about 1e-5 | blocker | major | no; a guard for directions with no variance is in the plan, this effect is not | before the merge, a few lines |
| 5 | clearing erases contrasts of close doses | confirmed below a relative gap of about 1e-8; small gradients are safe | blocker | minor | in part: the 1e-9 rule is in the plan, this effect is not | with 4 |
| 3 | `check_model()` reads withheld further splits | confirmed; 2 of 251 thin weighted checks that ran | blocker | minor | in part: the plan says a withheld input cannot enter the check | with 4 |
| 2 | zero-width intervals of a perfect fit | partly confirmed: only with constant learners on a balanced design | blocker | minor | no | with 4 |
| 9 | a dense combination keeps the sparse label | confirmed; the numbers are right | major | minor | no | with 4 |
| 8 | the decision gate can pass with no constant case | confirmed for one cell of five | major | minor, study | no | before the study is declared |
| 7 | the `former` control is not the former estimator | confirmed as code; no effect on the gate | blocker | minor, study | in part: the docstring says "up to the product of two nodes' shares" | before the study is declared |
| 10 | coverage is read when all estimates are shown | confirmed; at most .0002 in the gated cell checked | major | minor, study | yes, the study says so; the size was not known | before the study is declared |
| 6 | the degrees of freedom are not exact with unequal weights | confirmed as a sentence; .002 of coverage at most | blocker | nit, text | no | with 4 |
| 11 | three broad sentences in the docs | confirmed, all three | minor | nit, text | no | with 4 |

---

Method: fits through the public API at the merge base, at `f94d0682` and with the tried fix, on the same data. "The base" is `36006ebb`. Fits have two nodes, five folds and GLM nuisances, unless a line says otherwise.

## 4. An id column with one row per cluster

**Confirmed. Major.** The design record of such a fit has no clusters, but `contrast()` still sends the deciding count through the clustered reference. The derived estimate then gets `reference_df`, which skips the curve's own degrees of freedom and the skew-widened interval.

One sample, 2,000 rows, normal noise, 12 thin rows, the modifier blip and its identity contrast:

| | estimate | SE | reference df | deciding df | interval | p | status |
| --- | ---: | ---: | ---: | ---: | --- | ---: | --- |
| base, ids, contrast | -.438 | .2279 | | | -.9165 to .0431 | .0718 | shown |
| now, no ids, both | -.438 | .2280 | | 12.48 | -.9322 to .0588 | .0790 | shown |
| now, ids, named | -.438 | .2279 | | 12.48 | -.9321 to .0587 | .0789 | shown |
| now, ids, contrast | -.438 | .2279 | **12.48** | | -.9321 to **.0568** | **.0780** | shown |
| with the fix, ids, contrast | -.438 | .2279 | | 12.48 | -.9321 to .0587 | .0789 | shown |

The gap grows when the curve holds fewer degrees of freedom than the rows:

| law, 12 thin rows | width of the contrast over that of the estimate |
| --- | --- |
| binary, 2 events, 12 samples | .90 to .92 |
| binary, 3 events, 12 samples | .99 to 1.00 |
| binary, risk about .4, 12 samples | .84 to 1.00. At .84, p is .009 where the estimate gives .026 |
| centred exponential noise, 1,000 samples | median .894, lowest .690 |

**Coverage** on the 1,000 skewed samples: the estimate .914, its contrast .898. At the base both cover .911. On the law `silent40` (40 thin rows, rare events) the two agree.

**Severity.** One id per person is an ordinary call, and the interval is narrower than at the base. It is not a blocker because only `contrast()` on a thin estimate is affected, and the loss of coverage is about .015.

**Fix, tried.** `contrast()` asks first whether the fit is clustered. For clusters of one row it follows the named estimate: the deciding rows cap the curve's own t.

**Test.** A named estimate and its identity contrast, and the regimen contrast and the difference of its two levels. They agree in both df fields, interval, p-value and a test at another value, for a binary and a skewed outcome.

## 1. A node with a far smaller residual

**Confirmed. Major.** 100 clusters of four rows, least-squares nuisances, no effect of the second treatment. The columns give the standard error of the second blip.

| residual ratio, node 2 over node 1 | base | now | with the fix |
| --- | ---: | ---: | ---: |
| 1 to 1.6e-5 | right | equal to the base to 1e-3 or better | the same |
| 1e-5 | 9.05e-7 | **2.15e-7** | 9.05e-7 |
| 6e-6 | 5.71e-7 | **1.2e-11** | 5.71e-7 |
| 1e-6 | 9.05e-8 | **1.9e-12** | 9.05e-8 |

- **Clusters that are not balanced** fail at the same place. The status stays shown, and nothing warns.
- **Unclustered fits** are right, because the row form puts the nodes on one scale.
- **How natural is the ratio?** Not very. The later history and treatment must predict the outcome with an R-squared of about 1 - 1e-10, given an ordinary residual at the first node. A nonzero effect of the second treatment also put a floor of about 1e-5 under the residual in these fits, and the defect did not appear.

**Severity.** The failure is silent and total, and the base had it right. The case is close to an outcome that the data compute from the history.

**Fix, tried.** The cluster form also reads each score over the scale of its node.

**Test.** The spread of the second curve over its own scale is the same at ratios of 1e-4, 1e-6 and 1e-9, for clusters of one and of four rows.

## 5. Terms that nearly cancel in every row

**Confirmed below a relative gap of about 1e-8. Minor.** A continuous dose, and regimens at .5 and .5 plus a gap. The dose blip has a standard error of .0706:

| gap | base: SE over the gap | now | rows set to 0 | with the fix |
| --- | ---: | ---: | ---: | ---: |
| 1e-6 | .0706 | .0706 | .7% | .0706 |
| 1e-8 | .0706 | .0700 | 33% | .0706 |
| 1e-9 | .0706 | **0** | all | .0706 |
| 1e-10 | .0706 | **0** | all | .0706 |

- **Small gradients are safe.** An exact gradient of 1e-12 on one estimate, and on a difference of two regimen levels, gives the right standard error. The bound scales with the gradient. The reviewer's words "even when the user supplies an exact gradient" hold only when the terms cancel to about 1e-8.
- **No natural case found.** Nobody compares doses that differ in the ninth digit. A level curve would have to be a billion times larger than the contrast's.

**Fix, tried.** An entry is cleared only when it is also below 1e-6 of the largest entry of its curve. A curve that is below 1e-12 of its terms in every row is still cleared whole. The degrees of freedom still do not depend on the order of the rows.

**Test.** The contrast equals the gap times the dose blip at four gaps.

## 3. Further splits of the model check

**Confirmed. Minor.** Weighted fits with 25 to 30 thin rows, 1,000 rows, default check of five splits. 403 fits show the contrast. On 152 the check refused for a reason of the nonparametric fit or the design. On 2 of the others a further split withholds the contrast. One had two such splits (p = .332) and one had three (p = .441). Both returned the test. With 12 thin rows and no weights the nonparametric fit refused every check.

**Severity.** The document promises a refusal. The number itself is hardly wrong: the check reads the first-order curves and a Hotelling law, whose size the plan measured at .014 to .046 on thin designs. A clustered fit had the same gap at the base. A repeated fit has no gap, because one withheld split withholds the report.

**Fix, tried.** The loop reads the status of each structural refit and names the split.

**Test.** The third split withholds, the report does not, and the check refuses.

## 2. A binary outcome equal to the last treatment

**Partly confirmed. Minor.** 2,000 rows, the second blip:

| data and nuisances | base | now |
| --- | --- | --- |
| Y = A2, GLM | 1, SE 0, interval 1 to 1 | withheld |
| Y = A2, GLM, in sample or with clusters | 1 to 1 | withheld |
| 1, 2 or 5 of 2,000 rows differ, GLM | shown | withheld |
| 20 rows differ, GLM | .969 to .995 | .969 to .995 |
| Y = A2, balanced design, least squares | shown, SE 8.5e-6 | withheld |
| Y = A2, balanced design, constant learners, intercept blips | 1 to 1 | **1 to 1** |

So the rule already repairs every case with ordinary learners. Only constant predictions on an exactly balanced design leave residuals of exactly 0.

**Fix, tried.** When the working variance is exactly 0 and the estimate reads a flagged row, the silent share is 1 and the estimate is withheld. A combination that reads no node keeps its exemption.

**Test.** That fit is withheld, and a zero combination of the same record has a silent share of 0.

## 9. The label of a combination

**Confirmed. Minor.** A binary outcome and a stratum of 20 rows beside one of 1,980. The effect in the large stratum, as the sum of two coefficients and as one coefficient:

| | estimate | SE | interval | status now | with the fix |
| --- | ---: | ---: | --- | --- | --- |
| sum of two thin coefficients | .1012 | .0214 | .0592 to .1432 | `sparse_arm_plugin` | shown, no label |
| the same effect directly | .1012 | .0214 | .0592 to .1432 | shown, no label | the same |

It holds for rows, clusters and repeats. The error is on the cautious side, and binary fits are experimental in any case.

**Fix, tried.** `contrast()` reads the estimates of the splits, which do not carry the label yet. The combination then takes a label from its own rows only.

**Test.** The sum equals the direct coefficient, and the difference of the two keeps the label.

## 6. Degrees of freedom with unequal weights

**Confirmed as a sentence. Nit.** The reviewer's three examples reproduce: 2.000 against 1.966, 2.541 against 2.474, 7.840 against 7.782. Simulated coverage of a weighted mean, 400 weight draws of 500 samples each:

| log SD of the weights, rows | implemented over exact df: median, 5% to 95% | coverage, implemented | coverage, exact |
| --- | --- | ---: | ---: |
| .5, 12 | .993, .974 to 1.000 | .963 | .962 |
| .75, 12 | .985, .941 to 1.002 | .973 | .972 |
| 1.0, 6 | .990, .970 to 1.007 | .970 | .969 |
| 1.0, 30 | .968, .910 to .991 | .975 | .973 |
| 1.5, 30 | .962, .899 to .986 | .981 | .979 |

With natural weights the count is usually a little low, which is the safe side. It is high mainly when one row outweighs equal others.

**Fix, tried.** The reference page and the docstring state the condition for exactness. One test holds the exact value of the first example.

## 7. The study's control

**Confirmed as code. Minor.** The control leaves out the entry between the two nodes. On an unweighted fit it keeps the new curve. The same samples at the base and in the study at `f94d0682`:

| cell, estimate | samples | control SE over base SE: median, largest gap | base coverage | control coverage | intervals that disagree |
| --- | ---: | --- | ---: | ---: | ---: |
| `weighted12`, first blip | 2,500 | .9992, .7% | .9376 | .9372 | 1 |
| `silent0`, first blip | 800 | .9992, 4.1% | .6412 | .6412 | 0 |
| `silent1`, modifier | 800 | 1.0000, .9% | .8163 | .8163 | 0 |
| `silent40`, modifier | 800 | 1.0000, .4% | .8975 | .8975 | 0 |
| `silent_dose`, dose | 800 | .9998, 6.3% | .7150 | .7150 | 0 |

**So the control gate still says what it claims.** The bias of .0004 is far below the margin of .012 in `weighted12`. In the silent cells the failure comes from the missing withholding, not from the root.

**Fix, tried.** The control computes the earlier root in full, for weighted and unweighted fits. On the 2,500 samples it equals the base's standard error to 1e-15 for both estimates.

**Test.** The control equals a root computed row by row from the definition, and differs from the version without the entry between the nodes. The reviewer's example of .064 is a second test.

## 8. A decision gate with no case to decide

**Confirmed for `silent_continuous`. Minor.** I made the fit refuse every constant sample. The decision gate and the refusal gate of that cell passed with 0 constant samples. The other four silent cells have a control gate that needs intervals which miss the truth on constant samples, so the control protects them (by reasoning, not run).

**Before the declaration.** A gate that asks for at least 5% of constant and 5% of varying samples among the returned ones. The plan's laws give 10% to 36% constant samples. `decisions.csv` also gives the share of constant samples that a fit refused.

**Test.** The mutation above fails the new gate, and the shipped rule passes it.

## 10. Coverage when every estimate is shown

**Confirmed. Minor.** The study says that a kept fit shows every estimate the cell reads. What that changes:

| cell, estimate | fits that show one estimate only | coverage when it is shown | when both are shown |
| --- | ---: | ---: | ---: |
| `weighted12`, both (gated) | .3% | .9741, .9753 | .9740, .9753 |
| `weighted_binary`, modifier (reported) | 3.5% | .953 | .955 |
| `weighted_events`, modifier (reported) | 4.5% | .985 | .992 |
| `silent_continuous`, feature (reported) | 27.5% | .9617 | .9621 |

In `silent0`, `silent1` and `silent40` the two estimates were withheld equally often, and `silent_dose` has one estimate. No gate moves.

**Before the declaration.** `decisions.csv` gives the coverage of each estimate over every returned attempt that shows it. The gates keep their reading.

**Test.** One attempt shows the modifier alone, and its interval is counted.

## 11. Three sentences

**Confirmed. Nit.** A blip withheld alone keeps its corrected curve, not the first-order one. A clustered thin fit has no band with `band_reference="t"` either, while the unclustered one has it. The exact statement holds for the uncentred sum at a given covariance. The patch corrects the three sentences.

## My own look

- **A dense fit** of 3,000 rows keeps its estimates. Standard errors move by less than 2e-5 relative, and by less than 2e-4 with weights of log SD .5. At 100,000 rows they move by less than 1e-6, and the fit takes 1.7 s against 1.4 s.
- **Three to five thin rows** never return a fit. The information floor of 5 refuses all of them, before and after.
- **Six and nine rows**, coverage of the modifier, 1,000 rows, 300 draws a cell. Between 89 and 300 of them returned:

| outcome, thin level | rows | base | now | withheld now |
| --- | ---: | ---: | ---: | ---: |
| normal, reference | 6 | .940 | .953 | 0 |
| normal, reference | 9 | .957 | .957 | 0 |
| normal, treated | 6 | .926 | .941 | 0 |
| normal, treated | 9 | .971 | .971 | 0 |
| binary, reference | 6 | .960 | .993 | 3% |
| binary, reference | 9 | .950 | .953 | 1% |
| binary, treated | 6 | .891 | .984 | 9% |
| binary, treated | 9 | .960 | .981 | 2% |
| weights of log SD .5, reference | 6 | .945 | .978 | 0 |

- **Saved and reloaded** results give the same estimates and contrasts, for rows, singleton ids, clusters and repeats, also with the fix.

## Recommendation

- **Before the merge:** 4 and 1. The patch also holds 2, 3, 5, 6, 9 and 11, which are small.
- **Before the study is declared:** 7, 8 and 10, in the same patch. The pilot must run on the patched study, because `decisions.csv` has new columns and there is a new gate.
- **Plan:** section 5.1 should name the new gate.

**A repeat of the review is not needed after this fix.** Tests settle each thing that moves. A contrast with singleton ids equals the named estimate. The standard error of a small node equals the one at an ordinary scale. A contrast of close doses equals the multiple of the dose blip. A combination takes the label of the same effect fitted directly. The check has one more refusal, and a perfect fit is withheld. No estimate moves, and no interval of a dense or an ordinary thin blip.

## Tests on the scratch copy

- 14 of the new library tests fail on the reviewed source and pass with the fix. The others hold facts that were already true.
- These modules pass: the thin-row rule, leverage, deciding clusters, the model check, the nested mean fit, repeats, support, refutation, memory, history rows, the parity module, clustered results, the small-sample reference and derived arm estimates.
- The design test of the study passes. The four modules with new tests were run again on the final patch (256 tests).
- Two documentation tests fail with and without the patch: a link to the evidence page that is not written yet, and long paragraphs with no recorded judgment.
- The formatter passes. The linter names only the two unused imports that were known.

## What was not checked

- The type checker, which is not installed in the environment used.
- The registered studies, the full suite, the docs build and the notebooks.
- Whether the study's gates pass at the declared sizes.
- Three or more nodes in findings 1 and 5. The code is the same.

The tried fix is `fix.patch`, against `f94d0682`. The probes are beside it.

## State at `7996c4de`

The row pushed this commit while the review ran. The new tests of the tried fix were put on it: 225 pass and 5 fail. Findings 4 and 1, both majors, and finding 9 are closed. The 5 failures belong to findings 2, 3 and 5. The study findings (7, 8, 10) are open.

The tried fix is [fix.patch](evidence-review/fix.patch), against `f94d0682`. Its hunks in `_structural_leverage.py` and `structural.py` need a hand merge at `7996c4de`. The probe scripts are beside it.

## Remediation

All open findings are fixed in d099df35e261 with the tried patch, hand-merged: 2, 3, 5, 6 and 11 in the library and the docs, and 7, 8 and 10 in the study.
