Amend then implement the historical audit only. No run, registration or label expansion is approved.

# X316 width plan review, revision 1

2026-12-24. Plans `397ab9ffb6325d98be750540718b533a95553717`, [width plan](width-plan.md).
Library `db5a9683934db995ba3cf55a94ab8915f22b5108`. Zero blockers, zero majors,
one minor, zero nits. Static review only. C, L, S and U follow the plan's abbreviations.

| Claim | Verdict |
| --- | --- |
| Sources and theory | No finding. The pinned library diff from fe4325f3f1d touches the G51 work only. The covariate history, fit mask and constant branch in L/data.py:3535–3574 and L/sequential.py:4095–4189 agree with S/point_survival_common.py:124–176,582–620 and C/datasets/survival_point.py:465–480,569–598. Each possible W and binary L prefix gives one cell. Subtract the intercept from 8, 16 and 32, giving 7, 15 and 31. No change to identification, influence curve or remainder and no estimated index. |
| Other designs and nuisances | No finding. G45 necessity has four baseline cells and width 3 on both fits (S/survival_node_bounds_law.py:4–18, S/survival_node_bounds_properties.py:207–220,421–424). G18 has 8K cells and eight within arm. G30/G31 binary competing hazards have 16 and eight. S3 has no L. AdditiveLogistic declares c+2, including 4 within arm. The planned selecting stacks count their widest candidate. C/_design_width.py:399–452,605–624 and L/_node_widths.py:422–500 preserve the conservative product check. CellMeans, CellProbabilities, AdditiveLogistic and the Wave A candidates serve study fits. InterceptOnly and MarginalProbabilities serve controls. The unrelated multinode CellMeans, QuasiBinomialGLM, PooledHazardGLM and mechanism logits stay separate. No class-based credit, mechanism credit, learner certification or new public learner. G17 splits have no overlay (L/estimator.py:8454–8463). |
| Historical evidence | No finding. U/test_measured_target_inventory.py:150–159, S/point_survival_properties.py:78–89,116–175,261–350,463–534,574ff and the method-evidence page:174–179 identify the passing arm 2 versus 0 calibration at visit 3. The wider declaration changes the auxiliary count. The original numerical verdict stands subject to the paired checks in §4. No comparator or prospective power claim for the census. |
| Retention and scope | No finding on the stop rule. See decision below. The existing tests compare the registry to the design CSV and check the recorded share. They cannot independently establish the corrected property share (U/test_design_width_studies.py:322–402). The proposed raw reconstruction is necessary. |
| New evidence and sizing | No finding. S/curve_levels.py:52–171 gives 30 weighted, 18 static and nine S3 in-sample targets per nuisance arm, plus six split. Doubling gives 114 and 12 per phase. The in-sample total is 114 × (1,600 + 4,800) = 729,600 provisional joins. Exact keys in §6 must enter grouping before minima, including shared status and regressed cause. The full denominator, loss union, held groups and independent phases protect against selective scoring. The binomial bound concerns mandatory failures only. Joint sizing, pilot costs and independent design review remain outstanding before certification. The recount estimate of 3,200 × 5 / 3,600 ≈ 4.45 core-hours excludes joins and is provisional. |
| Routing, tests, plots and docs | No finding beyond item 1. L/_target_descriptors.py:247ff and L/estimator.py:5483–5560,8639–8670 provide the target and underlying reads separately. C/_support.py:269–382,550–617 and C/inference/results.py:2199 require replay and recombination checks. Preserve existing reverse differences and later-node matching outside the new exact domain. The mutation and documentation lists cover the impacted paths including G15. No new plot or assessment inputs, supported operation, sweep kind or result class. |

## Decision on the historical boundary

The original evidence rule survives at plans `8008d5708130:rows/X237/plan-b.md` §4.
It applies to the deployed pairs together. At the library pin the PowerShell check
`Import-Csv tests/studies/longitudinal_width_cells.csv | Where-Object row -eq G14.three_arm | Group-Object draws,inside,kept | Select-Object Name,Count`
returns one group with one record, `1600, 0.0, 0.995`. This is the old declaration.
C/_studied_widths.py:188–197 caps visit 2 at 15 and visit 3 at 23. An earned
31-column design might dominate each relevant cap. That inclusion runs in only
one direction and cannot certify retention by the caps.

With two nonconstant final fits the smaller disjoint arm has at most 1,000 rows,
below 31 / .02 = 1,550. Neither allowance can answer it. Nine such draws leave
at most 1,591 successes against 1,592 required. The aggregate record does not
count those fits. A constant final target skips logging, so the argument alone
does not supply a measured count. Report old replay, corrected empirical and
corrected live counts separately, plus the former-dimension raw check.

No decision from Eric is needed to build or review that audit. If the live gate
fails, follow the plan's stop and report before depending on the row. A scope
revision is genuinely needed to widen this difference, even restricted to the
measured directions (C/_support_rows.py:9440, C/_support.py:3580–3600).
On 500 rows and 100 minority events, both 24/500 and 24/400 exceed .02.
The proposed 31-column answer at 348 rows and 164 event units would clear
both where the deployed cap cannot. That changes a label outside scope.md:49–52.
Do not assume those minima are earned. Neither a change in the evidence table
alone nor a learner-specific exception resolves the conflict.

## Findings

1. **Minor — distinguish the exact study floor from live tolerance in §7.**
   Section 5 correctly disqualifies an event count strictly below four times
   width. S/longitudinal_width_counts.py:498–526 enforces that at construction.
   C/_design_width.py:343–388,863–866 validates the pair exactly but answers
   observations down to its minimum times (1 − 1e−9). The proposed 123.99/124
   fixture cannot detect accidental use of the live tolerance in the study gate.
   Add a synthetic exact-floor pair of 31 columns and 124 units and a fractional
   observation of 123.99999995 units. It exceeds 123.999999876, so the live
   matcher answers it, while the study must charge the draw as ineligible even
   after combining pairs. Pin both bits and the retained denominator. Preserve
   the public tolerance. This clarifies the already specified rule.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| 1 | Adopted | Width plan rev 2 §7 adds a synthetic fractional boundary case. The study gate and deployed matcher retain their existing distinct rules. Include the denominator assertion in implementation review. |
