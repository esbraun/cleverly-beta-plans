Queue after fixes. One should-fix, zero blockers, zero nits.

# X190 independent design review

Reviewed plans efbc4a36eca8 against plan revision 2, scope, H1/H2 sources and library 6a08da3dad9 through 6d25a475e65. Static review only. No fits, simulations, benchmark or smoke were run.

| Gated workload | Expected smallest training arm per fold | Correct replay gate | Planted control detection under law |
| --- | ---: | --- | --- |
| H2 baseline profile, 10,000 | 2,500 | deterministic | inapplicable |
| Smoke H1, 2,000 | 500 | deterministic | inapplicable |
| Smoke fault, 2,000 | 500 | deterministic | miss below 4.25e-18 |
| Full H1, 100,000 | 25,000 | deterministic | inapplicable |
| Full fault, 10,000 | 2,500 | deterministic | miss below 1.39e-87 |

Each timing row covers baseline default and explicit no-refits plus both candidate counterparts, deferral, preview and recovery. Detection applies to full readings including cached and restored. Conditional on correct execution, deterministic equivalence and work checks pass by construction for identical answers and expected work. Joint prospective fault miss is below 4.26e-18 by union, without assuming independent seeds across cells. No probabilistic claim about software reliability. No inferential gates, sequential looks, expected reds, new intervals, remainder, efficiency or comparator claims.

## Finding

**Should-fix 1. Persist correctness failures even for nonfinite estimates.** At benchmark.py lines 429 and 198–199 a NaN or infinity is already in the mutable row when comparison or finiteness rejects it. The exception handler at lines 514–517 tries to serialize that value again through line 468 with allow_nan=False. This masks the first error and leaves no recorded error, or an older apparently resumable partial. Lines 545–556 will permit a fresh run on restart. Validate the local float before adding it to state and include its repr in the exception. Ensure the error path always writes a JSON-safe failure record retaining prior completed iterations. Add a design-only negative test injecting a nonfinite estimate and verifying a recorded error and restart refusal. No declaration change. This enforces the existing stop policy.

## Checks with no finding

- The H1 generative order, adjusters, first five design columns, bounded outcome, fit settings and seed agree with the probe. Symmetry gives arm means 0 and 0.5, hence ATE 0.5. Both assignment probabilities are 0.5. The smallest fold has about 1,000 training rows for five-column regressions. The planted G changes the tested mechanism directly.
- At constant score 0.2 the ordinary statistic sums squared count residuals divided by 0.16 times group size. The grouped Wald and redraw code in validation/_weight_calibration.py uses within-fold midranks and the same null covariance. At treated fraction at least 0.4, Cauchy gives at least n/4. Even with relative tie tolerance 1e-9, one of at most two groups must deviate by at least 0.19 sqrt(n m / 2). The miss bound is exp(-0.02 n) + 8000 exp(-0.0361 n). Zero exceedances clears the joint slope and weight Bonferroni threshold. The fault gate requires member finding, specific code and attention. No H1 null non-rejection is assumed.
- One separate cumulative H2 profile, 14 smoke and 14 full processes give 85 fit iterations. Each full timing process gets one cold and three fresh warm fits. The stage guard, serial order, clean source pins, atomic checkpoints, archived interruptions, environment comparisons and within-iteration ratios agree with the plan apart from the failure path above. The runner must retain the same VM and freeze the plans and candidate commits in its brief.
- Both revisions expose the expected positional draw arguments and report fields. The candidate preview and deferred paths match assessment.py and the cache ownership tested in test_assessment_redraws.py. Two ordinary members at 2,000 draws consume 400 million indicators at full H1. Both nuisance answers, all serialized calibration fields, statuses, omissions, cached and restored answers are compared. Deferral and preview require zero simulated calls. The time measurements separate first, repeat, fit and instrumented redraws. Native pool limits, recursive sampled RSS with boundaries, and two training counts per Q and G followed by zero are appropriate to these serial workloads.
- The publication policy retains unfavorable measurements. Repeated seed 402 matches the workload across revisions. These are descriptive engineering replays with no learner validation, grid registration or statistical support implications.

## Remediation

| Finding | Decision | Change | Negative control |
| --- | --- | --- | --- |
| Should-fix 1 | Adopted, declaration unchanged | Validate the local estimate before storing it and include its representation in the exception. If a different field prevents JSON serialization, attach the original error to the last completed checkpoint or an empty record on first use. | `test_nonfinite_estimate_blocks_resume` injects NaN and both infinities after a saved row, including an independently malformed metric. It checks retention of that row, the exact persisted failure and refusal to archive or restart the failed cell. |
