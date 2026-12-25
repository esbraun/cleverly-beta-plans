# X340 progress

## Current state

- State: [plan.md](plan.md) rev 5 is written and waits for its repeat review. The library change is written on the branch with its tests (sections 3 and 4), and the reference pages are drafted. No PR.
- Branches: `claude/project-thread-qairtg` in cleverly-tmle, from main `467d1647`.
- Open PRs: none in cleverly-tmle.
- Running jobs: the census with the prototype (`run4.sh`, 18 then 27 studies), and all draws of `law_s`.
- Open decisions: none.
- Next step: the repeat review of rev 5, the census table (`census/results.md`), then the pilot. The census hit the condition of plan section 2a, question 4, in two places. Both are answered in plan section 5a:
  1. **Raw zeros.** A cross-fitted cell mean can give a held-out follower a raw probability of exactly 0. The rule sets R to 0 there. It withholds 5% to 20% of the draws in registered cells that cover well: `eliminated-competing-events` (`ltmle_time_varying_crossfit`, t=2), `point-treatment-survival-crossfit` (`three_arm`, t=3), `longitudinal-repeated-crossfit` (`law_s`, t=3) and `weighted-ltmle-crossfit`. Being measured: whether those draws miss, and two other readings of such a row (leave it out of the omitted curve, or give it the held-out follower share of the rows that read a 0).
  2. **The structural model check.** `StructuralNestedMean` `check_model` refuses when its nonparametric `LTMLE` contrast is withheld (`structural.py:5018`), which the plan does not list. In `warning_rate/sp_f10__model_check` the ratio withholds one in 55% of the draws or more. The registered size there is .069, above .05, so the clipping may explain it.

## Log

One dated entry per step, newest last.

- 2026-12-25: row claimed, gap reproduced, rule chosen from 71 configurations, plan rev 1 written.
- 2026-12-25: first plan review and rev 2.
- 2026-12-25: second plan review and rev 3.
- 2026-12-25: third plan review and rev 4. The decision for X338 is in its [progress.md](../X338/progress.md).
- 2026-12-25: implementation phase claimed.
- 2026-12-25: census first pass done, second pass running. It reopens the plan in two places (Current state).
