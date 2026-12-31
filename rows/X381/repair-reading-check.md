# X381: check of the reading of the repairs

All three findings of the [reading](repair-reading.md) are confirmed with its scripts and repaired in cleverly-tmle f00c0d6c. The early return of bd5f8c44 is gone.

## What the rule is now

- **The paired row has a standard error above rounding** (16 machine precisions of its largest curve value): the rule of [plan rev 4](plan.md), section 2, unchanged. Both limits are read, however small the lost share is.
- **It has none, as with identical clusters:** the error of the lost part cannot be put over it. The row is kept only if the rank is at least the number of directions that the two scores hold by algebra, the scores differ by at least 1e-7 of their spread, and the lost share is within the plan's 1%. Otherwise the comparison is refused.

The count: on the difference scale 3, or 2 when one score is a linear function of the other up to 16 roundings at each row. On the log-ratio scale 2 for the arms, 3 for each score (2 when it has two values), less 2 for a linear pair. Neither exceeds what the distinct pairs of values can hold. Weights and rows of weight 0 do not enter.

## Why not the plain threshold that rev 4's log names

The log keeps that fallback for the case that the rule of rev 4 itself is wrong. The blocker is in the shortcut that the review added to it: on every input of the reading, the rule at 0d8a2302 gives the right refusal. A plain threshold in its place would also have a cost on both sides:

- above it nothing would judge a lost direction with uneven noise, such as S against -S plus 1e-11 of another term;
- below it, it would also refuse pairs a constant apart whose lost part the finer rule shows to be harmless, and that the plan counts as ordinary (2a.4).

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
