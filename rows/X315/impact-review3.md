# X315 advisory implementation review, bands, nested and sparse

Needs another review. Zero blockers, two majors and one minor, static at
ebba95f8235. No fits, draws or edits.

| ID | Severity | Finding |
| --- | --- | --- |
| N1 | Major | nested_point.py:191–223,246 uses plugin SE even where the public .std_error refuses inference. Full failures abort while failed_sets is fixed at zero. Enforce public eligibility, retain registered losses, apply zero-loss rule and test a withheld third key. |
| N2 | Major | nested_reassignment.py:119–138 aborts on a statistical outer exception. Preserve guarded_sample error rows as S6 misses with optional truth and incomplete captures. Keep diagnostic errors distinct. Flag the separate registration refusal of errored rows. |
| S1 | Minor | sparse_fit.py:98–101 catches fewer exceptions than sparse_arm_support.py:1333–1341. Isolate the estimator exception boundary and test RuntimeError independently of audit failures. |

Verified band readers, t-band checks, K1 host, sparse orientations,
coverage gates and twelve additive tier entries. No lowered thresholds
or new exemptions.

## Remediation

| Finding | Resolution | Checks |
| --- | --- | --- |
| N1, N2 | 3d407d41288 applies public ladder eligibility and distinguishes fatal capability errors, statistical losses, S6 error rows and the separate registration refusal. | Sixteen synthetic tests passed. |
| S1 | 01e82ac28be preserves estimator exceptions as registered errors. Tracing and diagnostic errors stop even inside study exception handlers. | Twenty-two fixed tests passed. |

All adopted. Check the shared runtime change in the repeat, including
the interaction with nested S6.
