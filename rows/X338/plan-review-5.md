# X338: review of plan rev 5

**Verdict: amend then implement.** Blockers 0, major 1, minor 5, nits 0. The major finding changes one formula, one test and one sentence of the study. It does not change the rule for a coefficient or a blip.

Read at plans commit `210123dd`, against cleverly-tmle `36e56a91`. No library code of the plan exists. Runs used new seeds. My scripts lie outside the repository and are not kept.

## Verified claims

| claim of the plan | verdict |
| --- | --- |
| The coefficient's curve is the loaded sum of its cells' curves | holds. `identity.py` gives at most 3e-14 again, and `msm:1150`, `msm:1457` and `hazard:5195-5210` build it that way |
| $\hat\beta_j+\bar O_j$ is the one-step estimate at the raw weights | holds for a coefficient and for a blip, with $M$ or $G$, $\beta$ and the residuals held, because the shown first-order curve has mean 0 |
| The blip's omitted curve (section 2) | holds. I rebuilt it from `_prefix:635-643` and `blip:744-757` with observation weights and two visits before the node. The rebuilt shown curve has a mean of at most 2e-9 standard errors. It equals the plan's $R$ of `blipr.py` to 1e-15 on laws H and Q |
| The inner omitted curve | **finding 1** |
| The linear-remainder verdict | holds. No interval is claimed where the bound binds |
| `msmr.py`, `blipr.py` compute what the plan defines | yes: raw against bounded weights, the outcome's scale, $n\bar O^2$ against a variance of one row, and the first-order curve. They have no observation weights, so weights rest on test 2, test 13 and my run |
| Code anchors of sections 3, 6 and 7 | each file:line opened. All are right |
| Section 11 of the results | reproduces, see below |
| "The omitted curve never lowered the variance" | holds in 3,792 more readings |
| The pass probabilities of section 5 | recomputed: .978, .996, .66 (I get .655), .99, .96, .98 and .92 are right |
| Cost | 1.5 to 2 CPU-seconds a pair and 6,000 or 15,000 draws give about 55 CPU-hours. Plausible |
| Numbers of sections 0 to 2a | each has a source in the results, or in X340's results for C9 |

**Reruns** (coverage, unclipped, withheld).

| cell | plan | new seeds |
| --- | --- | --- |
| C1, `always:S1` | .840, .930, 1.00 (200) | .864, .944, 1.00 (450) and .840, .920, .98 (100) |
| C3 | .833, .958, 1.00 (24) | .833, .944, 1.00 (18) |
| C4, `never` | .900, .983, 1.00 (60) | .860, .980, 1.00 (150) and .733, .883, 1.00 (60) |
| S4, `first` | withheld 0 of 60 | withheld 1 of 210 |
| C6, W | .700, .950, 1.00 | .733, .950, 1.00 (60) |
| C7, W | .750, 1.000, 1.00 | .683, .950, 1.00 (60) |
| C8, W | .186, .971, 1.00 | .200, .983, 1.00 (60) |
| E1 | .950, .979, .59 | .970, .970, .67 (100) |
| E2 | .950, .969, .42 | .950, .950, .32 (60) |

**Attempt to break the rule.** Three visits, features 1 and W at the third, censoring before it at two visits, observation weights, GLM learners, and an outcome model that leaves out a squared term in three of four laws. Ten law and bound pairs, 90 draws each, 1,800 readings. The plan's $R$ shows 253 of them. They cover .925, and the unclipped fit covers .925 on the same draws. Every case that misses because of the bound (coverage .37 to .83, bias up to 2.2 standard deviations) is withheld in at least .99 of the draws. No break found.

## Findings

### 1. Major: the inner omitted curve holds the wrong matrix, so it withholds sound intervals and its `bound_ratio` is not a ratio of standard errors

Section 2 sets $O^{in}=r\,(D^{in}+\sum_c\ell_cO_c)-D^{in}$. Here $\kappa$ is part of the projection weight, so it is also in the matrix $J=P_n w\kappa\varphi\varphi^\top$ that the inner coefficient inverts. The formula raises $\kappa$ in the score and leaves the clipped $\kappa$ in $J$. A common factor in $\kappa$ then looks like a missing variance, although it cancels from the estimate. This does not arise for a blip, whose $G$ estimates the same matrix at both bounds.

