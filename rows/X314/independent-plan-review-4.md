# X314 fourth independent review: the limited treatment step

**Verdict: the treatment step for complete data is sound. The hold stays for one blocker on the missing-outcome routes.**
1 blocker, 2 majors, 1 minor.

Read: [plan](plan.md) rev 11, [targeting repair](targeting-repair.md), [treatment](treatment-options-10.md) and
[numeric](numeric-options-10.md) options, [frozen acceptance](frozen-acceptance.md) rev 4, the answers in the
[third review](independent-plan-review-3.md), and for the first time the [route audit](route-audit.md) and the
[missing-data](missing-safety.md), [outcome](legacy-safety.md) and [adaptive](adaptive-safety.md) sections. Library
68579f9b8f07, run with [`fit_probe.py`](fit_probe.py) and [`route_probe.py`](route_probe.py). "Today" is e8935ffeb594.
Its comparison runs use the same draws and folds. I ran no launched study.

## The two blockers of the third review

| Fits | Rev 7 withheld | Rev 11 withheld | Today |
| --- | ---: | ---: | ---: |
| Ordinary law, n = 1,000, automatic | 102 of 200 | **1** (key 15) | 0 |
| Ordinary law, n = 2,000, automatic | 69 of 200 | **1** (key 165) | 0 |
| `canonical-drtmle` registered fit, 20 draws of each regime | 44 of 60 | **0** | 0 |
| Ordinary law, (.01, .99), n = 2,000 | 40 of 40 | **0** | not run |
| Ordinary law, (.0001, .9999), n = 2,000 | 200 of 200 | **0** of 100 | 0 of 200 |
| S4000, automatic | 108 of 400 | **4** (24, 271, 332, 395) | not a sound reference |
| S, automatic | 32 of 280 | **16** of 400 | not a sound reference |

- **Blocker 1, runaway rows: closed.** The limit of three on each row's cumulative odds stops the growth before the next
  design is formed.
- **Blocker 2, explicit bounds: closed for complete data.** It is still open on the missing-outcome routes, finding 1.

The remaining losses on complete data have one cause, a mismatch of two stopping rules in the outcome step (finding 2).

**Results on the returned fits:**

| Panel | Coverage EY1, ATE | Median SE/SD EY1, ATE | ATE SE over twice the median |
| --- | ---: | ---: | ---: |
| n = 1,000: rev 11 (199) | .960, .950 | .958, 1.068 | 0 |
| n = 1,000: today (200) | .960, .955 | .959, 1.066 | 0 |
| n = 2,000: rev 11 (199) | .945, .930 | .978, .966 | 0 |
| n = 2,000: today (200) | .945, .925 | .977, .955 | 0 |
| S4000: rev 11 (396) | .955, .952 | .880, .881 | 1 |
| S: rev 11 (384) | .940, .932 | .933, .928 | 0 |

On the shared ordinary draws the points correlate above .999, the SD ratios are .997 to 1.000 and at most two of 199 intervals
per panel and target change side. On S4000 and S the ratio of final to entry mean probability in the sparse region stays in
[.56, 1.11], and draws 7, 35 and 44 end at .93, .91 and .90 (originally 15.7, 12.5 and 15.7). So the
limit does not bring the displacement back.

I also read the segment step in the code against the plan. The box, the projection before interpolation, the derivative signs, the zero step,
the per-carry projection and the separate actual score agree with it. The odds-ratio bounds and the segment gain identity are right.

## Findings

### 1. Blocker. The missing-outcome routes refuse registered fits that work today

The candidate branch already carries the safety checks of [missing-data safety](missing-safety.md). Forty draws each:

| Registered fit | Withheld by the candidate | Withheld by today's code |
| --- | ---: | ---: |
| `mar-drtmle` | **39** | 0 |
| `multi-arm-mar-drtmle` | **40** | 0 |
| `composite-missing-drtmle`, outcome missing | **18** | 0 |
| `composite-missing-drtmle`, outcome and treatment missing | **8** | 0 |

**Cause.** This is blocker 2 of the third review again. These routes still use the bounded solver, which stops when the mean score passes.
`_missing_step.py` then applies the row-level test $\|u\|_\infty\le\tau$ to that answer. In draw 0 of
`mar-drtmle` the solver returns a zero step at mean score $5.6\times10^{-11}$, within $10^{-10}$, and the fit is refused. It
is not the displacement or log 3 rule, and the failures come late (round 13 and 18 in the first two draws), when the
correction is almost zero. With the row-level test turned off and finding 2 cured, 48 of 48 fits on these four returned.
The one other loss of the 105 is finding 2.

[Missing-data safety](missing-safety.md) prescribes this ("full-span correction and strict signed margins"), so the plan needs the change, not
only the code. The pause does not cover it, because the checks are on the branch that would ship.

Fix, either one:

- **Take the shared-route checks out of this change**, and give them their own row. The complete-data step can then go to acceptance without
  them. I recommend this, since rev 11 makes the shared routes a requirement for release but has not tested them.
- Or keep iterating until the row-level test passes, as the complete-data route now does. Then show no new losses on these four fits before
  release.

### 2. Major. The outcome step refuses solved fits at the rounding margin

