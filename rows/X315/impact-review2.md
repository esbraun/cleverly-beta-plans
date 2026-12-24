# X315 advisory implementation review, primary and property readers

Needs another review. Two majors and two minors, static at 33ff757d423.
Covers primary, property, ordinary, options and variable importance.

| ID | Severity | Finding |
| --- | --- | --- |
| P1 | Major | primary.py:225–231 and primary_summary.py:47–55,202–209 drop the full comparison on a common subject loss. All three ordinary drivers retain reference inputs. Verify that sample and retain R rows. Apply failures.paired_accounting and correct_paired and test a common loss. |
| P2 | Major | property_reader.py:65–68,537–552 suppresses all projections for a single cell with too few survivors. Two or three survivors can produce a nonfinite bootstrap ratio limit. Make affected endpoints and dependent decisions inconclusive while preserving others. |
| P3 | Minor | property_reader.py:324,338–358 skips properties.csv manifest verification outside variable importance and the width adapter bypasses the primary resampling seed check. Verify both. |
| P4 | Minor | ordinary.py:155–181 omits canonical_properties.py:510–515 deterministic treatment-correct preflight. Carry with justification or run the original check on the VM. |

Verified production diff, schedules, registered endpoint directions,
indexed controls, max-T shape and identity gates, and tier additions.
No test exemptions or threshold reductions. No fits or draws.

## Remediation

| Finding | Resolution | Verification to repeat |
| --- | --- | --- |
| P1 | cafc0d32eab keeps matched reference rows and paired failure corrections when a subject fails. Leave unverifiable comparison pending. | Fourteen fixed tests passed. |
| P2 | 5902f07d226 isolates unsupported endpoints and dependent rate decisions. Other finite projections and joint failures remain. | Check both too few survivors and nonfinite ratio limits. |
| P3, P4 | 820c56697dd checks property bytes, seed and original canonical preflight. | Thirty-four selected fixed tests passed across P2–P4. Real preflight on GCP only. |

All adopted. No production, registered data or threshold changes.
