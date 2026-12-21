# X186 progress

## Current state

- State: Ready for PR once the local fast suite clears. Base runs 50835337664 and 50835372733 passed, issue #1234 closed. Final seven modules passed 6357 tests. No study needed. See handoffs/X186.md.
- Branches: plans `audit/x186` from 7aa84dc11e34, library `audit/x186` @ 643b4ae11e6.
- Open PRs: No library PR.
- Running jobs: Windows eudaimonia four workers, PYTEST_XDIST_AUTO_NUM_WORKERS=4 python -m pytest -q -n auto --dist loadgroup --tb=short -rfE (session 53087 PID 19520, .venv/x186-fast.log). Started at e45003a996b. X199 queued behind PID 19520. No studies.
- Scratch: %TEMP%/x186-probe and %TEMP%/x186-docs, plus library .venv/x186-m1-cache (cleanup denied by policy).
- Open decisions: None.
- Next step: Check local suite, then docs impact and PR.

## Reproduction

At fbfcb13694e the audit D grid fit (seed 712, n=1000, p=2) gave the same supported T01.binary and empty limits for the default, explicit 0.9995 and 0.65. The interval changed from (0.04378624, 0.16498872) to (0.04356685, 0.16517895) without a summary warning. The independent g_bounds=(0.35, 0.65) control was experimental. This tests attribution only, with no coverage claim.
