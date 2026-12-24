Queue as is for the development diagnostic, subject to the separate implementation review and parent launch procedure. Zero blockers, zero should-fixes, zero nits. No declaration change.

The [previous review](diagnostic-design-review.md) supplies the unchanged planning calculations for rev 2. The control powers below apply to the named deterministic mutations only. The asterisk marks the normal sign-tail approximation.

| Gate | Planning pass probability | Control power against named mutation | Smallest expected measured cell |
| --- | ---: | ---: | ---: |
| J=1 EY0 D(I) | .968129 | 1, reversed direction on fixed fixture | 403.11 |
| J=1 EY0 D(I)−D(p) | .968129 | 1, population bridge negates narrowing | 403.11 |
| J=1 EY0 Guarded | ≥.999968* | 1, unrelated arm | 403.11 |
| J=1 log RR Guarded | ≥.999968* | 1, natural RR SE | 403.11 |
| J=3 EY0 Guarded | ≥.999968* | 1, unit design weights | 403.11 |
| Augmented declared ATE Guarded | ≥.999968* | 1, wrong measured mask | 151.41 |
| Augmented parametric ATE Guarded | ≥.999968* | 1, moved first pass | 151.41 |
| Augmented booster ATE Guarded | ≥.999968* | 1, moved sampling tilt | 151.41 |
| Medium vs high ATE Guarded | ≥.999968* | 1, wrong arm map | 157.51 |
| Medium vs high log OR Guarded | ≥.999968* | 1, wrong arm map | 157.51 |
| Medium vs high log RR Guarded | ≥.999968* | 1, wrong ratio scale | 157.51 |
| Low vs high log RR Guarded | ≥.999968* | 1, wrong arm map | 157.51 |
| ATC lower Guarded | ≥.999968* | 1, wrong carrying arm or signed SE | 188.87 |
| ATC upper Guarded | ≥.999968* | 1, wrong carrying arm or signed SE | 188.87 |

**Joint planning lower estimate .9358771** across two mechanism tests and twelve Guarded screens under the same favorable assumptions. The realized supported subset has no power requirement.

## X237 sync

Reviewed only the library diff from 11729a2a8d056cc18daad3cb9f23375336a16be5 to fb2d39d7d9ed0af3a6f9491255360e534cc3929c against [rev 2](diagnostic-design.md). No outstanding remediation. Static review only, with no samples, fits, smoke or study.

The relevant change is to evidence labels. In src/cleverly/_design_width.py lines 733–773 and 850–859, a binomial outcome can now trigger a width warning using four times the smaller effective class count, pooled or within arm as applicable. The .02 limit in _support_rows.py lines 10555–10558 amounts to 12.5 effective events or non-events per column. A realized evidence label can therefore change even with the same fit. Expected raw cell counts in this table cannot certify that label. The Gaussian bound law has no binary event check.

This check reads the outcome design and fitted weights. Changing the calibration partition alone leaves those inputs fixed. The interval passed by estimators/base.py lines 1499–1506 and inference/results.py lines 1067–1093 and 1914–1916 informs support combination. The new longitudinal width layer is absent on these point fits (_support.py lines 300–385 and 607–622). The sparse-note wrapper in estimators/_arm_leverage.py line 1078 leaves the carrier calculation intact. No change to supplied inference, sparse status, refusal rules, Guarded veto, numeric eligibility or the diagnostic's separate jointly supported subset definition follows. Retain actual readings at the new pin and investigate any unexpected paired transition.

No X315 law, truth routine, nuisance route, seed stream, calibration, bound calculation, SE scale, controls or gate changed. The matched case-control test now specifies the Wald interval in support calls (tests/unit/test_case_control_known_prevalence_design.py lines 394–402). The new width studies add no X315 cells. The one look at 160 draws per law and separate two-draw smoke stand.
