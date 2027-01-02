# X444: a plan with a policy or tilt counts clusters that carry no weight in it

Found on 2027-01-02 in the review of X440. It is on cleverly-tmle main.

**What happens.** A clustered longitudinal fit counts the clusters behind an estimate from the rows that follow the plan. Once any visit of the plan holds a probability (a stochastic policy, or an odds tilt), `_follow_arms` in `longitudinal/estimator.py` returns no rows, and the count falls back to all clusters. A plan that fixes the treatment at one visit and draws it at another then counts clusters in which nobody follows the fixed visit.

**Example.** 720 rows, 24 clusters, treatment at the first visit in 8 of them. Plan (1, double the odds): the g-formula reads 5.8 degrees of freedom and labels the interval `few_cluster_estimand_plugin`. `IPSI` reads 21.6 and shows an ordinary interval, and so does `LTMLE` for its count. Plan (1, known policy) reads 21.6 in all three ([df.py](evidence/df.py)).

**Coverage.** 600 samples of 24 clusters with a shared cluster effect, 8 treated, plan (1, double the odds): the intervals of `IPSI` cover 545 (90.8%) and of `LTMLE` with declared probabilities 543 (90.5%), all shown, without a caution from the count ([few.py](evidence/few.py), [output](evidence/few.txt)). Fewer treated clusters make it worse.

**Severity.** S2: intervals with too few clusters are shown as ordinary ones and cover too seldom.

**The work.** At a policy or tilt visit `Plan.values` holds the observed arm, so `data.followed_through` already gives the rows that follow the fixed visits. Check whether `_follow_arms` can read it for every plan, what a modified policy at a continuous visit needs, and what a policy that never draws an arm should exclude. A plan whose visits are all drawn should keep its count. Find the registered cells of clustered plans that mix a fixed visit with a drawn one before any change. X440 keeps the g-formula's right count for plans that only tilt.
