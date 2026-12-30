# X353 section 5a: check of the independent review

Checked 2026-12-30 by running the reviewer's scripts (`rare`, `inherit`, `alias`, `pilot`) and new ones. All of their outputs come out again, up to the last digits. The [review](independent-review-5a.md) is right in every finding. Rev 9 of [section 5a](plan.md) answers it.

| finding | verdict | answer in rev 9 |
| --- | --- | --- |
| 1. Other registered gates read the wider standard error too | confirmed as a gap | each registered study with such fits was run on its own first draws: [below](#which-studies-the-change-reaches) |
| 2. A screen of 100 draws can clear a cell that fails the registered rule | confirmed (`rare.py`) | no screen. The registered rule reads all draws |
| 3. The upper end of the first control clause can rise | confirmed (`rare.py`) | `decide` reads every clause on the new fits |
| 4. The pilot's licences can change | confirmed (`pilot.py`) | the run's gates stay, because the pilot chose them before the run. An estimate that a new pilot could license is read a second time with the clause, and the higher floor ships |
| 5. A replay does not give the run's rows | confirmed, cause found | X337 (merge `15be3f69`), by bisection. At the run's commit, and today with the old outcome limit, every compared estimate is equal. The floors are measured on the shipped code, and no old sum enters a verdict |
| 6. The example at 11 clusters lies under a shipped floor of 13 | confirmed | the example is gone |
| 7. `k1_l2_none_end` must resolve its raises before the coefficients inherit | confirmed, and already so in the code since `06f4f26a` | `inherit.py` now gives (30, 30, 30) |
| 8. Equal early contrasts can carry two floors | confirmed (`alias.py`) | said in the plan and on the page. Each key speaks for itself, and the lower one is measured on its own |
| 9. 28 designs, not 30 | confirmed | corrected |
| on X385: a careful 40 must be replaceable | accepted | the 187 are marked as not measured, and X385's reading may replace them by a lower number |

## The tools and their checks

| check | result |
| --- | --- |
| `measure.py` against the committed sums, first 100 draws of `k2_l2_censored_end` at 30 clusters, 24 cells | largest difference 0 |
| the gates of `measure.py` on all 1,001 keys | no plan is gated in part, the dynamic plans leave every fit |
| `splice.py --check`: 28,166 estimates refitted at the old limit against the run's rows | estimates, both standard errors, shown sets and degrees of freedom all equal |
| `predicate.py`: the draws chosen from the data alone against a refit of every draw, 80 configurations | the same 881 changed estimates |
| `settle.py --same` on 4 configurations with 73 cells | every committed decision and look comes out again |

## Which studies the change reaches

REACH
