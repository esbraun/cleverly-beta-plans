**Verdict — amend then implement.** 0 blockers, 1 major, 1 minor.
Resolve the major before freezing the Wave A pilot roster or sizing the block.

Independent repeat on findings 1, 4, 5 and 6 of [the prior review](independent-plan-review.md)
and [their dispositions](independent-plan-remediation.md). Plans diff
`f8ac60a9fa6d..b6013f76d2e3`, rev 3 at `b6013f76d2e3`. Library X316
`4332c5dfc772` against main `2239d9229ed`. S means tests/studies, C means
src/cleverly. Static review and algebra only. This grants no study clearance.

| Claim | Verdict |
| --- | --- |
| 1. Block guarantees and cost | Shares sum to .05 and .10 separately. The union bound permits arbitrary dependence. A no longer depends on D. A mandatory intersection is infeasible as written (below). The full replay cost is a scenario, with measured feasibility required before scaling. |
| 1. Replay and validation | Substituting the resample variance gives D = A − M² − k H²/t². Both tail inclusions follow. At least 50 bad draws are necessary for a bad interpolated endpoint on the indicated side. The separate invalidity charge is needed. The δ addition, fresh fixed-N looks, futility-only stop and geometric spending work conditional on the frozen model. The .33 b example is sufficient, subject to the arithmetic correction below. |
| 4. Attribution | Fixed roles, full raw verdicts, unnormalized measures, signed drift, matched swaps and residual checks resolve the attribution issue. A large product bound alone earns no exception. Keep the disposition tag separate from the harness diagnostic role, which automatically passes in S/evidence/property_verdicts.py:1519–1525. |
| 4. Learners | CellProbabilities, CellMeans and AdditiveLogistic provide fitted correct references. The finite-domain convex stack with weighted additive ridge and the split G17 tree serves the study's adaptive comparison. G68 JS stays required, KS cannot replace it. No learner error threshold enters support. |
| 5. Controls | The half-SD estimate and one-SD endpoint translations have the intended signs and normal-law sensitivities. The exact signed Student and strict coverage cuts agree with S/evidence/property_verdicts.py:295–324,1547–1554. S/curve_levels_properties.py:321–329 and curve_levels_displaced.py:77 still need the planned changes. Reuse primary draws for their bias replay, including losses (curve_levels_properties.py:337–382). |
| 6. Paired stress | S/survival_dr_tmle_law.py:3–16,56–98 gives independent X,Z by zero Gaussian covariance. Differentiation gives half E[(m−h)Z], positive by Gaussian integration by parts. Cantelli gives 1/(1+99) and 1/(1+9) for the two error bounds conditional on v, including missing pairs. C/longitudinal/drift.py:403–448,523–605,775–813,877–892 requires the separate actual-score and joint-update checks. Neither the retained half signal nor the variance bound is established yet. Keep all G51 holds. |

## 1. Major — the mandatory S3 diagnostic width prevents Wave A clearance at any R

[Wave A](wave-a-nuisances.md):31–42,190–205,265–283 requires both arms to clear
width without a diagnostic donor. [Sizing](sizing-revision.md):60–86 forbids
waiving this gate. For G31.three_arm the adaptive hazard offers 23 columns,
the only required arm offers six, and C/_studied_widths.py has no such G31
three-arm entry. C/_design_width.py:359–388,863–866 rejects a smaller ceiling.
Even a perfectly calibrated diagnostic cannot supply its own indispensable answer.

Consider the first visit alone. S/curve_levels.py:85–153 and
S/point_survival_curve_properties.py:169–170 specify unweighted S3 at n=2,000.
C/longitudinal/hazard.py:1690–1708 and _node_widths.py:241–272,421–472
read four times the smaller event count against total width. The ordinary
.02 limit needs at least 23/(4 × .02) = 287.5 events, hence 288, except
for a skipped zero-event node.

Here is a loose analytic upper bound. From C/datasets/survival_point.py:55–93,
165–168,465–466 and wave-a-nuisances.md:331–340, the visit-one odds O satisfy

    E O ≤ exp(−2.3) (1+exp(.35))/2 × sum_{j=0}^3 exp(.15j)/4
          × (.5 + .25 exp(−.45) + .25 exp(−.2)) < .136.

Both treated arms have conditional probability at least .25. Concavity of
O/(1+O) gives marginal event probability p < .12, and the smallest logit
−2.75 gives p > .06. For the IID event count N, even crediting every skip,

    P(answered) ≤ P(N=0) + P(N≥288) ≤ exp(−120) + 240/288.
    P(answered fraction ≥ .995) ≤ (exp(−120) + 240/288)/.995 < .84.

Both bounds use Markov's inequality. The second needs no independence
across draws. Thus a single mandatory gate under the actual law cannot
reach A's .975 all-gates target. A favorable pilot resampling model cannot
resolve the discrepancy.

**Remedy.** Keep the owner and companion. Add an independently required,
correctly specified saturated hazard baseline using the same 23-column S3
design, with full gates and exact-target width evidence. Check that its
retained minima actually answer fresh companion draws at the required joint
probability. Merely matching columns need not suffice when the donor trims
its entire tail allowance. Screen the weighted 15 versus five and equal-width
independent arms for this problem too. Reconcile the expanded roster, costs,
rate arguments and trial intersections before pilots. Preserve holds wherever
the reviewed design still cannot supply an answer.

## 2. Minor — correct the first validation tail

[Sizing](sizing-revision.md):199–205,228–235 gives .01/(5 × 3 × 2 × 2 × 2)
= 1/12,000 at j=1. Change the example to “< 1/24,000 < α”. Its sufficient
bound and clearance conclusion survive. Pin the formula in the design test
so that inversion and the example use the same spending schedule.
