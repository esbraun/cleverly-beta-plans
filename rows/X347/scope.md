# X347 Withhold the hazard-survival interval of a regimen whose followers have no event

Opened on 2026-12-25 from finding 3 of the [independent review of X337](../X337/independent-review-check.md). Checked on cleverly-tmle `36006ebb` and `6d0e6ed6`: the defect is older than X337, and X337 does not repair it.

## Finding

`LTMLE` with `survival_model="hazard"` targets a dynamic rule. When no follower of the rule has an event, the hazard score has no finite solution for that rule. The walk stops at the outcome floor, and the result shows a tight interval around the floor. The point fit withholds the interval of an arm with one outcome value (`constant_arm_cell_plugin`). The hazard walk has no such status.

## Severity

S2. The interval is wrong, but every such fit reads `experimental`, reports `max_iter_reached` and warns that it did not converge.

## Evidence

Rule A = W, one visit ([f3.py](../X337/evidence-review/f3.py)):

| input | before X337 | with X337 |
| --- | --- | --- |
| the rule alone, either algorithm | .0005, interval .000485 to .000516 | the same |
| the same with "never treat" beside it | .0005, the same interval | 1e-12, 9.7e-13 to 1.03e-12 |
| n = 40,000, 1% events off the rule, tree, iterative | .0005, .000496 to .000504 | .0000988, .0000981 to .0000995 |

## Proposed repair

Give a regimen without an event among its followers the withheld status that a constant arm has, at each reported horizon, and withhold the contrasts that read it. Check a cause without events and a horizon before the first event by the same rule. Build it after X337 merges, because it reads that row's separation code.

## Why no open row covers it

X337 withholds estimates whose score has no solution on the point and node routes. Its plan leaves the hazard walks out, because they clip at every step. [X345](../X345/scope.md) covers costs.
