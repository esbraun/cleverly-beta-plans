# X386: an earlier visit without an event is not seen by the iterated-mean event curve

Opened on 2026-12-30 from the plan of [X385](../X385/plan.md). Checked on cleverly-tmle main `3447345d`.

**What is wrong.** `constant_nodes` (`longitudinal/sequential.py:5257`) finds a visit without an event from the target of its regression. At a visit before the horizon that target is $Y_t+(1-Y_t)\bar Q_{t+1}$, which varies with the later prediction also when no follower had the event at visit $t$. So the visit is not found, its event variance is missing from the standard error, and the interval is shown. The hazard fit finds the visit and adds the supplement. The IPW baseline finds it and withholds. The page [a node with no event](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/longitudinal-tmle.md) says that such a node has a constant regression, which holds for the horizon's visit only.

[early.py](../X385/probes/rev1/early.py): a static regimen, 400 rows, two visits with a hazard of .01 each, 342 of 3,000 draws without an event at visit 1 and with one at visit 2.

| fit | finds the visit | standard error | covers |
| --- | --- | --- | --- |
| `LTMLE` iterated mean, `SDR` | no | .007 | .997 |
| `LTMLE` hazard | yes | .012 | 1.000 |

**Severity.** S3: the standard error is too small, but the interval covered in this law, because its logit scale is wide near 0. A law in which it fails is not known. Look for one first.

**The same for a treatment level.** X385 withholds a mean when a level has no event at the horizon's visit. A level without an event at an earlier visit has the same gap, in both survival models. Withholding every such mean would take most intervals of a fine grid away, so a share or a bound is needed there.
