# X54 progress

One dated entry per step, newest last.

- 2026-11-14: row opened.
- 2026-11-14: plan rev 1, review 1 (4 blockers, 6 majors), rev 2, review 2 (3 majors), rev 3, review 3: implement.
- 2026-11-14 05:40: Eric (via the coordinator): plot and refutation/sensitivity support is high priority for in-flight rows. Before each X54 PR merges, every new interval or option (B's node supplement, D's per-family floors and `cluster_variance="jackknife"`, E's `adaptive_nuisance` qualifier) must support or refuse, with a stated reason, each plot and each refute/validate/sensitivity operation; new fit kinds join the capability sweep KINDS and the plot matrix (Fix-13). Gates: test_sweep_coverage.py (Fix-14) and the plot-matrix meta-test, once on main. Sensitivity bounds' reference_df fix belongs to Fix-13.
- 2026-11-14: PR A implemented (ad2ff87, 925ad6b, e54d0a0 LP separation test, e7c1031 in-sample per-arm). Registered-failure grep: no committed parquet or failure file holds the two-class or IRLS error text; no study moves. Impl review A: fix then merge (B1 marginal bounds interval on withheld estimates; M-1 SuperLearner complement count 0; M-2 per-arm LTO witness; M-3 sweep KINDS); remediation running. PR B code started on claude/x54-part-b.
