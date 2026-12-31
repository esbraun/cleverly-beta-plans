# X409: compare two scores that carry the same information in identical clusters

Opened on 2026-12-31 from X381. It asks for a finer rule than the refusal that X381 ships. S3: nothing wrong is reported, an `experimental` answer is missing.

**What is missing.** `assess_score(compare=)` fits both scores at once. When the fit drops a direction, the rule of [X381's plan](../X381/plan.md), section 2, puts the error that the lost part can leave over the standard error of the paired risk. With identical clusters that standard error is 0 up to rounding, and there is nothing to put it over. X381 refuses there (cleverly-tmle cf59a67b, PR 1382). That also refuses pairs that lose nothing, such as `S` and `-S`, which main answered as `experimental`. Each score can still be assessed alone.

**What was tried and failed.** Two rules counted the directions that two scores hold by algebra, and kept the row when the rank reached the count. Neither may come back as it was:

| rule | failure |
| --- | --- |
| cleverly-tmle f00c0d6c: count from the number of values and one linear test | refuses sound pairs of three values or four cells ([reading](../X381/repair-reading-same-side.md)) |
| 831dd8b5: count capped by the cells, and rounding in the lost part waived | a pair with three separate columns passes the linear test, and a wrong sign reads `supported` ([sign.py](../X381/repair-reading-final/sign.py)). The count is only an upper bound on the log-ratio scale ([gridcheck.py](../X381/repair-reading-final/gridcheck.py), [flat.py](../X381/repair-reading-final/flat.py)). The waiver hides an error 45 times the limit ([above.py](../X381/repair-reading-final/above.py)) |

X381 ran `sign.py` and `above.py` again and confirms them. The findings on the count are the reading's own.

**Conditions.**

1. The rule reads whether each dropped column depends on the kept ones, from the columns of this fit. It does not infer that from the scores. The linear test took its tolerance from the far end of the range, which hid a real difference at the near end.
2. It must refuse every input of X381's three readings that loses a real direction, `sign.py` first, and keep the redundant pairs of [redundant.py](../X381/evidence-review/build/redundant.py) and of `flat.py` and `gridcheck.py`.
3. The answer does not depend on the order of the rows ([ties.py](../X381/repair-reading-final/ties.py)).
4. Fits with a standard error above 16 roundings keep the rule of X381, unchanged.
5. If no rule meets 1 to 3, close the row and keep the refusal. It is documented on the page on conditional effects.
