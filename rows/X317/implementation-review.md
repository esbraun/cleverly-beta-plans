# X317 implementation review

Independent review b8da26d12e79...f1c6f3206b6. Merge after documentation fixes and pending execution checks. No blockers, majors or nits. One minor.

I1. In structural-dynamic-effects.md lines 418–419, 457–458 and 905 and longitudinal-estimators.md lines 328–330 and 351–353, restrict repeated-fit rules to distinct partitions. Frozen copies of one valid five-fold split retain single-split per-estimate labels. In particular ey_regimen[never] is experimental. W12 needs the witness in test_structural_support.py.

All seven declarations match the plan, leaving both covariate-feature rows regimen-free. Resolved codes, exact doses, signed zero, reversal and actual references follow the estimate loops. Checks follow cluster restamping and aggregation, precede bands and preserve stricter configuration outcomes. No estimator, interval, refutation, plotting or capability logic changes.

Independent counts match 61/29/24 passing primary records and 61/58/25 positive passing calibration records. All 47 tracked files in the three directories were present. Checked five-fold placements, thin width exclusions, uncited N, scenario truths and exact target multiplicity. Eight selected inventory and mutation cases passed. Runtime mutation tests retain numerical, curve, status and band witnesses. The shared inventory needs its exception removed to check all seven rows. Mixed labels require per-estimate assertions in structural support, clustered and tutorial tests. No test weakening, exemptions or threshold changes.

Docs impact passed with pr-body.md. The waiver matches the index study and comparator table. No other SNMM notebook found. No learner tracking, learner gate, provenance or compatibility defect. Pending tutorial execution, stamp, refit checks and CI plot and sweep.

## Remediation

| Finding | Action | Commit |
| --- | --- | --- |
| I1 | Adopted. Distinguish single-partition copies and distinct repeats in both guides and correct W12. | 49a6ad30f01 |
