# Fitted policies and refits that did not converge: declared before the draws

2026-12-30. Script: [open_refits.py](open_refits.py), on a copy of cleverly-tmle `3e2fe8ff` with [held.patch](held.patch) and **without** the convergence step, so every interval that the step would hide is seen. Seeds 1 to 24 were used to find errors of the script and to count how often the case occurs. No coverage was read from them, and they are not used.

**Question.** [X393](../../X393/independent-plan-review-check.md) finds for fixed plans that hiding an interval because some refit did not converge mostly hides sound ones. Item 3.5 and test T7 of the [plan](../plan.md) do that. Do fitted policies need them?

**The case.** The full fit converged, at least one refit did not, and the held jackknife shows an interval. The user gets no warning. "Silent" below. If the full fit did not converge, it says so itself.

**Designs.** One visit, half of the rows treated, whole-cluster folds, two of them. The step takes the arm with the lower training risk. The error is against each sample's own target.

| design | clusters of rows | risks of the two arms | setting | samples | part of the decision |
| --- | --- | --- | --- | ---: | --- |
| cap-apart | 20 of 8 | .55, .35 | `step_bound=.1, max_iter=5` | 1,000 | yes |
| bound | 12 of 12 | .32, .08 | node bound .03, the design that X393 reported (23 of 36 covered) | 800 | yes |
| bound-rare | 12 of 12 | .32, .05 | node bound .03 | 800 | yes |
| rare | 12 of 12 | .08, .08 | default | 400 | no: a tie |
| cap | 20 of 8 | .45, .45 | as cap-apart | 400 | no: a tie |
| bound-tie | 12 of 12 | .08, .08 | node bound .03 | 400 | no: a tie |

At a tie the held interval covers less for another reason (section 1 of the plan), so those designs are reported and decide nothing. Each sample is also fitted with the default setting, and with a fixed plan on the second arm. Seeds: from 47000, the same for each design.

**A group is unsound** when its RMS standard error over the RMS error is under .90, or its coverage is under .90. Groups under 60 intervals are not judged. If "bound-rare" or another design has fewer silent intervals than that, it is reported and does not decide.

**Decision, for fitted policies only.**
- *Keep* 3.5 and T7, limited to estimates that read a fitted policy, if the silent intervals of the judged designs are unsound in more than half of their number.
- *Take a narrower rule to the coordinator* if one kind of setting (the cap or the node bound) is unsound and the other is sound. The plan then keeps neither until that is decided.
- *Take them out* otherwise, and state the limit in the docs as X393 does.

**Run on 2026-12-30** as declared, all 38 parts, no fit raised. No judged group is unsound: [results](results.md), item 13. Decision: take them out.
