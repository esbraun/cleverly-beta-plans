# X314 independent review of plan rev 5

**Verdict: amend, then review again. The hold stays.** 1 blocker, 2 majors, 1 minor.

This repeats the [first review](independent-plan-review.md). Read: [plan](plan.md) rev 5 (468db967d19a, on plans main) with
[solver scope](solver-scope.md), [root recovery](root-remedy.md) rev 2, [bound analysis](bound-analysis.md) and [boundary
design](boundary-design.md). The row's solver branch at f2b4c9f53 (likelihood repair) and at 7cc6d29ab1d (likelihood
repair plus root recovery) were run as tests, not reviewed as code. "Original" is the harness at e8935ffeb594.

In short: the solver defects the plan found are real, but repairing them does not change law S. The cause is upstream. With
the default bound active, the targeting step often drives the small propensities to several times their fitted values. The
diagnosis needs only small replays of the frozen pilot draws. Every probe below took minutes on four cores, with no VM.

## The six earlier findings

| Finding | Status |
| --- | --- |
| 1. Bound on law S | **Open.** The paired loose-bound arm, separate bound reason and reports by exit are right. The cause is not found and the planned repairs do not remove it: finding 1 below |
| 2. Labels on ordinary fits | **Partly settled.** The standing audit and the canonical yield gate at n = 1,500 answer it for the count. The new bound reason reopens it: finding 2 |
| 3. Cutoff not identified | **Mostly settled.** The moment calculation, count grid, near-boundary cells and switch gates are right. The screen still fixes the cutoff by the stress laws: finding 3 |
| 4. SW shows no shortfall | Settled in the claims. It still drives the selection: finding 3 |
| 5. Bias the label misses | Settled |
| 6. Sizing | Settled: new inventory, separate dispersions, old forecast retired |

**Correction, 2026-12-24.** A replay of a pilot draw regenerates its sample from the seeds, so for the row it is a launch. The
reviewer supplied the [three traces](frozen-traces.md). They also rule out the first candidate in fix 2 of finding 1, the root connected to
$\epsilon=0$.

## Findings

### 1. Blocker. The planned solver repairs leave the problem on S, because the mechanism itself goes wrong

**The repairs do not help.** I refitted all 400 S pilot draws at n = 8,000, same samples and folds, default bound unless
stated:

| 400 paired draws, ATE | original | likelihood repair | plus root recovery | likelihood repair, stall exit off | original, loose bound |
| --- | ---: | ---: | ---: | ---: | ---: |
| stalled exits | 204 | 199 | 199 | 0 | 1 |
| not converged | 108 | 104 | 104 | 5 | 0 |
| coverage | .930 | .938 | .938 | **.767** | .930 |
| median SE / SD | .841 | .858 | .859 | .743 | .913 |
| mean SE / SD | 1.448 | 1.547 | 1.537 | .662 | .921 |
| SE over twice the median | 107 | 116 | 115 | 1 | 0 |
| largest SE | .404 | .391 | .391 | .127 | .086 |

The likelihood repair moved the estimate on 130 draws. Adding root recovery changed 5 of the 400 estimates. Neither improved
the errors. The fourth column runs the same alternation without the early stall exit. Almost every fit then converges, and
the interval covers .767. So the stall is not what goes wrong. It stops some fits on the way to a worse answer. With root
recovery added and the stall exit off, all of the first 100 draws converge and 74 cover, as many as without it. EY1 behaves
the same (.940 with the repair, .770 with the stall exit off). The pilot shows the same pattern with unmodified code: at n =
4,000 the 44 fits that met the tolerance cover .636 (EY1) and .659 (ATE), with exact 99% upper limits of .811 and .828.

**What happens.** On the first 100 draws I compared the mean bounded propensity in the low stratum (truth .0065) before and
after targeting, on the unmodified code:

| bound | exit | fits | final mean over 3 times the initial | median final mean |
| --- | --- | ---: | ---: | ---: |
| default | stall, not converged | 25 | 21 | .067 |
| default | stall, converged | 25 | 20 | .047 |
| default | tolerance or cap | 50 | 3 | .008 |
| loose | any | 100 | 0 | .007 |

With both repairs (7cc6d29ab1d) the first 100 draws give 42 such fits against 44, and all 400 give 153, with a mean SE of
.162 against .062 for the rest. The largest ratio on the original code is 34. All 25 converged stalls pass
`diagnostics.corrections().passed`. On draw 7 the fitted propensity of a stratum with rate .0065 ends at .104 after the
stall and .125 when the loop runs on. In that stratum $\sum_i A_i/g^*_i$ over the number of rows, which should be near 1, is
.58 and .05; with the loose bound it is .86. Running on ends with no row at the bound, so the exit witness then looks clean.

