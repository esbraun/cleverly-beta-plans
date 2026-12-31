# X381: second reading of the repairs, from the author's side

Read: cleverly-tmle f00c0d6c alone (PR 1382, 3 files), against [plan rev 4](plan.md), the [first reading](repair-reading.md) and its [check](repair-reading-check.md). Questions: the switch at 16 roundings, the count of directions, the new tests and the documentation, and the choice of rule.

**This is not the independent reading that the row waits for.** The reader neither built nor repaired the change, but is the same kind of agent as its author, and may share the author's blind spots. The hold stays until the owner says whether this reading may stand in.

## Verdict

**0 blockers, 1 major, 2 minors. Do not merge f00c0d6c as it is.** No wrong comparison was found that reads as sound, and the choice of rule is right. The major refuses sound comparisons that main answers. A one-line repair is tried below.

Scripts and output: [repair-reading-same-side](repair-reading-same-side/). `EC` is `src/cleverly/effect_curves.py`.

## Findings

### 1. Major: the count is too high in two cases, so redundant pairs are refused

`EC:2994` takes `2 * cells` as the most that the distinct pairs of values can hold on the log-ratio scale. The two arms of every loss and calibration column differ by a linear function of the score, so the true most is `cells + 3`, or `cells + 2` for a linear pair. [algebra.py](repair-reading-same-side/algebra.py) computes the rank in 60 digits for 2 to 7 distinct values:

| pair, log-ratio scale | count | true | effect |
| --- | ---: | ---: | --- |
| linear, 3 distinct values | 6 | 5 | always refused |
| not linear, 4 distinct pairs, 3 or more values in each score | 8 | 7 | always refused |
| every other case, and the difference scale | equal | equal | none |

With 40 identical clusters and equal weights, all 6 linear pairs of three-valued scores and all 4 pairs of four cells are refused. Main answers all 10, and nothing was lost: the lost share is at most 9e-15 ([redundant.py](repair-reading-same-side/redundant.py), [fixcount.py](repair-reading-same-side/fixcount.py)). This is the harm of the first reading's major, with more ordinary input: no unequal weights are needed. Two statements are then untrue: `conditional-effects.md:462-465`, which gives $s$ and $-s$ as an example of a pair that is kept, and "neither exceeds what the distinct pairs of values can hold" in the check.

**Repair tried:** `min(cells + 3 - linear, 2 + own - 2 * linear)`. It equals the true rank in every case above, all 10 pairs are kept with main's rank, and the 24 tests around this rule pass. No present test sees the difference, so it needs one test with three values and one with four cells.

### 2. Minor: just above the switch, rounding is divided by rounding

On the log-ratio scale the alternation leaves more than 16 roundings in the paired standard error of identical clusters. Over 116 settled fits of exactly linear pairs it reached 8,000 roundings, and 2 were refused (`EC:3049`; [switch.py](repair-reading-same-side/switch.py), groups a to c). In both the lost share was at most 5e-15 and the ratio .022 and .023, that is an error of half a rounding over an error of 23. Main and bd5f8c44 answer both. Row order decides it: one such data set is refused in 3 of 6 orders ([floor.py](repair-reading-same-side/floor.py)). On the difference scale rounding stays below .03 of one rounding.

**Repair tried:** when `held` is true and the missed error is itself at most `_PAIR_ROUNDING`, it counts as 0. That keeps the three refused examples, and cannot admit the first reading's blocker, where `held` is false.

The tests do not pin the switch from above: with a limit a million times higher all 24 pass. With a limit of 0, four fail.

### 3. Minor: the check says too much about pairs a constant apart

The [check](repair-reading-check.md) and plan 2a.3 say that the finer rule keeps such pairs. That holds for the laws of the plan's sweep. On another ordinary law, rows without clusters and a score of four values, the rule refuses 13 of 80 log-ratio pairs that lie 3e-8 or 1e-8 apart, and none of 40 at 1e-7. Main answers all, as `experimental` ([close.py](repair-reading-same-side/close.py)). The lost share is .006 to .007 and the ratio .020 to .026, so these are real losses just over the line, and the refusal is what rev 4 asks for. 0d8a2302 does the same, so this commit did not cause it. The text needs the correction, not the code. The author should say whether stop rule 2a.4 was meant to cover such a law.

## Answers

### The switch: no wrong comparison on either side

2,924 random designs whose paired standard error cancels, on both scales, with levels up to 1e5, weights up to 1e4 and lost parts from 1e-16 to 1e-4 ([fuzz.py](repair-reading-same-side/fuzz.py)). Kept fits are compared with one that keeps the dropped direction.