All 22 remaining complete-data losses (1, 1, 4 and 16 fits) are an outcome solve. The two ordinary ones are equation (10). `_newton_logistic` stops at
an absolute mean gradient of $10^{-12}$. `solve_fluctuation` then asks for $10^{-10}$ times the column's scale. When the scale is
under .01 the second is stricter. At key 165 the scale is .0095, the score $9.66\times10^{-13}$ and the limit $9.52\times10^{-13}$. The next call
returns a zero step, and the loop ends as `max_iter_reached`. Today the following round repairs this, so nobody sees it. The new rule refuses the fit.

With only the inner tolerance tightened, all 22 fits return and meet the tolerance. The same loss appears once in 40 `guard=("g",)` fits
and once in the 40 composite fits, so [outcome safety](legacy-safety.md) would carry it to every coupled route. It grows with
the sample on law S, from 4 of 400 at 4,000 to 16 of 400 at 8,000, because the correction shrinks.

The five-cell decision allows no new loss in 4,000 fits, and two of its cells lose about 1 in 200. So it would fail as the code stands. Fix before any
acceptance run: set the inner tolerance to the smaller of $10^{-12}$ and the outer tolerance times the smallest positive scale, and pin key 165.

### 3. Major. A third of ordinary fits now end as not converged

| Not converged | Rev 11 | Today |
| --- | ---: | ---: |
| n = 1,000 | 72 of 199 | 0 of 200 |
| n = 2,000 | 73 of 199 | 2 of 200 |
| Canonical, all regimes | 6 of 60 | 0 of 60 |

**Cause.** In the six I traced, 5 to 17 rows want to move past their limit. The closing pass then takes a zero step twenty times, and
equation (9) keeps a mean score near $10^{-4}$. That is what the design says should happen.

**It does no visible harm to the intervals.** The largest leftover score is at most 2.6% of the ATE SE on these panels (median .2%),
and coverage of these fits is .973 and .945 at n = 2,000 and .917 for both targets at n = 1,000, where 72 fits cannot separate it from .95.

But the plan does not say what a user should make of it. The fit fails its score check, which reads as a defect on every third ordinary
data set, and the acceptance rules report the change without judging it. Fix: decide it in the plan. I suggest a separate exit for "held at the
movement limit", with the leftover score shown as a share of the SE, a declared limit on that share, and the count compared with
today's in the five-cell decision. Do not mark such a fit as converged.

### 4. Minor. Give the shared routes an availability test before their proofs

[Missing-data](missing-safety.md), [outcome](legacy-safety.md) and [adaptive](adaptive-safety.md) safety refuse a fit on any unconverged
inner solve. I checked the counterexamples by hand: the three impossible scores, the pinned pairs at $\epsilon=\log .6$, both capped
outcome solves and the AdaptiveIPTW key are right, and the problem they show is real. None of the sections says how many
working fits the rule may cost. Require, for each route, the registered fit on its first 40 draws with no loss against today's
code, before more fixtures. `route_probe.py` does the DR-TMLE routes in five minutes on three cores. I did not test AdaptiveIPTW.

## The third review's other findings

| Finding | Status |
| --- | --- |
| 3. Displacement check on tiny groups | Settled. It is descriptive now, and the row limit replaces it |
| 4. Acceptance without ordinary panels | Settled. The five-cell comparison against today's default is the right test. Finding 3 adds one reading |
| 5. Test before proving | Followed for complete data, not for the shared routes (finding 4) |

## To clear the hold

Either remove the shared-route checks from the candidate, or show no loss on the four missing-outcome fits. Fix finding 2 and
answer finding 3 in the plan in the same revision, since acceptance depends on both. A repeat then needs only `route_probe.py` and keys
15 and 165, and the full panels do not have to be read again unless the treatment step changes.

## How to reproduce

`fit_probe.py LIBRARY HARNESS PANEL BOUNDS FIRST LAST OUT.jsonl WORKERS` gives the first two tables. It now also writes the exit, the
largest leftover score and the final to entry ratio. `route_probe.py LIBRARY DRAWS OUT.jsonl WORKERS` gives finding 1 and the canonical
counts. Seeds are as in the third review, plus 970000 + i and 980000 + i for the one-guard fits. The cure in finding 2 replaces the
`tol` of `cleverly.fluctuation.iterative._newton_logistic` by at most $10^{-15}$, for diagnosis only. Python 3.13, one BLAS thread per
process. These are diagnostic counts on small panels, not evidence for a registered claim.

## Owner response

1. Keep the missing checks and continue recovery on premature stops. [Missing-data repair](missing-safety.md) leaves a certified assembled root alone and retries the full active block only when the mapped check rejects that assembly. Removing the checks would allow known bad intermediate updates to enter later fits. Require the four 40-key comparisons before further controls.
2. [Outcome repair](legacy-safety.md) translates each active column scale to the inner gradient units. Keep tighter caps, recheck small steps and pin M1000 key 15 and M2000 key 165 in the repeat. No relaxation of the outer rule.
3. [Movement limit](movement-limit.md) adds a separate interpretation and acceptance checks. Keep the actual score, warning and nonconvergence. Evaluate the impact on clear yield without changing that requirement.
4. [Route sequencing](plan.md#required-coupled-updates-on-shared-paths) requires the first 40 paired returns per route before further fixtures. Check dependent outputs separately. This also applies to [AdaptiveIPTW](adaptive-safety.md).

The complete-data treatment update remains fixed at 68579f9b8f07. The repeat is pending. Neither these decisions nor a diagnostic return clears the hold.
