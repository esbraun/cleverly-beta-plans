# X315 decision under scope criterion 1

All runs and closure remain on hold for Eric. See [third independent
review](independent-plan-review-3.md) at 3e56b54a2465 and
[scope](scope.md). No library PR. No change to production, registry
status or twelve owners on main.

**Recommendation to Eric.** Accept the twelve current conservative
misses and close without changing the estimator. The review reports
observed coverage .957–.973 on these historical cells. This is not
a guarantee about other laws. The benefit where the new prototype
helps is small compared with the safety work and unresolved harms.

| Choice | Consequence |
|---|---|
| Accept all twelve current misses | Keep the shipped estimator and the actual results visible. Record explicit disposition before lifting the hold and following the approved close path. |
| Pursue a partial repair | Require a new claim set, explicit disposition for residual reds, case-cohort evidence and all applicable review, safety, CI and registration gates. No automatic implementation. |
| Continue research | Leave the row open. Seek a materially different way to distinguish real local error from assignment noise. No candidate established. |

## Review response

1. **Blocker accepted.** The reviewer reproduced fresh prototype log SE
   reductions of .0044 against .0254 needed for J=1 EY0, .0027
   against .0056 for J=1 log RR and .0025 against .0127 for J=3
   EY0. The upper ATC end also misses. Lowering the exposure floor to
   .85 puts law 25 at about .86 SE/SD, below .92. The true-level
   benchmark under the protected floor gives .0074 and .0040 on the
   EY0 cells. No additional feasibility, sizing or evidence run.
2. **Major accepted.** Withdraw the proposed [class-bound job](yield-bound.md).
   It estimates an outcome-aware optimum, essentially at the first hurdle
   and above the second. It cannot establish unattainability. The
   true-level comparison explains the tradeoff and is not a class bound.
   No claim of mathematical impossibility or fixed registered verdict.
3. **Minor recorded.** Preserve the review's limited safety readings on
   23–26, including .943 SE/SD on 26, the roughly 30% of case-control
   fits that widen, and the unresolved case-cohort routes. These are
   development probes only.

No approval inferred. Ask Eric before any more method work. After his
decision record it through plans and reconcile the hold with the reviewer
under guide/process.md. Require outside review of any eventual library
change before merge.

## Continuity

The earlier candidate and advisory branches are historical. Rev 7 is
a plan and review prototype only. No live X315 VM, disk or queued job.
The three orchestrated VMs took 486.683, 858.118 and 1,803.815 seconds.
At USD .13/hour that is USD .1137 compute, excluding storage, transfer
and any separate outside review work. Both pilot scratch folders were
removed. Automatic approval review blocked removal of x315-block-a
local scratch. Preserve the verified data and worktrees pending decision.
