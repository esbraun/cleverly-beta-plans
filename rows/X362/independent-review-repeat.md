# X362 repeat of the independent review: the fix to the level check

2026-12-28. cleverly-tmle `55282317` on top of `ab5b4c29`. This repeat reads only the fix for the major of the [review](independent-review.md).

**Verdict: clean. No finding. The hold is lifted.**

I wrote this patch in the first review, so this is not a fresh reader's verdict on it. The [check](independent-review-check.md) by another session is that. To make up for it, I compared every refusal with a rule written separately from the library.

**Is it the patch?** Yes. Every added and removed line is the same. The head `486e0f91` adds only a merge of main `59921343`, and its difference from main is the reviewed change plus this patch.

**Is each refusal right?** Yes. The rule: refuse exactly when some fold's own policy sends a row at risk to a level that no follower in that fold's training rows has. I drew random laws with 2 to 4 folds and 3 rows at a rare level, and fitted each with `LTMLE` and `SDR`. The two estimators agreed on every law.

| policy | laws | should run: ran | should refuse: refused | wrong here | wrong on main |
| --- | --- | --- | --- | --- | --- |
| fitted, differs by fold | 120 | 40 | 80 | 0 | `LTMLE` 19, `SDR` 10 |
| fitted, the same in every fold | 50 | 22 | 28 | 0 | 0 |
| fixed policy | 50 | 14 | 36 | 0 | 0 |
| known random draw | 50 | 20 | 30 | 0 | 0 |
| after a tuned cap, fold average | 40 | 21 | 19 | 0 | 0 |
| after a tuned cap, population | 40 | 10 | 30 | 0 | 0 |

- For the shared policies the counts of each outcome are the same on main and here.
- In 5 laws the data preparation stopped first, because the only covariate was constant: 1 differing policy, 3 random draws and 1 tuned cap. They say nothing about this check, and are counted in the column of their expected outcome.
- In 10 of the random draws that should be refused, a different message came first: no row followed the plan.

The script is [refusals.py](evidence/independent-review/refusals.py). It declares the treatment probabilities, so that no other check stops the fit first.

I did not rerun the test suite on this commit. The patch passed 784 tests on `ab5b4c29`, and CI runs the rest.
