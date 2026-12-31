# X412: check an interval on data simulated from the user's own fit

The first of three rows for [cautions](../../guide/cautions.md) (owner, 2026-12-31). Statistical. It has no wait. **Where this page and [the plan](plan.md) differ, the plan holds:** the first version covers yes/no outcomes and independent rows only, prints up to five scenarios, and makes no claim about what the data allow. Library code cited at cleverly-tmle `810f4aeb`.

**`result.check_interval()`** is new and comes first (X412). It draws rows or clusters from the user's data, treatments from the fitted treatment model and outcomes from the fitted outcome model with the fitted effect. It refits the same analysis each time and prints coverage with its simulation error, the failed and withheld refits, and what it assumed. It never prints a pass and never removes a caution.

Today's `refute(tests=("plasmode",))` cannot carry this. On 1,000 rows with 2 events among 77 treated ([call](evidence/refute_call.py), [settings](evidence/refute_default.py)):

| call | result |
| --- | --- |
| no settings | an error: a yes/no outcome needs another outcome process |
| the default yes/no process, risks near one half | passes, coverage 0.948 |
| a process set by hand to resemble the data | fails, coverage 0.882 |

It also refuses weighted fits, learned rules, mediation and dose curves, among others. Each caution prints the command only where it runs, and otherwise points to `CoverageStudy`, for which the user writes the simulation.

**It can reassure falsely, so it reports more than one world.** The second review tried it on a sample whose rarely treated group had no treated member. Simulated from the fitted model it shows 0.95. With a higher risk in that empty group, which the data allow as well, it shows 0.64. So the check runs once on the fitted model and once for each direction in which the data still allow another outcome in the thin group, and prints all. Truth is computed anew in each world, and the counts of requested, failed, withheld and shown refits are printed. Where no such limit exists, as for a cost, it says so.

| caution | what the check can show |
| --- | --- |
| `few_rows`, `few_events`, `poor_overlap` | the effect of the counts, in both worlds |
| `heavy_tail` | the skew of the sample, and never an unseen value |
| `same_rows`, `not_solved` | overfitting and failed steps under the fitted model |
| `limits_bind` | only if it simulates from the propensities before the limit, so it does |
| `few_clusters`, `fixed_weights` | nothing in the first version: it needs a model of the dependence within clusters, or of the weights. It says so and does not run |
| `experimental` | nothing about the missing theorem |

The first version covers one-visit fits with independent rows. Others come when a user needs them. No check sees a missing confounder.

## What the plan settles

1. The generator: rows from the user's data, treatment from the propensities before any limit, outcomes from the fitted model with the fitted effect. The truth in each world, computed apart from the fit.
2. Which people form the thin group, and how far the data let its outcome move. An empty yes/no cell allows both 0 and 1. A cost may have no limit, and the output then says so.
3. The report: requested, failed, withheld, shown and covered counts, coverage of shown intervals and of all draws, simulation error, and what was assumed.
4. Which fits it runs on and which it refuses, with a reason. How it stands beside `refute(tests=("plasmode",))` and `CoverageStudy`, so that a user meets one way and not three.
5. Its time on an ordinary fit, and the default number of draws.

## Gate

An independent challenge of the plan. On the known failing laws it reports low coverage in at least one of its worlds, the empty group ([script](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X411/evidence/independent-review/check.py)) among them. On ordinary laws it is near nominal. It touches no estimate, standard error or interval.
