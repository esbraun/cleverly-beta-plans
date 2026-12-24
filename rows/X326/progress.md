# X326 progress

## Current state

- State: Part A is implemented; review 1 is remediated; the paired probe of the registered studies is finishing, then review 2 and the PR.
- Branches: cleverly-tmle `claude/project-thread-r5yci1` @ 565c5fc2 (pushed).
- Open PRs: none.
- Running jobs: the probe in the row thread's container (scratch `/tmp/probe`), no study.
- Open decisions: none.
- Waits for: nothing. X321 merged on 2026-12-24 in cleverly-tmle PR 1307, with study D passing every gated cell.
- Next step: `recorded-before.md` rows from the probe, review 2, PR. X325 (`codex/x325-folds`) edits `_clamped_limit` too; whichever lands second merges main and keeps both.
- Follow-up: [X328](../X328/scope.md), whether other registry rows need a cap on p^2/n.

## Log

One dated entry per step, newest last.

- 2026-12-23: row opened.
- 2026-12-24: claimed for the plan phase.
- 2026-12-24: pilots run ([evidence/pilot.csv](evidence/pilot.csv)); coverage defect found in the limits of binary arm means; plan rev 1.
- 2026-12-24: [plan-review.md](plan-review.md): amend then implement. Rev 2 adopts all 15 findings, with two more pilots ([evidence/variants.csv](evidence/variants.csv), and an adaptive fit with a steadier learner).
- 2026-12-24: [plan-review-2.md](plan-review-2.md): amend then implement. Rev 3 adopts all 10 findings.
- 2026-12-24: [plan-review-3.md](plan-review-3.md): amend then implement. Rev 4 adopts all 6 findings.
- 2026-12-24: [plan-review-4.md](plan-review-4.md): implement. Rev 5 fixes its 2 nits and records that study D passed. The plan phase is done.
- 2026-12-24: claimed for Part A.
- 2026-12-24: Part A implemented. [impl-review-a.md](impl-review-a.md): 0 blockers, 4 majors, 4 minors, 1 nit, all adopted. F1 changed the rule (the tangent, plan rev 6).
- 2026-12-24: `ovb-limit-coverage` replayed at 20 draws a cell on main and on the branch: identical.
- 2026-12-24: found on main, not caused here: a rerun of `learned-rule-ovb-limits` would stop at the S5 cell, replicate 1 ("the estimate reads 'experimental', and the cell's role needs 'supported'"), because the label rules changed after its run. The probe skips that check.
