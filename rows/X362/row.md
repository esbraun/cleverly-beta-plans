---
priority: S2
title: [A fitted policy at a categorical visit gives every unit the policy of fold 1](scope.md)
status: free
owner: none
next: build it from [the scope](scope.md), which holds the plan
---

## Log

- 2026-12-28: X362 opened from X355's tests and ranked S2. `LTMLE` with a `FittedPolicy` at a categorical visit returns the mean under fold 1's policy (1.0122) in place of the fold average (about .5), with an interval and no warning. `SDR` gives .51. The fix is to stitch the policy and its level maps by fold.
