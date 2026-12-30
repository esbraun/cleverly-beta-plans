# X382: a node that only rows of weight 0 keep from being constant

Opened on 2026-12-29 from the [review of X347](../../archive/closed/2026-12-29-X347.md), question 1. The defect is on cleverly-tmle main `7a2fd5a9` and older. X347 neither causes nor repairs it.

**What is wrong.** `constant_target` (`longitudinal/sequential.py:5445 on fcae02df`) decides that a node regression is a constant 0 or 1 from every fitted row, also those with observation weight 0. When all followers of positive weight have the same outcome at a node and one of weight 0 has the other, the node does not count as constant. Rows of weight 0 carry no information, so the endpoint decision must agree on the same fitted population.

In [partial_node.py](probes/partial_node.py) (600 rows, 124 of weight 0, no weighted event at visit 2) the risk at horizon 2 is .216535 either way:

| estimator | with the rows of weight 0 | without them |
| --- | --- | --- |
| `SDR` | interval shown (standard error .02634), which leaves out the variance of visit 2 | withheld, `constant_node_plugin` |
| `LTMLE`, iterated mean | withheld, `separated_score_plugin` | interval shown, with the supplement for the constant node (standard error .02745) |

So `SDR` shows an interval that its own rule withholds, and `LTMLE` loses one that it should show. At a last or only visit both withhold, and the iterated mean gives 4e-13 where it should give 0. The hazard fit is right in every case since X347.

**The work.** Count only rows of positive weight on the routes in [the decision](plan.md#1-scope). `git grep "constant_target("` gives 18 calls in `sequential.py`, `msm.py`, `joint.py`, `ipsi.py`, `sdr.py`, `baselines.py`, `frequency.py`, `riesz/longitudinal.py` and `validation/longitudinal.py`. Check each, with training complements and replicate refits, which set weights to 0. Fits without a weight of 0 must stay bit-identical.

**Studies.** `replicate_weight_ltmle` has refits with weights of 0. Count the refits whose decision would change before any code.
