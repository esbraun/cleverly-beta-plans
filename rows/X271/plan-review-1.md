amend then implement

X271 rev 1 at plans b9b1358c92050a345d8cdb42e2d715bc6fe23135, library bdeda5662418857d758475b5b8d540aefb53ce54. Blockers 1, majors 1, minors 1, nits 0.

| Claim or gate | Verdict |
| --- | --- |
| EFA-088 and scope | Confirmed at a4034f5d74e3 external-review/external-follow-up-audit-findings.md:3887 and the cited C probe, review and records. These are support counterexamples only. The simultaneous export issue is separate. |
| Code trace | Confirmed. _support_rows.py:221–223 and _support.py:380–419,429–457 can preserve the entire parent record. inference/results.py:911–934 precedes the component check at 947–972. The ordinary, median, shared helper and bootstrap sites cited in §3 exist. Keep the non-point callers isolated. |
| Theory and scope | No finding. The six gradients in plan:29–34 and independent-draw interpretation follow by differentiation. A fixed smooth map of the two regular means adds a quadratic Taylor remainder away from singularities. No new conditioning on an estimated index under guide/linear-remainder-audit.md. Existing estimator restrictions still apply. A callback's value and derivative cannot prove its identity. No open decision about callback subtraction. |
| Study evidence | Both canonical binary lists include RR and OR, neither continuous list does. PAF uses the observed mean. The ATE percentile and joint bands do not license arbitrary functions. See findings 1–2 for positive claims. |
| Study design | No new simulation, power calculation, red-cell decision or rerun warranted for metadata alone under guide/studies.md:264–287. The canonical scorer reads the interval (tests/studies/canonical_cvtmle.py:284–292). The apparent E4 ratio call is survival (tests/studies/evalue_limit_coverage.py:141–156). Preserve the stop if a scored quantity changes. |
| Regression and arithmetic | Good nonzero covariance, gradient, local coincidence, cap, finite-draw and multiplier controls. Historical first-order reconciliation is distinct from today's exact residual shares (inference/influence.py:1686–1744,3341–3358,3443–3456). See finding 3. |
| Plots and assessment | No finding. The scalar notes and geometry checks fit plotting/_forest.py:286–293. The dictionary, frame and summary sites in inference/influence.py:3004–3025,3078–3111,3155–3175 match the plan. No new option, result type, support key or assessment input, so no sweep or matrix addition. |
| Docs and tests | The two guides, technical inference page and helper documentation cover the changed rule. No X271 entry found by git grep -n X271 -- 'docs/*.md' 'tests/*.py'. The two callback expectations at test_support_review_fixes.py:200–201 and test_outcome_tail_grid.py:209,220 need the proposed replacements. See finding 2 for the remaining shared assertion. |
| Nuisances | No finding under guide/science.md:33–56. The probe's LogisticRegression for treatment and outcome is fixture input only. No learner ships, determines eligibility, receives study certification or needs new learner guidance. |

1. **Blocker. Resolve the positive evidence map before implementation.** Plan:18–19,43,59,71 defer the inventory that determines which measured controls survive. A policy retaining just the canonical pair would miss weighted T06 and measured T08 pairs. Granting every T08 pair would also be wrong. See _support_rows.py:432–459 and tests/studies/canonical_multi_arm_tmle.py:92,117. Further, tests/canonical/recorded-before.md:104 explicitly records that the stacked evidence predates changes to leverage and the variance propensity moving interval limits and coverage. Matching today's fitted RR alone cannot prove that the committed run used today's procedure.

   Add a reviewed table or companion inventory for the point rows granting derived. Give each retained ratio its cell, ordered arm positions and reference, scale, alpha, splitting, relevant variance/reference construction and coverage source. Mark exclusions, including unmatched pairs, explicitly. Distinguish a standing result under the recorded-before policy from literal equality to historical intervals. Prove equivalence to the current registered route under that policy. Pin a measured multi-arm pair and an unmeasured comparison between nonreference arms, plus weighted controls. This does not require rerunning standing studies.

   Static check from library root, summarizing targets with coverage

   ~~~powershell
   foreach ($d in 'tmle3','tmle3_cvtmle','multi_arm_tmle3','tmle_weighted') {
     $d
     Import-Csv tests/canonical/$d/summary.csv | Where-Object { $_.estimand -match '^(rr|or)' -and $_.coverage } | Group-Object scenario,estimand | Select-Object -ExpandProperty Name
   }
   ~~~

   The canonical directories each give binary RR and OR. Multi-arm gives multi_arm_binary RR and OR for low vs high and medium vs high only. Weighted gives binary_biased_sample RR and OR.

2. **Major. Separate citations on successful matches too.** Plan:40,43,52 clears evidence for unmatched results but preserves tests/unit/test_support_label.py:772–773 requiring the whole supported record to equal the parent's. _support.py:3946 uses row.evidence. _support_rows.py:365–374 includes full-refit-bootstrap-and-derived-contrasts for T01.binary even though its point cell is ATE only. An analytic RR could still cite that study as result evidence. Build supported result evidence from the matched studies only. Preserve parent records and conditions independently. Replace the equality with positive label, row, conditions and exact relevant evidence assertions, including exclusion of the ATE-only study. Keep the experimental control and disclose the shared edit.

3. **Minor. Specify the probability used by the independent correction.** Plan:54's fitted probabilities are ambiguous. estimators/_arm_leverage.py:433–441,461–468 reads variance.mean when supplied, falling back to bounded probabilities otherwise. estimators/tmle.py:609–617 identifies the stored mechanism. Use the draw's variance probabilities and targeted mean-group residuals for the independent count and share sums. Distinguish targeting probabilities from variance probabilities where they differ. Check the final reference using inference/influence.py:2148–2180 in addition to the leverage cap. This keeps a valid stacked correction from failing the proposed oracle.

## Remediation at rev 2

| Finding | Decision | Plan sections changed |
| --- | --- | --- |
| 1 | Adopted | §§1, 3–4 specify the procedure and coverage inventory, standing evidence policy, weighted and arm-pair controls. |
| 2 | Adopted | §§1, 3–4 separate matched result citations from input provenance and replace the shared equality assertion. |
| 3 | Adopted | §4 identifies the stored variance mechanism, fallback, targeted residuals and independent final reference check. |
