Implement. 0 blockers, 0 majors, 0 minors, 0 nits.

# X314 rev 9 independent AdaptiveIPTW repeat

Reviewed [finding 1 and its response](adaptive-review-8.md#response) against
plans `3aca8f43eff7..d5d3a459e0c0`, limited to the AdaptiveIPTW changes in
[plan rev 9](plan.md) and [appendix rev 2](adaptive-safety.md). Library
`codex/x314-treatment` at `066b8519f64`. Static review only. No launch,
trace, evidence verdict or hold change. Library paths below start at
`src/cleverly` unless specified.

| Claim | Verdict |
| --- | --- |
| Entry and refit rollback | Verified. The proposed transaction starts before the round allocation in `estimators/iptw.py:1587–1629`. It covers the draw's per-name counter and new entries, preserves prior rounds and other keys, and separates rejection diagnostics from the public store. See `learners/_keeping.py:366–401,429–445,750–757`. |
| Returned fold entries | Verified. Both serial and parallel tasks use local collectors with parent-side filing in task order (`learners/_keeping.py:763–819`, `utils/parallel.py:280–303`). The specified rejection after one filing is testable by injecting failure just after the first parent merge for the refit. A worker exception alone could precede every parent filing and miss the rollback check. |
| Regression coverage | Verified. The planned counter, label, independent-key and keeping-off comparisons cover the prior finding and extend the serial and parallel checks in `tests/unit/test_keep_learners.py:1–19,143–182`. The amendment changes no statistical claim or study design. |

Finding 1 resolved. No new findings or further remedies in this scope.
