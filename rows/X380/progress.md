# X380 progress

## Current state

- State: two rules failed the tests declared for them ([first](confirmation.md), [second](confirmation-2.md)). No library code was written, and no independent challenge was asked for.
- Branches: none with library code.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none. The coordinator chose the second attempt, and that a failure of it means a fresh planner. Eric has not decided on either.
- Next step: a fresh planner writes a new plan. Start from "What the failures share" in [confirmation-2.md](confirmation-2.md).
- For that plan:
  - Every design and draw number named in the two confirmation files and in `probes/sweep.sh` is used. They may choose a rule, and may not test it. Designs with three periods are the hard ones.
  - Point-treatment fits belong in this row: they run through the same `correct`, and main has the defect there too.
  - `probes/proto2.py` handles the replicate form (the target, the degrees of freedom of a lost combination, the unseen share) and passes the 253 tests of the correction. The row route for single rows is not in it.
  - `probes/sw2.py` and `tab2.py` test any new root with one more function. The eight designs took about 45 minutes on 4 cores.

## Log

One dated entry per step, newest last.

- 2026-12-29: row opened.
- 2026-12-30: claimed; the five draws reproduced; two causes found, of which the scope names one.
- 2026-12-30: plan rev 1 drafted, with a symmetric root and a cap of 5, chosen on six designs.
- 2026-12-30: its test on six fresh designs failed clauses 1 and 2. The rule is not to be built.
- 2026-12-30: the coordinator, not Eric, chose to plan a second rule. Its test was declared and pushed before its draws (`38c2d798`).
- 2026-12-30: the second rule failed clauses 1, 2 and 3. The row stops with it and waits for a fresh planner.
- 2026-12-30: scope corrected with the size on main and the reason why the severity stays S2.
