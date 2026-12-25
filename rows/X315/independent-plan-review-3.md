# X315 third independent review, plan rev 7

**Verdict: runs may not start, and the feasibility runs are not needed. The hold stays until Eric decides
what to do with the cells that stay red.** The twelve hurdles settle the last review's objection. They also decide the question:
rev 7's rule misses the first of them by a factor of five. With the plan's exposure floor in place, even a
correction that knows the true answer misses it.

Counts: 1 blocker, 1 major, 1 minor.

Read at plans `1348b94a` and cleverly-tmle `19982e5de59`. There is no code for rev 7's rule. I changed the merge test of the
last review's prototype to §3's range check and ran it with fresh seeds, not on registered or reserved streams
([probes/independent_plan_review_3.py](probes/independent_plan_review_3.py)). The earlier
prototype reproduced the plan's witnesses; the projection and floor are unchanged since then.

## The two questions

**Do the hurdles and the class bound settle the finding that owned cells stay red?** The hurdles do. The bound does not.

- The twelve U0 values and limits agree with the registered records. The screen asks each cell for the fall it needs, takes the worst-case
  reading, comes before any safety run and stops on one miss. A rule can no longer pass for the wrong reason.
- The class bound is correct but cannot answer its question (finding 2).

**May feasibility work start while the row is on hold?** No run may: the rule on [holds](../../guide/process.md) has no exception for
feasibility. Lifting the hold for these runs is not worth it either, because their result is already clear (finding 1).

## Finding 1. Blocker. The rule fails its own first screen, and the exposure floor is why

"Needed" is d = log(U0/b). "Rev 7" is the mean fall in log SE on fresh draws.

| owned cell | needed | rev 7 (MCSE) | draws | reading |
| --- | ---: | ---: | ---: | --- |
| Case-control J=1 EY0 | .0254 | .0044 (.0009) | 400 | short |
| Case-control J=1 log RR | .0056 | .0027 (.0006) | 400 | short |
| Case-control J=3 EY0 | .0127 | .0025 (.0007) | 130 | short |
| OVB ATC upper, worst case | .0072 | .0052 (.0003) | 130 | short |
| OVB ATC lower, worst case | .0036 | .0051 (.0003) | 130 | reaches |
| Medium vs high ATE, OR, RR | .0024 to .0026 | .0048 (.0005) | 90 | reaches |
| Low vs high RR | .0004 | .0039 (.0005) | 90 | reaches |
| Case-cohort ATE, declared sampling | .0020 | .0029 (.0009) | 30 | open |
| Case-cohort, parametric and booster | .0014, .0002 | not run | | open |

The plan starts with the case-control wave and stops if any of its three cells misses. All three do.

**No constant for the floor fixes this.** The floor c keeps each carrier's inverse weight at or above c times its present value.
Law 25 needs it: there the rule pools a region whose level was right, and the interval becomes too short.

| floor c | J=1 EY0 fall, needs .0254 | J=3 EY0 fall, needs .0127 | law 25 SE/SD, needs .92 |
| --- | ---: | ---: | ---: |
| .959 (rev 7) | .0044 (.0009) | .0025 (.0007) | .94 |
| .90 | .018 (.002) | not run | .89 |
| .85 | .025 (.003) | not run | .86 |
| .80 | .028 (.003) | not run | .82 |
| none | .027 (.007) | .016 (.002) | .81 |

Repairing J=1 takes a floor near .85 or lower. Law 25 fails from about .935 down. (Its SE/SD at 20 is .971 against the exact SD, from the
last review. The table applies the measured mean fall to it.)

**A better merge rule does not fix it either.** I replaced each level's multiplier with its true value, which no fitted rule can know, and
kept the floor. The mean fall is .0074 (.0009, 1,290 draws) for J=1 EY0 and .0040 (.0010, 500 draws) for J=3 EY0, under a
third of what each needs. Without the floor the same correction gives .080 and .036. So the excess width is
noise in the levels, as the row says, and the floor blocks its removal. These draws do not cover the log RR.

**What this shows and what it does not.** No rule that corrects level noise and keeps this floor can be expected to repair the two EY0 cells. A looser
floor lets a wrong merge break law 25. This is evidence on these laws, not a proof. It does not exclude a different kind of
safeguard, for example one that can tell a wrong merge from a noisy level. Nobody has proposed one yet, and with a floor of .90 the true-value
correction would reach both cells (.034 and .022), so the gap is one of knowledge, not of arithmetic.

**Remediation.** This is the case in [scope.md](scope.md) criterion 1: "or the row shows that they cannot and Eric accepts it".
Take the choice to Eric before any more work on the rule:

1. **Accept the red cells and close the row with no code change.** The intervals are slightly too wide, never too short: the owned cells cover .957 to .973.
   This is what I recommend. The rule removes .3% to .5% of the SE where it works, and it needs new code and the full safety programme.
2. **Ship rev 7's rule for the cells it can repair and accept the rest.** At least four cells stay red, one of them in the
   OVB study. The case-cohort cells need more draws first.
3. **Keep the row open to look for a new safeguard.** This is new research with no candidate in hand.

## Finding 2. Major. The class bound will come back undecided

I implemented [yield-bound.md](yield-bound.md): the dual, every contiguous partition, the balance and the floor.
The algebra holds. My bare variance matches the reported SE up to the leverage factor (1.0013 on the SE scale). The bound sits
within .0003 of a member of the class that attains it, so it is tight.

| cell | needed | class bound (MCSE) | draws |
| --- | ---: | ---: | ---: |
| J=1 EY0 | .02535 | .0254 (.0003) | 740 |
| J=3 EY0 | .0127 | .0188 (.0003) | 250 |

- For J=1 the bound equals the hurdle to three digits. No affordable number of draws separates them. For J=3 it is above the hurdle.
  The plan would read both as "a loose bound proves nothing" and stop with no answer.
- The bound is high because the oracle picks, on each draw, whatever makes the SE smallest. It lowers the levels it can and pays as little
  balance as it can. A rule that did this would be biased toward short intervals, so its yield is not a yield any safe rule can have.

**Remediation.** Drop the bound, or replace it with the true-value correction of finding 1, which asks how much of the excess is
removable noise once the floor applies. That one gives a clear answer.

## Finding 3. Minor. Rev 7 is still safe on the laws I could check

It is not a defect, but record it if Eric picks option 2. Laws 23 and 24 are unchanged (EY1 falls .0011 and .0003, 100 and 60 draws). On law 26 EY1 goes from SE/SD
.974 to .943 and smoothed cover from .948 to .940 (250 draws). On law 25 the fall is .033 and smoothed cover goes from .949 to .941
(150 draws). About 30% of the case-control fits widen, so the minor finding on widening still applies.

## Status of the second review's findings

| finding on rev 6 | status |
| --- | --- |
| 1 blocker, the screen would pass a rule that repairs nothing | The screen is settled. The yield is not (finding 1) |
| 2 minor, widening | Settled, now reported both ways |
| 3 minor, complexity | Settled in the text. One range check replaces the subrun tests |

## Limits

The prototype is mine, so an implementation can differ in rounding and ties. "Needed" assumes pure scaling, as the plan does.
The true-value correction ignores the balance condition, so it is a benchmark, not a bound on the class. Members of the class can beat it, as finding 2 shows,
but only by choosing narrow levels over true ones. The multi-arm, case-cohort and safety readings rest on few draws, and the two
cells marked open are not settled here.
