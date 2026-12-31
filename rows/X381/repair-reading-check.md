# X381: check of the reading of the repairs

All three findings of the [reading](repair-reading.md) are confirmed with its scripts and repaired in cleverly-tmle f00c0d6c. The early return of bd5f8c44 is gone.

## What the rule is now

- **The paired row has a standard error above rounding** (16 machine precisions of its largest curve value): the rule of [plan rev 4](plan.md), section 2, unchanged. Both limits are read, however small the lost share is.
- **It has none, as with identical clusters:** the error of the lost part cannot be put over it. The row is kept only if the rank is at least the number of directions that the two scores hold by algebra, the scores differ by at least 1e-7 of their spread, and the lost share is within the plan's 1%. Otherwise the comparison is refused.

The count: on the difference scale 3, or 2 when one score is a linear function of the other up to 16 roundings at each row. On the log-ratio scale 2 for the arms, 3 for each score (2 when it has two values), less 2 for a linear pair. Corrected in 831dd8b5: on the log-ratio scale the distinct pairs of values can hold at most their number plus 3, or plus 2 for a linear pair. Weights and rows of weight 0 do not enter.

## Why not the plain threshold that rev 4's log names

The log keeps that fallback for the case that the rule of rev 4 itself is wrong. The blocker is in the shortcut that the review added to it: on every input of the reading, the rule at 0d8a2302 gives the right refusal. A plain threshold in its place would also have a cost on both sides:

- above it nothing would judge a lost direction with uneven noise, such as S against -S plus 1e-11 of another term;
- below it, it would also refuse pairs a constant apart whose lost part the finer rule shows to be harmless, and that the plan counts as ordinary (2a.4). The finer rule does not keep every such pair: see the second reading below.

So a threshold on the gap is used where the finer rule has nothing to read, and only there.

## The findings

| finding | result of its scripts now |
| --- | --- |
| 1, blocker: a wrong comparison reads `supported` | `supported.py`, `smaller.py`, `pad.py` and `bias.py` are refused, with or without rows of weight 0. All ten ratios of `million.py` are read again (3.32 and 2.50) |
| 2, major: weights | all eight fits of `heavy.py` read `experimental`, as on main. `clusters.py`: 24 of 24 labels equal main, estimates to 6e-14 |
| 3, minor: order of the rows | all eight fits of `order.py` are refused, at every order |
| documentation | the paragraph states the condition without a standard error, and no longer promises that equal information is kept |

Two edits to the scripts, which patch lines of the old code: the switch that they turn off is now `own <=`. `bias.py` stops with a division by 0 in its own unguarded copy, not in the library.

Beside them, 36 fits of redundant pairs in identical clusters, continuous and binary, give the status, rank and slope of main in each, two refusals that main makes too included ([redundant.py](evidence-review/build/redundant.py)).

Twelve new test cases. Seven mutations each fail at least one: no check of the directions, no limit on the gap, a loose linear test, no floor on the standard error, the old shortcut, no count for a score of two values, no count for a linear pair.

## The second reading

The [second reading](repair-reading-same-side.md) of f00c0d6c found 1 major and 2 minors. All are right, and are answered in cleverly-tmle 831dd8b5.

1. **Major, repaired: the count was one too high for a linear pair of three values and for four distinct pairs.** The reason, derived again here: each column of the log-ratio span is a pair of values at the two arms, and their difference is a constant for the arm columns, the score for the risk, and 1 or the score for the calibration. So a function on the cells gives the first arm, and a linear function of the scores gives the second: at most cells + 3 directions, or cells + 2 for a linear pair. The 56 redundant fits of [redundant.py](repair-reading-same-side/redundant.py) (part k) now give the status and rank of main in each, and estimates to 2e-13. One test with three values and one with four cells fail without the repair.
2. **Minor, repaired: rounding over rounding above the switch.** With every direction held, a missed error of at most 16 roundings counts as none. No pair of groups a, b and c of [switch.py](repair-reading-same-side/switch.py) is refused any more, and one test reads such a pair in four row orders. A second test pins the switch from above.
3. **Minor, text corrected above.** Stop rule 2a.4 names its fits: those of ordinary3.py and the pairs of sweep.py. The four-valued law of the reading is not among them, and its refusals are losses just over the line, as rev 4 asks. No code change.

The refusals of the first reading are unchanged: its six scripts give the same answers as at f00c0d6c.

**Seen beside this, not caused by the row.** Two draws of [fuzz.py](repair-reading-same-side/fuzz.py) (seed 11) keep a pair whose estimate is .7 and 2 standard errors from the direct fit. The span is not the reason. The pair's own equation stays open by 5e-13, which is the accuracy of the solver on an outcome of size 1, and the standard error is as small because the outcome has almost no noise. Main gives the same estimate and standard error ([solver_limit.py](evidence-review/build/solver_limit.py)).
