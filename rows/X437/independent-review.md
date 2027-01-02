# X437: independent review of the plan and the build

**Verdict: clear.** 0 blockers, 0 majors, 1 minor. Read at cleverly-tmle `223f77da`, on `c5e25d03`.

The check is one function, called where a fit is configured, where its splits are drawn, and where a saved fit is targeted again. It runs only when a row has weight 0, so other fits cannot move. It names the arm by the user's own label and gives the remedy.

## The three points the build asked about

1. **A learned policy counts as needing every arm.** Keep it. A learned rule compares the predicted outcomes of all arms to choose one, so an arm without data takes part in the choice even when it is not chosen. The refusal costs the user nothing: deleting the rows of weight 0 gives the fit they want.
2. **The subset refutation drops a draw that lost an arm.** Keep it. Its summary gives the number of repeats it kept: 6 of the 10 requested when one weighted row held the arm. The placebo test permutes the treatment over all rows, so there the arm gets weighted rows back, and it ran.
3. **The unfinished test run.** The static tier had one failure, the list of reviewed functions that read a treatment column; the reviewer added the new one. Mypy, ruff and the 106 tests of the neighbouring checks pass here. CI runs the rest.

## Minor, left as it is

The subset summary does not say that draws were dropped, only how many were kept. The refutation guide says it.

## Checks with no finding

[routes.py](independent-review/routes.py) on `bbd08db4` and on the build:

- `TMLE`, `CTMLE`, `DRTMLE`, `AdaptiveIPTW` and a two-arm fit give the same message. Before, `TMLE` and `CTMLE` gave a number, `AdaptiveIPTW` a `ZeroDivisionError` and two arms "arm_fractions must lie in (0, 1)".
- A stratum that lost the arm is named. The same data without the request for strata still fit.
- Fixed regimes that do not use the arm still fit, and one that uses it is refused.
- An arm whose weighted rows all lack an outcome was refused already, with its own message.
