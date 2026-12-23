amend then implement

X271 rev 2 at plans 6dbcb429ef060d61daead0377bc03d0c6b3966e9 against library bdeda5662418857d758475b5b8d540aefb53ce54. Blockers 0, majors 1, minors 0, nits 0.

| Claim | Verdict |
| --- | --- |
| Rev 1 finding 1, §§1 and 3–4 | The new closed inventory and requirement for both standing evidence and current procedure equivalence resolve the deferred design decision. The listed ratio cells have coverage. T06 and T08 controls now discriminate between weighted and unweighted projections and between reference and nonreference comparisons. See tests/studies/multi_arm_common.py:30,88–95, canonical_multi_arm_tmle.py:110–119 and tests/canonical/recorded-before.md:104,108,143,145,149. One remaining issue concerns T12 below. |
| Special cases | No other finding. The C11 primary explicitly uses reference 0 (tests/studies/canonical_ctmle_oat_per_arm_parametric_extensions.py:989–993). The Riesz primary uses A-both (tests/studies/riesz_point.py:282–292). Direct RR and the case-control RR entries have positive coverage records. Repeat counts match tests/studies/repeated_crossfit.py:36–37 and adaptive_iptw_repeats.py:99. |
| Rev 1 finding 2 | Resolved. The successful result now filters the broad evidence from _support.py:3937–3949. Replacing tests/unit/test_support_label.py:773 is necessary given _support_rows.py:369–374,390. The exact citation and parent checks strengthen the assertion and preserve the experimental control. |
| Rev 1 finding 3 | Resolved. The independent stacked witness uses the stored mechanism and mean-group residuals with the correct fallback (estimators/tmle.py:609–618 and estimators/_arm_leverage.py:433–441,461–468). The ordinary df rule agrees with inference/influence.py:2148–2181. |
| Remaining checks | No change to theory, studies, learners, public surfaces or open decisions. Static review only. |

1. **Major. Distinguish T12's reported interval from its diagnostic.** The §1 table lists both normal and t columns as coverage sources, excluding only the iid control. In tests/studies/clustered_in_sample_properties.py:185–205,274–315 the positive arm named normal_reference scores the actual plugin interval. The name predates the effective-cluster rule and that interval can use t. The t_reference arm instead recomputes a diagnostic at J minus 2 df. The capped reference in inference/influence.py:2189–2201 need not equal that value. Routing by the names can discard a measured registered t interval or cite a diagnostic for it.

   Use only the positive normal_reference records for the registered procedure under the standing policy. Preserve the existing cluster limits and distinguish gated from descriptive sizes. Exclude both diagnostic and iid control as independent licenses. Pin an effective-cluster t case whose df differs from J minus 2 and require that a diagnostic-only match fails.

   Static check from library root

   ~~~powershell
   Import-Csv tests/canonical/clustered_in_sample_tmle/properties.csv | Where-Object { $_.cell -match 'log_(or|rr)__equal10_arms__j100__' } | Group-Object role | Select-Object -ExpandProperty Name
   ~~~

   The roles are control, positive and diagnostic. The corresponding pairs in the file are P83–85 and P110–112.

## Remediation at rev 3

| Finding | Decision | Plan sections changed |
| --- | --- | --- |
| 1 | Adopted | §§1 and 4 restrict T12 evidence to the reported positive interval, distinguish calibration gates from descriptive bands and require a differing-df regression plus diagnostic-only and control-only exclusions. |
