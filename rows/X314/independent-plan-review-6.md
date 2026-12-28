# X314 independent review of the repair at e0ec98b1

**Verdict: findings 1 and 2 of the [last repeat](independent-plan-review-5-repeat.md) are closed. Finding 3 stays open, so the hold stays.**
Not releasing this treatment step is right. The reason given for it is not: the threefold limit leaves room for a solution, and the step
does not look for it. Plan the row-limited step below next.

Read: library 770aa786cdda to e0ec98b1fa4, and plan rev 14 (`codex/x314-review5-plans` @ ea341b8c, not on main yet). "Today" is
e8935ffeb594 on the same draws and folds. I changed nothing on either branch and ran no launched study. The full route check and
finding 4 of the [fifth review](independent-plan-review-5.md) stay open whatever is said here.

## Findings 1 and 2: closed

| Check at e0ec98b1 | Refused | Against 770aa786 |
| --- | ---: | --- |
| Law P, seeds 0 to 239, both sizes and mechanisms | 0 of 960 | The 12 refused fits return, the other 948 are identical |
| Law P, new seeds 1000 to 1149 | 0 of 600 | not run before |
| `dr_glm_4k` and `dr_slow_4k`, draws 0 to 239 | 0 of 480 | Draws 130, 226 and 81 return, the other 477 are identical |
| All four 4k cells, new draws 600 to 799 | 0 of 800 | not run before |
| All 360 pairs of `route_probe.py` | 0 of 360, none of 1,400 outputs lost | identical |

- **Outcome step.** The code now compares the concave objective $M$ at the root and at the step's own offset. In 14,995 random refinements
  $M$ never fell, and the step missed no root that exists.
- **Overlap.** The linear program only proposes. The exact proof decides, as before. Of 369 random blocks with separated arms it accepted none, and it refused no
  block with overlap. It takes 0.7 seconds at n = 16,000 and 3.5 at 64,000.
- **Minors 6 and 7** of the repeat are answered, by the docs and by tests with a zero and a copied column.

I confirmed 15 of the 28 returned fits, those in my own panels.

## Finding 3: the advice

**"Do not release" is right.** My draws give the same convergence counts as rev 14's table (17, 15, 26 and 27 of 40).
On the 800 new draws 365 fits miss, 79 to 102 of 200 in each cell. The new gate in rev 14 is the right one.

**The cause is the step, not the limit.** Where the free solution leaves the limits, the step cuts it back row by row, then searches the straight line to that point.
With two or more columns this line can point downhill, and the step then moves by nothing. More steps repeat this and wider limits do not cure it,
which is why all three options in rev 14 failed. None of them changed the direction.

**A solution inside the same limits existed every time.** Let $l_i$ and $u_i$ be the row's present limits (its threefold odds and any explicit limit), and solve

$$\sum_i w_i h_i\{a_i-q_i(\epsilon)\}=0,\qquad q_i(\epsilon)=\min\{u_i,\max(l_i,\operatorname{expit}(\operatorname{logit}p_i+h_i^\top\epsilon))\}.$$

As in finding 1, the left side is the gradient of a concave function: the log likelihood inside the limits, continued as a straight line outside. So every
root is a maximum, and a damped Newton search finds it. A root exists exactly when some probabilities inside the limits solve the equation. (If none do, some direction never stops
raising the function.) On 3,000 random blocks this matched a linear program each time: 2,633 with a root, 367 without.

I put this into a scratch copy of e0ec98b1 ([patch](box_root_probe.patch)). It runs only when the free solution leaves the limits, keeps every limit, and falls back to the present line when no root exists.

| Converged fits | Row-limited step | Candidate | Today |
| --- | ---: | ---: | ---: |
| `dr_glm_4k`, draws 0 to 39 | **39** of 40 | 17 | 38 |
| `dr_both_4k` | **40** | 15 | 40 |
| `dr_slow_4k` | **40** | 26 | 40 |
| `dr_known_4k` | **40** | 27 | 40 |
| `dr_slow_16k`, `dr_slow_64k` | **40, 40** | 32, 34 | not run |
| `dr_glm_4k`, new draws 600 to 699 | **100** of 100 | not run | not run |
| Law P, seeds 0 to 99, four settings | **351** of 400 | 122 | 332 |
| Ordinary means, n = 1,000 and 2,000 | **199, 198** of 200 | 120, 148 | not compared |
| Three route kinds with misses, 40 each | **40, 40, 40** | 30, 26, 36 | 40, 40, 40 |
| Sparse law S, automatic limits | 60 of 60 | 60 | 49 |

