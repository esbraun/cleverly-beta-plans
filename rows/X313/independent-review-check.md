_Verification of [independent-review.md](independent-review.md), 2026-12-24, by a session that did not write the change. Code read and probed at cleverly-tmle `837c7446` through the shipped API, on private seeds. Line numbers are at that commit._

# X313 verdict

| # | finding | reviewer | verdict | severity here | in an earlier review, or known? |
| --- | --- | --- | --- | --- | --- |
| 1 | fold-evaluated PAF uses one pooled slope | blocker | confirmed | **major** | no |
| 2 | known-score ATT/ATC fold scales in the covariance | blocker | partly: the code is inconsistent, but correctly declared probabilities do not reach it | minor | no |
| 3 | repeated splits drop the count-floor label | blocker | confirmed, but no `supported` label was seen to survive | **major** | no |
| 4 | study unregistered, sparse-arm run blocked | blocker | partly: true of the commit, but tracked work and not a defect | nit | known; mostly done at `23796e78` |
| 5 | df described as that of the bounded variance | major | confirmed, text only | minor | known in the plan; the docs omit it |
| 6 | covariance derivation lacks conditions | major | partly: equal variance is stated, the linear projection is not | minor | no |
| 7 | exact-label gate skips outranked fits | major | confirmed; no such fit occurs in this study so far | minor | in part (raised for the other study) |
| 8 | arm-mean gate pools paired estimates | major | confirmed in principle, no numerical effect here | nit | pooling declared, dependence not discussed |
| 9 | carry proof accepts other runtimes | major | confirmed as described, a declared departure | nit | known |
| 10 | roadmap states the count-floor condition backwards | minor | confirmed | nit | no |

Nothing here changes `clustered-arm-reference` or requires stopping `sparse-arm-support`, R1 or R2. **Fix finding 1 before `few_cluster_point_estimands` (901 core-hours) starts**: that study fits fold-evaluated PAFs.

## 1. Fold-evaluated PAF: confirmed, major

**Code.** `_paf` (`targets/builtin.py:667`) divides by the outcome risk of its own context, which is one fold on a fold-evaluated fit. `arm_counts` computes one `natural` over the whole scope (`_arm_leverage.py:433`), and `_gradient` returns `-1/natural` for every fold (`:318`). The refusal at `tmle.py:4588` lists `rr`, `or`, `msm` and the projections, not `paf`, so the fit runs. The hand slopes (-5, -1.25, against -2) are right.

**Probe.** Real fits, then the shipped `ClusterForm` rerun with each fold's slope in the arm's totals and covariance. With the pooled slope the rebuild gives the shipped multiplier to 1e-9. Ratios are right over shipped.

| law | SE, median (range) | reference df, range | interval width, median (largest) |
| --- | --- | --- | --- |
| 24 clusters of 20, common outcome | 1.000 (0.984 to 1.004) | 0.79 to 1.13 | 1.000 (1.02) |
| 24 clusters of 20, rare outcome, strong cluster effect | 1.000 (0.988 to 1.000) | 0.23 to 1.03 | 1.005 (1.32) |
| 12 clusters of 30, strong cluster effect | 1.000 (0.965 to 1.000) | 0.47 to 1.15 | 1.026 (1.50) |
| 12 clusters, treatment by cluster, rarer outcome | 0.971 (0.943 to 1.261) | 0.97 to 1.00 | 0.971 (1.26) |
| `few_cluster_point_estimands` laws, 10 clusters (8 fit and law pairs, 57 to 60 draws each) | 0.98 to 1.00 (0.83 to 1.09) | 0.32 to 1.29 | 1.01 to 1.03; mean 1.04 to 1.09 (2.36) |
| the same, 20 clusters (25 draws each) | 0.99 to 1.00 (0.93 to 1.05) | 0.42 to 1.35 | 1.00 (1.17) |

So the df moves more than the SE, usually too high as shipped. In 1,500 fits of the third law, coverage was 0.857 shipped and 0.895 with the right slopes. Both are low mainly because the fold average of a ratio is biased at 12 clusters, which is a separate matter. On two other laws coverage moved by under 0.01.

**Why not a blocker.** Every fold-evaluated clustered PAF I fitted reads `experimental`, and the typical error is small.

**Fix.** Give a PAF arm a slope per fold: multiply its cluster totals, and its scale in the working covariance, by `E[Y]/E_v[Y]`. Decide the plug-in covariance at the same time, since that part of the curve carries `1/E_v[Y]` too; the probe left it unchanged. Test against the dense form with unequal fold risks. The smaller alternative is to refuse `paf` with `cv_evaluation=True` and clusters.

**Studies.** `few_cluster_point_estimands` declares `paf` for both `tmle_fold_evaluated` fits (`_plain`, `:246`). It has not started. No study in R1, R2 or R3 names `paf`.

