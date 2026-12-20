# Independent review of F evidence

Reviewed the pinned library at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, the [GCP environment](../runs/wave-evidence.txt), [law and control output](../runs/evidence/laws.jsonl) at `5ebf5b9235f` and [fixed-record replay](../runs/evidence/verdicts.jsonl) at `13bd561fe12`. Source and artifact review only. No reruns or new draws. No S1 or S2 supported.

**F-001 — retain S3 for missing context in the evidence table.** The standardized gates work as documented in `how-to-read.md`. The power claim is for five-visit survival, a different contrast (`point-treatment-survival.md:166`). No rule promises relative accuracy or preservation of sign. The reason to keep this under audit §6 is specific to the published pass at lines 66–67. The generated table omits both the target +.003378 and absolute bias margin ±.005129. The paired margin ±.003077 is smaller than the target. The [replay](../probes/F/evidence_replay.py) preserves arm subtraction and passes all six accuracy and three paired checks after a −.0028 contrast shift, while −.010 fails. The shifted mean −.000370 is within one MCSE (.000513) of zero. Report the limitation as a table disclosure gap. The actual mean is positive and the replay establishes no erroneous estimator, wrong population sign or inadequate power for the declared alternative.

**F-002 — confirmed S3, expand to four pages.** In `docs/technical-reference/method-evidence/` the four “No cell of this study reads it” notes conflict with positive calibration cells on each page. The last column names the caller under `tests/studies/`.

| Page | Notes | Positive rows or explanation | Caller of `calibration_verdicts` |
| --- | --- | --- | --- |
| `point-treatment-survival.md` | 231–235 | 190–201 | `point_survival_properties.py:653` |
| `cross-fitted-point-treatment-survival.md` | 113–117 | 55–65 | `point_survival_crossfit_properties.py:300` |
| `point-treatment-survival-policies.md` | 144–148 | 110, 113 | `point_survival_policies_properties.py:286` |
| `point-survival-hazard.md` | 203–207 | 146–147 | `point_survival_hazard_properties.py:549` |

`evidence/property_verdicts.py:1517–1533` checks both bands. Only the upper SE-ratio endpoint 1.076249 exceeds its limit 1.07 in `tests/canonical/point_survival/properties.csv:26`. The cross-fitted three-arm failure concerns empirical efficiency. The refresh in `tests/studies/evidence/document.py:1753–1765` updates values and preserves the source prose verbatim via `match.group('source')`. Regenerating the tables alone leaves the contradiction intact.

**F-003 — confirmed S3 for the claimed discrimination of the rule.** The actual pointwise control [.71099, .73462] fails the positive criterion, exactly as intended. Replacing the band with those pointwise results would be caught. The reverse substitution exposes the overlap. The band’s own [.92389, .93734] satisfies both containment in [.92, .98] and an upper endpoint below .95 (`tests/canonical/ltmle_survival/properties.csv:41–42`). Thus the two predicates permit zero gain. `tests/studies/ltmle_survival_properties.py:636–637` invokes the shared rule without any paired comparison. The claim about the critical value is in `tests/studies/evidence/property_verdicts.py:921–925` and `tests/unit/test_method_evidence.py:2064–2066`. The public page accurately reports the two criteria and the below-nominal band. The actual data show a clear gain, with transformations also changing. Limit the criticism to what the predicates can establish by themselves.

**Prior overlap.** No duplicate identified. The [deep review](../../codex-deep-review-findings.md#L948) discussed the earlier Rademacher failure and general standardized margins. [X182-F2](../../library-audit-2026-12-06/findings/X182-F2.md) covered support-row citations to missing cells. The ordinary weighted failure already has an owner. None addresses these specific evidence statements.