This matches the bound analysis: pinned rows have zero derivative, so the root search can take a very large tilt. The next
round starts from that mechanism. The equations then hold at a mechanism that no longer describes treatment. [Root
recovery](root-remedy.md) keeps every accepted warm or hybrid root as returned, so by design it cannot correct a solved
equation at a distant mechanism. I did not derive which step, inner root or alternation, first leaves the neighbourhood.

**Why it blocks.** These are wrong standard errors from the shipped default, and small final scores do not reveal them. The
plan lists checks for this but gives no decision they must reach, and its named repairs can pass their own acceptance list
while S stays as it was. A registered S arm would measure this defect, and would need a rerun once it is fixed. An
experimental label is not enough for an interval that covers .77 when its equations are solved.

Fix:

1. Find the step where the mechanism leaves its starting neighbourhood, by replaying a few affected draws (7, 35 and 44 are clear).
2. Change the targeting so that it does not. Candidates: keep the tilt on the root connected to $\epsilon=0$, using the
   convex potential in the bound analysis with step control; or target with an inactive bound and treat truncation separately. Choose
   by theory and by the replays. The likelihood repair and root recovery do not close this, together or apart.
3. Declare an acceptance test on the 400 frozen S draws and the S4000 draws before looking at the result: no mechanism displacement of
   this kind, coverage and SE ratios comparable with the paired loose arm, and the same for fits that meet the tolerance. Add a
   unit fixture that fails on the present code.
4. Add a displacement or calibration check of the final mechanism to the diagnostics, since scores and exit margins miss this.
5. If no sound fix exists, withhold the interval on such fits, not label it experimental.
6. Redo the evidence audit for the real fix. Its effect is larger than that of the two present repairs, and any registered
   cell with an active bound may have measured this.

### 2. Major. The bound reason marks many ordinary, well-covered fits, and nothing gates it

The plan makes every `bound-active` contract experimental. One clipped row, or one fitted value within $10^{-4}$ of the
interval width from a bound, is enough. On the normal law of the boundary design with default bounds, 100 draws each:

| propensity logit | n | bound-active | ATE coverage, bound-active fits | count under 64 | clear of both at 64 |
| --- | ---: | ---: | ---: | ---: | ---: |
| .8W1 + .4W2 − .4W3 | 1,000 | 49% | .96 | 59% | 24% |
| same | 2,000 | 36% | 1.00 | 12% | 58% |
| 1.2W1 + .6W2 − .6W3 | 1,000 | 100% | .98 | 99% | 0% |
| same | 2,000 | 100% | .96 | 97% | 0% |

In the first law the median number of rows clipped at the initial fit is zero among the flagged fits. At n = 16,000, S
itself was flagged in 8 of 12 fits with coverage .95 in the pilot. The contract is a statement about scope and its own
documentation says it is not a verdict.

The yield gates cannot see this: the canonical cell uses fixed bounds (.01, .99), and D and W stay far from theirs. The
normal law is measured in development but gates nothing.

Fix: after finding 1, tie the experimental reason to a quantity that predicts a wrong interval, such as displacement of the
mechanism or the share of the curve's variance on pinned rows. Leave mere contact as a diagnostic note. Gate clear yield and
calibration on one moderate-overlap law with default bounds.

### 3. Major. The screen fixes the cutoff by which laws must be labelled, not by where intervals fail

Step 1 of "Freeze one rule" requires sparse frequencies of at least .995 on S and SW, and step 4 takes the smallest
surviving $C$. In the pilot the largest counts are 54.7 on S and 56.0 on SW. So $C$ can hardly fall below 56, whatever the
grid shows about coverage and SE ratios there. SW was calibrated in the pilot (ratios 1.05 and 1.01), and the plan now says
it shows no short interval, yet it helps set the cutoff. Nothing requires a shortfall just below $C$. The study could then
register a cutoff whose flagged side is as well calibrated as its clear side.

Fix: choose $C$ from the grid's error curves, with the tolerance for SE ratio and coverage stated first, and require the
broad low cell to show an error of that size in development. Make SW and loose S descriptive in the screen. If the grid
shows no shortfall above the existing floor of 20, the right outcome is no new count rule, and the plan should say so.
Finding 1 makes this possible, because the loose-bound S ratios were near .92 with intervals reaching 1.

