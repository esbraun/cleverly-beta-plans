# X158 progress

## Current state

- State: audit plus fixes. F1 label fix on cleverly-tmle `claude/x158-f1` (implementation review running). F2 plan Rev 1 at `fixes/F2/plan.md` (plan review running). Scale ladder L0 n = 10k/30k/100k, p = 100 running in scratch.
- Branches: plans `claude/project-thread-jed2q1`; cleverly-tmle `claude/project-thread-jed2q1` (no code during the audit).
- Pinned cleverly-tmle commit: main 4e57880a.
- Open PRs: the plans PR of this step (F2 plan).
- Running jobs: F1 implementation review, F2 plan review, L0 scale ladder (/tmp/audit-X158/cells).
- Scratch: /tmp/audit-X158 (delete when the row closes).
- Open decisions: none.
- Alarm A1 (not a finding until a declared study confirms it): `DoseResponseTMLE` with an oracle outcome regression and the registered study's sieve hazard on `common.py:law`, n = 2,000, 200 reps (`p05_smoke.py sieve`): pairs at dose 4 (Kish about 76, `supported` in 154 of 200 fits) cover 0.82 to 0.84, SE ratio 0.75; band joint coverage 0.81. Interior pairs pass.
- Next step: open F1 PR after review (tell X182 the number); remediate F2 plan review, then implement; read scale cells; coverage.md; minors F3-F5; findings review; A1 study declaration.

## Log

- 2026-12-07: F2 plan Rev 1 written; F2 finding gains the 41-dose-grid control (SE ratio 0.97 to 1.01).

- 2026-12-07: row claimed.
- 2026-12-07: promises.md; probes p01-p10; F1 blocker (T16.dose_identity supported vs registered coverage 0.83-0.86) sent to the coordinator; F2 major (continuous-dose MSM trapezoid vs integral).
