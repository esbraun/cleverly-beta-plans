# X240 Case-control support by reported target
Rev 1, 2026-12-22

## 0. Sources read

[Scope and audit links](scope.md), especially D-new-targets-challenge.md:29-33
and probes/D/new_targets.py:138-153 at plans 2b621e23d. The audit found supported
direct odds ratios at both Design I counts. Its experimental matched fits do
not establish behavior above the cluster floor.

All library paths below refer to bd9cb302d16ffbb8e61541a8710fbd8e29763fac.
The defect persists by inspection. In src/cleverly, _support.py:2028-2035,2093-2102
collapses RR and OR into P2. Both _support_rows.py:4976-5017 rows admit P1 and
P2 without restricting the reported target. In tests/studies,
case_control_known_prevalence.py:18-27,253-292,331-335,358-398 declares and
scores ey1, ey0, ate and log RR. The measured intervals in
docs/technical-reference/method-evidence/case-control-known-prevalence.md:92-127
include passing Design I RR coverage bounds 0.9369-0.9564 and 0.9426-0.9612
(J=1,3). Design II J=2 passes ey0 but fails calibration for ate, ey1 and rr
(over-wide, X151-F5). Neither design measures OR. The 500-case record licenses
nothing (_support_rows.py:9514-9519).

## 1. Scope

Keep estimates and inference available. Label each unmeasured case-control OR
experimental, including alongside measured targets. Use the reason "The
case-control study measured intervals for the arm means, ATE and risk ratio
only. It did not measure the odds ratio interval." Keep all independent
shortfalls. No new refusal, no change to other weighting routes or to which
designs, counts, learners or prevalence specifications reach a row.

## 2. Theory

For population arm risks p1,p0, the ATE is p1-p0. For arm influence curves
D1,D0, log RR uses D1/p1 - D0/p0. Log OR uses
D1/[p1(1-p1)] - D0/[p0(1-p0)]. A missing complement factor leaves every
RR check intact. Arm calibration alone cannot certify this transformation.
Identification, weighting, variance, remainder and interval withholding stay
unchanged. No new linear-remainder case or asymptotic claim arises.

## 3. Implementation

- Use the four measured names already driving each design's cells as a
  row-local restriction. Reuse SupportRow.wald_estimands
  (_support.py:3292-3323, _support_rows.py:4621) for ordinary Wald, with
  equivalent protection for every other licensed kind including point-only
  fallback. Scope the latter to these rows. Preserve other users' semantics.
  Check the actual estimate at support_for (_support.py:3845-3950), before
  returning any positive record. Retain canonical binary arm aliases using
  the fit's arm mapping. Fail closed on unknown targets. Never split P2
  globally or downgrade an entire mixed fit. stamp_inference passes the name
  (inference/influence.py:1059-1061), as does sparse restamping
  (estimators/_arm_leverage.py:785-800). Keep existing experimental reasons,
  limits and applicable diagnostics, without positive study evidence for OR.
- Close the derived path too. point_row grants derived automatically
  (_support_rows.py:188-223). FitResult.ratio in estimators/base.py:1227-1289
  constructs the operation independently of its display name and
  inference/results.py:1719-1724 combines the parents. Apply the same
  restriction to the derived record using the actual kind and ordered arm
  identities, before returning it. Preserve measured arm RR and ATE, never
  let an alias confer support. Treat arbitrary transforms lacking a measured
  target as experimental on these rows. Check attached bootstrap records
  separately (results.py:1918-1932), preserving stricter parent conditions.
  Do not repurpose visit-based MeasuredTarget (_support.py:3178-3208).
- Preserve cluster size/count guards and the owned conservative limitation
  (_support_rows.py:2924-2928,3456,3500). Leave the historical declaration and
  results intact. Pin the additional restriction explicitly alongside the
  existing declaration comparison.

## 4. Regression checks

Extend tests/unit/test_case_control_known_prevalence_design.py:218-289 and
run its targeted support tests plus relevant case-control and support-row tests.

1. At exact prevalence 0.10, 2,000 cases and each Design I J, fit direct RR,
   direct OR and mixed ey1/ey0/ate/rr/or on the same deterministic law.
   Require supported measured siblings, experimental OR and finite unchanged
   estimates, SEs and intervals across requests. Check each reason, row,
   evidence and limits, summary, to_frame and serialized round trip. Verify
   derived RR and OR from means, including OR renamed rr and labelled arms.
   The current shared P2 path must fail the OR assertions. Removing RR from
   the allowed set must fail the positive controls.
2. For both registered rows assert exact whitelist and correspondence with
   each design's actual primary and calibration targets. Exercise the matched
   row directly with a qualifying classification and ordinary Wald status
   for both ratios, independent of any sparse label. Also fit the matched
   J=2 law at 2,000 sets, inspect actual effective count, tier, row and
   sparse status and assert the applicable limitations. Keep a below-floor
   matched control. Never infer a supported interval from row match alone.
3. Retain prevalence_se=0.01 and real sparse-arm controls without disabling
   the floor. Check withheld/point and sparse restamps cannot restore OR
   support. Pin unchanged non-case-control ratio behavior. Keep all existing
   declaration comparisons, floors and X151-F5 ownership.

## 5. Studies

No study or rerun (0 CPU hours). This corrects metadata only. No study
result, threshold, seed or comparator changes. Any future OR promotion
requires design-specific primary and log-OR interval calibration evidence.

## 6. Plots and assessment

No new class, engine, estimand, option, key value or capability. Existing
plots and assessment operations keep their inputs and eligibility rules.
Consumers of support must reflect the corrected record. No sweep exemption.

## 7. Documentation

In docs/technical-reference update point-treatment-tmle.md:835-843 and
evidence.md:109-112, which incorrectly say every property passed. Align
index.md:35 with the explicit OR exclusion. Keep 12 primary passes, 49/52
gated property passes and the three named Design II exceptions, plus any
applicable pending notices. Check docs impact and generated evidence links.
No X240 roadmap entry to remove. Retain X7 and X151-F5 (docs/roadmap.md:646,858).

## 8. Order

Fresh plan review, regression witnesses, implementation and targeted checks,
fresh implementation review, docs impact and CI. Coordinate shared support
edits against current main. Hold PRs during the main CI incident.

## 9. Open questions

None. Keep the owned Design II limitations and withhold OR support in both designs.
