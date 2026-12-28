# X339 pilots

At cleverly-tmle `45645f68` (X319 and X54 S-l3 in). [hard.py](hard.py): binary outcome, two
arms, a covariate V without effect, so every coefficient of V is 0. 2,000 draws a cell (coverage SE
.005), clusters of 40 rows. "shown" is the number of draws with an interval. Coverage is among them.
Clusters below the entry, or a status other than `influence_curve`, already carry a label.

## Unequal projection weights, `exp(W)`

| fit | link | entry | clusters | `msm[V]` site / row | `msm[aV]` site / row |
| --- | --- | --- | --- | --- | --- |
| stacked | logit | 15 | 15 | .935 / .937 | .938 / .943 |
| stacked | logit | 15 | 20 | .945 / .927 | .944 / .942 |
| stacked | logit | 15 | 30 | .946 / .926 | .949 / .946 |
| stacked | log | 20 | 20 | .940 / .933 | .944 / .939 |
| stacked | log | 20 | 30 | .938 / .929 | .948 / .947 |
| in sample | logit | 30 | 30 | .944 / .916 | .945 / .946 |

With equal weights the same cells cover .936 to .962. The logit intervals with weights keep the
SE at .90 to 1.02 of the sampling SD.

The same `exp(W)` as observation weights already lowers the effective cluster count: at 15 clusters
no draw is without a label, and the shown intervals cover .963 to .983.

## Terms between clusters, equal weights

| fit | coefficient | entry | clusters | site | row |
| --- | --- | --- | --- | --- | --- |
| in sample | `cate_projection[V]` | 30 | 30 / 39 | .955 / .951 | .945 / .943 |
| stacked | `cate_projection[V]` | 30 | 30 / 39 | .954 / .954 | .942 / .949 |
| in sample | `log_crr_projection[V]` | 9 | 9 / 15 | .981 / .962 | .962 / .956 |
| stacked | logit `msm[V]`, `msm[aV]` | 15 | 15 | .955, .948 | .957, .951 |
| stacked | log `msm[V]`, `msm[aV]` | 20 | 20 | .936, .951 | .954, .960 |
| in sample | logit `msm[V]`, `msm[aV]` | 30 | 30 | .958, .959 | .947, .945 |

`cate_projection[V]` of DR-TMLE (declared mechanism, 10 rows a cluster, 1,000 draws, entry 20): site .959 and
.951 at 20 and 30 clusters, row .947 and .953.

## Harder covariates, equal weights

Stacked logit at 15 clusters (`msm[V]`), in-sample `log_crr_projection` at 15, and in-sample
`cate_projection` at 30.

| V | logit | log CRR | CATE |
| --- | --- | --- | --- |
| 50% of its variance between clusters | .943 | .957 | .951 |
| 90% | .947 | .961 | .950 |
| 99% | .953 | .964 | .951 |
| held in 4 clusters | .974 | .984 | .962 |
| held in 8 clusters | .970 | .975 | .955 |
| held in 10 clusters | .961 | .969 | not run |
| held in 12 clusters | .953 | .970 | not run |
| by row, t with 3 df | .957 | .955 | .945 |

## Skewed covariates, by the share of clusters that decide V

Coverage of the intervals that carry no label today, with the number of intervals ([byshare.py](byshare.py)). V is drawn by row.

| V, fit, clusters | draws | below .5 | .5 to .65 | .65 to .75 | above .75 |
| --- | --- | --- | --- | --- | --- |
| lognormal, in-sample CATE, 30 | 6,000 | .813 (535) | .895 (1,157) | .923 (898) | .923 (235) |
| lognormal, stacked logit `msm[V]`, 15 | 6,000 | .869 (199) | .860 (307) | .909 (372) | .930 (359) |
| lognormal, stacked logit `msm[aV]`, 15 | 6,000 | .879 (330) | .892 (622) | .917 (710) | .951 (673) |
| lognormal, in-sample log CRR, 15 | 6,000 | .830 (147) | .895 (228) | .904 (293) | .928 (345) |
| t with 3 df, in-sample CATE, 30 | 4,000 | .885 (288) | .924 (488) | .922 (734) | .954 (1,675) |

