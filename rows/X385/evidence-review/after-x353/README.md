# X385 against main with X353

Check of section 8, step 1 of the [plan](../../plan.md), by the independent reviewer on 2026-12-31. Library: cleverly-tmle `edd7cb45`. Run `python after353.py CHECKOUT` ([script](after353.py), [output](after353.out)).

**The frozen lists fit, so the build can start.** The text of the floor steps does not fit X353's final rule (its section 5a, rev 11) in four places. The build amends these first, and the reviewer compares the amendment before the floor tables change.

| check | result |
| --- | --- |
| eligible means and contrasts | 364: 358 at an unmeasured 40, 6 measured |
| shared with X385's list | exactly the frozen 187. 185 of them already read an unmeasured 40, and two (`G07`, `rule_mean` and `rule_contrast`) read 5 |
| X385's 94 working-model entries | 34 read an unmeasured 40, 60 are still below 40 |
| entries that X385 still raises | 62 of 281: the two of `G07` and the 60 |
| identity entries below a mean or contrast of their design | none, so X353 applies the maximum of step 4 |
| study drivers | the looks, pilot, record and panel-law modules are unchanged. The two study modules differ only in a decorator that allows few folds |

## What the plan must say differently

1. **A precautionary 40 must not read as a measured one.** An entry of 40 without a mark gets the status `few_cluster_estimand_plugin` with no reason, which says that a study measured it. X353 has the right form: `UNMEASURED_LONGITUDINAL_ENTRIES` and the reason "floor not verified for this version". Every entry that X385 sets to 40 without a run takes that form, and none goes into `ENTRY_RAISES` or `MODEL_ENTRY_RAISES` as a plain 40. The two `G07` entries leave `MEASURED_KINDS`. The 60 working-model entries need a list of their own, because today a coefficient is marked only when it inherits the 40. The nine one-visit entries need the same mark in `POINT_ESTIMAND_FLOORS`' lookup, which has none yet. An entry whose complete run ends at 40 is measured and carries no mark.
2. **Step 3 must also take the static entries of the nine queued `designs` combinations.** They come out of the same runs at no extra cost. 44 static entries of these designs read an unmeasured 40, and the identity coefficients take their maximum over them. Without them no queued identity entry can come back below 40, except in sample on `k1_l2_none_end`, whose static entries are measured. Same rule as for the others: a complete eligible route gives the larger of the old floor and the routed one, and anything else stays at an unmeasured 40. The four static entries that X353 measured keep its result.
3. **Step 4 speaks of "measured X353 static raises". There are none.** The 173 other static and continuous entries read an unmeasured 40, which counts in a maximum like any other value. The four queued identity entries of `k2_l2_censored_competing` and `k2_l3_none_survival` therefore stay at 40, as [floor-count.md](../../floor-count.md) already counts. Their mean runs would cost 149 and 77 CPU-hours and are not in the queue.
4. **"X353 screen raise", "larger-raise provision" and step 1 of section 8** describe an earlier rule of X353. The present one is: 358 read an unmeasured 40, six are measured, and X385's own run replaces X353's result for the two `G07` entries.

The queue, its order, its cost of 342 CPU-hours and the cap of 800 do not change.

## Before the replay

The [gate list](../../replay-gates.md) was made at `3447345d`. Main has four new folders of study results since then: `five_fold_cvtmle`, `learned_regimen_fold_covariance`, `thin_node_supplement` and `two_fold`. They need a class each, and the readers of the changed study modules need the comparison that section 8 asks for. This check did not do that.
