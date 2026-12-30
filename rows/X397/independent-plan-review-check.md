# X397: check of the independent review of plan rev 1

Checked by the plan's own session on 2026-12-30, on cleverly-tmle `2e70534f`, with the review's scripts in [evidence-review](evidence-review/). Every finding holds, so no second opinion was needed.

| finding | verdict | what was run |
| --- | --- | --- |
| Blocker 1, A withholds a usual-size interval | **confirmed** | Seeds 32025 (90 rows) and 32071 (100 rows) on `main` and on the trial patch: same estimate and variance, lost share .00973 to .01015 and .00987 to .01029, shown on `main` and withheld on the trial. `ordinary.py` gives the review's counts: 10 of 1,000 splits, 8 of them covering |
| Major 2, the residual degrees of freedom | **confirmed** | Two rows with scores (1, 9), pulls (1, 1/9) and weights (1, 9): one residual direction, and the plan's formula gives 12.65. It is right only when the pull is proportional to the score over the weight |
| Major 3, few residuals can all miss the variation | **confirmed** | `edge.py`: at 3 and 4 residual degrees of freedom the trial shows the same 41 and 33 intervals as `main` |
| Major 4, other callers | **confirmed** | `effect_curves.py:2829` builds the marked piece for score assessment. `_joint_law` (`effect_curves.py:416`) never tests a combination. The rest by reading |
| Major 5, sound saturated modifier fits | **confirmed** | `em.py`: `main` shows 100 and covers 95, the trial shows none. The estimate equals an ordinary regression on independent rows |
| Major 6, B gives back an interval that can miss | **confirmed** | `rare.py`: 90 of 100 on the trial. `mc.py`: .831 of 20,000 at two rows per arm in two folds with a 20% tail |
| Major 7, the check of section 5 | **confirmed** by reading | `cells.py` has one seed stream, one count per group and no exponential errors. If the cells without a weightless fold fail, A is at fault, so "ship A alone" is the wrong fallback |
| Major 8, units of the basis | **confirmed** | `binary.py`: with the basis times .1 the trial shows all 20 that it withholds at scale 1. It is a slip in the trial patch, not in the written formula |

## What follows

**The rule is parked.** The blocker alone could be met by an exception for well-filled folds. Together the findings say more than that:

- The repair needs a variance scale from the fold-targeted residuals, and in the fits that matter there are almost none. A cutoff at 3 does not mend that (majors 2 and 3).
- What is lost is sometimes replaced, exactly in some modifier models and by half in a two-arm model. The lost share alone cannot tell them apart, so A takes away sound intervals (major 5).
- B is not safe on its own condition either. In the eight-row cell the lost share is 0 and the interval covers .83 under a skewed outcome (major 6). So the condition that the scope asked for was not found.
- The gain is small. These fits have about as many rows in a fold as terms, they read `experimental`, and the default pooled targeting avoids them. A weightless fold passes the other checks in about 1 to 3% of random splits at 20 to 40 rows of weight.

So behaviour stays as it is: a weightless fold keeps its interval withheld, which is safe. The row becomes a documentation row ([scope](scope.md#what-is-left)).

**What would reopen it:** a user who needs fold targeting with such folds, or a derivation of the full variance of a fold-targeted projection, with the update's noise in the projection residual counted. X402 may give the second for arm means.
