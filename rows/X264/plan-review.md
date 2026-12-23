amend then implement

# X264 plan review, rev 1

Plans main `12c6af251f7554d335d2c26602f31b2f458f31bb`. Library `bd9cb302d16ffbb8e61541a8710fbd8e29763fac`. The local checkout at `bdeda5662418` differs only in release notes. Static review only.

Blocker 0 · major 0 · minor 1 · nit 0.

| Claim | Verdict |
| --- | --- |
| 1. Explicit and automatic routes survive both estimators. | Verified. `_ratio_route.py:169–183`, `estimators/tmle.py:4129–4170,8654` and `longitudinal/estimator.py:8171–8174,8352–8360,10636–10672` support reading resolved configurations. A request alone is insufficient. |
| 1. Parent, refit and resumed draw require checks. | Verified. `_interpretation.py:431–451,541–595,1694–1736` loses the axis. `refute.py:7111–7138,7186–7240` reduces each refit to a pair. `_refute_checkpoint.py:849–918` bypasses the callback on a hit. Carrying one route per contributing pair covers both paths. |
| 2. Exact centering does not establish the t rule. | Verified for the specified point and regimen contrasts. The rank law gives zero under the placebo. The dispersion of fitted contrasts still matters. No new estimated index, interval, influence curve or linear remainder under the audit test. |
| 3. Study and challenge are distinct evidence. | Verified against `reviews/G-density-refute.md` (Returned evidence), `probes/G/density_review.py:18–31,44–91,105–137` and the band evidence page lines 27–31,71–84,148–153. Fixed traces establish the public behavior only. |
| 4. Only PJ1 and LJ1 change. | No finding. Scope restriction, joint containment and a placebo-local resolution preserve parent inference. Nearest-row selection at `_interpretation.py:3091–3126` makes the explicit simultaneous mismatch check necessary. |
| 5. Tests can detect false licenses and blanket suppression. | No finding. Separate parent and single-draw substitutions, both sides of rejection, missing replay metadata, classifier positives, count controls and mixed reports exercise distinct failures. Existing null mutations in `test_band_placebo.py:107–130,280–302` remain intact. |
| 6. Studies unaffected. | No finding. `tests/studies/refuter_calibration_band.py:559–577,679–687` fixes classifier and flattens configuration. Adding provenance changes no measured statistic or eligible decision. No rerun, sizing, comparator, red-cell or recorded-before work under `guide/studies.md:264–284`. |
| 7. Plots and assessment unchanged outside these decisions. | No finding. Same arrays and result types, no new option, target, support key, sweep kind or exemption. |
| 8. Documentation and roadmap. | Search of docs and tests found no X264 roadmap item. The validation grid already names classifier. See finding 1 for the study page. |
| 9. Open questions. | None. Unknown provenance stays descriptive. |
| 10. Nuisance standard. | No finding. LinearRegression for point outcome, GLM for panel outcome and pseudo-outcome, QuadraticLogistic for study ratios and LogisticRegression for matched route comparisons are existing fixtures. The proposed gate reads only the estimator procedure. No new learner, learner-specific support, certification or recommendation. X263 owns changed-learner wording. |

## Findings

1. **Minor** — Correct the source of the route in the study page's Result section. Plan §7 specifies the limitations edit, but `docs/technical-reference/method-evidence/refuter-calibration-band.md:81–85` attributes the entire scope to `cells.csv`. The committed file lacks a route column. In the library checkout, `((Import-Csv tests/canonical/refuter_calibration_band/cells.csv)[0].PSObject.Properties.Name -match 'ratio|route' | Measure-Object).Count` returned `0`. Amend §7 to state there that the registry check combines the recorded cell configuration with the classifier setting fixed by the study declaration (`tests/studies/refuter_calibration_band.py:565,577`). This documents the evidence source for the new axis without implying that historical files recorded individual refit routes. No change to the proposed check or artifacts.

## Rev 2 remediation

| Finding | Decision | Section changed | Reason |
| --- | --- | --- | --- |
| 1 (minor) | Adopted | §7 Documentation | The study declaration fixes the classifier ratio. The historical cell table omits the route and cannot establish individual refit routes. |
