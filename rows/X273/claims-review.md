Verdict — merge after fixes. No statistical claim fixes required.

Blocker 0 · Major 0 · Minor 0 · Nit 0

X273 independent reader claims review, 2026-12-22. Reviewed cleverly-tmle
`bdeda5662418857d758475b5b8d540aefb53ce54...0770e959920a1eeec392e253a4052c13cabed88e`
against plan rev 2 and scope at plans `9aa95c2f0ab504f84fa4ee564737543f8b2f38ab`.
Scope is the additions to technical-reference/collaborative-tmle.md and
user-guide/reading-output.md under docs. Label behavior is assessed against the
approved contract. The separate implementation review must verify enforcement
and propagation before merge. No study or test run.

## Verified, no finding

- **Measured contrasts.** tests/studies/canonical_ctmle_derivative.py:109–113,278–296
  requests only ATE, reference zero for three arms. ctmle_derivative_properties.py:179–220,
  339–357,390–412 selects a single truth and estimate. The four binary checks cover in
  sample, five-fold cross-fitting, observed-outcome adjustment via Delta, and five-fold
  clustered inference with cluster ID. The latter has 100 clusters of 20. No extension to
  combinations of those designs is asserted. Only 1 minus 0 enters the three-arm check.
- **Property verdicts.** Aggregating tests/canonical/ctmle_derivative/properties.csv
  gives 21 passes. Each of the five calibration or cluster cells used 2,400 replicates.
  Multi-arm coverage was 2,279/2,400. The distinct 1,800-replicate
  multi_arm_treatment_correct cell records descriptive coverage but its pass requires
  bias equivalence and SE scale only (tests/studies/evidence/property_verdicts.py:250–260,436).
  The linked evidence table at lines 134–145 makes this distinction.
- **Comparator and dates.** performance-tests.csv has six passes, all binary ATE,
  three per implementation. Python binary_declared_pair covered 743/800, versus
  741/800 in the parent of regeneration commit `d04a8f6ef99`. The registry limit
  retains 0.9263. tests/canonical/recorded-before.md:112 confirms later changes
  affect SEs, limits and coverage. No current coverage or multi-arm R result is inferred.
- **Historical interval.** At the regeneration source `daf64b25564789555bce9b1fef1b4aead84dd2be`,
  tests/studies/evidence/properties.py:547–559 scores the reported endpoints.
  src/cleverly/estimators/tmle.py:4757 applies leverage. inference/influence.py:1728,
  1940–1964,2002–2053 uses 0.05 inference alpha and correlated MOVER for eligible
  bounded independent differences, retaining identity intervals for clustered differences.
  The logistic shrinkage 0.995 is separate. The docs restrict current eligibility to
  the completed pointwise procedure, including equivalent sweep points. There is no
  suggestion that a raw draw, direct retarget or sweep was independently calibrated.
- **Order, mixed reports and F44.** Under src/cleverly/estimators/tmle.py:7808–7857
  the first encoded code is the default reference. A label change preserving order
  preserves the contrast. Adding native summaries leaves the same difference of
  targeted risks and curves. Its coverage supplies no test of either risk, a ratio,
  or 2 minus 0. The mixed-report examples describe plan sections 1 and 3, subject to
  the existing configuration and condition checks. estimators/_arm_leverage.py:331–344,
  888–949 includes both signed operands even with reference zero and applies the
  count floor or concentration rule separately. A measured difference can lose
  interval support without any change to the target. Neither page certifies a learner.

## Findings

None.
