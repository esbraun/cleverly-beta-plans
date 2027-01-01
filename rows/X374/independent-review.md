# X374: independent review of the build

2027-01-01. **Verdict: clear to merge.** Branch `codex/x374` at `84d2ff98`, on main `f53face3`. **0 blockers, 0 majors, 0 minors.**

| point | result |
| --- | --- |
| the rule | the edit in `fluctuation/iterative.py` is the one of plan §2, word for word. Every other line in `src` is a docstring |
| my own inputs | the longitudinal fits of the plan review (`longi.py`): on main 9 of 12 fits with the rough pilot warn under `"best"` and not under `"last"`, or move. On the branch all 12 equal `"last"` |
| tests | all 145 in `test_projection_basis.py` pass |
| mutations of my own | each fails: the exception only under a declared rule (2 tests), the old index with the new state (7), the exception only without a companion fit (1) |
| minors of the plan review | all five are in: the distance to the solved fit, the two-node fit, the event-free cell, the `LTMLE` docstring with row D5, and no claim about Newton |
| other fits | the builder's 38 records outside the change are identical to main. No threshold, seed, label or shared test moved |
| studies | none, as planned |

The modules that the builder did not finish run in the pull request's CI.

## The builder's open question

`TMLE.retarget` is a fault of its own, older than X374. It is wider than the builder saw in one way and milder in another. A plain ATE with few treated people comes back 20% narrower and `supported`. But the cases in the builder's list do not bring back a withheld interval: the fit shows the same interval there, and only the caution is lost. It is now [X427](../X427/scope.md), S2.
