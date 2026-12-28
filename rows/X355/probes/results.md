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
