# X339 Point working-model floors do not read unequal weights or site-level terms

Fix, S3. Opened on 2026-12-25 from the review of X54's S-l3 record.

## Finding

`point_estimand_kind` (`src/cleverly/estimators/_estimand_kinds.py`) places a coefficient of `TMLE(msm=)` or of a projection by its link and its number of terms alone. Study `few-cluster-point-estimands` measured one model, with equal weights and a covariate that varies within clusters. So a model with `weights=`, or with a covariate that has one value per site, reads a floor that no study measured for it. `LTMLE` coefficients leave their floor in both cases on the X54 S-l3 branch (cleverly-tmle `claude/x54-l3-register` @ 25364f4d).

## Evidence

In-sample `TMLE`, GLM learners, clusters of 40, binary outcome, a covariate V with true effect 0 ([script](evidence/site.py)). 800 to 1,500 draws a cell. "Site" is one value of V per cluster.

**X319 closes most of the site-level gap.**

| clusters | coefficient | before X319 | with X319 (`482e8188`) |
| --- | --- | --- | --- |
| 9 | `cate_projection[V]` | .888 | .952 |
| 9 | `msm[V]`, identity | .858 | .931 |
| 30 | `cate_projection[V]` | .912 | .943 |
| 30 | `msm[V]`, identity | .913 | .938 |

With X319, from 9 to 40 clusters, `cate_projection`, `log_crr_projection` and the logit coefficients of a site-level V cover .943 to .971. `msm[V]` with the identity link covers .922 to .939. Below its floor of 40 it is labelled, and at 40 it is not (.927).

**Unequal weights are what remains.** With `weights=exp(W)`, W standard normal, and X319:

| link | V | clusters | `msm[V]` | `msm[aV]` | label |
| --- | --- | --- | --- | --- | --- |
| identity | site | 12 / 30 / 40 | .880 / .920 / .923 | .937 / .925 / .935 | below the floor at 12 and 30; mostly sparse rows at 40 |
| identity | row | 12 / 30 / 40 | .914 / .911 / .934 | .938 / .926 / .944 | the same |
| logit | site | 12 / 30 / 40 | .921 / .948 / .938 | .934 / .941 / .936 | below the floor at 12; at 30 and 40 many `msm[aV]` fits have none |
| logit | row | 12 / 30 / 40 | .928 / .917 / .937 | .948 / .933 / .949 | the same |

## Severity: S3

After X319 the shortfall is at most a few points where no label is shown (.93 to .94 at 30 clusters or more). The larger misses are already labelled. The floor still claims a measurement that was not made.

## First step

Wait for X319 (#1316) and X54 S-l3 to merge. Then repeat the table for stacked TMLE and cross-fitted DR-TMLE, which have `cate_projection` floors of 30 and 20. Only stacked TMLE with a site-level V was tried here (.956 at 15 clusters and .942 at 30, 500 draws).

## Acceptance criteria

- A coefficient of a model with unequal weights, or with a term that only varies between clusters, reads no measured floor, as for `LTMLE`, or a study measures it.
- The two estimators share one check of the design.
- A test for each condition fails without it.
