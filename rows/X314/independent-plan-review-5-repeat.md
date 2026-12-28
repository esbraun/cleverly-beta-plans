# X314 repeat of the fifth independent review: the fixes at 770aa786

**Verdict: finding 1 and the ordinary half of finding 3 are closed. Finding 2 is not, so the hold stays.**
1 blocker, 2 majors, 4 minors.

Read: the three library commits from 26a892ca2a3b to 770aa786cdda, plan rev 13 and the answers to the
[fifth review](independent-plan-review-5.md) (`codex/x314-review5-plans` @ 19f65d7d0923, not on main yet).
"Today" is e8935ffeb594 on the same draws and folds. I ran no launched study. Finding 4 of the fifth review and the
full route check stay open whatever is said here.

## The fifth review's findings

| Finding | Status | Evidence |
| --- | --- | --- |
| 1. Displacement veto | **Closed** | No fit is refused for displacement. The three cells return 40 of 40 and match today to 0.0003 SE |
| 2. Basis-term fits refused | **Not closed** | All 240 first draws return, as stated. New draws of the same cells are still refused: finding 1 below |
| 3. Movement-limit rule | **Closed for ordinary fits** | On 400 new ordinary draws it explains every miss. Not tested on basis-term fits: finding 3 below |

- **Ordinary law, draws 200 to 399:** 0 of 400 refused, 132 unconverged. The rule calls 131 held and 1 a free cap, and leaves none
  unexplained. All leftover scores together are at most .039 SE for EY1 and .030 for ATE, against .10.
- **All 360 pairs of `route_probe.py`:** no fit and none of 1,400 outputs lost.
- **Missing-outcome cells, first 40 draws of all 47 cells of the three
  studies:** 1 of 1,880 lost (finding 5).

## Findings

### 1. Blocker. The outcome repair refuses valid roots, in the registered `projection-methods` study too

The fixes were checked on the draws that had failed. On the next 200 draws of each cell (indices 40 to 239):

| Fits | Refused by the candidate | Today |
| --- | ---: | ---: |
| `projection-methods`, `dr_glm_4k` | **2** of 200 (130, 226) | published record: 0 of 17,600 |
| `dr_slow_4k` | **1** of 200 (81) | not run on these draws |
| Law P, outcome step, seeds 0 to 239, both sizes and mechanisms | **7** of 960 | 0 |

The study allows 1% lost fits, so `dr_glm` would sit at its limit.

**Cause.** The step finds the root of the clipped score to rounding, then refuses it because the Bernoulli
likelihood of the clipped predictions fell. That test uses the wrong objective. The clipped score is the gradient of another function:

$$M(\epsilon)=\sum_i w_i\{y_i\eta_i-G(\eta_i)\},\qquad G'(\eta)=\operatorname{clip}(\operatorname{expit}\eta),\quad \eta_i=o_i+x_i^\top\epsilon.$$

$G'$ never decreases, so $M$ is concave and every root of the clipped score is its maximum. Inside the limits $M$ is the usual log
likelihood. Outside, it goes on as a straight line. A pinned row makes the two differ, so a correct root can lower the
Bernoulli value. The falls here are 0.00001 to 0.06 in a total near 390. Targeting needs the score equation solved, not that likelihood raised.

This answers the open question in the response. Both options there are unnecessary: the ascent it asks for exists, on $M$.

**Fix.** Compare $M$ at the root with $M$ at the step's own offset, and record the Bernoulli change. With only this changed, all
7 law P fits and all 3 registered fits return.

### 2. Major. The neighbouring-value step is sound but misses about half its cases, and depends on how treatment is coded

**It is sound.** The strict-sign check proves that the arms overlap, so that a finite solution exists. Trying another coefficient changes only the
proposal, and the proof is exact. On more than 1,600 random blocks with separated arms it accepted none.

**It is incomplete.** Law P with an estimated mechanism, n = 600, still loses **5** of 240 fits here (seeds 40, 98, 166, 206, 226).
Today loses none. Two reasons:

- The step runs only when a probability is exactly 0 or 1. Near 1 that happens at a log odds of 37. Near 0 it
  happens only below about −745. In three of the five the extreme rows are untreated, with a probability such as $10^{-28}$, and the step never starts.
  Swapping the labels of treated and untreated is the same problem, yet changed the outcome in 53 of 4,276 random blocks.
- The 16 values lie on one line. In the other two fits none of them passes. In two of the five, 480 random neighbours in all directions did not pass either.

**Cause.** The check reads the sign of a residual near $10^{-28}$ after a projection with an error near $10^{-15}$. No nearby value cures that.

**Fix.** Prove overlap separately. Any strictly signed vector orthogonal to the weighted design will do, not only the residual. A small linear
program finds one in all five fits, and the existing exact certificate confirms it with a margin of .003 to .027. Keep the score and correction
limits on the actual solution. With this change all five return.

