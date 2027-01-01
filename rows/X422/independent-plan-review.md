# X422: independent review of plan rev 1

**Verdict: amend, then implement.** 0 blockers, 2 majors, 2 minors. Read at plans `da05e7f1`, code at cleverly-tmle `f53face3`.

Documenting is the right decision, but not for the reason given. The amendment changes the reason and the note. No new study or comparison is needed. Scripts are in [independent-review/](independent-review/).

## Majors

**1. The ordinary failures that decided against centring come from a tolerance, not from centring.** The Newton solver stops at an absolute score of 1e-12 (`fluctuation/iterative.py`, `_newton_logistic`), while the loop around it asks for a relative score of 1e-10.
Centring makes Q/g small, so the inner solver stops too early and the loop then repeats without moving. Dividing Q/g by its mean absolute value before the solve changes no solution, only the scale (`inner_tolerance.py`):

| fits unsolved after 1,000 rounds | present method | centred | present, scaled | centred, scaled |
| --- | --- | --- | --- | --- |
| `cn`, 160 draws | 0 | 4 | 0 | 0 |
| weak overlap, n = 200, 160 draws | 2 | 6 | 2 | 6 |
| the other 22 designs, 32 draws each | 0 | 0 | 0 | 0 |

- No ordinary failure is left. What is left is on draws with probabilities of .005 or less, where the present method fails too.
- The present method has the same fault when the outcome is in small units. With Y times .002 it fails in 22 of the 24 designs, on up to 25 of 32 draws, and its public fit warns. That is a separate fault: [X429](../X429/scope.md).

**Why documenting is still right.** I compared both methods, scaled, on fresh draws with a limit of 200 rounds (`pairs.py`; z is for the paired difference in squared error, and a negative z favours the present method):

| design | RMSE present / centred | z | bias | past 20 rounds |
| --- | --- | --- | --- | --- |
| 200, o = .5, declared | .290 / .290 | .1 | -.006 / -.005 | 31 / 161 of 500 |
| 200, o = .5, estimated | .265 / .262 | 2.4 | .001 / .001 | 13 / 104 of 500 |
| 1,000, o = .5, estimated | .112 / .112 | 2.8 | -.005 / -.005 | 0 / 4 of 500 |
| 200, o = 2, estimated | .413 / .395 | 2.7 | .139 / .191 | 25 / 142 of 500 |
| 1,000, o = 2, estimated | .214 / .225 | -5.0 | .044 / .070 | 15 / 48 of 500 |
| 5,000, o = 2, estimated | .108 / .112 | -2.1 | .017 / .026 | 0 / 5 of 250 |

- Neither method wins on error. Centring has more bias with weak overlap and passes the default limit of 20 rounds more often, five to eight times as often at n = 200 with good overlap. Coverage differs by .02 or less in all 12 designs.
- Solving for Q/g and 1/g together also removes the dependence. It shows no consistent gain in error over the 24 designs, passes 20 rounds about as often as centring, and left one ordinary draw unsolved (`joint.py`).
- So centring would move the shipped numbers and cost rounds, for no gain in accuracy.

*Fix.* Replace the veto in section 5 and in `comparison.md` with this comparison, and drop the sentence that more rounds do not help an ordinary fit.

**2. The note hides the remedy that already ships, and its example is mild.**

- `form="one_step"` does not depend on the origin when the reduced regression follows the shift. Over 80 declared and 80 estimated public fits, adding 7 moved it by rounding only, 1.4e-14 or less (`one_step.py`). Section 2 states the algebra, but the note for users does not mention it.
- The note's example moves the estimate by .06 SE. That is the median: in the same runs the largest move was .15 SE at n = 600 with good overlap, .34 SE at n = 200, and .36 SE with weak overlap.

*Fix.* Say in the note that the move is usually near .05 standard errors and reached about a third of one in small samples. Then tell the user what to do: use `form="one_step"` if the result must not depend on the origin, with the condition on the learner. Keep the advice to fix the origin before fitting.

## Minors

3. "The effect is bounded" is observed, not shown. Section 2 already says so; keep it out of the note.
4. X415's battery is in cleverly-tmle PR 1405. The repair replaces the `iptw` mark with a reason in `OMISSIONS`. Add the `one_step` form as a case that must pass the shift, which tests the remedy.

## Checks with no finding

- The expansion, the drift term and the doubly robust statement in section 2 agree with the technical page.
- The comparison's own table reproduces, and S3 stands.
- No committed row moves, so no study reruns.

## Next

Amend the reason and the note. I do not need to read it again before the build; I read both with the build.
