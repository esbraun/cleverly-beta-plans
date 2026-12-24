# X326 progress

## Current state

- State: Part A is in CI with its final rule (plan rev 7). All reviews are answered in [remediation.md](remediation.md), with no blocker or major left. Merge as a merge commit when every job is green.
- Branches: cleverly-tmle `claude/project-thread-r5yci1`.
- Open PRs: cleverly-tmle 1310 (labelled `full-ci`, because shared evidence code changed).
- Running jobs: none.
- Open decisions: none.
- Waits for: nothing. X321 merged on 2026-12-24 in cleverly-tmle PR 1307, with study D passing every gated cell.
- Next step: merge PR 1310, then Part B from [brief-part-b.md](brief-part-b.md). X325 (`codex/x325-folds`) edits `_clamped_limit` too; whichever lands second merges main and keeps both.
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
- 2026-12-24: paired probe done (`evidence/paired-*.csv`): every gated cell of both registered studies stays inside its band, so both stand, each with a ledger row.
- 2026-12-24: [impl-review-b.md](impl-review-b.md) (1 major, a stale sentence) and [impl-review-c.md](impl-review-c.md) on the merge with X325 (2 majors, both missing tests): all adopted. The combined code was right.
- 2026-12-24: cleverly-tmle PR 1310 opened, on main with X325 and X317.
- 2026-12-24: [X329](../X329/scope.md) opened: a rerun of `learned-rule-ovb-limits` stops at S5 on main.
- 2026-12-24: independent review: 1 major (the root rule fails with nearly all outcomes in one arm), 6 minor. Plan rev 7 replaces the root; [evidence/rules/](evidence/rules/) compares eight rules on 15 laws.
- 2026-12-24: [impl-review-d.md](impl-review-d.md) of the new rule: 0 blockers, 0 majors, 7 minors, 3 nits, all adopted ([remediation.md](remediation.md)).
- 2026-12-24: the paired probe of the shipped rule passes all 165 gated readings, the diagnostic covers seven laws, and review e and the second independent pass are answered. PR 1310 pushed with the final numbers.
