amend then implement

Plans 24a5c34df172c495a649d04dfafb1a6a2a60c732, X220 rev 1. Code 67e12827d41791b5915a0c46cbd1428bb75a2343.
Blockers 0, majors 0, minors 2, nits 0.

| Claim checked | Verdict |
| --- | --- |
| Signed G14 target | No finding. tests/studies/point_survival_properties.py:125–135,185–188,302–304,406,525–526 and point-treatment-survival method evidence:163–165,212–217 agree. The visit-5 minus visit-4 increment is minus the fourth arm-1 risk plus the fourth arm-0 risk. The influence curve has the same increment with curves substituted. The proposed nonzero witnesses discriminate omissions and sign flips. |
| Four-decision cells | No finding. tests/studies/survival_grid_law.py:61,67–70 and full_refit_bootstrap_properties.py:64–66,172–184,318–325 give the unit-grid one-past-last restriction, always level and always-minus-never Wald contrast. Only the in-sample always level has percentile evidence. The design pins at tests/unit/test_full_refit_bootstrap_cell_design.py:26–36,227–235 and full-refit method evidence:35–38,84–90 agree. Adding the missing cell to _support_rows.py:5520–5525 is justified. |
| Identification, remainder and scope | No finding. At fixed grid under the stated parent assumptions the g-formula risks enter a finite affine map. There is no estimated-index conditioning swap under guide/linear-remainder-audit.md. Negation and one-event reflection preserve variance and reflect equal-tail endpoints. Neither isolates the never level. No new inference claim. |
| Request and combination | No finding. longitudinal/estimator.py:1235–1240,1287–1344,3039–3048,3195–3267 separates node from actual time and signs. regimen.py:205–250 and data.py:573,652 permit checking static codes including a held treatment. _support.py:345–378 checks kinds without seeing the requested sum. The proposed row, grid, arm and cell checks and mutations address that gap. |
| Storage, filtered reports, repeats and replay | No finding. estimator.py:8199–8213,10421–10480 attaches bootstrap first and stores means before reporting. study.py:9627–9638 selects stored records after defining the band family. estimator.py:1378–1398,14299–14367 and _support.py:4755–4784 confirm the mixed-row hazard and the need to use each fitted record at replay. Repeated fits combine per-draw functionals and retain existing restrictions. |
| Interval separation | No finding. inference/results.py:900,1680,1694–1753,1845–1885,2124 and estimator.py:3269–3312 support a separate downgrade after draw checks. Preserve BCa's own kind decision. The proposed Wald-positive, percentile-negative contrast and failed-parent checks distinguish the gates. |
| Tests, plots and assessment | Existing exact law, unequal grid, alternate engines, serialization, curve, forest, E-value and score checks in test_restricted_mean_estimand.py remain applicable. No new public objects, operations, matrix values, sweep kinds or refusals. See finding 1. |
| Studies and nuisances | No finding. No numerical study input, verdict, law or target changes. Sizing, pass probability and red-cell decisions do not arise. No learner shipped or inspected by the gate. Existing fixtures use QuasiBinomialGLM and LogisticRegression (canonical_point_survival.py:251–258), MarkovCellMeans (full_refit_bootstrap_properties.py:114–130) and the point calibration uses CellMeans and CellProbabilities (point_survival_properties.py:256–265). These serve declared fits. No learner tracking, certification or change to user validation guidance. |
| Docs and questions | The cited user guide, reference, method pages and docstrings cover the main changes. See finding 2. No unresolved design question. |

## Findings

1. **Minor. Require a populated G14 band.** Rev 1 §4 directs reuse of the G14 fixtures and a before/after comparison. Both disable bands (tests/unit/test_restricted_mean_estimand.py:578–608 and tests/studies/canonical_point_survival.py:261–273). The existing band comparison at :965–977 of the test module uses a different design. A comparison of absent records would miss a regression. Use an unweighted five-visit fit with simultaneous=True, such as tests/studies/point_survival_properties.py:268–294 with survival_t5. Assert a populated band and the expected risk and band support before the reads. Compare with the same seeded fit storing both horizons, including family membership and support, to catch a storage-time change as well.
2. **Minor. Qualify the index entry.** Searching docs and tests with rg for X220, G14.survival, G11.nodes4 and rmst_5 also finds docs/technical-reference/index.md:56. That row says the cell licenses the restricted mean difference without specifying its restriction. Add the static binary contrast at visit 5 on the unit grid to the index wording alongside §7's other pages.

Static review only. Numerical facts are source locators or direct readings of the cited declarations and verdict tables. No simulation, rerun or empirical calculation.

## Remediation

| Finding | Decision | Rev 2 section | Reason for rejection |
| --- | --- | --- | --- |
| 1 | Adopted | §4. Require a populated G14 band and compare reads and storage against the same baseline. | N/A |
| 2 | Adopted | §7. Specify the static binary contrast, restriction and grid in the technical reference index. | N/A |
