# X314 frozen traces of S draws 7, 35 and 44

This answers the [access request](frozen-access.md). The three traces are supplied, so no launch is needed or cleared for
them. The [trace brief](trace-brief.md) should not be dispatched. The hold stays.

**Correction to the [second review](independent-plan-review-2.md).** It said the replay needs no launch. The pilot stored
seeds and summaries, not samples, so a replay regenerates the sample. Under this row's own rule that needs the launcher,
which refuses a held row. The reviewer ran these three fits instead.

## Files

[S-7](frozen-traces/S-7.json), [S-35](frozen-traces/S-35.json) and [S-44](frozen-traces/S-44.json) are the unedited output
of [trace_frozen.py](trace_frozen.py) as on plans main (fa221b56f), with `--reconstruct-from-seeds`, on a clean library
checkout at e8935ffeb594. Python 3.13.14, one BLAS thread, one run per draw. All three passed the script's own checks
against the pilot records: sample counts, EY1 and ATE, splits, scores, exit, rounds and convergence. That confirms the
summaries, not every row.

| File | SHA256 |
| --- | --- |
| S-35.json | `4be93b2b3fb86df4f88dc737bce0f5b7486ac8818d0515429a324ba187bbc678` |
| S-44.json | `e813bb561cac13984fc3a43d0ea2c48ae7f374ac3404727a314959a255fd78e6` |
| S-7.json | `534942fa10b9e469b6b50deeaaa5fee9d2b0583e160708e1eb60fc1b464d3ce4` |

## Where the mechanism first moves

"Ratio" is the mean bounded propensity in the low stratum over its value at the first step. All three have bounds (.00622,
.99378).

| Draw | First step with ratio over 3 | Incoming | Free proposal, clipped | Returned | Inner equation |
| --- | --- | ---: | ---: | ---: | --- |
| 7 | outer 4, hybrid | 1.32 | 1.31 | **6.75** | solved, about 2e-16 |
| 44 | outer 5, hybrid | 1.68 | 1.68 | **15.06** | solved, about 1e-13 |
| 35 | outer 4, hybrid | .79 | 2.99 | 3.01 | solved, about 3e-14 |

**Draws 7 and 44: one solved inner step does it.** The free proposal barely moves. The hybrid search then takes a tilt of
109 and 356 logits at its largest low-stratum row and returns an exact root. That step does not bring down the restated
reduction score: −.0062 before and −.0075 after on draw 7, .014 and .012 on draw 44.

**What moves is one block.** On draw 7, 5,045 of the 5,600 low rows are at the floor and 555 are not. From closing step 1
the mean is repeatedly .1041, which is exactly those 555 rows at the upper bound. Draw 44 is the same with 543 rows and
.1020. So the bounded equation is met by sending about a tenth of the low stratum to the upper bound.

**Draw 35: an unsolved step first, then drift.** At outer step 3 the free proposal has ratio .98. The hybrid search fails,
and its endpoint is accepted with all 5,600 low rows at the floor. From that state the next free proposal already goes to
2.99. The closing pass then drifts from 3.0 to 12.5 over about ten steps. From closing step 9 no row is at a bound and the
free fit is returned unchanged, so nothing at the end shows what happened.

**The closing pass adds to it on every draw.** Final ratios are 15.7, 12.5 and 15.7. On draws 7 and 44 most closing steps
are not solved. Their endpoints are accepted.

## What this settles

1. The second review's first candidate, keeping the root connected to $\epsilon=0$, is withdrawn. The [derivation](targeting-options.md) that all exact
   roots of one inner equation give the same fitted probabilities is right. Draws 7 and 44 leave at an exact root, so a better search
   returns the same mechanism. The defect is in the bounded equation, not in the search for its root.
2. Two things must change: an exact bounded root far from the incoming fit must not be taken, and neither must the endpoint of a
   failed search. A fix for only one leaves draw 35 or draws 7 and 44.
3. The traces support testing the free logistic step with truncation kept out of the update. On draws 7 and 44 the free
   proposal stayed put exactly where the bounded root left. The second review's loose-bound fits of the same draws ended at .006, .007 and .0055.
   This is three selected failures, so it is a reason to test the candidate, not evidence that it works.
4. A free step can also move far once the state is damaged (draw 35). The cumulative check in the options note is needed too.

The traces show solve boundaries only, not the iterations inside a root search, and not the carried fold arrays.

## Next, and what the hold will allow

Choose the fix, amend the plan for findings 1 to 3 of the second review, and set the status to waiting for independent
review. That review will cover the fix, [frozen acceptance](frozen-acceptance.md) and [count options](selection-options.md),
which were not reviewed here. If the fix and the acceptance design pass, the reviewer will change the hold to allow exactly
that fixed-key comparison on frozen S and S4000 seeds, and nothing else. Until then nothing is launched. Unit fixtures, such
as the two-group examples in the options note, need no launch.
