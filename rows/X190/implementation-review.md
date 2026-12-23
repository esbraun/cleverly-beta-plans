Merge after fixes and the planned evidence and CI gates.

Blockers 0 · Majors 0 · Minors 1 · Nits 1

## Verified, no finding

Reviewed library 6a08da3dad9...04e619f75a5 against X190 plan rev 2 and scope, including the accepted finite-budget correction. This review covers implementation, tests and current documentation. The GCP checks, paired measurements, final evidence text and docs build are separate gates.

- For a complete 240-row two-arm point fit, validation can draw 480 × 2,000 indicators. Diagnostics shares the report with unlimited retention. Immediate or intervening eviction permits 1,920,000 total indicators under a finite budget. The preview uses the exact argument-free keys and the default diagnostics aggregate key. The bound ignores residency, including pinned unseeded readings. The forecast distinguishes a single aggregate from both (assessment.py 3582–3620, 6609–6666 and _assessment_cache.py 389–423, 717–766).
- Eligibility runs the existing score summaries, weight refusal and grouping without invoking the augmentation closure, seed resolver or statistics. The planner counts grouped rows independently of tested members, honors work overrides and includes eligible slopes. The same draw_plan handles the floor and cap. Each ordinary layout uses its grouped score length. Bootstrap counts replicates per grouped member, independent of stratum sizes and matched-set zero vectors. A nonfinite statistic can only reduce realized draws. Cluster, replicate, two-phase, sandwich and large analytic references require zero simulation. Two-phase fits are flagged conservatively (validation/_weight_calibration.py 1079–1103, 1691–1802, 2174–2189, 2205–2259, 2261–2276, 2357–2429).
- The full path preserves keyed random streams, ordering, eligibility, comparisons and family thresholds. No estimand, inference or linear remainder change. Both partial paths guard the operation before dispatch and bypass only their own aggregates. Deferred validation blocks a pass and owns one omission and next step. Existing unavailable rows and argument checks survive. The private facade leaves direct reads and sensitivity alone. Learner refits are rejected before execution and retargets remain independent. Curve and candidate diagnostics inherit the default flag.
- The new tests distinguish one and two readings, fresh entropy, cached and deferred calls, wrong arm scores with a named weight finding, a separate failed score equation, partial groups, refusals and alternate designs. No shared test, exemption, tolerance, support key, study artifact or plot input changed. No new plot kind or matrix entry is needed. Learner names in the diff occur only in test fixtures and fit traps. No learner tracking or certification. No Python version-specific dependency, compatibility shim or provenance change.
- The worktree docs impact command with the row PR body passed both routed pages without waivers. Read all six edited pages and the changed docstrings. The example arithmetic is conditional, with no hardware-independent speed claim.

## Findings

1. Minor — tests/unit/test_assessment_redraws.py 43–51. The preview guard misses a cache hit that changes eviction order. In an isolated in-memory mutation using the branch's AssessmentCache methods, calling _touch on a resident evictable key changed _used from empty to a timestamp while the guard still compared equal. __getstate__ stores only budget and evictable keys (_assessment_cache.py 556–557, 726, 736–738). The implementation itself uses membership correctly. Snapshot dict(cache._used) alongside the existing fields and compare after preview, or trap _touch in the existing warm-key tests. No other unit test uses this cache snapshot pattern.
2. Nit — docs/user-guide/assessment.md 60–62. “You lose prediction accuracy” suggests the partial call changes predictions. Say “The report leaves out measures of prediction accuracy, checks across training splits, calibration slopes and the weight check.” The other edited pages describe omission correctly.

## Remediation

| Finding | Resolution | Verification |
| --- | --- | --- |
| Minor 1 | e3eb56c05b4 includes a copy of the eviction timestamps in the before and after snapshot. | Three focused warm-cache cases passed. A deliberate in-memory touch of a resident entry failed the new assertion. |
| Nit 2 | 854900158a1 says the partial report omits prediction accuracy measures. | Read the edited passage against both modes. |

No theory, scope, study or statistical claim changed. No repeat triggered.
