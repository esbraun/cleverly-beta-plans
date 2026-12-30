# Library fits at a cut: declared before the draws

2026-12-30. Script: [library_ties.py](library_ties.py). It was run on 6 samples with seed 1 to measure its time. Those samples are not used.

**Question.** [own_choice.py](own_choice.py) says, from formulas for fold means, that the held jackknife covers right at a cut when the choice does not read the outcome. Does `LTMLE` do so?

**Cells.** Clusters 30 and 100, each law of the script. `held` is cleverly-tmle `3e2fe8ff` with [held.patch](held.patch), `main` is `3e2fe8ff`.

| law | held, samples at 30 and 100 clusters | main, samples | limits |
| --- | --- | --- | --- |
| same | 1,000 and 600 | 200 and 100 | yes |
| apart | 1,000 and 600 | 200 and 100 | yes |
| modified | 500 and 300 | 200 and 100 | none, reported |
| tie | 500 and 300 | 200 and 100 | none, reported |

Seeds: 36900 + k for the k-th part of a cell, k from 0. A part has 100 samples at 30 clusters and 50 at 100.

**Limits for `held`** in each of the four cells of "same" and "apart":
1. Coverage of the 95% interval at least .929 at 30 clusters and .923 at 100 (.95 less three simulation standard errors).
2. Mean standard error over the standard deviation of the errors between .93 and 1.15.
3. No failed refit.

**Reported without a limit.** "tie" is the case in which the plan already says that coverage falls. In "modified" the covariate that makes the choice also moves the difference between the policies, so the choice may be tied to the errors of the folds. The plan states whatever comes out.

**Stop rule.** If a limit fails, the plan drops the claim that the held jackknife is right at such a cut, no cell is drawn again, and the row goes back for a decision before any build.
