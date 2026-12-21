# X186 progress

## Current state

- State: Plan rev 2 at b333ba907810 passed independent repeat review. No study regeneration applies to support-only changes.
- Branches: plans `audit/x186` from b333ba907810, library `audit/x186` @ fbfcb13694e.
- Open PRs: No library PR.
- Running jobs: None.
- Scratch: %TEMP%/x186-probe (cleanup denied by policy).
- Open decisions: None.
- Next step: Implement rev 2.

## Reproduction

At fbfcb13694e the audit D grid fit (seed 712, n=1000, p=2) gave the same supported T01.binary and empty limits for the default, explicit 0.9995 and 0.65. The interval changed from (0.04378624, 0.16498872) to (0.04356685, 0.16517895) without a summary warning. The independent g_bounds=(0.35, 0.65) control was experimental. This tests attribution only, with no coverage claim.
