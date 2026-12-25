# X316 response to the historical confidence mismatch

Proposed disposition of the [diagnosis](rejection-diagnosis.md) at
`c3c5414b0938`. The failed declaration remains in Git. The stop remains
in force. This fixes the auxiliary width comparison. The recorded-before
owner result stands under [rerun rules](../../guide/studies.md#when-a-study-reruns).
The width change leaves the registered study unaffected. Evidence
invalidating its verdict would require separate classification.

| Finding | Decision | Section and reason |
| --- | --- | --- |
| Different confidence rules | Adopt | [Width §4](width-plan.md#4-historical-recount-and-the-deployment-boundary) and [confidence checks](width-design.md#confidence-checks) require exact historical reconstruction, independent current endpoint checks and exact current pairing. ID 44 is a regression witness, never an exemption. |
| Actual scale and p-value | Decline extra capture | P saved neither. Refitting old IDs or changing capture for a subset would break the common evidence contract. Report their absence throughout. Endpoint checks can detect inconsistent flags but cannot certify which branch ran or reproduce its p-value. Stop on ambiguity affecting any decision. |
| Explain every change | Adopt | The confidence ledger distinguishes truth coverage from rejection of zero and exposes crossings in either direction. No new calibration claim. |
| Preserve the failed run | Adopt | [Recovery](width-design.md#recovery-and-verification) separates verification provenance from unchanged captures. Preserve all six smoke files and all 85 census files. Only missing census IDs remain eligible after review. |

All five width readings, numeric tolerances, loss handling, gates and
adverse disposition remain binding. The old brief cannot authorize
continuation. No implementation, execution, registration or support
change is authorized here.