### 4. Minor. State the order of work

The count rule depends on corrected coefficients that finding 1 will change. Root recovery is a separate edge-case repair
and need not hold up the diagnosis of S. Do not run the development grid, the standing audit or any pilot before the
targeting fix is chosen and reviewed. The D and W extension stays a record of the old solver. Its D EY1 ratio of .974 [.952,
.997] needs a reading on the new one.

## New claims checked

| Claim | Verdict |
| --- | --- |
| Root recovery: $D(u)$ nonincreasing for mixed signs, constant tails, equal-sign tails exclude a root on the line, primitive $B_i$ | Right. Its open rounding cases do not bear on S |
| Two-row witness: root at .4, likelihood change log(.6/.7) | Right |
| Both clipped returns keep the unconstrained likelihood | Right, `fluctuation/mechanism.py:761-810` |
| Counts are blind to a common rescaling of the coefficients | Right, and it explains the high counts on the worst fits |
| Score identity gives no influence function for a bound-active fit | Right. Finding 1 is the consequence |
| Variance $(\kappa-1)/c$, difference $(\kappa-1)T^2$, Bernoulli $\kappa$, count 115 at risk .2 | Right, recomputed |
| Equation for $d$ is increasing in $p$ | Right for $p<b$ |
| Halving and doubling the cutoff must fail the low and high gates | Right: a switch limit of .55 leaves at most .45 against .85 and .75 |
| The split on the minimum count excludes every plain floor if E wins | Right |

## To clear the hold

Finding 1 needs a chosen fix with its acceptance test passed on the frozen draws. Findings 2 and 3 need plan changes before
any development selection run. Replays of frozen pilot draws are diagnosis and can go on now without a launched run.

## How to reproduce

One BLAS thread per process, Python 3.13. Seeds are `phase_jobs("pilot")` for S, sample and fit as in
`drtmle_sparse_support_laws.py`. The baseline reproduced the pilot's stored numbers on the draws checked. "Stall exit off"
sets `cleverly.estimators.targeting._STALL_FACTOR` to infinity. The loose bound is `g_bounds=(1e-4, 1 - 1e-4)`. The final
mechanism is `reported_mechanism(nuisance, fluctuation, arms)` clipped to the fit's bounds. Finding 2 uses the first
review's normal law, seeds 920000 + s for s = 0 to 99, on e8935ffeb594; the count is the smallest over both vectors and
arms. With 100 draws a rate has a standard error of at most .05.

## X314 response in plan rev 6

The [supplied traces](frozen-traces.md) supersede the earlier access and launch assumptions. Verified all three SHA256 values against the Git blobs at 57bd29a47bf4. No new replay. Draw 44 is particularly informative. All five outer solves report convergence. In the fifth, the clipped free proposal has ratio 1.679 and the returned root 15.063. Draw 7 also jumps at a solved step (1.315 to 6.748) but already has a failed solve in round 1. Draw 35 accepts a failed third update at .792, then crosses three in round 4. Final ratios are 15.685, 12.503 and 15.731 for keys 7, 35 and 44. These selected witnesses identify mechanisms of failure, not their incidence.

| Finding | Decision and plan section |
| --- | --- |
| 1. Displacement | Adopt the free logistic update in [targeting repair](targeting-repair.md) for automatic complete Q-guard treatment targeting. A closer exact root cannot change fitted probabilities at fixed design. Respect explicit bounds. Reject unsafe or failed transactions and track cumulative movement. Require unit witnesses, [frozen acceptance](frozen-acceptance.md) and [new evidence assessment](targeting-evidence.md). Empirical acceptance remains open. |
| 2. Ordinary use | Adopt. Mere contract contact is diagnostic. Gate both availability and calibration on the normal law under actual automatic treatment policy in [boundary design](boundary-design.md). |
| 3. Identification | Adopt. Require error on the low law and its newly warned group. Remove stress quotas. The smallest qualifying tested policy need not locate a crossing. A new count rule can be declined. |
| 4. Order | Adopt in [the plan](plan.md). No development before frozen validation and full clearance. Reassess D EY1 on the chosen solver. |

Request independent review of the choice and frozen protocol together. The current launcher refuses any hold line. If the reviewer grants limited clearance, please make that authorization effective for the frozen comparison and specify the remaining prohibitions in the row. Do not dispatch the three supplied traces or the historical forecast. No launch while held.
