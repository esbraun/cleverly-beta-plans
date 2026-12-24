**Amend then implement.**

X314 rev 5 at plans `1ee119830c0b05b89d7539975a3db35b82141689` against
`a14e890b1a02`, library `f2b4c9f53e7`. **0 blockers, 0 majors, 1 minor, 0 nits.**

Static repeat of the rev 4 review and the mechanism remediation plan, limited
to the three changed specifications and their affected interfaces. The outside
hold remains. No studies, data access or tests. Implementation review is pending.

| Claim | Verdict |
| --- | --- |
| M1. Local pinning and scalar recovery | Resolved in design. The score derivative on free rows is a negative weighted sum of squared slopes times logistic variances. Mixed signs preserve monotonicity. The first witness keeps the first row at .8 while the second reaches .4. Breakpoints, plateaus, rejected trials and finite exhaustion have explicit handling. |
| M1. Coupled recovery | The primitive has matching value and slope at both knots. Its derivative is clipped probability minus response. A positive right-tail score is a strict separator since that tail maximizes the projected box moment. Rank deficiency requires no inverse of the full Hessian. The independent checks and cost audit for persistent misses matter because finite search budgets cannot guarantee recovery. See finding 1 for the regression. |
| M2. Tiny design | Resolved in design. At `fluctuation/iterative.py:1455–1466` the shortcut precedes the gradient test. The reported full-sample mean at `fluctuation/mechanism.py:461–493,740–752` is 1e-9 times (.5 minus .3), above tolerance. Column scaling gives a unit design and a solution at .5. The plan preserves the original score and scale convention in `fluctuation/_score.py:133–172` and verifies the mapped result. |
| Returns and evidence | The two interventions retain the objective repair, separate fitting and carry contact and preserve accepted exits at `fluctuation/mechanism.py:740–807,845–884`. Armwise and masked fits at `estimators/targeting.py:1841–1852,3018–3026,3091–3119` and production and fold updates at `estimators/iptw.py:1633–1671` justify the wider evidence audit. The warning still requires numerical identity on the same solver. No new learner, estimand or inferential claim. |

## Findings

1. **Minor. Force recovery in the scaled joint witness.** In
   `root-remedy.md:140–156` the forced hybrid miss is explicit for the scalar
   example only. Scale the second mixed column. The reachable predictions
   (.8,.2,.2,2/3) give separate weighted score sums .0001 and -.0001 before
   mixing. The first block can stay at zero tilt and the second can lower
   its second probability from .99 to 2/3 while its first stays pinned.
   The mixed mean scores are zero and 1e-9 times .0003 divided by four,
   or 7.5e-14. A hybrid returning this vector must be preserved under
   `fluctuation/mechanism.py:769–775` despite missing the expected predictions.
   Force the unchanged hybrid plateau for the joint regression too, assert
   recovery was entered and check the expected probabilities there. Keep
   the real hybrid integration check conditional on the path taken.

## Remediation

| Finding | Decision | Where |
| --- | --- | --- |
| 1 | Adopt | [Joint fixture](root-remedy.md#return-and-checks). Force a hybrid miss and assert entry on that branch. Preserve the weaker original residual contract for an already successful hybrid. |
