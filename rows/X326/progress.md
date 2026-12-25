# X326 progress

## Current state

- State: Part B, step 5 of [brief-part-b.md](brief-part-b.md). `ovb-limit-plain` is declared at cleverly-tmle `d533fa17` and waits for its three runners ([runner-brief.md](runner-brief.md)).
- Branches: cleverly-tmle `claude/project-thread-slk783` (the declared commit; it must not move during the runs) and `claude/project-thread-slk783-partb` (the registry rows, their tests, the registration and the docs). Plans `claude/x326-run-ckpt` (the runners' checkpoints).
- Open PRs: none.
- Running jobs: the eight shards of the declared run, once the runners start.
- Open decisions: none.
- Waits for: the runners.
- Next step: restore the eight shards, `--merge` them at the declared commit, read the gates, fill `_PLAIN_LOWEST` and the `@...@` blanks on the second branch, generate the evidence page, refresh the tutorials, implementation review, independent review, PR.
- Settled while writing the module: the event floors of the binary rows (275 in both) are a function of the primary seeds alone, so they are fixed before the run; shards split every fit's draws evenly, as in `ovb-limit-default-level`, and not by fit, so the runner table of brief-part-b.md is replaced by the one in runner-brief.md; `C5` takes 60,000 draws; the pilot predicts that every gate passes with probability .98.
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
- 2026-12-24: X329 opened (closed 2026-12-25, cleverly-tmle #1315): a rerun of `learned-rule-ovb-limits` stops at S5 on main.
- 2026-12-24: independent review: 1 major (the root rule fails with nearly all outcomes in one arm), 6 minor. Plan rev 7 replaces the root; [evidence/rules/](evidence/rules/) compares eight rules on 15 laws.
- 2026-12-24: [impl-review-d.md](impl-review-d.md) of the new rule: 0 blockers, 0 majors, 7 minors, 3 nits, all adopted ([remediation.md](remediation.md)).
- 2026-12-24: the paired probe of the shipped rule passes all 165 gated readings, the diagnostic covers seven laws, and review e and the second independent pass are answered. PR 1310 pushed with the final numbers.
- 2026-12-24: Part A merged in cleverly-tmle PR 1310 (`86918701`), every CI job green.
- 2026-12-24: claimed for Part B. Study module, property gates and pilot script written; pilot started.
- 2026-12-24: [design-review.md](design-review.md), first pass, before the pilot ended: 0 blockers, 3 should-fix, 5 nits. All three fixed (C5 at 60,000 draws, the plain share for the control of the old rule, a function that runs the diagnosis of a red adaptive cell).
- 2026-12-24: registry rows of a bound with no feature written on the second branch, with the plug-in row and its tests; the three `plain` rows stay unbuilt until the study passes.
- 2026-12-25: pilot done, 4,000 draws a fit. It stopped once on a draw whose estimate of nu^2 is negative, where the package reports no bound at all: such a draw is now a counted refusal (3 of the 40,000 draws).
- 2026-12-25: [design-review-2.md](design-review-2.md): 1 blocker (the declared run would have lost such a draw before the refusal gate), fixed. [design-review-3.md](design-review-3.md): queue as is.
- 2026-12-25: declared at `d533fa17`; smoke and timing done (105 CPU-hours in all).