- **Below the switch.** A kept pair is linear to 16 roundings of the terms at each row, at most 64 of the largest score, or lost nothing. On the difference scale the largest distance from the direct fit was 1e-5 of the largest curve value. In those cases the second score was 21 roundings or less from an exact linear copy, and the kept estimate was that of the copy. So the direct fit itself moves as far when the scores move by their own rounding, and the kept answer is right to the precision of the input.
- **A high level does not break it.** The comment at `EC:2394` covers only scores the size of their spread. Beyond that the cut of the span limits the lost part: a direction above 1e-10 of the spread is not dropped, so at a gap of 1e-7 about 1e-3 of the difference can be lost. The largest seen on the difference scale was 2e-3. [level.py](repair-reading-same-side/level.py) goes to a level of 1e8.
- **Above the switch**, difference scale, with a standard error over 1e6 roundings: the kept estimate was within .012 direct standard errors, as the limit of .02 intends.
- **Log-ratio scale, weaker evidence.** The direct fit is unsteady there, since it also keeps rounding directions. The kept estimate mostly agreed with that of the linear copy, but above the switch I have no reliable reference.

### The count: never too low

It was never below the true rank in 672 cases, so a held direction was never a lost one. The errors are all on the refusing side (finding 1). A nearly linear pair passes as linear only within 16 roundings, which is the case above.

### The choice of rule: keep rev 4's rule

A plain threshold on the gap would be wrong where rows have a standard error. [rule1.py](repair-reading-same-side/rule1.py) compares $s$ with $s/2$ plus 1e-11 or 3e-11 of another term, far apart by any threshold, with quiet rows where the scores differ. Rev 4's rule refuses all six fits at a ratio of 50. A threshold keeps all six, **47 to 48 direct standard errors off and with the wrong sign**. The check's own example, $s$ against $-s$, does not show this on the difference scale, because the kept direction there is the paired one.

A threshold at 1e-7 would also refuse the 67 of 80 pairs of finding 3 that the finer rule keeps. Using a threshold only where the standard error is 0 is sound: the ratio has no meaning there, and the count puts algebra in its place. Rev 4's log keeps the plain threshold for a failure of its own rule, and none was found. The choice is within the plan.

### Tests and documentation

- On bd5f8c44, 6 of the 12 new cases fail, each for the right reason: three refuse a redundant pair, three do not raise. On 0d8a2302, 10 fail, 7 of them by division by 0. The other six guard the new count and gap: a count that is too low, no limit on the gap, and a linear test that always passes each fail one.
- The paragraph at `conditional-effects.md:462-465` is right about the unreadable limit and the 1e-7. The sentence on repeated columns is untrue for the cases of finding 1, and true once the count is repaired.

## Three things seen in the unfinished reading

They are in `rows/X381/repair-reading-2/` on branch `claude/x381-independent-repair-2`.

1. **`ties.py`, one data set kept in four row orders and refused in two: no separate finding.** The second score is 3e-15 off a line, at the 16-rounding edge, and the anchor rows of the line change with the order. In 12 orders the split is 6 to 6 at 3e-15 and 3.4e-15, and there is none at 1.7e-15 or below, nor at 4e-15 ([ties2.py](repair-reading-same-side/ties2.py)). All kept orders give the same estimate to 12 digits. Either answer is safe there.
2. **`count.py`, three values kept on one scale and refused on the other: a fault,** finding 1.
3. **`binary.py`, a pair with standard error 0 that reads `supported`: not wrong.** Its second score is 1.7e-15 from an exact linear copy, and the estimate equals that of the copy to 12 digits. The two standard errors, 1.8e-23 and 1.7e-25, are both rounding of 0. The estimates differ by 8.5e-16, or 1.7e-8 of their size, which is what the rounding of the scores can do. Main also reads `supported` here ([bin.py](repair-reading-same-side/bin.py)). Whether a design variance of exactly 0 should carry that label is a question about main, not this change.

## Seen beside the questions

With identical clusters and weights a million times apart, 8 of 64 redundant fits stop because the targeting step does not converge, all on the difference scale. Main answers them. bd5f8c44 stops too, so it comes from the change of coordinate, not from this commit. No ordinary input is near it. Not counted.

## Not checked

Questions 1 and 4 of the brief, apart from the redundant pairs above: in all 124 that both versions answer, with weights up to 100 million apart, the labels equal main's and the estimates agree to 2e-11. Replicate weights with a standard error of 0. No suite and no study ran. CI on f00c0d6c was not finished; its one failure was `row-hold`, which the hold causes.

## Commands

`bash run.sh TREE SCRIPT [ARG]` runs a script on a worktree under `/tmp`: `tm` is f00c0d6c, `before` bd5f8c44, `parent` 0d8a2302, `base` main at f692d5fe. `bash mut.sh NAME SED` runs the tests on one mutation. Python packages were the newest releases (numpy 2.6.0, scipy 1.18.1, scikit-learn 1.10.0). No library file was changed.
