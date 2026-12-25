# X314 outcome tolerance review, plan rev 12

**No blocker, major or minor.** Static review of [finding 2](independent-plan-review-4.md)
and [outcome safety rev 3](legacy-safety.md) at plans `67e5700f2173` against
library `68579f9b8f07`. The proposed repair answers the finding at design level.

- **Units.** Under `src/cleverly/fluctuation/`, `_score.py:133–178` averages
  masked contributions over full split size n. Both fitting forms preserve
  weighted columns (`submodel.py:1609–1677`). Newton divides the same sum by
  observed fitting mass M (`iterative.py:1464–1475`). Thus the active column
  bound is `tol * s_j * n / M`. Taking the minimum with both old caps covers
  M above and below n. At key 165 with M = n, 9.66e−13 exceeds 9.52e−13.
- **Zero support.** Exclude exact zero columns only. Target weighting can
  give M = 0 on an all-zero design. The verified identity avoids division,
  retains objective pricing and replaces both approximate shortcuts
  (`iterative.py:1461`, `estimators/targeting.py:2005–2039`). Underflow of
  a nonzero column cannot justify identity.
- **Retries.** Checked `iterative.py:743–758,896–935,1461–1510`. Recheck the
  gradient after tiny Newton steps and the actual relative score after
  shrinkage. Restart at the current offset inside budget, preserving the
  best snapshot and carries. An unchanged failed state confers no success.
- **Scope.** Traced `estimators/targeting.py:643–800`, projection 1009/1027,
  mechanism 1182/1198 and reduction 1999 via 2497/2552/2579/2627/2653/3092/3981/4047.
  The private switch covers relative unbounded iterative logistic last and
  best only on these paths. Plain, bounded, declared and other kernels stay out.

No fits or studies run. The hold remains. Verify both ordinary keys and the
paired route and dependent-output gates in [plan §3](plan.md#required-coupled-updates-on-shared-paths).