*Witness.* Retention before visit 2 is a constant .3, the treatment is a fair coin, bound .45, 6,000 rows, GLM learners, 150 draws. $\kappa$ is close to constant, so the inner coefficient estimates the blip's own number at any bound.

| term | inner coverage of the blip's truth | unclipped blip | $R$ of the plan, withheld | $R$ with $J$ at the raw weight, withheld |
| --- | --- | --- | --- | --- |
| 1 | .933 | .933 | .660, 1.00 | .997, 0 |
| W | .953 | .953 | .658, 1.00 | .993, 0 |

The blip itself covers .793 and .867 there and is rightly withheld. So the reasons in section 2 ("their interval is right for another number") and section 9 ("that number changes with the bound") are false on this law. On the study's own cells the two versions read:

| cell, term | $R$ of the plan, withheld | with $J$ at the raw weight, withheld | inner covers the blip's truth |
| --- | --- | --- | --- |
| C7, 1 (24 draws) | .446, 1.00 | .974, .125 | .958 |
| C7, W (24) | .392, 1.00 | .862, 1.00 | .917 |
| C8, 1 (30) | .576, 1.00 | .739, 1.00 | .867 |
| C8, W (30) | .342, 1.00 | .469, 1.00 | .567 |

So gate "rule withholds" on I1 passes partly for the wrong reason: the plan's formula also passes where nothing is wrong. The error is on the safe side. The corrected ratio was never lower than the plan's in 1,800 readings.

**Fix.** Use the matrix at the raw retention, with $J_r=P_n\,w^{obs}r\,w\kappa\sum_c\varphi_c\varphi_c^\top$:

$$O^{in}=J_r^{-1}J\,r\,(D^{in}+\textstyle\sum_c\ell_cO_c)-D^{in}.$$

A raw retention of 0 keeps the rule of test 8, with $J_r$ built on the finite rows. C7 and C8 for W stay withheld in every draw, so I1 stands and now tests the right thing. Add to test 13 the frame with a constant retention under the bound: the blip is withheld, and the inner coefficient has $R$ near 1 and is shown. Control: $J$ in place of $J_r$. Correct the reasons in sections 2 and 9, the near-cut comparison and the docs line: an inner coefficient is shown beside a withheld blip when the clipping does not move what it estimates. In the 87 readings of my four laws that only the corrected ratio shows, the inner interval covers the blip's truth in .885 and the unclipped blip in .862. So the correction does not break the accepted rule that the inner fit must not show an interval for a number that the blip withholds because it is wrong. If the owner wants the inner coefficient withheld whenever $\kappa$ is clipped, write that as its own condition, and do not report it as `bound_ratio`.

### 2. Minor: the pilot does not look at the share withheld, and the red reading of that gate is too strong

The gate asks for .99, with a pass probability of .53 at a true share of .99. C2 and C3 rest on 24 draws each, which puts the 99% lower limit of their share at .80. Two of my 750 draws of C1 were above the cut (.969 and .959), against none of the plan's 200, so the share is not 1. Such draws have few followers in the clipped cell, which section 2 names as a limit of the ratio, and not a defect of the code. The remedy "the draws or the rows rise" also fails for draws: more draws cannot pass a true share under .99.

**Fix.** Add a fourth pilot rule: a C or I1 cell whose share withheld is under .994 gets more rows or a larger bound. Say that a red gate is first read against the unclipped fit on the shown draws: if that fit misses there too, the cell is thin and goes back to the design review.

### 3. Minor: C1 to C3 start under the pilot's own line for the reference

The unclipped `always:S1` at 12,000 rows covers .937 over the 750 draws of the plan's probe and mine. The pilot rule asks for .94, and the pass probability at .937 is .85 for each of three cells on correlated laws. The pilot will most likely send law F back for more rows.

**Fix.** Start law F's two-plan model at a larger size, for example 16,000 rows, or budget a second pilot for it. Check that the share withheld stays at 1.

### 4. Minor: `floor_status` enters the replay's exact comparison

