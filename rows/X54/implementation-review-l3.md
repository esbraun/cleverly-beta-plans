# X54 part S-l3: implementation review of the registration

Reviewed change: cleverly-tmle `102bf605...ba354396` (branch `claude/x54-l3-register`). A reviewer in a fresh context read the change, the record and the page. **No measured floor and no cell verdict changes.** The fixes are in `25364f4d` and `222d9505`.

| # | finding | severity | fix |
| --- | --- | --- | --- |
| 1 | a coefficient reads its measured floor when `g_bounds` clips heavily, because an `msm=` coefficient has no truncation status | major | such a coefficient reads 40 |
| 2 | a term that varies only between clusters takes the floor, though its coefficient is learned from one point per cluster | major | the whole model reads 40 |
| 3 | a coefficient equal to the contrast of two rules or densities takes a floor that S-l2 does not give that contrast | minor | it reads 40, reason "two non-static regimens" |
| 4 | the page counts every lost fit as a refusal for one outcome value | minor | 187,912 lost: 187,492 so, 254 with no follower in a training fold, 166 GLMs that did not converge |
| 5 | the page says the hazard and isotonic fits read 40; `LTMLE` refuses them with `msm=` | minor | text |
| 6 | a coverage range on the page ends at 0.979; it is 0.976 | minor | text |
| 7 | the share of the study's own fits outside the entries is stated too exactly | minor | re-measured, stated roughly |
| 8 | status messages name X54, whose part (l) is delivered | minor | F28, in the messages, the records and `inference.md` |
| 9 | no test of curve, cross-fitted and log-link models with the shipped tables | minor | tests |
| 10 | the plan bounds are looser than S-l2's for some designs | minor | the stricter of the two |
| 11 | two chained sentences in `evidence.md` | nit | text |

## Evidence for 1 and 2

`diag/l3-register/scope-sims.py`, run from a checkout of the branch. In-sample `LTMLE`, estimated mechanisms, identity link, equal clusters of 40.

| case | clusters | draws | coverage | SE / SD |
| --- | --- | --- | --- | --- |
| 1: `k3_l2_censored_end`, `g_bounds=(0.1, 1)`, two plan coefficients | 30 | 400 | 0.84, 0.81 (of the coefficient's own mean, so without its bias) | 0.73, 0.67 |
| 2: `k2_l2_none_end`, covariate drawn by cluster, main effect and product with the plan | 6 | 1,200 | 0.80, 0.82 | 0.55, 0.57 |
| 2, the same | 20 | 600 | 0.91, 0.93 | 0.94, 0.92 |
| 2, the covariate drawn by row | 6 | 600 | 0.92, 0.94 | 0.82, 0.85 |

`diag/l3-register/scope-share.py` gives the shares of finding 7: 41%, 45%, 39% and 8.5% of the fits that ran read 40 at 6, 9, 12 and 39 clusters. `replay.py` refitted two draws of 640 keys on the registered code: 65,740 values, all equal.

## Left for another row

- From 40 clusters up, and without clusters, an `msm=` coefficient still shows its interval with no truncation label. This is older than the change.
- Point-treatment `msm_*` and `cate_projection` estimates may share gap 2, and do not read unequal `weights=` in the working model. Not measured.
