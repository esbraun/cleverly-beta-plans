# X444 · Stopped for an owner decision

**S2 confirmed.** The smallest repair removes intervals in ordinary unequal-site data. With 24 sites, four treated sites of sizes 150, 30, 30 and 30, and 20 untreated sites of 30, IPSI still estimates 0.69574. Its current 95% interval [0.65592, 0.73556] disappears. LTMLE keeps 0.71166 and loses [0.67328, 0.75005]. This triggers the requested stop before a plan. No Google run is pending.

## Candidate rule in three sentences

For each clustered plan, preserve the fixed-visit matches through each horizon when another visit draws both arms with positive probability. At each visit intersect that prefix with observation through the preceding visit and pass the masks from all contributing plans together to the existing weighted cluster calculation. Leave the curve, variance, degrees-of-freedom formula and status rules in place, including withholding below three effective clusters.

## What changes

At BASE 283c6af01b0fb3f4743d9e4a44bac4f3d74c4980, longitudinal/estimator.py:6363 discards every mask once it encounters a policy or modified ratio. In 30 scope samples with treatment assigned by site, 60/60 IPSI and LTMLE fits counted 24 instead of 8. Shuffling people across sites changed 0/60 counts. These are design-specific frequencies. Every interval printed, every label was experimental and no warning fired.

In the first IPSI fit the estimate and SE stayed 0.59248 and 0.05935. Changing df from 22 to 6 widened [0.46940, 0.71557] to [0.44726, 0.73771]. The separate 720-row reproduction found df 21.37 for both mixed plans in IPSI and LTMLE. The g-formula gave 5.64 for the mixed tilt and 21.37 for the known policy. Contrary to the scope, few_cluster_estimand_plugin **shows** the interval (_inference_status.py:1948). Preserve X440's eight-site reference under equal masses. X413 should read the same estimate count for thin_data / few_clusters at longitudinal/estimator.py:7502. No label work started.

## Why it can help

Let A be first treatment, B second, p the conditional probability of B, m the outcome mean given history and B under A=1, and V the average of m under q=2p/(1+p). Let H be V averaged over intermediate history under A=1 given baseline. With first-arm probability g, the curve is

H − ψ + A/g × [V − H + (1+B)/(1+p) × (Y−m) + T].

For known p, T=0. Otherwise differentiating q gives T=2(B−p)[m(1)−m(0)]/(1+p)² (longitudinal/ipsi.py:222). Every site can contribute baseline variation. Only treated sites carry the later residuals. The follower count describes that part of the information. The sandwich still uses all site scores (inference/cluster.py:429). No remainder changes.

At truth 0.603712, 3,000 paired samples with 8/24 treated gave the following 95% coverage. The oracle uses true regressions and the same site variance and reference rules.

| Method | Today | Candidate |
|---|---:|---:|
| IPSI | 91.00% | 94.27% |
| LTMLE, declared probabilities | 91.03% | 94.37% |
| Oracle, estimated mechanism curve | 95.57% | 98.67% |
| Oracle, known mechanism curve | 95.87% | 98.70% |

The fitted gains were 98 and 100 hits toward 120 and 119 needed for nominal coverage. Mean SE remained short of empirical SD (0.05600 versus 0.06106 for IPSI). The oracle already covered well and widened unnecessarily. The count cannot guarantee calibration.

An independent fitted check used saturated treated-arm means with known second probabilities and no baseline adjustment, 3,000 draws per cell. At 24 sites with 4, 12 and 20 treated, width rose 107.5%, 7.4% and 1.3%, gaining 428, 44 and 7 hits. At 60 with 10, 30 and 50 treated it rose 17.7%, 4.5% and 0%, gaining 125, 36 and 0. At 240 with 40, 120 and 200 treated nothing moved. The largest increase took coverage from 82.6% to 96.9%.

## Hardest inputs and decision

* Four unequal treated sites gave K=64/28=2.286 versus 16.333 today. Eight with one ten times larger gave 2.701 versus 8.854. Both crossed the existing guard (inference/cluster.py:2266 and inference/influence.py:1457).
* With two equal treated sites IPSI lost [0.54066, 0.68401]. With three it kept df 1 and widened to [−0.02109, 1.19172].
* Giving the rare arm probability 10⁻¹² instead of zero in a segregated 8/16 example jumped the positive count from 8 to 24. Kish mass gave 8.000000000032, and 8.325 at 0.01. Large odds tilts can have the same concentration. A raw positive count misses it.

**Recommendation.** Authorize the existing three-cluster guard for mixed plans, accepting the losses above. Counting four positive sites instead gives df 2 before other caps and ignores concentration. Keeping today's df 14.33 with a caution preserves that interval but leaves the count defect. Either departure needs an explicit decision. The existing estimator uses a heterogeneity test and a debiased arm count (inference/cluster.py:1904,2010), not a general rule for continuous policy weights.

## Registered evidence and limits

The initial search covered 265 manifests and study code. I found no clustered within-plan fixed/drawn combination in LTMLE, SDR, IPSI, g-formula, sequential IPW, MSM or survival that would by itself turn a verdict. The mixed LB6 and clustered LBC designs are separate (tests/studies/_inverse_weight_longitudinal_laws.py:155 and inverse_weight_calibration_longitudinal.py:40). Clustered SDR reads a static target (longitudinal_sdr_properties.py:1129).

There is exposure beyond single plans. In few-cluster-longitudinal-designs I counted 15,684 positive stochastic-versus-fixed contrast rows, including 12,496 event rows. Another 3,105 stochastic mean rows have three levels and zero middle-arm probability (few_cluster_longitudinal_designs.py:193–214). These are candidates, not measured changes. A contrast can regain the fixed mask and a zero-support exclusion can change df, coverage or losses. MSM reads masks for floors separately from coefficient df (longitudinal/estimator.py:8659). No passing verdict was shown false. Under docs/development/method-benchmarking.md:745–777 no rerun is established. Reassess these rows after the owner decision. No registered study ordered, 0 CPU-hours. Timed early checks used 174.76 + 13.20 CPU-seconds, about 0.052 CPU-hours excluding imports.

I stopped during step 5. I traced levels, contrasts, repeats, refits and replay (longitudinal/estimator.py:7155,7221,10701,13418,17270). I did not complete route tests for folds, saved fits, zero weights, censoring, modified doses, reverse order, constant outcomes or strata, or the final verdict audit. Branch logs were available for X385, X396 and X413. Their estimator blobs were absent locally, so integration remains unverified. Large registered draws were absent and no registered keys were drawn. The scripts and outputs are under evidence/plan.
