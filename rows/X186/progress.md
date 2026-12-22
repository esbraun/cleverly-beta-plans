# X186 progress

## Current state

- State: Main #1238 clarified study dispositions. All registered study paths are unaffected. See implementation-review.md and sync-review.md. PR body and local docs impact updated. Full checks pending.
- Branches: plans `audit/x186` from d9b0e7466950, library `audit/x186` @ 93f6b6c0441.
- Open PRs: Library #1237 mergeable, 93f6b6c0441.
- Running jobs: Actions full 50914214730 and docs 50931097912. Earlier verification and both prior docs checks on this head passed. No studies.
- Scratch: %TEMP%/x186-probe and %TEMP%/x186-docs, plus library .venv/x186-m1-cache (cleanup denied by policy).
- Open decisions: None.
- Next step: Verify green and merge.

## Reproduction

At fbfcb13694e the audit D grid fit (seed 712, n=1000, p=2) gave the same supported T01.binary and empty limits for the default, explicit 0.9995 and 0.65. The interval changed from (0.04378624, 0.16498872) to (0.04356685, 0.16517895) without a summary warning. The independent g_bounds=(0.35, 0.65) control was experimental. This tests attribution only, with no coverage claim.
