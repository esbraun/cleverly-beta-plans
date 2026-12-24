# X326 progress

## Current state

- State: the plan is reviewed four times and ready to implement ([plan.md](plan.md), rev 5; last review [plan-review-4.md](plan-review-4.md): implement).
- Branches: none open. The plan and its evidence are on `main`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Waits for: nothing. X321 merged on 2026-12-24 in cleverly-tmle PR 1307, with study D passing every gated cell.
- Next step: plan section 8. Part A first, alone: it repairs limits of binary means that can cover far below their level. X325 (`codex/x325-folds`) edits `_clamped_limit` too.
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
