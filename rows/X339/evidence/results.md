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

DR-TMLE (declared mechanism, 10 rows a cluster, 1,000 draws a cell at 20 and 30 clusters): running.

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
| by row, t with 3 df | .957 | running | not run |

## What the planned checks take off an entry

[labelled.py](labelled.py), 500 draws of the design alone, clusters of 40.

| V | clusters | between-cluster term | deciding share below .65 | median share |
| --- | --- | --- | --- | --- |
| row | 15 / 30 | 0 / 0 | 0 / 0 | .96 / .95 |
| t with 3 df, by row | 15 / 30 | 0 / 0 | .25 / .39 | .78 / .71 |
| 50% between | 15 / 30 | 0 / 0 | .21 / .29 | .74 / .70 |
| 90% between | 15 / 30 | 0 / 0 | .97 / 1.00 | .47 / .42 |
| 99% between | 15 / 30 | 0 / 0 | 1.00 / 1.00 | .41 / .37 |
| site | 15 / 30 | 1.00 / 1.00 | 1.00 / 1.00 | .41 / .37 |
| held in 10 clusters | 15 / 30 | 0 / 0 | 0 / 1.00 | .88 / .43 |
| held in 4 clusters | 15 / 30 | 0 / 0 | 1.00 / 1.00 | .33 / .15 |

The bound .65 comes from the study's own draws of W1 ([shares.py](shares.py), 4,000 draws a
count, clusters of 10 or of 2 to 18 rows). The 1st percentile of the share is .652 at 9 clusters and
rises to .749 at 39. At .75, `LTMLE`'s bound, 1% to 7% of the study's draws would leave their entry. At
.65 fewer than 1% do.

## Treatments that the study did not run

[arms.py](arms.py), 32 clusters, in sample. A logit model `(1, a, W, aW)` over three arms and
a CATE projection of one pair of three arms both read the entry 30 without a reason and show no label.
A continuous dose reads the same `msm_logit` entry from the classifier. `few-cluster-point-estimands`
ran both only on two arms.
