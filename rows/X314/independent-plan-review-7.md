# X314 independent review of plan rev 15

**Verdict: not ready to build. 2 blockers, 1 major, 4 minors. The hold stays.**

1. **The no-root certificate is sound.** But the planned search misses roots that exist, and the plan then withholds the fit.
2. **The new label catches every bad fit, at a price that is not needed.** It fires on one row that touches a limit for one step. Judged on the returned fit
   and on the share of rows held, it catches the same bad fits and none of the 240 ordinary ones.
3. **The gate cannot be passed.** The sparse law with explicit limits is one of five reasons, and two of them are conflicts between the plan's own rules.

The method itself is right, and all three points can be fixed in the plan. Read: `codex/x314-plan15` @ dbb64a83bce7, not on main yet. I measured on a scratch copy of
library e0ec98b1fa4 with [the patch of review 6](box_root_probe.patch). "Today" is e8935ffeb594 on the same draws and folds. I ran no launched study.

## Question 1: the certificate

**Sound and complete, on the closed limits.** For any direction d and any probabilities v inside the limits, the d-weighted score is at least the sum the plan tests. So a positive sum
excludes every solution. If none exists, a separating direction does, because the set of attainable scores is compact and convex. The existence proof through the KL projection
is also right, on a face as well as inside. It corrects review 6, which asked for probabilities strictly inside the limits.

### Finding 1. Blocker. The search stops before roots that exist, and those fits would be withheld

I put the search of rev 15 into the scratch copy (start at zero, 50 updates, 30 halvings, the stated damping), with a linear program after each failure
([root_search_probe.py](root_search_probe.py)).

| Fits | Failed searches | No solution exists | A solution exists | Fits rev 15 withholds |
| --- | ---: | ---: | ---: | ---: |
| Law P, seeds 0 to 99, four settings | 474 of 3,510 | 412 | **62** | **5** of 400 |
| Sparse law S, limits (.01, .99) | 860 | 858 | **2** | **2** of 40 |
| Four `dr_*_4k` cells, draws 0 to 39 | 0 | 0 | 0 | 0 of 160 |

