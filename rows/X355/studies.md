# X355 replay of the registered studies

The stopping rule of [the plan](plan.md), section 5: which registered results could the new withheld interval turn? No study was rerun. The samples were drawn again from their registered seeds and fitted by the studies' own functions.

**Result.** One passing cell turns, at 8 clusters in `few_cluster_longitudinal_designs`. It moves no floor. No other verdict turns. The coordinator was told on 2026-12-28, and the committed result stands with a note.

## Studies without an empty history

[studies/replay.py](studies/replay.py) fitted the first samples of every cell. "Smallest count" is the smallest number of units that hold a treatment pair (history, level) the policy uses. A count of $m$ means a chance near $e^{-m}$ that the pair is empty in one sample. No share was above 0, no interval was newly withheld, and no fit gave the new at-risk warning.

| study | cells | cells where a plan draws | samples fitted there | smallest count |
| --- | --- | --- | --- | --- |
| `band-t-reference-stochastic` | 3 | 3 | 5 | 137 |
| `categorical-incremental` | 16 | 6 | 12 | 336 |
| `hazard-mtp` | 29 | 29 | 54 | 78 |
| `hazard-multinode` | 154 | 106 | 121 | 39 |
| `hazard-time-varying-multinode` | 14 | 14 | 27 | 26 |
| `hazard-time-varying` | 22 | 4 | 7 | 583 |
| `in-sample-design-width-longitudinal` | 58 | 5 | 10 | 454 |
| `inverse-weight-calibration-longitudinal` | 24 | 4 | 8 | 62 |
| `learner-assessment-longitudinal` | 50 | 10 | 20 | 32 |
| `longitudinal-incremental-dropout` | 9 | 9 | 13 | 321 |
| `longitudinal-incremental` | 16 | 16 | 31 | 214 |
| `longitudinal-mtp` | 5 | 5 | 10 | 36 |
| `longitudinal-repeated-ipsi` | 11 | 11 | 22 | 107 |
| `mtp-boundaries` | 21 | 21 | 36 | no categorical visit |
| `mtp-density-tails` | 60 | 3 | 3 | no categorical visit |
| `mtp-policy-variance` | 33 | 33 | 50 | no categorical visit |
| `mtp-pricing-censored` | 8 | 8 | 14 | no categorical visit |
| `mtp-pricing` | 30 | 30 | 50 | no categorical visit |
| `mtp-tuning-extensions` | 16 | 16 | 25 | no categorical visit |
| `mtp-tuning` | 14 | 14 | 22 | no categorical visit |
| `option-ratio-trim-hazard` | 17 | 17 | 34 | 577 |
| `refuter-calibration-band` | 5 | 2 | 4 | no categorical visit |
| `refuter-calibration-longitudinal` | 16 | 2 | 4 | 113 |
| `sequential-baselines` | 7 | 4 | 8 | 243 |
| `stochastic-categorical-ltmle` | 18 | 18 | 36 | 32 |
| `vector-mtp` | 31 | 21 | 31 | no categorical visit |

A visit with a continuous or a mixed dose has no unseen level, so the share is 0 by construction. The placebo cells of the two refuter studies cannot run on main today ([X368](../X368/scope.md)). Their other cells and their unmodified laws were read.

No plan draws in the cells of these studies: `band-t-reference-held-out`, `band-t-reference`, `canonical-stratified-msm-identity`, `cumulative-bound-rate`, `default-simultaneous-bands`, `learner-assessment-families`, `longitudinal-calibration`, `longitudinal-repeated-crossfit`, `mediation-incremental`, `option-ratio-trim`, `parametric-gformula`. For the parametric g-formula that holds for its LTMLE comparisons, because the rule does not read the estimator itself. Studies of one treatment do not reach the longitudinal routes (plan section 5).

## Long-horizon studies

[studies/tail.py](studies/tail.py) computes each cell's chance of an empty history from the law. Every registered sample of the cells that could lose an interval was then drawn again.