- None of these fits is refused. In the basis-term cells a root existed in all of about 1,850 limited solves.
- The one miss, `dr_glm_4k` draw 4, stops at the round cap with a treatment score near 3e-6. Today that fit converges, so it still loses
  support, and rev 14's "no transition" rule would fail on it.
- Accuracy does not change as far as I measured. On law P the spread and coverage are about those of today and of the candidate. For ordinary means, coverage of EY1 and ATE is .96 and .95
  at 1,000, .945 and .925 at 2,000. On S the results equal the candidate's, .967 for both, against .88 and .90 today.
- On `dr_glm_4k` estimates move from today by .04 SE in the median and .66 at most (candidate .73).

**So a joint walk over all equations is not the next step.** Solving equation (9) properly is enough here, and it is much smaller. Consider a joint walk only if
this step fails its gate.

## What the plan for this step must settle

1. **Major. Explicit limits on sparse data.** On S with explicit limits (.01, .99), 40 draws, all three versions do badly:

   | | Row-limited step | Candidate | Today |
   | --- | ---: | ---: | ---: |
   | Converged | 4 | 0 | 27 |
   | Unconverged with leftover scores over .10 SE | 23 | 9 | 8 |
   | Coverage of EY1 | .75 | .75 | .875 |

   The four that converge report SEs of .55 to .78 of those with automatic limits (corrected in [review 7](independent-plan-review-7.md)), so convergence alone must not make them supported. Rows held at an explicit limit
   push their share of the equation onto the others, which is the drift that the second review found. The threefold limit now caps it, but does not remove it.
   Decide what label a root gets when an explicit limit holds rows, and when to keep the present line instead.
2. **Tests that say the opposite.** Three cases in `test_treatment_fit.py` require the present result: both explicit-limit cases of the two-group example, and the
   strata example. The two-group one refuses such a root because the Bernoulli likelihood falls. That is a choice about drift, not about solving the equation. In the random blocks 87 of 2,633 roots had such a fall.
   Judge the step on its concave function, record the Bernoulli change, and settle the two-group example under point 1.
3. **No root.** Say what happens then. My patch falls back to the present line. Of the 49 misses on law P, 12 met a solve without a root. In the other 37 every
   treatment solve had one, and the fit stalled between the equations, as fits also do today. The patch's search missed one root of 933, so prove that none exists
   by a linear program, not by a failed search.
4. **Proof and carries.** The patch uses a floating-point tolerance only. The real step needs the exact score check of the present one, and the same coefficient and row limits on carried and evaluation rows.
5. **More than two arms, strata, weights, both update orders, evaluation folds.** The patch passed the route probe. That is the only check of these so far.
6. **The gate.** Use rev 14's gate on new draws, all four 4k groups and all slow sizes. Add the ordinary, sparse and law P panels above. Decide draw 4 before the run:
   either the rule allows a stated share of single changes, or the round cap is reviewed.

## Minor findings

- **Rev 14's wording.** Replace "the limited direction cannot improve the objective" by the cause above. The sentence that this does not prove a
  constrained optimum is correct, and the runs here show that it was none.
- **One more failing test.** `test_treatment_qualification.py::test_recovery_checks_only_assembled_blocks` fails at 770aa786 and e0ec98b1 alike
  (1,041 checks where it expects 1). I had not run that file before. In the related files 25 tests fail, the 24 known ones and this one. The repair breaks none.
- **Still open from the repeat:** the likelihood test in the missing-data mechanism solves (minor 4) and draw 38 of `composite-missing-drtmle` `n_500` (minor 5).

## To clear the hold

1. A plan revision with the row-limited step and the six points above, on main, then its independent review.
2. The step built, and the gate passed on draws that played no part here.
3. Finding 4 of the fifth review and the full route check.

## How to reproduce

Apply `box_root_probe.patch` to a scratch checkout of e0ec98b1fa4 with `git apply`. Then use [refusal_probe.py](refusal_probe.py) in mode `asis` for law P,
[cell_probe.py](cell_probe.py) for the registered cells, [route_probe.py](route_probe.py) for the routes and [fit_probe.py](fit_probe.py) for ordinary and sparse
draws (`auto` or `b01` limits). Python 3.13, locked dependencies, one BLAS thread per process. These are diagnostic counts on small panels, not evidence for a registered claim.
