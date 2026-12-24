Implement after the independently reviewed historical width correction lands on the X316 branch.

Repeat review of wave-a-nuisances.md at plans 397ab9ffb632 against b0170f47c228,
library db5a9683934. Zero blockers, majors, minors or nits in the revised
addendum. Static inspection of the two fixes and touched sections only.
No Python, tests, fits or studies. C means src/cleverly, L means C/longitudinal
and S means tests/studies.

| Claim | Verdict |
| --- | --- |
| 1. Declared widths | Resolved in design. C/_design_width.py:399?452,605?624 uses both declarations and conservatively flags products. L/data.py:4245?4262 gives one or two arm indicators. Eight baseline histories times 1, 2 or 4 binary-history combinations less the intercept give 7, 15, 31. Two or three arms give 15 or 23 overall and 7 within. The owner additive counts are 5 or 6 and 4 within (S/point_survival_hazard_properties.py:134?136). Zero coefficients cannot shrink the declaration. S/point_survival_common.py:582?597 and C/_studied_widths.py:188?198 still require the separate historical fix. |
| 1. Actual decisions | Resolved. L/estimator.py:5483?5540,8454?8463,8651?8670 and L/_node_widths.py:90?161,204?273,423?500 distinguish a complete read from the past-limit subset, exact Q horizons from shared hazards and the split case from in-sample fits. Four times the smaller class count uses a single power of fractional response in the denominator (C/_design_width.py:733?755). At 31 columns the boundary is 31 / .02 = 1550 units. Both the row pair and 4 times 387 or 388 straddle it. The proposed exact scope and raw checks are necessary because current matching allows later horizons and current counting rounds units (C/_design_width.py:359?388,863?866,1225?1256 and S/longitudinal_width_counts.py:255?270). |
| 1. Evidence | Resolved. S/curve_levels.py:52?171 gives 2 ? (30 + 9 + 9 + 9) = 114 in-sample and 2 ? (3 + 3) = 12 split levels per phase. The added counts follow by multiplying one arm by 1600 + 4800 draws. S/curve_levels_properties.py:95?145,225?264, S/curve_levels_displaced.py:28?65 and S/evidence/property_verdicts.py:1052?1070,1114?1136,1488 support the required suffix propagation and replay distinction. The revised full denominator, joint 99.5% check, one-event floor, lost-fit accounting and G15 hold cover S/longitudinal_width_counts.py:103?166,469?545,562?617 and tests/unit/test_design_width_studies.py:1?9. |
| 2. Solver and transfer | Resolved. On the simplex the largest directional improvement in the linearized loss is the stated gradient gap. It bounds excess convex loss. Every boundary optimum lies on an enumerated face. Exact ambiguity resolution and minimum norm handle singular ties. The saturated vertex comparison bounds squared validation distance by O_p(1/n) plus distance times O_p(1/sqrt(n)). Positive cell mass on each fixed fold transfers the rate to each fold stack and hence its retained average. Replay checks the deployed function. No stability of refits is needed. The owner's fixed-tolerance score condition remains explicitly conditional (S/point_survival_hazard_properties.py:121?152). |
| Nuisance standard and scope | CellProbabilities, CellMeans and AdditiveLogistic reproduce study roles. Projected ridge and convex selection stay study-only on finite histories. The adaptive tree stays within G17 outer training. No estimated-index conditioning, learner certification, new key, public estimator or plot. Independent draws supply uncertainty after fold aggregation. |

## Findings

No new findings. The width dependency remains binding. This verdict does
not approve the historical correction, a declaration, a launch or any evidence
claim. The separate pre-run review still owns feasibility, power, failure
probabilities and controls.
