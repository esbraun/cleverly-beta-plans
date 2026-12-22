# X237 progress

## Current state

2026-12-22, end of the plan phase.

- **Phase next:** implementation of Part A, from [plan.md](plan.md) rev 6, sections 3 and 4. Section 8 gives the order. Part B
  (longitudinal) comes after Part A ships.
- **Code:** none written. The cleverly-tmle branch `claude/project-thread-7rcvsd` has no commits of its own. Start from
  current main; the plan cites lines at `4940e26b`.
- **Reviews:** five, all remediated. The last found no blocker or major. The review files say why each rule is as it is; read
  them only for a question the plan leaves open.
- **Waits on Eric:** the .02 limit, on a decision card in the Claude project thread "Protect wide-data ATE
  intervals [X237]". Work goes on with .02. At .05 the limit constant, the study cells and the docs change, and the plan
  needs a revision and review. The library PR waits for the answer.
- **Hold:** no cleverly-tmle PR before the 0.2.12 release PR is in. Pushing a branch is fine.
- **Before the study is declared:** cell 7 needs a pilot of its exact design (plan section 5, "Pass probability").
- **Stop rule:** if a registered cell moves label and section 4 does not name it, revise the plan. Never raise the limit.
- **Overlap:** X238 also edits `support_for` and the reason texts. Whichever lands second merges main.
- **Useful scripts:** `pilot/pilot5.py` to `pilot7.py` (coverage at the limits), `pilot/review4/spline.py` and
  `pilot/review5/arms.py` (the registered cells of the evidence test).
