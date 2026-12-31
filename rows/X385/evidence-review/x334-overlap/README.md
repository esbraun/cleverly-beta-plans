# X385 takes away contrasts that X334 repaired

Independent review, 2026-12-31, on the merge of X385 with main `83bee4ba` (cleverly-tmle PR 1392 at `273d605b6157`).

**Finding (major, in the plan and not in the build).** The plan was written before [X334](../../../X334/plan.md) merged. It withholds a contrast whenever one of its two means has a constant level ([plan](../../plan.md), 2.2), because no variance bound for a contrast existed then. X334 ships one. For a yes/no outcome it adds the largest variance hidden in the rows that tell the two policies apart, at the contrast's own coefficients. The merged code withholds these contrasts before X334's bound is computed.

## What was measured

All numbers read the same fits with X385's level rule switched off, on draws where the rule withholds. Only yes/no outcomes and differences.

**X334's own study** `correlated-contrast-interval`, 500 fresh draws a cell ([study_cells.py](study_cells.py)):

| cell | contrasts withheld | of these covered with X334's bound |
| --- | --- | --- |
| low_correlation | 102 | 102 |
| half_hidden | 89 | 89 |
| two_ways | 35 | 32 |
| empty_side | 3, and 2 without an interval on main too | 3 |

X334's bound was added in all 229. In a first pass of 40 draws over all 18 cells only these four and `subset_pair` (1 draw) were touched. Counted as misses, `low_correlation` and `half_hidden` would lose passing gates.

**The laws where X385 found the means failing** ([heavy.py](heavy.py), [output](heavy.out)): the four treated followers of risk .5 and variants with 2 to 8 followers, one and two visits, 24 settings with 150 flagged draws each.

| estimate | covers | lowest setting |
| --- | --- | --- |
| the rule's mean, today's interval | .707 | .43 |
| the rule against never treat, the level hides variance | .990 | .947 |
| the rule against always treat, both share the level | .967 | .947 |

**Very unequal observation weights** ([weights.py](weights.py)): 1 to 10 heavy rows with weights up to 40, 6 settings with 100 flagged draws each. The mean covers .36 over all, and 0 of 100 in two settings. The contrasts cover .988 (lowest .93) and .958 (lowest .94).

**X334's two other studies** ([other_studies.py](other_studies.py)): no flagged fit in 0 to 40 draws of each of 24 smaller cells of `hazard-time-varying-multinode` and `mtp-policy-variance`. That is a small sample, and the cells above 7,000 rows were left out.

The rule for means stands. The rule for contrasts is too wide.

## What the plan must change

1. A difference of two means of a yes/no outcome keeps its interval when all hold. Both means carry compatible policy records. The interval is the skew-widened t of the contrast's own curve. The hidden variance is **fully** counted in it, also when it is zero because both policies share the level. The two policies differ on some row.
2. With several visits X334 adds the bound only when the standard error would grow by over 1.3 times. A contrast that reads a constant level must not fall through that gap. Either always add the bound there and mark it `experimental`, or withhold those below the limit. The plan chooses and measures.
3. Everything else stays withheld: means, costs, ratios, MOVER differences, contrasts without records, working-model coefficients, bands that need a withheld mean.
4. The status of the two means must not reach the contrast before the check of point 1, and a stored and reloaded contrast, a band, a plot and a later function of the contrast must read the same status.
5. Tests that fail when the bound is dropped, when only one mean's record is read, and when the limit 1.3 hides a constant level.
6. A fresh check on laws not used here, among them stochastic plans, three visits, event curves and clusters. X334's registered rows can stand if every draw of its cells keeps its interval. Show that on the registered seeds.

[X387](../../../X387/scope.md) then owns the means only.

## What does not change

The two replays run on. They judge the rule that withholds more. A contrast that is kept has the row of the side without the rule, so each contrast gate is read on both sides, and a gate that passes on both needs nothing. A gate that passes on one side only gets its rows mixed draw by draw.
