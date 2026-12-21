# X186 progress

## Current state

- State: Merged #1236 after GitHub confirmed the conflict. Independent review passed. Cache, support, sweep, plot, summary and natural course checks passed, 1017 plus 5498. See handoffs/X186.md.
- Branches: plans `audit/x186` from 12a092862809, library `audit/x186` @ 93f6b6c0441.
- Open PRs: Library #1237 mergeable with full checks in progress.
- Running jobs: Actions 50914214730, 50914214466, 50914260214 and 50914214373 on 93f6b6c0441. No studies.
- Scratch: %TEMP%/x186-probe and %TEMP%/x186-docs, plus library .venv/x186-m1-cache (cleanup denied by policy).
- Open decisions: None.
- Next step: Check full CI, merge and verify.

## Reproduction

At fbfcb13694e the audit D grid fit (seed 712, n=1000, p=2) gave the same supported T01.binary and empty limits for the default, explicit 0.9995 and 0.65. The interval changed from (0.04378624, 0.16498872) to (0.04356685, 0.16517895) without a summary warning. The independent g_bounds=(0.35, 0.65) control was experimental. This tests attribution only, with no coverage claim.
