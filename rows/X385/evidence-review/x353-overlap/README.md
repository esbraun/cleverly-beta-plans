# The constant-level rule and the event curves of X353

Independent review, 2027-01-01, from the stop of `thin-node-supplement` in the first replay run.

**Finding, major, for the plan.** X353 is shipped. In the hazard fit of `LTMLE` it adds a variance for each visit and treatment path in which no follower had the event. This row withholds the mean when such a path is the last visit's level, so it takes away most of the intervals that X353 has widened for rules and stochastic plans. The plan counted this price on [one law of event curves](../../plan.md#1-scope) before X353 merged. The reasoning of the two exceptions, for [differences](../x334-overlap/README.md) and for [ratios](../x352-overlap/README.md), holds here too: the interval already pays for what the level hides.

**How much.** The finished build (`ed1d27b3`) on the first 100 registered draws of each cell, at its gated visit ([script](withheld.py), [output](withheld.txt)). "Widened" means that a path has no event and main shows an interval. Coverage is from the committed rows, on all registered draws that are widened and that the rule flags at some visit ([script](coverage.py), [output](coverage.txt)).

| cell, visit | widened in 100 draws | of these, hidden now | covered by main's interval | lower 99% limit |
| --- | --- | --- | --- | --- |
| `light`, 3 | 59 | 43 | .964 of 1,472 | .950 |
| `rare`, 3 | 70 | 35 | .957 of 2,871 | .946 |
| `rare_mid`, 3 | 73 | 42 | .952 of 4,418 | .943 |
| `rare_high`, 3 | 80 | 45 | .989 of 1,870 | .981 |
| `rare_low`, 3 | 94 | 78 | .992 of 2,272 | .985 |
| `rare_zero`, 3 | 100 | 100 | 1.000 of 2,365 | .998 |
| `unequal`, 1 | 22 | 22 | 1.000 of 693 | .992 |
| `swapped`, 1 | 19 | 19 | 1.000 of 485 | .989 |

No other draw loses an interval. With hidden intervals as misses, every coverage gate of these cells turns red, and the gates on the width and the gain lose their subject. That is the stop of the replay. It is right, and it is no fault of the replay.

**Where main's interval is weaker.** At visits that the study only reports: `swapped` at visit 2 (.875 of 1,327) and `unequal` at visit 3 (.852 of 1,988). In `wrong_treatment_model` nothing covers, with or without a constant level, because the estimate is biased.

**What the revision should decide**, together with the ratios:

1. Keep the interval of an event-curve mean of the hazard fit when **each** of its constant levels is a cell that X353's supplement pays for on this estimate (`NodeVariance`, with its reach and not only the binomial part). A level that the supplement does not reach still withholds.
2. Not open to this exception: costs and other outcomes that are not yes/no, iterated means, the one-visit fits, and working models. The supplement there is for a whole node and not for a level. [X387](../../../X387/scope.md) keeps them.
3. Explain `swapped` at visit 2 and `unequal` at visit 3 first. If the constant level is what fails there, the exception needs a limit that catches it. If an earlier visit or few events cause it, as in draws without a constant level (`unequal` at visit 3 covers .56 in those), it is not this row's defect.
4. A difference, ratio or function of such means follows the means: if both means show, nothing is withheld.
5. Screen on fresh draws given a constant level, with the failing yes/no laws of the [scope](../../scope.md) carried over to a hazard fit: four treated followers of risk .5 with a high weight.

**If the screen fails**, the rule stays as it is for event curves. The study's page and ledger line must then say that its verdicts no longer hold for what the package shows, and X387 starts with these laws.