[refusal_probe.py](refusal_probe.py) applies both fixes in memory. On 12 seeds in all four settings (48 fits) the 12 refused fits return
and the other 36 do not change at all.

### 3. Major. Half of the registered basis-term fits no longer converge, and nobody has judged that

These fits were hidden behind the refusals. First 40 draws each, unconverged fits:

| Cell | Candidate | Today | Largest shift of an estimate |
| --- | ---: | ---: | ---: |
| `dr_glm_4k` | **23** | 2 | .73 SE |
| `dr_both_4k` | **25** | 0 | .24 SE |
| `dr_slow_4k` | **14** | 0 | .64 SE |
| `dr_known_4k` | **13** | 0 | .65 SE |
| `dr_slow_16k`, `dr_slow_64k` | 8, 6 | not run | |

- Each unconverged fit drops from supported to experimental. In `dr_glm_4k` 17 of 40 stay supported, against 38 today.
- Only 16 of 40 there converge on both versions. [Frozen acceptance](frozen-acceptance.md) asks for more than half on its own cells.
- The movement rule calls all 23 held. But draw 32 has leftover scores of about .15 SE, over the .10 limit.
- Law P shows the same: 35% converge, against 83% today. Its coverage does not suffer (.93 to .95 on both versions with a declared
  mechanism), and the spread of the estimates is no larger. So this is a loss of support, not of accuracy, as far as I measured.

The latest fixes did not cause it. The 32 draws of `dr_glm_4k` that returned before them give the same estimates to the last digit.
The movement limit causes it, and the plan has only judged that limit on ordinary means.

**Fix.** Add these cells to the acceptance decision before a run: the convergence share, the .10 SE limit and the support label. If
the majority rule holds for them too, the treatment step does not pass here and basis-term fits need another limit or their own row.

### 4. Minor. The mechanism steps for missing outcomes still use the wrong likelihood test

The missing-data mechanism solves refuse a clipped root on the same Bernoulli test as finding 1. In the four missing-data test files,
17 tests fail and 8 stop in setup. "Negative mechanism likelihood gain" is the reason in 11 of the 25, one of them the three-arm study's own route. The log 3 rule is the
reason in 5. This belongs to finding 4 of the fifth review, which stays open. Settle the likelihood test there with $M$, before going through the tests one by one.

### 5. Minor. One more registered fit is lost where the equation has no solution

`composite-missing-drtmle`, `n_500`, draw 38: the closing outcome solve reports separation, with a score of 0.0002 of its scale. Today
returns that fit as unconverged. It is 1 of 440 draws, inside the study's 1%, and the refusal is right for an equation without a root. The hold
says "no" lost fits, so state this exception in the plan, or return the last committed state as unconverged.

### 6. Minor. Nothing reads the displacement record

The flags are stored in the fit's audit and appear in no summary, check or warning. They are set on all 80 wrong-model controls and on 33 of 40 sound
fits, so they cannot tell the two apart and should not become a warning. Say in the docs that they are for diagnosis only. In about 140 fits
with a rare arm and missing outcomes the mechanism moved by more than three in one, so I found no damage that the old check would have caught.

### 7. Minor. The outcome refinement gives up on an empty or repeated column

It solves with a plain inverse, while the step before it falls back to a pseudo-inverse. Adding a zero column, or a copy of the first column, to the new unit test's
design makes the refinement stop and the fit fail. I saw this in a constructed example only. Drop inactive columns and use the same fallback.

## What I checked in the code

- **Displacement:** the ratio flags no longer stop a fit. Invalid probabilities, non-finite statistics, the root certificate, the likelihood test
  and the log 3 rule still do.
- **Treatment proposal:** a rounded 0 or 1 is used only for its score and as a direction. The probability that the fit uses is still
  projected into its limits and checked. I found no path that divides by the raw value.
- **Unit tests:** the three changed files that I ran in full pass (62 tests). In seven related files the fixes repair two failing tests and break none. 24 still fail, under finding 4 of the fifth review.

## To clear the hold

1. Findings 1 and 2 fixed. Then no loss on draws 0 to 239 of `dr_glm_4k` and `dr_slow_4k`, and on law P seeds 0 to 239.
   Use draws that played no part in the fix.
2. Finding 3 decided in the plan, with the basis-term cells in the acceptance rule.
3. Finding 4 of the fifth review, the full route check, and rev 13 on main.

## How to reproduce

`refusal_probe.py LIBRARY asis|alt FIRST LAST OUT.jsonl WORKERS` gives law P with and without the two alternative checks. FIRST can be a list such as
`"[40,98]"`. `cell_probe.py` gives the registered cells, `route_probe.py` the routes and `fit_probe.py` the ordinary draws (M1000 and
M2000, automatic bounds). Python 3.13, locked dependencies, one BLAS thread per process. These are diagnostic counts on small panels, not evidence for a registered claim.