**Independence.** `plan-review-2.md:22` checked the PAF slope and called it "right (`builtin.py:667`, identity scale for a PAF)". It did not consider folds. The plan (`:155`) states `-1/E[Y]`.

## 2. Known-score fold scales: partly confirmed, minor

**Code.** Confirmed. `clustered_leverage` scales the totals by the treated-mass fold weights, then stores the declared-mass shares as `centring` (`influence.py:3675`), and `ClusterForm` derives the covariance scale from those (`cluster.py:1134`). The shipped `ClusterForm` reproduces the example: level 2.2222, df 2.439 against 4.

**Reach.** `cv_evaluation=True` refuses an ATT or ATC unless every cluster holds the same treated (or control) weight (`tmle.py:1255-1345`). If a design fixes that weight, correctly declared probabilities sum to it in each cluster, so the two sets of shares are equal and the error vanishes. Declared probabilities of 0.2 and 0.6 with equal treated counts are therefore a misdeclared design, or a chance tie.

**Probe.** Bernoulli and cluster-assigned treatment with true declared probabilities: all 320 attempted fits refused. The row's own test design (8 of 20 treated per cluster, declared probabilities that vary with x, so misdeclared): SE ratio 0.968 to 1.004, width ratio 0.974 to 1.026. Study law `equal10_crd`: SE ratio 1.000 in all 340 ATT and ATC fits.

**Fix.** Keep the residual fold scale as its own field of `ArmTotals`, and use it for `D_c`. Extend the known-score test to the multiplier and df. No study changes.

**Independence.** Not in any review.

## 3. Lost count-floor label: confirmed, major

**Code.** `combined_leverage` (`influence.py:3616`) keeps the arms of the draw with the largest multiplier. `with_arm_leverage` then reads `record.concentrated` from those arms alone (`_arm_leverage.py:1077`). The plan and docs say the label applies where a cluster holds over half of the arm.

**Probe.** Five splits, treatment by cluster, 440 datasets a law.

| law | estimates with a concentrated draw | reported without the label |
| --- | --- | --- |
| 100 clusters of 20 | 230 | 17 (ATE 4, EY1 1, EY0 1, ATT 11) |
| 80 clusters of 25, stronger assignment | 524 | 55 (ATE 15, EY1 5, EY0 9, ATT 26) |

About 10% lose it: `inference` reads `influence_curve` in place of `sparse_arm_plugin`, and the note is missing. Example, first law, seed 5191, ATE: multipliers 1.77, 1.66 (concentrated), 1.69, 1.38, 1.26. The SE, df and interval are not affected.

**Why not a blocker.** All 3,520 estimates read `experimental` for another reason (no registered row covers repeated clustered fits), so the claim that a `supported` label survives was not reproduced.

**Partly older than this change.** On the same 100 datasets the base commit `b6a1b230` loses 8 of 140 labels and this commit 15. The arm means go from 0 to 6 of 53, because the old rule held a concentrated arm at the largest factor.

**Fix.** Carry a `concentrated` flag and the smallest leverage count over the draws in the combined record, in both `combined_leverage` and the unclustered branch of `_record`. Test a concentrated draw whose multiplier loses. None of the running X313 studies uses repeats.

**Independence.** Not in any review. `plan-review-2.md:115` and `plan-review-3.md:34` call the largest multiplier and smallest df "conservative" and do not mention the label.

## 4. Unfinished evidence: partly confirmed, nit

True of `837c7446`: the registry does not hold the study, and `PENDING["ct_label"]` stops a registered run. Both were deliberate staging. `23796e78`, 50 minutes later, registers the study, publishes its page and its red owner, empties `PENDING` and corrects F44. The 109 `X313-few-cluster-width` keys are plan section 5.3 and close as the reruns land. No PR is open, so nothing was claimed as finished. No fix beyond the row's own plan. Established by reading.

**Independence.** Known: `plan.md` sections 5.2, 5.3 and 8, and `progress.md`.

## 5. The df when the bound binds: confirmed, minor

`_moment_df` reads the unbounded form, and `inference.md:623` calls the result the df "of $V$", which is defined as the minimum. The example's arithmetic is right (0.01, 1.82, 0.02).

**Probe.** Where the bound binds with one common factor, `V` is a multiple of `V_0`, so I compared the shipped df with that of the `V_0` form. Over 60 fits on each of three laws, the bound binds in 98% to 100% of `att - ate` contrasts and in 0% to 95% of fitted ATE, EY1 and ATT estimates. The df differs by 5.6% at most and the t point by 0.6% at most. This does not measure the missing covariance between arms that share rows. Those contrasts read `experimental`.

