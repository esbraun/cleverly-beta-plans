# X428 clustered PAR repair

## Decision

No unresolved rule question. Google coverage remains pending after review and
declaration. Use runner-brief-x428.md. No registered key was drawn.

The review branch was unavailable twice. Fetching the requested commit
2a6a53617eb1962f9e6f1958d28fe0fff5a1df27 directly succeeded. The trial used
the same clus.py blob as the pinned plans checkout. The completed join
and its checks remain in join-report.md.

## Rule and independent check

I agree with the review's exact rule. For a common endpoint T, the fold
movement is the weighted sum over the empty cut of K(T−D)−H(T−F),
where K marks receipt and H the reference arm. Average signed fold changes,
then take the magnitude d. The maximum lies at T=0 or 1. A displacement can
align with sampling error, so the added squared reach is d²+2dzs.
The slope floor remains, and cuts with responders keep their old rule.

The slopes of O−B stay (−1,1). Sum the normalized natural minus reference
curves within each unit across folds before squaring. Use the original
curves. PAF also fixes its curves but changes its slopes at the moved means.
Independent normal PAR stays outside X428. The trial can compute a singleton
counterfactual, which would change one of the two independent fixtures.
Neither independent fit changed. Clustered nonzero tilts keep no allowance.
All 40 paired nonzero readings matched the join. Zero tilt restores the fit.

Before implementation, evidence/repair/oracle.py compared direct endpoint
substitution with the review's exact function on two unregistered draws per
setting. Largest absolute error 4.20e−15 or less. The 20 grouped readings
then matched production within 4.03e−15. These cover unequal units of one
and seven, zero and unequal weights, three strata, three arms, in-sample
and five pooled folds and three repeats checked split by split. fold.py
checks opposing changes across equal and unequal evaluation folds.
Results are in before.txt, after.txt, comparison.txt and fold.txt.

## Implementation and tests

- estimators/tmle.py:13586 carries both surfaces and normalized curves.
  inference/results.py:1169 and influence.py:2458 distinguish grouped PAR
  from PAF through pooling and delayed references.
- inference/_hidden.py:904,982,1014,1070 uses the unit sum, signed X426 fold
  average and one shared empty squared reach for PAR, PAF and X426.
- test_cluster_attributable.py:50,86,371 retains the old extrapolation
  equality because the slope wins there, as the review widths suggest.
  A second law requires strict PAR widening. Removing PAR noise or taking
  absolute values before averaging folds failed, then passed on restoration.
- tests/studies/x428.py:143,156,188,280,306 and x428.md add small12 in fours.
  Both targets need 3,724 in 15. In 16 only PAR must fall below 3,724.
  PAF in 16 and PAR in 13 report only. The previous keys and gates stand.
  There are 68,000 fits, 136,000 readings and 85 files per shard. At the
  stated rates and 2,974 mixed fits the conditional bound is .99506424.
- Smoke including design took 8.908 CPU seconds for 68 fits. The four
  synthetic tests passed. The pinned brief already invoked smoke. Its
  prerequisites, gates, timing and counts now agree with that command.
- inference.md:269,311 and policy-ratio-interval.md:50 state the rule,
  exclusion and exploratory review widths. No zero-tilt release note.

## Final checks

- Join 661e052e653f6b04ae046305f353f9af09c9795f
- Repair 6b84911f89b08ae3555585b3c0ef643f9df00eb3
- HEAD^{tree} 8b9a29bcca69bda8fcc7b2b35ba706320c5b7fa4
- verify.sh ran Ruff outside canonical (3,487 formatted) and mypy (418 clean).
  All 24 mutations failed as required and passed after removal. The X426
  cross-term mutation now targets the shared _empty_squared formula.
- All nine required files passed, 253 tests in 117.37 seconds. Docs impact
  passed with the two relevant waivers. Static gave 12,444 passed, one
  lean skip and four paired-study draws excluded. Both continuous-time
  ledger failures reproduced on BASE because longitudinal-rows.csv.gz
  is absent. The six registered-key tilt tests stayed unrun.
- No study verdict, HTML build or full-suite claim. Nothing pushed.
