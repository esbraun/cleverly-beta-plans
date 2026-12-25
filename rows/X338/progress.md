# X338 progress

## Current state

- State: the plan phase is done. [plan.md](plan.md) rev 4 passed its [review](plan-review-4.md). No library code exists. cleverly-tmle PR 1316 (X319) merged on 2026-12-25. The rule of rev 4 is now superseded in part (next section). Implementation waits for X340's code in main, and that waits for the S-l3 PR of X54 (cleverly-tmle PR 1318).
- Branches: none in cleverly-tmle. The plan cites code at `482e8188`, an earlier head of PR 1316, whose lines have moved since.
- Open PRs: none in cleverly-tmle.
- Running jobs: none.
- Open decisions: none.
- Next step: revise the plan for the decision below and have the revision reviewed. When X340's code is in main, take [plan.md](plan.md), section 8, step 2: repeat the first table of [results.md](evidence/results.md) on main, then the census with the final rule. Then code and tests, the implementation review, and one independent review of the finished change before the pilot.

## Decision from X340

Settled on 2026-12-25 in [X340's plan](../X340/plan.md), sections 2 and 8, after three reviews.

- **First trigger.** The first trigger of the status is no longer the clipped share of rows. A coefficient is withheld when its own ratio $R$ is under .95, with $R=\widehat{SE}(D_b)/\sqrt{\widehat{SE}(D_b+O)^2+\bar O^2}$. $D_b$ is the coefficient's curve and $O$ is what the bound left out of it. This replaces the 5% share, the count of read rows and the loading-weighted share.
- **Where $O$ comes from.** $O=M^{-1}\sum_c h_c\varphi_c O_c$ over the cells' `omitted_curve_scaled`, which X340 files on every cell of an `msm=` fit. For a blip, $O$ is the curve at the raw retention and the raw cell probabilities, minus the shown curve.
- **Second trigger.** It stays: under `"auto"`, a row that the coefficient reads with a cumulative probability under .01, and a relative SD over .125. The exact-zero test of the loading stays for this flag only.
- **Shared code.** `omitted_ratio`, `BOUND_RATIO_CUT` and the field `bound_ratio`, which is `None` on coefficients until this row sets it.
- **Evidence so far.** $R$ separates the strata and the smooth modifiers that needed two shares here ([X340 results](../X340/evidence/results.md), section 4). The laws and study cells of rev 4 still serve. Its gates that read a share must be restated.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened, gap reproduced, plan written and reviewed four times. Row X340 came out of the second revision.
- 2026-12-25: X340 replaced the 5% line by a ratio of standard errors. This row follows it, so rev 4 needs a revision.
