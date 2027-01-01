# X395: the risk ratio of two static arms when a risk is near 1

Opened on 2026-12-30 from finding M3 of [X352's plan challenge](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/independent-plan-review-check.md). X352 leaves two static arms alone, because no policies share rows there.

**What is wrong.** Where a risk is .9 or more and one arm holds few rows without the outcome, the log Wald interval of the risk ratio covers too little. Nearly all misses lie on one side: the interval sits too high. The error of a mean near 1 is skewed the other way than the log scale corrects for.

**Package fits** of `TMLE` with 5 folds, on X334's build `61b1a14a` ([static_near_one.py](evidence/static_near_one.py), [output](evidence/static_near_one.txt)). 21 laws, 1,500 or 2,000 fits each, nominal .95:

| rows, share treated, risk untreated and treated | all fits | `supported` fits | their misses below, above |
| --- | ---: | ---: | --- |
| 8,000, 1.25%, .99, .95 | .915 | .915 | .077, .008 |
| 8,000, 1%, .98, .93, two runs | .913, .926 | .917, .929 | .079 and .068, .004 and .003 |
| 8,000, 2%, .99, .96 | .916 | .918 | .076, .007 |
| 4,000, 1%, .99, .85 | .925 | .926 | .073, .001 |
| 1,000, 10%, .98, .92 | .930 | .935 | .058, .007 |
| 1,000, 20%, .99, .97 | .914 | .939 | .055, .006 |

All fits together cover under .93 at 12 of the 21 laws. The `supported` ones cover .915 or more, because the worst samples, with one or two rows without the outcome, often read `experimental`. The odds ratio and the difference of the same fits cover .96 or more.

**In sample** 150 fits of one such law all read `experimental` (4,050 rows, 3% treated), because the weights of the small arm are too uneven there. With cross-fitting the same data read `supported`.

**Exact sums** without the package's small-sample steps give a floor of .889 for the plain log Wald interval ([static_arms.py](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/evidence/static_arms.py), [output](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/evidence/static_arms.txt)). The skew-widened t covers .950 or more on that grid.

**Severity: S2.** The interval is `supported` and covers less than it says. By the letter of the audit's table that is S1. It is ranked S2 because the shortfall is .02 to .035 at the worst laws found, the same size as in [X359](../../archive/closed/2026-12-30-X359.md), which is S2, and because it needs about 5 rows without the outcome in one arm. A `supported` law under .90 would make it S1.

**Questions for the plan.**

1. Does the skew-widened t repair it in package fits? What does it cost where risks are ordinary? X352 measured 1.18 to 1.19 times the length with 5 to 10 outcomes of the rarer kind, all laws together.
2. Should the rule start only where the skew has the harmful sign, or at every ratio?
3. Which registered cells of `rr` move? Two static arms are the declared ratios of 24 targets.
4. Repeated splits (`repeats` over 1) read `supported` too and were not measured.
5. In stratified laws a few rows of one stratum can carry the contrast, and then the ratio and the difference both fail (.72 to .91, all `experimental`, [static_sparse.txt](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/evidence/static_sparse.txt)). Same row, or one of its own?
