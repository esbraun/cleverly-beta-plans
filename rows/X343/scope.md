# X343 scope

**Problem.** An interval of a longitudinal working model is shown when the coefficient rests on a group of rows whose outcomes are all equal, if the outcome has more than two values and the link is linear. The residuals of those rows are near 0, so the standard error is too small.

`constant_cells` (`src/cleverly/inference/_projection_leverage.py`) reads a set of silent cells together only for an outcome with two values, or for a link whose range has a finite end. Under a linear link and any other outcome it withholds only a cell that alone sets a direction. A group with two regimens, or with a continuous modifier, has several cells, so none is alone.

The check in the cleverly-tmle code of X336 (`afbc610f`) found it, after the thread of X327 saw the same with nested mean models. X336 does not change this rule, so the gap is on main too. It was not run there.

## Reproduction

`probes/zero_group.py`: `LTMLE(msm=)` with an identity link, 600 rows, two nodes, regimens never and always. The outcome is zero-inflated: positive with probability .1 in a group of 12 rows, .5 elsewhere, and then uniform on 0 to 2. The table reads the coefficient of the group. "Zero" means that the 12 outcomes are all 0.

| modifiers in the model | group | fits | shown | median SE of the shown | coverage of the shown |
| --- | --- | --- | --- | --- | --- |
| the group | zero | 38 | 33 | .038 | .58 |
| the group | not zero | 112 | 103 | .079 | .88 |
| the group and a continuous one | zero | 38 | 37 | .040 | .57 |
| the group and a continuous one | not zero | 112 | 103 | .080 | .88 |

The continuous modifier is not needed. The shown intervals carry the status `sparse_arm_plugin`. 150 fits a line of modifiers, so a coverage of .57 has a Monte Carlo error of .08.

## What to build on

[X327's plan](https://github.com/esbraun/cleverly-beta-plans/blob/1d7f3c3b926cde32cde52e436c9c4214b039aa89/rows/X327/plan.md) solves the same problem for nested mean models: the events behind an estimate, and the share of its variance in directions that only rows of one value read. Check first whether that rule fits a working model as it stands.

Open points: the blip projection and the point projection of a continuous outcome read the same kind of variance and were not run; and the .88 of the groups that are not all zero is a cost of 12 skewed rows, not of this gap.
