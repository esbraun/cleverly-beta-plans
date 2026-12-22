# X237 progress

## Current state

2026-12-22, end of the plan phase.

- **State:** the plan is reviewed and ready. Implementation of Part A is next, from [plan.md](plan.md) rev 6. Part B
  (longitudinal) comes after Part A ships.
- **Branches:** none with commits. No library code is written. The plan cites lines at cleverly-tmle `4940e26b`.
- **Open PRs:** none.
- **Running jobs:** none. Scratch: none that is needed; every pilot is in `pilot/`.
- **Open decisions:** the .02 limit, on a decision card to Eric in the Claude project thread "Protect wide-data ATE
  intervals [X237]". The default is .02. At .05 the limit, the study cells and the docs change, and the plan needs a
  revision and review. The library PR waits for the answer.
- **Next step:** from current main, write `design_columns` and `design_width` in `_support.py` with their count and unit
  tests (plan sections 3 and 4), then follow section 8.
- **Reviews:** five, all remediated. The last found no blocker or major. The review files say why each rule is as it is; read
  them only for a question the plan leaves open.
- **Hold:** no cleverly-tmle PR before the 0.2.12 release PR is in. Pushing a branch is fine.
- **Before the study is declared:** cell 7 needs a pilot of its exact design (plan section 5, "Pass probability").
- **Stop rule:** if a registered cell moves label and section 4 does not name it, revise the plan. Never raise the limit.
- **Overlap:** X238 also edits `support_for` and the reason texts. Whichever lands second merges main.
- **Useful scripts:** `pilot/pilot5.py` to `pilot7.py` (coverage at the limits), `pilot/review4/spline.py` and
  `pilot/review5/arms.py` (the registered cells of the evidence test).
