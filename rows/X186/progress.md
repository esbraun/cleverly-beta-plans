# X186 progress

## Current state

- State: Repeat review cleared M1 and checked mutation controls. 176 module tests passed at the fix. Ruff, mypy (367 files), docs impact, prose, nox docs, build, strict Twine, archive and two isolated installs passed. No studies apply. Main full run 50835372733 lost its runner and attempt 2 is active.
- Branches: plans `audit/x186` from d64173246078, library `audit/x186` @ 643b4ae11e6.
- Open PRs: No library PR.
- Running jobs: Windows eudaimonia four workers, PYTEST_XDIST_AUTO_NUM_WORKERS=4 python -m pytest -q -n auto --dist loadgroup --tb=short -rfE (session 53087 PID 19520, .venv/x186-fast.log). Combined checks session 87715 (.venv/x186-integrated.log). Both started at e45003a996b. No studies.
- Scratch: %TEMP%/x186-probe and %TEMP%/x186-docs, plus library .venv/x186-m1-cache (cleanup denied by policy).
- Open decisions: None.
- Next step: Verify suites and main CI.

## Reproduction

At fbfcb13694e the audit D grid fit (seed 712, n=1000, p=2) gave the same supported T01.binary and empty limits for the default, explicit 0.9995 and 0.65. The interval changed from (0.04378624, 0.16498872) to (0.04356685, 0.16517895) without a summary warning. The independent g_bounds=(0.35, 0.65) control was experimental. This tests attribution only, with no coverage claim.
