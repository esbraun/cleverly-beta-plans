# X444: independent review of plan rev 1

Verdict: 0 blockers, 1 major, 2 minors. The count is the right repair, the guard stays, and no study reruns. The exception for plans that are drawn at every visit must go.

Check: [parity.py](review/parity.py), 1,000 samples per plan, 24 clusters of 30 with a shared effect, first visit set by cluster, `LTMLE` in sample ([output](review/parity.txt)).

| plan | SD | mean SE | df today | covers today | with 22 df | with 6 df |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed (1, 1), 8 clusters follow | 0.068 | 0.060 | 6 | 93.5% | 89.8% | 93.5% |
| mixed (1, half) | 0.062 | 0.056 | 22 | 89.7% | 89.7% | 93.8% |
| (gap, half): the gap policy never gives the middle of three arms, 8 clusters on the other two | 0.063 | 0.053 | 22 | 88.0% | 88.0% | 92.0% |
| (gap, 1) | 0.074 | 0.060 | 22 | 86.9% | 86.9% | 90.6% |

## The three questions

1. **Is the count the whole repair?** Yes for this row. A fixed plan in the same design has the same short standard error (0.060 against 0.068) and gets 93.5% from the follower count. The mixed plan gets 93.8% from it. So the count brings mixed plans to where fixed plans are. The short standard error belongs to all clustered plans with few followers and is no reason to treat mixed ones differently. The oracle's 98.7% shows the price: with a known mean the reference is too wide. The fixed plans pay it as well.
2. **The guard.** Keep it. A fixed plan with four followed clusters of 150, 30, 30 and 30 rows loses its interval today, and a later drawn visit adds nothing about that arm.
3. **No rerun.** Right under "When a study reruns": the recorded stochastic entries under 40 clusters are in `UNMEASURED_ENTRIES` and license no label, and the claim follows the code. See minor 1 for the entries at 40.

## Major: the exception for fully drawn plans keeps the same fault

Section 2 supplies masks only to plans with a fixed visit, and section 2a stops the work if a fully drawn plan gets arms. A policy that gives an arm no probability excludes the clusters on that arm as a fixed visit does. In the third row of the table the rule of rev 1 still counts 24 clusters, and the interval covers 88.0%. It is also inconsistent: the same gap policy would be read before a fixed visit and not before a drawn one.

**Change.** Give masks to every plan that excludes someone at a visit through the horizon, by a fixed arm or by a zero probability in the resolved policy for a person under observation. A plan that can draw every arm for everyone keeps its design count byte for byte. The scope said that a fully drawn plan keeps its count; that holds only for those. Add a red test with a gap policy at both visits. Redo the ledger for the 3,105 stochastic means with a zero middle arm. The same reading applies to them as to the contrasts.

## Minors

1. Say whether any of the 213 flagged cells, or of the means added above, lies at 40 or more clusters. `_longitudinal_floors.py` ships these entries at 40, so a cell there does carry a claim. Probe such a cell as the guide says, or state that there is none.
2. The user text carries too much machinery: a binding plan and visit, three counts, a comparison fit for one sentence, and rules for rounding. One number helps the user, the effective count. Use the existing few-cluster reason and caution with that count and the plan's name, and drop the new per-name record unless the existing reader cannot name the plan.

The scope called `few_cluster_estimand_plugin` a withheld interval. It is a shown one with a label, as the plan says.