`_fitted_replay_matches` (`estimator:15214`) compares every field of `MSMRegimenFit`, so the new field must be the same in the fit and in the replay. `_msm_estimates` computes it, and the working-model fits are frozen and already built. So the call must return the updated fits, and both callers must store them. On main the replay call (`estimator:14986`) passes neither `design` nor `family`, so a bound curve of an `msm=` fit with `id=` is refused today with `longitudinal_replay_fitted_bound_mismatch`, at 20, 39 and 60 clusters. The X54 branches pass a `scope` there, which should repair it. The plan claims clusters and the replay, and test 10 has no clustered frame.

**Fix.** Say in the `_msm_estimates` row that it returns the fits with `floor_status`, and that fit and replay store them. Add a clustered `msm=` frame at 20 and 60 clusters to test 10. If X54's code does not repair the refusal, repair it in this row.

### 5. Minor: a blip coefficient's support record and reference follow the fit's status

`blip._estimates` builds one `support` and one `reference_df` from the fit's status (`blip:1772-1773`) and gives them to every coefficient. A support record reads the final status (`influence._record_of`), and the means build it for each estimate (`_support_of(classification, status, reference_df)`). The plan's row for `blip:1764` names only the status and three fields. A withheld coefficient would keep the record of a shown interval.

**Fix.** Add to that row: `support_for(classification, own, df)` at each coefficient's own status. Assert in test 13 that a withheld coefficient's record equals that of a fit with that status.

### 6. Minor: the list for the census misses two studies

`in_sample_design_width_longitudinal` fits `msm=` (`_design_width_longitudinal_law.py:470`, `:540`) and reads `estimate.ci`, which raises on a withheld coefficient. `hazard_multinode` fits a logit working model (`hazard_multinode_law.py:514`) at the bound .001 (`canonical_hazard_multinode.py:93`). Neither is in the list of section 5.

**Fix.** Add both, and build the list from a search for `MSM(`, `msm=` and `BlipProjection(` in `tests/studies` when the census runs.

## Checks with no finding

- **The coefficient's rule.** The first-order curve, the held matrices, the zero test and T2 are consistent. Links other than the identity enter through `projection.jacobian` and `weighted_design`.
- **Raw zeros of the blip.** The marked-row solve gives $R=0$ to the right coefficients. Rows whose event came before the node have a residual of 0 in `target_prefix`, so they add nothing.
- **Tests.** Each part of the blip's omitted curve that can vanish has its own frame and control. The missing one is in finding 1.
- **Study.** On E1 and E2 the clipped and the unclipped fit agreed on coverage in every shown draw of my runs, so the paired limit is within reach. The shown intervals never move a cell, so the pilot cannot tune the result. The identity check is declared as a code guard.
- **X340's interface.** It files the cells' curves for iterated-mean, `SDR` and hazard fits, and gives `omitted_curve` with a free factor, `omitted_ratio` with cluster codes, and `omitted_curve` and `bound_ratio` on the estimate. Only coefficients carry X319's corrected curve in these fits, so `first_order_curve` belongs in this row, as planned.
- **Routes.** I searched `src/` for `make_estimate(`, `MSMRegimenFit(`, `msm_fits`, `node_fits` and calls of `_msm_estimates`. The builders are `msm:892`, `msm:1457`, `hazard:5209`, `estimator:6985` and `blip:1786`. All are covered. `IPSI` also uses `project_sdr_cells`, and its mode is `"off"`.

## Remediation (plan rev 6)

| # | answer | where |
| --- | --- | --- |
| 1 | adopted: the inverted matrix goes to the raw weight too. The constant-retention law was run again with the corrected formula | sections 2, 3, 9, test 13; results, section 11 |
| 2 | adopted: a pilot rule at .994, and the red cell is first read against the unclipped fit on the shown draws | section 5 |
| 3 | adopted: 16,000 rows. In 200 draws the unclipped fit covers .960 and every draw is withheld | section 5; results, section 11 |
| 4 | adopted | section 3, test 10 |
| 5 | adopted | section 3, test 13 |
| 6 | adopted, and the list is rebuilt by a search | section 5 |