Over all shown intervals, labelled ones included, the same cells cover .933, .964, .958, .966 and .945.

## What each bound of the share takes off an entry

[cost.py](cost.py), share of draws below each bound. W1 is the study's own covariate, on its own laws (1,500 draws). The others have 40
rows a cluster (500 draws).

| V | clusters | .65 | .75 | .85 |
| --- | --- | --- | --- | --- |
| W1, `equal10` | 9 / 15 / 20 / 30 / 39 | .005 / .001 / 0 / 0 / 0 | .061 / .036 / .031 / .011 / .009 | .42 to .60 |
| W1, `unequal_informative` | 9 / 15 / 20 / 30 / 39 | .009 / .005 / .001 / 0 / 0 | .078 / .062 / .033 / .026 / .012 | .32 to .36 |
| normal by row | 15 / 30 | 0 / 0 | 0 / 0 | 0 / 0 |
| t with 3 df | 15 / 30 | .25 / .39 | .42 / .60 | .74 / .90 |
| lognormal | 15 / 30 | .55 / .80 | .83 / .97 | .98 / 1.00 |
| 50% between clusters | 15 / 30 | .21 / .29 | .53 / .74 | .89 / .98 |

[labelled.py](labelled.py), 500 draws: V with 90% or 99% of its variance between clusters, a site V, and V held in 4 clusters fall
below .65 on 97% to 100% of draws. The exact between-cluster check fires on the site V alone.

## Treatments that the study did not run

[arms.py](arms.py), 32 clusters, in sample. A logit model `(1, a, W, aW)` over three arms and
a CATE projection of one pair of three arms both read the entry 30 without a reason and show no label.
A continuous dose reads the same `msm_logit` entry from the classifier. `few-cluster-point-estimands`
ran both only on two arms.

## After the independent challenge (rev 4)

[joint.py](joint.py), a prototype of check C on 32 clusters of 40 rows. "Now" is the longitudinal check at `45645f68`.

| design | now | by SVD, per arm | by SVD, arms together | least share |
| --- | --- | --- | --- | --- |
| `(1, a, W, W + b S)`, S a site sign, b = 1 or 1e-4 | fires | fires | fires | .96 or more |
| the same, b = 3e-5 or 1e-5 | **misses** | fires | fires | 1.00 |
| `(1, a, U, aU)`, U = W + .1 a S | misses | misses | fires | .95 |
| V a site sign, 1% noise in one site | misses | misses | misses | 1.00 |
| V = W; V = 10,000 + W/1,000; `(1, a, W, W2)` | passes | passes | passes | .94 or more |

On 1,000 draws of each of the study's two laws at 9, 15, 20, 30 and 39 clusters, the joint check never fires. The
shares below .75 are 0 for the intercept and `a`. For `V` and `aV` they are .069, .038, .030, .011 and .007 (`equal10`) and .071,
.070, .032, .029 and .012 (`unequal_informative`). The slope of the projection has the same shares.

Coverage of a site sign with 1% noise in one site (`hard.py`, level `bin1`, 2,000 draws, SE about .005), against V by row:

| fit | clusters | site sign | V by row |
| --- | --- | --- | --- |
| in-sample CATE | 30 | .945 | .945 |
| stacked logit, `msm[V]` | 15 | .951 | .957 |
| stacked logit, `msm[aV]` | 15 | .951 | .951 |

`estimate.support.label` of the last coefficient of one CATE projection and one logit model, V by row, in sample and stacked, at 20, 32
and 45 clusters: `experimental` in all 12 fits, whatever the status ("No registered study covers this configuration").
