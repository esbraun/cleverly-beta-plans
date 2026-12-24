# X315 advisory implementation review, runtime and first readers

Needs another review. One blocker, three majors, one minor. Static review
at aacf037ffa8 against plans e571ef9b8aff. No fits or draws.

| ID | Severity | Finding |
| --- | --- | --- |
| W1 | Blocker | wald.py:114–125 requires n=2000 even for historical D1. asymmetric_wald/properties.csv:44 has n=3000. Check each source group. |
| W2 | Major | wald.py:254–273 uses fit_properties on a singleton. replication.py:653–654 raises before LOST can record a statistical failure. Use single-key classification, retaining the registered bound and stop. |
| W3 | Major | wald.py:245–251,286–296 mistakes inference availability for support. Record actual support.label and test promotion when inference remains available. |
| C1 | Major | crossfit.py:263–292,417–467 omits property row validation and systematic failure stop. A zero SE can appear successful and 20 initial losses can disappear in an average. Apply replication.py:138,637–647,1072 per arm with sample witness. |
| R1 | Minor | runtime.py:100–109,180–182 and run.py:156–176 omit setup CPU, source checks, journal load and adapter construction. An anchor crash has no start marker. Account from startup and journal anchors. |

Verified three-file production diff against merge base, archive call
signature, paired seed order, split phase formulas, journal chaining and
tier additions. No validation exemptions or weakened thresholds found.

## Remediation

| Finding | Resolution | Verification to repeat |
| --- | --- | --- |
| W1, W2, W3 | 063eb3e8430 verifies D1 size separately, classifies losses individually and captures support labels apart from interval availability. | Eight fixed tests passed. Verify the historical dimensions, failure stop and unchanged-inference promotion check. |
| C1 | ebba95f8235 validates registered rows, keeps the sample witness and checks initial losses by arm and side. | Ten tests passed, including zero SE and systematic loss. |
| R1 | 1148fde3fe4 charges setup and replay CPU, records anchor read and revalidation, and retains conservative charges for interrupted operations. | Fifteen synthetic tests passed. Check interruption and cap logic. |

All adopted. No production, registered data or threshold changes.