**Fix.** Text: $d_1$ is the match for the form before the bound, and it ignores the covariance of arms that share rows. No study changes.

**Independence.** Known: `plan.md:144` says "The df of such a contrast ignores the shared rows, and no study covers it: the docs say so", and `plan-review-4.md:103` notes it. The docs do not say so, here or at the branch head, so the text gap is a real find.

## 6. Conditions of the covariance: partly confirmed, minor

`inference.md` does state "independent rows of equal residual variance", and its limits name the working covariance. It does not say that $R_g = U_g - \ell_g\sum U$ is the linear projection, and that a logistic fluctuation has leverage weights with $Q(1-Q)$. The 0.265 and 0.735 are right.

**Probe.** Leverage and variance shares rebuilt with $Q(1-Q)$, 24 clusters, ATE and EY1.

| law | SE ratio, median (5% to 95%) | df ratio, median (5% to 95%) |
| --- | --- | --- |
| like `site24` | 1.001 (0.995 to 1.009) | 0.986 (0.94 to 1.07) |
| rare outcome, strong cluster covariate | 0.994 (0.926 to 1.038) | 1.037 (0.64 to 1.97) |

**Fix.** Two sentences in the docs: exact for a linear fluctuation at one residual variance, an approximation for the logistic one and for a curve that reads a calibrated propensity. No study changes.

**Independence.** Not in any review. `plan.md:112` says "exact under independent rows of one variance" and does not mention the logistic step.

## 7. Outranked fits in the label gate: confirmed, minor

A synthetic row that is below the floor, outranked and without its note passes both `safety` and `label_exact` (0 mismatches). `_ct_label` counts any outranked fit as labelled.

**Effect here: none seen.** On 7,447 `ct_equal100` fits with private seeds no estimate was outranked. The committed F18 summary reports `outranked_below_floor` 0 in 710,000 fits.

**Fix.** Read the label with `clustered_arm_reference.shipped_label`. Do not stop or change the pinned run: when it lands, check that `outranked` is 0 in the 11 clustered cells. If it is, the hole was never used, and the gate can be repaired in the next revision.

**Independence.** In part. `plan-review-3.md:99` raised the same trap for `clustered-arm-reference` ("The shipped label equals ... in every fit" fails if the status is read), and it was fixed there. No review applied it to `sparse-arm-support`.

## 8. Pooled arm means: confirmed in principle, nit

EY1 and EY0 of one fit are not independent, and the two endpoints quoted (0.9484, 0.9739) are right.

**Probe.** 7,447 private fits of `ct_equal100`.

| side | EY1 readings | EY0 readings | fits in both | coverage, EY1 and EY0 |
| --- | --- | --- | --- | --- |
| below 2 | 124 | 126 | 8 | 1.000 and 1.000 |
| [2, 3) | 160 | 142 | 5 | 1.000 and 0.993 |

Few fits enter twice. The design effect is 1.00 on [2, 3), and cannot be computed below 2, where nothing missed. Projected to 12,000 fits the lower ends are 0.987 and 0.983, against a bar of 0.935. Neither arm hides the other.

**Fix.** Report the two arms beside the pooled gate. No rerun, and no change to the pinned run.

**Independence.** `sas/declaration.md:61` declares the pooling ("The sides gate pools the two arm means, as the study's bands do"). The dependence is not discussed.

## 9. Runtime of the carry proof: confirmed as described, nit

`pass` reads only the count and the largest difference (`sparse_arm_support.py:1726`), and `runtime` is overwritten for each unit (`:1711`), so only the last selected unit's versions are compared. The first part is a declared choice; the overwrite is a small reporting fault. Agreement to 1e-9 under another version is stronger evidence of reproduction, not weaker. Established by reading and from the unit test.

**Fix.** Collect the set of runtimes over the units. For the pinned run, read the versions from the units' own `meta` afterwards. Correct the sentence in plan 5.2.

**Independence.** Known: `sas/declaration.md` ("It records the library versions of both sides and reports a difference; the plan asked for equal versions. Agreement to 1e-9 is the test, whatever the versions").

## 10. Roadmap condition: confirmed, nit

The shipped `arm_leverage` on shares (0.6, 0.2, 0.2) gives A = B = 0.44, `concentrated` false and a factor of 2.571. A share over half is necessary and not sufficient. `inference.md` has the direction right. The base commit's roadmap had the same wording, and the branch head still has it.

**Fix.** "Where `1 - 2A + B < 1/2`, which needs one row with more than half of the arm's variance share, ...". No study changes.

**Independence.** Not in any review.

## Not tested

- The size of the missing covariance between arms that share rows (finding 5).
- Coverage of the finding 1 fix on the laws of `few_cluster_point_estimands`; only SE, df and width were compared there.
- Whether the F18 units mix library versions (finding 9).
