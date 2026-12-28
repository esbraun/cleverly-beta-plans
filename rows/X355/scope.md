# X355 Hazard survival fits accept a policy level that nobody received after an unseen history

Opened on 2026-12-28 by X347 ([second repeat](../X347/independent-plan-review-repeat-2.md), first finding, and its
[check](../X347/independent-plan-review-repeat-2-check.md)). Not triaged.

## Finding

The support check of a stochastic policy (`_check_policy_arm_support`) reads the policy at the treatment histories that units have. The hazard survival model
without covariates after baseline walks every treatment path, also those that nobody took. A policy whose second step depends on the first can therefore
give most of its probability to a level that no follower received, and the fit returns a narrow interval.

On cleverly-tmle `e59fdeb8`, 320 rows, two treatment times, no weights: two learners that agree on every observed row give .378 (.305 to .457) and .476 (.400 to .553).
The law and the script are in [dropped.py](../X347/evidence-review/dropped.py) ("removed").

## What to settle

1. The levels that the policy demands on reachable paths of positive probability, checked against the followers in each training complement and each
   replicate. Refuse, or withhold the interval.
2. How far the check goes. Support of the level at the node is the least. Support given the history is a larger question, and it is the one that positivity asks.
3. Whether fits with later covariates, or the iterated mean, share the gap. The report reproduced it on the hazard model only.

The change adds a refusal or withholds an interval, so the row is statistical.
