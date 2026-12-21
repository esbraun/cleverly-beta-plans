# X186 progress

## Current state

- State: Initial code, tests and docs pushed. Claims verified, learner guidance needs remediation and fresh review. Draft PR body prepared.
- Branches: plans `audit/x186` from 5f10b8569a0e, library `audit/x186` @ d0d8e921700.
- Open PRs: No library PR.
- Running jobs: Targeted local tests, plot matrix and docs checks. No studies.
- Scratch: %TEMP%/x186-probe and %TEMP%/x186-docs (cleanup denied by policy).
- Open decisions: None.
- Next step: Fix M1 and review.

## Reproduction

At fbfcb13694e the audit D grid fit (seed 712, n=1000, p=2) gave the same supported T01.binary and empty limits for the default, explicit 0.9995 and 0.65. The interval changed from (0.04378624, 0.16498872) to (0.04356685, 0.16517895) without a summary warning. The independent g_bounds=(0.35, 0.65) control was experimental. This tests attribution only, with no coverage claim.
