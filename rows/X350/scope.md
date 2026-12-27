# X350 scope

**Problem.** When every follower of a regimen fails by a horizon, but from different causes, no single cause is at a limit, so each cause keeps its ordinary interval. The sum of the causes is at 1. `incidence_total()` prints it with a standard error near 0: .99987 with 5e-6 with `survival_model="hazard"`, and 1 with 4e-18 with the iterated mean. The interval is falsely tight.

**Evidence.** `routes.py total` in [X347's evidence](../X347/evidence-review/routes.py), on cleverly-tmle `e59fdeb8`.

**Proposed repair.** Withhold the total's interval by the rule X347 builds for one cause, read on any event instead of one cause. Check the event-free survival and any contrast of totals by the same rule, on both survival models.

**Severity.** S3. Every such fit reads `experimental`, and the case needs a sample in which all followers fail.

**Why no open row covers it.** X347 decides per cause. X345 leaves the hazard walks alone.
