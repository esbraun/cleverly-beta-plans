# X401: a working model of `SDR` never reads that a visit had no event

Opened on 2026-12-30 by the independent plan review of X382. Checked on cleverly-tmle main `fcae02df`.

**What is wrong.** When no follower of a regimen has the event at the last visit, `SDR` withholds that regimen's risk and its difference
(`constant_node_plugin`), because the curve holds no variance for that visit. With `msm=` the same difference is a coefficient, and
it is shown: `project_sdr_cells` (`longitudinal/msm.py:1480`) projects the curves and never asks `constant_nodes`. Weights play no part. In the 14 samples of
[X382's screen](evidence/ordinary.py) 10 of 14 are shown with the rows of weight 0 and the same 10 without them (`sparse_arm_plugin` withholds four).
`IPSI` working models use the same builder.

**`LTMLE` goes the other way.** One such visit refuses the whole working model (`msm.py:718`), also the coefficients that do not read it. With
rows of weight 0 that hide the visit it reports instead, in 14 of 200 ordinary samples: the intercept with its interval, the difference as `separated_score_plugin`.

**Severity.** S3. No weights, a difference that reads such a visit, shown intervals only ([script](evidence/cover.py)):

| rows, share treated, hazards of the treated | folds | covers |
| --- | --- | --- |
| 600, half, .2 then .01 | 1 | 251 of 263 |
| 2,000, half, .2 then .002 | 1 | 190 of 200 |
| 2,000, half, .2 then .002 | 5 | 56 of 60 |

All read `experimental`. No design was found that fails or reads `supported`; look for one first.

**The work, after X385 merges.** [X385](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/plan.md) section 2.2 withholds a coefficient that reads a constant level at the horizon among its own rows, so
it may close the `SDR` and `IPSI` half. Check a whole visit without an event, with a yes/no event curve: its sentence on whole nodes could be read as leaving that case out.
Then, for what is left:

1. Withhold only the coefficients that read the constant visit, and name the visit whose variance is missing.
2. For `LTMLE`, keep the coefficients that do not read it in place of the refusal. That changes a refusal, so it needs its own argument for the pooled fluctuation.
3. Read the visit on rows of positive weight, as X382 does elsewhere, once step 2 no longer costs a coefficient.

Earlier visits without an event are part of this row since X386 closed (2026-12-31): look for a law in which the interval fails before changing anything. Its finding is in [X386](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X386/scope.md).
