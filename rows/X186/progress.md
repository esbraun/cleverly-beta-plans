# X186 progress

## Current state

- State: Local suite passed 81717 tests plus 2827 skips and 11 expected failures. See handoffs/X186.md for final tests and clean reviews. No studies needed.
- Branches: plans `audit/x186` from 1447fe783daa, library `audit/x186` @ 643b4ae11e6.
- Open PRs: Library #1237 mergeable, full CI pending.
- Running jobs: Actions PR full 50901056857 and full dispatch 50901126056, verification 50901056866 and docs 50901056845.
- Scratch: %TEMP%/x186-probe and %TEMP%/x186-docs, plus library .venv/x186-m1-cache (cleanup denied by policy).
- Open decisions: None.
- Next step: Verify checks and merge.

## Reproduction

At fbfcb13694e the audit D grid fit (seed 712, n=1000, p=2) gave the same supported T01.binary and empty limits for the default, explicit 0.9995 and 0.65. The interval changed from (0.04378624, 0.16498872) to (0.04356685, 0.16517895) without a summary warning. The independent g_bounds=(0.35, 0.65) control was experimental. This tests attribution only, with no coverage claim.
