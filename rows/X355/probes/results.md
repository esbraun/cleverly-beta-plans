# Probes of the X355 plan

Run on cleverly-tmle main `e5b8b2c1`, Python 3.13, scikit-learn below 1.10. Every script needs `PYTHONPATH` with the checkout's `src`, and `count.py` and `warnb.py` the checkout's root too. `t1.py` also needs `dropped.py`, `policy_arm.py`, `support.py` and `helpers.py` of [X347's evidence review](../../X347/evidence-review/).

| script | what it does | result |
| --- | --- | --- |
| `late.py`, `late2.py` | the late-start law: 3 visits, 5% dropout, main-effect logistic learners. Among units untreated at visit 1, a later treatment raises the hazard, which no sample shows. The policy is .5, then .3 after no treatment and .8 after treatment. True risk .2737 | below |
| `proto.py` | the rule, added to `preflight_policy_support` | used by the others |
| `t1.py` | the rule on the late-start law and on the scope's law | demand 250 (both models), 0 when 15% start late. Scope's law: 28.8 on the hazard model, 0 on the iterated mean. The path demand before the step to units that hold the history was 57.6 |
| `held.py` | one baseline treatment whose level 1 is lost to censoring at visit 2 | demand 276. Horizon 1 has 0 |
| `harm.py` | the late-start law, 150 samples per cell, share of late starts in the policy varied | plan, 2.2 |
| `benign.py` | no fits: largest demand of a missing history when every history is possible. 300 samples per law and policy | plan, 2.2 |
| `benfit.py 150 hazard`, `benfit.py 150 iter` | fits of such laws with a wrong outcome model and the right treatment model | below |
| `benfold.py 250 hazard` | the same on five folds, with the demand of a history missing in some training complement | below |
| `near.py 60` | late starts at 0, .2%, 1% and 3% | below |
| `warnb.py` | the share of section 2.4 | .143 and .168 at visits 2 and 3 for start rates 0 and .2%, .143 and .138 at 1%, 0 at 15%, 0 in `base` and `four` |
| `count.py 60` | demand in the registered laws | 0 in every sample |
| `protoplug.py` | a pytest plugin that turns the rule on | below |

**Late start, 100 samples of 2,000**

| model | late starters | mean estimate | mean standard error | covers | label |
| --- | --- | --- | --- | --- | --- |
| hazard | none | .2210 | .0084 | 0 | `supported` |
| hazard | 15% | .2729 | .0111 | 95 | `supported` |
| iterated mean | none | .2200 | .0084 | 0 | `experimental` |
| iterated mean | 15% | .2729 | .0111 | 95 | `experimental` |

**Sound laws, coverage by largest demand** (`benfit.py`, both policies together)

| visits, n | demand below 5 | 5 to 10 | 10 and more | withheld today |
| --- | --- | --- | --- | --- |
| hazard, 4, 400 | .97 of 249 | 1.00 of 45 | 1.00 of 6 | none |
| hazard, 4, 1,000 | .95 of 292 | 1.00 of 4 | 1.00 of 4 | none |
| hazard, 6, 1,000 | .92 of 190 | .90 of 83 | .89 of 27 | all |

**Five folds** (`benfold.py`, 4 visits, 1,000 fits). Demand below 10 in every fold: 916 fits. Missing in the whole sample, demand 10 or more: 18, all cover. Missing only in a training complement: 66, of which 62 cover.

**Rare late starts** (`near.py`, 60 samples each, in sample)

| start rate | units with the history (no treatment, then treatment at visit 2) | covers | refused by the rule |
| --- | --- | --- | --- |
| .2% | 0 / 1 / 2 to 3 / 4 to 10 | .11 / 0 / .27 / 0 | 1 / 1 / .80 / 1 |
| 1% | all | .72 | .28 |
| 3% | all | .93 | .03 |

**Shipped tests with the rule on** (`-p protoplug`, 34 modules with a policy): 1,818 pass, 3 fail. The plan, section 4, says why.

## Rev 2: the share U and B = U sigma / SE

`proto2.py` computes U (function `reach`) and logs (regimen, U, n) for each regimen with a policy or a tilt. B needs the fit's standard error, and sigma is sqrt(psi (1 - psi)). Scripts that import `late*.py` need it on the path. The tables above belong to rev 1's count.

| script | what it does | result |
| --- | --- | --- |
| `t2.py`, `held2.py` | U on the late-start law, the scope's law and the held visit | plan, 2.2, first table |
| `harm3.py 60 hazard` | the late-start law with the share of late starts varied: bias and coverage by B | plan, 2.2, harm table |
| `cost3.py` | B where every history is possible, no fits, 150 samples per cell | plan, 2.2, cost table |
| `sound.py 80 hazard`, `soundeven.py 40 iter` | fits of such laws with a wrong outcome model: coverage, U sqrt(n) and the share withheld today. B from the saved `se` with sigma = .5 | plan, 2.2, last table |
| `few_holders.py`, `doses.py`, `tilt.py` | the laws of the first review | coverage .64 and .20 (hazard), .56 and .08 (iterated mean) at n = 500 and 2,000; .68 and .78, .55 and .75 at n = 300 and 1,000; .308 and .426. All have B above .5 |
| `rows.py 0 1` | U on the study case of every longitudinal support row (at most 4,000 rows each) | U = 0, but for the five-visit, three-level long-horizon rows, whose registered size is 116,000 |
| `horizon.py 0 1 6` | U in the long-horizon studies at every registered size | plan, section 5 |
| `horizon32.py S2 calibration:policy_vs_ref__k5 40 3`, and `S2 crossfit_overfitting:k5` | the two sizes with U above 0: U sqrt(n) at most .90 and 2.75, B of the mean .27 and .26 times that, of the contrast .09 and .10 times | plan, section 5 |
| `tilt2.py` | a strong tilt of a rare level, then a policy | U .301, by hand .301, coverage .13 of 30 |
| `derived.py` | two policies that differ only in a late start of .01 or .0005: B of the mean, the difference and the ratio | mean .28 and .01, difference 25, ratio 30. `ratio()` covers 0 of 80, `contrast()` .7 and .5 at .01 |
| `clusters.py none_end` and so on | `few_cluster_longitudinal_designs`, `k3_l3` designs, 10 to 39 clusters, 100 samples | plan, section 5 |
| `count.py 40 a` (`b`, `g`, `e`) | the other registered studies | no empty history in any sample |
| `protoplug.py` | a pytest plugin that names the tests whose fits have U of .5 / sqrt(n) or more, and changes nothing | plan, section 4 |

`rows.py` does not reach nine working-model rows (G42), whose cases do not stop at the first fit.

## Rev 8: the share from the fit's own weights

`proto3.py` is the rule of rev 8: the weight before its bound or trim, the two signed terms of a tilt, the held cells. Earlier versions are in git. The numbers of `cost5.py`, `harm5.py` and `horizon5.py` were run with rev 6's version, and `same.py` and `same2.py` found no difference in 84 fits. The scripts below import it and need `PYTHONPATH` with this folder, the checkout's `src` and its root. Where a script of an earlier revision has a successor here, the plan uses the successor.

| script | what it does | result |
| --- | --- | --- |
| `proto3.py` | the mass per unit from the weights or the hazard paths, and $B$ of each mean. On the paths a separate survival model stands in for the fit's hazards | used by the others |
| `detect.py` | $U$ and $B$ on each law of the plan | plan, 2.2, case table |
| `hzl.py 5` | the challenge's law with a covariate after baseline, hazard model (`one_step`) and iterated mean | $U$ .1901, real move .1893, $B$ 6.9, both models |
| `doses5.py 20`, `few_holders5.py 20` | the laws of the first review | every sample flagged; coverage today .70 and .55 (five levels, n = 300), .70 and .70 (1,000); .65 and .65 (rare first treatment, n = 500), .25 and .05 (2,000), hazard and iterated mean |
| `harm5.py iter 40 4`, `harm5.py hazard 30 4` | coverage of the reported limits by $B$, on the late-start law and the challenge's law | plan, 2.2, harm tables |
| `cost5.py iter 25 4`, `cost5.py hazard 12 4` | real fits where every history is possible, reported limits and `supplies_inference`. `sum.py` reads its output | plan, 2.2, cost table |
| `horizon5.py TAG FITSET FIRST LAST` | the registered long-horizon arms, every draw fitted by the study's own call | plan, 5. $B$ of the registered contrast at most .31 |
| `cluster5.py DESIGN DRAWS CLUSTERS` | `few_cluster_longitudinal_designs`, each sample with an empty history fitted by the study's four fits | plan, 5 |
| `htv.py` | `canonical_hazard_time_varying`, three levels | no empty history in 120 samples |
| `tr.py 3` | the challenge's law with bounds of .1 and .2: $U$ against the move | .195 against .196 with an interaction in the earlier regression, .06 and .04 without. Read the column U |
| `bounded.py .25 2000 .98 .1 100` | the fourth review's law with a true share of .059: intervals still shown | 0 of 100. With `500 .98 auto` 19, coverage .95, and with `1000 .99 auto` 13, coverage .69 |
| `tilt_known.py`, `tiltm.py` | the net term of a tilt, with declared and fitted probabilities. `tiltm.py` needs `uw.py` of the check | plan, 2.2, tilt table |
| `ipsicount.py` | the smallest treatment history in the tilt studies | at least 69 rows |

The comparisons of $U$ with the real move of an estimate, for the challenge's law, tilts and working models, are in the scripts printed in [the check of the challenge](../independent-plan-review-check.md).

Scripts of the check of the repeat. Its numbers are in [the check](../independent-plan-review-repeat-check.md).

| script | what it does |
| --- | --- |
| `base.py`, `a1.py`, `a2.py` | the law with three levels, and $U$ against the move for one or two empty levels, unequal weights, random data, five folds |
| `msm.py`, `noise.py`, `decl3.py`, `censcov.py`, `tiltm2.py` | working models over tilts, noise by chance, declared probabilities, holders who are all censored, the plan's tilt table |
| `h1.py`, `h3.py`, `h7.py` | held cells on the hazard paths |
| `t1b.py`, `t1c.py` | ratio trim, in sample and on five folds |
| `same.py`, `same2.py` | rev 6 against rev 7 on the laws without tilts. They need rev 6's `proto3.py` beside them |
| `cl.py`, `cushion.py`, `full.py`, `cluster5.py` | the few-cluster count with composed contrasts, the margins of the passing cells, and all 8,000 draws at 16 clusters |

The scripts of the [fifth review](../plan-review-5.md) are in [bound/](bound/): run from there, with this folder on the path. `cov.py 2000 .01 .1 .4 60` and `cov.py 5000 .005 .1 .4 40` give the harm table, `b3.py 1` the bound at three visits, `mm.py` the working model. With rev 8's prototype the columns `U` and `Ufix` are the same.

| case | $U$ | real move |
| --- | --- | --- |
| three visits, bound of .1, natural course; factors 1, 1, 4; factors 1, 4, 2 | .0341, .1009, .0243 | .0340, .1006, .0242 |
| `cov.py`, n = 2,000, natural course, bounds of .05 and .1 | $B$ 1.8 and 3.0: none shown | covers .30 and .18 today |
