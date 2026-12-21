# X186 progress

## Current state

- State: Ready for PR once local fast suite and main retry clear. No study needed. See handoffs/X186.md. Final seven modules passed 6357 tests and both package installs passed. Final paired audit replay confirms unchanged intervals and corrected estimate and summaries.
- Branches: plans `audit/x186` from 3b2bdaae1096, library `audit/x186` @ 643b4ae11e6.
- Open PRs: No library PR.
- Running jobs: Windows eudaimonia four workers, PYTEST_XDIST_AUTO_NUM_WORKERS=4 python -m pytest -q -n auto --dist loadgroup --tb=short -rfE (session 53087 PID 19520, .venv/x186-fast.log). Started at e45003a996b. Main retry 50835372733. No study.
- Scratch: %TEMP%/x186-probe and %TEMP%/x186-docs, plus library .venv/x186-m1-cache (cleanup denied by policy).
- Open decisions: None.
- Next step: Monitor verification.

## Reproduction

At fbfcb13694e the audit D grid fit (seed 712, n=1000, p=2) gave the same supported T01.binary and empty limits for the default, explicit 0.9995 and 0.65. The interval changed from (0.04378624, 0.16498872) to (0.04356685, 0.16517895) without a summary warning. The independent g_bounds=(0.35, 0.65) control was experimental. This tests attribution only, with no coverage claim.
