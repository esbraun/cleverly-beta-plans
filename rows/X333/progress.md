# X333 progress

## Current state

- **State:** R2, R3, R5 and R6 of [plan.md](plan.md) rev 6 are built, documented and pushed. R1 and R4 are not written.
- **Branches:** `claude/project-thread-mb414w` in cleverly-tmle, head `99c12bd271e9`, merge base `e5b8b2c1`.
- **Open PRs:** cleverly-tmle 1344, with the body [pr-body.md](pr-body.md). It must not merge while the row has a hold.
- **Running jobs:** none.
- **Reviews due:** the repeat of the [implementation review](implementation-review.md), whose findings are fixed, and the independent review, which should read the
  bootstrap accounting (R5).
- **Open decisions:** Eric has not chosen between reporting the estimate without the singular fold's values
  (recommended, what the plan describes), refusing such fits, and shipping only R2, R3, R5 and R6 now. A card is open in
  the thread "Replace singular matrix error for rare features". Nothing may say or imply that he approved one.
- **Next step:** fix the findings of both reviews, clear the hold, merge the first PR. Then build R1 and R4 as
  separate commits, which must not merge before he has chosen.

## Where the build differs from the plan

- The terms in a message are those the unidentified direction loads on, which can be more than the plan's "does not vary"
  rule names: `['a', 'a:V']` at codings 37.2/41.9 and `['a:V']` at 0/1.
- For a continuous dose the predicted rows are the coarse quadrature nodes. The doubled rule's nodes carry no weight.
- The check of the Gram matrix inside a stratum is counted for R5 as well as the check of the whole sample.
- Under `strata=` the shift of R6 is read per stratum block, each relative to its own fitted size.
- The plot of a withheld bootstrap raises, as it does for a survival fit that withheld it.
- A bootstrap loses replicates to R5's count only on point-treatment fits. Longitudinal rank errors stay plain failures.

Two consequences the plan does not state as plainly:

- R2 retires, for a point-treatment `msm=` on discrete arms, the shipped behaviour "keep the value and withhold only the
  intervals that read the empty cell" (X319, X336). A projection of a two-arm contrast keeps it.
- A replicate-weight or jackknife refit that R2 refuses fails for every coefficient. The plan says "as now", but the refit
  used to fail only for the coefficients that read the cell. It is kept, because on an unsaturated basis the other
  coefficients read the arbitrary prediction too.

## Evidence of the build

- R6: [stopping_rule.py](evidence-build/stopping_rule.py), X351's 240 fits at four codings. Largest spread over the codings
  in standard errors, before and after: pooled 2.2e-10 and 4.7e-11 (150 rows), 1.6e-10 and 4.9e-14 (300 rows); by fold
  2.6e-4 and 5.7e-11, 2.3e-4 and 9.9e-11. Largest move at a 0/1 coding: 9.7e-11.
- R6 on a registered cell: [registered_cell_move.py](evidence-build/registered_cell_move.py), 40 draws of `pooled_crr_4k`:
  at most 7.1e-11 standard errors, 4 of 40 fits differ in any bit. That is below what library versions move, so
  `recorded-before.md` takes no row.
- `DRTMLE` keeps a small dependence on the coding from its own alternation, which stops on scores in the feature's units:
  2.9e-5 relative at 37.2/41.9 on a rare feature with rows in every arm, 7.6e-7 on a common one, and 1% with least squares
  as the reduced learners on the rare one. It is not a rank failure, and this row does not fix it.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-27: claimed; plan rev 1 written ([plan.md](plan.md)).
- 2026-12-28: plan review: 1 blocker, 4 majors ([plan-review.md](plan-review.md)); rev 2 adopts all.
- 2026-12-28: repeat review: 2 majors ([plan-review-r2.md](plan-review-r2.md)). Trial runs in `evidence/`; rev 3 written.
- 2026-12-28: review of rev 3 ([plan-review-r3.md](plan-review-r3.md)); rev 4 written.
- 2026-12-28: rev 5 written from [the check](independent-plan-review-check.md).
- 2026-12-28: repeat of the challenge checked: 0 blockers, 2 majors; rev 6 written. Plan phase done.
- 2026-12-28: claimed for implementation. R2, R3, R5 and R6 built, with docs and tests, and pushed at `e10062d36b03`.
- 2026-12-28: implementation review: 1 blocker, 3 majors, 3 minors; all fixed at `f7f3e0afcec0`; PR 1344 opened.
- 2026-12-28: [repeat review](implementation-review-r2.md) of the fixes: merge, 0 blockers, 0 majors, 1 minor (a test, added). Main is merged in locally; PR 1344 waits for the findings of the independent review and for cleverly-tmle 1340, which merges first and conflicts in the imports of `_strata.py`. The next push holds the merge of main, the added test and the change that names a stratum only when a refusal needs it.
- 2026-12-28: the patch of [the check](independent-review-check.md) applied and pushed at `99c12bd271e9`; its new test fails without the `tmle.py` part. The commit is `git diff 7a19cda9..99c12bd271e9`.
