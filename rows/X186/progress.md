# X186 progress

## Current state

- State: Red regression reproduced against fbfcb13694e. Initial support logic fixes the primary label. Further controls, short summary and documentation underway.
- Branches: plans `audit/x186` from ed83b5388bd8, library `audit/x186` @ bf308fd26bc.
- Open PRs: No library PR.
- Running jobs: Local targeted checks and docs build, no studies.
- Scratch: %TEMP%/x186-probe (cleanup denied by policy).
- Open decisions: None.
- Next step: Verify routes.

## Reproduction

At fbfcb13694e the audit D grid fit (seed 712, n=1000, p=2) gave the same supported T01.binary and empty limits for the default, explicit 0.9995 and 0.65. The interval changed from (0.04378624, 0.16498872) to (0.04356685, 0.16517895) without a summary warning. The independent g_bounds=(0.35, 0.65) control was experimental. This tests attribution only, with no coverage claim.