| study | cell | samples | empty history | newly withheld | the gate |
| --- | --- | --- | --- | --- | --- |
| `long-horizon-ltmle` | calibration, `policy__k5` | 6,000 | 5 | up to 5 | stands: coverage limits .943 to .957, band .92 to .98 |
| | targeting necessity, `policy__k5`, targeted and untargeted | 2,000 each | 1, 1 | up to 1 each | stands |
| | support loss, `policy__k5`, n = 4,000 | 2,000 | 2 | up to 2 | a diagnostic without a verdict |
| `long-horizon-sdr` | calibration, `binary_policy__k5` | 8,000 | 3 | 2 | stands: .938 to .951 |
| | censoring and policy necessity, `binary_policy__k5`, declared | 2,000 each | 1, 1 | up to 1 each | stands |
| | support loss, `binary_policy__k5`, n = 4,000 | 2,000 | 2 | up to 2 | a diagnostic without a verdict |
| | `sdr_policy_k5`, `mix` against `taper` | 1,200 | 84 | 0 (30 with rev 9) | stands |
| `long-horizon-categorical-ltmle` | all | | at most .3% of the samples of a cell | none expected | stands |

## `few_cluster_longitudinal_designs`

[studies/few_cluster.py](studies/few_cluster.py) drew all 8,000 registered samples of each design, size pattern and number of clusters with two or three visits, and fitted each one that has an empty history with the study's four fits. [studies/few_cluster_keys.py](studies/few_cluster_keys.py) drew the samples behind the other passing cells: one visit, and the step latent. A newly withheld interval counts as a miss, at the look that decided the cell. [studies/few_cluster_margins.py](studies/few_cluster_margins.py) reads the study's own bound again.

One cell of the passing ones turns: the in-sample mean of the stochastic plan in `k3_l3_none_end`, estimated treatment model, unequal clusters, 8 clusters. It loses 4 of 8,000 intervals. All four covered the truth. The lower limit goes from .9004 to .8999 against .90. The floor of this mean is 10. Its cells at 7 clusters, and at 8 and 9 equal clusters, already fail in the committed record.

All 380 design, size pattern and cluster-count sets are done. 3,706 estimates in them would be withheld. 143 passing cells lose at least one interval before the look that decided them, and the cell above is the only one whose limit crosses .90. Among the cells of `few_cluster_keys.py`, 10 have a sample with an empty history and none could turn. No cell passes its allowance for lost fits.

The committed result stays, with a note on the evidence page and a row in `tests/canonical/recorded-before.md`.

## `few_cluster_longitudinal_msm`

The study waits for a rerun for another reason (X319), and that rerun reads the new rule. [studies/few_cluster_keys.py](studies/few_cluster_keys.py) drew the samples behind its passing cells too.

No sample behind a passing cell has an empty history, so no verdict there can turn.

## Coverage of the intervals that are shown

The [independent review of plan rev 10](https://github.com/esbraun/cleverly-beta-plans/blob/9d252a0b2b294fa4a35d2e0da827b736d224fb81/rows/X355/independent-review-shared.md) reports low coverage of the differences that rev 10 newly shows. On its law the estimate and its standard error rise together (correlation .84 for the means below, .94 for the difference). A rule that reads the shift in standard errors then shows the samples with large standard errors, which have large estimates.

[studies/selection.py](studies/selection.py) asks whether this belongs to rev 10. It reads single means on the same law, to which rev 10 does not apply: policies (.5, q, .9) with a late start q. Seeds 11, 12 and 13, 850 samples each. The error is that of the empty history, in the reviewer's SD.

| quantity | shown of 2,550 | coverage of the shown, error 0 / .3 / 1 | coverage of all, error 0 / .3 / 1 |
| --- | --- | --- | --- |
| mean, q = .042 | 1,746 | .974 / .963 / .923 | .926 / .927 / .924 |
| mean, q = .044 | 823 | .948 / .923 / .843 | .926 / .927 / .923 |
| mean, q = .046 | 115 | .774 / .704 / .496 | .926 / .927 / .919 |
| difference of the reviewer | 293 | .904 / .843 / .662 | .922 / .933 / .927 |

So the loss appears for a single mean under the rule of rev 9 as well, with no error in the empty history. It comes from the cutoff in standard errors, and it is largest where the policy is just past the cutoff and few samples are shown. The coverage of all the samples is what the estimator gives.

Limits: the values of q were chosen to sit near the cutoff, the last four after a first run at .03, .04, .05 and .06 (.04 showed 2,288 samples and .05 none). The outcome is the reviewer's skewed one. This does not say how often such a law is met, and it does not show that the differences rev 10 shows are safe. Whether the finding counts against rev 10 alone or against the cutoff is for the check of the review.