- Today returns all 400 law P fits. The gate allows no lost fit and takes 800 law P pairs, so about 10 losses are expected.
- These are not borderline cases. The 62 solves have a solution well inside the limits (margin at least .001 of each row's range). The root is only far away: most rows
  sit at a limit, little information is left, and each step is short.
- **Fix, two parts.** First, a better search. With damping .01 times the length of the whitened score and 200 updates, all 62 are found, the slowest after 169. Raising the cap to 500 with the plan's
  damping finds 58. Second, a failed search on a solvable block is an unsolved equation, not an unsafe state. Return the incoming probabilities, report the full score and
  leave the fit unconverged. Withhold only where the free solve or a safety check fails.

## Question 2: the label at explicit limits

**A correction first.** Review 6 said that the four converged S fits report SEs of .48 to .74 of the known-mechanism value, and rev 15 repeats it. That was my misreading: those numbers are the mean of
A/g in the sparse region, which should be 1. Against the same draws with automatic limits their SEs are **.55, .61, .63 and .78**. The conclusion stands.

### Finding 2. Major. The label counts rows that only touched a limit on the way

It fires if any row was at a limit after any committed step. Fits with explicit limits, two-term or mean targets, all with the row-limited step:

| Fits | Rows ever at a limit | At a limit when returned | Flagged by rev 15 | Over 1% of rows at return | SE against automatic limits |
| --- | ---: | ---: | ---: | ---: | --- |
| Ordinary, n = 1,000 (.01) | at most .3% | at most .3% | 17 of 100 | **0** | .995 to 1.002 |
| Ordinary, n = 2,000 (.01) | at most .15% | at most .15% | 16 of 100 | **0** | .997 to 1.000 |
| Ordinary, n = 8,000 (.01) | at most .03% | 0 | 8 of 40 | **0** | not compared |
| Sparse law S (.01) | 48% to 70% | 21% to 70% | 40 of 40 | **40** | .39 to .86, median .63 |
| Sparse law S (.005) | up to 70% | up to 60% | 20 of 20 | 5 | .72 to 1.06 |
| Sparse law S (.002) | up to 1.2% | 0 | 3 of 20 | **0** | 1.00 to 1.01 |

- **It catches the harm.** All 40 bad S fits are flagged, with the four that converge as supported.
- **The price buys nothing on ordinary data.** I confirm the plan's 4 of 40 and 7 of 40. On more draws the flagged fits have the same SE and estimate as with automatic limits, to within .3% and .01 SE.
- **It hits the registered study.** `projection-methods` declares (.01, .99). One row touches a limit during 3 of 40 `dr_slow_16k` and 1 of 24 `dr_slow_64k` fits. None is there at the end.
- **Fix.** Judge the returned state of the last treatment update, and the weight share of rows held there. Any cut between .3% and 21% separates the ordinary and S (.01) fits above. I suggest 1%, which needs a check on
  draws not used here. On S (.005) it flags the two unconverged fits (56% and 60% held, SE ratios .72 and 1.01) and three sound ones. Keep contacts during the search as a diagnostic.
- Limits narrower than (.01, .99) are already experimental in the library, so the new label matters only from there outward.
- The label tells the user. It does not repair the interval: on S (.01) the new step covers EY1 in .75 of 40 draws, today .875.

## Question 3: the gate

### Finding 3. Blocker. The gate as written fails for certain

| Requirement | What the runs show |
| --- | --- |
| At least 101 of 200 converge jointly, S (.01) | 4 of 40 |
| Leftover scores at most .10 SE on every miss | S (.01): 23 of 36 misses are over. Law P at n = 600: **10** of 200 fits, against **14** today |
| No lost fit | About 10 of 800 on law P, by finding 1 |
| No supported fit becomes experimental, projection cells | The plan's own label does this in about 7% of `dr_slow_16k` fits |
| No exit unexplained by [movement limit rev 2](movement-limit.md) | In 36 of 50 law P misses every treatment solve had a root. Rev 15 forbids calling these held or a free cap, and says that an unexplained exit fails |

The other counts look passable. Joint convergence on law P is 56, 77, 79 and 92 of 100, and the 4k projection cells converge on 160 of 160 with rev 15's search. That includes draw 4 of `dr_glm_4k`,
the one miss in review 6, so its cause was the inner search and not the round cap.

A gate that is known to fail tests nothing, and stopping there would block a step that converges about as often as today or more often on every panel but this sparse one. Fix the rules now, before any new draw is read:

1. **Sparse law with explicit limits.** Require no lost fit and the label on every fit that holds more than the chosen share. Report convergence, leftover scores and coverage beside today's, but do not require a pass. A limit
   above the true probabilities has no solution to reach: 858 of the 860 failed solves there have none.
2. **Leftover scores.** Keep .10 SE for ordinary, sparse automatic and projection cells. On law P require no more fits over it than today on the same pairs, and show the largest.
3. **Transitions.** Keep zero for the 4k cells. With finding 2 fixed, the label changes none of the 64 larger fits.
4. **A third disposition.** Name the case "all treatment solves have a root, the equations do not settle together", with its own check and count. It is a miss, but an explained one.

Whether a release may leave the sparse law with explicit limits this weak is a decision about scope. State it in the plan as a limit of the method.

## Minor findings

4. **Search first, linear program after.** A verified root proves by itself that one exists. The program is needed only after a failed search.
5. **Certify at the solver's tolerance.** The plan proves that no exact solution exists. Two columns that differ by one rounding step in one row can have none, yet be solved to tolerance. Subtract
   $\sum_j|d_j|\,\mathrm{tol}_j$ from the gap. No run came near this: the smallest attainable score without a solution was 14,000 times the tolerance.
6. **Build step 5.** Review of the round cap can go, by the result on draw 4 above. Keep the replay as a test.
7. **Say what the certificate covers.** It speaks about one treatment solve with a fixed design. It does not show that the joint equations have no solution.

## Answers to the six points of review 6

| Point | Status |
| --- | --- |
| 1. Explicit limits | Rule given, finding 2 |
| 2. Tests with the opposite result | Settled. The numbers of both two-group cases and the strata case are right |
| 3. No root | Certificate settled, failed search open, finding 1 |
| 4. Proof and carries | Settled in the design |
| 5. Arms, strata, weights, orders | Settled as a test plan |
| 6. Gate | Open, finding 3 |

## To clear the hold

1. Findings 1 to 3 answered in the plan, on main, and checked by a repeat of this review. That clears the build, not a run.
2. The step built, and the revised gate passed on its fresh draws.
3. Finding 4 of the [fifth review](independent-plan-review-5.md) and the full route check.

## How to reproduce

`root_search_probe.py LIBRARY 0 100 OUT.jsonl 4` on the patched copy gives finding 1 on law P (withheld: seeds 28 declared, 47 and 79 estimated at 600, 53 and 95 estimated at 2,000). The plan's `explicit_probe.py`
gives contacts at any step. For the returned state take the last entry of its `hits`, not the largest. Limits (.005, .995) and (.002, .998) need one more entry each in `PAIRS` of [fit_probe.py](fit_probe.py).
These are diagnostic counts on small panels, not evidence for a registered claim.
