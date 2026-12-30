# X391: one row in every validation fold

Opened on 2026-12-30 from the [independent review of X366's plan](../X366/independent-plan-review.md), major 5. Not caused by X366: it needs no row of weight 0.

**What is wrong.** With `cv_evaluation=True` the variance is taken inside each validation fold, around that fold's own mean. When every fold holds one row that counts, each row equals its fold's mean. For the natural-course mean (`NaturalCourseMean()`) every curve value is then 0, and the report gives a standard error of 0 and an interval of width 0 under the status `influence_curve`.

**Evidence.** The review's [single.py](../X366/evidence-review/single.py), on cleverly-tmle `3447345d`: 300 rows of which 5 have weight, one in each of 5 folds, with outcomes 1 to 5. The fold-evaluated report gives 3.0, SE 0, interval (3, 3). The stacked report of the same fit gives 3.0, SE .634, interval (1.69, 4.31). With 5 positive rows this split occurs in 54 of 1,000 random draws; without weights it needs as many folds as rows.

**Questions for the plan.**

1. Which targets and settings can reach a zero or far too small variance this way, and from how many rows per fold on is the variance usable?
2. Refuse, withhold the interval, or label it? Clusters already need two per fold (`_preflight_cluster_validation_folds`), so two rows with weight per fold is the first rule to look at.
3. Does the rule also belong to the fold report beside a stacked estimate?
